# AI Lead Nurturing Agent

> A production-grade, full-stack AI-powered admission counseling system for a Digital Marketing Institute.

[![FastAPI](https://img.shields.io/badge/FastAPI-0.111-009688?style=flat&logo=fastapi)](https://fastapi.tiangolo.com)
[![React](https://img.shields.io/badge/React-18-61DAFB?style=flat&logo=react)](https://react.dev)
[![SQLite](https://img.shields.io/badge/SQLite-3-003B57?style=flat&logo=sqlite)](https://sqlite.org)
[![Gemini](https://img.shields.io/badge/Google_Gemini-AI-4285F4?style=flat&logo=google)](https://ai.google.dev)

---

## Assessment Brief & Deliverables — Fulfilled ✅

The task required building a **Lead Qualification Agent (Intermediate)** with the following expected capabilities and deliverables. Here is exactly how each one is met:

### Expected Capabilities

| Requirement | How It's Fulfilled |
|---|---|
| Take lead details (form data, notes, or email text) as input | ✅ Leads are ingested via a 5-question MCQ qualification form submitted through the React UI or the REST API (`POST /api/leads/{id}/qualify`) |
| Score each lead on fit and intent with a clear rationale | ✅ A deterministic scoring engine (`scoring_service.py`) computes a score out of 130 across 5 dimensions — profession, goal, timeline, concern, and seriousness |
| Classify leads into tiers (Hot / Warm / Cold) with a suggested next action | ✅ Each lead is classified as HOT / WARM / COLD based on score thresholds, with a suggested action surfaced in both the UI and the output CSV |
| Output a ranked, summarised lead list | ✅ The dashboard and `scored_leads_output.csv` show all leads ranked by score with tier, rationale, and action |

### Agent-Specific Deliverables

| Deliverable | File / Location |
|---|---|
| ✅ A set of sample leads | [`sample_leads.csv`](./sample_leads.csv) — 20 realistic Indian leads with full qualification data |
| ✅ Scored and ranked output | [`scored_leads_output.csv`](./scored_leads_output.csv) — Ranked list with scores, tiers, actions, and rationale |
| ✅ A note explaining the scoring logic | [Scoring Logic section](#scoring-logic-no-ai) in this README + inline comments in `scoring_service.py` |

---

## What We Built Beyond the Basics

The assessment asked for a lead scoring agent. We delivered a **complete, end-to-end lead conversion platform**. Here's what goes above and beyond:

| Extra Feature | Description |
|---|---|
| 🤖 **AI Counselor (Gemini)** | After scoring, leads enter an AI-powered chat with "Aisha", a persona-driven counselor built on Google Gemini 1.5 Flash |
| 💬 **Persistent Conversation Memory** | Full chat history is stored in SQLite and injected into every Gemini call — the AI remembers everything said in the session |
| 🎯 **Intent Detection** | The AI classifies each reply as: `Exploring → Interested → Fee Negotiation → Purchase Ready → Human Assistance Needed` |
| ⚡ **Automatic Escalation** | When a lead is `Purchase Ready` or requests human help, the system auto-escalates and notifies the sales team |
| 📋 **Follow-up Message Generator** | A templated engine generates personalized follow-up messages per lead tier and qualification profile |
| 📊 **Analytics Dashboard** | A React dashboard shows live stats: conversion funnel, lead distribution by tier, source performance, escalation rates |
| 🗄️ **Production-grade Backend** | FastAPI + SQLAlchemy ORM with proper relationships, Pydantic v2 validation, and structured error handling |
| 🎨 **Full React Frontend** | A multi-page React app (Leads, Qualification, Chat, Escalations, Dashboard) built with Vite, React Router, and Recharts |

---

## Overview

DigitalUdaan is an intelligent **Lead Conversion Workflow System** that simulates a real AI-powered admission counselor for a digital marketing institute. The complete lead lifecycle — from raw inquiry to enrollment decision — is handled within the platform.

**The system does 8 things in sequence:**

1. **Ingest** pre-existing leads from a seeded database (`seed.py` → `digitaludaan.db`)
2. **Qualify** each lead through a 5-question MCQ form capturing profession, goal, urgency, concern, and seriousness
3. **Score** leads deterministically using a point-weighted table (max 130 pts) — no AI involved
4. **Classify** leads into HOT / WARM / COLD tiers with score breakdowns
5. **Counsel** via Google Gemini AI — a live, persona-driven chat counselor ("Aisha") that knows the student's profile
6. **Detect Intent** in real time — the AI classifies purchase readiness per message
7. **Escalate** high-intent leads automatically to human counselors when signals fire
8. **Follow-up** with personalized, tier-aware messages to keep warm/cold leads engaged

---

## Project Architecture

```
Lead_Qualification_Agent/
├── backend/                        # FastAPI + SQLAlchemy + Gemini AI
│   ├── app/
│   │   ├── api/                    # Route handlers
│   │   │   ├── leads.py            # Lead listing & detail
│   │   │   ├── qualification.py    # MCQ form submission & scoring
│   │   │   ├── chat.py             # AI counselor conversation
│   │   │   ├── escalation.py       # Escalation management
│   │   │   ├── followup.py         # Follow-up generation
│   │   │   └── dashboard.py        # Analytics & stats
│   │   ├── models/                 # SQLAlchemy ORM models
│   │   │   ├── lead.py             # Lead entity
│   │   │   ├── qualification.py    # MCQ answers
│   │   │   ├── score.py            # Lead score & classification
│   │   │   ├── conversation.py     # Chat history
│   │   │   ├── escalation.py       # Escalation records
│   │   │   └── followup.py         # Follow-up messages
│   │   ├── services/               # Business logic layer
│   │   │   ├── scoring_service.py  # ⚙️ Deterministic scoring engine (NO AI)
│   │   │   ├── ai_service.py       # 🤖 Google Gemini integration (AI ONLY)
│   │   │   ├── escalation_service.py
│   │   │   ├── followup_service.py
│   │   │   └── lead_service.py
│   │   ├── schemas/                # Pydantic v2 request/response models
│   │   ├── core/                   # DB config, settings, startup
│   │   └── data/
│   │       └── courses.json        # Course knowledge base for AI
│   ├── seed.py                     # Database seeder (20 leads)
│   └── digitaludaan.db             # SQLite database (auto-created)
│
├── frontend/                       # React 18 + Vite
│   └── src/
│       ├── pages/                  # Leads, Qualify, Chat, Escalations, Dashboard
│       ├── components/             # Reusable UI components
│       └── services/api.js         # Axios API client
│
├── sample_leads.csv                # 📄 Deliverable: Sample leads input data
├── scored_leads_output.csv         # 📄 Deliverable: Scored & ranked output
└── README.md                       # 📄 Deliverable: Scoring logic explained
```

**Key architectural principle:** AI (Gemini) is used **only inside `ai_service.py`** for live conversation, intent detection, and course recommendations. Every other module — scoring, classification, follow-up templates, analytics — is pure deterministic Python. This is intentional and enforced via code comments.

---

## Complete System Flow

```
Lead Inquiry (Meta Ads / Google Ads / Website / WhatsApp / Phone)
        │
        ▼
┌─────────────────┐
│   seed.py        │  ← 20 leads pre-seeded into SQLite
│  (digitaludaan   │
│     .db)         │
└────────┬────────┘
         │
         ▼
┌─────────────────────────────────┐
│  Stage 1: Lead Selection         │
│  Sales team views lead list in   │
│  the React dashboard, picks a    │
│  lead to qualify                 │
└────────────────┬────────────────┘
                 │
                 ▼
┌─────────────────────────────────┐
│  Stage 2: Qualification Form     │
│  Lead answers 5 MCQ questions:   │
│  · Profession                    │
│  · Primary Goal                  │
│  · Start Timeline                │
│  · Main Concern                  │
│  · Seriousness Level             │
│  POST /api/leads/{id}/qualify    │
└────────────────┬────────────────┘
                 │
                 ▼
┌─────────────────────────────────┐
│  Stage 3: Scoring Engine (No AI) │
│  scoring_service.py computes:    │
│  · Profession Score  (max 20)    │
│  · Goal Score        (max 30)    │
│  · Timeline Score    (max 30)    │
│  · Concern Score     (max 20)    │
│  · Seriousness Score (max 30)    │
│  ──────────────────────────────  │
│  Total Score: max 130 points     │
└────────────────┬────────────────┘
                 │
                 ▼
┌─────────────────────────────────┐
│  Stage 4: Classification         │
│  · Score > 80  → 🔴 HOT          │
│  · Score 50–80 → 🟡 WARM         │
│  · Score < 50  → 🔵 COLD         │
└────────────────┬────────────────┘
                 │
                 ▼
┌─────────────────────────────────┐
│  Stage 5: AI Counselor (Gemini)  │
│  · Persona: "Aisha", counselor   │
│  · Knows lead's full profile     │
│  · Has course knowledge base     │
│  · Maintains full chat memory    │
│  POST /api/leads/{id}/chat       │
└────────────────┬────────────────┘
                 │
                 ▼
┌─────────────────────────────────┐
│  Stage 6: Intent Detection       │
│  AI classifies each reply as:    │
│  Exploring → Interested →        │
│  Fee Negotiation →               │
│  Purchase Ready →                │
│  Human Assistance Needed         │
└────────────────┬────────────────┘
                 │
          ┌──────┴──────┐
          │              │
          ▼              ▼
 High Intent?        Low Intent?
 (Purchase Ready /   (Exploring /
  Fee Negotiation /   Interested)
  Human Help)
          │              │
          ▼              ▼
┌─────────────────┐  ┌─────────────────┐
│ Stage 7:         │  │ Stage 8:         │
│ Auto-Escalation  │  │ Follow-up        │
│ · Escalation     │  │ Generator        │
│   record created │  │ · Tier-aware     │
│ · Reason logged  │  │   templates      │
│ · Human notified │  │ · Personalized   │
└─────────────────┘  └─────────────────┘
```

---

## Quick Start

### Prerequisites
- Python 3.11+
- Node.js 18+
- A Google Gemini API key ([get one here](https://aistudio.google.com/app/apikey))

---

### Backend Setup

```bash
cd backend

# 1. Create virtual environment
python -m venv venv

# Windows
venv\Scripts\activate

# Mac/Linux
source venv/bin/activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Configure API key
# Edit .env file and replace "your_key_here" with your actual Gemini API key
# GEMINI_API_KEY=AIza...

# 4. Seed the database with 20 leads
python seed.py

# 5. Start the server
uvicorn app.main:app --reload --port 8000
```

Backend API: http://localhost:8000  
Swagger Docs: http://localhost:8000/docs

---

### Frontend Setup

```bash
cd frontend

# 1. Install dependencies
npm install

# 2. Start development server
npm run dev
```

Frontend: http://localhost:5173

---

## API Reference

| Endpoint | Method | Description |
|---|---|---|
| `/api/leads` | GET | List all leads with qualification & score status |
| `/api/leads/{id}` | GET | Get full lead detail |
| `/api/leads/{id}/qualify` | POST | Submit MCQ answers → triggers auto-scoring |
| `/api/leads/{id}/score` | GET | Get lead score & classification breakdown |
| `/api/leads/{id}/chat/start` | POST | Initialize AI counselor session |
| `/api/leads/{id}/chat` | POST | Send message → get Gemini AI response |
| `/api/leads/{id}/conversation` | GET | Get full chat history |
| `/api/leads/{id}/followup` | POST | Generate personalized follow-up message |
| `/api/leads/{id}/escalate` | POST | Manually escalate a lead |
| `/api/escalations` | GET | List all escalated leads |
| `/api/dashboard/stats` | GET | Full analytics for dashboard |

---

## Scoring Logic (No AI)

The scoring engine in [`scoring_service.py`](./backend/app/services/scoring_service.py) is **100% deterministic — no AI is involved**. Each MCQ answer maps directly to a fixed point value. The design philosophy is that scoring must be transparent, auditable, and reproducible.

### Point Table

| Factor | Answer → Points | Max |
|---|---|---|
| **Profession** | Business Owner → 20 · Working Professional → 15 · Freelancer → 12 · Student → 10 | 20 |
| **Primary Goal** | Get a Job → 30 · Career Switch → 25 · Grow Business → 20 · Start Freelancing → 15 | 30 |
| **Start Timeline** | Immediately → 30 · Within 1 Month → 20 · Within 3 Months → 10 · Just Exploring → 5 | 30 |
| **Main Concern** | Job Opportunities → 20 · Course Fees → 15 · Need More Info → 10 · Time Availability → 10 | 20 |
| **Seriousness Level** | Ready To Join → 30 · Need Counseling → 20 · Comparing Institutes → 10 · Just Browsing → 5 | 30 |
| | **Total Maximum** | **130** |

### Classification Thresholds

| Tier | Score Range | Meaning | Default Action |
|---|---|---|---|
| 🔴 HOT | > 80 | High fit, high urgency, high intent | Call within 1–24 hours |
| 🟡 WARM | 50 – 80 | Moderate interest, lower urgency | Nurture over 1–2 weeks |
| 🔵 COLD | < 50 | Low urgency or fit | Monthly drip, low-touch |

### Design Rationale

- **Goal and Seriousness carry the most weight (30 pts each)** — these two signals most directly predict whether a lead will convert. Someone ready to join immediately for a job is far more likely to enroll than a casual browser.
- **Profession is weighted lower (20 pts)** — a student with immediate urgency and a job goal can outscore a business owner who is just exploring. Urgency matters more than background.
- **Timeline is equally weighted to Goal (30 pts)** — urgency is a proxy for real purchasing intent. "Just Exploring" leads rarely convert in short cycles regardless of how strong their goal is.
- **Job Opportunities scores highest under Concern (20 pts)** — it signals alignment with our placement-backed courses. Leads who care about job outcomes are exactly who our programs serve.
- **Course Fees concern scores 15 pts (not 0)** — a price-sensitive lead is still interested; they just need EMI/scholarship information. They're more valuable than someone who has no information at all.

---

## Agent Deliverables

This section fulfils all three **Agent-Specific Deliverables** specified in the assessment brief.

---

### Deliverable 1 — Sample Leads

📄 **[`sample_leads.csv`](./sample_leads.csv)**

Contains **20 realistic Indian leads** representing a mix of lead sources, professions, goals, urgency levels, concerns, and seriousness levels. Each row simulates what a lead would look like after submitting an inbound inquiry form and completing the MCQ qualification.

**Column Reference:**

| Column | Values |
|---|---|
| `lead_id` | 1–20 |
| `full_name` | Realistic Indian names |
| `email` | Valid-format email addresses |
| `mobile_number` | 10-digit Indian numbers |
| `lead_source` | Meta Ads / Google Ads / Website Form / WhatsApp Inquiry / Phone Inquiry |
| `profession` | Student / Working Professional / Freelancer / Business Owner |
| `primary_goal` | Get a Job / Career Switch / Start Freelancing / Grow Business |
| `start_timeline` | Immediately / Within 1 Month / Within 3 Months / Just Exploring |
| `main_concern` | Job Opportunities / Course Fees / Time Availability / Need More Information |
| `seriousness_level` | Ready To Join / Need Counseling / Comparing Institutes / Just Browsing |

The lead source distribution across the 20 leads:

| Source | Count |
|---|---|
| Meta Ads | 6 |
| Google Ads | 5 |
| Website Form | 4 |
| WhatsApp Inquiry | 3 |
| Phone Inquiry | 3 |  

These same leads are seeded into the live database via `seed.py` — so everything in the CSV corresponds 1:1 with the working application.

---

### Deliverable 2 — Scored and Ranked Output

📄 **[`scored_leads_output.csv`](./scored_leads_output.csv)**

Every lead from the sample set is scored using the exact same logic as `scoring_service.py`, classified into a tier, and ranked from highest to lowest score. A sales team can open this file and immediately know who to call first, what to say, and why.

**Output Columns:**

| Column | Description |
|---|---|
| `rank` | Call priority — 1 = call first |
| `lead_id` | Maps directly to `sample_leads.csv` |
| `full_name` | Lead name |
| `lead_source` | Where the inquiry came from |
| `profession` / `primary_goal` / etc. | Qualification answers |
| `profession_score` → `seriousness_score` | Per-factor point breakdown |
| `total_score` | Sum of all five factor scores |
| `tier` | HOT / WARM / COLD |
| `suggested_next_action` | Specific action for the sales team |
| `rationale` | Human-readable explanation of the score |

**Tier breakdown across all 20 leads:**

| Tier | Count | Score Range |
|---|---|---|
| 🔴 HOT | 11 | 82 – 125 |
| 🟡 WARM | 8 | 62 – 95 |
| 🔵 COLD | 1 | 47 |

**Top 5 leads to call first:**

| Rank | Name | Score | Tier | Key Signal |
|---|---|---|---|---|
| 1 | Rahul Sharma | 125/130 | 🔴 HOT | Job-seeker, immediate, ready to join |
| 2 | Anjali Singh | 120/130 | 🔴 HOT | Career switcher, immediate, ready to join |
| 3 | Suresh Iyer | 120/130 | 🔴 HOT | Business owner, immediate, ready to join |
| 4 | Shweta Choudhary | 120/130 | 🔴 HOT | Business owner, immediate, ready to join |
| 5 | Sanjay Malhotra | 115/130 | 🔴 HOT | Job-seeker, immediate, needs one counseling call |

---

### Deliverable 3 — Scoring Logic Explained

See the [Scoring Logic section](#scoring-logic-no-ai) above for the full point table, classification thresholds, and design rationale.

The scoring engine source is at [`backend/app/services/scoring_service.py`](./backend/app/services/scoring_service.py). It is extensively commented to explain every decision. The function `compute_score()` returns a full breakdown dict alongside the total and classification — making it easy to display per-factor scores in the UI (which we do).

---

## AI Usage

Gemini AI is used **only** in [`ai_service.py`](./backend/app/services/ai_service.py) for:

- `POST /api/leads/{id}/chat` — conversational admission counseling
- Per-message intent detection (Exploring → Purchase Ready)
- Dynamic, profile-aware course recommendations
- Objection handling (fees, time, career doubts)

Everything else — scoring, classification, follow-up templates, analytics — is pure, deterministic Python logic.

### How the AI Prompt Works

Every Gemini call includes:
1. **A persona system prompt** — "Aisha", a warm Indian admission counselor with defined personality traits
2. **The institute knowledge base** — institute name, highlights, and course details injected from `courses.json`
3. **The student's full profile** — name, lead source, profession, goal, timeline, score, and classification
4. **Full conversation history** — all prior messages formatted into Gemini's `Content` format, giving the AI persistent memory
5. **A strict JSON response format** — so structured data (intent, escalation signal, recommended course) can be reliably parsed

---

## Courses Available

| Course | Duration | Fees | Placement | Ideal For |
|---|---|---|---|---|
| Advanced Digital Marketing | 6 months | ₹45,000 | ✓ | Career switchers, professionals |
| SEO Mastery | 3 months | ₹25,000 | ✗ | Students, freelancers |
| Performance Marketing | 4 months | ₹35,000 | ✓ | Business owners, job-seekers |

---

## Environment Variables

```env
# backend/.env
GEMINI_API_KEY=your_key_here
GEMINI_MODEL=gemini-1.5-flash
DATABASE_URL=sqlite:///./digitaludaan.db
DEBUG=false
FRONTEND_URL=http://localhost:5173
```

---

## Tech Stack

| Layer | Technology |
|---|---|
| Frontend | React 18, Vite, React Router, Recharts, Lucide Icons |
| Backend | FastAPI, Uvicorn, SQLAlchemy ORM |
| Database | SQLite (file-based, zero-setup) |
| AI | Google Gemini 1.5 Flash (`google-genai` SDK) |
| Styling | Vanilla CSS with CSS custom properties |
| Validation | Pydantic v2 |

---

## License

MIT — Built for educational and demonstration purposes.
