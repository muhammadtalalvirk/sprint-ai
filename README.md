# 🚀 Sprint-AI — Intelligent Sprint Management System

> A multi-agent AI system that automates the entire software sprint planning lifecycle using **LangGraph**, **FastAPI**, **Streamlit**, and **Groq (Llama 3.3 70B)**.

---

## 🎯 What It Does

Sprint planning takes 3–5 hours of manual work every two weeks. **Sprint-AI** automates the entire process in under 60 seconds using 5 specialist AI agents running in a LangGraph pipeline.

You input your **backlog**, **team roster**, and **past sprint history** — the system outputs a complete sprint plan, risk report, task assignments, retrospective, and executive summary.

---

## 🖥️ Demo

> Add your screenshots here — replace the placeholder paths below with your actual screenshot files.

| Input Screen | Sprint Plan |
|---|---|
| ![Input](screenshots/input.png) | ![Sprint Plan](screenshots/sprint_plan.png) |

| Risk Report | Task Assignments |
|---|---|
| ![Risks](screenshots/risks.png) | ![Assignments](screenshots/assignments.png) |

| Retrospective | Final Report |
|---|---|
| ![Retro](screenshots/retro.png) | ![Report](screenshots/final_report.png) |

---

## 🤖 Agent Architecture

The system uses **5 specialist AI agents** each with a distinct design pattern:

| # | Agent | File | Pattern | What It Does |
|---|---|---|---|---|
| 1 | Backlog Groomer | `agents/groomer.py` | **Reflection** | Cleans vague backlog items — generates then self-critiques |
| 2 | Sprint Planner | `agents/planner.py` | **ReAct** | Selects tasks within team capacity using reasoning loop |
| 3 | Risk Detector | `agents/risk.py` | **Reflection** | Finds blockers — detects then critiques for missed risks |
| 4 | Task Allocator | `agents/allocator.py` | **Tool Use** | Assigns tasks by skill match using Python tool functions |
| 5 | Retro Writer | `agents/retro.py` | **Multi-Agent** | Writes retrospective from 3 perspectives (Dev, PM, QA) |
| 6 | Synthesizer | `synthesizer.py` | **Aggregator** | Combines all outputs into executive sprint report |

### Why LangGraph?

LangGraph manages shared state (`SprintState`) between all agents automatically. Adding or removing an agent is 2 lines. It provides checkpointing, streaming, and conditional routing out of the box — none of which are easy to implement in plain Python.

---

## 🏗️ System Architecture

```
┌─────────────────────┐     HTTP      ┌──────────────────────┐     Python    ┌─────────────────────────────┐
│  Streamlit Frontend │ ────────────▶ │   FastAPI Backend    │ ────────────▶ │     LangGraph Pipeline      │
│   localhost:8501    │ ◀──────────── │   localhost:8000     │ ◀──────────── │  groom→plan→risk→           │
│   6-tab dashboard   │   JSON resp   │   POST /sprint       │   SprintState │  allocate→retro→synthesize  │
└─────────────────────┘               └──────────────────────┘               └─────────────────────────────┘
                                                                                           │
                                                                                           ▼
                                                                                  ┌─────────────────┐
                                                                                  │   Groq API      │
                                                                                  │ llama-3.3-70b   │
                                                                                  └─────────────────┘
```

---

## 📁 File Structure

```
sprint-ai/
├── backend/
│   ├── main.py              # FastAPI app — POST /sprint endpoint
│   ├── graph.py             # LangGraph orchestrator — wires all agents
│   ├── state.py             # SprintState TypedDict — shared memory schema
│   ├── synthesizer.py       # Final aggregator node
│   ├── agents/
│   │   ├── __init__.py
│   │   ├── groomer.py       # Agent 1: Reflection pattern
│   │   ├── planner.py       # Agent 2: ReAct pattern
│   │   ├── risk.py          # Agent 3: Reflection pattern
│   │   ├── allocator.py     # Agent 4: Tool Use pattern
│   │   └── retro.py         # Agent 5: Multi-Agent pattern
│   ├── requirements.txt
│   └── .env                 # GROQ_API_KEY (not committed)
├── frontend/
│   └── app.py               # Streamlit 6-tab UI
├── n8n/
│   └── workflow.json        # n8n visual workflow (import-ready)
└── README.md
```

---

## ⚡ Quick Start

