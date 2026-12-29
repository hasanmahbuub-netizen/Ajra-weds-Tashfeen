// One film, driven by the scroll. Frames are H.264 in groups of G pictures; any group can be decoded on its own.
import { Sound } from './sound.js';
import { Memories, PLACES } from './memories.js';
const $ = q => document.querySelector(q), root = document.documentElement, tall = innerWidth < innerHeight, ask = u => fetch(u).then(r => r.ok ? r.json() : null).catch(() => null);
const up = tall && await ask('film/t/film.json'), dir = up ? 'film/t' : 'film/hd';          // upright screens have a film of their own
const PX = 13, FPS = 24, REST = [[3, 62], [1262, 1310]];                 // pixels of scroll per frame; where the film keeps breathing on its own
const cv = $('#c'), g = cv.getContext('2d', { alpha: false }), track = $('#track'), sound = new Sound(), mem = new Memories($('#mem'));
const calm = matchMedia('(prefers-reduced-motion:reduce)').matches;
const M = up || await ask('film/hd/film.json');                  // { w, h, n, step, G, codec, seg:[{f, sizes}], still:[…] }
const N = M.n, W = M.w, H = M.h, last = (N - 1) * M.step + 1, TAIL = 1500; // after the last frame the cloth is drawn aside
// the scroll runs through the film, and stops the film wherever there are pictures to look through
const Y = f => (f - 1) * PX + PLACES.reduce((s, p) => s + (p.f < f ? p.len : 0), 0);
const F = y => { for (const p of PLACES) { const a = (p.f - 1) * PX; if (y <= a) break; if (y < a + p.len) return { f: p.f, p, u: (y - a) / mem.step }; y -= p.len; } return { f: Math.min(last, 1 + y / PX), p: null, u: 0 }; };
let END = 0;
const size = () => { mem.size(); END = Y(last); const d = Math.min(devicePixelRatio, 1.5), k = Math.min(1, (tall ? 1280 : 1600) * 1.15 / (Math.max(innerWidth, innerHeight) * d)); cv.width = innerWidth * d * k; cv.height = innerHeight * d * k; track.style.height = END + TAIL + innerHeight + 'px'; dirty = 1; };
let dirty = 1;
// ---------- small stills, for the first moment, slow lines, and browsers that cannot decode the film
const stills = []; let sk = M.stillStep;
const bin = async (u, sizes, each) => { const r = await fetch(u); if (!r.ok) throw Error(u); const t = await r.json(), b = (Uint8Array.fromBase64 ? Uint8Array.fromBase64(t) : Uint8Array.from(atob(t), c => c.charCodeAt(0))).buffer; let o = 0; sizes.forEach((s, i) => { each(i, new Uint8Array(b, o, s)); o += s; }); };
const picture = b => createImageBitmap(new Blob([b], { type: 'image/jpeg' }));
// ---------- the film
const chunks = Array(N), cache = new Map(), asked = new Set(); let dec = null;
const canDecode = 'VideoDecoder' in window && (await VideoDecoder.isConfigSupported({ codec: M.codec, codedWidth: W, codedHeight: H }).catch(() => 0)).supported;
const start = () => { dec = new VideoDecoder({ output: async f => { const i = Math.round(f.timestamp / 1e4); try { const b = await createImageBitmap(f); f.close(); if (asked.has(i / M.G | 0)) { cache.get(i)?.close(); cache.set(i, b); dirty = 1; } else b.close(); } catch { f.close(); } }, error: () => { asked.clear(); dec = null; } }); dec.configure({ codec: M.codec, codedWidth: W, codedHeight: H, optimizeForLatency: true }); };
const group = k => { const a = k * M.G, b = Math.min(N, a + M.G); if (k < 0 || a >= N || asked.has(k)) return; for (let i = a; i < b; i++) if (!chunks[i]) return; if (!dec || dec.state === 'closed') start(); asked.add(k); for (let i = a; i < b; i++) dec.decode(new EncodedVideoChunk({ type: i === a ? 'key' : 'delta', timestamp: i * 1e4, data: chunks[i] })); if (dec.decodeQueueSize < 40) dec.flush().catch(() => {}); };
const keep = (i, v) => { const k = i / M.G | 0, s = v < 0 ? -1 : 1, want = [k, k + s, k + 2 * s, k - s]; for (const q of [...asked]) if (!want.includes(q)) { asked.delete(q); for (let j = q * M.G; j < (q + 1) * M.G; j++) { cache.get(j)?.close(); cache.delete(j); } } group(k); group(k + s); if (dec && dec.decodeQueueSize < M.G * 2) group(k + 2 * s); };
let loaded = 0;
const load = async () => {
  await bin(dir + '/stills.json', M.still, async (i, b) => { stills[i] = await picture(b.slice()); dirty = 1; });
  if (!canDecode) { root.classList.add('plain'); return; }
  for (let s = 0, f = 0; s < M.seg.length; f += M.seg[s++].length) { const f0 = f; for (let tries = 0; ; tries++) try { await bin(`${dir}/${s}.json`, M.seg[s], (i, b) => { chunks[f0 + i] = b; }); break; } catch (e) { if (tries > 4) return; await new Promise(r => setTimeout(r, 800 * 2 ** tries)); } loaded = s + 1; dirty = 1; }
};
// ---------- drawing
let mx = 0, my = 0, px = 0, py = 0;
addEventListener('pointermove', e => { if (e.pointerType === 'mouse') { mx = e.clientX / innerWidth - .5; my = e.clientY / innerHeight - .5; } }, { passive: true });
const tiny = document.createElement('canvas'); tiny.width = 40; tiny.height = 24; const tg = tiny.getContext('2d'), mid = document.createElement('canvas'); mid.width = 200; mid.height = 120; const mg = mid.getContext('2d'); mg.imageSmoothingQuality = 'high'; mg.filter = 'blur(3px)';
const paint = (b, a) => {
  if (innerWidth < innerHeight * .8 && b.width > b.height) {   // a wide film on an upright screen: most of the picture, its own colours spread above and below
    const s = cv.width / (b.width * .72), w = b.width * s, h = b.height * s; tg.drawImage(b, b.width * .14, 0, b.width * .72, b.height, 0, 0, 40, 24); mg.drawImage(tiny, 0, 0, 200, 120); g.globalAlpha = a; g.imageSmoothingQuality = 'high'; g.drawImage(mid, 0, 0, cv.width, cv.height);
    g.globalAlpha = a * .45; g.fillStyle = '#17101a'; g.fillRect(0, 0, cv.width, cv.height); g.globalAlpha = a * (1 - soft); if (soft < 1) g.drawImage(b, (cv.width - w) / 2, (cv.height - h) / 2, w, h); return;
  } const z = 1.025, s = Math.max(cv.width / b.width, cv.height / b.height) * z, w = b.width * s, h = b.height * s; g.globalAlpha = a; g.drawImage(b, (cv.width - w) / 2 - px * w * .02, (cv.height - h) / 2 - py * h * .018, w, h);
  if (soft) { tg.drawImage(b, 0, 0, 40, 24); mg.drawImage(tiny, 0, 0, 200, 120); g.imageSmoothingQuality = 'high'; g.globalAlpha = a * soft * .94; g.drawImage(mid, (cv.width - w) / 2 - px * w * .02, (cv.height - h) / 2 - py * h * .018, w, h); g.globalAlpha = a * soft * .6; g.fillStyle = '#17101a'; g.fillRect(0, 0, cv.width, cv.height); } };
