---
name: writing-guidelines
description: >-
  High-converting, 100% grounded Stage 2 writing specs for tailored_cv.md
  (<=2p, 750-900w), resume_1page.md (<=500w, 1p), cover_letter.md (220-300w),
  and outreach_kit.md (~350-450w). Audited afterwards by submission-qa.
---

# Writing Guidelines Skill (Stage 2)

Produce **high-converting, human-sounding, 100% grounded lead-generation documents** — never ATS keyword dumps or robotic AI templates. Every file written here is independently audited by `submission-qa` (`audit_submission.py` + fresh-context `flash` grounding verifier).

## 1. Grounding, Domain Integrity & Contact Routing
- **Zero Fabrication:** Ground every tool, platform, framework/standard, certification, scope claim, and numeric metric strictly in `data/bio.json` or JD-matched `data/enrichments.json` `answer` text (`tags[]` are retrieval keys only). **Honor all `experience[].enrichment_notes` guardrails** (e.g., never fabricate unmeasured latency/uptime, large user/SKU counts, `CAPEX/OPEX`, `multi-terabyte`, `ITIL`, `GDPR`, `OLA`, `Kanban`, `RACI`, `S&OP`, `Power Query`, or cross-attribute tools to the wrong client/role).
- **Domain Integrity:** Keep Telecom NPO/RAN, Enterprise IT/GBS, Data Analytics/BI, and Solo Startup Engineering distinct — never disguise or inflate one as another.
- **Positioning & Routing:** Anchor tone and lead framing in the matched `role_archetype` (`headline_template`, `lead_recent_roles`, `top_skills`, `signature_metrics`) and `MatchReport.positioning_angle`. Pull phone, location, and work authorization strictly from `contact_routing_rules` and `work_authorization` for the target geography.

## 2. Human Voice, Anti-AI-Tell Standard & ATS Hygiene
- **Plain-Spoken Senior Peer Voice:** Write as a real experienced leader typing in plain English. Vary sentence length naturally (short direct statements mixed with concrete facts). Avoid repetitive trailing `-ing` participle stacks (`..., establishing ..., ensuring ..., driving ...`) at the end of bullets, and avoid putting identical `**Bold Micro-Label:**` prefixes on every bullet in cover letters or impact highlights. Past-tense action verbs (*Led, Built, Automated, Reduced, Delivered*; present tense only for active work); zero first-person pronouns (`I`/`me`/`my`) in CVs/résumés.
- **Anti-AI-Tell Punctuation (HARD GATE - enforced by `audit_submission.py`):**
  - **NEVER use em-dashes (`—`) or en-dashes (`–`):** Always use regular ASCII hyphen `-` (for ranges/titles like `Jan 2018 - Aug 2018` or `Role - Company`) and commas or periods in prose.
  - **NEVER use semicolons (`;`):** Split into two short sentences or use a comma.
  - **Plain ASCII typography ONLY:** Use straight `'`, `"`, `-`, and `|` (NEVER curly quotes `’`/`“`/`”`, Unicode minus `−`, middle dot `·`, or ellipsis `…`).
- **Global Cliché & AI-Buzzword Ban (Zero Tolerance - enforced by `audit_submission.py`):**
  - *Openers:* NEVER start summaries/letters with *"Results-driven"*, *"Accomplished"*, *"Strategic"*, *"Dynamic"*, *"Seasoned"*, *"Detail-oriented"*, *"Passionate professional"*, *"Proven track record"*, *"I am writing to express..."*, *"I am excited to apply..."*, or *"Please accept my application..."*.
  - *AI-tell buzzwords & filler:* NEVER use `delve`, `tapestry`, `testament`, `seamless/seamlessly`, `holistic`, `pivotal`, `paramount`, `transformative`, `synergy`, `elevate/elevating`, `rigor`, `uniting`, `foster`, `spearhead`, `leverage`, `actionable`, `landscape`, `robust`, `navigate`, `imperative`, `bridging`, `rule-governed`, `cutting-edge`, `best-in-class`, `game-changer`, *"hit the ground running"*, *"dynamic/fast-paced environment"*, *"team player"*, or *"wear many hats"*.
  - *Defensive / self-undermining phrasing:* NEVER write *"from zero prior experience"*, *"learned from scratch"*, *"while I lack..."*, *"despite not having..."*, *"although I have not used..."*, or *"...rather than [target domain]..."*. Affirm transferable strengths positively.
- **ATS-Clean Single-Column Markdown:** ZERO Markdown tables, multi-column layouts, emojis, embedded graphics, or **inline backtick skill pills** (`` `Python` `SQL` ``). Always format skills as categorized plain-text lines (`**Category:** Skill 1, Skill 2, Skill 3`).

---

## 3. Tailored CV (`tailored_cv.md` - <=2 Pages, 750-900 Words)
- **Above-the-Fold (Top 30% of Page 1 - built for 6-second scan):**
  1. `# Full Name` -> `**Target Role Headline**` (truthfully matching archetype & JD) -> single plain contact line (`Email | Phone | [LinkedIn](url) | [GitHub](url) | Location | Work Authorization`).
  2. `## Summary`: 2-3 crisp sentences (**<=60 words**) connecting verified scope to the JD's core mandate.
  3. `## Selected Impact Highlights`: 3-4 direct, quantified bullets tailored to the JD's top priorities (lead straight with the concrete outcome or action - no robotic identical bold prefixes).
