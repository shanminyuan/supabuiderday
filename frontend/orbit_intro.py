"""Opening screen. Follower cards climb in a spiral, the camera swings over the top,
then everything settles into one turning ring. Drag to spin, hover to slow down."""
import streamlit as st

HTML = """
<nav id="nav">
  <button class="logo" data-go="top"><svg viewBox="0 0 48 48" fill="none" aria-hidden="true">
        <circle cx="24" cy="24" r="13.5" fill="#16181D"/>
        <ellipse cx="24" cy="24" rx="20" ry="5.5" transform="rotate(-24 24 24)" stroke="#FAFAFB" stroke-width="5.5"/>
        <ellipse cx="24" cy="24" rx="20" ry="5.5" transform="rotate(-24 24 24)" stroke="#16181D" stroke-width="2.2"/>
      </svg><span>Orbit</span></button>
  <div class="links"><button data-go="problem">Problem</button><button data-go="how">How it works</button><button data-go="result">Result</button></div>
  <button id="navtry">Try the demo</button>
</nav>
<section id="intro">
  <div id="stage" aria-hidden="true">
    <div id="scene">
      <div id="label"><strong></strong><span></span></div>
    </div>
  </div>
  <div id="copy">
    <h1>Who should you talk to first?</h1>
    <p>Orbit ranks your followers by what you can do for each other.</p>
    <div class="chips"><span>Match score</span><span>Value exchange</span><span>Grounded reasons</span><span>First DM</span></div>
    <div class="cta"><button id="start">Try the demo</button><button id="more" data-go="problem">Hear the story ↓</button></div>
  </div>
  <button id="skip">Skip intro</button>
</section>
"""