let shown = -1, soft = 0;
const draw = x => {
  const i = Math.max(0, Math.min(N - 1, (x - 1) / M.step)), a = i | 0, f = i - a;
  if (cache.has(a)) { paint(cache.get(a), 1); if (f > .04 && cache.has(a + 1)) paint(cache.get(a + 1), f); shown = a; return; }
  const q = (x - 1) / sk, k = Math.min(stills.length - 1, q | 0);
  if (shown >= 0 && Math.abs(shown - a) < 6 && canDecode) return;                    // a frame is on its way: hold rather than flash
  if (stills[k]) { paint(stills[k], 1); if (stills[k + 1] && q - k > .02) paint(stills[k + 1], q - k); shown = -1; }
};
// ---------- time
let pos = 1, vel = 0, idle = 0, playing = false, t0 = performance.now(), lastY = -1, still = 0;
const press = (b, v) => { b.setAttribute('aria-pressed', v); };
const play = v => { playing = v; press($('#play'), v); $('#play').setAttribute('aria-label', v ? 'Pause' : 'Play'); acc = scrollY; if (v && scrollY > END + TAIL - 8) { scrollTo(0, 0); acc = 0; pos = 1; } };
let acc = 0;
const tick = now => {
  const dt = Math.min(.05, (now - t0) / 1e3); t0 = now;
  if (playing) { acc += dt * (acc > END ? PX * FPS * 1.3 : F(acc).p ? mem.step / 3 : PX * FPS); scrollTo(0, acc); if (acc >= END + TAIL) play(false); }
  const y = scrollY; still = y === lastY ? still + dt : 0; if (y !== lastY && y > 8) root.classList.add('moved'); lastY = y;
  const here = F(y); let to = here.f; mem.near(pos); const r = !calm && REST.find(r => to >= r[0] - 3 && to <= r[1]);
  if (r && still > .25) { idle += dt; const m = (r[0] + r[1]) / 2, A = (r[1] - r[0]) / 2, base = Math.asin(Math.max(-1, Math.min(1, (to - m) / A))); to = m + A * Math.sin(base + idle * .55); } else idle = 0;
  const want = (to - pos) * (playing ? 14 : 5.2), cap = 84; vel += (Math.max(-cap, Math.min(cap, want)) - vel) * Math.min(1, dt * 11); if (Math.abs(to - pos) > 260) { pos = to - Math.sign(to - pos) * 40; }
  const was = pos; pos += vel * dt; if (Math.abs(to - pos) < .02 && Math.abs(vel) < .1) { pos = to; vel = 0; }
  px += (mx - px) * dt * 3; py += (my - py) * dt * 3;
  if (canDecode) keep((pos - 1) / M.step | 0, vel);
  const sf = mem.show(here.p && Math.abs(pos - here.p.f) < 14 ? here.p : null, here.u, dt, still > .3 && !playing); if (sf !== soft) { soft = sf; dirty = 1; }
  if (dirty || pos !== was || Math.abs(mx - px) > .002) { draw(pos); dirty = 0; }
  const e = Math.max(0, Math.min(1, (y - END) / (TAIL * .62))), w = e * e * (3 - 2 * e);
  if (w !== tick.w) { tick.w = w; $('#photo').classList.toggle('on', w > 0); const d = 114 * w, k = 9 * Math.sin(w * Math.PI);
    cv.style.clipPath = w ? `polygon(${[0, .1, .2, .3, .4, .5, .6, .7, .8, .9, 1].map(v => `${d + k * Math.sin(v * 7 + w * 5) - 6 * w}% ${v * 100}%`)},114% 100%,114% 0)` : ''; cv.style.transform = w ? `translateX(${w * 16}%)` : ''; cv.style.visibility = w >= 1 ? 'hidden' : ''; }
  const end = y > END + TAIL * .82; if (end !== tick.e) { tick.e = end; $('#note').classList.toggle('on', end); $('#again').hidden = !end; }
  sound.at(pos); requestAnimationFrame(tick);
};
for (const e of ['wheel', 'touchstart', 'keydown']) addEventListener(e, k => { if (playing && !(k.target.closest && k.target.closest('nav'))) play(false); }, { passive: true });
$('#play').onclick = () => play(!playing); $('#again').onclick = () => { scrollTo(0, 0); pos = 1; vel = 0; };
const turn = s => { const h = F(scrollY); if (!h.p) return false; const a = Y(h.p.f), i = Math.round(h.u) + s; play(false); scrollTo({ top: a + Math.max(-.02, Math.min(h.p.n + 1.02, i)) * mem.step, behavior: calm ? 'auto' : 'smooth' }); return true; };
addEventListener('keydown', e => { const s = { ArrowRight: 1, ArrowLeft: -1 }[e.key]; if (s && turn(s)) e.preventDefault(); });
let dn = null; const stage = $('#stage');
stage.addEventListener('pointerdown', e => { dn = e.target.closest('nav') ? null : [e.clientX, e.clientY]; });
stage.addEventListener('pointerup', e => { if (!dn) return; const dx = e.clientX - dn[0], dy = e.clientY - dn[1]; dn = null; if (Math.abs(dx) > 36 && Math.abs(dx) > Math.abs(dy) * 1.4) turn(dx < 0 ? 1 : -1); else if (Math.hypot(dx, dy) < 8 && e.pointerType === 'mouse') turn(e.clientX < innerWidth * .4 ? -1 : 1); });
$('#sound').onclick = () => press($('#sound'), sound.toggle());
$('#photo img').src = 'photo.jpg';
let ow = innerWidth; addEventListener('resize', () => { if (innerWidth !== ow || !tall) { ow = innerWidth; const k = F(scrollY); size(); scrollTo(0, k.p ? (k.p.f - 1) * PX + PLACES.reduce((s, p) => s + (p.f < k.f ? p.len : 0), 0) + k.u * mem.step : Y(k.f)); } });
history.scrollRestoration = 'manual'; size();
if (location.hash === '#test') window.film = { go: (x, u = 0) => { scrollTo(0, Y(x) + u * mem.step); pos = x; }, get: () => ({ pos, shown, cache: cache.size, canDecode, loaded, stills: stills.length }), last, PX };
load().then(() => { dirty = 1; }); requestAnimationFrame(tick);
