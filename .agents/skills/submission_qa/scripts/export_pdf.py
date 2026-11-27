#!/usr/bin/env python3
"""Zero-dependency ATS-safe Markdown -> single-column PDF exporter & verifier.

Converts CareerGravity Markdown CVs/resumes/cover letters into clean,
single-column HTML/CSS (zero tables/columns/icons), renders PDFs locally via
headless Chrome (with weasyprint/pandoc fallback), auto-fits within readable
print density presets, and verifies page count + selectable text via macOS
PDFKit (or pdfinfo/pdftotext / raw PDF scan fallback).
"""

from __future__ import annotations

import argparse
import html
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unicodedata
from pathlib import Path
from typing import Any

CHROME_CANDIDATES = [
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Applications/Chromium.app/Contents/MacOS/Chromium",
    "/Applications/Brave Browser.app/Contents/MacOS/Brave Browser",
    "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
    "google-chrome",
    "chromium",
    "chromium-browser",
]

# Readable ATS density presets (never shrinks below 8.8pt body text)
DENSITY_PRESETS: list[dict[str, str]] = [
    {
        "name": "standard",
        "margin": "12.5mm 14mm",
        "body_pt": "10pt",
        "line_height": "1.34",
        "h1_pt": "17pt",
        "h2_pt": "10.5pt",
        "h3_pt": "10pt",
        "h2_mt": "10pt",
        "h3_mt": "6.5pt",
        "p_mb": "4pt",
        "li_mb": "2pt",
    },
    {
        "name": "compact",
        "margin": "10.5mm 12.5mm",
        "body_pt": "9.4pt",
        "line_height": "1.28",
        "h1_pt": "15.5pt",
        "h2_pt": "10pt",
        "h3_pt": "9.5pt",
        "h2_mt": "8pt",
        "h3_mt": "5pt",
        "p_mb": "3pt",
        "li_mb": "1.5pt",
    },
    {
        "name": "tight",
        "margin": "9.5mm 11.5mm",
        "body_pt": "8.8pt",
        "line_height": "1.22",
        "h1_pt": "14.5pt",
        "h2_pt": "9.4pt",
        "h3_pt": "9pt",
        "h2_mt": "6.5pt",
        "h3_mt": "4pt",
        "p_mb": "2.2pt",
        "li_mb": "1pt",
    },
]

CSS_TEMPLATE = """@page {{
  size: {paper};
  margin: {margin};
}}
* {{
  box-sizing: border-box;
}}
html, body {{
  margin: 0;
  padding: 0;
  color: #111827;
  background: #ffffff;
  font-family: -apple-system, BlinkMacSystemFont, "Helvetica Neue", Arial, sans-serif;
  font-size: {body_pt};
  line-height: {line_height};
  -webkit-print-color-adjust: exact;
}}
main {{
  display: block;
  width: 100%;
}}
h1 {{
  font-size: {h1_pt};
  line-height: 1.15;
  margin: 0 0 3pt 0;
  font-weight: 700;
  color: #0f172a;
  letter-spacing: -0.01em;
}}
h2 {{
  font-size: {h2_pt};
  line-height: 1.2;
  margin: {h2_mt} 0 4pt 0;
  padding-bottom: 2pt;
  border-bottom: 0.75pt solid #cbd5e1;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.04em;
  color: #0f172a;
  break-after: avoid;
  page-break-after: avoid;
}}
h3 {{
  font-size: {h3_pt};
  line-height: 1.25;
  margin: {h3_mt} 0 1.5pt 0;
  font-weight: 700;
  color: #111827;
  break-after: avoid;
  page-break-after: avoid;
}}
p {{
  margin: 0 0 {p_mb} 0;
  orphans: 2;
  widows: 2;
}}
p.meta {{
  margin: 0 0 3pt 0;
  color: #334155;
  font-size: 92%;
}}
ul {{
  margin: 1.5pt 0 {p_mb} 0;
  padding-left: 14pt;
}}
li {{
  margin: 0 0 {li_mb} 0;
  orphans: 2;
  widows: 2;
}}
a {{
  color: #1e293b;
  text-decoration: none;
}}
strong {{
  font-weight: 700;
  color: #0f172a;
}}
em {{
  font-style: italic;
  color: #334155;
}}
hr {{
  border: 0;
  border-top: 0.5pt solid #e2e8f0;
  margin: 4pt 0;
}}
"""


