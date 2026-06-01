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


DETECT_PROMPT = """
You are a risk manager reviewing a sprint plan.
Identify risks: overload, skill_gap, dependency, scope, timeline.

Return ONLY a valid JSON object with exactly this structure:
{
  "risks": [
    {
      "risk_type": "overload OR skill_gap OR dependency OR scope OR timeline",
      "description": "clear description of the risk",
      "severity": "high OR medium OR low",
      "affected_tasks": ["task_id_1", "task_id_2"],
      "mitigation": "concrete suggestion to fix this"
    }
  ]
}

No explanation. No markdown. Just the JSON object.
"""

CRITIQUE_PROMPT = """
You are a project manager reviewing a risk assessment.
Check: are severity scores justified? Were any risks missed? Are mitigations actionable?
Fix issues and add missing risks.

Return ONLY a valid JSON object with exactly this structure:
{
  "risks": [
    {
      "risk_type": "overload OR skill_gap OR dependency OR scope OR timeline",
      "description": "description",
      "severity": "high OR medium OR low",
      "affected_tasks": ["task_id"],
      "mitigation": "mitigation suggestion"
    }
  ]
}

No explanation. No markdown. Just the JSON object.
"""


def detect_risks(state: SprintState) -> dict:
    """Agent 3 — Reflection Pattern. Reads: sprint_plan + team. Writes: risks."""
    load_dotenv()
    llm = ChatGroq(model="llama-3.3-70b-versatile", api_key=os.getenv("GROQ_API_KEY"))

    context = (
        f"Sprint plan: {json.dumps(state['sprint_plan'])}\n"
        f"Team: {json.dumps(state['team'])}"
    )

    # LLM Call 1 — DETECT
    r1 = llm.invoke([
        SystemMessage(content=DETECT_PROMPT),
        HumanMessage(content=context)
    ])
    first_pass = parse_json(r1.content)

    # LLM Call 2 — CRITIQUE
    r2 = llm.invoke([
        SystemMessage(content=CRITIQUE_PROMPT),
        HumanMessage(content=(
            f"Initial risks: {json.dumps(first_pass)}\n"
            f"Sprint plan: {json.dumps(state['sprint_plan'])}\n"
            f"Team: {json.dumps(state['team'])}"
        ))
    ])
    final_pass = parse_json(r2.content)

    risks = final_pass.get("risks", first_pass.get("risks", []))

    clean_risks = []
    for r in risks:
        clean_risks.append({
            "risk_type":      r.get("risk_type", "scope"),
            "description":    r.get("description", ""),
            "severity":       r.get("severity", "medium"),
            "affected_tasks": r.get("affected_tasks", []),
            "mitigation":     r.get("mitigation", "")
        })

    return {"risks": clean_risks}
