#!/usr/bin/env python3
"""Zero-dependency CLI for candidate library context, filtering, CV extraction & validation."""

from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path
from typing import Any


def resolve_root(override: str | None) -> Path:
    if override:
        return Path(override).resolve()
    candidate = Path(__file__).resolve().parents[4]
    if (candidate / "data_example").exists() or (candidate / "data").exists():
        return candidate
    return Path.cwd().resolve()


def word_match(needle: str, haystack: str) -> bool:
    if not needle or not haystack:
        return False
    return bool(re.search(rf"(?<!\w){re.escape(needle)}(?!\w)", haystack, re.IGNORECASE))


def tag_matches(query_terms: list[str], item_tags: list[str]) -> bool:
    for q in query_terms:
        for tag in item_tags:
            t = tag.strip().lower()
            if not t:
                continue
            if q == t or word_match(q, t) or word_match(t, q):
                return True
    return False


def filter_enrichments(
    enr_path: Path, archetype: str, query_terms: list[str]
) -> tuple[list[dict[str, Any]], list[str], int]:
    if not enr_path.exists():
        return [], [], 0
    data = json.loads(enr_path.read_text(encoding="utf-8"))
    items: list[dict[str, Any]] = data.get("enrichments", [])
    matched: list[dict[str, Any]] = []
    for item in items:
        arch_hit = bool(archetype and archetype in (item.get("archetypes") or []))
        tag_hit = bool(query_terms and tag_matches(query_terms, item.get("tags") or []))
        if arch_hit or tag_hit:
            matched.append(item)
    all_topics = [item.get("topic", "") for item in items if item.get("topic")]
    return matched, all_topics, len(items)


def cmd_filter(args: argparse.Namespace) -> int:
    root = resolve_root(args.root)
    enr_path = Path(args.file).resolve() if args.file else root / "data" / "enrichments.json"
    if not enr_path.exists():
        print(json.dumps({"error": f"Missing file: {enr_path}"}), file=sys.stderr)
        return 1

    archetype = (args.archetype or "").strip()
    query_terms = [t.strip().lower() for t in (args.tags or "").split(",") if t.strip()]
    matched, all_topics, total = filter_enrichments(enr_path, archetype, query_terms)

    payload = {
        "archetype": archetype or None,
        "query_tags": query_terms,
        "matched_count": len(matched),
        "total_count": total,
        "all_topics": all_topics,
        "matched_enrichments": matched,
    }
    print(json.dumps(payload, indent=2, ensure_ascii=False))
    return 0


def cmd_context(args: argparse.Namespace) -> int:
    """Emit token-lean application context (1 archetype + matched enrichments, stripping unused bloat)."""
    root = resolve_root(args.root)
    bio_path = Path(args.bio).resolve() if args.bio else root / "data" / "bio.json"
    enr_path = Path(args.enrichments).resolve() if args.enrichments else root / "data" / "enrichments.json"
    if not bio_path.exists():
        print(json.dumps({"error": f"Missing file: {bio_path}"}), file=sys.stderr)
        return 1

    bio = json.loads(bio_path.read_text(encoding="utf-8"))
    archetype = (args.archetype or "").strip()
    query_terms = [t.strip().lower() for t in (args.tags or "").split(",") if t.strip()]
    matched_enr, all_topics, total_enr = filter_enrichments(enr_path, archetype, query_terms)

    archetypes = bio.get("role_archetypes") or {}
    if archetype and archetype in archetypes:
        arch_payload: Any = {archetype: archetypes[archetype]}
    else:
        arch_payload = {
            k: {"label": v.get("label"), "headline_template": v.get("headline_template")}
            for k, v in archetypes.items()
        }

    # Compact enrichment view (drop question/created_at/tags noise during Apply)
    slim_enr = [
        {
            "topic": e.get("topic"),
            "answer": e.get("answer"),
            "position_context": e.get("position_context"),
        }
        for e in matched_enr
    ]

    payload: dict[str, Any] = {
        "name": bio.get("name"),
        "email": bio.get("email"),
        "linkedin": bio.get("linkedin"),
        "github": bio.get("github"),
        "default_location": bio.get("default_location"),
        "contact_routing_rules": bio.get("contact_routing_rules"),
        "work_authorization": bio.get("work_authorization"),
        "selected_archetype": archetype if archetype in archetypes else None,
        "role_archetypes": arch_payload,
        "experience": bio.get("experience"),
        "education": bio.get("education"),
        "technical_skills": bio.get("technical_skills"),
        "soft_skills": bio.get("soft_skills"),
        "tools": bio.get("tools"),
        "languages": bio.get("languages"),
        "certifications": bio.get("certifications"),
        "projects": bio.get("projects"),
        "awards": bio.get("awards"),
        "enrichment_stats": {"matched": len(slim_enr), "total": total_enr},
        "all_enrichment_topics": all_topics,
        "matched_enrichments": slim_enr,
    }

    if args.mode == "triage":
        # Ultra-lean triage view: omit project tech_stack arrays & non-essential metadata
        payload.pop("email", None)
        payload.pop("linkedin", None)
        payload.pop("github", None)
        payload.pop("contact_routing_rules", None)
        payload["projects"] = [
            {"name": p.get("name"), "description": p.get("description")}
            for p in (bio.get("projects") or [])
        ]

    print(json.dumps(payload, indent=2, ensure_ascii=False))
    return 0


