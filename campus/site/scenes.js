// The worlds behind the prints. One falls into the small print of a page until it fills the screen, and stays there until one scrolls back (or the back button, Escape, pinching out).
//   const s = new Scene('gallery', '3R', diary(), { sound, onleave });  await s.ready;  s.start();  await s.leave();
// Everything is drawn in units: the screen is 10 wide (5 on a phone).
import { PRINTS } from './diary/book.js'; import { letters } from './lettering.js'; import { WORDS } from './words.js';
const calm = matchMedia('(prefers-reduced-motion: reduce)').matches, clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v)), mix = (a, b, t) => a + (b - a) * t, soft = (t) => { t = clamp(t); return t * t * (3 - 2 * t); }, out = (t) => 1 - Math.pow(1 - clamp(t), 3);
const U = 200, INK = '#26273a', PAPER = '#fbf8f1', CUT = new Set([5, 6, 105]);   // these three only as they are cut for the diary
const file = (n) => typeof n === 'string' ? n : `${CUT.has(n) ? 'diary' : 'photos'}/${String(n).padStart(3, '0')}.jpg`;
const picture = (n) => new Promise((r, x) => { const i = new Image(); i.onload = () => createImageBitmap(i).then(r, () => r(i)); i.onerror = () => x(new Error(file(n))); i.src = file(n); });
const film = (src, loop = false) => new Promise((r, x) => { const v = document.createElement('video'); Object.assign(v, { muted: true, playsInline: true, preload: 'auto', loop, src }); v.setAttribute('playsinline', ''); v.onloadeddata = () => r(v); v.onerror = () => x(new Error(src)); v.load(); });
const size = (s) => [s.videoWidth || s.naturalWidth || s.width, s.videoHeight || s.naturalHeight || s.height];
/** Fills a rectangle with a picture, never stretched. x, y: which part stays in view; z: closer. Gives back where the whole picture lies. */
function cover(c, s, [x, y, w, h], { at = .5, up = .5, z = 1 } = {}) { const [a, b] = size(s), k = Math.max(w / a, h / b) * z, W = a * k, H = b * k, R = [x + (w - W) * at, y + (h - H) * up, W, H]; c.save(); c.beginPath(); c.rect(x, y, w, h); c.clip(); c.drawImage(s, ...R); c.restore(); return R; }
/** A picture on a slanted sheet: corners tl tr br bl. */
function slant(c, s, q, n = 10) {
  const [w, h] = size(s), P = (u, v) => [0, 1].map((i) => mix(mix(q[0][i], q[1][i], u), mix(q[3][i], q[2][i], u), v));
  for (let i = 0; i < n; i++) { const a = P(i / n, 0), b = P((i + 1) / n, 0), d = P(i / n, 1), sw = w / n; c.save(); c.transform((b[0] - a[0]) / sw, (b[1] - a[1]) / sw, (d[0] - a[0]) / h, (d[1] - a[1]) / h, a[0], a[1]); c.drawImage(s, i * sw, 0, sw, h, 0, 0, sw + (i < n - 1 ? sw * .04 : 0), h); c.restore(); }
}
const poly = (c, q) => { c.beginPath(); q.forEach((p, i) => i ? c.lineTo(...p) : c.moveTo(...p)); c.closePath(); };
/** One glide through a world that is drawn live, in a small page of its own (worlds/): when one leaves, the page goes and with it everything it held. It lies under the canvas and is seen as soon as one is inside. */
async function glide(S, page) {
  const F = S.frame = document.createElement('iframe'); F.className = 'live'; F.tabIndex = -1; F.setAttribute('aria-hidden', 'true'); F.src = 'worlds/' + page; document.body.append(F); const t0 = performance.now();
  while (!F.contentWindow?.ready) { if (S.gone) throw new Error('left before it was there'); if (performance.now() - t0 > 40000) throw new Error(page + ' took too long'); await wait(40); }
  const film = F.contentWindow.film, end = film.END; let from = null, yaw = 0, pitch = 0;
  return { time: end + 6, may: (t) => film.may(t), draw(c, r, t, dt) {
    film.tend(t, S.inside ? 3 : 2); const e = calm || !dt ? 1 : 1 - Math.exp(-dt * 9); film.look.yaw += (yaw - film.look.yaw) * e; film.look.pitch += (pitch - film.look.pitch) * e; if (film.may(t)) film.draw(calm ? Math.max(t, end) : t);
    const live = S.inside && !S.copy; F.style.visibility = live ? 'visible' : 'hidden'; if (!live) cover(c, film.canvas, r); },
    turn(x, y) { const k = film.fov() / innerHeight * Math.PI / 180; yaw += x * k; pitch = clamp(pitch + y * k, -1, 1); },
    input(kind, x, y) { if (kind === 'down') from = [x, y]; else if (kind === 'move' && from) { this.turn((x - from[0]) * S.px, (y - from[1]) * S.px); from = [x, y]; } else if (kind === 'up') from = null; return true; } };
}
const wait = (ms) => new Promise((r) => setTimeout(r, ms));

