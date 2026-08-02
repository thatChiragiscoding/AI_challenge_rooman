# PROJECT STRUCTURE EXPLAINED
## DigitalUdaan — AI Lead Nurturing Agent

This document explains every file in the project: why it exists, what it does, and how it connects to other parts of the system.

---

## Root Level

```
DigitalUdaan/
├── backend/
├── frontend/
├── .gitignore
├── README.md
└── PROJECT_STRUCTURE_EXPLAINED.md  ← You are here
```

### `.gitignore`
**Why**: Prevents sensitive and generated files from being committed to version control.
**What**: Lists patterns for Python caches, virtual environments, `.env` files, SQLite databases, and `node_modules`.
**Critical**: The `.env` file is explicitly excluded to protect the Gemini API key from accidental exposure.

### `README.md`
**Why**: Entry point for anyone opening the project — developers, reviewers, or hiring managers.
**What**: Quick-start instructions, API reference table, scoring logic table, environment variable guide, and tech stack overview.

---

## Backend Directory

```
backend/
├── app/
│   ├── __init__.py
│   ├── main.py
│   ├── api/
│   ├── core/
│   ├── data/
│   ├── models/
│   ├── schemas/
│   └── services/
├── .env
├── requirements.txt
└── seed.py
```

---

### `backend/.env`
**Why**: Stores all environment-specific configuration.
**What**: Contains `GEMINI_API_KEY`, `GEMINI_MODEL`, `DATABASE_URL`, `DEBUG`, and `FRONTEND_URL`.
**Connection**: Loaded by `app/core/config.py` using `pydantic-settings`. Never committed to git.

---

### `backend/requirements.txt`
**Why**: Reproducible Python dependency installation.
**What**: Lists all required packages with pinned versions:
- `fastapi` — Web framework
- `uvicorn` — ASGI server
- `sqlalchemy` — ORM
- `pydantic-settings` — Environment config
- `google-generativeai` — Gemini AI SDK
- `python-dotenv` — .env loader

---

### `backend/seed.py`
**Why**: Simulates the "existing leads database" premise of the application.
**What**: Creates all database tables and inserts 20 realistic Indian leads with names, emails, mobile numbers, and lead sources.
**Connection**: Calls `create_tables()` from `database.py` and uses the `Lead` model to insert records. Run once before starting the server.
**Run**: `python seed.py` from the `backend/` directory.

---

### `backend/app/__init__.py`
**Why**: Makes `app/` a Python package, enabling `from app.xxx import yyy` style imports.

---

### `backend/app/main.py`
**Why**: The FastAPI application entry point — the file uvicorn runs.
**What**:
- Creates the `FastAPI` app instance with OpenAPI metadata
- Configures CORS middleware to allow React frontend requests
- Registers all API routers (leads, qualification, chat, dashboard, followup, escalation)
- Defines `lifespan` context manager to run `create_tables()` on startup
- Provides `/health` and `/` health check endpoints
**Connection**: Imports all routers from `app/api/`. Imports `create_tables` from `database.py`. Imports `settings` from `config.py`.

---

## Core Module (`app/core/`)

### `app/core/__init__.py`
Makes `core/` a package.

### `app/core/config.py`
**Why**: Centralized, validated configuration management.
**What**: Defines a `Settings` Pydantic model that reads all values from `.env`. Provides a cached `get_settings()` function and a module-level `settings` singleton.
**Connection**: Imported by `database.py`, `ai_service.py`, and `main.py`. Any module needing config imports `from app.core.config import settings`.

### `app/core/database.py`
**Why**: Single source of truth for database connectivity.
**What**:
- Creates the SQLAlchemy `engine` connected to SQLite
- Creates the `SessionLocal` factory for database sessions
- Defines the `Base` declarative class all ORM models inherit from
- Provides `get_db()` generator for FastAPI dependency injection
- Provides `create_tables()` to initialize the schema on startup
**Connection**: All ORM models import `Base` from here. All API route handlers use `Depends(get_db)`.

---

## Data Directory (`app/data/`)

