# CareerGravity

> A skill-driven job application system inside Antigravity IDE.  
> Zero external setup. No `pip install` required. Just chat.

CareerGravity ingests your career history into a persistent local knowledge base (`data/bio.json` + `data/enrichments.json`), runs a 5-stage model-routed workflow (Triage → Apply Pack → Independent QA & ATS PDF Export → On-Demand Interview War-Room & Live Comp → Monthly Conversion Retro), and produces lead-generative, strictly grounded application packages.

---

## 💡 Why CareerGravity?

- **Local-First & Private:** Career history, contact routing, tracker logs, and submission files stay on your local machine as clean JSON, CSV, and Markdown.
- **Lean Persistent Library:** Splits core history (`data/bio.json` with `role_archetypes`) from tagged Q&A (`data/enrichments.json`), loading only 1 matched archetype + JD-relevant enrichments via `library_cli.py context`.
- **Model-Routed 5-Stage Workflow:** Runs fast/cheap Tier 1 models on Triage, deterministic linting, and fresh-context QA; reserves Tier 2/3 writing & reasoning models for high-stakes copy, live comp research, and retros.
- **Structural Zero Fabrication:** Deterministic linter (`audit_submission.py`) + fresh-context adversarial grounding check verify every tool, framework, chronology order, word cap, and metric before PDF export.
- **Full Lead-Generation Suite:** Tailored CV (≤2p), 1-page résumé (≤500w), QTM cover letter, multi-channel `outreach_kit.md` (recruiter email, LinkedIn note, HM DM, ATS Q&A, 7-day nudge), ATS-verified PDFs, inbound LinkedIn optimizer, and conversion tracker.

---

## ⚡ The 5-Stage Daily Workflow & Model Routing

```text
[JD URL or Text]
       │
       ▼
┌────────────────────────────────────────────────────────────────────┐
│ STAGE 1: Quick Go/No-Go Triage  [Tier 1: Flash]                    │
│ • Skeptical score (0–100), matched archetype & screen risk audit   │
│ • ≤15-line Gate 1 summary BEFORE writing any files                 │
└────────────────────────────────┬───────────────────────────────────┘
                                 │ Confirm "Go" + answer 3–5 gaps
                                 ▼
┌────────────────────────────────────────────────────────────────────┐
│ STAGE 2: High-Conversion Apply Pack  [Tier 3: Opus/Pro | Tier 2]   │
│ • Appends Q&A to enrichments.json (never rewrites bio.json)        │
│ • Batched write: CV, 1p résumé, QTM cover letter, outreach_kit.md  │
│ • Auto-logs row to data/tracker.csv                                │
└────────────────────────────────┬───────────────────────────────────┘
                                 │ Auto-delegate fresh Flash subagent
                                 ▼
┌────────────────────────────────────────────────────────────────────┐
│ STAGE 3: Independent QA & ATS PDF Export  [Tier 1: Fresh Flash]    │
│ • audit_submission.py (clichés, caps, chronology, unverified terms)│
│ • Adversarial grounding audit vs bio.json + enrichment_notes       │
│ • export_pdf.py (headless Chrome + PDFKit page & text verification)│
└────────────────────────────────┬───────────────────────────────────┘
                                 │ Only upon screen / interview invite
                                 ▼
┌────────────────────────────────────────────────────────────────────┐
│ STAGE 4 (On-Demand): Live Comp & Interview War-Room  [Tier 3 + Web]│
│ • Sourced compensation_benchmark.md (live search_web URLs & FX/tax)│
│ • interview_war_room.md (risk-targeted STAR stories, 60s pitch)    │
└────────────────────────────────────────────────────────────────────┘
  + STAGE 5 (Monthly): Conversion Retro via tracker_stats.py [Tier 3]
```

---

## 🚀 Quick Start & 1-Line Chat Triggers

1. **Open CareerGravity in Antigravity IDE:** **File → Open Folder...**.
2. **One-Time Setup (Ingest Mode):** Drop existing CVs (`.md`, `.txt`, `.pdf`, `.doc`, `.docx`) into `data/source_cvs/` and chat:
   > *"Initialize my candidate library from all source CVs"*
   
   Review `data/bio.json` afterwards to verify `contact_routing_rules`, `work_authorization`, `role_archetypes`, and metrics.
3. **Run Daily Applications With 1-Line Triggers:**

| Stage / Feature | 1-Line Trigger | Recommended Model | Output |
|---|---|---|---|
| **Stage 0 — Job Scout** | *"Check LinkedIn for jobs"* / *"Scout jobs [location]"* | **Tier 1 (Flash)** | Top 3 grounded picks vs Skip List (+ optional live comp & `data/scout_seen.json` dedup) |
| **Stage 1 — Triage** | *"Triage [URL or JD text]"* | **Tier 1 (Flash)** | ≤15-line Go/Caution/Skip verdict (zero files written) |
| **Stage 2 — Apply Pack** | *"Apply for [URL/JD]"* or *"Go — [archetype], answers: ..."* | **Tier 3 (Opus / Pro High)** or **Tier 2 (Sonnet / Pro)** | `tailored_cv.md`, `resume_1page.md`, `cover_letter.md`, `outreach_kit.md`, `match_report.json`, `README.md` + `tracker.csv` row |
| **Stage 3 — QA & PDF** | *"Audit and export [folder]"* *(or auto-delegated)* | **Tier 1 (Fresh Flash)** | Deterministic lint + adversarial grounding fix + ATS PDFs (`1p` / `≤2p`) |
| **Stage 4 — Interview Prep** | *"Interview prep for [folder]"* / *"Comp benchmark for [folder]"* | **Tier 3 (Pro High / Opus)** + Web | Live-sourced `compensation_benchmark.md` + `interview_war_room.md` |
| **Stage 5 — Retro** | *"Run conversion retro"* | **Tier 3 (Pro / Opus)** | Funnel stats (`tracker_stats.py`) + top 3 concrete conversion fixes |
| **Inbound LinkedIn** | *"Optimize my LinkedIn profile"* | **Tier 2/3 (Sonnet / Opus)** | Archetype-aligned profile kit for inbound traction (verified char limits) |

