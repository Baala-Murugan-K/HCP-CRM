# AI-First CRM — HCP Module: Log Interaction Screen

An AI-first "Log Interaction" screen for pharma field reps to log interactions with
Healthcare Professionals (HCPs) — via a **structured form** or a **conversational chat
interface** backed by a **LangGraph agent** running on **Groq (gemma2-9b-it)**.

## Tech Stack
- Frontend: React + Redux Toolkit, Google Inter font
- Backend: Python, FastAPI
- AI Agent: LangGraph (tool-calling agent)
- LLM: Groq `gemma2-9b-it` (via `langchain-groq`)
- Database: PostgreSQL (or SQLite for local quick-start)

## Database
This project uses Supabase (Postgres). Set DATABASE_URL in .env as:
postgresql+psycopg://user:password@host:port/dbname

## Why this design
A field rep's real workflow is messy — they either want to fill a quick form after a
visit, or they want to just *talk* about what happened ("saw Dr. Sharma, gave samples,
she liked the data") and have the system figure out the structure. Both paths in this
app converge on the **same LangGraph tool** (`log_interaction`), so the data model and
LLM extraction logic are never duplicated.

## LangGraph Agent — Role
The agent (`backend/app/agent/graph.py`) sits between the rep's natural-language chat
input and the CRM database. It:
1. Reads the rep's message + conversation history.
2. Decides (via Groq LLM tool-calling) which tool to invoke based on intent.
3. Executes the tool against the database.
4. Replies to the rep in plain language confirming what was recorded/changed.

It maintains state turn-to-turn via LangGraph's `StateGraph`, so a rep can log an
interaction, then immediately say "actually make the sentiment positive" and the agent
resolves that against the just-created record.

## The 5 Tools (`backend/app/agent/tools.py`)

| # | Tool | Purpose |
|---|------|---------|
| 1 | `log_interaction` **(mandatory)** | Captures a new HCP interaction from raw notes. Uses the LLM to generate a summary, and extract `products_discussed`, `samples_distributed`, `sentiment`, and other key entities. Auto-creates the HCP if new. |
| 2 | `edit_interaction` **(mandatory)** | Updates a previously logged interaction — either by re-summarizing new `updated_notes` via the LLM, or by direct `field_updates` (JSON patch). |
| 3 | `get_hcp_history` | Returns the most recent interactions for a given HCP — gives the agent/rep context before a visit. |
| 4 | `schedule_followup` | Sets a follow-up date + notes on an interaction, updates its status. |
| 5 | `suggest_talking_points` | Uses the LLM + HCP's past interaction history to propose 4–6 talking points for the rep's next visit. |

## Project Structure
```
hcp-crm/
├── backend/
│   ├── app/
│   │   ├── agent/
│   │   │   ├── llm.py          # Groq LLM client setup
│   │   │   ├── tools.py        # 5 LangGraph tools
│   │   │   └── graph.py        # LangGraph StateGraph agent definition
│   │   ├── db/database.py      # SQLAlchemy engine/session
│   │   ├── models/
│   │   │   ├── models.py       # HCP, Interaction ORM models
│   │   │   └── schemas.py      # Pydantic request/response schemas
│   │   ├── routes/
│   │   │   ├── chat.py         # POST /api/chat -> LangGraph agent
│   │   │   └── interactions.py # REST CRUD for structured-form path
│   │   └── main.py             # FastAPI app entrypoint
│   ├── requirements.txt
│   └── .env.example
└── frontend/
    ├── src/
    │   ├── api/client.js        # axios API client
    │   ├── redux/               # chatSlice, interactionsSlice, store
    │   ├── components/
    │   │   ├── FormLog.jsx      # structured form UI
    │   │   └── ChatLog.jsx      # conversational chat UI
    │   ├── App.jsx              # tab toggle between Form / Chat
    │   └── index.css
    ├── index.html                # loads Google Inter font
    └── package.json
```

## How to Run

### 1. Backend
```bash
cd backend
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt

cp .env.example .env
# edit .env -> set GROQ_API_KEY (get one free at https://console.groq.com)
# DATABASE_URL defaults to local SQLite if left unset — good for quick testing.
# For Postgres: DATABASE_URL=postgresql://user:pass@localhost:5432/hcp_crm

uvicorn app.main:app --reload --port 8000
```
API docs available at `http://localhost:8000/docs`.

### 2. Frontend
```bash
cd frontend
npm install
npm run dev
```
Opens at `http://localhost:5173`. It talks to the backend at `http://localhost:8000`
by default (override with `VITE_API_URL` in a `.env` file in `frontend/`).

## Example chat prompts to demo all 5 tools
1. **log_interaction** — "Log a visit with Dr. Priya Sharma, cardiologist. Discussed CardioMax efficacy data, gave 10 samples, she was very positive."
2. **edit_interaction** — "Actually, change interaction 1's sentiment to neutral, she had some concerns about pricing."
3. **get_hcp_history** — "Show me my past interactions with Dr. Priya Sharma."
4. **schedule_followup** — "Schedule a follow-up with interaction 1 for 2026-08-15, need to bring updated clinical data."
5. **suggest_talking_points** — "What should I talk about on my next visit to Dr. Priya Sharma?"

## Notes on the task's mindset
This was designed thinking like a life-sciences field ops tool: the "form vs chat" duality
matters because reps often log notes on the go (chat, voice-to-text) but also need audit-
friendly structured data (form) for compliance reporting — hence both paths funnel into the
identical `log_interaction` tool so summarization/extraction is never inconsistent between
the two entry modes.
