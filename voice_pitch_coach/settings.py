from __future__ import annotations

import os
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

from dotenv import load_dotenv


@dataclass(frozen=True)
class Settings:
    gradium_api_key: str
    nebius_api_key: str
    gradium_stt_url: str
    gradium_tts_url: str
    gradium_voice_id: str
    nebius_base_url: str
    nebius_model: str
    output_dir: Path
    coach_temperature: float

    @classmethod
    def from_env(cls) -> "Settings":
        load_dotenv()
        return cls(
            gradium_api_key=os.getenv("GRADIUM_API_KEY", "").strip(),
            nebius_api_key=os.getenv("NEBIUS_API_KEY", "").strip(),
            gradium_stt_url=os.getenv(
                "GRADIUM_STT_URL",
                "https://api.gradium.ai/api/post/speech/asr",
            ).strip(),
            gradium_tts_url=os.getenv(
                "GRADIUM_TTS_URL",
                "https://api.gradium.ai/api/post/speech/tts",
            ).strip(),
            gradium_voice_id=os.getenv("GRADIUM_VOICE_ID", "YTpq7expH9539ERJ").strip(),
            nebius_base_url=os.getenv("NEBIUS_BASE_URL", "https://api.tokenfactory.nebius.com/v1/").strip(),
            nebius_model=os.getenv(
                "NEBIUS_MODEL",
                "deepseek-ai/DeepSeek-R1-0528",
            ).strip(),
            output_dir=Path(os.getenv("OUTPUT_DIR", "outputs")),
            coach_temperature=float(os.getenv("COACH_TEMPERATURE", "0.35")),
        )


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings.from_env()
