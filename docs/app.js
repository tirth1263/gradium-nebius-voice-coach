const canvas = document.querySelector("#signalCanvas");
const ctx = canvas.getContext("2d");
const form = document.querySelector("#coachForm");
const answerEl = document.querySelector("#answer");

function drawSignal(time = 0) {
  ctx.clearRect(0, 0, canvas.width, canvas.height);
  ctx.fillStyle = "#ffffff";
  ctx.fillRect(0, 0, canvas.width, canvas.height);

  const lanes = [
    { y: 90, color: "#0f766e", label: "audio" },
    { y: 180, color: "#2d5b8f", label: "reasoning" },
    { y: 270, color: "#c9543c", label: "spoken reply" },
  ];

  lanes.forEach((lane, index) => {
    ctx.strokeStyle = "#d9ded5";
    ctx.lineWidth = 1;
    ctx.beginPath();
    ctx.moveTo(40, lane.y);
    ctx.lineTo(canvas.width - 40, lane.y);
    ctx.stroke();

    ctx.strokeStyle = lane.color;
    ctx.lineWidth = 5;
    ctx.beginPath();
    for (let x = 40; x < canvas.width - 40; x += 8) {
      const amp = 18 + index * 5;
      const y = lane.y + Math.sin((x + time * (1.8 + index)) / (22 + index * 8)) * amp;
      if (x === 40) ctx.moveTo(x, y);
      else ctx.lineTo(x, y);
    }
    ctx.stroke();

    ctx.fillStyle = lane.color;
    ctx.font = "700 18px Inter, system-ui, sans-serif";
    ctx.fillText(lane.label, 52, lane.y - 34);
  });

  requestAnimationFrame(drawSignal);
}

function hasMetric(text) {
  return /\d|percent|%|hours|users|customers|revenue|pilot|month/i.test(text);
}

function scoreAnswer(text) {
  const words = text.trim().split(/\s+/).filter(Boolean);
  let score = 4;
  if (words.length >= 30) score += 1;
  if (words.length >= 55) score += 1;
  if (hasMetric(text)) score += 2;
  if (/customer|clinic|founder|team|buyer|investor|developer|operator/i.test(text)) score += 1;
  if (/next|raise|meeting|pilot|expand|call|ask/i.test(text)) score += 1;
  return Math.max(1, Math.min(10, score));
}

function renderCoaching(event) {
  event.preventDefault();
  const text = answerEl.value.trim();
  const scenario = document.querySelector("#scenario").value;
  const audience = document.querySelector("#audience").value;
  const goal = document.querySelector("#goal").value;
  const score = scoreAnswer(text);
  const hasNumbers = hasMetric(text);
  const hasAsk = /next|raise|meeting|pilot|expand|call|ask/i.test(text);

  document.querySelector("#score").textContent = score;
  document.querySelector("#summary").textContent =
    score >= 8 ? "Specific, credible, and close to investor-ready." : "Promising, but it needs sharper evidence and a clearer ask.";
  document.querySelector("#feedback").textContent = hasNumbers
    ? "This answer gives the audience something concrete to believe. Make the opening pain more vivid, then connect the proof point directly to the next step."
    : "The answer is understandable, but it needs one concrete metric, customer detail, or before-and-after proof point so the audience can trust the claim.";
  document.querySelector("#rewrite").textContent =
    `For ${audience}, frame the ${scenario} around a specific pain, one measurable proof point, and a direct next step toward ${goal}. Keep it spoken, simple, and confident.`;
  document.querySelector("#nextQuestion").textContent = hasAsk
    ? "What is the strongest objection this audience might raise, and how would you answer it in one sentence?"
    : "What clear next step do you want this audience to take after hearing your answer?";
}

form.addEventListener("submit", renderCoaching);
drawSignal();
