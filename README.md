# ResumeFlow AI — Customer Support Agent + Automated Resume Builder

Production-style **agentic AI** portfolio project: an orchestrator routes conversations to a **Customer Support** agent (RAG + tools) or a **Resume Builder** agent (structured resume state + tools), with a React chat UI and live resume preview.

![Architecture](docs/architecture.svg)

## Features

| Capability | Implementation |
|------------|----------------|
| Intent routing | LLM orchestrator → `support` or `resume` |
| Customer support | In-memory embedding RAG over markdown KB, order lookup, tickets |
| Resume builder | Session-scoped JSON resume, section updates, job tailoring |
| Demo mode | Works without API key (keyword KB + rules) |
| Export | HTML, Markdown, JSON |
| UI | React + Vite, agent tabs, markdown replies |

## Architecture

```mermaid
flowchart LR
  User[User] --> UI[React UI]
  UI --> API[Starlette API]
  API --> Orch[Orchestrator]
  Orch -->|support| SA[Support Agent]
  Orch -->|resume| RA[Resume Agent]
  SA --> RAG[In-Memory RAG]
  SA --> T1[KB / Orders / Tickets]
  RA --> T2[Resume Tools]
  RA --> Store[(Session Store)]
```

## Quick start

### Prerequisites

- Python 3.11+ (3.14 supported — no Rust/pydantic build required)
- Node.js 20+
- OpenAI API key (optional — demo mode works without it)

### 1. Environment

```bash
cp .env.example .env
# Edit .env and set OPENAI_API_KEY for full agentic mode
```

### 2. Backend

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
$env:PYTHONPATH = (Get-Location).Path
cd ..
$env:PYTHONPATH = "backend"
uvicorn app.main:app --reload --port 8000
```

Or: `.\scripts\run-backend.ps1`

### 3. Frontend

```powershell
cd frontend
npm install
npm run dev
```

Open **http://localhost:5173**

## API

| Method | Path | Description |
|--------|------|-------------|
| GET | `/api/health` | LLM / demo status |
| POST | `/api/chat` | Multi-agent chat |
| GET | `/api/resume/{session_id}` | Current resume JSON |
| POST | `/api/resume/export` | Export HTML / MD / JSON |

### Chat request

```json
{
  "message": "What is your refund policy?",
  "session_id": "uuid",
  "agent_hint": "auto",
  "history": []
}
```

## Project structure

```
├── backend/app/
│   ├── agents/graph.py      # Orchestrator + tool-loop agents
│   ├── tools/               # Support & resume tools
│   ├── rag/                 # Chroma knowledge base
│   └── services/            # LLM, demo mode, resume store, export
├── frontend/src/            # React UI
├── data/knowledge/          # Support KB articles (markdown)
├── templates/resume.html    # Export template
└── scripts/                 # Windows run helpers
```

## Docker

```bash
cp .env.example .env
docker compose up --build
```

API: `http://localhost:8000` · UI: `http://localhost:5173`

## Example prompts

**Support**

- "What's your refund policy for annual plans?"
- "Look up order RF-882491 for jane@example.com"
- "Create a ticket — I can't export my resume"

**Resume**

- "My name is Sam Rivera, email sam@example.com, ML engineer."
- "Add experience: Data Scientist at Acme, 2021–2024, improved model accuracy 18%"
- Paste a job description and ask to tailor keywords

## Tech stack

- **OpenAI API** — chat, tool calling, and embeddings
- **Custom agent loop** — orchestrator + multi-turn tool execution
- **In-memory vector store** — support RAG (no extra DB service)
- **Starlette** — lightweight async API
- **React 19** + **Vite** — frontend

## License

MIT — see [LICENSE](LICENSE).
