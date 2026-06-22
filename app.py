from __future__ import annotations

import tempfile
from pathlib import Path

import streamlit as st

from voice_pitch_coach.coach import coach_answer
from voice_pitch_coach.gradium_audio import GradiumAudioError, synthesize_speech, transcribe_audio


st.set_page_config(page_title="PitchLoop Voice Coach", page_icon="PL", layout="wide")
st.title("PitchLoop Voice Coach")
st.caption("Gradium STT/TTS + LangChain + Nebius for short, practical pitch practice loops.")

with st.sidebar:
    scenario = st.text_input("Scenario", "startup pitch")
    audience = st.text_input("Audience", "seed investors")
    goal = st.text_input("Goal", "earn a second meeting")
    language = st.text_input("Language", "en")

left, right = st.columns([0.55, 0.45])

with left:
    uploaded = st.file_uploader("Upload a recorded answer", type=["wav", "mp3", "webm", "ogg", "m4a"])
    typed_answer = st.text_area("Or paste an answer", height=180)
    run = st.button("Coach this answer", type="primary")

with right:
    st.subheader("Latest coaching turn")
    result_box = st.container()

if run:
    try:
        if uploaded:
            transcript = transcribe_audio(
                uploaded.getvalue(),
                content_type=uploaded.type or "audio/wav",
                language=language,
            )
        else:
            transcript = typed_answer.strip()
        if not transcript:
            st.warning("Add an audio file or typed answer first.")
            st.stop()

        result = coach_answer(transcript, scenario=scenario, audience=audience, goal=goal)
        with result_box:
            st.metric("Score", f"{result.score}/10")
            st.write("**Transcript**")
            st.write(result.transcript)
            st.write("**Feedback**")
            st.write(result.feedback)
            st.write("**Sharper rewrite**")
            st.write(result.rewrite)
            st.write("**Next question**")
            st.write(result.next_question)

        if uploaded:
            spoken = (
                f"Score: {result.score} out of 10. {result.feedback} "
                f"Try this rewrite: {result.rewrite} Next question: {result.next_question}"
            )
            audio = synthesize_speech(spoken)
            with tempfile.NamedTemporaryFile(delete=False, suffix=".wav") as handle:
                handle.write(audio)
                temp_path = Path(handle.name)
            st.audio(temp_path.read_bytes(), format="audio/wav")
    except GradiumAudioError as exc:
        st.error(str(exc))
    except Exception as exc:
        st.error(f"Coaching failed: {exc}")
