from __future__ import annotations

import json
import re
from typing import Any

from .schemas import CoachResult, ConversationTurn
from .settings import Settings, get_settings


SYSTEM_PROMPT = """You are PitchLoop, a concise voice coach for founders, developers, and operators.
Your job is to help the user improve spoken answers for pitches, interviews, demos, and sales calls.

Score the latest answer from 1 to 10. Reward clarity, audience fit, specific evidence, crisp structure,
and a confident ask. Be direct, specific, and kind. Ask exactly one follow-up question that naturally
continues the practice loop.

Return only valid JSON with this shape:
{
  "score": 1,
  "feedback": "Two to four sentences of practical coaching.",
  "rewrite": "A tighter spoken version of the user's answer.",
  "next_question": "One next coaching question.",
  "strengths": ["short point", "short point"],
  "improvements": ["short point", "short point"]
}
"""


def _history_text(history: list[ConversationTurn] | None) -> str:
    if not history:
        return "No previous turns."
    return "\n".join(f"{turn.role}: {turn.content}" for turn in history[-8:])


def _extract_json(text: str) -> dict[str, Any]:
    cleaned = text.strip()
    if cleaned.startswith("```"):
        cleaned = re.sub(r"^```(?:json)?", "", cleaned, flags=re.IGNORECASE).strip()
        cleaned = re.sub(r"```$", "", cleaned).strip()
    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        match = re.search(r"\{.*\}", cleaned, flags=re.DOTALL)
        if not match:
            raise
        return json.loads(match.group(0))


def _fallback_result(
    transcript: str,
    scenario: str,
    audience: str,
    goal: str,
) -> CoachResult:
    words = transcript.split()
    has_metric = any(char.isdigit() for char in transcript)
    has_ask = any(token in transcript.lower() for token in ["ask", "need", "looking for", "next", "meeting"])
    score = 5 + int(len(words) >= 35) + int(has_metric) + int(has_ask)
    score = max(1, min(score, 8))
    next_question = f"What proof point would make this {scenario} feel undeniable to {audience}?"
    feedback = (
        "The answer has a workable core, but it can land harder with a clearer structure: problem, "
        "specific evidence, and ask. Add one concrete metric or customer detail, then connect it "
        f"directly to the goal of {goal}."
    )
    rewrite = (
        f"For {audience}, here is the sharper version: we are solving a painful, specific problem, "
        "we already have evidence that the approach works, and the next step is a focused conversation "
        f"to explore {goal}."
    )
    return CoachResult(
        transcript=transcript,
        score=score,
        feedback=feedback,
        rewrite=rewrite,
        next_question=next_question,
        strengths=["Clear intent", "Relevant topic"],
        improvements=["Add concrete evidence", "End with a sharper ask"],
    )


def coach_answer(
    transcript: str,
    scenario: str = "startup pitch",
    audience: str = "seed investors",
    goal: str = "earn a second meeting",
    history: list[ConversationTurn] | None = None,
    settings: Settings | None = None,
) -> CoachResult:
    settings = settings or get_settings()
    transcript = transcript.strip()
    if not transcript:
        raise ValueError("Transcript is empty.")

    if not settings.nebius_api_key:
        return _fallback_result(transcript, scenario, audience, goal)

    try:
        from langchain_core.prompts import ChatPromptTemplate
        from langchain_openai import ChatOpenAI
    except ImportError as exc:
        raise RuntimeError("Install project requirements before using the Nebius coach.") from exc

    prompt = ChatPromptTemplate.from_messages(
        [
            ("system", SYSTEM_PROMPT),
            (
                "human",
                "Scenario: {scenario}\nAudience: {audience}\nGoal: {goal}\n\n"
                "Conversation so far:\n{history}\n\nLatest spoken answer:\n{transcript}",
            ),
        ]
    )
    llm = ChatOpenAI(
        api_key=settings.nebius_api_key,
        base_url=settings.nebius_base_url,
        model=settings.nebius_model,
        temperature=settings.coach_temperature,
    )
    message = llm.invoke(
        prompt.format_messages(
            scenario=scenario,
            audience=audience,
            goal=goal,
            history=_history_text(history),
            transcript=transcript,
        )
    )
    data = _extract_json(str(message.content))
    return CoachResult(
        transcript=transcript,
        score=int(data.get("score", 5)),
        feedback=str(data.get("feedback", "")).strip(),
        rewrite=str(data.get("rewrite", "")).strip(),
        next_question=str(data.get("next_question", "")).strip(),
        strengths=[str(item) for item in data.get("strengths", [])][:4],
        improvements=[str(item) for item in data.get("improvements", [])][:4],
    )
