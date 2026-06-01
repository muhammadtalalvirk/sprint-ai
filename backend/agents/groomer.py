import os, json, re
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_core.messages import HumanMessage, SystemMessage
from state import SprintState


# ── HELPER ────────────────────────────────────────────────────
def parse_json(text: str) -> dict | list:
    """Extract JSON from LLM response text. Handles code blocks and raw JSON."""
    text = text.strip()
    # Remove markdown code blocks if present
    text = re.sub(r"```json\s*", "", text)
    text = re.sub(r"```\s*", "", text)
    text = text.strip()
    try:
        return json.loads(text)
    except Exception:
        # Try to find JSON object or array inside the text
        match = re.search(r'(\{.*\}|\[.*\])', text, re.DOTALL)
        if match:
            return json.loads(match.group())
        return {}


# ── PROMPTS ───────────────────────────────────────────────────
GENERATE_PROMPT = """
You are a senior scrum master. Take a vague backlog item and produce a detailed version.

Return ONLY a valid JSON object with exactly these keys:
{
  "id": "original item id",
  "title": "clear actionable title starting with a verb",
  "description": "detailed description of what and why",
  "priority": "must OR should OR could OR wont",
  "acceptance_criteria": ["criterion 1", "criterion 2", "criterion 3"]
}

No explanation. No markdown. Just the JSON object.
"""

CRITIQUE_PROMPT = """
You are a QA engineer reviewing a groomed backlog item.
Check: are acceptance criteria testable? Is priority justified? Is description specific?
Fix any issues.

Return ONLY a valid JSON object with exactly these keys:
{
  "id": "item id",
  "title": "title",
  "description": "description",
  "priority": "must OR should OR could OR wont",
  "acceptance_criteria": ["criterion 1", "criterion 2", "criterion 3"]
}

No explanation. No markdown. Just the JSON object.
"""


# ── AGENT FUNCTION ────────────────────────────────────────────
def groom_backlog(state: SprintState) -> dict:
    """Agent 1 — Reflection Pattern. Reads: backlog. Writes: groomed_backlog."""
    load_dotenv()
    llm = ChatGroq(model="llama-3.3-70b-versatile", api_key=os.getenv("GROQ_API_KEY"))

    groomed_results = []

    for item in state["backlog"]:
        # LLM Call 1 — GENERATE
        r1 = llm.invoke([
            SystemMessage(content=GENERATE_PROMPT),
            HumanMessage(content=f"Groom this item: {json.dumps(item)}")
        ])
        first_pass = parse_json(r1.content)

        # LLM Call 2 — CRITIQUE
        r2 = llm.invoke([
            SystemMessage(content=CRITIQUE_PROMPT),
            HumanMessage(content=f"Review and fix this groomed item: {json.dumps(first_pass)}")
        ])
        final_pass = parse_json(r2.content)

        # Ensure all required keys exist with fallbacks
        groomed_results.append({
            "id":                  final_pass.get("id", item.get("id", "unknown")),
            "title":               final_pass.get("title", item.get("title", "")),
            "description":         final_pass.get("description", item.get("description", "")),
            "priority":            final_pass.get("priority", "should"),
            "acceptance_criteria": final_pass.get("acceptance_criteria", [])
        })

    return {"groomed_backlog": groomed_results}