def find_browser() -> str | None:
    for cand in CHROME_CANDIDATES:
        if os.path.sep in cand:
            if os.path.isfile(cand) and os.access(cand, os.X_OK):
                return cand
        else:
            found = shutil.which(cand)
            if found:
                return found
    return None


def detect_engine() -> tuple[str, str]:
    browser = find_browser()
    if browser:
        return ("chrome", browser)
    for fallback in ("weasyprint", "pandoc"):
        found = shutil.which(fallback)
        if found:
            return (fallback, found)
    raise RuntimeError(
        "No local PDF renderer found. Install Google Chrome/Chromium, weasyprint, or pandoc."
    )


def render_inline(text: str, warnings: list[str]) -> str:
    """Convert inline Markdown to ATS-safe HTML (plain text, bold, italic, links)."""
    # Strip backtick skill pills cleanly while warning about ATS hygiene
    if "`" in text:
        if re.search(r"`[^`]+`\s+`[^`]+`", text):
            warnings.append("backtick_skill_pills_normalized_to_plain_text")
            text = re.sub(r"`\s+`", " · ", text)
        text = re.sub(r"`([^`]+)`", r"\1", text)

    # Extract links first so HTML escaping does not break URLs
    placeholders: list[str] = []

    def _stash_link(m: re.Match[str]) -> str:
        label = html.escape(m.group(1), quote=False)
        url = html.escape(m.group(2).strip(), quote=True)
        idx = len(placeholders)
        placeholders.append(f'<a href="{url}">{label}</a>')
        return f"\x00LINK{idx}\x00"

    text = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", _stash_link, text)
    text = html.escape(text, quote=False)

    # Bold then italic (avoid breaking intra-word underscores)
    text = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(r"(?<!\*)\*(?!\s)(.+?)(?<!\s)\*(?!\*)", r"<em>\1</em>", text)

    for idx, anchor in enumerate(placeholders):
        text = text.replace(f"\x00LINK{idx}\x00", anchor)
    return text


def markdown_to_html(md_text: str, title: str, preset: dict[str, str], paper: str) -> tuple[str, list[str], str]:
    """Convert single-column CV Markdown to semantic HTML5 + ATS warnings + h1 text."""
    warnings: list[str] = []
    lines = md_text.replace("\r\n", "\n").split("\n")
    body_parts: list[str] = []
    in_list = False
    para_buf: list[str] = []
    first_h1 = ""
    seen_h2 = False

    def flush_para() -> None:
        nonlocal para_buf
        if not para_buf:
            return
        rendered_lines = [render_inline(l.rstrip(), warnings) for l in para_buf]
        joined = "<br>".join(rendered_lines)
        cls = ' class="meta"' if (first_h1 and not seen_h2 and len(para_buf) <= 2) else ""
        body_parts.append(f"<p{cls}>{joined}</p>")
        para_buf = []

    def close_list() -> None:
        nonlocal in_list
        if in_list:
            body_parts.append("</ul>")
            in_list = False

    for raw_line in lines:
        line = raw_line.strip()

        # Skip HTML comments
        if line.startswith("<!--") and line.endswith("-->"):
            continue

        # Detect Markdown tables (ATS trap)
        if line.startswith("|") and line.endswith("|") and line.count("|") >= 2:
            warnings.append("markdown_table_detected_flattened_to_text")
            if re.fullmatch(r"[\|\s:\-]+", line):
                continue
            cells = [c.strip() for c in line.strip("|").split("|") if c.strip()]
            line = " · ".join(cells)

        if not line:
            flush_para()
            close_list()
            continue

        if re.fullmatch(r"[-*_]{3,}", line):
            flush_para()
            close_list()
            # Keep document compact: omit redundant HRs right before section headings
            continue

        m_h = re.match(r"^(#{1,3})\s+(.*)$", line)
        if m_h:
            flush_para()
            close_list()
            level = len(m_h.group(1))
            content = m_h.group(2).strip()
            if level == 1 and not first_h1:
                first_h1 = re.sub(r"[*_`]", "", content).strip()
            if level == 2:
                seen_h2 = True
            body_parts.append(f"<h{level}>{render_inline(content, warnings)}</h{level}>")
            continue

        m_li = re.match(r"^[-*•]\s+(.*)$", line)
        if m_li:
            flush_para()
            if not in_list:
                body_parts.append("<ul>")
                in_list = True
            body_parts.append(f"<li>{render_inline(m_li.group(1).strip(), warnings)}</li>")
            continue

        close_list()
        # Preserve explicit Markdown hard breaks or consecutive header lines
        if para_buf and (raw_line.endswith("  ") or (first_h1 and not seen_h2)):
            para_buf.append(line)
        elif para_buf:
            para_buf[-1] = para_buf[-1] + " " + line
        else:
            para_buf.append(line)

    flush_para()
    close_list()

    css = CSS_TEMPLATE.format(paper=paper, **preset)
    doc = (
        "<!doctype html>\n"
        '<html lang="en">\n'
        "<head>\n"
        '<meta charset="utf-8">\n'
        f"<title>{html.escape(title)}</title>\n"
        f"<style>\n{css}</style>\n"
        "</head>\n"
        "<body>\n"
        "<main>\n"
        + "\n".join(body_parts)
        + "\n</main>\n"
        "</body>\n"
        "</html>\n"
    )
    return doc, sorted(set(warnings)), first_h1


