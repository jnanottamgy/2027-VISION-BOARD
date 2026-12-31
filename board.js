/* The board: race clock, objects you can pick up and throw, and the disciplined / crazy switch. */
{
const $ = s => document.querySelector(s), $$ = s => [...document.querySelectorAll(s)];
const calmMotion = matchMedia('(prefers-reduced-motion: reduce)');
const rnd = (a, b) => a + Math.random() * (b - a);

/* ---------- race clock: counts down to the gun, then up from it ---------- */
const START = new Date(2027, 0, 1), END = new Date(2028, 0, 1);
const dayNo = d => Math.round((Date.UTC(d.getFullYear(), d.getMonth(), d.getDate()) - Date.UTC(2027, 0, 1)) / 864e5) + 1;
const SEG = {
  a: 'M8 0H52L42 11H18Z', b: 'M54 2L43 13V45L49.5 50.5L54 47Z', c: 'M54 102L43 91V59L49.5 53.5L54 57Z', d: 'M18 93H42L52 104H8Z',
  e: 'M6 102L17 91V59L10.5 53.5L6 57Z', f: 'M6 2L17 13V45L10.5 50.5L6 47Z', g: 'M17 46.5H43L49 52L43 57.5H17L11 52Z' };
const LIT = ['abcdef', 'bc', 'abged', 'abgcd', 'fgbc', 'afgcd', 'afgedc', 'abc', 'abcdefg', 'abcdfg'];
const GROUPS = [['days', 3], ['hrs', 2], ['min', 2], ['sec', 2]];
$('#led').innerHTML = GROUPS.map(([label, n]) => `<div><svg viewBox="0 0 ${n * 74 - 14} 104">${
  Array.from({ length: n }, (_, i) => `<g transform="translate(${i * 74})">${Object.entries(SEG).map(([k, d]) => `<path data-k="${k}" class="off" d="${d}"/>`).join('')}</g>`).join('')
}</svg><span>${label}</span></div>`).join('');
const digits = $$('#led g'); let shown = '', marked = -1;

function tick() {
  const now = new Date(), before = now < START, after = now >= END;
  const t = Math.floor(Math.abs((after ? END : now) - START) / 1000);
  const str = [[Math.floor(t / 86400), 3], [Math.floor(t / 3600) % 24, 2], [Math.floor(t / 60) % 60, 2], [t % 60, 2]].map(([v, n]) => String(v).padStart(n, '0')).join('');
  digits.forEach((g, i) => { if (str[i] !== shown[i]) for (const p of g.children) p.setAttribute('class', LIT[str[i]].includes(p.dataset.k) ? 'on' : 'off'); });
  shown = str;
  const d = dayNo(now);
  $('#cap').textContent = before ? 'Counting down to the gun.' : after ? 'Finished. All 365 days.' : d === 365 ? 'Day 365 of 365. Last one.' : `Day ${d} of 365. ${365 - d} to go.`;
  const m = before || after ? -1 : now.getMonth();
  if (m !== marked) {
    $$('#months .now').forEach(b => b.remove()); marked = m;
    if (m >= 0) { const b = document.createElement('b'); b.className = 'now'; b.textContent = 'Now'; $('#months').children[m].append(b); }
  }
  setTimeout(tick, 1000 - Date.now() % 1000 + 5);
}
tick();

/* ---------- objects ---------- */
const board = $('#board');
const HEAVY = { dumbbells: .72, scale: .8, laptop: .85, books: .8, bib: .8, clock: .85, vinyl: .9, midi: .9 };
const things = $$('.it').map((el, i) => ({
  el, i, name: el.dataset.s, shadow: el.querySelector('.s'), mass: HEAVY[el.dataset.s] || 1,
  x: 0, y: 0, z: 0, r: 0, vx: 0, vy: 0, vz: 0, vr: 0, held: null, seen: false, spin: 0, home: null }));
const byEl = new Map(things.map(t => [t.el, t]));
const watch = new IntersectionObserver(es => es.forEach(e => { byEl.get(e.target).seen = e.isIntersecting; e.target.classList.toggle('near', e.isIntersecting); }), { rootMargin: '160px 0px' });
things.forEach(t => watch.observe(t.el));

let crazy = false, floating = false, running = false, last = 0;
const wild = () => crazy && !calmMotion.matches; // with reduced motion, crazy is a mess that holds still
const G = 3600;

function measure() {
  const b = board.getBoundingClientRect(), hero = $('.hero').getBoundingClientRect(), k = hero.width / (hero.width > 1000 ? 1440 : hero.width >= 600 ? 720 : 390);
  things.forEach(t => {
    let x = t.el.offsetLeft, y = t.el.offsetTop, p = t.el.offsetParent;
    while (p && p !== board && p !== document.body) { x += p.offsetLeft; y += p.offsetTop; p = p.offsetParent; }
    t.home = { x, y, w: t.el.offsetWidth, h: t.el.offsetHeight };
  });
  lane.l = hero.left - b.left + 20 * k; lane.r = hero.right - b.left - 20 * k;
}
const lane = { l: 0, r: 0 };

function paint(t) {
  const rest = !t.x && !t.y && !t.z && !t.r;
  t.el.style.transform = rest ? '' : `translate3d(${t.x.toFixed(1)}px,${(t.y - t.z * .12).toFixed(1)}px,0) rotate(${t.r.toFixed(2)}deg) scale(${(1 + t.z / 900).toFixed(4)})`;
  // the shadow slides away along the sun as the object lifts, whatever way the object is turned
  if (rest) { t.shadow.style.transform = ''; t.shadow.style.opacity = ''; return; }
  const a = -t.r * Math.PI / 180, dx = t.z * .72, dy = t.z * .82;
  t.shadow.style.transform = `translate(${(dx * Math.cos(a) - dy * Math.sin(a)).toFixed(1)}px,${(dx * Math.sin(a) + dy * Math.cos(a)).toFixed(1)}px)`;
  t.shadow.style.opacity = Math.max(.42, 1 - t.z / 260).toFixed(2);
}

function step(t, dt) {
  if (t.held) {
    const h = t.held, nx = t.x + (h.tx - t.x) * Math.min(1, dt * 26), ny = t.y + (h.ty - t.y) * Math.min(1, dt * 26);
    t.vx = (nx - t.x) / dt; t.vy = (ny - t.y) / dt; t.x = nx; t.y = ny; t.vz = 0;
    t.z += (54 - t.z) * Math.min(1, dt * 14); t.r += (Math.max(-16, Math.min(16, t.vx * .014)) + h.r0 - t.r) * Math.min(1, dt * 9); return true;
  }
  if (wild()) {
    if (floating) { // breakdown: gravity lets go
      t.z += ((70 + 34 * Math.sin(last / 700 + t.i * 1.7)) - t.z) * Math.min(1, dt * 1.8); t.vz = 0;
      t.vx += (Math.sin(last / 900 + t.i * 2.1) * 46 - t.vx - t.x * .25) * dt; t.vy += (Math.cos(last / 1100 + t.i * 1.3) * 46 - t.vy - t.y * .25) * dt; t.vr += ((t.i % 2 ? 26 : -26) - t.vr) * dt;
      t.x += t.vx * dt; t.y += t.vy * dt; t.r += t.vr * dt;
    } else if (t.z > 0 || t.vz > 0) {
      t.vz -= G * dt; t.z += t.vz * dt; t.x += t.vx * dt; t.y += t.vy * dt; t.r += t.vr * dt;
      if (t.z <= 0) { t.z = 0; t.vz = t.vz < -520 ? -t.vz * .26 : 0; t.vx *= .4; t.vy *= .4; t.vr *= .35; }
    } else { const f = Math.exp(-dt * 7); t.vx *= f; t.vy *= f; t.vr *= f; t.x += t.vx * dt; t.y += t.vy * dt; t.r += t.vr * dt; }
    if (t.spin) t.r += t.spin * dt;
    const L = t.home.x + t.x, R = L + t.home.w;
    if (L < lane.l && t.vx < 0) { t.vx = Math.abs(t.vx) * .7 + 40; } else if (R > lane.r && t.vx > 0) { t.vx = -Math.abs(t.vx) * .7 - 40; }
    return true;
  }
  if (crazy) { t.z = t.vz = 0; return false; }
  // disciplined: straight back to its mark
  t.r = ((t.r + 180) % 360 + 360) % 360 - 180;
  const K = 210, C = 21;
  t.vx += (-K * t.x - C * t.vx) * dt; t.vy += (-K * t.y - C * t.vy) * dt; t.vr += (-K * t.r - C * t.vr) * dt;
  t.x += t.vx * dt; t.y += t.vy * dt; t.r += t.vr * dt;
  if (t.z > 0 || t.vz > 0) { t.vz -= G * .8 * dt; t.z += t.vz * dt; if (t.z <= 0) { t.z = 0; t.vz = t.vz < -300 ? -t.vz * .22 : 0; } }
  if (Math.abs(t.x) + Math.abs(t.y) + Math.abs(t.r) + t.z < .35 && Math.abs(t.vx) + Math.abs(t.vy) + Math.abs(t.vr) < 6) { t.x = t.y = t.z = t.r = t.vx = t.vy = t.vz = t.vr = 0; return false; }
  return true;
}

function frame(now) {
  const dt = Math.min(.034, (now - last) / 1000 || .016); last = now; const loud = wild(); let busy = loud;
  if (loud) Music.pump();
  for (const t of things) {
    if (loud && !t.seen && !t.held) continue;
    if (t.held || loud || t.x || t.y || t.z || t.r || t.vz) { const more = step(t, dt); paint(t); busy = busy || more; }
  }
  if (loud) party(now);
  if (busy) requestAnimationFrame(frame); else running = false;
}
function wake() { if (!running) { running = true; last = performance.now(); requestAnimationFrame(frame); } }

/* ---------- hands ---------- */
let zTop = 10;
things.forEach(t => {
  const el = t.el; let sx = 0, sy = 0, ox = 0, oy = 0, id = null, t0 = 0;
  el.addEventListener('pointerdown', e => {
    if (e.button) return; if (!t.home) measure();
    id = e.pointerId; sx = e.clientX; sy = e.clientY + scrollY; ox = t.x; oy = t.y; t0 = performance.now();
  });
  el.addEventListener('pointermove', e => {
    if (e.pointerId !== id) return; const dx = e.clientX - sx, dy = e.clientY + scrollY - sy;
    if (!t.held && Math.hypot(dx, dy) > 6) { t.held = { tx: ox, ty: oy, r0: crazy ? t.r : 0 }; try { el.setPointerCapture(id); } catch {} el.classList.add('held'); el.style.zIndex = ++zTop; wake(); }
    if (t.held) { t.held.tx = ox + dx; t.held.ty = oy + dy; }
  });
  const drop = e => {
    if (e.pointerId !== id) return; id = null;
    if (t.held) { t.held = null; el.classList.remove('held'); t.vr = rnd(-90, 90) + t.vx * .06; const v = Math.hypot(t.vx, t.vy), m = 2400; if (v > m) { t.vx *= m / v; t.vy *= m / v; } if (crazy) t.vz = Math.min(700, 160 + v * .35); if (!crazy) setTimeout(() => { el.style.zIndex = ''; }, 500); wake(); }
    else if (e.type === 'pointerup' && performance.now() - t0 < 500) { Music.tap(t.name); if (!calmMotion.matches) { t.vz = 430; t.vr = rnd(-60, 60); wake(); } }
  };
  el.addEventListener('pointerup', drop); el.addEventListener('pointercancel', drop);
  el.addEventListener('dragstart', e => e.preventDefault());
});

/* ---------- crazy: lanes turn into strings, the mirror ball lights up, everything lands on the beat ---------- */
const TRACKS = ['#dd4318', '#1a45d6', '#7a35d8', '#c81e63', '#0b7a58'];
const stage = document.createElement('div'); stage.className = 'stage'; stage.setAttribute('aria-hidden', 'true');
stage.innerHTML = '<svg><path/><path/></svg>'; board.prepend(stage);
const glow = document.createElement('div'); glow.className = 'stage glow'; glow.setAttribute('aria-hidden', 'true'); glow.innerHTML = '<canvas></canvas>'; board.append(glow);
const strings = [...stage.querySelectorAll('path')], cv = glow.firstChild, cx = cv.getContext('2d');
const words = $$('h2, .switch button'); let pulse = 0, beatAt = 0, spot = 0, fade = 0;
const COLS = ['#ffffff', '#ffffff', '#ffe14d', '#7fe3ff', '#ff9ac6', '#dcff2e'];

function party(now) {
  const W = board.clientWidth, H = innerHeight, bw = parseFloat(getComputedStyle($('.line')).width) || 10; pulse = Math.exp(-(now - beatAt) / 190);
  const xs = $$('.line').map(l => l.offsetLeft + bw / 2);
  strings.forEach((p, k) => {
    const A = floating ? 10 : 3 + 15 * pulse; let d = '';
    for (let y = -20; y <= H + 20; y += 26) { const q = y / H; d += `${d ? 'L' : 'M'}${(xs[k] + A * Math.sin(q * Math.PI * (3 + k)) * Math.cos(now / 34 + k * 1.4) + A * .5 * Math.sin(q * 9 + now / 210)).toFixed(1)} ${y}`; }
    p.setAttribute('d', d); p.setAttribute('stroke-width', bw);
  });
  if (cv.width !== W || cv.height !== H) { cv.width = W; cv.height = H; }
  fade = Math.min(1, fade + .02); spot += floating ? .0026 : .0058; cx.clearRect(0, 0, W, H);
  const D = Math.max(W * .55, 420), base = Math.max(9, Math.min(17, W / 62));
  for (let row = 0; row < 9; row++) for (let c = 0; c < 11; c++) {
    const th = ((c / 11 + spot * (row % 2 ? 1 : .86) + row * .031) % 1) * 2.7 - 1.35, ph = (row - 4) * .2 + .03 * Math.sin(c * 5 + row), cs = Math.cos(th);
    const x = W / 2 + D * Math.tan(th) * .62, y = H / 2 + D * Math.tan(ph) / Math.max(.32, cs) * .95; if (x < -40 || x > W + 40 || y < -40 || y > H + 40) continue;
    const s = base / Math.max(.45, cs); cx.globalAlpha = fade * (.34 + .3 * pulse) * Math.max(.3, cs); cx.fillStyle = COLS[(row * 7 + c * 3) % COLS.length];
    cx.save(); cx.translate(x, y); cx.rotate(th * .7 + ph); cx.beginPath(); cx.roundRect(-s, -s * .62, s * 2, s * 1.24, s * .3); cx.fill(); cx.restore();
  }
}

function hop(t, power) {
  if (t.held) return; const p = power * t.mass;
  t.vz = rnd(420, 640) * p; t.vx = rnd(-110, 110) * p - t.x * 1.5; t.vy = rnd(-90, 90) * p - t.y * 1.5; t.vr = rnd(-70, 70) * p - (((t.r + 180) % 360 + 360) % 360 - 180) * .9;
}
function shuffle(amount) {
  words.forEach(w => { w.style.transform = amount ? `rotate(${rnd(-amount, amount).toFixed(2)}deg) translate(${rnd(-7, 7).toFixed(1)}px,${rnd(-5, 5).toFixed(1)}px)` : ''; });
}
let paintNo = 0;
Music.onBeat = ({ beat, bar, part }) => {
  if (!wild()) return; beatAt = performance.now(); const wasFloating = floating; floating = part === 'break';
  if (beat === 0) { document.documentElement.style.setProperty('--track', TRACKS[paintNo++ % TRACKS.length]); }
  if (floating) { if (!wasFloating) shuffle(2); return; }
  const drop = wasFloating || (bar === 0 && beat === 0 && paintNo > 1);
  things.forEach(t => {
    if (!t.seen) return;
    if (drop) hop(t, 1.9);
    else if (t.name.startsWith('ticket')) { const n = +t.name.slice(7); setTimeout(() => crazy && !floating && hop(t, .8), (n - 1) * 38); }
    else if ((t.i + beat) % 2 === 0) hop(t, 1);
  });
  if (beat % 2) shuffle(3.2);
};

const calmBtn = $('#calm'), crazyBtn = $('#crazy'), dock = document.createElement('div');
dock.className = 'dock'; dock.hidden = true; dock.innerHTML = '<button id="stop">Back to disciplined</button><button id="mute" aria-pressed="false">Mute</button>'; document.body.append(dock);

function setMode(on) {
  if (on === crazy) return; crazy = on; measure();
  calmBtn.setAttribute('aria-pressed', !on); crazyBtn.setAttribute('aria-pressed', on); dock.hidden = !on;
  document.documentElement.classList.toggle('crazy', on);
  if (on) {
    Music.start(); fade = 0; paintNo = 0;
    if (calmMotion.matches) { // no moving parts: one messy still, with the music
      things.forEach(t => { t.x = rnd(-26, 26); t.y = rnd(-20, 20); t.r = rnd(-16, 16); paint(t); }); shuffle(3); document.documentElement.classList.add('still'); return;
    }
    things.forEach(t => { t.spin = t.name === 'disco' ? 70 : 0; if (t.seen) { t.vz = rnd(900, 1350) * t.mass; t.vx = rnd(-330, 330); t.vy = rnd(-300, 300); t.vr = rnd(-300, 300); } }); shuffle(4); wake();
  } else {
    floating = false; Music.stop(); mute(false); shuffle(0); document.documentElement.classList.remove('still'); document.documentElement.style.removeProperty('--track');
    things.forEach(t => { t.spin = 0; t.held = null; t.el.classList.remove('held'); t.el.style.zIndex = ''; if (!t.seen || calmMotion.matches) { t.x = t.y = t.z = t.r = t.vx = t.vy = t.vz = t.vr = 0; paint(t); } }); wake();
  }
}
calmBtn.onclick = () => setMode(false); crazyBtn.onclick = () => setMode(true); $('#stop').onclick = () => { setMode(false); };
const mute = m => { $('#mute').setAttribute('aria-pressed', m); $('#mute').textContent = m ? 'Unmute' : 'Mute'; Music.mute(m); };
$('#mute').onclick = e => mute(e.target.getAttribute('aria-pressed') !== 'true');
addEventListener('keydown', e => { if (e.key === 'Escape') setMode(false); });
document.addEventListener('visibilitychange', () => { if (document.hidden && crazy) setMode(false); });
addEventListener('resize', measure); addEventListener('load', measure); measure();
}
