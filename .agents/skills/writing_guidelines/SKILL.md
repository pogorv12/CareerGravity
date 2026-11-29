---
name: writing-guidelines
description: >-
  High-converting, 100% grounded Stage 2 writing specs for tailored_cv.md
  (<=2p, 750-900w), resume_1page.md (<=500w, 1p), cover_letter.md (220-300w),
  and outreach_kit.md (~350-450w). Audited afterwards by submission-qa.
---

# Writing Guidelines Skill (Stage 2)

Produce **high-converting, human-sounding, 100% grounded lead-generation documents** — never ATS keyword dumps or robotic AI templates. Every file written here is independently audited by `submission-qa` (`audit_submission.py` + fresh-context `flash` grounding verifier).

## 1. Grounding, Positioning & Voice
- **Invariants (`GEMINI.md` + `.agents/rules/writing-voice.md`):** Strictly enforce **Zero Fabrication** (honor all `experience[].enrichment_notes` guardrails; never invent unrecorded tools/frameworks checked by `audit_submission.py` or cross-attribute tools to the wrong role), **Domain Integrity**, and **Human Voice / Anti-AI-Tell / ATS-Clean Markdown** rules.
- **Positioning & Routing:** Anchor tone and lead framing in the matched `role_archetype` (`headline_template`, `lead_recent_roles`, `top_skills`, `signature_metrics`) and `MatchReport.positioning_angle`. Pull phone, location, and work authorization strictly from `contact_routing_rules` and `work_authorization` for the target geography.

---

## 2. Tailored CV (`tailored_cv.md` - <=2 Pages, 750-900 Words)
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

## 3. One-Page Executive Résumé (`resume_1page.md` — ≤500 Words, Exact 1 Page)
- **Hard Cap:** **≤500 words**, verified 1-page printable layout (checked by `export_pdf.py`).
- **Strict Reverse-Chronological Order — ALWAYS** (never put older roles above `present`).
- **Sections:** Header + Headline + Contact → `## Summary` (1–2 sentences, **≤40 words**) → `## Core Skills` (2–3 tight categorized plain-text lines, 8–12 verified skills) → `## Experience` (most recent 3–4 roles, 2–3 tight Action+Scope+Tool+Outcome bullets each + optional 1–2 line `## Earlier Career Highlights`) → `## Education & Languages` (compact, no dates required; drop certs/projects unless closing a critical gap within ≤500w).

---

## 4. Cover Letter (`cover_letter.md` - 220-300 Words)
Direct, human executive-memo feel, easily <=1 page; match tone subtly to `JDData.culture_notes`. Enforce Anti-AI-Tell rules (zero `—`/`–`, zero `;`, no robotic bold prefixes on every bullet, plain ASCII punctuation).
1. **Business Pain-Point Hook (2 sentences):** Name a concrete operational priority from the JD and anchor immediately to your sharpest verified proof/metric.
2. **3-Bullet Priority -> Proof Matrix (QTM):** 3 natural, scannable bullets linking top JD priorities to verified Qualification + Tool + Metric without repetitive `**Category & Category:**` templates. (Never invent tools to force QTM.)
3. **Positive Bridge & Culture Fit (2 sentences):** Affirm transferable strengths and domain adaptability without apologizing or naming what you lack.
4. **Low-Friction CTA (1-2 sentences):** Local readiness / work authorization + invite for a short intro call. Sign off cleanly (`Best regards,`, `Name`, `Email | Phone | LinkedIn`).

---

## 5. Outbound & ATS Kit (`outreach_kit.md` - ~350-450 Words)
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

## 6. Quick Blueprint & Mandatory QA Handoff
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