### `app/data/courses.json`
**Why**: Provides the AI counselor with accurate, structured course information without using RAG or embeddings.
**What**: Contains 3 courses (Advanced Digital Marketing, SEO Mastery, Performance Marketing) with duration, fees, EMI availability, placement details, modules list, ideal student profiles, and career outcomes.
**Connection**: Loaded once at module level in `ai_service.py` and injected into every Gemini system prompt. The AI uses this to give accurate, factual course recommendations.
**Design Decision**: RAG and vector databases are intentionally forbidden. Passing a structured JSON directly into the system prompt is simpler, more reliable, and perfectly adequate for 3 courses.

---

## ORM Models (`app/models/`)

All models inherit from `Base` (imported from `database.py`) and represent database tables.

### `app/models/__init__.py`
Re-exports all models for clean imports and ensures SQLAlchemy registers all tables when `create_tables()` is called.

### `app/models/lead.py` — `Lead` table
**Why**: Represents a pre-existing lead in the institute database.
**Fields**: `id`, `full_name`, `email`, `mobile_number`, `lead_source`, `created_at`
**Relationships**: One-to-one with `Qualification`, `LeadScore`, `Escalation`, `FollowUp`. One-to-many with `Conversation`.
**Connection**: Seeded by `seed.py`. Read by lead APIs. Referenced by all other models via foreign key.

### `app/models/qualification.py` — `Qualification` table
**Why**: Stores MCQ answers from Stage 3.
**Fields**: `lead_id` (FK), `profession`, `primary_goal`, `start_timeline`, `main_concern`, `seriousness_level`, `submitted_at`
**Connection**: Created by `POST /api/leads/{id}/qualify`. Read by `scoring_service.py` to compute the score.

### `app/models/score.py` — `LeadScore` table
**Why**: Stores the computed numeric score and classification (Stage 4 & 5).
**Fields**: `lead_id` (FK), individual category scores, `total_score`, `classification` (HOT/WARM/COLD), `computed_at`
**Connection**: Written by `scoring_service.py`. Read by `ai_service.py` to build AI context. Read by `followup_service.py` to pick the right template.

### `app/models/conversation.py` — `Conversation` table
**Why**: Persistent storage for every chat message — enables conversation memory.
**Fields**: `lead_id` (FK), `role` (user/assistant), `content`, `detected_intent`, `recommended_course`, `should_escalate`, `escalation_reason`, `created_at`
**Design**: Each row is one message. The full history is loaded and passed to Gemini on every new message — this is how persistent conversation memory is achieved without a vector database.
**Connection**: Written by `POST /api/leads/{id}/chat`. Read by `ai_service.py` to build conversation history. Read by `GET /api/leads/{id}/conversation`.

### `app/models/escalation.py` — `Escalation` table
**Why**: Records when and why a lead is escalated to a human counselor (Stage 7).
**Fields**: `lead_id` (FK), `reason`, `trigger_intent`, `status` (pending/assigned/resolved), `escalated_at`, `resolved_at`
**Connection**: Created by `escalation_service.py` when AI detects high-intent. Read by `GET /api/leads/{id}/escalation` and `GET /api/escalations`.

### `app/models/followup.py` — `FollowUp` table
**Why**: Stores generated follow-up messages (Stage 8).
**Fields**: `lead_id` (FK), `message`, `template_used` (HOT/WARM/COLD), `channel`, `status`, `generated_at`, `sent_at`
**Connection**: Created by `followup_service.py`. Triggered by `POST /api/leads/{id}/followup`.

---

## Pydantic Schemas (`app/schemas/`)

Schemas define the shape of API requests and responses. They are separate from ORM models.

### `app/schemas/qualification.py`
**Why**: Validates that MCQ answers are exactly one of the allowed options.
**What**: `QualificationSubmit` (request) validates all 5 fields against their allowed option lists using Pydantic validators. Prevents invalid data from reaching the scoring engine.

### `app/schemas/score.py`
**Why**: Standardizes the score response format.
**What**: `LeadScoreResponse` with all individual scores and classification.

### `app/schemas/conversation.py`
**Why**: Standardizes chat request and response formats.
**What**: `ChatMessageRequest` (just `message: str`), `ChatMessageResponse` (full message with intent metadata).

