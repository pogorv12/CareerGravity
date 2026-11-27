---
name: candidate-library
description: >-
  Single home for data/bio.json & data/enrichments.json schemas, role
  archetypes, cross-platform CV extraction (Ingest Mode), union-merge,
  selective context loading, and targeted save/sync rules. Use when ingesting
  CVs or editing the candidate library.
---

# Candidate Library & CV Ingestion Skill

The Candidate Knowledge Base is split into two files (single source of truth):
- **`data/bio.json`**: core career profile (identity, contact routing, work authorization, `role_archetypes`, experience, education, skills, tools, certifications, projects, awards, compact `summary_statements`, `source_cvs`).
- **`data/enrichments.json`**: Gate 1 Q&A enrichments indexed with `tags[]` and `archetypes[]` for selective loading.

**NEVER overwrite `data/bio.json` from scratch (union-merge only) and NEVER rewrite `data/bio.json` when saving Q&A answers.**

## CLI Utility (`scripts/library_cli.py`, zero dependencies)
- **Lean Apply/Triage Context (Preferred):** `python3 .agents/skills/candidate_library/scripts/library_cli.py context --mode <triage|apply> --archetype <id> --tags "<kw1,kw2,...>"` — loads only the 1 selected archetype + JD-matched enrichments + `all_enrichment_topics` (omits `source_cvs` & unused archetypes).
- **Enrichment Filter Only:** `python3 .agents/skills/candidate_library/scripts/library_cli.py filter --archetype <id> --tags "<kw1,kw2,...>"`
- **Cross-Platform CV Extract (Ingest Mode):** `python3 .agents/skills/candidate_library/scripts/library_cli.py extract "<path>"` — extracts `.docx` (stdlib XML + `textutil` fallback), `.doc`/`.rtf` (`textutil`/`catdoc`/`antiword`/`soffice`), `.md`/`.txt`. For `.pdf`, use `read_file` directly (native PDF/OCR).
- **Validate After Edits (Mandatory):** `python3 .agents/skills/candidate_library/scripts/library_cli.py validate` — verifies schemas, archetype grounding, deduplication, `data_example/` PII privacy, and relative-only links.

## Schema — `data/bio.json`
If missing, initialize empty lists/objects, `contact_routing_rules.default`, and ISO-8601 timestamps. Do NOT store `enrichments` in `data/bio.json`.
```jsonc
{
  "name": "str", "email": "str|null", "linkedin": "str|null", "github": "str|null", "default_location": "str|null",
  "contact_routing_rules": { "default": { "region_scope": "Worldwide", "phone": "str", "location": "str" }, "<region>": { "region_scope": "str", "phone": "str", "location": "str" } },
  "work_authorization": { "<region>": "str" },
  "role_archetypes": {
    "<archetype_id>": { "label": "str", "headline_template": "str", "lead_recent_roles": ["str"], "top_skills": ["str"], "signature_metrics": ["str"] }
  },
  "experience": [{ "company": "str", "title": "str", "dates_from": "YYYY-MM|unknown", "dates_to": "YYYY-MM|present|unknown", "location": "str|null", "bullets": ["str"], "enrichment_notes": ["str"] }],
  "education": [{ "institution": "str", "degree": "str", "field": "str|null", "dates_from": "YYYY-MM|unknown", "dates_to": "YYYY-MM|unknown", "grade": "str|null" }],
  "technical_skills": ["str"], "soft_skills": ["str"], "tools": ["str"], "awards": ["str"], "summary_statements": ["str"],
  "languages": ["str"] | { "<lang>": "<level>" },
  "certifications": [{ "name": "str", "issuer": "str", "date": "str" }],
  "projects": [{ "name": "str", "description": "str", "tech_stack": ["str"] }],
  "created_at": "ISO-8601", "updated_at": "ISO-8601", "source_cvs": ["filename.ext"]
}
```
- **Target `role_archetypes` IDs:** `service_delivery_itbp`, `data_bi_performance_lead`, `engineering_team_manager`, `solutions_presales_architect`. Every item in `top_skills` (8–12 items) MUST exist in `technical_skills` / `soft_skills` / `tools` / `certifications[].name`; `signature_metrics` (3–4 items) MUST be verified in `experience`.

## Schema — `data/enrichments.json`
If missing, initialize `{ "updated_at": "<ISO-8601>", "enrichments": [] }`.
```jsonc
{
  "updated_at": "ISO-8601",
  "enrichments": [
    { "topic": "str", "question": "str", "answer": "str", "position_context": "str|null", "tags": ["str"], "archetypes": ["<archetype_id>"], "created_at": "ISO-8601" }
  ]
}
```
- **`tags[]`:** Case-insensitive retrieval keys ONLY — NEVER treated as claimed skills (verified scope lives strictly in `answer`).
- **`archetypes[]`:** Broadly reusable archetype IDs; use `[]` for company- or niche-domain-specific answers (loaded ONLY on `tags[]` hit).

## CV Extraction & Union-Merge Rules (Ingest Mode Only)
- **Skip non-CVs:** Exclude cover letters (`*cover*` filenames or cover-letter prose); never add them to `source_cvs`.
- **Normalisation:** Dates → `YYYY-MM`, `present`, or `unknown` (never guess). Preserve all facts/metrics verbatim (Zero Fabrication), fixing obvious typos and replacing self-undermining phrasing (*"from zero experience"*) with confident factual framing. Flag contradictory math or ungrounded summary tools to the user instead of merging silently. Keep ≤3 verified `summary_statements`. Prefer explicit skill names (`JavaScript` over `JS`).
- **Union-Merge Table:**
  | Field | Dedup Key / Rule |
  |---|---|
  | Identity | Non-null, non-empty wins; never clear existing value |
  | `role_archetypes` | Preserve existing keys; update verified fields only explicitly |
  | `experience` | `(company.lower(), title.lower(), dates_from)` → append unseen bullets, backfill null `location`; new entries get `enrichment_notes: []` |
  | `education` | `(institution.lower(), degree.lower())` → keep fuller non-null record |
  | Skill/tool/award/lang lists | Case-insensitive union; preserve first-seen casing |
  | `certifications` / `projects` | Dedup `(name, issuer)` CI / `name.lower()`; dedup `projects[].tech_stack` CI |
  | `source_cvs` | Append exact CV filename if absent (no cover letters / duplicates) |

## Targeted Writes & Bio Sync
- **Q&A Enrichments:** Skip empty answers or duplicate `(topic.lower(), position_context)`. Populate `tags[]` + `archetypes[]`. Append via targeted `edit_file` to `data/enrichments.json` (refresh `updated_at`). **Never rewrite `data/bio.json` for Q&A.**
- **Profile Edits:** Sync any CV/submission factual edit (bullet, skill, tool, archetype) immediately via targeted `edit_file` on `data/bio.json` (refresh `updated_at`), unless user says `"only update this file"`, `"don't update the library"`, or `"submission only"`.
- **Ingest Batch Merge:** `write_file` (`Overwrite: true`, 2-space JSON, refreshed `updated_at`) on `data/bio.json`. Always run `library_cli.py validate` afterwards.
