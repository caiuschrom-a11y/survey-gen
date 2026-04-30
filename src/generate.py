"""Generate a survey from a research goal."""

from __future__ import annotations

import json
from dataclasses import dataclass

from openai import OpenAI
from tenacity import retry, stop_after_attempt, wait_exponential

DEFAULT_BASE_URL = "http://localhost:11434/v1"
DEFAULT_MODEL = "qwen3-30b"


@dataclass
class Question:
    text: str
    type: str             # likert | open | multiple | rank | nps
    options: list[str]
    section: str
    research_goal_addressed: str


PROMPT = """You design surveys following UX-research best practices.

Output STRICT JSON:
{
  "questions": [
    {
      "text": "the question",
      "type": "likert|open|multiple|rank|nps",
      "options": [...],   // empty list for open/nps
      "section": "Section heading",
      "research_goal_addressed": "which goal this answers"
    }
  ]
}

DEBIAS RULES (enforce):
- No leading questions ("How great did you find...?")
- No double-barreled questions ("How fast and easy was X?")
- Likert scales: 5- or 7-point with neutral midpoint
- Open questions: max 1 per 5 closed (response fatigue)
- Demographic questions: optional, at the END, never first
- Never ask 2 questions about the same thing in different wording
"""


@retry(stop=stop_after_attempt(2), wait=wait_exponential(min=1, max=4))
def generate(*, research_goals: list[str], target_audience: str,
              max_questions: int = 12,
              client: OpenAI | None = None) -> list[Question]:
    c = client or OpenAI(base_url=DEFAULT_BASE_URL, api_key="lm-studio")
    user = f"""Research goals (each goal must be addressed):
{chr(10).join(f'  {i+1}. {g}' for i, g in enumerate(research_goals))}

Target audience: {target_audience}
Max questions: {max_questions}"""

    resp = c.chat.completions.create(
        model=DEFAULT_MODEL,
        messages=[{"role": "system", "content": PROMPT}, {"role": "user", "content": user}],
        max_tokens=3000, temperature=0.3,
        response_format={"type": "json_object"},
    )
    text = (resp.choices[0].message.content or "").strip()
    if text.startswith("```"):
        text = text.strip("`").lstrip("json").strip()
    data = json.loads(text)
    return [
        Question(
            text=str(q.get("text", "")),
            type=str(q.get("type", "open")),
            options=list(q.get("options", []) or []),
            section=str(q.get("section", "General")),
            research_goal_addressed=str(q.get("research_goal_addressed", "")),
        )
        for q in data.get("questions", [])
    ]
