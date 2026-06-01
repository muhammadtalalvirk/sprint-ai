import os, json, re
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_core.messages import HumanMessage, SystemMessage
from state import SprintState


def parse_json(text: str):
    text = text.strip()
    text = re.sub(r"```json\s*", "", text)
    text = re.sub(r"```\s*", "", text)
    text = text.strip()
    try:
        return json.loads(text)
    except Exception:
        match = re.search(r'(\{.*\}|\[.*\])', text, re.DOTALL)
        if match:
            return json.loads(match.group())
        return {}


SYNTHESIZER_PROMPT = """
You are a delivery manager producing a sprint readiness report.
You have all agent outputs. Produce a concise executive summary.

Return ONLY a valid JSON object with exactly these keys:
{
  "sprint_summary": "2-3 sentence summary of the sprint plan",
  "total_tasks": 4,
  "total_points": 18,
  "capacity_used": "18/24 points (75%)",
  "top_risks": ["risk 1 in plain English", "risk 2", "risk 3"],
  "key_assignments": ["Ali will build the login feature (3pts)", "Sara will work on..."],
  "retro_highlights": ["action item 1", "action item 2", "action item 3"],
  "recommendation": "proceed OR proceed with caution OR replanning needed"
}

No explanation. No markdown. Just the JSON object.
"""


def synthesize(state: SprintState) -> dict:
    """Final node. Reads all agent results. Writes: final_report."""
    load_dotenv()
    llm = ChatGroq(model="llama-3.3-70b-versatile", api_key=os.getenv("GROQ_API_KEY"))

    total_points = sum(t.get("story_points", 0) for t in state["sprint_plan"])
    team_capacity = len(state["team"]) * 8

    r = llm.invoke([
        SystemMessage(content=SYNTHESIZER_PROMPT),
        HumanMessage(content=(
            f"Sprint plan ({len(state['sprint_plan'])} tasks, {total_points} points): {json.dumps(state['sprint_plan'])}\n"
            f"Team capacity: {team_capacity} points\n"
            f"Risks: {json.dumps(state['risks'])}\n"
            f"Assignments: {json.dumps(state['assignments'])}\n"
            f"Retrospective: {json.dumps(state['retro_report'])}"
        ))
    ])

    result = parse_json(r.content)

    return {
        "final_report": {
            "sprint_summary":   result.get("sprint_summary", "Sprint plan generated."),
            "total_tasks":      result.get("total_tasks", len(state["sprint_plan"])),
            "total_points":     result.get("total_points", total_points),
            "capacity_used":    result.get("capacity_used", f"{total_points}/{team_capacity}"),
            "top_risks":        result.get("top_risks", []),
            "key_assignments":  result.get("key_assignments", []),
            "retro_highlights": result.get("retro_highlights", []),
            "recommendation":   result.get("recommendation", "proceed")
        }
    }
