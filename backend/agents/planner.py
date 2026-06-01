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


PLANNER_PROMPT = """
You are an agile project manager planning a sprint.

Rules:
- Select tasks using MoSCoW priority: must first, then should, then could
- Assign Fibonacci story points: 1, 2, 3, 5, 8, or 13
- Do NOT exceed total team capacity (number of developers x 8 points)
- 1pt=trivial, 2pt=half day, 3pt=1 day, 5pt=2-3 days, 8pt=4-5 days, 13pt=needs breakdown

Return ONLY a valid JSON object with exactly these keys:
{
  "tasks": [
    {
      "id": "task id",
      "title": "task title",
      "priority": "must/should/could",
      "story_points": 3,
      "reasoning": "one sentence why these points"
    }
  ],
  "total_points": 15,
  "capacity_used_percent": 75.0
}

No explanation. No markdown. Just the JSON object.
"""


def plan_sprint(state: SprintState) -> dict:
    """Agent 2 — ReAct Pattern. Reads: groomed_backlog + team. Writes: sprint_plan."""
    load_dotenv()
    llm = ChatGroq(model="llama-3.3-70b-versatile", api_key=os.getenv("GROQ_API_KEY"))

    team_capacity = len(state["team"]) * 8

    r = llm.invoke([
        SystemMessage(content=PLANNER_PROMPT),
        HumanMessage(content=(
            f"Groomed backlog: {json.dumps(state['groomed_backlog'])}\n"
            f"Team: {json.dumps(state['team'])}\n"
            f"Total team capacity: {team_capacity} story points"
        ))
    ])

    result = parse_json(r.content)
    tasks = result.get("tasks", [])

    # Ensure all required keys exist
    clean_tasks = []
    for t in tasks:
        clean_tasks.append({
            "id":           t.get("id", "unknown"),
            "title":        t.get("title", ""),
            "priority":     t.get("priority", "should"),
            "story_points": int(t.get("story_points", 3)),
            "reasoning":    t.get("reasoning", "")
        })

    return {"sprint_plan": clean_tasks}