- **`## Core Skills`:** 3-5 categorized plain-text lines ordered by JD priority (verified skills only).
- **`## Professional Experience` (STRICT Reverse-Chronological Order - ALWAYS):**
  - Newest -> oldest (`present` first). Format: `### Role Title - Company Name` + `*MMM YYYY - MMM YYYY | Location*`.
  - **Bullet Formula:** **Action + Scope + Verified Tool + Business Outcome** (omit tool if leadership/governance is tool-agnostic; never invent one). Keep bullets tight (1-2 crisp sentences, no 45-word run-ons). 3-5 bullets for primary/recent roles, 2-3 for secondary roles.
  - **Condense roles >10-12 years old** into a crisp 2-3 line `## Earlier Career Highlights` section (`- **Title, Company** *(YYYY-YYYY)*: 1-line verified scope and metric.`).
- **Bottom Sections (Concise):** `## Education`, `## Certifications` *(verified only)*, `## Selected Projects` *(optional, only if closing a recency/JD gap)*, `## Languages` (single plain-text line).

---

## 4. One-Page Executive Résumé (`resume_1page.md` — ≤500 Words, Exact 1 Page)
- **Hard Cap:** **≤500 words**, verified 1-page printable layout (checked by `export_pdf.py`).
- **Strict Reverse-Chronological Order — ALWAYS** (never put older roles above `present`).
- **Sections:** Header + Headline + Contact → `## Summary` (1–2 sentences, **≤40 words**) → `## Core Skills` (2–3 tight categorized plain-text lines, 8–12 verified skills) → `## Experience` (most recent 3–4 roles, 2–3 tight Action+Scope+Tool+Outcome bullets each + optional 1–2 line `## Earlier Career Highlights`) → `## Education & Languages` (compact, no dates required; drop certs/projects unless closing a critical gap within ≤500w).

---

## 5. Cover Letter (`cover_letter.md` - 220-300 Words)
Direct, human executive-memo feel, easily <=1 page; match tone subtly to `JDData.culture_notes`. Enforce Anti-AI-Tell rules (zero `—`/`–`, zero `;`, no robotic bold prefixes on every bullet, plain ASCII punctuation).
1. **Business Pain-Point Hook (2 sentences):** Name a concrete operational priority from the JD and anchor immediately to your sharpest verified proof/metric.
2. **3-Bullet Priority -> Proof Matrix (QTM):** 3 natural, scannable bullets linking top JD priorities to verified Qualification + Tool + Metric without repetitive `**Category & Category:**` templates. (Never invent tools to force QTM.)
3. **Positive Bridge & Culture Fit (2 sentences):** Affirm transferable strengths and domain adaptability without apologizing or naming what you lack.
4. **Low-Friction CTA (1-2 sentences):** Local readiness / work authorization + invite for a short intro call. Sign off cleanly (`Best regards,`, `Name`, `Email | Phone | LinkedIn`).

---

## 6. Outbound & ATS Kit (`outreach_kit.md` - ~350-450 Words)
Enforce identical Zero Fabrication, Domain Integrity, and Anti-AI-Tell rules (zero `—`/`–`, zero `;`, plain ASCII punctuation):
1. **Direct Recruiter Email:** Personalize from `JDData.recruiter_contact` if present (else `[Recruiter Name]`). Include:
   - `**Subject:** {Job Title} - {Full Name} ({1 sharpest verified proof})`
   - **<=90-word body** (role fit, local/work-auth readiness, 15-min call invite) + **2 verified metric proof bullets**.
2. **LinkedIn Connection Note (<=200 chars - LinkedIn free-tier hard cap):** Human, role-specific, non-salesy (target 160-190 chars so real recipient names fit under 200 without truncation); include exact verified count `*(N / 200 chars)*` below.
3. **Hiring Manager Direct Message (<=110 words):** **1 core JD business priority** + **1 verified outcome/metric** + low-pressure reply prompt.
4. **ATS Portal Knockout Answers (4 crisp lines):**
   - **Work Authorization:** Exact `data/bio.json` regional status.
   - **Notice / Availability:** Verified timeline or `[Insert notice period / start date]`.
   - **Salary Range Anchor:** Verified JD/benchmark band, or concise value-anchored framing (*"Seeking a market-aligned package reflecting scope, variable pay, and benefits. Happy to align on exact figures during the intro call."*).
   - **Primary Gap Bridge:** 1-2 affirmative, non-apologetic sentences framing the top gap mitigation via verified strengths.
5. **7-Day Follow-Up Nudge (<=50 words):** Crisp, polite bump referencing role + 1 concrete value tie-in.

---

## 7. Quick Blueprint & Mandatory QA Handoff
```markdown
<!-- CV / Résumé Header & Skills Pattern -->
# Full Name
**Target Role Headline**
email@example.com | +36 20 123 4567 | [LinkedIn](url) | City, Country | EU Work Authorization

## Core Skills
**Domain & Delivery:** Verified Skill 1, Verified Skill 2, Verified Skill 3
**Data & Automation:** Verified Tool 1, Verified Tool 2, Verified Tool 3
```
**Handoff:** After packaging, **always run `submission-qa`** (deterministic `audit_submission.py` + fresh-context `flash` grounding verifier + `export_pdf.py`) before submitting.
