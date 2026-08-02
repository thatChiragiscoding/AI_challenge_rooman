# AI Lead Nurturing Agent — DigitalUdaan

> A production-grade, full-stack AI-powered admission counseling system for a Digital Marketing Institute.

[![FastAPI](https://img.shields.io/badge/FastAPI-0.111-009688?style=flat&logo=fastapi)](https://fastapi.tiangolo.com)
[![React](https://img.shields.io/badge/React-18-61DAFB?style=flat&logo=react)](https://react.dev)
[![SQLite](https://img.shields.io/badge/SQLite-3-003B57?style=flat&logo=sqlite)](https://sqlite.org)
[![Gemini](https://img.shields.io/badge/Google_Gemini-AI-4285F4?style=flat&logo=google)](https://ai.google.dev)

---

## Overview

DigitalUdaan is an intelligent **Lead Conversion Workflow System** that simulates a real AI-powered admission counselor. The system:

1. Manages pre-existing leads from an institute database
2. Runs MCQ-based qualification forms
3. Scores leads deterministically (no AI)
4. Classifies them as HOT / WARM / COLD
5. Initiates AI-powered counseling conversations using Google Gemini
6. Detects purchase intent from conversations
7. Escalates high-intent leads to human counselors
8. Generates personalized follow-up messages

---

## Architecture

```
DigitalUdaan/
├── backend/         # FastAPI + SQLAlchemy + Gemini AI
└── frontend/        # React + Vite + Recharts
```

**Key architectural decision**: AI (Gemini) is used ONLY for counseling conversations, intent detection, and course recommendations. All other logic — scoring, classification, follow-up templates, analytics — is deterministic Python code.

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
| `/api/leads` | GET | List all leads |
| `/api/leads/{id}` | GET | Get lead detail |
| `/api/leads/{id}/qualify` | POST | Submit MCQ answers + auto-score |
| `/api/leads/{id}/score` | GET | Get lead score & classification |
| `/api/leads/{id}/chat/start` | POST | Initialize AI conversation |
| `/api/leads/{id}/chat` | POST | Send message to AI counselor |
| `/api/leads/{id}/conversation` | GET | Get full chat history |
| `/api/leads/{id}/followup` | POST | Generate follow-up message |
| `/api/leads/{id}/escalate` | POST | Escalate lead manually |
| `/api/escalations` | GET | List all escalated leads |
| `/api/dashboard/stats` | GET | Dashboard analytics |

---

## Scoring Logic (No AI)

| Factor | Options | Points |
|---|---|---|
| Profession | Business Owner / Working Professional / Freelancer / Student | 20 / 15 / 12 / 10 |
| Goal | Get a Job / Career Switch / Grow Business / Freelancing | 30 / 25 / 20 / 15 |
| Timeline | Immediately / 1 Month / 3 Months / Exploring | 30 / 20 / 10 / 5 |
| Concern | Job Opportunities / Fees / Info / Time | 20 / 15 / 10 / 10 |
| Seriousness | Ready to Join / Counseling / Comparing / Browsing | 30 / 20 / 10 / 5 |
| **Max** | | **130** |

- **HOT** > 80
- **WARM** 50–80  
- **COLD** < 50

---

## AI Usage

Gemini AI is used **only** for:
- `POST /api/leads/{id}/chat` — conversational counseling
- Intent detection within conversation
- Dynamic course recommendations
- Objection handling

Everything else is pure Python logic.

---

## Courses Available

| Course | Duration | Fees | Placement |
|---|---|---|---|
| Advanced Digital Marketing | 6 months | ₹45,000 | ✓ |
| SEO Mastery | 3 months | ₹25,000 | ✗ |
| Performance Marketing | 4 months | ₹35,000 | ✓ |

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
| AI | Google Gemini 1.5 Flash |
| Styling | Vanilla CSS with CSS custom properties |

---

## License

MIT — Built for educational and demonstration purposes.
