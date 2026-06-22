from __future__ import annotations

from pydantic import BaseModel, Field


class ConversationTurn(BaseModel):
    role: str = Field(pattern="^(user|coach)$")
    content: str


class CoachResult(BaseModel):
    transcript: str
    score: int = Field(ge=1, le=10)
    feedback: str
    rewrite: str
    next_question: str
    strengths: list[str] = Field(default_factory=list)
    improvements: list[str] = Field(default_factory=list)


class TextTurnRequest(BaseModel):
    answer: str = Field(min_length=1)
    scenario: str = "startup pitch"
    audience: str = "seed investors"
    goal: str = "earn a second meeting"
    history: list[ConversationTurn] = Field(default_factory=list)


class TurnResponse(BaseModel):
    transcript: str
    score: int
    feedback: str
    rewrite: str
    next_question: str
    strengths: list[str]
    improvements: list[str]
    audio_base64: str | None = None
    audio_mime: str | None = None
