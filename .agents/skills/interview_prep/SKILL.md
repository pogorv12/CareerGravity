---
name: interview-prep
description: >-
  Stage 4 on-demand interview war-room & live-grounded compensation benchmark:
  run ONLY upon screening/interview invite or explicit user request. Uses live
  search_web for sourced salary bands, FX/tax math, and builds risk-targeted
  STAR prep grounded in data/bio.json.
---

# Interview War-Room & Live Compensation Benchmark Skill (Stage 4)

**Recommended Model:** **Tier 3 (Gemini Pro High / Claude Opus)** with live `search_web`.
**Triggers:** *"Interview prep for [folder]"*, *"Got an interview / screen for [folder]"*, *"Comp benchmark for [folder]"*.
**Zero Waste Rule:** Never run automatically during Stage 1/2 applications; execute ONLY on explicit request or recruiter screen/interview invite.

## 1. Parallel Context Load
Read in **one parallel turn**:
- `<folder>/jd_source.md`, `<folder>/match_report.json`, `<folder>/tailored_cv.md`
- Lean candidate profile via `python3 .agents/skills/candidate_library/scripts/library_cli.py context --mode apply --archetype <selected_archetype> --tags "<jd_terms>"`
- Run live `search_web` queries in the same turn for:
  1. Current-year regional salary guides for the exact role/seniority/city (e.g., Hays, Grafton, No Fluff Jobs, Levels.fyi, Glassdoor).
  2. Current local employee tax rates + live FX rate (e.g., EUR/HUF or target currency).
  3. Recent employer strategy/product news (e.g., recent corporate initiatives, org changes, tech stack clues).

---

## 2. Deliverable A — Live-Grounded Compensation Benchmark (`<folder>/compensation_benchmark.md`)
Write when requested OR as part of full interview prep. **Never cite salary guides from memory without live `search_web` verification.**
1. **Market Base Salary Bands (Monthly & Annual Gross):** Baseline (P25), Realistic Target (P50–P75), Upper Band (P90) in local currency + EUR/USD equivalent using live FX rate. **Include dated source URLs**; explicitly tag any extrapolated figure `[Estimate]`.
2. **Local Net Take-Home Math:** Show exact statutory deduction percentages verified for the current tax year + clean monthly/annual net table.
3. **Variable Pay & Employer Fringe Benefits:** Extract explicit JD perks (bonus %, cafeteria, equity, healthcare, mobility) + typical sector bonus benchmarks `[Estimate]` if unstated.
4. **Total Compensation (OTE) Scenarios:** Conservative, Target (Recommended), and Upper Range (Gross & Est. Net).
5. **HR Screening & Negotiation Script:** Word-for-word recruiter screening answer anchoring the target band, backed by 3–4 verified `bio.json` value justifications + fallback phrasing if pushed for a single number.

---

## 3. Deliverable B — Interview War-Room (`<folder>/interview_war_room.md`)
**Strict Zero Fabrication & Human Voice:** Every anecdote, tool, and metric MUST come verbatim from `data/bio.json` (respecting all `enrichment_notes` guardrails) and verified `data/enrichments.json` `answer` text. Write spoken pitches and scripts in natural human English (no em-dashes `—`, no semicolons `;`, no LLM buzzwords like `rigor`, `seamless`, `elevate`, `leverage`, or `robust`).
1. **60-Second "Tell Me About Yourself" Pitch (~130–150 words):** Tailored to this exact role & archetype — Current Value → Relevant Corporate Scale → Why This Role Now.
2. **5 Tough Hiring-Manager Questions & Grounded STAR Frameworks:**
   - Directly target every `high`/`medium` item in `match_report.json`'s `recruiter_screen_risks` and `competence_gaps` (domain shift, post-2018 independent timeline, missing platform/cert, local language, overqualification/flight risk).
   - For each question provide: **Hidden Concern** (what the interviewer is really testing) → **Grounded STAR Outline** (Situation, Task, Action with verified tools, Result with verified metrics) → **Trap to Avoid**.
3. **5 Senior Peer-Level Questions to Ask the Hiring Manager:** Specific to the JD's operational realities and recent company news (signals peer-level ownership rather than generic interview questions).
4. **30-60-90 Day Credibility Outline (3 bullets):** High-level, honest ramp-up plan showing structured onboarding without pretending prior insider knowledge.

---

## 4. Packaging & Tracker Sync
- Write `compensation_benchmark.md` and/or `interview_war_room.md` in parallel into `<folder>/` (relative links only).
- Update the matching row in `data/tracker.csv` (`status=interviewing`, `interview_stage=screen|hm|...`, `reply_days` if reported).
- Print: `✅ Interview prep saved to <folder>/ (live sources verified)` + list top 2 risks to rehearse first.
