from __future__ import annotations

import argparse
import mimetypes
from pathlib import Path

from .coach import coach_answer
from .gradium_audio import synthesize_speech, transcribe_audio
from .settings import get_settings


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Run PitchLoop from an audio file.")
    parser.add_argument("audio_file", type=Path, help="Path to a WAV or compatible audio file.")
    parser.add_argument("--scenario", default="startup pitch")
    parser.add_argument("--audience", default="seed investors")
    parser.add_argument("--goal", default="earn a second meeting")
    parser.add_argument("--language", default="en")
    return parser


def main() -> None:
    args = build_parser().parse_args()
    settings = get_settings()
    audio_bytes = args.audio_file.read_bytes()
    content_type = mimetypes.guess_type(args.audio_file.name)[0] or "audio/wav"

    transcript = transcribe_audio(audio_bytes, content_type=content_type, language=args.language, settings=settings)
    result = coach_answer(
        transcript,
        scenario=args.scenario,
        audience=args.audience,
        goal=args.goal,
        settings=settings,
    )
    spoken = (
        f"Score: {result.score} out of 10. {result.feedback} "
        f"Try this rewrite: {result.rewrite} Next question: {result.next_question}"
    )
    audio = synthesize_speech(spoken, settings=settings)
    settings.output_dir.mkdir(parents=True, exist_ok=True)
    output_path = settings.output_dir / "coach-feedback.wav"
    output_path.write_bytes(audio)

    print(f"Transcript: {result.transcript}")
    print(f"Score: {result.score}/10")
    print(f"Feedback: {result.feedback}")
    print(f"Rewrite: {result.rewrite}")
    print(f"Next question: {result.next_question}")
    print(f"Audio written to: {output_path}")


if __name__ == "__main__":
    main()
