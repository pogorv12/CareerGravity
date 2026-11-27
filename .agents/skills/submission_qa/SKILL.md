---
name: submission-qa
description: >-
  Stage 3 independent QA gate & local ATS PDF exporter: runs deterministic
  audit_submission.py (clichés, word/char caps, chronology, ATS traps,
  unverified frameworks), fresh-context adversarial grounding verification
  against data/bio.json, and zero-API Chrome/PDFKit export_pdf.py.
---

# Submission QA & ATS PDF Export Skill (Stage 3)

**Recommended Model:** **Tier 1 (Flash)** in a **fresh chat** or via a fresh `Model: "flash"` subagent — eliminates author confirmation bias at minimal token cost.

**Triggers:** *"Audit and export [folder]"*, *"QA [folder]"*, *"Export PDFs for [folder]"*, or auto-invoked after Stage 2 packaging.

---

## Step 1 — Deterministic Automated Lint (`audit_submission.py`)
Run via `run_command`:
```bash
python3 .agents/skills/submission_qa/scripts/audit_submission.py <submission_folder>
```
Checks automatically (zero external dependencies):
- Required files & hard caps: `tailored_cv.md` (≤920w), `resume_1page.md` (≤515w), `cover_letter.md` (≤315w), `outreach_kit.md` (≤480w, LinkedIn note ≤280 chars, HM DM ≤110w, follow-up ≤50w), `README.md` (<35 lines), `match_report.json` (≤5,120 bytes & valid JSON).
- Banned AI cliché openers, LLM buzzword tells (`delve`, `rigor`, `seamless`, `elevate`, `uniting`, `bridging`, `leverage`, `robust`, `actionable`, `rule-governed`, etc.), defensive gap phrasing, and **LLM punctuation tells** (zero em-dashes `—` / en-dashes `–`, zero semicolons `;`, zero curly quotes `’`/`“`/`”` or middle dots `·` — plain ASCII `-`, `'`, `"`, `|` only).
- ATS traps (Markdown tables, inline backtick skill pills), relative-only repo links (no `file:///` or `/Users/...`), and strict reverse-chronological date ordering.
- Unverified buzzword/framework watchlist (`ITIL`, `GDPR`, `OLA`, `Kanban`, `RACI`, `S&OP`, `Power Query`, `CAPEX`, `OPEX`, `multi-terabyte`, `ServiceNow`, `ISO`, etc.) checked dynamically against `bio.json` + `enrichments.json` `answer` text, plus known `enrichment_notes` attribution traps.

---

## Step 2 — Independent Adversarial Grounding Check (Fresh Context)
Read `data/bio.json` (or `data_example/bio.json` when auditing `data_example/`), matched `enrichments.json` `answer` text, and the 4 candidate documents (`tailored_cv.md`, `resume_1page.md`, `cover_letter.md`, `outreach_kit.md`). Audit EVERY:
1. **Proper noun, tool, platform & acronym** — confirm explicit presence in `bio.json` or enrichment `answer` text (never `tags[]`).
2. **Tool-to-role attribution & `enrichment_notes` guardrails** — confirm tools/metrics are attached to the **exact** verified role/project (e.g., never attach `Power BI`/`Tableau` to `UAVLAS`, never claim unmeasured latency/uptime on `checkprice.app`, never claim YC funding for `Oqupied`).
3. **Domain boundaries, job titles, dates & numeric metrics** — confirm verbatim accuracy (no rounding up, no Telecom disguised as Enterprise GBS IT, no solo project disguised as corporate enterprise team).
4. **Contact routing & work authorization** — confirm match to target geography in `contact_routing_rules` / `work_authorization`.

---

## Step 3 — Fix Violations & Re-Verify
For ANY error from Step 1 or Step 2, patch the affected `.md` file(s) directly via `edit_file` (deleting or rewriting ungrounded claims using ONLY verified library facts; trimming copy if over word/page caps), then re-run `audit_submission.py` until `"ok": true`.

---

## Step 4 — ATS-Safe Local PDF Export (`export_pdf.py`)
Run via `run_command` (zero external APIs; macOS headless Chrome primary, `weasyprint`/`pandoc` fallback; macOS `PDFKit` verification):
```bash
# Export CV (<=2p), Resume (exact 1p), and Cover Letter (exact 1p) in one command:
python3 .agents/skills/submission_qa/scripts/export_pdf.py <submission_folder>

# Single file or US Letter:
python3 .agents/skills/submission_qa/scripts/export_pdf.py <submission_folder>/tailored_cv.md --paper letter
```
- **Recruiter-Ready Filenames & Clean Metadata (Automatic):** Keeps internal `.md` source names fixed while exporting upload-ready ASCII PDFs named `<First>_<Last>_<Position>_CV.pdf`, `<First>_<Last>_<Position>_Resume.pdf`, and `<First>_<Last>_<Position>_Cover_Letter.pdf` (auto-derived from `# Name` + `match_report.json` `job_title`, dropping words like `tailored` / `1page` and setting clean PDF `<title>` metadata).
- **Enforced ATS Invariants:** Single-column linear HTML5/CSS3 (zero tables/columns/icons), selectable system sans-serif font, `break-after: avoid` on headings, adaptive density presets (`standard` -> `compact` -> `tight`, floor `8.8pt` / `9.5mm`).
- **Hard Overflow Gate:** If `tight` still exceeds `max_pages` (`Resume` = 1p, `CV` <= 2p, `Cover Letter` = 1p), trim copy in the source `.md` (never shrink fonts below floor) and re-run both scripts.
- **Selectable Text Gate:** Confirms `PDFKit` extracted text >=150 chars AND candidate `# Name` matches verbatim.

---

## Step 5 — Report Concise PASS/FAIL Summary
Print a compact audit table: File | Words | Grounding (`PASS/FIXED`) | PDF Pages & Selectable Text (`PASS/SKIPPED`) | Fixes Made.