def extract_docx(path: Path) -> str:
    """Zero-dependency stdlib .docx text extractor (paragraphs + table cells)."""
    ns = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
    with zipfile.ZipFile(path) as zf:
        xml_bytes = zf.read("word/document.xml")
    root = ET.fromstring(xml_bytes)
    lines: list[str] = []
    for p in root.iter(f"{ns}p"):
        text = "".join(p.itertext()).strip()
        if text:
            lines.append(text)
    return "\n".join(lines)


def cmd_extract(args: argparse.Namespace) -> int:
    """Cross-platform zero-dependency CV extractor (.docx, .doc, .md, .txt)."""
    path = Path(args.path).expanduser().resolve()
    if not path.exists():
        print(f"ERROR: File not found: {path}", file=sys.stderr)
        return 1

    ext = path.suffix.lower()
    if ext == ".pdf":
        print("PDF_USE_READ_FILE: Use the built-in `read_file` tool directly for native PDF/OCR parsing.")
        return 0
    if ext in {".md", ".txt", ".rtf"} and ext != ".rtf":
        print(path.read_text(encoding="utf-8", errors="replace"))
        return 0
    if ext == ".docx":
        # Some files in the wild are misnamed .rtf.docx or plain docx; try stdlib zip first, fallback textutil
        try:
            print(extract_docx(path))
            return 0
        except (zipfile.BadZipFile, KeyError, ET.ParseError):
            if sys.platform == "darwin" and shutil.which("textutil"):
                res = subprocess.run(
                    ["textutil", "-convert", "txt", str(path), "-stdout"],
                    capture_output=True,
                    text=True,
                    timeout=30,
                )
                if res.returncode == 0:
                    print(res.stdout)
                    return 0
            print(f"ERROR: Could not parse .docx XML for {path}", file=sys.stderr)
            return 1
    if ext in {".doc", ".rtf"}:
        if sys.platform == "darwin" and shutil.which("textutil"):
            res = subprocess.run(
                ["textutil", "-convert", "txt", str(path), "-stdout"],
                capture_output=True,
                text=True,
                timeout=30,
            )
            if res.returncode == 0:
                print(res.stdout)
                return 0
        for cmd in (["catdoc", str(path)], ["antiword", str(path)]):
            if shutil.which(cmd[0]):
                res = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
                if res.returncode == 0:
                    print(res.stdout)
                    return 0
        if shutil.which("soffice"):
            res = subprocess.run(
                ["soffice", "--headless", "--convert-to", "txt:Text", str(path), "--stdout"],
                capture_output=True,
                text=True,
                timeout=45,
            )
            if res.returncode == 0:
                print(res.stdout)
                return 0
        print(f"ERROR: No local converter available for {ext} file: {path}", file=sys.stderr)
        return 1

    print(f"ERROR: Unsupported file format '{ext}' for {path}", file=sys.stderr)
    return 1