### `app/schemas/escalation.py`, `followup.py`, `dashboard.py`, `lead.py`
Each schema file standardizes the API response for its domain. Keeps API contracts explicit and self-documenting.

---

## Services (`app/services/`)

The service layer contains all business logic. API route handlers delegate to services — keeping routes thin and logic reusable.

### `app/services/scoring_service.py`
**Why**: The rule-based lead scoring engine (Stage 4 & 5).
**What**:
- Defines scoring lookup tables (`PROFESSION_SCORES`, `GOAL_SCORES`, etc.) as Python dictionaries
- `compute_score(qualification)` — sums scores from each table
- `classify_lead(score)` — returns HOT/WARM/COLD based on thresholds (80/50)
- `score_and_classify_lead()` — orchestrates and persists the result
**AI Policy**: 🚫 NO AI. Every line is deterministic math and dictionary lookup.
**Connection**: Called by `qualification.py` (API router) after saving MCQ answers.

### `app/services/lead_service.py`
**Why**: Data access layer for lead retrieval.
**What**: `get_all_leads()` and `get_lead_detail()` — compute status flags (`is_qualified`, `has_conversation`, etc.) by querying related tables.
**Connection**: Called by `leads.py` (API router).

### `app/services/followup_service.py`
**Why**: Template-based follow-up message generation (Stage 8).
**What**: Defines `TEMPLATES` dict with HOT/WARM/COLD templates containing personalized variables. `generate_followup()` picks the right template and fills `{name}` with the lead's first name.
**AI Policy**: 🚫 NO AI. Pure string template filling.
**Connection**: Called by `followup.py` (API router). Uses `LeadScore.classification` to select the template.

### `app/services/escalation_service.py`
**Why**: Manages escalation creation and retrieval (Stage 7).
**What**: `ESCALATION_TRIGGERS` set defines which intents cause escalation. `should_escalate(intent)` — checks membership. `create_escalation()` — persists the escalation record. `resolve_escalation()` — marks as resolved.
**AI Policy**: 🚫 NO AI. The *decision* of whether to escalate is deterministic (intent membership check). The AI only detects the intent.
**Connection**: Called by `chat.py` (API router) after receiving the AI response.

### `app/services/ai_service.py` ⭐ THE AI MODULE
**Why**: The only module that communicates with Google Gemini.
**What**:
- `_build_system_prompt()` — constructs a rich, personalized system prompt including:
  - Counselor persona (Aisha)
  - Institute details
  - Full course knowledge base (from `courses.json`)
  - Student's qualification profile
  - Conversation instructions
  - Mandatory JSON response format
- `_format_history_for_gemini()` — converts DB conversation records to Gemini's history format
- `get_ai_counselor_response()` — the main function:
  1. Loads qualification + score from DB
  2. Builds system prompt
  3. Loads full conversation history
  4. Starts a Gemini `ChatSession` with history (this is how memory works)
  5. Sends new message
  6. Parses JSON response
  7. Returns `(message, intent, recommended_course, should_escalate, escalation_reason)`
- `_parse_ai_response()` — strips markdown fences, parses JSON, validates intent, falls back gracefully
**AI Policy**: ✅ AI USED HERE. This is the ONLY file that calls `google.generativeai`.
**Connection**: Called by `chat.py` (API router). Uses `Conversation` model for history. Uses `courses.json` for knowledge.

---

## API Routes (`app/api/`)

All routers follow RESTful conventions and delegate business logic to services.

### `app/api/leads.py`
**Endpoints**: `GET /api/leads`, `GET /api/leads/{id}`
**Why**: Lists all leads and returns full lead detail with all relationships.

### `app/api/qualification.py`
**Endpoints**: `POST /api/leads/{id}/qualify`, `GET /api/leads/{id}/score`
**Why**: Handles Stage 3 (MCQ submission) + triggers Stage 4+5 (scoring + classification).
**Flow**: Validate → Upsert Qualification → Call `score_and_classify_lead()` → Return result.

