from __future__ import annotations

import base64
import json
from pathlib import Path

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from starlette.concurrency import run_in_threadpool

from voice_pitch_coach.coach import coach_answer
from voice_pitch_coach.gradium_audio import GradiumAudioError, synthesize_speech, transcribe_audio
from voice_pitch_coach.schemas import ConversationTurn, TextTurnRequest, TurnResponse


ROOT = Path(__file__).parent
STATIC_DIR = ROOT / "static"

app = FastAPI(
    title="PitchLoop Voice Coach",
    description="Conversational voice coach powered by Gradium STT/TTS, LangChain, and Nebius.",
)
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


@app.get("/", include_in_schema=False)
def index() -> FileResponse:
    return FileResponse(STATIC_DIR / "index.html")


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


def _parse_history(history_json: str | None) -> list[ConversationTurn]:
    if not history_json:
        return []
    try:
        raw = json.loads(history_json)
        return [ConversationTurn.model_validate(item) for item in raw]
    except Exception as exc:
        raise HTTPException(status_code=400, detail="history_json must be a JSON array of turns.") from exc


def _spoken_response(result) -> str:
    return (
        f"Score: {result.score} out of 10. {result.feedback} "
        f"Here is a tighter version: {result.rewrite} "
        f"Next question: {result.next_question}"
    )


@app.post("/api/turn", response_model=TurnResponse)
async def voice_turn(
    audio: UploadFile = File(...),
    scenario: str = Form("startup pitch"),
    audience: str = Form("seed investors"),
    goal: str = Form("earn a second meeting"),
    language: str = Form("en"),
    history_json: str | None = Form(None),
) -> TurnResponse:
    audio_bytes = await audio.read()
    if not audio_bytes:
        raise HTTPException(status_code=400, detail="No audio was uploaded.")

    history = _parse_history(history_json)
    try:
        transcript = await run_in_threadpool(
            transcribe_audio,
            audio_bytes,
            audio.content_type or "audio/wav",
            language,
        )
        result = await run_in_threadpool(
            coach_answer,
            transcript,
            scenario,
            audience,
            goal,
            history,
        )
        reply_audio = await run_in_threadpool(synthesize_speech, _spoken_response(result))
    except (GradiumAudioError, ValueError, RuntimeError) as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc

    return TurnResponse(
        transcript=result.transcript,
        score=result.score,
        feedback=result.feedback,
        rewrite=result.rewrite,
        next_question=result.next_question,
        strengths=result.strengths,
        improvements=result.improvements,
        audio_base64=base64.b64encode(reply_audio).decode("ascii"),
        audio_mime="audio/wav",
    )


@app.post("/api/text-turn", response_model=TurnResponse)
async def text_turn(payload: TextTurnRequest) -> TurnResponse:
    try:
        result = await run_in_threadpool(
            coach_answer,
            payload.answer,
            payload.scenario,
            payload.audience,
            payload.goal,
            payload.history,
        )
    except (ValueError, RuntimeError) as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc

    return TurnResponse(
        transcript=result.transcript,
        score=result.score,
        feedback=result.feedback,
        rewrite=result.rewrite,
        next_question=result.next_question,
        strengths=result.strengths,
        improvements=result.improvements,
    )