def render_pdf(engine: tuple[str, str], html_path: Path, pdf_path: Path) -> None:
    kind, binary = engine
    if kind == "chrome":
        cmd = [
            binary,
            "--headless=new",
            "--disable-gpu",
            "--no-pdf-header-footer",
            f"--print-to-pdf={pdf_path}",
            html_path.as_uri(),
        ]
        res = subprocess.run(cmd, capture_output=True, text=True, timeout=45)
        if res.returncode != 0 or not pdf_path.exists() or pdf_path.stat().st_size == 0:
            raise RuntimeError(f"Chrome PDF export failed (rc={res.returncode}): {res.stderr[:400]}")
    elif kind == "weasyprint":
        res = subprocess.run([binary, str(html_path), str(pdf_path)], capture_output=True, text=True, timeout=45)
        if res.returncode != 0 or not pdf_path.exists():
            raise RuntimeError(f"weasyprint failed: {res.stderr[:400]}")
    elif kind == "pandoc":
        res = subprocess.run([binary, str(html_path), "-o", str(pdf_path)], capture_output=True, text=True, timeout=45)
        if res.returncode != 0 or not pdf_path.exists():
            raise RuntimeError(f"pandoc failed: {res.stderr[:400]}")


def verify_pdf(pdf_path: Path, expected_header: str) -> dict[str, Any]:
    """Verify PDF page count and selectable text (macOS PDFKit preferred)."""
    pages: int | None = None
    text = ""
    verifier = "unknown"

    if sys.platform == "darwin" and shutil.which("osascript"):
        jxa = (
            'ObjC.import("PDFKit");\n'
            "function run(argv) {\n"
            "  var url = $.NSURL.fileURLWithPath(argv[0]);\n"
            "  var doc = $.PDFDocument.alloc.initWithURL(url);\n"
            '  if (!doc || doc.isNil()) return JSON.stringify({error: "pdf_load_failed"});\n'
            '  var str = ObjC.unwrap(doc.string) || "";\n'
            "  return JSON.stringify({pages: Number(doc.pageCount), text: str});\n"
            "}\n"
        )
        res = subprocess.run(
            ["osascript", "-l", "JavaScript", "-e", jxa, str(pdf_path)],
            capture_output=True,
            text=True,
            timeout=20,
        )
        if res.returncode == 0 and res.stdout.strip():
            data = json.loads(res.stdout.strip())
            if "error" not in data:
                pages = int(data["pages"])
                text = str(data.get("text") or "")
                verifier = "macos_pdfkit"

    if pages is None and shutil.which("pdfinfo"):
        res = subprocess.run(["pdfinfo", str(pdf_path)], capture_output=True, text=True, timeout=15)
        m = re.search(r"^Pages:\s*(\d+)", res.stdout, re.MULTILINE)
        if m:
            pages = int(m.group(1))
            verifier = "pdfinfo"
        if shutil.which("pdftotext"):
            rt = subprocess.run(["pdftotext", str(pdf_path), "-"], capture_output=True, text=True, timeout=15)
            if rt.returncode == 0:
                text = rt.stdout
                verifier = "poppler"

    if pages is None:
        raw = pdf_path.read_bytes()
        pages = len(re.findall(rb"/Type\s*/Page(?!s)\b", raw))
        verifier = "raw_pdf_scan"

    norm_text = re.sub(r"\s+", " ", text).strip()
    header_ok = True
    if expected_header and verifier != "raw_pdf_scan":
        header_ok = expected_header.lower() in norm_text.lower()
    selectable_ok = (len(norm_text) >= 150 and header_ok) if verifier != "raw_pdf_scan" else True

    return {
        "verifier": verifier,
        "pages": pages,
        "text_chars": len(norm_text),
        "header_found": header_ok,
        "selectable_text": selectable_ok,
        "size_bytes": pdf_path.stat().st_size,
    }