CSS = """
#intro { position: relative; height: 100vh; height: 100dvh; min-height: 420px; overflow: hidden;
  background: radial-gradient(60% 55% at 18% 8%, rgba(184,205,232,.55), transparent 70%), radial-gradient(45% 40% at 88% 4%, rgba(214,224,240,.5), transparent 70%), #FAFAFB;
  color: #16181D; font-family: var(--st-font); transition: opacity .35s; }
#intro.leaving { opacity: 0; }
#stage { position: absolute; inset: 0; overflow: hidden; cursor: grab; touch-action: pan-y; user-select: none; }
#stage.dragging { cursor: grabbing; }
#scene { position: absolute; left: 50%; top: 50%; width: 0; height: 0; transform-style: preserve-3d; }
.card { position: absolute; width: calc(150px * var(--u)); height: calc(188px * var(--u));
  left: calc(-75px * var(--u)); top: calc(-94px * var(--u)); border-radius: calc(22px * var(--u));
  overflow: hidden; background: #E8E8ED center / cover; will-change: transform, opacity;
  box-shadow: 0 calc(18px * var(--u)) calc(40px * var(--u)) rgba(30,40,60,.18), 0 0 0 1px rgba(20,30,50,.06); }
.card::after { content: ""; position: absolute; inset: 0; border-radius: inherit;
  background: linear-gradient(transparent 48%, rgba(0,0,0,.72)); box-shadow: inset 0 0 0 1px rgba(255,255,255,.1); }
.card div { position: absolute; z-index: 1; color: #FFF; left: calc(14px * var(--u)); right: calc(8px * var(--u));
  bottom: calc(13px * var(--u)); line-height: 1.25; white-space: nowrap; }
.card b, .card span { display: block; overflow: hidden; text-overflow: ellipsis; }
.card b { font-size: calc(15px * var(--u)); font-weight: 650; }
.card span { font-size: calc(13.5px * var(--u)); color: rgba(255,255,255,.72); }
#label { position: absolute; width: 600px; left: -300px; top: calc(-70px * var(--u)); text-align: center; }
#label strong { display: block; font-family: Newsreader, 'Iowan Old Style', Georgia, serif; font-size: calc(112px * var(--u)); line-height: 1; font-weight: 400;
  letter-spacing: -.03em; font-variant-numeric: tabular-nums; }
#label span { display: block; margin-top: calc(10px * var(--u)); font-size: max(15px, calc(19px * var(--u))); color: #6B7280; }
#copy { position: absolute; left: 0; right: 0; top: calc(64px + 30px * var(--u)); padding: 0 20px; text-align: center;
  pointer-events: none; opacity: 0; visibility: hidden; transform: translateY(14px);
  transition: opacity .8s, transform .8s cubic-bezier(.2,.7,.2,1), visibility 0s .8s; }
#copy.on { opacity: 1; visibility: visible; transform: none; transition-delay: 0s; }
#copy::before { content: ""; position: absolute; z-index: -1; left: 50%; top: calc(-150px * var(--u));
  width: calc(420px * var(--u)); height: calc(420px * var(--u)); transform: translateX(-50%);
  background: radial-gradient(closest-side, rgba(250,250,251,.95), rgba(250,250,251,0)); }
h1 { margin: 0; font-family: Newsreader, 'Iowan Old Style', Georgia, serif; font-size: max(32px, calc(64px * var(--u))); font-weight: 400; line-height: 1.02;
  letter-spacing: -.025em; text-wrap: balance; }
p { margin: calc(10px * var(--u)) 0 calc(18px * var(--u)); font-size: max(15px, calc(18px * var(--u))); color: #6B7280; }
.chips { display: flex; flex-wrap: wrap; justify-content: center; gap: 8px; margin: 0 auto calc(20px * var(--u)); max-width: 640px; }
.chips span { display: inline-flex; align-items: center; gap: 6px; padding: 7px 14px; border-radius: 999px; font-size: 14px;
  color: #374151; background: rgba(255,255,255,.7); box-shadow: 0 0 0 1px rgba(20,30,50,.1), 0 2px 6px rgba(30,40,60,.05); }
.chips span::before { content: ""; width: 6px; height: 6px; border-radius: 50%; background: #5B8DEF; }
button { font: inherit; cursor: pointer; border: 0; }
#start { pointer-events: auto; min-height: 44px; padding: 0 26px; border-radius: 999px; background: #16181D; color: #FFF;
  font-size: 16px; font-weight: 600; box-shadow: 0 6px 16px rgba(22,24,29,.18); }
#start:hover { background: #2E323B; }
.cta { display: flex; justify-content: center; flex-wrap: wrap; gap: 10px; }
#more { pointer-events: auto; min-height: 44px; padding: 0 22px; border-radius: 999px; background: rgba(255,255,255,.85); color: #16181D;
  font-size: 16px; font-weight: 500; box-shadow: 0 0 0 1px rgba(20,30,50,.12); }
#more:hover { background: #FFF; }
#nav { position: fixed; z-index: 1000; top: 0; left: 0; right: 0; height: 64px; padding: 0 max(20px, calc(50vw - 590px));
  display: flex; align-items: center; justify-content: space-between; gap: 16px; font-family: var(--st-font); color: #16181D;
  background: rgba(250,250,251,.72); backdrop-filter: saturate(1.6) blur(14px); -webkit-backdrop-filter: saturate(1.6) blur(14px);
  box-shadow: 0 1px 0 rgba(20,30,50,.07); }
#nav .logo { display: flex; align-items: center; gap: 9px; background: none; padding: 0; font-size: 21px; font-weight: 600; letter-spacing: -.02em; color: inherit; }
#nav .logo svg { width: 30px; }
#nav .links { display: flex; gap: 4px; }
#nav .links button { background: none; padding: 8px 14px; border-radius: 999px; font-size: 15.5px; color: #374151; }
#nav .links button:hover { background: rgba(20,30,50,.06); color: #16181D; }
#navtry { min-height: 40px; padding: 0 20px; border-radius: 999px; background: #16181D; color: #FFF; font-size: 15px; font-weight: 600; }
#navtry:hover { background: #2E323B; }
@media (max-width: 720px) { #nav .links { display: none; } }
#skip { position: absolute; right: 20px; bottom: 16px; min-height: 40px; padding: 0 14px; border-radius: 999px;
  background: rgba(255,255,255,.8); color: #6B7280; box-shadow: 0 0 0 1px rgba(20,30,50,.1); font-size: 14px; }
#skip:hover { color: #16181D; }
#skip[hidden] { display: none; }
button:focus-visible { outline: 2px solid #5B8DEF; outline-offset: 3px; }
"""

