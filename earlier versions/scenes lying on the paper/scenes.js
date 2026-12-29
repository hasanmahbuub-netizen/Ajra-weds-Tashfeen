// What happens on the open pages. Every scene is drawn, in page units, on one canvas that lies on the paper (diary.open): the small print of the page
// grows into a plate across both pages, plays, and shrinks back into the print, which keeps the last picture.
//   const s = new Scene('gallery', '3R', diary(), { sound, onend });  await s.ready;  s.start();  await s.leave();
import { PRINTS } from './diary/book.js';
const calm = matchMedia('(prefers-reduced-motion: reduce)').matches, clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v)), mix = (a, b, t) => a + (b - a) * t, soft = (t) => { t = clamp(t); return t * t * (3 - 2 * t); }, out = (t) => 1 - Math.pow(1 - clamp(t), 3);
const U = 200, INK = '#26273a', PAPER = '#fbf8f1', CUT = new Set([5, 6, 105]);   // these three only as they are cut for the diary
const file = (n) => typeof n === 'string' ? n : `${CUT.has(n) ? 'diary' : 'photos'}/${String(n).padStart(3, '0')}.jpg`;
const picture = (n) => new Promise((r, x) => { const i = new Image(); i.onload = () => i.decode().catch(() => {}).then(() => r(i)); i.onerror = () => x(new Error(file(n))); i.src = file(n); });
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
/** Real prints that fall onto the picture and can be pushed around. */
class Prints {
  constructor(list) { this.L = list.map((o, i) => ({ ...o, i })); this.held = null; }
  draw(c, t, r) { for (const o of this.L) { if (t < o.t) continue; const k = calm ? 1 : out((t - o.t) / .55), [w, h] = size(o.s), W = o.w, H = W * h / w, b = .075; c.save(); c.globalAlpha = clamp(k * 1.6); c.translate(r[0] + o.x * r[2], r[1] + o.y * r[3]); c.rotate((o.r + (1 - k) * 9) * Math.PI / 180); c.scale(1.5 - .5 * k, 1.5 - .5 * k); c.shadowColor = 'rgba(30,10,0,.5)'; c.shadowBlur = 34 * (2 - k); c.shadowOffsetY = 10 * (2 - k); c.fillStyle = PAPER; c.fillRect(-W / 2 - b, -H / 2 - b, W + 2 * b, H + 2 * b); c.shadowColor = 'transparent'; c.drawImage(o.s, -W / 2, -H / 2, W, H);
    if (o.develop) { const d = 1 - soft((t - o.t - .25) / 1.7); if (d > 0) { c.globalAlpha = d * .94; c.fillStyle = '#2c211d'; c.fillRect(-W / 2, -H / 2, W, H); } } c.restore(); o.box = [r[0] + o.x * r[2], r[1] + o.y * r[3], W / 2, H / 2]; } }
  input(kind, x, y, r, t) { if (kind === 'down') { this.held = [...this.L].reverse().find((o) => t >= o.t && o.box && Math.abs(x - o.box[0]) < o.box[2] && Math.abs(y - o.box[1]) < o.box[3]) || null; if (this.held) { this.L.splice(this.L.indexOf(this.held), 1); this.L.push(this.held); this.from = [x, y]; } } else if (kind === 'move' && this.held) { this.held.x = clamp(this.held.x + (x - this.from[0]) / r[2]); this.held.y = clamp(this.held.y + (y - this.from[1]) / r[3]); this.from = [x, y]; } else if (kind === 'up') this.held = null; return !!this.held; }
}
const AIR = { campus: 'morning', classroom: 'room', gallery: 'hallway', tea: 'canteen', mirrors: 'none', falgun: 'falgun', boishakh: 'boishakh', rain: 'rain', hall: 'audi', everybody: 'fair', lights: 'evening' };

