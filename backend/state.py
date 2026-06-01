from typing import TypedDict, List, Dict, Any


# Shared memory object for the entire LangGraph pipeline
class SprintState(TypedDict):

    # ── INPUT KEYS (set once at invoke, never modified) ──
    backlog:          List[Dict[str, Any]]
    team:             List[Dict[str, Any]]
    past_sprints:     List[Dict[str, Any]]

    # ── AGENT OUTPUT KEYS (each written by one agent only) ──
    groomed_backlog:  List[Dict[str, Any]]
    sprint_plan:      List[Dict[str, Any]]
    risks:            List[Dict[str, Any]]
    assignments:      List[Dict[str, Any]]
    retro_report:     Dict[str, Any]

    # ── FINAL OUTPUT (written by synthesizer, returned to FastAPI) ──
    final_report:     Dict[str, Any]