### `app/api/chat.py`
**Endpoints**: `POST /api/leads/{id}/chat/start`, `POST /api/leads/{id}/chat`, `GET /api/leads/{id}/conversation`
**Why**: The main AI conversation interface (Stage 6).
**Flow** (for `/chat`): Save user message → Call `get_ai_counselor_response()` → Check escalation → Save AI response → Return.

### `app/api/dashboard.py`
**Endpoints**: `GET /api/dashboard/stats`
**Why**: Aggregates analytics for the admin dashboard using SQL `COUNT` queries.
**AI Policy**: 🚫 NO AI. Pure SQL aggregations via SQLAlchemy.

### `app/api/followup.py`
**Endpoints**: `POST /api/leads/{id}/followup`, `GET /api/leads/{id}/followup`
**Why**: Stage 8 — generates and retrieves follow-up messages.

### `app/api/escalation.py`
**Endpoints**: `GET /api/leads/{id}/escalation`, `POST /api/leads/{id}/escalate`, `GET /api/escalations`, `PATCH /api/leads/{id}/escalation/resolve`
**Why**: Stage 7 — manages escalation records for human counselor workflow.

---

## Frontend Directory

```
frontend/
├── index.html
├── vite.config.js
├── package.json
└── src/
    ├── main.jsx
    ├── App.jsx
    ├── index.css
    ├── App.css
    ├── services/
    │   └── api.js
    ├── components/
    │   ├── Sidebar.jsx
    │   ├── StatusBadge.jsx
    │   ├── ScoreGauge.jsx
    │   ├── EscalationAlert.jsx
    │   └── WorkflowStepper.jsx
    └── pages/
        ├── Dashboard.jsx
        ├── LeadsList.jsx
        ├── LeadDetail.jsx
        ├── Qualification.jsx
        ├── Chat.jsx
        └── Escalations.jsx
```

---

### `frontend/index.html`
**Why**: Root HTML document for the Vite React app.
**What**: Imports Inter font from Google Fonts, sets meta tags for SEO, and mounts the React app via `<div id="root">`.

### `frontend/src/main.jsx`
**Why**: React application entry point.
**What**: Renders the `App` component inside `BrowserRouter` (enables client-side routing) and `StrictMode`.

### `frontend/src/App.jsx`
**Why**: Root component that defines the application layout and all routes.
**What**: Renders `Sidebar` + `<main>` content area. Uses React Router `<Routes>` to map URLs to page components.

### `frontend/src/index.css`
**Why**: The global design system for the entire application.
**What**: Defines CSS custom properties (design tokens) for all colors, spacing, typography, shadows, and border radii. Contains styles for every reusable pattern: cards, tables, buttons, badges, chat interface, MCQ options, progress bars, score gauge, empty states, loading spinners, sidebar, stepper, etc.
**Design**: Light theme, Inter font, primary color `#5B8DEF`. No dark theme. No utility-class framework.

---

### `frontend/src/services/api.js`
**Why**: Centralized API client — all backend calls go through here.
**What**: Creates an Axios instance with base URL, 30s timeout (for AI responses), and an error interceptor that normalizes error messages. Exports organized API modules: `leadsApi`, `qualificationApi`, `chatApi`, `escalationApi`, `followupApi`, `dashboardApi`.
**Connection**: Imported by all page components. Timeout is 30s to handle Gemini AI response latency.

---

### `frontend/src/components/`

#### `Sidebar.jsx`
**Why**: Persistent navigation available on all pages.
**What**: Fixed left sidebar with logo, nav items (Dashboard, All Leads, Escalations), and admin footer. Uses `NavLink` from React Router for active state detection.

#### `StatusBadge.jsx`
**Why**: Consistent visual representation of HOT/WARM/COLD classification.
**What**: Renders a colored pill badge with emoji (🔥/🌤️/❄️) based on classification string. Falls back to "Unqualified" gray badge.

#### `ScoreGauge.jsx`
**Why**: Visually communicates lead quality at a glance.
**What**: SVG-based circular progress gauge. Score percentage fills the ring. Color changes based on classification (red=HOT, amber=WARM, indigo=COLD). Displays score number in the center.