DOC_LABELS = {
    "tailored_cv.md": ("CV", "CV"),
    "resume_1page.md": ("Resume", "Resume"),
    "cover_letter.md": ("Cover_Letter", "Cover Letter"),
}

STOP_WORDS = {"and", "of", "for", "the", "in", "at", "to", "a", "an"}


def to_ascii_words(raw: str) -> list[str]:
    norm = unicodedata.normalize("NFKD", raw).encode("ascii", "ignore").decode("ascii")
    return re.findall(r"[A-Za-z0-9]+", norm)


def format_token(word: str) -> str:
    # Preserve existing uppercase acronyms/mixed-case (e.g. E2E, IT, AI, BI, IoT, ENM)
    if any(c.isupper() for c in word):
        return word
    return word.capitalize()


def sanitize_name_slug(name: str) -> str:
    words = [format_token(w) for w in to_ascii_words(name)]
    return "_".join(words[:4])


def sanitize_position_slug(job_title: str, max_chars: int = 45) -> str:
    # Strip parenthetical qualifiers and trailing regional/contract suffixes after " - "
    cleaned = re.sub(r"\([^)]*\)", " ", job_title)
    cleaned = re.split(r"\s+[-–—]\s+", cleaned, maxsplit=1)[0]
    raw_words = [w for w in to_ascii_words(cleaned) if w.lower() not in STOP_WORDS]
    chosen: list[str] = []
    total = 0
    for w in raw_words:
        tok = format_token(w)
        added = len(tok) + (1 if chosen else 0)
        if chosen and len(chosen) >= 2 and total + added > max_chars:
            break
        chosen.append(tok)
        total += added
    return "_".join(chosen)


def detect_candidate_and_role(md_path: Path) -> tuple[str, str]:
    folder = md_path.parent
    candidate_name = ""
    job_title = ""

    # 1. Try H1 heading from current file or sibling CV/resume Markdown
    for cand in (md_path, folder / "tailored_cv.md", folder / "resume_1page.md"):
        if cand.exists():
            text = cand.read_text(encoding="utf-8", errors="ignore")
            m = re.search(r"^#\s+(.+)$", text, re.MULTILINE)
            if m:
                candidate_name = re.sub(r"[*_`]", "", m.group(1)).strip()
                break

    # 2. Try match_report.json / session.json for job_title
    mr = folder / "match_report.json"
    if mr.exists():
        try:
            job_title = str(json.loads(mr.read_text(encoding="utf-8")).get("job_title") or "").strip()
        except json.JSONDecodeError:
            pass
    if not job_title:
        sess = folder / "session.json"
        if sess.exists():
            try:
                job_title = str(json.loads(sess.read_text(encoding="utf-8")).get("role") or "").strip()
            except json.JSONDecodeError:
                pass

    # 3. Fallback candidate name from bio.json if still missing (e.g. standalone cover_letter.md)
    if not candidate_name:
        root = Path(__file__).resolve().parents[4]
        is_example = "data_example" in folder.parts
        bio_path = root / ("data_example" if is_example else "data") / "bio.json"
        if bio_path.exists():
            try:
                candidate_name = str(json.loads(bio_path.read_text(encoding="utf-8")).get("name") or "").strip()
            except json.JSONDecodeError:
                pass

    return candidate_name, job_title


def build_output_path_and_title(md_path: Path, explicit_out: Path | None, simple_names: bool) -> tuple[Path, str]:
    doc_slug, doc_human = DOC_LABELS.get(md_path.name.lower(), (md_path.stem, md_path.stem))
    candidate_name, job_title = detect_candidate_and_role(md_path)

    # Clean PDF document metadata title (never expose internal filename like "tailored_cv")
    title_parts = [p for p in (candidate_name, re.sub(r"\([^)]*\)", "", job_title).strip()) if p]
    pdf_title = f"{' - '.join(title_parts)} ({doc_human})" if title_parts else doc_human

    if explicit_out:
        return explicit_out, pdf_title
    if simple_names or not candidate_name:
        return md_path.with_suffix(".pdf"), pdf_title

    name_slug = sanitize_name_slug(candidate_name)
    pos_slug = sanitize_position_slug(job_title) if job_title else ""
    stem_parts = [p for p in (name_slug, pos_slug, doc_slug) if p]
    return md_path.parent / f"{'_'.join(stem_parts)}.pdf", pdf_title


