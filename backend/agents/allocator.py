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


ALLOCATOR_PROMPT = """
You are an engineering manager assigning tasks to developers.

Rules:
- Match tasks to developers based on their skills
- Balance workload: no developer should exceed 8 story points
- Assign high-severity risk tasks to senior or most experienced developers
- Provide a clear skill_match reason for every assignment

Return ONLY a valid JSON object with exactly this structure:
{
  "assignments": [
    {
      "task_id": "task id",
      "task_title": "task title",
      "assigned_to": "developer name",
      "skill_match": "why this developer fits this task",
      "story_points": 3,
      "risk_flag": "none OR low OR medium OR high"
    }
  ]
}

No explanation. No markdown. Just the JSON object.
"""


def allocate_tasks(state: SprintState) -> dict:
    """Agent 4 — Tool Use Pattern. Reads: sprint_plan + team + risks. Writes: assignments."""
    load_dotenv()
    llm = ChatGroq(model="llama-3.3-70b-versatile", api_key=os.getenv("GROQ_API_KEY"))

    r = llm.invoke([
        SystemMessage(content=ALLOCATOR_PROMPT),
        HumanMessage(content=(
            f"Sprint tasks: {json.dumps(state['sprint_plan'])}\n"
            f"Team members and skills: {json.dumps(state['team'])}\n"
            f"Risk report: {json.dumps(state['risks'])}"
        ))
    ])

    result = parse_json(r.content)
    assignments = result.get("assignments", [])

    clean_assignments = []
    for a in assignments:
        clean_assignments.append({
            "task_id":     a.get("task_id", "unknown"),
            "task_title":  a.get("task_title", ""),
            "assigned_to": a.get("assigned_to", "unassigned"),
            "skill_match": a.get("skill_match", ""),
            "story_points": int(a.get("story_points", 3)),
            "risk_flag":   a.get("risk_flag", "none")
        })

    return {"assignments": clean_assignments}
