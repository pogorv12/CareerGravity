# CareerGravity — Project Rules

## Purpose
Skill-driven job application system inside Antigravity IDE (zero external setup, no `pip install`).
`data/bio.json` (career profile, `role_archetypes`, contact routing, work authorization) and `data/enrichments.json` (tagged Q&A enrichments) are the single source of truth.

## Pipeline Triggers (Read `.agents/skills/pipeline/SKILL.md` for routing & Model Tiers)
- **Stage 0 Job Scout (Fast / Flash):** *"Scout jobs [location]"*, *"Check LinkedIn for jobs"*, or *"Top 3 picks"* → `.agents/skills/job_scout/SKILL.md` (read-only discovery & shortlisting; supports `/schedule`).
- **Stage 1 Triage (Fast / Flash):** *"Triage [URL/JD]"* or *"Quick check [URL/JD]"* — Gate 1 Go/No-Go only, zero files written.
- **Stage 2 Apply Pack (Pro / Opus / Sonnet):** *"Apply for [Company] / [Role]"*, *"Go — [archetype]"*, or any pasted JD/URL when `data/bio.json` exists.
- **Stage 3 QA & Export (Fresh Flash):** *"Audit and export [folder]"* / *"QA [folder]"* → `.agents/skills/submission_qa/SKILL.md`.
- **Stage 4 Interview Prep (Pro High / Opus + web):** *"Interview prep [folder]"* / *"Comp benchmark [folder]"* → `.agents/skills/interview_prep/SKILL.md`.
- **Stage 5 Conversion Retro (Pro / Opus):** *"Run conversion retro"* → `.agents/skills/conversion_retro/SKILL.md`.
- **Ingest Mode:** *"Initialize library"*, *"Ingest CVs"*, a new CV, or missing `data/bio.json` → `.agents/skills/candidate_library/SKILL.md`.
- **Inbound LinkedIn:** *"Optimize LinkedIn"* → `.agents/skills/linkedin_optimizer/SKILL.md`.

## Hard Invariants
- **Zero Fabrication:** Never invent skills, tools, platforms, frameworks, standards, certs, or metrics absent from `data/bio.json` or verified enrichment `answer` text (`tags[]` are retrieval keys only). Honor all `experience[].enrichment_notes` guardrails. *(Details: `matching`, `writing-guidelines`, `submission-qa`.)*
- **Domain Integrity:** Never mix distinct domains (Telecom NPO vs Enterprise IT/GBS, Analytics/BI vs Data Engineering/MDM, Solo Startup vs Corporate ERP/ITSM).
- **Bio Sync & Union Merge:** Never overwrite `data/bio.json` from scratch. Append new Q&A answers via targeted `edit_file` to `data/enrichments.json` (never rewriting `data/bio.json`). Sync factual CV/submission profile edits immediately to `data/bio.json` and refresh `updated_at`, unless user says `"only update this file"`, `"don't update the library"`, or `"submission only"`.
- **No Live Source-CV Scan on Apply:** Never scan `data/source_cvs/` during normal applications.
- **Privacy & Security:** Never log API keys or commit `.env`. Never commit real contact data or secrets to public repositories.
- **Relative Repo Links Only:** Never write absolute `/Users/...` or `file://` paths inside committed repository or submission Markdown files (`file://` links are for chat replies only).
- **Skill & Rule Hygiene:** Keep `GEMINI.md` concise (~35–45 lines), enforce single-home deduplication, and use current tool names (`read_file`, `write_file`, `edit_file`, `run_command`, `browser`, `search_web`, `invoke_subagent`).

## Workspace Rules (`.agents/rules/`)
- `writing-voice.md` (`always_on`): Plain-spoken senior peer voice, anti-AI-tell punctuation/cliché bans, and ATS-clean Markdown formatting across all candidate-facing copy.
- `folder-and-tracker.md` (`model_decision`): Application lifecycle layout (`prepared`/`submitted`/`archive`), `profiles/`, slug rules, `<35`-line `README.md`, `.agents/scripts/archive_stale.py`, and `data/tracker.csv` logging.

## Skill Directory (`.agents/skills/`)
| Skill | Single-Home Scope |
|---|---|
| `pipeline` | 1-line triggers, Model Routing table, Ingest Mode, Apply Fast Path & stage routing |
| `job_scout` | Stage 0 proactive LinkedIn job scouting (`browser`), blocker filtering, `scout_seen.json` dedup & Top 3 shortlisting |
| `candidate_library` | `data/bio.json` & `data/enrichments.json` schemas, archetypes, cross-platform CV extraction (`library_cli.py`), selective context & sync |
| `matching` | URL Fetch Ladder, `JDData` extraction, skeptical scoring, Zero Fabrication, screen risks, Gate 1 Triage & slim ≤5 KB `match_report.json` |
| `writing_guidelines` | Grounded high-converting Stage 2 specs for `tailored_cv.md`, `resume_1page.md`, `cover_letter.md` & `outreach_kit.md` |
| `submission_qa` | Stage 3 deterministic linter (`audit_submission.py`), fresh-context grounding check & local ATS PDF export (`export_pdf.py`) |
| `interview_prep` | Stage 4 on-demand live-sourced `compensation_benchmark.md` (`search_web`) & risk-targeted `interview_war_room.md` |
| `conversion_retro` | Stage 5 conversion analytics (`tracker_stats.py`) & monthly funnel optimization retro |
| `linkedin_optimizer` | Inbound LinkedIn revamp aligned to `role_archetypes` & hard character-limit gates |
