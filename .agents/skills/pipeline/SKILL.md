---
name: pipeline
description: >-
  CareerGravity master orchestrator with 1-line triggers and Model Routing:
  Stage 0 Job Scout, Stage 1 Triage, Stage 2 Apply Pack, Stage 3 QA & PDF
  Export (submission-qa), Stage 4 Interview Prep & Live Comp, Stage 5
  Conversion Retro, Ingest Mode, and LinkedIn Optimization.
---

# CareerGravity Pipeline

Runs inside Antigravity IDE — zero external setup, no `pip install`. Enforces `GEMINI.md` invariants (Zero Fabrication, Domain Integrity, Bio Sync, Relative Repo Links).

## 1-Line Triggers & Model Routing

| Stage / Mode | 1-Line User Triggers | Recommended Chat Model | Subagent / CLI Offloading |
|---|---|---|---|
| **Stage 0 — Job Scout** | *"Scout jobs [location]"*, *"Check LinkedIn for jobs"*, *"Top 3 picks"* | **Tier 1 (Flash)** | `browser` (`flash`) + `library_cli.py context --mode triage`; route to `.agents/skills/job_scout/SKILL.md` |
| **Stage 1 — Triage** | *"Triage [URL/JD]"*, *"Quick check [URL/JD]"* | **Tier 1 (Flash)** | `browser` (`flash`) for JS portals; `library_cli.py context --mode triage` |
| **Stage 2 — Apply Pack** | *"Apply [URL/JD]"*, *"Go — [archetype], answers: ..."* | **Tier 3 (Opus / Pro High)** for dream roles; **Tier 2 (Sonnet / Pro)** for volume | `library_cli.py context --mode apply` |
| **Stage 3 — QA & PDF** | *"Audit and export [folder]"* *(or auto after Stage 2)* | **Tier 1 (Flash)** *(fresh chat or subagent)* | Delegate via `invoke_subagent` (`TypeName: "self"`, `Model: "flash"`) running `submission-qa` (`audit_submission.py` + `export_pdf.py`) |
| **Stage 4 — Interview Prep** | *"Interview prep [folder]"*, *"Comp benchmark [folder]"* | **Tier 3 (Pro High / Opus)** + `search_web` | Route to `.agents/skills/interview_prep/SKILL.md` |
| **Stage 5 — Conversion Retro** | *"Run conversion retro"*, *"Analyze tracker"* | **Tier 3 (Pro / Opus)** | Route to `.agents/skills/conversion_retro/SKILL.md` (`tracker_stats.py`) |
| **Ingest Mode** | *"Initialize library"*, *"Ingest CVs"*, new CV, missing `bio.json` | **Tier 2 (Sonnet / Pro)** | Batch >5 CVs via parallel `flash` subagents using `library_cli.py extract` |
| **LinkedIn Revamp** | *"Optimize LinkedIn"* | **Tier 2/3 (Sonnet / Opus)** | Route to `.agents/skills/linkedin_optimizer/SKILL.md` |

---

## Mode A — INGEST MODE (Only on explicit ingest / new CV / missing `bio.json`)
1. Parallel `read_file`: `data/bio.json` (if present) and `.agents/skills/candidate_library/SKILL.md`. If missing, init empty schema per `candidate-library`.
2. List `data/source_cvs/` via `run_command` (`ls -la data/source_cvs/`), excluding cover letters (`*cover*`).
3. Extract CV text via `python3 .agents/skills/candidate_library/scripts/library_cli.py extract "<path>"` (`.pdf` via `read_file`). For >5 CVs, fan out batches of 3–5 CVs to parallel `Model: "flash"` subagents, then union-merge cleanly into `data/bio.json` per `candidate-library`.
4. Save `data/bio.json` (`write_file`, `Overwrite: true`, refreshed `updated_at`), run `library_cli.py validate`, print `✓ Library updated — [N] roles, [N] skills` and remind user to verify `contact_routing_rules` & `work_authorization`.

---

## Mode B — APPLY FAST PATH *(Default whenever `data/bio.json` exists)*
**Never scan `data/source_cvs/`. Never read `candidate_library/SKILL.md` on Turn 1 (use `library_cli.py context` directly).**