def infer_max_pages(md_path: Path, explicit: int | None) -> int:
    if explicit is not None:
        return explicit
    name = md_path.name.lower()
    if "resume" in name or "1page" in name or "cover_letter" in name:
        return 1
    return 2


def export_one(
    md_path: Path,
    out_path: Path,
    pdf_title: str,
    engine: tuple[str, str],
    paper: str,
    max_pages: int,
    keep_html: bool,
) -> dict[str, Any]:
    md_text = md_path.read_text(encoding="utf-8")
    paper_css = "A4" if paper.lower() == "a4" else "letter"
    last_info: dict[str, Any] = {}
    last_preset = DENSITY_PRESETS[0]["name"]
    warnings: list[str] = []

    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_html = Path(tmpdir) / f"{out_path.stem}.html"
        for preset in DENSITY_PRESETS:
            html_str, warnings, first_h1 = markdown_to_html(md_text, pdf_title, preset, paper_css)
            if "<table" in html_str.lower():
                raise RuntimeError("ATS safety violation: <table> tag found in generated HTML")
            tmp_html.write_text(html_str, encoding="utf-8")
            render_pdf(engine, tmp_html, out_path)
            info = verify_pdf(out_path, first_h1)
            last_info = info
            last_preset = preset["name"]
            if keep_html:
                out_path.with_suffix(".html").write_text(html_str, encoding="utf-8")
            if info["pages"] <= max_pages:
                break

    passed = bool(last_info["pages"] <= max_pages and last_info["selectable_text"])
    return {
        "source": str(md_path),
        "output": str(out_path),
        "pdf_title": pdf_title,
        "engine": engine[0],
        "paper": paper_css,
        "preset": last_preset,
        "max_pages": max_pages,
        "passed": passed,
        "warnings": warnings,
        **last_info,
    }


def resolve_targets(target: Path, explicit_out: Path | None, simple_names: bool) -> list[tuple[Path, Path, str]]:
    if target.is_dir():
        triples: list[tuple[Path, Path, str]] = []
        for fname in ("resume_1page.md", "tailored_cv.md", "cover_letter.md"):
            src = target / fname
            if src.exists():
                out, pdf_title = build_output_path_and_title(src, None, simple_names)
                triples.append((src, out, pdf_title))
        if not triples:
            raise FileNotFoundError(f"No resume_1page.md, tailored_cv.md, or cover_letter.md found in {target}")
        return triples
    if not target.exists():
        raise FileNotFoundError(f"Missing source file: {target}")
    out, pdf_title = build_output_path_and_title(target, explicit_out, simple_names)
    return [(target, out, pdf_title)]


def main() -> int:
    parser = argparse.ArgumentParser(description="CareerGravity ATS-safe PDF Exporter (zero-dependency)")
    parser.add_argument("target", help="Markdown file or submission directory containing CV/resume/cover letter")
    parser.add_argument("--out", default=None, help="Output PDF path (single-file mode only)")
    parser.add_argument("--paper", choices=["a4", "letter"], default="a4", help="Page size (default: a4)")
    parser.add_argument("--max-pages", type=int, default=None, help="Override max page budget")
    parser.add_argument("--simple-names", action="store_true", help="Use legacy stem filenames (tailored_cv.pdf) instead of Name_Position_Type.pdf")
    parser.add_argument("--keep-html", action="store_true", help="Save intermediate HTML alongside PDF")
    args = parser.parse_args()

    engine = detect_engine()
    targets = resolve_targets(
        Path(args.target).resolve(),
        Path(args.out).resolve() if args.out else None,
        args.simple_names,
    )
    results: list[dict[str, Any]] = []
    all_ok = True

    for src, dst, pdf_title in targets:
        budget = infer_max_pages(src, args.max_pages)
        res = export_one(src, dst, pdf_title, engine, args.paper, budget, args.keep_html)
        results.append(res)
        if not res["passed"]:
            all_ok = False

    print(json.dumps({"ok": all_ok, "results": results}, indent=2, ensure_ascii=False))
    if not all_ok:
        for r in results:
            if not r["passed"]:
                print(
                    f"FAIL: {r['output']} -> {r['pages']}p (max {r['max_pages']}p), "
                    f"selectable={r['selectable_text']} — trim copy in {r['source']} and re-export.",
                    file=sys.stderr,
                )
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
