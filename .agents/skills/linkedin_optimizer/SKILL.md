---
name: linkedin-optimizer
description: >-
  Generates a complete, recruiter-SEO LinkedIn profile package aligned to
  data/bio.json role_archetypes with strict character-limit verification
  (Headline <=220, About <=2600, Role <=2000, Top 50 skills) and Zero Fabrication.
---

# Inbound LinkedIn Optimizer Skill

Distills `data/bio.json` (plus optional archetype-filtered `data/enrichments.json`) into a copy-paste LinkedIn revamp package engineered for **inbound recruiter search (SEO)** and **6-second human credibility**.

## Triggers & Inputs
- **Triggers:** *"Optimize my LinkedIn"*, *"LinkedIn profile revamp"*, *"Update LinkedIn for [archetype(s)]"*.
- **Load in one parallel turn:** `read_file` `data/bio.json`; optionally filter `data/enrichments.json` via `library_cli.py filter --archetype <id>` if recent Q&A clarifies positioning.
- **Target Alignment:** Ask (or infer from request) which 1–2 `data/bio.json` `role_archetypes` lead the profile (primary + secondary bridge). Use `contact_routing_rules.default` and `work_authorization` for location/CTA.

## Hard Invariants
- **Zero Fabrication & Domain Integrity:** Every skill, tool, platform, certification, award, project, title, date, and metric MUST come strictly from `data/bio.json` or verified enrichment `answer` text (`tags[]` are retrieval keys only). Keep domains distinct.
- **Human Voice & Anti-AI-Tell Hygiene:** No cliché openers (*"Results-driven"*, *"Accomplished"*, *"Dynamic"*, *"Passionate professional"*, *"Proven track record"*) or LLM buzzwords (`delve`, `rigor`, `seamless`, `elevate`, `uniting`, `bridging`, `leverage`, `robust`, `actionable`, `rule-governed`). NEVER use em-dashes (`—`), en-dashes (`–`), semicolons (`;`), or curly quotes — use plain ASCII `-`, `'`, `"`, `|`, and short natural sentences. Lead with concrete scope, systems, and verified outcomes.
- **Relative Repo Links Only:** NEVER put `/Users/...` or `file://` links inside generated Markdown files.

## Hard LinkedIn Character & Taxonomy Limits (Verify BEFORE Writing)
| Field | Hard Limit | Optimization Rule |
|---|---|---|
| **Headline** | **≤220 chars** | Role title(s) + core archetype stack/domain + 1 signature proof; annotate `(N / 220 chars)`. |
| **About** | **≤2,600 chars** | First **260–300 chars** = hook before *"See more"*; then Current Focus → Quantified Track Record → Core Stack → Clean CTA; annotate `(~N / 2,600 chars)`. |
| **Position Title** | **≤100 chars** | Exact verified title from `bio.json` (plus concise clarifying qualifier only if truthful). |
| **Position Description** | **≤2,000 chars** | 1-line scope + 3–5 **Action + Scope + Verified Tool + Outcome** bullets + `Skills:` line (5–10 verified role skills; up to 5 linked per role in LinkedIn UI). |
| **Skills Matrix** | **≤50 skills** | **Top 5 Featured Skills** pinned for intro card + categorized 50-skill SEO matrix weighted to primary archetype(s). |

## Output Package (`data/submissions/linkedin_profile_YYYYMMDD/`)
Append `_v2` on same-day reruns. Write all **5 files in parallel `write_file` calls in one turn** after passing the verification gate:

1. **`README.md` (<40 lines, relative links only):** Target archetype(s), package file index, 6-step LinkedIn UI implementation checklist (Headline/Location, About, Featured, Experience + skill tags, Top 5/50 Skills, Credentials), and Character Limits Cheat Sheet.
2. **`profile_summary_and_headlines.md`:**
   - **Headlines (3–4 options, each ≤220 chars):** 1 per lead `role_archetype` + 1 hybrid option, each with verified char count.
   - **About Variations (2–3 options, each ≤2,600 chars):** Archetype-focused builder/leader/specialist variants in ready-to-copy fenced blocks, zero clichés.
   - **Featured Section (2–3 cards):** Highest-signal verified project, award/architecture highlight, or flagship outcome.
3. **`experience_sections.md`:** Strict reverse-chronological ready-to-copy blocks for every verified `bio.json` role (Company, Dates, Location, ≤2,000-char Description, role-associated `Skills:`).
4. **`skills_and_endorsements.md`:**
   - **Top 5 Featured Skills** (intro card)
   - **Categorized 50-Skill SEO Matrix** (exact count ≤50; 100% verified in `bio.json`)
   - **Education, Licenses & Certifications, Honors & Awards, Projects, Languages** (all verified; omit empty sections).
5. **`strategy_report.json` (slim ≤4 KB):**
   ```jsonc
   {
     "generation_date": "YYYY-MM-DD",
     "target_archetypes": ["<archetype_id>"],
     "primary_positioning": "str",
     "keyword_clusters": { "<cluster>": ["verified_skill"] },
     "highlighted_quantified_metrics": [{ "category": "str", "metric": "str" }],
     "char_limit_audit": { "headlines_max": 0, "about_max": 0, "role_desc_max": 0, "total_skills": 0 }
   }
   ```

## Mandatory Pre-Write Verification Gate
Before writing files, verify programmatically (via quick Python stdlib count if any draft is close to a cap) or explicitly:
1. Every Headline ≤220 chars, every About ≤2,600 chars, every Role Title ≤100 chars, every Role Description ≤2,000 chars, total Skills ≤50.
2. Zero fabricated skills/tools/standards/metrics/certs; strict reverse chronology; zero banned clichés; relative links only in `README.md`.

Print: `✅ LinkedIn package saved to data/submissions/linkedin_profile_YYYYMMDD/ (Headlines ≤220c, About ≤2600c, Roles ≤2000c, Skills ≤50)`.
