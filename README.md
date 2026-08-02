# Rooman AI Challenge — AI Agent Portfolio

This repository contains my submission for the **Rooman AI Challenge**.

My primary submission is the **CSV / Data Q&A Agent**. I chose this problem because it
best demonstrates how I think about combining LLM reasoning with deterministic data
analysis: every numerical answer the agent produces is computed directly from the
dataset — never generated or estimated by the language model.

I've also included a **Lead Qualification Agent** I built prior to this challenge. It
independently fulfills the official **Lead Qualification Agent (Intermediate)** brief
in full — matching input format, scoring/rationale, tier classification, and ranked
output requirement-for-requirement (see its own README for the full mapping). I'm
including it as supporting evidence of my work, but **it is not my submission for this
challenge**: it was built before the 24-hour window opened, and the challenge rules
score only code committed within that window. The CSV Data Q&A Agent below is what was
built specifically for, and within, this assessment.

---

## Projects

### 1. CSV Data Q&A Agent (Primary Submission)
**Challenge category:** Data & Documents
**Run it:** see [`Data_QA_Agent/README.md`](./Data_QA_Agent/README.md) for setup and usage

A command-line agent that answers plain-English questions about a CSV dataset using
real computation instead of model-generated numbers.

**How it avoids hallucinated numbers**
- **Rule-based path** — a fixed set of common analytical questions (totals, top
  performers, margins) are answered by pre-written, tested Pandas functions. The LLM's
  only job here is matching the user's question to the right function.
- **AI code-generation path** — for questions outside that fixed set, the model is
  given the dataset's schema and writes a small Python function to compute the answer.
  That function is then actually executed against the real dataframe — the model never
  states a final number itself.
- If a question can't be answered from the available columns, the agent says so
  explicitly rather than inventing a plausible-sounding figure.

**Key features**
- Loads any CSV and automatically infers its schema
- Answers natural-language analytical questions with real Pandas computation
- Returns a supporting table alongside every answer
- Explicitly reports when a question falls outside the dataset's available data

**Stack:** Python, Pandas, NumPy, Groq API (Llama-3.3-70B Versatile), python-dotenv

📂 [`Data_QA_Agent/`](./Data_QA_Agent/)

---

### 2. Lead Qualification Agent — Prior Work, Not This Challenge's Submission
**Challenge category:** Customer & Growth
**Status:** built before this challenge's 24-hour window; included as supporting
evidence only, per the eligibility rule that only code committed within the window is
evaluated

A full-stack lead qualification and counseling system that independently satisfies the
official Lead Qualification Agent (Intermediate) brief:

| Brief requirement | How this project meets it |
|---|---|
| Take lead details as input | 5-question MCQ form via React UI / REST API |
| Score fit and intent with rationale | Deterministic, point-weighted scoring engine (max 130 pts) with a per-factor breakdown |
| Classify into Hot/Warm/Cold with next action | Score-threshold tiers, each with a suggested action |
| Ranked, summarised lead list | `scored_leads_output.csv` — all leads ranked with tier, rationale, action |

It also goes beyond the brief with a live AI counselor (Gemini), intent detection,
auto-escalation, and an analytics dashboard — see its own README for the full
breakdown, including the scoring logic and design rationale.

**Stack:** Python, FastAPI, React, Gemini API

📂 [`Lead_Qualification_Agent/`](./Lead_Qualification_Agent/)

---

## Repository structure

```text
AI_challenge_rooman/
├── Data_QA_Agent/              ← Primary submission (start here)
├── Lead_Qualification_Agent/   ← Supporting reference, not graded
└── README.md                   ← This file
```

---

## Notes for reviewers

- **`Data_QA_Agent/`** is the submission built specifically for this challenge's
  requirements — start there, and its own README has full setup/run instructions plus
  a tradeoffs section explaining the design decisions behind the hybrid architecture.
- **`Lead_Qualification_Agent/`** fully satisfies the Lead Qualification Agent brief
  (see the mapping table above), but it predates this challenge's 24-hour window, so
  under the stated eligibility rules it can't count as this submission — it's included
  purely as evidence of prior, related work.

Thank you for reviewing my submission.
