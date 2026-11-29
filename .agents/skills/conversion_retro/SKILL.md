---
name: conversion-retro
description: >-
  Stage 5 monthly conversion retrospective: runs deterministic tracker_stats.py
  on data/tracker.csv, compares converting vs stalled submissions, and proposes
  3 concrete, grounded improvements to bio.json archetypes, writing guidelines,
  or outreach templates.
---

# Application Conversion Retro Skill (Stage 5)

**Recommended Model:** **Tier 3 (Gemini Pro / Claude Opus)** fed deterministic Python stats (minimal token footprint).
**Triggers:** *"Run conversion retro"*, *"Analyze my application tracker"*, *"Why aren't applications converting?"*.

## 1. Deterministic Metrics First (`tracker_stats.py`)
Run via `run_command`:
```bash
python3 .agents/skills/conversion_retro/scripts/tracker_stats.py
```
Inspect exact counts, `reply_rate_pct`, `interview_rate_pct`, and `avg_reply_days` sliced by:
- `archetype` (`service_delivery_itbp`, `data_bi_performance_lead`, `engineering_team_manager`, `solutions_presales_architect`)
- `match_score` band (`80-100`, `65-79`, `50-64`, `<50`)
- `channel` (`portal` vs `direct_email` vs `linkedin` vs `referral`)
- `outreach_sent` (`no` vs `email` vs `linkedin` vs `both`)

**Data Hygiene Check:** If `rows_missing_archetype > 0` or rows are stuck in `packaged`, surface them first and ask the user to update real statuses/archetypes in `data/tracker.csv` before drawing strong conclusions.

## 2. Qualitative Pattern Diagnosis
Read `match_report.json` + `tailored_cv.md` headers/summaries + `outreach_kit.md` from up to **10 recent applied submissions** in `applications/submitted/` (prioritizing contrasting pairs: interviews/replies vs ghosted/rejected). Compare:
- Which `role_archetype` headline + lead recent role generates screens?
- Does `outreach_sent != no` outperform passive portal uploads?
- Are specific `recruiter_screen_risks` (e.g., `domain_shift`, `recency_timeline`, `language_location_visa`) consistently stalling callbacks?
- Are `Stretch (<65)` applications consuming effort without replies?

## 3. Actionable Output (Keep Crisp — Max 3 Concrete Edits)
Output a concise executive retro report directly in chat (or save to `applications/archive/retro_YYYYMMDD.md` if requested):
1. **Conversion Funnel Table** (exact numbers from `tracker_stats.py`).
2. **Top 3 Bottlenecks Diagnosed** (evidence-backed from real folders).
3. **3 Concrete Proposed Changes** (ask user confirmation before editing):
   - e.g., sharpening a `role_archetype` `headline_template` in `data/bio.json` (strictly grounded),
   - tightening a `writing_guidelines` hook or `outreach_kit` email angle,
   - raising or lowering the Gate 1 `Go` score threshold / target channel mix.
