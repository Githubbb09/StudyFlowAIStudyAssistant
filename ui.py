"""StudyFlow web UI. Your existing app/ code is not changed.

Run:  python ui.py
Then open http://127.0.0.1:8000

Part 1 (Python) talks to your project. Part 2 (PAGE) is the design.
"""
import uvicorn
from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from pydantic import BaseModel, Field

from app.assistant import create_learning_assistant, get_saved_progress, update_saved_progress
from app.storage import DATA_FILE

app = FastAPI()


class PlanRequest(BaseModel):
    topic: str
    level: str
    days: int = Field(ge=1, le=30)
    provider: str = "Gemini"


class DoneRequest(BaseModel):
    completed_days: int = Field(ge=0)


@app.get("/")
def page():
    return HTMLResponse(PAGE)


@app.get("/api/progress")
def read_progress():
    return get_saved_progress() if DATA_FILE.exists() else None


@app.post("/api/plan")
def create_plan(r: PlanRequest):
    try:
        return create_learning_assistant(r.topic, r.level, r.days, 0, r.provider)
    except Exception as error:
        raise HTTPException(status_code=500, detail=str(error))


@app.post("/api/done")
def mark_done(r: DoneRequest):
    progress = get_saved_progress()
    if r.completed_days > progress.plan.days:
        raise HTTPException(status_code=400, detail="That day is not in your plan.")
    return update_saved_progress(progress, r.completed_days)


# ---- Part 2: the page (HTML, CSS, JavaScript) ----
PAGE = r"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>StudyFlow</title>
<style>
@import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@400;500;700&display=swap');
:root{--bg:#031417;--ink:#f5f6fa;--muted:#93aeb0;--line:#ffffff1c;--lime:#ffb627;--violet:#2ec4b6}
*{box-sizing:border-box;margin:0}
body{background:var(--bg);color:var(--ink);font-family:'Space Grotesk',sans-serif;overflow-x:hidden}
canvas{position:fixed;inset:0;z-index:-1}
#ring{position:fixed;top:0;left:0;width:36px;height:36px;margin:-18px;border:1.5px solid var(--lime);border-radius:50%;
 pointer-events:none;z-index:9;transition:width .2s,height .2s,margin .2s,background .2s;mix-blend-mode:difference}
