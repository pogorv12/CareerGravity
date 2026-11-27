---
name: matching
description: >-
  Single home for JD acquisition (URL Fetch Ladder & JDData extraction),
  skeptical matching against lean bio/enrichment context, Zero Fabrication &
  Domain Boundaries, recruiter screen risks, 15-line Gate 1 Go/No-Go Triage,
  and slim <=5 KB match_report.json.
---

# JD Acquisition & Skeptical Matching Skill

## 1. JD Acquisition & `JDData` Extraction
- **Pasted text:** use directly. **Local file:** `read_file` (or `library_cli.py extract` for `.docx`/`.doc`).
- **URL** *(autonomous — never ask permission before fetching a user-provided URL)*:
  - **(a) Fetch:** Delegate JS-rendered ATS portals (**Taleo, Workday, LinkedIn, Greenhouse, Lever, SuccessFactors**) to the `browser` subagent (`Model: "flash"`); fetch static pages cleanly via `run_command` (`curl -sL`) or `browser`. Keep main job block (`<article>`/`<main>`/`<body>`), stripping nav/cookies/scripts.
  - **(b) Fallback:** If blocked, login/CAPTCHA-gated, or unreachable, report failure and ask user to paste raw JD text.
- **Extract `JDData` (hold in context; save `raw_text` as `jd_source.md` at Stage 2):**
  `title`, `company`, `location` (city + remote/hybrid/onsite), `seniority` (`junior|mid|senior|lead|staff|principal|director`), `employment_type`, `required_skills[]` (*Must have/Required*; never empty — infer from duties if absent), `nice_to_have_skills[]` (*Preferred/Plus*; zero overlap with required), `responsibilities[]` (concise action phrases), `culture_notes[]`, `keywords[]` (title, domain/product, ~10 recurring ATS nouns), `salary_range`, `application_deadline`, `recruiter_contact` *(name/email/phone/LinkedIn if stated)*.

---

## 2. Zero Fabrication & Domain Boundaries (Strict)
Evaluate the lean context returned by `library_cli.py context` (`data/bio.json` + ONLY JD-matched `data/enrichments.json` `answer` text) against `JDData`.
- **Zero Fabrication:** Verify every tool, platform, language, cert, and formal framework/standard strictly in `data/bio.json` or matched enrichment `answer` text. Never infer unrecorded tools/standards (Jira Service Management, ServiceNow, enterprise SAP/ERP admin, ITIL, ITSM, OLA, GDPR, TOGAF, ISO 20000/27001/9001/14001/45001, COBIT, eTOM, PMP, Prince2, SAFe, BPMN, Kanban, RACI, S&OP, Power Query, CAPEX/OPEX) from generic duties — mark `missing` or `partial`. Respect every guardrail in `experience[].enrichment_notes` (e.g., never attribute unverified tools or unmeasured latency to a role). Enrichment `tags[]` are retrieval keys only, NEVER claimed skills.
- **Domain Boundaries:** Separate Telecom NPO/RAN vs Enterprise IT/GBS, Solo Startup Engineering vs Enterprise SAP/ITSM/Governance, Data Analytics/BI vs Data Engineering/MDM, Infrastructure Ops vs Software Engineering. Cross-domain transfer is NEVER `covered` (`1.0`) or `strong` (`1.0`); cap at `partial` (`0.5`) / `moderate` (`0.5`).

---

## 3. Skeptical Scoring Rubric (Stop 90%+ Inflation)
Evaluate as a skeptical hiring manager auditing CV credibility against today's date (`"present"` = current).

1. **Skills (`required_skills`, `nice_to_have_skills`):**
   - `covered` (`1.0`): Direct, same-domain verified evidence used within the last 8 years (or deeply sustained).
   - `partial` (`0.5`): Adjacent-domain transfer (Telecom NPO → Enterprise GBS IT; solo startup → corporate ERP/ITSM), depth shortfall, OR last evidenced >7 years ago.
   - `missing` (`0.0`): Not explicitly evidenced in library.
2. **Responsibilities:** `strong` (`1.0`, same-domain ≤8y) | `moderate` (`0.5`, adjacent/solo-vs-enterprise/>7y) | `weak` (`0.2`, tangential) | `none` (`0.0`).
3. **Keywords:** `verified_matching / total_jd_keywords` (count ONLY verified terms in `bio.json` or enrichment `answer` text).
4. **Seniority:** `1.0` aligned | `0.5` ±1 level or hands-on/scope mismatch | `0.0` >1 level apart.
5. **Formula, Realism Caps & Verdict:**
   - `match_score = 100 × (0.45*req_skills + 0.25*responsibilities + 0.15*keywords + 0.10*nice_to_have + 0.05*seniority)`
   - **Realism Caps:** Never award **≥85** unless nearly all required skills are same-domain `covered` with zero `high` screen risks. Cap at **≤75** whenever a major domain shift exists OR a hard must-have (core platform, mandatory domain, local language, visa) is `missing`.
   - **Bands & Recommendation:** `80–100` **Strong** (`Go`) | `65–79` **Solid** (`Go`, or `Caution` if any `high` screen risk) | `50–64` **Stretch** (`Caution`) | `<50` **Weak** (`Skip`; also `Skip` if ≥2 unmitigated dealbreakers).