### Prerequisites
- Python 3.11+
- A free [Groq API key](https://console.groq.com) (takes 30 seconds to get)

### 1. Clone and install

```bash
git clone https://github.com/YOUR_USERNAME/sprint-ai.git
cd sprint-ai/backend
pip install -r requirements.txt
```

### 2. Add your Groq API key

```bash
# Create backend/.env
echo "GROQ_API_KEY=your_groq_api_key_here" > .env
```

### 3. Start the backend

```bash
# Inside backend/ folder
uvicorn main:app --reload
# Running at http://localhost:8000
```

### 4. Start the frontend (new terminal)

```bash
# Inside frontend/ folder
streamlit run app.py
# Running at http://localhost:8501
```

### 5. Open your browser

Go to **http://localhost:8501** — sample data is pre-loaded, just click **Run Sprint Analysis**.

---

## 📥 Sample Input

The app comes with pre-loaded sample data. You can also use this JSON directly:

**Backlog:**
```json
[
  {"id": "B1", "title": "fix login", "description": "login page throws 500 error on wrong password"},
  {"id": "B2", "title": "add search", "description": "users need product search with filters"},
  {"id": "B3", "title": "payment gateway", "description": "integrate stripe for checkout"},
  {"id": "B4", "title": "email notifications", "description": "send confirmation emails on order placed"},
  {"id": "B5", "title": "dashboard charts", "description": "add sales analytics charts to admin panel"}
]
```

**Team:**
```json
[
  {"name": "Ali", "skills": ["Python", "FastAPI", "PostgreSQL"], "capacity_hours": 40, "level": "senior"},
  {"name": "Sara", "skills": ["React", "JavaScript", "CSS"], "capacity_hours": 40, "level": "mid"},
  {"name": "Usman", "skills": ["Python", "Django", "Redis"], "capacity_hours": 32, "level": "junior"}
]
```

**Past Sprints:**
```json
[
  {"sprint": "Sprint 1", "planned_points": 24, "completed_points": 18, "blockers": ["unclear payment requirements"], "velocity": 18},
  {"sprint": "Sprint 2", "planned_points": 20, "completed_points": 20, "blockers": ["none"], "velocity": 20}
]
```

---

## 📤 Sample Output

The system produces 6 outputs across the Streamlit tabs:

- **Groomed Backlog** — cleaned items with MoSCoW priority and testable acceptance criteria
- **Sprint Plan** — selected tasks with Fibonacci story points and capacity usage
- **Risk Report** — categorized risks (overload, skill_gap, dependency, scope, timeline) with severity and mitigations
- **Task Assignments** — each task matched to the best developer with skill justification
- **Retrospective** — what went well, what went wrong, action items, trend analysis
- **Final Report** — executive summary with recommendation (proceed / proceed with caution / replanning needed)

---

## 🔌 API Reference

### `POST /sprint`

```json
{
  "backlog": [...],
  "team": [...],
  "past_sprints": [...]
}
```

**Response:**
```json
{
  "status": "success",
  "final_report": {...},
  "sprint_plan": [...],
  "groomed_backlog": [...],
  "risks": [...],
  "assignments": [...],
  "retro_report": {...}
}
```

### `GET /health`

```json
{"status": "ok", "message": "Sprint Management System is running"}
```

Interactive API docs available at **http://localhost:8000/docs**

---

## 🎨 n8n Visual Workflow

The same 5-agent pipeline is also available as an **n8n workflow** for no-code deployment.

**Import steps:**
1. Go to [n8n.io](https://n8n.io) → New Workflow → Import from JSON
2. Upload `n8n/workflow.json`
3. Add your Groq API credential in Settings → Credentials
4. Connect the credential to all 6 Groq Model nodes
5. Activate and test via the webhook URL

---

## 🛠️ Tech Stack

| Layer | Technology |
|---|---|
| Agent Orchestration | [LangGraph](https://langchain-ai.github.io/langgraph/) |
| LLM Framework | [LangChain](https://python.langchain.com/) |
| LLM Provider | [Groq](https://groq.com/) — llama-3.3-70b-versatile |
| API Backend | [FastAPI](https://fastapi.tiangolo.com/) |
| Frontend | [Streamlit](https://streamlit.io/) |
| Visual Workflow | [n8n](https://n8n.io/) |
| Language | Python 3.11+ |

---

## 🔮 Future Improvements

- [ ] JIRA integration — auto-create tickets from sprint plan
- [ ] Streaming responses — show each agent result as it arrives
- [ ] Sprint memory — store history in DB for better velocity forecasting
- [ ] Conditional routing — pause for human review if critical risks found
- [ ] Docker deployment — single `docker-compose up` to run everything

---

## 📄 License

MIT License — feel free to use, modify, and distribute.

---

## 🙏 Acknowledgements

- [LangChain / LangGraph](https://github.com/langchain-ai/langgraph) for the agent orchestration framework
- [Groq](https://groq.com/) for fast, free LLM inference
- [Meta AI](https://ai.meta.com/) for the Llama 3.3 model