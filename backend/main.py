import os
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Dict, Any
from graph import run_graph


# ── FASTAPI APP SETUP ─────────────────────────────────────────
app = FastAPI(
    title="Intelligent Sprint Management System",
    description="Multi-agent system for automated sprint planning using LangGraph",
    version="1.0.0"
)

# ── CORS MIDDLEWARE ───────────────────────────────────────────
# Required so Streamlit (port 8501) can call FastAPI (port 8000)
# Without this you get a CORS error and nothing works
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],      # allow all origins in development
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ── REQUEST MODEL ─────────────────────────────────────────────
# Pydantic validates the incoming JSON body automatically
# If any field is missing or wrong type FastAPI returns a 422 error
class SprintRequest(BaseModel):
    backlog:      List[Dict[str, Any]]
    team:         List[Dict[str, Any]]
    past_sprints: List[Dict[str, Any]]


# ── ENDPOINTS ─────────────────────────────────────────────────
@app.get("/health")
def health_check():
    """Quick check that the server is running."""
    return {"status": "ok", "message": "Sprint Management System is running"}


@app.post("/sprint")
def run_sprint_analysis(request: SprintRequest):
    """
    Main endpoint. Receives backlog, team, and past sprint data.
    Runs the full 5-agent LangGraph pipeline.
    Returns the final sprint report as JSON.
    """
    try:
        # Invoke the LangGraph pipeline with the request data
        # run_graph runs all 5 agents sequentially through the graph
        result = run_graph.invoke({
            "backlog":      request.backlog,
            "team":         request.team,
            "past_sprints": request.past_sprints,
            # Initialize all agent output keys as empty
            "groomed_backlog": [],
            "sprint_plan":     [],
            "risks":           [],
            "assignments":     [],
            "retro_report":    {},
            "final_report":    {}
        })

        # Return only the final_report — not the entire state
        return {
            "status": "success",
            "final_report":   result["final_report"],
            "sprint_plan":    result["sprint_plan"],
            "groomed_backlog": result["groomed_backlog"],
            "risks":          result["risks"],
            "assignments":    result["assignments"],
            "retro_report":   result["retro_report"]
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