JS = """
const TAU = Math.PI * 2;
const CLIMB = 3.1, OVERHEAD = 4.3, END = 6.0;   // seconds: spiral ends, top view, ring settled
const SECONDS_PER_TURN = 60;

const clamp = (v) => Math.max(0, Math.min(1, v));
const lerp = (a, b, t) => a + (b - a) * t;
const ease = (t) => { t = clamp(t); return t < 0.5 ? 4 * t ** 3 : 1 - (-2 * t + 2) ** 3 / 2; };

export default function ({ data, parentElement, setTriggerValue }) {
  const $ = (id) => parentElement.querySelector('#' + id);
  const intro = $('intro'), stage = $('stage'), scene = $('scene'), label = $('label');
  const [number, caption] = label.children;
  const people = data.people, count = people.length;

  // The spiral needs more cards than there are people, so each appears twice. The copies fade into the ring.
  scene.querySelectorAll('.card').forEach((c) => c.remove());
  const cards = [...people, ...people].map((p) => {
    const card = document.createElement('div'), text = document.createElement('div');
    card.className = 'card';
    card.style.backgroundImage = `url("${p.image}")`;
    for (const [tag, value] of [['b', p.name], ['span', p.location]]) {
      const n = document.createElement(tag);
      n.textContent = value;
      text.append(n);
    }
    card.append(text);
    scene.append(card);
    return card;
  });

  let u = 1, width = 0, spin = 0;
  const still = matchMedia('(prefers-reduced-motion: reduce)').matches;
  let time = still ? END : 0;

  const draw = () => {
    const over = ease((time - CLIMB + 0.5) / (OVERHEAD - CLIMB + 0.5));
    const settle = ease((time - OVERHEAD + 0.1) / (END - OVERHEAD - 0.1));
    const climb = clamp(time / (CLIMB + 0.4));

    const helixR = Math.min(330 * u, width * 0.5), ringR = (count * 186 * u) / TAU;
    const perTurn = Math.max(6, Math.round((TAU * helixR) / (186 * u)));
    const rise = (300 * u) / perTurn;
    const radius = lerp(helixR, ringR, settle);
    const pitch = lerp(lerp(-9, -89, over), -11, settle) * (Math.PI / 180);
    const drift = lerp(lerp(620, -330, climb) * u, 0, over);
    // One full turn in total, so the first person ends up at the front.
    const turn = spin - lerp(time * 0.75, TAU, settle);
    const y0 = lerp(0, 90 * u, settle), z0 = lerp(0, -0.6 * ringR, settle);

    scene.style.transform = `translate3d(0, ${y0}px, ${z0}px) rotateX(${pitch}rad)`;

    const sin = Math.sin(pitch), cos = Math.cos(pitch);
    const depth = Math.abs(sin) * cards.length * rise * 0.5 * (1 - settle) + Math.abs(cos) * radius;
    cards.forEach((card, i) => {
      const a = turn + lerp(i / perTurn, i / count, settle) * TAU;
      const y = ((i - cards.length / 2) * rise + drift) * (1 - settle);
      const near = clamp(((y * sin + Math.cos(a) * radius * cos) / depth + 1) / 2);
      let alpha = 0.1 + 0.9 * near ** 1.7;
      if (i >= count) alpha *= 1 - clamp(settle * 1.4);
      card.style.transform = `rotateY(${a}rad) translate3d(0, ${y}px, ${radius}px)`;
      card.style.opacity = alpha.toFixed(3);
      card.style.visibility = alpha < 0.01 ? 'hidden' : 'visible';
      const blur = over > 0.1 ? 0 : near < 0.2 ? 3 : near < 0.4 ? 1.5 : 0;
      if (card.blur !== blur) { card.blur = blur; card.style.filter = blur ? `blur(${blur}px)` : ''; }
    });

    // The number sits on the spiral's axis, so cards pass in front of it. It always faces the viewer.
    const top = over > 0.5;
    number.textContent = top ? count * 3 : Math.max(1, Math.round(count * clamp(time / (CLIMB - 0.9))));
    caption.textContent = top ? 'recent posts' : 'followers';
    label.style.transform = `rotateX(${-pitch}rad)`;
    label.style.opacity = clamp(time * 2) * clamp(Math.abs(over - 0.5) * 5 - 0.6) * (1 - clamp(settle * 5));

    $('copy').classList.toggle('on', settle > 0.8);
    $('skip').hidden = settle > 0.6;
  };

  const resize = () => {
    width = stage.clientWidth;
    u = Math.max(0.52, Math.min(stage.clientHeight / 800, width / 560, 1.6));
    intro.style.setProperty('--u', u);
    stage.style.perspective = 1100 * u + 'px';
    draw();
  };
  const observer = new ResizeObserver(resize);
  observer.observe(stage);
  resize();

  const cruise = still ? 0 : -TAU / SECONDS_PER_TURN;
  let frame, last, hover = false, drag = null, speed = 0;
  const tick = (now) => {
    const dt = Math.min((now - (last ?? now)) / 1000, 0.1);
    last = now;
    if (time < END) time = Math.min(END, time + dt);
    if (drag === null) {
      speed += ((time < OVERHEAD ? 0 : hover ? cruise * 0.15 : cruise) - speed) * Math.min(dt * 1.8, 1);
      spin += speed * dt;
      draw();
    }
    frame = requestAnimationFrame(tick);
  };
  // Start once the pictures are in, so the spiral never opens with empty cards.
  let alive = true;
  const loaded = Promise.all(people.map((p) => {
    const img = new Image();
    img.src = p.image;
    return img.decode().catch(() => {});
  }));
  Promise.race([loaded, new Promise((r) => setTimeout(r, 1500))]).then(() => {
    if (alive) frame = requestAnimationFrame(tick);
  });

  $('skip').onclick = () => { time = END; draw(); $('start').focus({ preventScroll: true }); };
  const begin = () => {
    intro.classList.add('leaving');
    setTimeout(() => setTriggerValue('start', true), 300);
  };
  $('start').onclick = $('navtry').onclick = begin;
  // Nav links jump to the story sections, which Streamlit renders below this component.
  parentElement.querySelectorAll('[data-go]').forEach((b) => {
    b.onclick = () => {
      const target = b.dataset.go === 'top' ? intro : document.getElementById(b.dataset.go);
      target?.scrollIntoView({ behavior: still ? 'auto' : 'smooth', block: 'start' });
    };
  });
  stage.onpointerenter = (e) => { hover = e.pointerType === 'mouse'; };
  stage.onpointerleave = () => { hover = false; };
  stage.onpointerdown = (e) => {
    if (time < END) return;
    drag = { x: e.clientX, t: e.timeStamp };
    speed = 0;
    stage.setPointerCapture(e.pointerId);
    stage.classList.add('dragging');
  };
  stage.onpointermove = (e) => {
    if (drag === null) return;
    const step = (e.clientX - drag.x) / (750 * u);
    speed = Math.max(-4, Math.min(4, step / Math.max((e.timeStamp - drag.t) / 1000, 0.008)));
    spin += step;
    drag = { x: e.clientX, t: e.timeStamp };
    draw();
  };
  stage.onpointerup = stage.onpointercancel = () => { drag = null; stage.classList.remove('dragging'); };

  return () => { alive = false; cancelAnimationFrame(frame); observer.disconnect(); };
}
"""

orbit_intro = st.components.v2.component("orbit_intro", html=HTML, css=CSS, js=JS)
