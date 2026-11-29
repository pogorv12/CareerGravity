#!/usr/bin/env python3
"""Zero-dependency deterministic submission QA & grounding linter.

Checks CareerGravity submission folders against hard writing, ATS, chronology,
size, relative-link, and Zero-Fabrication guardrails before PDF export or send.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

MONTHS = {
    "jan": 1, "feb": 2, "mar": 3, "apr": 4, "may": 5, "jun": 6,
    "jul": 7, "aug": 8, "sep": 9, "sept": 9, "oct": 10, "nov": 11, "dec": 12,
}

# Clichés, AI-tell words & defensive patterns banned globally in candidate-facing docs
BANNED_CLICHES = [
    r"\bi am writing to express\b",
    r"\bi am excited to apply\b",
    r"\bplease accept my application\b",
    r"\bresults[- ]driven\b",
    r"\baccomplished\b",
    r"\bproven track record\b",
    r"\bhit the ground running\b",
    r"\bdynamic environment\b",
    r"\bfast[- ]paced environment\b",
    r"\bpassionate professional\b",
    r"\bwear many hats\b",
    r"\bfrom zero prior experience\b",
    r"\blearned from scratch\b",
    r"\bwhile i lack\b",
    r"\bdespite not having\b",
    r"\balthough i have not used\b",
    r"\brather than waste management\b",
    r"\brather than municipal waste\b",
    # Classic LLM vocabulary tells
    r"\bdelv(e|es|ed|ing)\b",
    r"\btapestry\b",
    r"\btestament\b",
    r"\bseamless(ly)?\b",
    r"\bholistic\b",
    r"\bpivotal\b",
    r"\bparamount\b",
    r"\btransformative\b",
    r"\bsynergy\b",
    r"\belevat(e|es|ed|ing)\b",
    r"\brigor\b",
    r"\buniting\b",
    r"\bfoster(s|ed|ing)?\b",
    r"\bspearhead(s|ed|ing)?\b",
    r"\bleverag(e|es|ed|ing)\b",
    r"\bactionable\b",
    r"\blandscape\b",
    r"\brobust\b",
    r"\bnavigat(e|es|ed|ing)\b",
    r"\bimperative\b",
    r"\bbridging\b",
    r"\brule-governed\b",
    r"\bcutting-edge\b",
    r"\bbest-in-class\b",
    r"\bgame-chang(er|ing)\b",
]

# LLM punctuation tells forbidden in candidate-facing docs (use plain ASCII '-', "'", '"', '|', and short sentences)
FORBIDDEN_PUNCTUATION = [
    ("\u2014", "em-dash '—' (use regular '-' or commas/periods)"),
    ("\u2013", "en-dash '–' (use regular '-')"),
    (";", "semicolon ';' (split into two short sentences or use commas)"),
    ("\u2018", "curly single quote '‘' (use straight ASCII \"'\")"),
    ("\u2019", "curly apostrophe '’' (use straight ASCII \"'\")"),
    ("\u201c", "curly double quote '“' (use straight ASCII '\"')"),
    ("\u201d", "curly double quote '”' (use straight ASCII '\"')"),
    ("\u2212", "Unicode minus '−' (use regular '-')"),
    ("\u2026", "Unicode ellipsis '…' (avoid or use plain text)"),
    ("\u00b7", "Unicode middle dot '·' (use plain '|' separator)"),
]

# High-risk buzzwords / frameworks / tools / metrics that commonly bleed from JDs.
# Each is ONLY allowed in candidate-facing docs if verified in bio.json or enrichment answers.
WATCHLIST_TERMS = [
    "ITIL",
    "ITSM",
    "GDPR",
    "OLA",
    "Kanban",
    "RACI",
    "S&OP",
    "Power Query",
    "ServiceNow",
    "Jira Service Management",
    "TOGAF",
    "COBIT",
    "eTOM",
    "PMP",
    "Prince2",
    "SAFe",
    "BPMN",
    "CAPEX",
    "OPEX",
    "ISO 27001",
    "ISO 20000",
    "ISO 9001",
    "ISO 14001",
    "ISO 45001",
    "multi-terabyte",
    "test automation",
    "Enablon",
    "Intelex",
    "Sphera",
    "Kinaxis",
    "Oracle Fusion",
    "SAP HCM",
]

NEGATION_WINDOW = re.compile(
    r"\b(no|zero|not|without|never|lacks?|non-|excluding|absent|avoid\w*)\b",
    re.IGNORECASE,
)


def resolve_root(override: str | None) -> Path:
    if override:
        return Path(override).resolve()
    candidate = Path(__file__).resolve().parents[4]
    if (candidate / "data").exists():
        return candidate
    return Path.cwd().resolve()


def word_count(text: str) -> int:
    # Strip markdown links' URLs so URLs don't distort word counts
    cleaned = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", text)
    return len(re.findall(r"\b[\w\+\$%&#/-]+\b", cleaned))


def build_verified_corpus(bio_path: Path, enr_path: Path | None) -> str:
    """Concatenate ONLY verified candidate text (bio.json minus enrichment_notes disclaimers + enrichment answers)."""
    parts: list[str] = []
    bio = json.loads(bio_path.read_text(encoding="utf-8"))
    for key in (
        "technical_skills", "soft_skills", "tools", "languages",
        "awards", "summary_statements", "education", "certifications",
    ):
        parts.append(json.dumps(bio.get(key, ""), ensure_ascii=False))
    for exp in bio.get("experience") or []:
        parts.append(str(exp.get("company") or ""))
        parts.append(str(exp.get("title") or ""))
        parts.extend(exp.get("bullets") or [])
    for proj in bio.get("projects") or []:
        parts.append(str(proj.get("name") or ""))
        parts.append(str(proj.get("description") or ""))
        parts.extend(proj.get("tech_stack") or [])

    if enr_path and enr_path.exists():
        enr = json.loads(enr_path.read_text(encoding="utf-8"))
        for item in enr.get("enrichments") or []:
            # ONLY verified answer text (NEVER tags[] or question!)
            ans = str(item.get("answer") or "")
            # Strip explicit negative clauses like "do not mention formal ITSM/ITIL frameworks"
            for clause in re.split(r"[.;]", ans):
                if not re.search(r"\b(do not mention|not directly|zero claim|never claim)\b", clause, re.IGNORECASE):
                    parts.append(clause)
    return "\n".join(parts)


def term_present(term: str, text: str) -> bool:
    return bool(re.search(rf"(?<!\w){re.escape(term)}(?!\w)", text, re.IGNORECASE))


def parse_date_token(token: str) -> tuple[int, int] | None:
    t = token.strip().lower()
    if t == "present":
        return (9999, 12)
    m = re.match(r"^([a-z]{3,4})\s+(\d{4})$", t)
    if m and m.group(1) in MONTHS:
        return (int(m.group(2)), MONTHS[m.group(1)])
    m2 = re.match(r"^(\d{4})-(\d{2})$", t)
    if m2:
        return (int(m2.group(1)), int(m2.group(2)))
    m3 = re.match(r"^(\d{4})$", t)
    if m3:
        return (int(m3.group(1)), 6)
    return None


def check_reverse_chronology(text: str) -> list[str]:
    """Verify Work/Professional Experience role date ranges are strictly reverse-chronological."""
    issues: list[str] = []
    # Restrict to Experience section (before Earlier Career Highlights / Education)
    exp_match = re.search(
        r"^##\s+.*Experience.*$([\s\S]*?)(?=^##\s+|\Z)",
        text,
        re.MULTILINE | re.IGNORECASE,
    )
    if not exp_match:
        return issues
    section = exp_match.group(1)
    date_lines = re.findall(
        r"^\*([A-Za-z0-9\s\-–—]+?)(?:\s*[·|]|\*)",
        section,
        re.MULTILINE,
    )
    parsed: list[tuple[str, tuple[int, int], tuple[int, int]]] = []
    for raw in date_lines:
        parts = re.split(r"\s*[–—-]\s*", raw.strip())
        if len(parts) >= 2:
            start = parse_date_token(parts[0])
            end = parse_date_token(parts[1])
            if start and end:
                parsed.append((raw.strip(), end, start))

    for i in range(1, len(parsed)):
        prev_raw, prev_end, prev_start = parsed[i - 1]
        cur_raw, cur_end, cur_start = parsed[i]
        # Reverse-chronological order: end date descending, then start date descending
        if (cur_end, cur_start) > (prev_end, prev_start):
            issues.append(f"Reverse-chronology violation: '{cur_raw}' appears after '{prev_raw}'")
    return issues


def check_outreach_caps(text: str) -> list[str]:
    issues: list[str] = []
    # LinkedIn connection note <= 200 chars (LinkedIn free-tier hard cap)
    m_li = re.search(
        r"^##\s*2\..*LinkedIn.*$\n([\s\S]*?)(?=^##\s|\Z)",
        text,
        re.MULTILINE | re.IGNORECASE,
    )
    if m_li:
        raw_lines = [ln.strip() for ln in m_li.group(1).strip().splitlines() if ln.strip()]
        lines: list[str] = []
        annotated_len: int | None = None
        for ln in raw_lines:
            m_ann = re.match(r"^\*\((\d+)\s*/\s*(\d+)\s*chars?\)\*$", ln, re.IGNORECASE)
            if m_ann:
                annotated_len = int(m_ann.group(1))
                if int(m_ann.group(2)) > 200:
                    issues.append(
                        f"outreach_kit.md LinkedIn note cap label says '/ {m_ann.group(2)}' (must be '/ 200')"
                    )
            else:
                lines.append(ln)
        note = " ".join(lines)
        if len(note) > 200:
            issues.append(f"outreach_kit.md LinkedIn note exceeds 200 chars ({len(note)} chars)")
        if annotated_len is not None and annotated_len != len(note):
            issues.append(
                f"outreach_kit.md LinkedIn note char count label ({annotated_len}) != actual ({len(note)})"
            )

    # Hiring manager DM <= 115 words (5w buffer over 110w target)
    m_hm = re.search(
        r"^##\s*3\..*Hiring Manager.*$\n([\s\S]*?)(?=^##\s|\Z)",
        text,
        re.MULTILINE | re.IGNORECASE,
    )
    if m_hm:
        wc = word_count(m_hm.group(1))
        if wc > 115:
            issues.append(f"outreach_kit.md Hiring Manager DM is {wc} words (limit <=110w)")

    # 7-Day follow-up <= 55 words (5w buffer over 50w target)
    m_fu = re.search(
        r"^##\s*5\..*Follow-Up.*$\n([\s\S]*?)(?=^##\s|\Z)",
        text,
        re.MULTILINE | re.IGNORECASE,
    )
    if m_fu:
        wc = word_count(m_fu.group(1))
        if wc > 55:
            issues.append(f"outreach_kit.md 7-day follow-up is {wc} words (limit <=50w)")
    return issues


def audit_folder(folder: Path, bio_path: Path, enr_path: Path | None) -> dict[str, Any]:
    verified_corpus = build_verified_corpus(bio_path, enr_path)
    unverified_watchlist = [t for t in WATCHLIST_TERMS if not term_present(t, verified_corpus)]

    errors: list[str] = []
    warnings: list[str] = []
    metrics: dict[str, Any] = {}

    candidate_docs = [
        ("tailored_cv.md", 600, 920),
        ("resume_1page.md", 250, 515),
        ("cover_letter.md", 200, 315),
        ("outreach_kit.md", 250, 480),
    ]

    for fname, min_w, max_w in candidate_docs:
        fpath = folder / fname
        if not fpath.exists():
            errors.append(f"Missing required file: {fname}")
            continue
        text = fpath.read_text(encoding="utf-8")
        wc = word_count(text)
        metrics[fname] = {"words": wc, "bytes": fpath.stat().st_size}

        if wc > max_w:
            errors.append(f"{fname}: {wc} words exceeds cap ({max_w}w max)")
        elif wc < min_w:
            warnings.append(f"{fname}: {wc} words is below target ({min_w}w min)")

        # Cliché / weak framing / LLM word tell scan
        for pat in BANNED_CLICHES:
            m = re.search(pat, text, re.IGNORECASE)
            if m:
                errors.append(f"{fname}: banned cliché/AI-tell phrasing detected: '{m.group(0)}'")

        # LLM punctuation tell scan (no em/en-dash, no semicolons, plain ASCII quotes/separators)
        for ch, desc in FORBIDDEN_PUNCTUATION:
            if ch in text:
                errors.append(f"{fname}: forbidden punctuation {desc}")

        # Backtick skill pills & Markdown table checks on CVs/letter
        if fname in {"tailored_cv.md", "resume_1page.md", "cover_letter.md"}:
            if re.search(r"`[^`]+`\s+`[^`]+`", text):
                errors.append(f"{fname}: inline backtick skill pills detected (ATS trap)")
            if re.search(r"^\|.+\|.+\|$", text, re.MULTILINE):
                errors.append(f"{fname}: Markdown table detected (ATS trap)")

        # Relative link / local path leak check
        if "file:///" in text.lower() or re.search(r"/users/[^/\s]+/", text, re.IGNORECASE):
            errors.append(f"{fname}: absolute local filesystem path detected")

        # Chronology check
        if fname in {"tailored_cv.md", "resume_1page.md"}:
            for c_err in check_reverse_chronology(text):
                errors.append(f"{fname}: {c_err}")

        # Watchlist ungrounded term check (skip negated disclaimers)
        for term in unverified_watchlist:
            for m in re.finditer(rf"(?<!\w){re.escape(term)}(?!\w)", text, re.IGNORECASE):
                start = max(0, m.start() - 35)
                ctx = text[start : m.end() + 15]
                if not NEGATION_WINDOW.search(ctx):
                    errors.append(f"{fname}: unverified term '{term}' not grounded in library (ctx: '{ctx.strip()}')")
                    break

        # Specific bio.json enrichment_notes checks (checkprice latency/uptime; UAVLAS BI tool attribution)
        if re.search(r"checkprice\.app[\s\S]{0,350}\b(latency|uptime|throughput)\b", text, re.IGNORECASE):
            errors.append(f"{fname}: unmeasured latency/uptime/throughput attributed to checkprice.app")
        if re.search(r"uavlas[\s\S]{0,220}\b(power\s*bi|tableau|power\s*automate)\b", text, re.IGNORECASE):
            errors.append(f"{fname}: Power BI/Tableau/Power Automate erroneously attributed to UAVLAS")

        if fname == "outreach_kit.md":
            errors.extend(check_outreach_caps(text))

    # README.md checks (<35 lines, relative links only)
    readme = folder / "README.md"
    if not readme.exists():
        errors.append("Missing required file: README.md")
    else:
        rtext = readme.read_text(encoding="utf-8")
        rlines = len(rtext.splitlines())
        metrics["README.md"] = {"lines": rlines, "bytes": readme.stat().st_size}
        if rlines >= 35:
            errors.append(f"README.md has {rlines} lines (must be <35 lines)")
        if "file:///" in rtext.lower() or re.search(r"/users/[^/\s]+/", rtext, re.IGNORECASE):
            errors.append("README.md contains absolute local path (use relative links only)")

    # match_report.json checks (<=5120 bytes + valid JSON)
    mr = folder / "match_report.json"
    if not mr.exists():
        errors.append("Missing required file: match_report.json")
    else:
        size = mr.stat().st_size
        metrics["match_report.json"] = {"bytes": size}
        if size > 5120:
            errors.append(f"match_report.json is {size} bytes (hard cap <=5120 bytes)")
        try:
            json.loads(mr.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            errors.append(f"match_report.json invalid JSON: {exc}")

    return {
        "ok": len(errors) == 0,
        "folder": str(folder),
        "bio": str(bio_path),
        "metrics": metrics,
        "errors": errors,
        "warnings": warnings,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="CareerGravity deterministic submission QA & grounding linter")
    parser.add_argument("folder", help="Path to application folder (e.g. applications/prepared/<slug> or applications/submitted/<slug>)")
    parser.add_argument("--bio", default="", help="Override bio.json path (default: data/bio.json)")
    parser.add_argument("--enrichments", default="", help="Override enrichments.json path")
    parser.add_argument("--root", default=None, help="Override repository root directory")
    args = parser.parse_args()

    root = resolve_root(args.root)
    folder = Path(args.folder).resolve()
    if not folder.is_dir():
        print(f"ERROR: Submission folder not found: {folder}", file=sys.stderr)
        return 1

    base_dir = root / "data"
    bio_path = Path(args.bio).resolve() if args.bio else base_dir / "bio.json"
    enr_path = Path(args.enrichments).resolve() if args.enrichments else base_dir / "enrichments.json"

    if not bio_path.exists():
        print(f"ERROR: Missing bio file: {bio_path}", file=sys.stderr)
        return 1

    report = audit_folder(folder, bio_path, enr_path if enr_path.exists() else None)
    print(json.dumps(report, indent=2, ensure_ascii=False))
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