// Each: async (S) => ({ time, draw(c, r, t), input?(kind, x, y, r, t), may?(t) })    r = the plate, in page units; t = seconds since it lay open. What is written across it: words.js
const KIND = {
  campus: (S) => glide(S, 'campus.html'), classroom: (S) => glide(S, 'place.html?w=classroom'), tea: (S) => glide(S, 'place.html?w=canteen'), hall: (S) => glide(S, 'place.html?w=hall'), expo: (S) => glide(S, 'expo.html'),
  gallery: (S) => glide(S, 'place.html?w=gallery'), falgun: (S) => glide(S, 'place.html?w=falgun'), boishakh: (S) => glide(S, 'place.html?w=boishakh'), lights: (S) => glide(S, 'place.html?w=lights'),
  async mirrors(S) {
    const sets = S.phone ? [[7], [11], [372], [6]] : [[7, 6], [11, 372]], P = await Promise.all(sets.map((s) => Promise.all(s.map(picture)))), n = sets[0].length, EACH = n === 1 ? 3.4 : 5.6; let at = -1, fog = [], brush = null;
    const steam = (s, w, h) => { const k = document.createElement('canvas'); k.width = 440; k.height = Math.round(440 * h / w); const tiny = document.createElement('canvas'); tiny.width = 14; tiny.height = Math.round(14 * h / w); cover(tiny.getContext('2d'), s, [0, 0, tiny.width, tiny.height]); const c = k.getContext('2d'); c.imageSmoothingQuality = 'high'; c.drawImage(tiny, 0, 0, k.width, k.height); c.fillStyle = 'rgba(222,229,230,.74)'; c.fillRect(0, 0, k.width, k.height); for (let i = 0; i < 26; i++) { const x = (i * 97) % 440, y = (i * 173) % k.height, l = 20 + (i * 31) % 90; c.fillStyle = 'rgba(255,255,255,.2)'; c.fillRect(x, y, 2, l); c.beginPath(); c.arc(x + 1, y + l, 3.4, 0, 7); c.fill(); } return k; };
    const wipe = (k, x, y) => { const c = k.getContext('2d'), r = 62, g = c.createRadialGradient(x, y, r * .45, x, y, r); g.addColorStop(0, 'rgba(0,0,0,.9)'); g.addColorStop(1, 'rgba(0,0,0,0)'); c.globalCompositeOperation = 'destination-out'; c.fillStyle = g; c.beginPath(); c.arc(x, y, r, 0, 7); c.fill(); };
    const cell = (r, j) => [r[0] + j * r[2] / n, r[1], r[2] / n, r[3]]; let own = 0;
    return { time: EACH * sets.length + .6, draw(c, r, t, dt) {
      const i = Math.min(sets.length - 1, Math.floor(t / EACH)); if (i !== at) { at = i; own = 0; fog = P[i].map((s, j) => { const q = cell(r, j); return { k: steam(s, q[2], q[3]), u: 0 }; }); }
      const q = t - i * EACH; P[i].forEach((s, j) => { const b = cell(r, j), F = fog[j]; cover(c, s, b, { up: .4, at: S.phone ? { 7: .86, 11: .5, 372: .5, 6: .16 }[sets[i][j]] : .5 }); const to = calm ? +(q > 1) : clamp((q - .7 - j * 1.9) / 1.7); if (!own || own < performance.now() - 2500) while (F.u < to) { F.u = Math.min(1, F.u + .005); const N = Math.max(6, Math.round(F.k.height / 88)), a = F.u * N, m = a % 1, y = (Math.floor(a) + m) / N; wipe(F.k, (Math.floor(a) % 2 ? 1 - m : m) * 400 + 20, y * F.k.height); }
        c.globalAlpha = 1 - soft((q - 3 - j * 1.6) / 1); if (c.globalAlpha > 0) c.drawImage(F.k, ...b); c.globalAlpha = 1; }); if (n > 1) { c.fillStyle = PAPER; c.fillRect(r[0] + r[2] / 2 - .045, r[1], .09, r[3]); } },
      input(kind, x, y, r) { if (kind === 'up') { brush = null; return; } own = performance.now(); const j = clamp(Math.floor((x - r[0]) / r[2] * n), 0, n - 1), b = cell(r, j), k = fog[j]?.k; if (!k) return; const p = [(x - b[0]) / b[2] * 440, (y - b[1]) / b[3] * k.height, j], o = brush && brush[2] === j ? brush : p, d = Math.hypot(p[0] - o[0], p[1] - o[1]); for (let i = 0; i <= d; i += 16) wipe(k, mix(o[0], p[0], d ? i / d : 0), mix(o[1], p[1], d ? i / d : 0)); wipe(k, p[0], p[1]); brush = p; return true; } };
  },
  async rain(S) { const v = await S.film('film/rain.mp4', true); return { v, time: 14, draw(c, r, t) { S.see(c, v, r, { at: S.phone ? mix(.3, .66, .5 - .5 * Math.cos(t / 7 * Math.PI)) : .5 }); } }; },   // upright: from her, along the thread, to him
  async everybody(S) { const v = await S.film(S.phone ? 'film/everybody-tall.mp4' : 'film/everybody.mp4'); return { v, time: v.duration + 1.2, draw(c, r) { cover(c, v, r); } }; },
};

