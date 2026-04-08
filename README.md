## omniscient-ai-os

Full-scale autonomous AI “operating system” that can behave like a human operator: it plans, executes (browser/desktop), critiques, learns, stores memory with RAG, coordinates agents, and exposes a **real-time dashboard**.

### Architecture diagram (text)

```
            ┌──────────────────────────────┐
            │          Dashboard            │
            │   React + Tailwind + Zustand  │
            └──────────────┬───────────────┘
                           │ WebSocket (/ws)
                           │ REST (/task, /memory)
                           ▼
┌──────────────────────────────────────────────────────────┐
│                       FastAPI API                         │
│   - /task creates Task                                     │
│   - /ws streams agent events                               │
│   - /memory returns long-term memory                       │
└──────────────┬───────────────────────────────┬────────────┘
               │                               │
               │ enqueue                       │ RAG query/upsert
               ▼                               ▼
        ┌─────────────┐                 ┌───────────────┐
        │  Celery      │                 │   ChromaDB     │
        │  Worker      │                 │ (vector store) │
        └──────┬───────┘                 └───────────────┘
               │
               ▼
     ┌─────────────────────┐
     │  Orchestrator        │
     │  Thought→Action→Obs  │
     │  Reflection→Memory   │
     └──────┬───────┬──────┘
            │       │
            ▼       ▼
        Planner   Executor (Playwright + PyAutoGUI + Vision)
            │
            ▼
          Critic
            │
            ▼
          Learner ──> Postgres (structured memory) + Chroma (RAG)

Supporting services: Postgres (tasks, memory), Redis (short-term + Celery broker/result)
```

### Agent lifecycle

- **Orchestrator**: loads similar memories (RAG), requests a plan, runs each step, sends events, writes memory
- **Planner**: breaks goal into tool-ready steps
- **Executor**: chooses and runs real tools (browser/desktop/vision)
- **Critic**: verifies plan + step outcomes; can halt unsafe/incorrect paths
- **Learner**: writes durable memories (“episodes”, “facts”, “prompt patches”)

### API

- **POST** `/task`

Request:

```json
{ "goal": "Open a website and extract the pricing table." }
```

Response:

```json
{ "id": "task_...", "goal": "...", "status": "queued", "result": null, "error": null }
```

- **GET** `/task/{task_id}`
- **GET** `/memory?limit=100`
- **WebSocket** `/ws` (streams JSON events)

### Setup (Docker)

1. Create env file

```bash
cp .env.example .env
```

2. Add your OpenAI key to `.env`

```
OPENAI_API_KEY=...
```

3. Start the stack

```bash
docker compose up --build
```

Open:
- Backend: `http://localhost:8000/health`
- Dashboard: `http://localhost:5173`

### Notes on “desktop control”

- **Playwright** runs in Docker and is the default automation backend.
- **PyAutoGUI** requires a GUI session; it is intended for **running the backend on a host machine**, not inside a container.

### Roadmap

- Tool policy + sandboxed execution profiles
- Better vision: OCR + UI element classification
- Persistent per-app skills (self-improving prompt patches with evaluation)
- Full n8n webhook templates + auth + audit logs

