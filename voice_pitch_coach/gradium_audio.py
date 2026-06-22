from __future__ import annotations

import json
from typing import Any

import requests

from .settings import Settings, get_settings


class GradiumAudioError(RuntimeError):
    """Raised when the Gradium API cannot complete an audio operation."""


def _require_key(settings: Settings) -> str:
    if not settings.gradium_api_key:
        raise GradiumAudioError("Set GRADIUM_API_KEY in your environment before using voice mode.")
    return settings.gradium_api_key


def _message_text(message: dict[str, Any]) -> str:
    value = message.get("text") or message.get("transcript") or ""
    if isinstance(value, list):
        return " ".join(str(part) for part in value)
    return str(value)


def transcribe_audio(
    audio_bytes: bytes,
    content_type: str = "audio/wav",
    language: str | None = "en",
    settings: Settings | None = None,
) -> str:
    settings = settings or get_settings()
    api_key = _require_key(settings)
    params = {}
    if language:
        params["json_config"] = json.dumps({"language": language})

    with requests.post(
        settings.gradium_stt_url,
        data=audio_bytes,
        params=params,
        headers={"x-api-key": api_key, "Content-Type": content_type},
        stream=True,
        timeout=(10, 120),
    ) as response:
        if response.status_code >= 400:
            raise GradiumAudioError(f"Gradium STT failed: {response.status_code} {response.text[:500]}")

        text_chunks: list[str] = []
        final_chunks: list[str] = []
        for raw_line in response.iter_lines(decode_unicode=True):
            if not raw_line:
                continue
            try:
                message = json.loads(raw_line)
            except json.JSONDecodeError:
                continue
            message_type = message.get("type")
            if message_type == "error":
                raise GradiumAudioError(str(message.get("message") or message))
            if message_type == "end_text":
                final_chunks.append(_message_text(message))
            elif message_type == "text":
                text_chunks.append(_message_text(message))

    transcript = " ".join(chunk.strip() for chunk in (final_chunks or text_chunks) if chunk.strip())
    if not transcript:
        raise GradiumAudioError("Gradium STT returned an empty transcript.")
    return " ".join(transcript.split())


def synthesize_speech(
    text: str,
    settings: Settings | None = None,
    output_format: str = "wav",
) -> bytes:
    settings = settings or get_settings()
    api_key = _require_key(settings)
    payload = {
        "text": text.strip(),
        "voice_id": settings.gradium_voice_id,
        "output_format": output_format,
        "only_audio": True,
    }
    response = requests.post(
        settings.gradium_tts_url,
        json=payload,
        headers={"x-api-key": api_key, "Content-Type": "application/json"},
        timeout=(10, 120),
    )
    if response.status_code >= 400:
        raise GradiumAudioError(f"Gradium TTS failed: {response.status_code} {response.text[:500]}")
    return response.content
