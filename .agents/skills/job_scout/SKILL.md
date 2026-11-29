---
name: job-scout
description: >-
  Stage 0 proactive job scouting & shortlisting: delegates LinkedIn Jobs
  scanning to the browser subagent, filters language/domain/tech blockers
  against data/bio.json and data/tracker.csv, deduplicates via optional
  data/scout_seen.json, ranks Top 3 Picks vs Skip List, and optionally adds
  live-sourced salary bands. Use when asked to check LinkedIn for jobs, find
  top job picks, scout roles in a city/remote, or run on a recurring schedule.
---

# Job Scout & Shortlisting Skill (Stage 0)

**Recommended Model:** **Tier 1 (Flash)** for chat + `browser` subagent (`Model: "flash"`).
**Triggers:** *"Check LinkedIn for jobs"*, *"Top 3 picks"*, *"Scout jobs [location/remote]"*, *"Find new roles"*, or recurring runs via `/schedule` / `/automation`.
**Read-Only Discovery:** Never submit applications, click Apply, or create `applications/` folders during scouting. Wait for user confirmation before running Stage 1 Triage or Stage 2 Apply Pack.

---

## 1. Turn 1 — Parallel Context, Dedup & Browser Scan
Run in **one parallel turn**:
1. **Candidate Context:** Run `python3 .agents/skills/candidate_library/scripts/library_cli.py context --mode triage` via `run_command` (or `read_file` on `data/bio.json`) to load `default_location`, `work_authorization`, `languages`, `role_archetypes`, and verified skills.
2. **Deduplication State:** `read_file` on `data/tracker.csv` (to skip already applied/packaged roles) and `data/scout_seen.json` (if it exists, to skip previously reviewed LinkedIn job IDs on recurring runs unless the user asks for a fresh full scan).
3. **Live LinkedIn Scan (`browser` subagent, `Model: "flash"`):**
   - Navigate to `https://www.linkedin.com/jobs/` (or run a targeted location/keyword search if the user specifies a city, work mode, or role).
   - **Auth/CAPTCHA Guardrail:** If redirected to login, 2FA, or CAPTCHA, pause immediately and report the block so the user can sign in in the browser pane. Never attempt to bypass checks.
   - Inspect personalized feeds (*"Jobs based on your preferences"*, *"Jobs that match your profile"*, *"More jobs for you"*) or search results, prioritizing unseen, unapplied listings matching the user's location/remote preferences.
   - Open the top **5–8 candidate listings** and extract for each:
     - Direct LinkedIn job URL & numeric `job_id`
     - Title, Company, Location & Work Mode (`On-site | Hybrid | Remote`)
     - Posted age, applicant count, Easy Apply vs external, connections/alumni
     - **Explicit Language Gates:** Check JD language and whether local languages (e.g., Hungarian, German) are mandatory vs nice-to-have
     - Must-have stack, domain, certifications, travel %, and any disclosed salary/benefits.

Leave the `browser` subagent idle after it responds so close follow-ups (e.g., *"check Budapest"*, *"open #2"*) reuse the same tab via `send_message`.

---

## 2. Skeptical Filtering & Top 3 Ranking
Apply `.agents/skills/matching/SKILL.md` rules (**Zero Fabrication**, **Domain Boundaries**, **Realism Caps**) without duplicating them:
- **Auto-Skip Hard Blockers:**
  - Mandatory unheld language (e.g., Hungarian/German required when not held in `data/bio.json`)
  - Clear domain boundary mismatch (e.g., Cisco CCNP/IP routing vs cellular RAN/NPO; regulated banking stack absent from `bio.json`)
  - Already tracked in `data/tracker.csv` or marked `Applied` on LinkedIn
  - Hard residency/visa, commute, or mandatory certification dealbreakers.
- **Rank Top 3 Viable Picks** (`Go` first, then high-upside `Caution` stretches):
  - Show Verdict (`Go | Caution`), realistic estimated score (`matching` Realism Caps), matched `role_archetype`, location/work mode, posted age & applicant count, connections/alumni, direct URL, 1–2 grounded fit reasons (strictly from `data/bio.json` + verified `data/enrichments.json` answers), and key watch-outs.
- **Skip List:** Summarize excluded listings in 1 line each with the exact blocker so the user knows why they were filtered out.

---

## 3. Optional Live Salary Benchmarks
Only when the user asks for salary ranges (or when enabled in a scheduled prompt):
- Run parallel `search_web` queries for current-year regional salary guides (Hays, Levels.fyi, No Fluff Jobs), current statutory employee tax deductions, and live FX rate (following `.agents/skills/interview_prep/SKILL.md` Deliverable A standards).
- Present a concise comparison table (P25 / Realistic Target P50–P75 / P90 Monthly Gross & Est. Net + Annual Gross in local currency & EUR), tagging extrapolated bands `[Estimate]` and citing dated sources.

---

## 4. Scheduled / Recurring Mode & Seen-State Tracking (`data/scout_seen.json`)
When triggered via `/schedule` or `/automation` (or when the user asks to track seen jobs):
- Filter out any `job_id` already present in `data/scout_seen.json` or matching a `company + role` in `data/tracker.csv`.
- After presenting results, append newly reviewed jobs to `data/scout_seen.json` (`write_file` / `edit_file`, relative paths only):
  ```json
  { "updated_at": "YYYY-MM-DD", "seen": [{ "job_id": "4495277792", "date": "YYYY-MM-DD", "company": "Deutsche Telekom", "title": "Solution Engineer (m/f/d)", "url": "https://www.linkedin.com/jobs/view/4495277792/", "verdict": "Go", "reason": "Solid presales/telemetry fit; 30-50% travel" }] }
  ```
- If zero new `Go`/`Caution` roles pass filtering, report briefly: `No new Go/Caution roles found since last scan (checked N listings, skipped M blockers/duplicates).`
- End every run with a 1-line handoff: offer **Gate 1 Triage** (`matching`) or **Stage 2 Apply Pack** (`pipeline`) for any shortlisted role.