#### `EscalationAlert.jsx`
**Why**: Prominent warning when a lead has been escalated.
**What**: Orange alert banner displaying escalation intent and reason. Shown at the top of the lead detail page when escalation exists.

#### `WorkflowStepper.jsx`
**Why**: Shows where a lead is in the 6-stage workflow.
**What**: Horizontal stepper with circles and labels for each stage: Lead Created → Qualification → Scored → AI Counseling → Escalation Check → Follow-up. Stages are marked complete/active/pending based on lead's status flags.

---

### `frontend/src/pages/`

#### `Dashboard.jsx`
**Why**: Command center for the admission team.
**What**: Fetches stats from `/api/dashboard/stats` and leads from `/api/leads`. Renders:
- 8 stat cards (Total, HOT, WARM, COLD, Escalated, Active Chats, Follow-ups, Unqualified)
- Recharts `PieChart` for classification distribution
- Recharts `BarChart` for lead source breakdown
- Recent leads table with status badges

#### `LeadsList.jsx`
**Why**: Browse and filter all leads.
**What**: Fetches all leads. Provides real-time client-side filtering by: search (name/email/phone), classification (HOT/WARM/COLD/Unqualified/All), and source. Shows stage indicator dots for each lead (Q/S/AI/E/F).

#### `LeadDetail.jsx`
**Why**: Full lead profile — the hub for all lead-related actions.
**What**:
- Breadcrumb navigation
- Escalation alert (if applicable)
- `WorkflowStepper` showing progress
- Two-column layout: left (contact info + score gauge + score breakdown bars), right (qualification answers grid + follow-up message)
- Action buttons to navigate to Qualification form or Chat

#### `Qualification.jsx`
**Why**: Stage 3 — MCQ qualification form UI.
**What**:
- 5-question multi-step form
- Animated progress bar
- Radio options displayed as styled cards with emoji icons
- Back/Next navigation
- On submission: calls `POST /api/leads/{id}/qualify` which triggers scoring automatically
- Success screen shows score, classification, and breakdown bars

#### `Chat.jsx`
**Why**: Stage 6 — AI counselor conversation interface.
**What**:
- Loads existing conversation history on mount
- Automatically starts conversation (calls `/chat/start`) if no messages exist
- Renders messages with user/assistant styling
- Shows typing indicator (animated dots) while waiting for AI
- Displays intent badge below each AI message
- Shows course recommendation card when AI recommends a course
- Shows escalation notification toast when escalation is triggered
- Quick-prompt buttons for common questions
- Auto-scrolls to latest message
- Keyboard shortcut: Enter to send, Shift+Enter for newline

#### `Escalations.jsx`
**Why**: Admin view of all leads requiring human attention.
**What**: Lists all escalation records with lead name, intent badge (color-coded), reason, status, and timestamp. Allows resolving escalations with one click.

---

## Data Flow Summary

```
User opens Lead → LeadDetail.jsx
    → GET /api/leads/{id} → leads.py → lead_service.py → DB

User clicks "Start Qualification" → Qualification.jsx
    → POST /api/leads/{id}/qualify → qualification.py
    → Saves Qualification to DB
    → scoring_service.compute_score() [NO AI]
    → scoring_service.classify_lead() [NO AI]
    → Saves LeadScore to DB
    → Returns score + classification

User clicks "Start AI Counseling" → Chat.jsx
    → POST /api/leads/{id}/chat/start → Saves greeting to DB
    → User types message
    → POST /api/leads/{id}/chat → chat.py
    → Saves user message to DB
    → ai_service.get_ai_counselor_response() [AI ✅]
        → Loads history from DB (memory)
        → Builds system prompt with courses + student profile
        → Sends to Gemini with history
        → Parses JSON response
    → escalation_service.should_escalate(intent) [NO AI]
    → If escalatable: escalation_service.create_escalation() [NO AI]
    → Saves AI message + metadata to DB
    → Returns response to frontend

User clicks "Generate Follow-up" → LeadDetail.jsx
    → POST /api/leads/{id}/followup → followup.py
    → followup_service.generate_followup() [NO AI]
    → Picks HOT/WARM/COLD template
    → Fills {name} placeholder
    → Saves FollowUp to DB
```
