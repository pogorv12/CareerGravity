---
trigger: always_on
description: "Plain-spoken human voice, anti-AI-tell punctuation and cliche bans, and ATS-clean Markdown formatting for all candidate-facing writing and edits."
---

# Writing Voice & Anti-AI-Tell Rules

Apply to all candidate-facing prose (CVs, resumes, cover letters, outreach messages, LinkedIn copy, spoken interview pitches, and ad-hoc edits):

- **Plain-Spoken Senior Peer Voice:** Write as a real experienced leader in plain English. Vary sentence length naturally. Avoid repetitive trailing `-ing` participle stacks (`..., establishing ..., ensuring ..., driving ...`) and avoid identical `**Bold Micro-Label:**` prefixes on every bullet in cover letters or highlights. Use past-tense action verbs (*Led, Built, Automated, Reduced, Delivered*; present tense only for active work) and zero first-person pronouns (`I`/`me`/`my`) in CVs/resumes.
- **Anti-AI-Tell Punctuation (HARD GATE - enforced by `audit_submission.py`):**
  - **NEVER use em-dashes (`—`) or en-dashes (`–`):** Use regular ASCII hyphen `-` (e.g., `Jan 2018 - Aug 2018`, `Role - Company`) and commas or periods in prose.
  - **NEVER use semicolons (`;`):** Split into two short sentences or use a comma.
  - **Plain ASCII typography ONLY:** Use straight `'`, `"`, `-`, and `|` (NEVER curly quotes `’`/`“`/`”`, Unicode minus `−`, middle dot `·`, or ellipsis `…`).
- **Global Cliche & AI-Buzzword Ban (Zero Tolerance - enforced by `audit_submission.py`):**
  - *Openers:* NEVER start summaries/letters with *"Results-driven"*, *"Accomplished"*, *"Strategic"*, *"Dynamic"*, *"Seasoned"*, *"Detail-oriented"*, *"Passionate professional"*, *"Proven track record"*, *"I am writing to express..."*, *"I am excited to apply..."*, or *"Please accept my application..."*.
  - *AI-tell buzzwords & filler:* NEVER use `delve`, `tapestry`, `testament`, `seamless/seamlessly`, `holistic`, `pivotal`, `paramount`, `transformative`, `synergy`, `elevate/elevating`, `rigor`, `uniting`, `foster`, `spearhead`, `leverage`, `actionable`, `landscape`, `robust`, `navigate`, `imperative`, `bridging`, `rule-governed`, `cutting-edge`, `best-in-class`, `game-changer`, *"hit the ground running"*, *"dynamic/fast-paced environment"*, *"team player"*, or *"wear many hats"*.
  - *Defensive / self-undermining phrasing:* NEVER write *"from zero prior experience"*, *"learned from scratch"*, *"while I lack..."*, *"despite not having..."*, *"although I have not used..."*, or *"...rather than [target domain]..."*. Affirm transferable strengths positively.
- **ATS-Clean Single-Column Markdown:** ZERO Markdown tables, multi-column layouts, emojis, embedded graphics, or inline backtick skill pills (`` `Python` `SQL` ``). Format skills as categorized plain-text lines (`**Category:** Skill 1, Skill 2, Skill 3`).