---

## 📂 Application & Profile Structure

```text
├── applications/
│   ├── prepared/             ← Stage 2 ready-to-review packages (inbox)
│   ├── submitted/            ← Active in pipeline (applied, interview prep, QA PDFs)
│   └── archive/              ← Concluded applications (closed, rejected, ghosted, offers)
│       └── <company>_<role>_YYYYMMDD/
│           ├── README.md                 ← Compact executive summary & checklist (<35 lines)
│           ├── tailored_cv.md            ← High-converting tailored CV (≤2 pages, 750–900 words)
│           ├── resume_1page.md           ← One-page executive résumé (≤500 words, single-column ATS)
│           ├── cover_letter.md           ← QTM-aligned cover letter (220–300 words, 4-part structure)
│           ├── outreach_kit.md           ← Recruiter email, LinkedIn note, HM DM, ATS Q&A & 7-day nudge
│           ├── match_report.json         ← Compact skeptical match report & screen risks (≤5 KB)
│           ├── jd_source.md              ← Raw job description text
│           ├── session.json              ← Recorded Gate 1 Q&A answers (when applicable)
│           ├── <Name>_<Position>_CV.pdf           ← Stage 3 upload-ready ATS PDF (≤2 pages, via submission_qa)
│           ├── <Name>_<Position>_Resume.pdf       ← Stage 3 upload-ready ATS PDF (exact 1 page, via submission_qa)
│           ├── <Name>_<Position>_Cover_Letter.pdf ← Stage 3 upload-ready ATS PDF (exact 1 page, via submission_qa)
│           ├── compensation_benchmark.md ← Stage 4 on-demand live-sourced salary & OTE brief
│           └── interview_war_room.md     ← Stage 4 on-demand STAR prep, 60s pitch & HM questions
├── profiles/                 ← Inbound branding kits (LinkedIn profiles, headlines, about sections)
│   └── linkedin_profile_YYYYMMDD/
└── data/
    ├── bio.json              ← Core career profile, role_archetypes & contact routing
    ├── enrichments.json      ← Tagged Q&A enrichments (selectively loaded by tags/archetype)
    ├── tracker.csv           ← Application conversion tracker (auto-appended on packaging)
    └── source_cvs/           ← Source CVs for Ingest Mode (.md, .txt, .pdf, .doc, .docx)
```

---

## 🧩 Rules & Skill Architecture (`.agents/`)

Cross-cutting invariants live in **Workspace Rules** (`GEMINI.md` + `.agents/rules/`), while stage procedures live in **9 modular skills** (`.agents/skills/`). Only **3 lean skills** load during a daily Apply Fast Path (`pipeline` + `matching` in Stage 1; `writing_guidelines` in Stage 2, paired with `.agents/rules/`).

### Workspace Rules (`.agents/rules/`)
| Rule | Trigger | Responsibility |
|---|---|---|
| `writing-voice.md` | `always_on` | Plain-spoken senior peer voice, anti-AI-tell punctuation/cliché bans & ATS-clean Markdown across all candidate copy |
| `folder-and-tracker.md` | `model_decision` | Lifecycle layout (`applications/prepared/`, `submitted/`, `archive/`), `profiles/`, slug rules, `<35`-line `README.md`, 30-day auto-archive (`.agents/scripts/archive_stale.py`) & `data/tracker.csv` logging |

### Modular Skills (`.agents/skills/`)
| Skill | Responsibility & Deterministic Helpers |
|---|---|
| `pipeline` | 1-line triggers, Model Routing table, Ingest Mode, Apply Fast Path & stage routing |
| `job_scout` | Stage 0 proactive LinkedIn job scouting (`browser`), blocker filtering, `scout_seen.json` dedup & Top 3 shortlisting |
| `candidate_library` | `bio.json` & `enrichments.json` schemas, cross-platform CV extraction, union-merge & `scripts/library_cli.py` (`context`, `filter`, `extract`, `validate`) |
| `matching` | URL Fetch Ladder, `JDData` extraction, skeptical scoring, Zero Fabrication, screen risk audit & Gate 1 Triage |
| `writing_guidelines` | High-converting Stage 2 writing specs for CV, 1-page résumé, QTM cover letter & `outreach_kit.md` |
| `submission_qa` | Stage 3 independent QA (`scripts/audit_submission.py`), fresh-context grounding check & ATS PDF export (`scripts/export_pdf.py`) |
| `interview_prep` | Stage 4 on-demand live-sourced `compensation_benchmark.md` (`search_web`) & risk-targeted `interview_war_room.md` |
| `conversion_retro` | Stage 5 funnel analytics (`scripts/tracker_stats.py`) & monthly conversion optimization retro |
| `linkedin_optimizer` | Inbound LinkedIn revamp aligned to `role_archetypes` with verified character-limit gates |

---

## License

Free for **personal, non-commercial use** at your own risk. See [LICENSE.md](LICENSE.md) for full terms.