---

## 4. Recruiter Screen Risks Audit (Max 4 Items)
Audit all 4 dimensions; emit active `recruiter_screen_risks[]` entries with `severity` (`high|medium|low`) and a verified 1-line `neutralization_tactic`:
- `domain_shift`: Cross-industry/cross-function skepticism.
- `recency_timeline`: Post-corporate timeline perception or core corporate leadership/tools last evidenced >7 years ago.
- `language_location_visa`: Local language shortfall, commute/hybrid fit, work permit/sponsorship.
- `seniority_mismatch`: Overqualification ("flight risk", comp ceiling, IC skepticism) or under-leveling.

---

## 5. Gate 1 Triage Mode ("Quick Go/No-Go")
Run **BEFORE generating or writing any files**. Print this compact **≤15-line** block and **STOP**:

```markdown
### Gate 1 Triage — {Job Title} @ {Company} ({Location})
**Recommendation:** `Go | Caution | Skip` | **Realistic Score:** {XX}/100 ({Band}) | **Archetype:** `{selected_archetype}`
**Coverage:** Req {C}✓ {P}~ {M}✗ | Resp {S}✓ {Mod}~ {W}✗ | Keywords {XX}%
**Top 3 Strengths:**
1. {Verified strength + concrete metric/tool (<=15w)}
2. {Verified strength + concrete metric/tool (<=15w)}
3. {Verified strength + concrete metric/tool (<=15w)}
**Top 3 Dealbreakers / Risks:**
1. [{severity}] {Risk 1} → *Tactic:* {1-line neutralization}
2. [{severity}] {Risk 2} → *Tactic:* {1-line neutralization}
3. [{severity}] {Risk 3} → *Tactic:* {1-line neutralization}
**Gap Q&A:** {K} new high-impact question(s) ready ({P} pre-answered in library)
**Decision:** Reply **Go** to answer gap Qs & generate files (or switch to a Stage 2 writing model and run `Go — {selected_archetype}`), or **Skip** to stop.
```

- **Gap Questions (Cap: 3–5 Highest-Impact):** 1 direct question per highest-impact `missing` or critical `partial` requirement; skip low-impact nice-to-haves. Pre-filter against `all_enrichment_topics` (case-insensitive) — list pre-answered topics ONLY as strings in `pre_answered_topics[]`, never re-ask.

---

## 6. Slim `match_report.json` Schema (Hard Cap: ≤5 KB)
Keep concise, non-repeating strings (rendered 2-space JSON **≤5,120 bytes**):
```jsonc
{
  "job_title": "str", "company": "str", "location": "str", "selected_archetype": "archetype_id|null",
  "match_score": 0.0, "band": "Strong|Solid|Stretch|Weak", "recommendation": "Go|Caution|Skip",
  "score_breakdown": { "req_skills": 0.0, "responsibilities": 0.0, "keywords": 0.0, "nice_to_have": 0.0, "seniority": 0.0 },
  "skills": { "covered": ["skill (ref)"], "partial": ["skill [adjacent|stale_7y|depth]"], "missing": ["skill"], "nice_to_have_gaps": ["item [tag]"] },
  "responsibilities": { "counts": { "strong": 0, "moderate": 0, "weak": 0, "none": 0 }, "strong_areas": ["<=6w"], "weak_areas": ["<=6w"] },
  "recruiter_screen_risks": [{ "category": "domain_shift|recency_timeline|language_location_visa|seniority_mismatch", "severity": "high|medium|low", "risk": "<=12w", "neutralization_tactic": "<=14w" }],
  "competence_gaps": [{ "gap": "<=6w", "status": "missing|partial", "impact": "high|medium", "mitigation": "<=12w" }],
  "top_strengths": ["<=3 items, <=12w each"],
  "positioning_angle": "<=20w narrative emphasis",
  "interview_prep": ["<=3 items — Topic: <=10w study terms"],
  "gap_questions": [{ "topic": "str", "question": "<=15w (3-5 max)" }],
  "pre_answered_topics": ["topic strings already in data/enrichments.json"]
}
```
- **Size Discipline:** `recruiter_screen_risks` ≤4 | `competence_gaps` ≤4 (technical/domain/framework gaps only; never duplicate timeline/language/seniority risks) | `top_strengths` ≤3 | `interview_prep` ≤3 | `gap_questions` 3–5 max.