#ring.big{width:64px;height:64px;margin:-32px;background:#ffb62740}
main{max-width:1000px;margin:auto;padding:28px 20px 100px}
header{display:flex;justify-content:space-between;align-items:center;font-weight:700}
h1{font-size:clamp(2.8rem,9vw,6.5rem);line-height:.95;letter-spacing:-.05em;margin:90px 0 24px}
h1 em{font-style:normal;background:linear-gradient(90deg,var(--lime),#7ef0d2,var(--violet),var(--lime));background-size:300%;
 -webkit-background-clip:text;color:transparent;animation:flow 6s linear infinite}
@keyframes flow{to{background-position:300%}}
.muted{color:var(--muted)}
.glass{position:relative;background:#ffffff08;backdrop-filter:blur(18px);border:1px solid var(--line);border-radius:28px;padding:28px}
.glass::before{content:"";position:absolute;inset:0;border-radius:inherit;pointer-events:none;
 background:radial-gradient(280px at var(--x,-300px) var(--y,-300px),#2ec4b638,transparent 70%)}
form{margin-top:48px;display:grid;gap:26px}
.field{position:relative}
.field input{width:100%;background:none;border:0;border-bottom:2px solid var(--line);color:var(--ink);font:500 1.8rem 'Space Grotesk';padding:28px 0 10px;outline:0;transition:border-color .3s}
.field input:focus{border-color:var(--lime)}
.field label{position:absolute;left:0;top:30px;font-size:1.4rem;color:var(--muted);pointer-events:none;transition:.25s}
.field input:focus+label,.field input:not(:placeholder-shown)+label{top:0;font-size:.85rem;color:var(--lime)}
.row{display:flex;flex-wrap:wrap;gap:24px;align-items:center;justify-content:space-between}
.seg{display:flex;gap:4px;padding:5px;border:1px solid var(--line);border-radius:99px}
.seg input{position:absolute;opacity:0}
.seg span{display:block;padding:10px 18px;border-radius:99px;transition:.3s}
.seg input:checked+span{background:var(--ink);color:var(--bg)}
.seg input:focus-visible+span,button:focus-visible{outline:2px solid var(--lime);outline-offset:2px}
input[type=range]{width:220px;accent-color:var(--lime)}
button{font:700 1rem 'Space Grotesk';color:var(--ink);background:#ffffff0d;border:1px solid var(--line);border-radius:99px;padding:14px 24px;cursor:pointer;transition:transform .2s,box-shadow .3s}
.primary{position:relative;overflow:hidden;background:var(--lime);color:var(--bg);border:0;font-size:1.15rem;padding:20px 36px}
.primary:hover{box-shadow:0 0 50px #ffb62780}
button:disabled{opacity:.5}
.wave{position:absolute;width:20px;height:20px;margin:-10px;border-radius:50%;background:#0004;animation:wave .7s forwards}
@keyframes wave{to{scale:25;opacity:0}}
#plan{margin-top:90px}
#percent{font-size:4.5rem;font-weight:700;color:var(--lime)}
.bar{height:6px;background:var(--line);border-radius:9px;margin:16px 0 30px}
.bar i{display:block;height:100%;border-radius:9px;background:linear-gradient(90deg,var(--violet),var(--lime));transition:width .8s cubic-bezier(.3,1.5,.4,1)}
.days{display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:18px}
.day{text-align:left;border-radius:24px;font-weight:400;line-height:1.6;animation:in .7s both}
.day b{display:block;font-size:1.2rem;margin:10px 0;line-height:1.3}
.day small{color:var(--violet);font-weight:700}
.day.done{border-color:var(--lime);background:#ffb62714}.day.done small{color:var(--lime)}
@keyframes in{from{opacity:0;translate:0 40px}}
@media(pointer:coarse){#ring{display:none}}
@media(prefers-reduced-motion:reduce){*{animation:none!important;transition:none!important}}
button{position:relative}
.day:hover{translate:0 -8px;box-shadow:0 24px 60px -20px #ff6b4aaa}
.day{transition:translate .3s,box-shadow .3s}
#trail{inset:0;z-index:9;pointer-events:none}
#sky{background:linear-gradient(#020d11 30%,#07353a 60%,#031417)}
#peak{width:100%;display:block;margin:10px 0 34px;overflow:visible}
/* keep the topic box dark while typing or autofilling */
:root{color-scheme:dark}
.field input:-webkit-autofill,.field input:-webkit-autofill:hover,.field input:-webkit-autofill:focus{
 -webkit-text-fill-color:var(--ink);caret-color:var(--ink);transition:background-color 9999s ease-in-out 0s,border-color .3s}
</style>
</head>
<body>
<canvas id="sky"></canvas><canvas id="trail"></canvas>
<main>
 <header><span>◆ StudyFlow</span><span class="muted">AI study planner</span></header>
 <h1>Learn anything.<br><em>Day by day.</em></h1>
 <p class="muted">Name a topic and get a plan you can tick off.</p>
 <form class="glass" id="form">
  <div class="field"><input id="topic" autocomplete="off" placeholder=" " required><label for="topic">What do you want to learn?</label></div>
  <div class="row">
   <div class="seg" role="radiogroup" aria-label="Level">
    <label><input type="radio" name="level" value="Beginner" checked><span>Beginner</span></label>
    <label><input type="radio" name="level" value="Intermediate"><span>Intermediate</span></label>
    <label><input type="radio" name="level" value="Advanced"><span>Advanced</span></label>
   </div>
   <label>Duration: <b id="shown">7</b> days<br><input id="days" type="range" min="1" max="30" value="7"></label>
  </div>
  <div class="row">
   <label class="muted"><input id="offline" type="checkbox"> Offline demo (no API)</label>
   <button class="primary" id="go">Generate my plan →</button>
  </div>
  <p id="message" aria-live="polite"></p>
 </form>
 <section id="plan" hidden>
  <div class="row"><h2 id="title"></h2><span id="percent"></span></div>
  <p class="muted">Click a day to mark progress.</p>
  <svg id="peak" viewBox="0 0 1000 300" role="img" aria-label="Your climb to the summit">
   <defs><linearGradient id="glow"><stop stop-color="#7ef0d2"/><stop offset=".5" stop-color="#ff6b4a"/><stop offset="1" stop-color="#ffb627"/></linearGradient></defs>
   <path d="M0 300 250 150 370 210 620 80 720 130 900 35 1000 120 1000 300Z" fill="#2ec4b622" stroke="#2ec4b666"/>
   <path id="route" d="M30 280 C200 270 170 190 300 205 S450 220 500 165 S640 150 700 140 S800 110 900 35" fill="none" stroke="#ffffff40" stroke-width="4" stroke-dasharray="4 10"/>
   <path id="lit" fill="none" stroke="url(#glow)" stroke-width="7" stroke-linecap="round"/>
   <g id="stops"></g>
   <text x="895" y="35" font-size="38">🚩</text>
   <text id="climber" font-size="40" text-anchor="middle">🧗</text>
  </svg>
  <div class="days" id="list"></div>
 </section>
</main>
<script>
const $ = id => document.getElementById(id);
let saved = null;

async function api(url, body) {
  const response = await fetch(url, body && {method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify(body)});
  const data = await response.json();
  if (!response.ok) throw new Error(typeof data.detail === 'string' ? data.detail : 'Check your inputs.');
  return data;
}

// Cards are built once; ticking only changes their style
function build() {
  if (!saved) return;
  $('plan').hidden = false;
  $('list').replaceChildren(...saved.plan.structure.map((d, i) => {
    const card = document.createElement('button');
    card.className = 'day glass';
    card.style.animationDelay = Math.min(i, 9) * .07 + 's';
    for (const [tag, text] of [['small', 'DAY ' + d.day], ['b', d.topic], ['span', d.instructions]])
      card.appendChild(document.createElement(tag)).textContent = text;
    card.onclick = async () => {
      try {
        saved = await api('/api/done', {completed_days: d.day <= saved.completed_days ? d.day - 1 : d.day});
        update();
      } catch (error) { $('message').textContent = error.message; }
    };
    return card;
  }));
  update();
}

function update() {
  $('title').textContent = saved.plan.title;
  $('percent').textContent = Math.round(saved.progress_percentage) + '%';
  climb();
  [...$('list').children].forEach((card, i) => card.classList.toggle('done', i < saved.completed_days));
}

$('days').oninput = e => $('shown').textContent = e.target.value;
$('form').onsubmit = async event => {
  event.preventDefault();
  $('go').disabled = true;
  $('message').textContent = 'Building your plan...';
  try {
    saved = await api('/api/plan', {topic: $('topic').value, level: document.querySelector('[name=level]:checked').value,
      days: Number($('days').value), provider: $('offline').checked ? 'Offline demo' : 'Gemini'});
    $('message').textContent = '';
    build();
    $('plan').scrollIntoView({behavior: 'smooth'});
  } catch (error) { $('message').textContent = error.message; }
  $('go').disabled = false;
};

// Mountain climb: the climber walks the route as you finish days
const route = $('route'), total = route.getTotalLength();
$('lit').setAttribute('d', route.getAttribute('d'));
let at = 0, goal = 0;
function climb() {
  goal = saved.completed_days / saved.plan.days;
  $('stops').replaceChildren(...saved.plan.structure.map((d, i) => {
    const p = route.getPointAtLength(total * (i + 1) / saved.plan.days);
    const dot = document.createElementNS('http://www.w3.org/2000/svg', 'circle');
    for (const [key, value] of Object.entries({cx: p.x, cy: p.y, r: 7, fill: i < saved.completed_days ? '#ffb627' : '#0c3b40', stroke: '#fff'}))
      dot.setAttribute(key, value);
    return dot;
  }));
}

// Card spotlight
const mouse = {x: -999, y: -999};
addEventListener('pointermove', e => {
  mouse.x = e.clientX; mouse.y = e.clientY;
  trail.push({x: e.clientX, y: e.clientY, life: 1});
  const card = e.target.closest('.glass');
  if (card) { const box = card.getBoundingClientRect();
    card.style.setProperty('--x', e.clientX - box.left + 'px'); card.style.setProperty('--y', e.clientY - box.top + 'px'); }
});
$('go').onpointermove = e => { const b = $('go').getBoundingClientRect();
  $('go').style.transform = `translate(${(e.clientX - b.x - b.width / 2) * .15}px,${(e.clientY - b.y - b.height / 2) * .3}px)`; };
$('go').onpointerleave = () => $('go').style.transform = '';
$('go').onpointerdown = e => { const w = document.createElement('i'); w.className = 'wave';
  w.style.left = e.offsetX + 'px'; w.style.top = e.offsetY + 'px'; $('go').appendChild(w); setTimeout(() => w.remove(), 700); };

// 3D wave ocean behind the page, light ribbon and fireworks on top
const canvas = $('sky'), pen = canvas.getContext('2d');
const top2 = $('trail'), ink = top2.getContext('2d');
const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
let trail = [], sparks = [], shocks = [], time = 0;
function resize() {
  canvas.width = top2.width = innerWidth; canvas.height = top2.height = innerHeight;
}
addEventListener('pointerdown', e => {
  if (calm) return;
  shocks.push({x: e.clientX, y: e.clientY, age: 0});
  for (let i = 0; i < 36; i++) {
    const angle = i / 36 * Math.PI * 2, speed = 2 + Math.random() * 6;
    sparks.push({x: e.clientX, y: e.clientY, dx: Math.cos(angle) * speed, dy: Math.sin(angle) * speed, life: 1, hue: Math.random() < .5 ? 15 + Math.random() * 35 : 165 + Math.random() * 20});
  }
});
function draw() {
  const w = canvas.width, h = canvas.height;
  if (!calm) time += .025;
  pen.clearRect(0, 0, w, h);
  for (let row = 0; row < 34; row++) {
    const near = row / 33, spread = .5 + near * 1.3;
    for (let col = 0; col < 64; col++) {
      const x = w / 2 + (col - 31.5) * (w / 56) * spread;
      let y = h * .42 + near * near * h * .62 + Math.sin(col * .35 + time * 2) * Math.cos(row * .4 + time) * 34 * spread;
      const lift = Math.max(0, 1 - Math.hypot(x - mouse.x, y - mouse.y) / 180);
      y -= lift * 70;
      for (const s of shocks) if (Math.abs(Math.hypot(x - s.x, y - s.y) - s.age * 12) < 30) y -= 35 * (1 - s.age / 60);
      pen.fillStyle = `hsla(${165 + col * .5 - lift * 125},100%,${60 + lift * 30}%,${.2 + near * .7})`;
      const size = 1 + near * 2.5 + lift * 3;
      pen.fillRect(x, y, size, size);
    }
  }
  shocks = shocks.filter(s => ++s.age < 60);
  ink.clearRect(0, 0, w, h);
  ink.lineCap = 'round';
  for (let i = 1; i < trail.length && !calm; i++) {
    const a = trail[i - 1], b = trail[i];
    ink.strokeStyle = `hsla(${28 + 22 * Math.sin(time * 3 + i / 5)},100%,65%,${b.life})`;
    ink.lineWidth = b.life * 9;
    ink.beginPath(); ink.moveTo(a.x, a.y); ink.lineTo(b.x, b.y); ink.stroke();
  }
  trail.forEach(p => p.life -= .06);
  trail = trail.filter(p => p.life > 0);
  for (const p of sparks) {
    p.x += p.dx; p.y += p.dy; p.dy += .12; p.life -= .02;
    ink.fillStyle = `hsla(${p.hue},100%,65%,${Math.max(p.life, 0)})`;
    ink.fillRect(p.x, p.y, 4, 4);
  }
  sparks = sparks.filter(p => p.life > 0);
  at += (goal - at) * .05;
  $('lit').style.strokeDasharray = `${total * at} ${total}`;
  $('lit').style.opacity = at > .002 ? 1 : 0;
  const spot = route.getPointAtLength(total * at);
  $('climber').setAttribute('x', spot.x);
  $('climber').setAttribute('y', spot.y - 8 + (calm ? 0 : Math.sin(time * 6) * 3));
  requestAnimationFrame(draw);
}
addEventListener('resize', resize);
resize(); draw();
api('/api/progress').then(data => { saved = data; build(); }).catch(error => $('message').textContent = error.message);
</script>
</body>
</html>
"""

if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000)