### Stage 1 — Parallel Load, JD Acquisition & Gate 1 Triage
1. **Turn 1 (Parallel):**
   - `read_file`: `.agents/skills/matching/SKILL.md`.
   - Acquire JD per `matching` URL Fetch Ladder (delegate Taleo/Workday/LinkedIn/Greenhouse/Lever/SuccessFactors to `browser` `Model: "flash"`, or fetch static HTML via `run_command`; file via `read_file`; pasted text as-is).
   - Run `python3 .agents/skills/candidate_library/scripts/library_cli.py context --mode triage --tags "<initial_jd_terms>"` via `run_command` (loads lean profile + archetype menu + JD-matched enrichments + `all_enrichment_topics`, skipping unused bloat).
2. Extract `JDData`, pick the closest `role_archetype`, run the **Skeptical Scoring Rubric** (`matching`), and pre-filter gap questions against `all_enrichment_topics`.
3. Display ONLY the compact **≤15-line Gate 1 Triage block** (**BEFORE writing any files**) and **STOP**:
   - **Triage-only request or `Skip`:** Stop immediately; write nothing.
   - **`Go`:** Proceed to Stage 2.

### Stage 2 — Gap Q&A, High-Conversion Drafting & Batched Packaging
1. If resuming in a new chat after Stage 1 (e.g., *"Go — [archetype], answers: ..."*), run `library_cli.py context --mode apply --archetype <id> --tags "<jd_terms>"` + parallel `read_file` of `.agents/skills/writing_guidelines/SKILL.md` and `.agents/rules/folder-and-tracker.md`. In background, run `python3 .agents/scripts/archive_stale.py --quiet` to auto-archive any prepared packs older than 30 days.
2. Ask only the capped (3–5) new high-impact `gap_questions` (if not already answered in the prompt; max 2 brief follow-ups for vague answers). Append non-empty answers via targeted `edit_file` to `data/enrichments.json` (with `tags[]` & `archetypes[]` — **never rewrite `data/bio.json`**).
3. Draft all 4 grounded lead-gen documents per `writing-guidelines` (`tailored_cv.md`, `resume_1page.md`, `cover_letter.md`, `outreach_kit.md`) using `data/bio.json` + matched enrichments + `MatchReport`.
4. **Batched Parallel Packaging (one turn):** Run `python3 .agents/scripts/archive_stale.py --quiet`, create `applications/prepared/<company>_<role>_<YYYYMMDD>/` per `.agents/rules/folder-and-tracker.md` and write in parallel:
   `tailored_cv.md`, `resume_1page.md`, `cover_letter.md`, `outreach_kit.md`, `match_report.json` (≤5 KB), `jd_source.md`, `README.md` (<35 lines, relative links only), and `session.json` *(if Q&A occurred)*. In the same turn, append one row to `data/tracker.csv`.

### Stage 3 — Independent QA Audit & ATS PDF Export (`submission-qa`)
Immediately after Stage 2 (or on user trigger *"Audit and export [folder]"*):
- **Preferred (zero author bias + low cost):** Invoke a fresh subagent (`invoke_subagent`, `TypeName: "self"`, `Model: "flash"`, Role: `"Submission QA Auditor"`) instructed to read `.agents/skills/submission_qa/SKILL.md` and run the deterministic audit (`audit_submission.py`), adversarial grounding check against `data/bio.json` & `data/enrichments.json`, inline fixes, and ATS PDF export (`export_pdf.py`) on `applications/prepared/<folder>/` (or `applications/submitted/<folder>/`).
- Print final status: `✅ Application packaged & QA verified: applications/prepared/<folder>/` | `📊 Tracker updated` | (move to `applications/submitted/<folder>/` once submitted; offer `Interview prep [folder]` once a recruiter screen is booked).

---

## Error Handling
| Situation | Action |
|---|---|
| Missing `data/bio.json` | Switch to Ingest Mode or ask user for CV |
| JD URL blocked / CAPTCHA-gated | Report failure; ask user to paste raw JD text |
| User skips a gap question | Omit / store empty; never fabricate |
| Corrupted `data/bio.json` | Run `library_cli.py validate`, warn user before modifying |
| Ambiguous company/role slug | Ask user to confirm slug |
