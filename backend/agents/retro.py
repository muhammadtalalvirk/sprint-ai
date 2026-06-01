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


DEVELOPER_PROMPT = """
You are a senior software developer reflecting on a sprint.
You care about: code quality, technical debt, realistic estimates, clear requirements.

Return ONLY a valid JSON object:
{
  "perspective": "developer",
  "went_well": ["item 1", "item 2"],
  "went_wrong": ["item 1", "item 2"],
  "action_items": ["action 1", "action 2"]
}
No explanation. No markdown. Just the JSON.
"""

PM_PROMPT = """
You are a product manager reflecting on a sprint.
You care about: delivery on time, stakeholder communication, scope creep, velocity.

Return ONLY a valid JSON object:
{
  "perspective": "pm",
  "went_well": ["item 1", "item 2"],
  "went_wrong": ["item 1", "item 2"],
  "action_items": ["action 1", "action 2"]
}
No explanation. No markdown. Just the JSON.
"""

QA_PROMPT = """
You are a QA engineer reflecting on a sprint.
You care about: test coverage, bug rates, unclear acceptance criteria, definition of done.

Return ONLY a valid JSON object:
{
  "perspective": "qa",
  "went_well": ["item 1", "item 2"],
  "went_wrong": ["item 1", "item 2"],
  "action_items": ["action 1", "action 2"]
}
No explanation. No markdown. Just the JSON.
"""

MERGE_PROMPT = """
You are a scrum master merging three retrospective perspectives into one.
Remove duplicates. Prioritize action items by impact. Write a 2-sentence trend analysis.

Return ONLY a valid JSON object:
{
  "went_well": ["item 1", "item 2", "item 3"],
  "went_wrong": ["item 1", "item 2", "item 3"],
  "action_items": ["highest impact action", "second action", "third action"],
  "trend_analysis": "2 sentences comparing this sprint to past sprints."
}
No explanation. No markdown. Just the JSON.
"""


def write_retro(state: SprintState) -> dict:
    """Agent 5 — Multi-Agent Pattern. Reads: past_sprints + risks. Writes: retro_report."""
    load_dotenv()
    llm = ChatGroq(model="llama-3.3-70b-versatile", api_key=os.getenv("GROQ_API_KEY"))

    context = (
        f"Current sprint risks: {json.dumps(state['risks'])}\n"
        f"Past sprint history: {json.dumps(state['past_sprints'])}"
    )

    # LLM Call 1 — Developer perspective
    r1 = llm.invoke([SystemMessage(content=DEVELOPER_PROMPT), HumanMessage(content=context)])
    dev_view = parse_json(r1.content)

    # LLM Call 2 — PM perspective
    r2 = llm.invoke([SystemMessage(content=PM_PROMPT), HumanMessage(content=context)])
    pm_view = parse_json(r2.content)

    # LLM Call 3 — QA perspective
    r3 = llm.invoke([SystemMessage(content=QA_PROMPT), HumanMessage(content=context)])
    qa_view = parse_json(r3.content)

    # LLM Call 4 — Merge all three
    r4 = llm.invoke([
        SystemMessage(content=MERGE_PROMPT),
        HumanMessage(content=(
            f"Developer view: {json.dumps(dev_view)}\n"
            f"PM view: {json.dumps(pm_view)}\n"
            f"QA view: {json.dumps(qa_view)}\n"
            f"Past sprints: {json.dumps(state['past_sprints'])}"
        ))
    ])
    merged = parse_json(r4.content)

    return {
        "retro_report": {
            "went_well":      merged.get("went_well", []),
            "went_wrong":     merged.get("went_wrong", []),
            "action_items":   merged.get("action_items", []),
            "trend_analysis": merged.get("trend_analysis", "No trend data available.")
        }
    }