// Each: async (S) => ({ time, line, draw(c, r, t), input?(kind, x, y, r, t) })    r = the plate, in page units; t = seconds since it lay open
const KIND = {
  async campus(S) { const v = await S.film(S.phone ? 'film/campus-tall.mp4' : 'film/campus.mp4'), end = v.duration; return { v, time: end + 1.4, line: ['Two ways in.', 'The same steps.'], when: end - 4.2, draw(c, r) { const e = v.currentTime; cover(c, v, r, { at: .5, z: 1 + (e > end - 5 ? .05 * soft((e - end + 5) / 5) : 0) }); } }; },
  async classroom(S) {
    const [v, M, ...P] = await Promise.all([S.film('film/classroom.mp4', true), fetch('film/marks.json').then((r) => r.json()), ...[50, 58, 253, 245, 60].map(picture)]), Q = M.classroom, lines = []; let pen = null, R = null; const put = (q) => q.map(([a, b]) => [R[0] + a * R[2], R[1] + b * R[3]]);
    const fitted = P.map((s) => { const k = document.createElement('canvas'); k.width = 640; k.height = 428; const c = k.getContext('2d'); c.fillStyle = '#efece4'; c.fillRect(0, 0, 640, 428); cover(c, s, [0, 0, 640, 428], { up: .4 }); return k; });
    return { v, time: 13, line: ['Write something on the board.'], draw(c, r, t) {
      R = cover(c, v, r, { at: S.phone ? mix(.2, .66, soft((t - 4.5) / 4)) : .5 }); const i = Math.floor(t / 2.6), k = soft((t % 2.6) / .5), q = put(Q.screen); c.save(); poly(c, q); c.clip(); if (i) slant(c, fitted[(i - 1) % 5], q); else { c.fillStyle = '#efece4'; c.globalAlpha = k; poly(c, q); c.fill(); } c.globalAlpha = i ? k : k * .999; slant(c, fitted[i % 5], q); c.restore();
      const b = put(Q.board), w = b[1][0] - b[0][0], h = b[3][1] - b[0][1], n = soft((t - 1.2) / 2.6); c.save(); poly(c, b); c.clip(); c.translate(b[0][0], b[0][1]); c.rotate(Math.atan2(b[1][1] - b[0][1], w)); c.fillStyle = '#24407f'; c.font = `${h * .42}px Hand`; c.textAlign = 'center'; if (!lines.length) { c.beginPath(); c.rect(0, 0, w * n, h * 1.3); c.clip(); c.fillText('Ajra & Tashfeen', w / 2, h * .64); } c.restore();
      c.save(); poly(c, b); c.clip(); c.strokeStyle = '#24407f'; c.lineWidth = .035; c.lineCap = c.lineJoin = 'round'; for (const l of lines) { c.beginPath(); l.forEach(([x, y], i) => { const X = R[0] + x * R[2], Y = R[1] + y * R[3]; i ? c.lineTo(X, Y) : c.moveTo(X, Y); }); c.stroke(); } c.restore(); },
      input(kind, x, y) { if (!R) return; const p = [(x - R[0]) / R[2], (y - R[1]) / R[3]], [a, , e] = Q.board; if (kind === 'down' && p[0] > a[0] - .02 && p[0] < e[0] + .02 && p[1] > a[1] - .03 && p[1] < e[1] + .05) { pen = [p, [p[0] + .001, p[1]]]; lines.push(pen); return true; } if (kind === 'move' && pen) { pen.push(p); return true; } if (kind === 'up') pen = null; } };
  },
  async gallery(S) { const v = await S.film('film/gallery.mp4'); let held = false, z = 0; return { v, time: v.duration + 2.6, line: ['Still talking.'], draw(c, r, t, dt) { z = mix(z, held ? 1 : 0, 1 - Math.exp(-dt * 2.4)); cover(c, v, r, { at: .4, up: .55, z: 1 + .3 * z + .03 * soft(t / 9) }); }, input(k) { held = k !== 'up'; return true; } }; },
  async tea(S) {
    const [bg, ...P] = await Promise.all(['worlds/tea.jpg', 323, 37, 327, 331, 105, 102].map(picture)), T = S.phone ? [[.52, .2, 3.3, -4], [.45, .47, 3.2, 3], [.3, .68, 1.75, -5], [.58, .8, 3.0, 2], [.72, .56, 1.9, 6], [.4, .42, 2.3, -3]] : [[.25, .27, 3.7, -4], [.72, .28, 3.1, 3], [.12, .66, 1.75, -5], [.42, .74, 3.1, 2.5], [.68, .66, 1.95, -3], [.88, .64, 1.95, 5]];
    const pr = new Prints(P.map((s, i) => ({ s, x: T[i][0], y: T[i][1], w: T[i][2], r: T[i][3], t: .7 + i * 1.35 }))); return { time: 12, line: ['One more round.'], draw(c, r, t) { cover(c, bg, r, { z: 1.04 + .04 * soft(t / 12) }); c.fillStyle = `rgba(30,12,4,${.34 * soft(t / 1.2)})`; c.fillRect(...r); pr.draw(c, t, r); }, input: (k, x, y, r, t) => pr.input(k, x, y, r, t) };
  },
  async mirrors(S) {
    const sets = S.phone ? [[7], [11], [372], [6]] : [[7, 6], [11, 372]], P = await Promise.all(sets.map((s) => Promise.all(s.map(picture)))), n = sets[0].length, EACH = n === 1 ? 3.4 : 5.6; let at = -1, fog = [], brush = null;
    const steam = (s, w, h) => { const k = document.createElement('canvas'); k.width = 440; k.height = Math.round(440 * h / w); const tiny = document.createElement('canvas'); tiny.width = 14; tiny.height = Math.round(14 * h / w); cover(tiny.getContext('2d'), s, [0, 0, tiny.width, tiny.height]); const c = k.getContext('2d'); c.imageSmoothingQuality = 'high'; c.drawImage(tiny, 0, 0, k.width, k.height); c.fillStyle = 'rgba(222,229,230,.74)'; c.fillRect(0, 0, k.width, k.height); for (let i = 0; i < 26; i++) { const x = (i * 97) % 440, y = (i * 173) % k.height, l = 20 + (i * 31) % 90; c.fillStyle = 'rgba(255,255,255,.2)'; c.fillRect(x, y, 2, l); c.beginPath(); c.arc(x + 1, y + l, 3.4, 0, 7); c.fill(); } return k; };
    const wipe = (k, x, y) => { const c = k.getContext('2d'), r = 62, g = c.createRadialGradient(x, y, r * .45, x, y, r); g.addColorStop(0, 'rgba(0,0,0,.9)'); g.addColorStop(1, 'rgba(0,0,0,0)'); c.globalCompositeOperation = 'destination-out'; c.fillStyle = g; c.beginPath(); c.arc(x, y, r, 0, 7); c.fill(); };
    const cell = (r, j) => [r[0] + j * r[2] / n, r[1], r[2] / n, r[3]]; let own = 0;
    return { time: EACH * sets.length + .6, line: ['Wipe it with your finger.'], draw(c, r, t, dt) {
      const i = Math.min(sets.length - 1, Math.floor(t / EACH)); if (i !== at) { at = i; own = 0; fog = P[i].map((s, j) => { const q = cell(r, j); return { k: steam(s, q[2], q[3]), u: 0 }; }); }
      const q = t - i * EACH; P[i].forEach((s, j) => { const b = cell(r, j), F = fog[j]; cover(c, s, b, { up: .4 }); const to = calm ? +(q > 1) : clamp((q - .7 - j * 1.9) / 1.7); if (!own || own < performance.now() - 2500) while (F.u < to) { F.u = Math.min(1, F.u + .008); const a = F.u * 6, m = a % 1, y = (Math.floor(a) + m) / 6; wipe(F.k, (Math.floor(a) % 2 ? 1 - m : m) * 400 + 20, y * F.k.height); }
        c.globalAlpha = 1 - soft((q - 3 - j * 1.6) / 1); if (c.globalAlpha > 0) c.drawImage(F.k, ...b); c.globalAlpha = 1; }); if (n > 1) { c.fillStyle = PAPER; c.fillRect(r[0] + r[2] / 2 - .045, r[1], .09, r[3]); } },
      input(kind, x, y, r) { if (kind === 'up') { brush = null; return; } own = performance.now(); const j = clamp(Math.floor((x - r[0]) / r[2] * n), 0, n - 1), b = cell(r, j), k = fog[j]?.k; if (!k) return; const p = [(x - b[0]) / b[2] * 440, (y - b[1]) / b[3] * k.height, j], o = brush && brush[2] === j ? brush : p, d = Math.hypot(p[0] - o[0], p[1] - o[1]); for (let i = 0; i <= d; i += 16) wipe(k, mix(o[0], p[0], d ? i / d : 0), mix(o[1], p[1], d ? i / d : 0)); wipe(k, p[0], p[1]); brush = p; return true; } };
  },
  async falgun(S) {
    const [v, ...P] = await Promise.all([S.film('film/falgun.mp4', true), ...[1, 2, 3, 4].map((i) => picture(`worlds/falgun-${i}.jpg`))]), T = S.phone ? [[.27, .8, -6], [.72, .22, 4], [.7, .8, 5], [.27, .22, -3]] : [[.105, .74, -5], [.895, .25, 4], [.105, .25, 4], [.895, .76, -4]], at = [1.2, 3.3, 5.4, 7.5], w = S.phone ? 1.55 : 1.42; let extra = -9;
    const pr = new Prints(P.map((s, i) => { const [a, b] = size(s); return { s, x: T[i][0], y: T[i][1], w: w * Math.min(1.35, Math.sqrt(a / b / .75)), r: T[i][2], t: at[i] + .25, develop: true }; }));
    return { v, time: 11.5, line: ['Hold still.'], draw(c, r, t) { cover(c, v, r, { at: S.phone ? mix(.2, .86, .5 - .5 * Math.cos(clamp(t / 10) * Math.PI * 2)) : .5, z: 1 + .03 * soft(t / 11) }); pr.draw(c, t, r); const f = Math.max(...at.map((a) => t >= a ? Math.exp(-(t - a) * 7) : 0), t >= extra ? Math.exp(-(t - extra) * 7) : 0); if (f > .01 && !calm) { c.fillStyle = `rgba(255,252,244,${f * .8})`; c.fillRect(...r); } if (at.some((a) => t >= a && t - a < .04)) S.sound?.touch('lift'); }, input(k, x, y, r, t) { const h = pr.input(k, x, y, r, t); if (k === 'down' && !h) { extra = t; const n = at.findIndex((a) => a > t); if (n >= 0) { at[n] = t; pr.L.find((o) => o.i === n).t = t + .25; } } return true; } };
  },
  async boishakh(S) { const v = await S.film('film/boishakh.mp4', true); return { v, time: 8, line: ['Which one first?'], draw(c, r, t) { cover(c, v, r, { at: S.phone ? mix(.2, .66, soft(t / 6)) : .42, up: .5, z: 1.02 + .13 * soft(t / 8) }); } }; },
  async rain(S) { const v = await S.film('film/rain.mp4'); return { v, time: v.duration + .8, line: ['Room for two.'], draw(c, r) { cover(c, v, r); } }; },
  async hall(S) {
    const [a, d, v, M] = await Promise.all([picture('film/audi.jpg'), picture('film/audidark.jpg'), S.film('film/slides.mp4'), fetch('film/marks.json').then((r) => r.json())]), q = M.audi.screen, cx = (q[0][0] + q[1][0]) / 2, cy = (q[0][1] + q[3][1]) / 2; let on = false;
    return { hold: v, time: 2.2 + v.duration + 2.4, line: ['Next slide, please.'], draw(c, r, t) { const n = v.duration, dark = soft((t - .7) / 1.1), near = soft((t - 2) / 2.2) * (1 - soft((t - 2.2 - n + .6) / 1.8)), z = mix(1, S.phone ? 2.3 : 1.95, near), [W, H] = size(a), k = Math.max(r[2] / W, r[3] / H) * z, w = W * k, h = H * k, X = clamp(r[0] + r[2] / 2 - cx * w, r[0] + r[2] - w, r[0]), Y = clamp(r[1] + r[3] / 2 - mix(.5, cy + .03, near) * h, r[1] + r[3] - h, r[1]);
      c.save(); c.beginPath(); c.rect(...r); c.clip(); c.drawImage(a, X, Y, w, h); c.globalAlpha = dark; c.drawImage(d, X, Y, w, h); if (t > 2 && !on) { on = true; S.play(v); } if (t > 2) { c.globalAlpha = soft((t - 2) / .4) * .97; slant(c, v, q.map(([x, y]) => [X + x * w, Y + y * h]), 1); } c.restore(); } };
  },
  async everybody(S) { const v = await S.film(S.phone ? 'film/everybody-tall.mp4' : 'film/everybody.mp4'); return { v, time: v.duration + 1.2, line: ['And everybody else.'], draw(c, r) { cover(c, v, r); } }; },
  async lights(S) {
    const sets = S.phone ? [[3], [83], [364]] : [[35], [83, 364], [369]], P = await Promise.all(sets.map((s) => Promise.all(s.map(picture)))), v = await S.film('film/night.mp4'), EACH = 2.8, start = EACH * 3, N = S.phone ? 8 : 17; let going = false;
    const lamp = document.createElement('canvas'); lamp.width = lamp.height = 128; { const c = lamp.getContext('2d'), g = c.createRadialGradient(64, 64, 4, 64, 64, 64); g.addColorStop(0, 'rgba(255,226,150,1)'); g.addColorStop(.18, 'rgba(255,190,90,.62)'); g.addColorStop(1, 'rgba(255,160,60,0)'); c.fillStyle = g; c.fillRect(0, 0, 128, 128); }
    return { time: start + v.duration + 1, line: ['Look up.'], draw(c, r, t) {
      const i = Math.min(2, Math.floor(t / EACH)), q = t - i * EACH, set = (n, a) => { c.globalAlpha = a; P[n].forEach((s, j, L) => cover(c, s, [r[0] + j * r[2] / L.length, r[1], r[2] / L.length + .005, r[3]], { up: .45, z: 1.02 + .04 * (t - n * EACH) / EACH })); c.globalAlpha = 1; };
      if (t < start + .8) { if (i && q < .7) set(i - 1, 1); set(i, i ? soft(q / .7) : 1); } if (t >= start) { if (!going) { going = true; S.play(v); } c.globalAlpha = soft((t - start) / .8); cover(c, v, r, { at: S.phone ? .3 : .5 }); c.globalAlpha = 1; }
      const lit = (t - .5) / 1.7, dark = 1 - soft(lit); if (dark > 0) { c.fillStyle = `rgba(9,5,12,${dark * .86})`; c.fillRect(...r); } const fade = 1 - soft((t - start + .3) / .8); if (fade <= 0) return;
      c.save(); c.beginPath(); c.rect(...r); c.clip(); c.globalAlpha = fade; const y = (u) => r[1] + .12 + .55 * Math.pow(Math.sin(u * Math.PI * (S.phone ? 2 : 4)), 2); c.beginPath(); for (let k = 0; k <= 80; k++) c.lineTo(r[0] + k / 80 * r[2], y(k / 80)); c.strokeStyle = '#1b1210'; c.lineWidth = .022; c.stroke();
      for (let k = 0; k < N; k++) { const u = (k + .5) / N, x = r[0] + u * r[2], Y = y(u) + .09, on = calm ? 1 : clamp((lit - u) * 9); c.fillStyle = on > .5 ? '#ffe9b4' : '#5a4636'; c.beginPath(); c.ellipse(x, Y, .055, .075, 0, 0, 7); c.fill(); if (on > 0) { c.globalAlpha = on * fade; c.globalCompositeOperation = 'lighter'; c.drawImage(lamp, x - .42, Y - .42, .84, .84); c.globalCompositeOperation = 'source-over'; c.globalAlpha = fade; } } c.restore(); } };
  },
};