def validate_pair(label: str, bio_path: Path, enr_path: Path) -> list[str]:
    errors: list[str] = []
    if not bio_path.exists():
        return [f"[{label}] Missing {bio_path}"]
    if not enr_path.exists():
        return [f"[{label}] Missing {enr_path}"]

    try:
        bio = json.loads(bio_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        return [f"[{label}] Invalid JSON in {bio_path}: {exc}"]
    try:
        enr = json.loads(enr_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        return [f"[{label}] Invalid JSON in {enr_path}: {exc}"]

    if "enrichments" in bio:
        errors.append(f"[{label}] bio.json must not contain legacy 'enrichments' key")
    if not bio.get("updated_at"):
        errors.append(f"[{label}] bio.json missing 'updated_at'")
    if not enr.get("updated_at"):
        errors.append(f"[{label}] enrichments.json missing 'updated_at'")

    archetypes = bio.get("role_archetypes")
    if not isinstance(archetypes, dict) or not archetypes:
        errors.append(f"[{label}] bio.json missing non-empty 'role_archetypes'")
        valid_archetypes: set[str] = set()
    else:
        valid_archetypes = set(archetypes.keys())
        verified_vocab = set(
            (bio.get("technical_skills") or [])
            + (bio.get("soft_skills") or [])
            + (bio.get("tools") or [])
            + [c.get("name", "") for c in (bio.get("certifications") or []) if isinstance(c, dict)]
        )
        for arch_id, spec in archetypes.items():
            for req in ("label", "headline_template", "lead_recent_roles", "top_skills", "signature_metrics"):
                if not spec.get(req):
                    errors.append(f"[{label}] role_archetypes.{arch_id} missing '{req}'")
            top_skills = spec.get("top_skills") or []
            if not (8 <= len(top_skills) <= 12):
                errors.append(f"[{label}] role_archetypes.{arch_id}.top_skills has {len(top_skills)} items (expected 8-12)")
            for skill in top_skills:
                if skill not in verified_vocab:
                    errors.append(f"[{label}] role_archetypes.{arch_id} unverified skill: '{skill}'")
            metrics = spec.get("signature_metrics") or []
            if not (3 <= len(metrics) <= 4):
                errors.append(f"[{label}] role_archetypes.{arch_id}.signature_metrics has {len(metrics)} items (expected 3-4)")

    for field in ("technical_skills", "soft_skills", "tools", "languages", "awards", "source_cvs"):
        raw = bio.get(field) or []
        if isinstance(raw, list):
            seen: set[str] = set()
            for item in raw:
                key = str(item).strip().lower()
                if key in seen:
                    errors.append(f"[{label}] Duplicate in bio.{field}: '{item}'")
                seen.add(key)

    for proj in bio.get("projects") or []:
        seen_ts: set[str] = set()
        for tech in proj.get("tech_stack") or []:
            key = str(tech).strip().lower()
            if key in seen_ts:
                errors.append(f"[{label}] Duplicate in project '{proj.get('name')}'.tech_stack: '{tech}'")
            seen_ts.add(key)

    for cv in bio.get("source_cvs") or []:
        if "cover" in str(cv).lower():
            errors.append(f"[{label}] Cover letter found in bio.source_cvs: '{cv}'")

    items = enr.get("enrichments")
    if not isinstance(items, list):
        errors.append(f"[{label}] enrichments.json 'enrichments' must be a list")
    else:
        seen_pairs: set[tuple[str, str]] = set()
        for idx, item in enumerate(items):
            for req in ("topic", "question", "answer", "position_context", "tags", "archetypes", "created_at"):
                if req not in item:
                    errors.append(f"[{label}] enrichments[{idx}] missing '{req}'")
            if not isinstance(item.get("tags"), list) or not item.get("tags"):
                errors.append(f"[{label}] enrichments[{idx}] 'tags' must be a non-empty list")
            item_archs = item.get("archetypes")
            if not isinstance(item_archs, list):
                errors.append(f"[{label}] enrichments[{idx}] 'archetypes' must be a list")
            elif valid_archetypes and not set(item_archs).issubset(valid_archetypes):
                unknown = sorted(set(item_archs) - valid_archetypes)
                errors.append(f"[{label}] enrichments[{idx}] unknown archetypes: {unknown}")
            pair = (str(item.get("topic", "")).strip().lower(), str(item.get("position_context", "")).strip().lower())
            if pair in seen_pairs:
                errors.append(f"[{label}] Duplicate (topic, position_context) in enrichments[{idx}]: {pair}")
            seen_pairs.add(pair)

    return errors


def check_example_privacy_and_links(root: Path) -> list[str]:
    errors: list[str] = []
    example_dir = root / "data_example"
    example_bio_path = example_dir / "bio.json"
    if example_bio_path.exists():
        ex_bio = json.loads(example_bio_path.read_text(encoding="utf-8"))
        email = str(ex_bio.get("email") or "")
        if email and not email.lower().endswith("@example.com"):
            errors.append(f"[privacy] data_example/bio.json email must use @example.com placeholder (got '{email}')")

    # Dynamically extract real contact tokens from local gitignored data/bio.json
    sensitive: set[str] = set()
    real_bio_path = root / "data" / "bio.json"
    if real_bio_path.exists():
        real_bio = json.loads(real_bio_path.read_text(encoding="utf-8"))
        email = str(real_bio.get("email") or "").strip()
        if email and not email.lower().endswith("@example.com"):
            sensitive.add(email.lower())
        linkedin = str(real_bio.get("linkedin") or "").strip().rstrip("/")
        if linkedin and "example" not in linkedin.lower():
            sensitive.add(linkedin.lower())
            slug = linkedin.rsplit("/", 1)[-1].strip().lower()
            if len(slug) >= 4:
                sensitive.add(f"/in/{slug}")
        for rule in (real_bio.get("contact_routing_rules") or {}).values():
            phone = str((rule or {}).get("phone") or "").strip()
            if phone:
                sensitive.add(phone.lower())
                digits = re.sub(r"\D", "", phone)
                if len(digits) >= 7:
                    sensitive.add(digits[-7:])

    if example_dir.exists():
        for path in example_dir.rglob("*"):
            if path.is_file() and path.suffix in {".json", ".md", ".txt", ".csv"}:
                text = path.read_text(encoding="utf-8", errors="ignore")
                lower = text.lower()
                if "file:///" in lower or re.search(r"/users/[^/\s]+/", lower):
                    errors.append(f"[links] Absolute local path leaked in {path.relative_to(root)}")
                digits_only = re.sub(r"\D", "", text)
                for token in sensitive:
                    if token.isdigit():
                        if token in digits_only:
                            errors.append(f"[privacy] Real phone digits leaked in {path.relative_to(root)}")
                    elif token in lower:
                        errors.append(f"[privacy] Real contact token leaked in {path.relative_to(root)}")

    return errors


def cmd_validate(args: argparse.Namespace) -> int:
    root = resolve_root(args.root)
    errors: list[str] = []
    checked: list[str] = []

    if (root / "data" / "bio.json").exists():
        checked.append("data")
        errors.extend(validate_pair("data", root / "data" / "bio.json", root / "data" / "enrichments.json"))

    if (root / "data_example" / "bio.json").exists():
        checked.append("data_example")
        errors.extend(validate_pair("data_example", root / "data_example" / "bio.json", root / "data_example" / "enrichments.json"))
        errors.extend(check_example_privacy_and_links(root))

    if errors:
        print("VALIDATION FAILED:", file=sys.stderr)
        for err in errors:
            print(f"  - {err}", file=sys.stderr)
        return 1

    print(f"OK: validated {', '.join(checked)} (schema, archetypes, deduplication, privacy, relative links)")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="CareerGravity Candidate Library CLI (stdlib only)")
    parser.add_argument("--root", default=None, help="Override repository root directory")
    sub = parser.add_subparsers(dest="command", required=True)

    p_filter = sub.add_parser("filter", help="Selectively load JD-matching enrichments from data/enrichments.json")
    p_filter.add_argument("--archetype", default="", help="Matched role_archetype ID")
    p_filter.add_argument("--tags", default="", help="Comma-separated JD keywords/tools/domain/company terms")
    p_filter.add_argument("--file", default="", help="Override enrichments.json path")
    p_filter.set_defaults(func=cmd_filter)

    p_ctx = sub.add_parser("context", help="Emit token-lean application context (1 archetype + matched enrichments)")
    p_ctx.add_argument("--archetype", default="", help="Matched role_archetype ID")
    p_ctx.add_argument("--tags", default="", help="Comma-separated JD keywords/tools/domain/company terms")
    p_ctx.add_argument("--mode", choices=["apply", "triage"], default="apply", help="Context density mode")
    p_ctx.add_argument("--bio", default="", help="Override bio.json path")
    p_ctx.add_argument("--enrichments", default="", help="Override enrichments.json path")
    p_ctx.set_defaults(func=cmd_context)

    p_ext = sub.add_parser("extract", help="Cross-platform CV text extraction (.docx, .doc, .md, .txt)")
    p_ext.add_argument("path", help="Path to source CV file")
    p_ext.set_defaults(func=cmd_extract)

    p_val = sub.add_parser("validate", help="Validate data/ and data_example/ schemas, deduplication, and privacy")
    p_val.set_defaults(func=cmd_validate)

    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