export class Scene {
  constructor(name, key, diary, { sound, onleave } = {}) {
    Object.assign(this, { name, key, diary, sound, onleave, phone: diary.phone, films: [], t: 0, k: 0, back: 0, lx: 0, ly: 0, gx: 0, gy: 0, off: new AbortController() }); this.w = this.phone ? 5 : 10;
    const root = this.root = document.createElement('div'); root.id = 'world'; root.setAttribute('role', 'dialog'); root.setAttribute('aria-modal', 'true'); root.setAttribute('aria-label', PRINTS[key][0][6]); this.canvas = document.createElement('canvas'); this.canvas.tabIndex = -1; root.append(this.canvas); this.c = this.canvas.getContext('2d');
    this.ready = (async () => { const [s, i] = await Promise.all([KIND[name](this), picture(`diary/w-${name}.jpg`), document.fonts.load('40px Hand')]); this.scene = s; this.first = i; if (this.gone) this.free(); return this; })();
  }
  async film(src, loop) { const v = await film(src, loop); this.films.push(v); return v; }
  play(v) { v.play().catch(() => {}); }
  /** cover(), as somebody who stands there sees it: the hand or the mouse looks round a little. */
  see(c, s, r, { at = .5, up = .5, z = 1 } = {}) { return cover(c, s, r, { at: clamp(at + this.lx), up: clamp(up + this.ly), z: z * 1.05 }); }
  size() { const W = innerWidth, H = innerHeight, d = Math.min(devicePixelRatio || 1, 2200 / Math.max(W, H)); this.canvas.width = Math.round(W * d); this.canvas.height = Math.round(H * d); this.u = this.canvas.width / this.w; this.h = this.w * H / W; this.px = W / this.w; }
  start() { document.body.append(this.root); this.diary.away = true; this.sound?.scene(this.name); this.size(); this.hands(); this.canvas.focus({ preventScroll: true }); this.then = performance.now(); this.raf = requestAnimationFrame((t) => this.tick(t)); }
  tick(t) {
    const dt = clamp((t - this.then) / 1000, .001, .05); this.then = t; const to = this.rising ? 0 : 1; if (this.k !== to) { this.k = calm ? to : clamp(this.k + (to ? dt : -dt) / (to ? 1.5 : 1.15)); this.diary.dive(this.at, this.key); if (this.k === 1 && !this.going) { this.going = true; this.root.classList.add('there'); if (this.scene.v) this.play(this.scene.v); } if (this.k === 0 && this.rising) return this.out(); }
    else if (this.pulled) { this.back = mix(this.back, 0, 1 - Math.exp(-dt * (t - this.pulledAt > 700 ? 5 : 0))); if (this.back < .004) { this.back = 0; this.pulled = false; } this.diary.dive(this.at, this.key); }
    if (this.going && !this.leaving && this.diary.phone !== this.phone) this.onleave?.();   // the screen was turned
    this.inside = this.going && !this.leaving && this.at === 1; if (this.going && !this.leaving && !this.held && (!this.scene.may || this.scene.may(this.t + dt))) this.t += dt; const e = 1 - Math.exp(-dt * 5); this.lx = mix(this.lx, this.gx, e); this.ly = mix(this.ly, this.gy, e); this.paint(dt); this.raf = requestAnimationFrame((q) => this.tick(q));
  }
  /** how deep: 1 is inside; scrolling back pulls one out */
  get at() { const k = this.k; return clamp((k < .5 ? 4 * k * k * k : 1 - Math.pow(2 - 2 * k, 3) / 2) - this.back); }
  paint(dt) {
    const { c, scene: s } = this, k = this.at, W = this.w, F = [0, 0, W, this.h]; c.setTransform(this.u, 0, 0, this.u, 0, 0); c.clearRect(0, 0, W, this.h); let r = F;
    if (k < 1) { const o = this.diary.hole(this.key), p = this.px, g = soft((k - .55) / .45), R = [o.x / p, o.y / p, o.w / p, o.h / p]; r = R.map((v, i) => mix(v, F[i], g)); c.globalAlpha = 1; this.canvas.style.opacity = calm ? 1 : soft(k / .22); c.translate(r[0] + r[2] / 2, r[1] + r[3] / 2); c.rotate(o.r * (1 - g)); c.translate(-r[0] - r[2] / 2, -r[1] - r[3] / 2); } else this.canvas.style.opacity = 1;
    c.save(); s.draw(c, r, this.t, dt); c.restore(); if (!this.going && k < .8) { c.globalAlpha = 1 - soft((k - .35) / .45); cover(c, this.first, r); c.globalAlpha = 1; }
    if (this.going) { c.setTransform(this.u, 0, 0, this.u, 0, 0); letters(c, WORDS[this.name], this.t, { W, H: this.h, u: this.u, phone: this.phone, fade: this.leaving || this.back ? clamp(k * 5 - 4) : 1 }); }
    if (this.t > s.time) { if (s.again) { this.t = s.again(); } else this.root.classList.add('seen'); this.done = true; }
  }
  hands() {
    const on = (k, f, o = {}) => this.root.addEventListener(k, f, { signal: this.off.signal, ...o }), at = (e) => [e.clientX / this.px, e.clientY / this.px], F = () => [0, 0, this.w, this.h], T = new Map(); let took = false, from = null, wide = 0;
    on('pointerdown', (e) => { if (e.button) return; T.set(e.pointerId, [e.clientX, e.clientY]); this.root.setPointerCapture(e.pointerId); if (T.size === 2) { const [a, b] = [...T.values()]; wide = Math.hypot(a[0] - b[0], a[1] - b[1]); this.scene.input?.('up', ...at(e), F(), this.t); took = false; return; } from = [e.clientX, e.clientY, this.gx, this.gy, performance.now()]; took = !!this.scene.input?.('down', ...at(e), F(), this.t); });
    on('pointermove', (e) => { if (!T.has(e.pointerId)) { if (e.pointerType === 'mouse') { this.gx = (e.clientX / innerWidth - .5) * .5; this.gy = (e.clientY / innerHeight - .5) * .4; } return; } T.set(e.pointerId, [e.clientX, e.clientY]);
      if (T.size === 2) { const [a, b] = [...T.values()], d = Math.hypot(a[0] - b[0], a[1] - b[1]); if (Math.abs(wide - d) > 24) this.pull(Math.abs(wide - d), true); return; } this.scene.input?.('move', ...at(e), F(), this.t); if (!took && from) { this.gx = clamp(from[2] - (e.clientX - from[0]) / innerWidth * .9, -.6, .6); this.gy = clamp(from[3] - (e.clientY - from[1]) / innerHeight * .5, -.4, .4); } });
    const up = (e) => { if (!T.delete(e.pointerId)) return; this.scene.input?.('up', ...at(e), F(), this.t); if (from && (!took || this.scene.turn || this.t > 11) && e.pointerType === 'touch' && e.type === 'pointerup' && performance.now() - from[4] < 900) { const dx = Math.abs(e.clientX - from[0]), dy = Math.abs(e.clientY - from[1]); if (dy > 60 && dy > dx * 1.2) this.onleave?.(); } from = null; }; on('pointerup', up); on('pointercancel', up);
    // any scroll goes back, whichever way the fingers or the wheel go; only what still rolls on from before one was inside does not count
    let rolled = performance.now(); on('wheel', (e) => { e.preventDefault(); const n = performance.now(), quiet = n - rolled > 180, d = Math.max(Math.abs(e.deltaX), Math.abs(e.deltaY) * (e.ctrlKey ? 6 : 1)) * (e.deltaMode ? 30 : 1); rolled = this.wheeled = n; if (!this.going) return; if (quiet) this.free_ = true; if (this.free_) this.pull(d); }, { passive: false });
    addEventListener('resize', () => this.size(), { signal: this.off.signal }); addEventListener('keydown', (e) => { if (e.metaKey || e.ctrlKey || e.altKey) return; if (e.key === 'Escape' || e.key === 'Backspace' || (this.going && !e.repeat && /^(Enter| |PageUp|PageDown)$/.test(e.key) && !e.target.closest?.('button'))) { e.preventDefault(); this.onleave?.(); } else if (/^Arrow/.test(e.key) && this.scene.turn) { e.preventDefault(); const q = innerWidth * .14; this.scene.turn({ ArrowLeft: q, ArrowRight: -q }[e.key] ?? 0, { ArrowUp: q * .5, ArrowDown: -q * .5 }[e.key] ?? 0); } else if (/^Arrow(Left|Right)$/.test(e.key)) { e.preventDefault(); this.gx = clamp(this.gx + (e.key === 'ArrowRight' ? .15 : -.15), -.6, .6); } }, { signal: this.off.signal });
  }
  /** Draws one back out of the picture; a hundred pixels, and one is back at the diary. Less springs in again. */
  pull(d, all) { if (!this.going || this.leaving) return; this.pulled = true; this.pulledAt = performance.now(); this.back = clamp(all ? d / 420 : this.back + d / 420, 0, 1); if (this.back > .24) this.onleave?.(); }
  async leave() {
    if (this.leaving) return this.leaving; let end; const still = new AbortController(); if (performance.now() - (this.wheeled ?? -1e9) < 250) this.diary.rolled = performance.now(); addEventListener('wheel', (e) => { this.diary.rolled = e.timeStamp; }, { signal: still.signal, capture: true, passive: true }); this.leaving = new Promise((r) => { end = r; }); this.off.abort(); this.root.classList.remove('there'); this.sound?.scene('desk'); for (const v of this.films) v.pause();
    if (this.going) { const o = document.createElement('canvas'); o.width = 1000; o.height = 625; const c = o.getContext('2d'), g = [this.lx, this.ly]; c.scale(250, 250); this.copy = true; this.scene.draw(c, [0, 0, 4, 2.5], this.t, 0); [this.lx, this.ly] = g; this.copy = false; const last = await createImageBitmap(o, { imageOrientation: 'flipY' }).catch(() => null); if (last) this.diary.keep(this.key, last); }
    if (this.back) { const a = this.at; let lo = 0, hi = 1; this.back = 0; for (let i = 0; i < 24; i++) { this.k = (lo + hi) / 2; this.at < a ? lo = this.k : hi = this.k; } }   // goes on from where the scrolling had come to
    await new Promise((r) => { this.out = r; this.rising = true; }); cancelAnimationFrame(this.raf); this.diary.dive(0); this.root.remove(); this.diary.away = false; this.free(); still.abort(); end();
  }
  free() { this.gone = true; this.frame?.remove(); this.frame = null; for (const v of this.films) { v.pause(); v.removeAttribute('src'); v.load(); } this.films = []; }
}