export class Scene {
  constructor(name, key, diary, { sound, onend } = {}) {
    Object.assign(this, { name, key, diary, sound, onend, phone: diary.phone, films: [], t: 0, clock: 0, last: -99, over: false }); const p = PRINTS[key][0]; this.w = this.phone ? 5 : 10; this.print = { x: p[1] + (this.phone ? 0 : 5), y: p[2], w: p[3], r: -p[4] * -1 };
    this.canvas = document.createElement('canvas'); this.canvas.width = this.w * U; this.canvas.height = 7 * U; this.c = this.canvas.getContext('2d'); this.c.scale(U, U); this.ready = (async () => { const [k, i] = await Promise.all([KIND[name](this), picture(`diary/w-${name}.jpg`), document.fonts.load('40px Hand')]); this.k = k; this.first = i; if (this.gone) this.free(); return this; })();
  }
  async film(src, loop) { const v = await film(src, loop); this.films.push(v); return v; }
  play(v) { v.play().catch(() => {}); }
  start() { this.sound?.place(AIR[this.name]); this.diary.open(this.canvas, { paint: (dt, k) => this.paint(dt, k), input: (kind, x, y) => this.input(kind, x, y) }); }
  input(kind, x, y) { this.last = this.clock; const r = this.plate; if (kind === 'down' && (x < r[0] || y < r[1] || x > r[0] + r[2] || y > r[1] + r[3])) return this.onend?.(0); this.k.input?.(kind, x, y, r, this.t); }
  get plate() { return this.phone ? [.25, .28, 4.5, 5.95] : [.53, .28, 8.94, 5.95]; }
  paint(dt, k) {
    const { c, k: s } = this, e = soft(k), F = this.plate, p = this.print, b = mix(.12, .07, e), pw = p.w - .24, ph = pw / 1.6, w = mix(pw, F[2], e), h = mix(ph, F[3], e), x = mix(p.x, F[0] + F[2] / 2, e), y = mix(p.y, F[1] + F[3] / 2, e); this.clock += dt;
    if (k === 1 && !this.leaving) { if (!this.going) { this.going = true; if (s.v) this.play(s.v); } this.t += this.held ? 0 : dt; }
    c.clearRect(0, 0, this.w, 7); c.save(); c.translate(x, y); c.rotate(p.r * (1 - e) * Math.PI / 180); c.save(); c.shadowColor = 'rgba(40,15,0,.45)'; c.shadowBlur = 26; c.shadowOffsetY = 7; c.fillStyle = PAPER; c.fillRect(-w / 2 - b, -h / 2 - b, w + 2 * b, h + 2 * b); c.restore(); c.translate(-x, -y); const r = [x - w / 2, y - h / 2, w, h]; s.draw(c, r, this.t, dt);
    if (!this.going && k < .6) { c.globalAlpha = 1 - soft(k / .6); cover(c, this.first, r); c.globalAlpha = 1; } c.restore();
    if (this.going && s.line) { const from = s.when ?? .5, a = this.leaving ? soft(k * 2 - 1) : 1; c.save(); c.globalAlpha = a; c.fillStyle = INK; c.font = `${this.phone ? .4 : .46}px Hand`; c.textAlign = 'center'; const L = this.phone ? [[s.line.join('  '), 2.5]] : s.line.length > 1 ? [[s.line[0], 2.75], [s.line[1], 7.3]] : [[s.line[0], 7.3]], q = (this.t - from) / 1.1;   // never across the fold
      L.forEach(([text, x], i) => { const w = c.measureText(text).width; c.save(); c.beginPath(); c.rect(x - w / 2 - .1, 6.25, (w + .2) * clamp(q - i * 1.1), .75); c.clip(); c.fillText(text, x, 6.74); c.restore(); }); c.restore(); }
    if (!this.over && !this.leaving && this.t > s.time && this.clock - this.last > 5) { this.over = true; this.onend?.(1); }
  }
  async leave() {
    if (this.leaving) return; this.leaving = true; const o = document.createElement('canvas'); o.width = 1000; o.height = 625; const c = o.getContext('2d'); c.scale(250, 250); this.sound?.place('room'); let last = null;
    if (this.going) { this.k.draw(c, [0, 0, 4, 2.5], this.t, 0); last = await createImageBitmap(o, { imageOrientation: 'flipY' }).catch(() => null); } await this.diary.shut(); if (last) this.diary.keep(this.key, last); this.free();
  }
  free() { this.gone = true; for (const v of this.films) { v.pause(); v.removeAttribute('src'); v.load(); } this.films = []; }
}
