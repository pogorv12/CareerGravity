---
name: folder-management
description: >-
  Submission directory layout, slug rules, canonical compact (<35-line)
  README.md template with relative links, and automatic data/tracker.csv
  application conversion logging.
---

# Folder Management Skill

## Layout & Naming
- **Candidate Library & Tracking:** `data/bio.json` + `data/enrichments.json` | `data/tracker.csv` | `data/source_cvs/` (Ingest Mode only)
- **Inbound Profiles:** `profiles/linkedin_profile_YYYYMMDD/` (inbound personal branding packages)
- **Application Pipeline Lifecycle:**
  - `applications/prepared/<company>_<role>_YYYYMMDD/`: Stage 2 newly packaged applications ready for review & QA (inbox)
  - `applications/submitted/<company>_<role>_YYYYMMDD/`: Active applications submitted to portals / recruiters (Stage 3 QA PDFs & Stage 4 Interview Prep)
  - `applications/archive/<company>_<role>_YYYYMMDD/`: Closed, rejected, ghosted, or auto-archived stale applications (>30 days prepared)
  - **Contents per application folder:**
    - **Default (Stage 2):** `README.md`, `tailored_cv.md`, `resume_1page.md`, `cover_letter.md`, `outreach_kit.md`, `match_report.json`, `jd_source.md`
    - **Conditional / On-Demand:** `session.json` *(if Gate 1 Q&A occurred)*, `<First>_<Last>_<Position>_CV.pdf`, `<First>_<Last>_<Position>_Resume.pdf`, `<First>_<Last>_<Position>_Cover_Letter.pdf` *(Stage 3 `submission-qa` auto-named PDFs)*, `compensation_benchmark.md`, `interview_war_room.md` *(Stage 4 `interview-prep`)*
- **Slug:** lowercase `[a-z0-9_]`, collapse/strip `_`, max 60 chars before `_YYYYMMDD`, truncate long roles to ~3 significant words; append `_v2`, `_v3` on same-day reruns (e.g. `stripe_product_manager_20260828_v2`).

## Automatic Housekeeping (30-Day Auto-Archive)
Prepared applications left unsubmitted after 30 days are automatically archived to keep `applications/prepared/` an active actionable inbox:
- **Routine:** `python3 .agents/skills/folder_management/scripts/archive_stale.py [--days 30] [--quiet] [--dry-run]`
- **Action:** Moves matching folders from `applications/prepared/<slug>` to `applications/archive/<slug>` and updates `data/tracker.csv` (`status=archived`, `notes` tagged with `auto-archived (>30d prepared)`).
- **Execution:** Runs automatically and silently before Stage 2 submission packaging.

## Canonical `README.md` Template (<35 lines)
Always use **relative markdown links** (`[tailored_cv.md](tailored_cv.md)`) — NEVER absolute `/Users/...` or `file://` paths. Keep total rendered file **<35 lines** (enforced by `audit_submission.py`).

```markdown
# Application: {Job Title} @ {Company}
**Date:** YYYY-MM-DD | **Location:** {Location} | **Match Score:** {XX}/100 ({Band}) | **Archetype:** `{archetype}`

## Files & Checklist
- [ ] [tailored_cv.md](tailored_cv.md) — QA audited, ≤2 pages (750–900w) & ATS keywords
- [ ] [resume_1page.md](resume_1page.md) — confirm ≤500 words / exact 1 page
- [ ] [cover_letter.md](cover_letter.md) — confirm 220–300 words & personalise greeting if known
- [ ] [outreach_kit.md](outreach_kit.md) — send recruiter email / LinkedIn note & prep ATS answers
- [ ] Run `submission-qa` (audit + PDFs), submit ([jd_source.md](jd_source.md)) & update [tracker](../../../data/tracker.csv)

## Executive Match Summary
- **Strong Points:** {2–3 concise strengths}
- **Hiring-Manager Risks:** {2–3 candid weak points}
- **Key Gaps & Mitigations:** {concise list; details in [match_report.json](match_report.json)}
- **Interview Prep:** {top 2–3 study topics}

## Enrichments & Emphasis
- **Gaps Addressed (Q&A):** {topics answered / pre-answered from library}
- **Positioning Emphasis:** {1–2 line narrative angle}
```

## Application Conversion Tracker (`data/tracker.csv`)
**Auto-append one row whenever a submission is packaged** (create with header if missing; append via `write_file` `Append: true` or targeted `edit_file` — never overwrite existing rows):

```csv
date,company,role,archetype,match_score,channel,outreach_sent,status,reply_days,interview_stage,notes
```

- **Packaging Defaults:** `date` (`YYYY-MM-DD`), `company` & `role` (CSV-quoted if containing commas), `archetype` (`MatchReport.selected_archetype`), `match_score` (numeric), `channel` (`direct_email` if JD has recruiter email else `portal`; valid: `portal|direct_email|linkedin|referral|agency|other`), `outreach_sent` (`no`; later `email|linkedin|both`), `status` (`packaged`; later `applied|replied|interviewing|offer|rejected|withdrawn|ghosted`), `reply_days` (blank until human reply), `interview_stage` (`none`; later `screen|hm|technical|panel|final|offer`), `notes` (`<folder_slug>; <recommendation or short note>`).
- **Status Updates:** Update matching row in place via `edit_file` when user reports applying, sending outreach, or receiving replies/interviews.
