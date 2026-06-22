# PitchLoop Voice Coach

**PitchLoop** is a conversational voice-agent example powered by **Gradium**, **Nebius Token Factory**, and **LangChain**. It helps founders, developers, and operators rehearse spoken pitches, interviews, demos, and sales answers in fast coaching loops.

Live project website: https://tirth1263.github.io/gradium-nebius-voice-coach/

## Why this project is useful

Most pitch practice tools stop at recording. PitchLoop closes the loop: speak an answer, get a transcript, receive a structured score, hear concise feedback, and continue with the next coaching question. The result feels closer to a practice partner than a static form.

The project is intentionally lightweight so it is easy to study, fork, and extend. FastAPI serves the browser recorder, Gradium handles speech-to-text and text-to-speech, LangChain orchestrates the coaching prompt, and Nebius Token Factory provides the LLM reasoning layer.

## What it does

- Records a spoken answer in the browser and sends it as WAV audio.
- Uses Gradium STT to transcribe the answer.
- Uses LangChain with a Nebius OpenAI-compatible chat model to score the answer.
- Returns a score, practical feedback, a sharper rewrite, strengths, improvements, and the next question.
- Uses Gradium TTS to speak the coaching response back to the user.
- Includes a Streamlit analysis UI and a command-line workflow for local audio files.
- Publishes a static project website from `docs/` for a public, deployment-ready preview.

## Project structure

```text
.
|-- app.py                         # Streamlit voice-agent analysis UI
|-- voice_agent_server.py          # FastAPI conversational voice UI
|-- static/                        # Browser recorder + conversation frontend
|-- docs/                          # Public GitHub Pages website
|-- voice_pitch_coach/
|   |-- coach.py                   # LangChain + Nebius coaching agent
|   |-- gradium_audio.py           # Gradium STT/TTS wrapper
|   |-- cli.py                     # WAV-file command-line workflow
|   |-- schemas.py                 # Structured feedback models
|   `-- settings.py                # Environment loading
|-- requirements.txt
|-- pyproject.toml
`-- .env.example
```

## Setup

This project needs Python 3.10 or newer.

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

On Windows PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
```

Then fill:

```bash
GRADIUM_API_KEY=...
NEBIUS_API_KEY=...
```

## Run the conversational voice agent

```bash
uvicorn voice_agent_server:app --host 127.0.0.1 --port 8501
```

Open the local URL, record an answer, stop the recording, and PitchLoop will return the transcript, score, feedback, rewrite, next prompt, and Gradium voice reply.

## Run the Streamlit analysis UI

```bash
streamlit run app.py
```

## Run from a WAV file

```bash
python -m voice_pitch_coach.cli samples/my_pitch.wav \
  --scenario "startup pitch" \
  --audience "seed investors" \
  --goal "earn a second meeting"
```

The CLI prints the transcript, score, feedback, rewrite, and next question. It also writes spoken feedback to `outputs/coach-feedback.wav`.

## Environment variables

| Variable | Purpose |
| --- | --- |
| `GRADIUM_API_KEY` | API key for Gradium STT and TTS. |
| `NEBIUS_API_KEY` | API key for the Nebius chat model. |
| `GRADIUM_STT_URL` | Gradium speech-to-text REST endpoint. |
| `GRADIUM_TTS_URL` | Gradium text-to-speech REST endpoint. |
| `GRADIUM_VOICE_ID` | Voice used for spoken feedback. |
| `NEBIUS_BASE_URL` | OpenAI-compatible Nebius base URL. |
| `NEBIUS_MODEL` | Chat model used by LangChain. |
| `OUTPUT_DIR` | Folder for generated audio outputs. |
| `COACH_TEMPERATURE` | Creativity level for coaching responses. |

## API endpoints

| Endpoint | Method | Description |
| --- | --- | --- |
| `/` | `GET` | Browser voice-coach UI. |
| `/health` | `GET` | Health check. |
| `/api/turn` | `POST` | Accepts audio and returns transcript, coaching JSON, and TTS audio. |
| `/api/text-turn` | `POST` | Accepts typed text and returns coaching JSON without TTS. |

## How the coaching loop works

1. The browser records a short answer and encodes it as WAV.
2. FastAPI sends the audio bytes to Gradium STT.
3. The transcript, scenario, audience, and goal are passed into a LangChain prompt.
4. Nebius returns structured coaching JSON.
5. FastAPI asks Gradium TTS to synthesize the feedback and next question.
6. The browser renders the coaching turn and plays the reply.

## Notes

The public website in `docs/` is a static preview designed for GitHub Pages. The full voice loop requires the FastAPI app plus private API keys, so secrets stay on the server and are never placed in the browser.

## License

MIT
