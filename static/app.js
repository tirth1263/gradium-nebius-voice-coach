const startButton = document.querySelector("#startButton");
const stopButton = document.querySelector("#stopButton");
const statusEl = document.querySelector("#status");
const waveform = document.querySelector("#waveform");
const ctx = waveform.getContext("2d");
const transcriptEl = document.querySelector("#transcript");
const feedbackEl = document.querySelector("#feedback");
const rewriteEl = document.querySelector("#rewrite");
const scoreEl = document.querySelector("#score");
const nextQuestionEl = document.querySelector("#nextQuestion");
const coachPromptEl = document.querySelector("#coachPrompt");

let audioContext;
let source;
let processor;
let stream;
let recording = false;
let buffers = [];
let sampleRate = 48000;
let history = [];

function setStatus(text) {
  statusEl.textContent = text;
}

function drawIdle() {
  ctx.clearRect(0, 0, waveform.width, waveform.height);
  ctx.fillStyle = "#ffffff";
  ctx.fillRect(0, 0, waveform.width, waveform.height);
  ctx.strokeStyle = "#cad7cf";
  ctx.lineWidth = 1;
  ctx.beginPath();
  ctx.moveTo(0, waveform.height / 2);
  ctx.lineTo(waveform.width, waveform.height / 2);
  ctx.stroke();
}

function drawWave(samples) {
  ctx.clearRect(0, 0, waveform.width, waveform.height);
  ctx.fillStyle = "#ffffff";
  ctx.fillRect(0, 0, waveform.width, waveform.height);
  ctx.strokeStyle = "#0f766e";
  ctx.lineWidth = 3;
  ctx.beginPath();
  const step = Math.max(1, Math.floor(samples.length / waveform.width));
  const middle = waveform.height / 2;
  for (let x = 0; x < waveform.width; x += 1) {
    const sample = samples[x * step] || 0;
    const y = middle + sample * middle * 0.82;
    if (x === 0) ctx.moveTo(x, y);
    else ctx.lineTo(x, y);
  }
  ctx.stroke();
}

function flattenBuffers(chunks) {
  const total = chunks.reduce((sum, chunk) => sum + chunk.length, 0);
  const output = new Float32Array(total);
  let offset = 0;
  chunks.forEach((chunk) => {
    output.set(chunk, offset);
    offset += chunk.length;
  });
  return output;
}

function writeString(view, offset, text) {
  for (let i = 0; i < text.length; i += 1) {
    view.setUint8(offset + i, text.charCodeAt(i));
  }
}

function encodeWav(samples, rate) {
  const buffer = new ArrayBuffer(44 + samples.length * 2);
  const view = new DataView(buffer);
  writeString(view, 0, "RIFF");
  view.setUint32(4, 36 + samples.length * 2, true);
  writeString(view, 8, "WAVE");
  writeString(view, 12, "fmt ");
  view.setUint32(16, 16, true);
  view.setUint16(20, 1, true);
  view.setUint16(22, 1, true);
  view.setUint32(24, rate, true);
  view.setUint32(28, rate * 2, true);
  view.setUint16(32, 2, true);
  view.setUint16(34, 16, true);
  writeString(view, 36, "data");
  view.setUint32(40, samples.length * 2, true);
  let offset = 44;
  for (let i = 0; i < samples.length; i += 1) {
    const sample = Math.max(-1, Math.min(1, samples[i]));
    view.setInt16(offset, sample < 0 ? sample * 0x8000 : sample * 0x7fff, true);
    offset += 2;
  }
  return new Blob([view], { type: "audio/wav" });
}

async function startRecording() {
  stream = await navigator.mediaDevices.getUserMedia({ audio: true });
  audioContext = new AudioContext();
  sampleRate = audioContext.sampleRate;
  source = audioContext.createMediaStreamSource(stream);
  processor = audioContext.createScriptProcessor(4096, 1, 1);
  buffers = [];
  recording = true;
  processor.onaudioprocess = (event) => {
    if (!recording) return;
    const input = event.inputBuffer.getChannelData(0);
    const copy = new Float32Array(input);
    buffers.push(copy);
    drawWave(copy);
  };
  source.connect(processor);
  processor.connect(audioContext.destination);
  startButton.disabled = true;
  stopButton.disabled = false;
  setStatus("Recording");
}

async function stopRecording() {
  recording = false;
  startButton.disabled = false;
  stopButton.disabled = true;
  setStatus("Sending");
  processor?.disconnect();
  source?.disconnect();
  stream?.getTracks().forEach((track) => track.stop());
  await audioContext?.close();

  const wavBlob = encodeWav(flattenBuffers(buffers), sampleRate);
  await sendTurn(wavBlob);
  drawIdle();
}

async function sendTurn(blob) {
  const formData = new FormData();
  formData.append("audio", blob, "answer.wav");
  formData.append("scenario", document.querySelector("#scenario").value);
  formData.append("audience", document.querySelector("#audience").value);
  formData.append("goal", document.querySelector("#goal").value);
  formData.append("history_json", JSON.stringify(history));

  try {
    const response = await fetch("/api/turn", { method: "POST", body: formData });
    const payload = await response.json();
    if (!response.ok) throw new Error(payload.detail || "Coach request failed.");
    renderResult(payload);
  } catch (error) {
    setStatus("Error");
    feedbackEl.textContent = error.message;
  }
}

function renderResult(payload) {
  transcriptEl.textContent = payload.transcript;
  scoreEl.textContent = payload.score;
  feedbackEl.textContent = payload.feedback;
  rewriteEl.textContent = payload.rewrite;
  nextQuestionEl.textContent = payload.next_question;
  coachPromptEl.textContent = payload.next_question;
  history.push({ role: "user", content: payload.transcript });
  history.push({ role: "coach", content: payload.next_question });
  history = history.slice(-8);
  setStatus("Ready");
  if (payload.audio_base64) {
    const audio = new Audio(`data:${payload.audio_mime};base64,${payload.audio_base64}`);
    audio.play();
  }
}

startButton.addEventListener("click", () => {
  startRecording().catch((error) => {
    setStatus("Mic error");
    feedbackEl.textContent = error.message;
  });
});
stopButton.addEventListener("click", stopRecording);
drawIdle();
