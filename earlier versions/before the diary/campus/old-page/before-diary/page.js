// The page: ordinary scrolling, large type, pictures, and the red string that leads through all of it.
// Every place is a still taken in Blender (campus/render/shots.py), with the photographs already hanging in its light (hang.py).
// Only the opening and the last evening are camera moves; they are played with the scroll.
const $ = (s, e = document) => e.querySelector(s), $$ = (s, e = document) => [...e.querySelectorAll(s)], clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), mix = (a, b, t) => a + (b - a) * t, soft = (x) => { x = clamp(x); return x * x * (3 - 2 * x); };
const calm = matchMedia('(prefers-reduced-motion: reduce)').matches, NS = 'http://www.w3.org/2000/svg', body = document.body;
const json = (u) => fetch(u, { cache: 'no-cache' }).then((r) => r.json()), [LIST, STILLS] = await Promise.all([json('photos/list.json'), json('stills/stills.json')]), READY = $$('.scene').map((s) => s.dataset.scene);
const MOVES = Object.fromEntries(await Promise.all(READY.map(async (id) => [id, await json(`frames/${id}/move.json`)])));
for (const e of $$('.place')) if (!STILLS[e.dataset.shot]) e.remove();   // a place that is still being drawn joins by itself once its picture is there
let W = innerWidth, H = innerHeight, tall = W / H < .8;

const file = (n, big) => `photos/${String(n).padStart(3, '0')}${big ? '' : '_s'}.jpg`, shelf = [];

/* ---------- the string ---------- */
/** One piece of the red string: a line through points, of which any length can be shown. */
class Yarn {
  constructor(host, cls = 'string') { this.svg = document.createElementNS(NS, 'svg'); this.svg.setAttribute('class', cls); this.svg.setAttribute('aria-hidden', 'true'); this.p = ['s0', 's1', 's2'].map((c) => { const p = document.createElementNS(NS, 'path'); p.setAttribute('class', c); this.svg.append(p); return p; }); host.append(this.svg); this.thick(tall ? 3.6 : 4.6); }
  thick(w) { this.w = w; this.p.forEach((p, i) => { p.style.strokeWidth = [w * 1.15, w, w * .9][i] + 'px'; }); this.p[2].style.strokeDasharray = `${Math.max(.9, w * .13)} ${w * .62}`; this.p[0].setAttribute('transform', `translate(${w * .5} ${w * .9})`); }
  /** pts: where it goes. raw: already a fine line. */
  way(pts, raw) {
    const P = raw ? pts : smooth(pts), n = P.length, L = this.L = new Float32Array(n), K = this.K = new Float32Array(n);   // K: how far the scroll has to be; it goes on where the string runs back up or sideways
    for (let i = 1; i < n; i++) { const dx = P[i][0] - P[i - 1][0], dy = P[i][1] - P[i - 1][1], d = Math.hypot(dx, dy); L[i] = L[i - 1] + d; K[i] = K[i - 1] + Math.max(0, dy) + d * .3; }
    this.P = P; this.txt = P.map((p) => `${p[0].toFixed(1)} ${p[1].toFixed(1)}`); this.was = null; return this;
  }
  /** Shows the string as far as x (0 to 1) of the way. */
  show(x, even) {
    if (!this.P) return;
    const A = even ? this.L : this.K, n = A.length, to = clamp(x) * A[n - 1]; let a = 0, b = n - 1; while (b - a > 1) { const m = (a + b) >> 1; A[m] <= to ? a = m : b = m; } const t = x >= 1 ? 1 : clamp((to - A[a]) / (A[b] - A[a] || 1)), key = x <= 0 ? -1 : a + Math.round(t * 20) / 20; if (key === this.was) return; this.was = key;
    const p = this.P[a], q = this.P[b], d = x <= 0 ? '' : 'M' + this.txt.slice(0, a + 1).join('L') + `L${mix(p[0], q[0], t).toFixed(1)} ${mix(p[1], q[1], t).toFixed(1)}`; for (const e of this.p) e.setAttribute('d', d);
  }
}
/** A soft line through some points, one step about every seven pixels. */
function smooth(P) {
  const out = [], at = (i) => P[clamp(i, 0, P.length - 1)];
  for (let i = 0; i < P.length - 1; i++) {
    const [a, b, c, d] = [at(i - 1), at(i), at(i + 1), at(i + 2)], D = Math.hypot(c[0] - b[0], c[1] - b[1]), k = (p, q) => Math.max(1, Math.hypot(q[0] - p[0], q[1] - p[1])) ** .5, t1 = k(a, b), t2 = k(b, c), t3 = k(c, d), n = Math.max(2, Math.ceil(D / 7));
    const m = (j) => { const u = b[j] - a[j], v = c[j] - b[j], w = d[j] - c[j]; return [i ? v + t2 * (u / t1 - (c[j] - a[j]) / (t1 + t2)) : v * .6, i < P.length - 2 ? v + t2 * (w / t3 - (d[j] - b[j]) / (t2 + t3)) : v * .6]; }, mx = m(0), my = m(1);
    for (let s = 0; s < n; s++) { const t = s / n, t2_ = t * t, t3_ = t2_ * t, h = [2 * t3_ - 3 * t2_ + 1, t3_ - 2 * t2_ + t, -2 * t3_ + 3 * t2_, t3_ - t2_]; out.push([h[0] * b[0] + h[1] * mx[0] + h[2] * c[0] + h[3] * mx[1], h[0] * b[1] + h[1] * my[0] + h[2] * c[1] + h[3] * my[1]]); }
  }
  out.push(P.at(-1)); return out;
}
const AND = 'M 96 116 C 70 92 44 62 30 40 C 18 20 28 5 47 6 C 66 7 70 26 55 40 C 38 55 9 66 9 90 C 9 112 36 122 57 110 C 76 99 86 80 88 60';   // the string itself writes the "and"
const andPoints = (() => { const p = document.createElementNS(NS, 'path'); p.setAttribute('d', AND); const L = p.getTotalLength(); return Array.from({ length: 91 }, (_, i) => { const q = p.getPointAtLength(L * (1 - i / 90)); return [q.x, q.y]; }); })();
const andAt = (svg, from) => { const r = svg.getBoundingClientRect(), o = from.getBoundingClientRect(); return andPoints.map(([x, y]) => [r.x - o.x + x / 100 * r.width, r.y - o.y + y / 124 * r.height]); };

/* ---------- campus scenes ---------- */
const crew = [0, 1, 2].map(() => new Worker(new URL('./frames.js', import.meta.url))), waiting = new Map(); let ticket = 0;
for (const w of crew) w.onmessage = ({ data }) => { const f = waiting.get(data.id); waiting.delete(data.id); f(data.im); kick(); };
const HOLD = { last: .6 };   // when the camera has arrived; the rest of the way is for what happens there
class Scene {
  constructor(el) {
    this.el = el; this.id = el.dataset.scene; this.move = MOVES[this.id]; el.style.setProperty('--travel', (el.dataset.travel ?? 34) / 100);
    this.stage = $('.stage', el) ?? el.appendChild(Object.assign(document.createElement('div'), { className: 'stage' })); this.win = document.createElement('div'); this.win.className = 'window'; const c = this.c = $('canvas', el) ?? document.createElement('canvas'); if (el.dataset.label) { c.setAttribute('role', 'img'); c.setAttribute('aria-label', el.dataset.label); }
    this.win.append(c); this.stage.prepend(this.win); for (const k of $$(':scope > :not(.stage)', el)) this.stage.append(k); this.g = c.getContext('2d', { alpha: false }); this.got = new Map(); this.asked = new Set(); this.p = null; 
  }
  measure() { const o = this.o; this.o = tall ? 'tall' : 'wide'; this.m = this.move[this.o]; if (o !== this.o) { this.drop(); this.c.width = this.m.w; this.c.height = this.m.h; this.was = null; } this.top = this.el.offsetTop; this.far = this.el.offsetHeight - H; this.k = Math.max(W / this.m.w, H / this.m.h); this.was = null; }
  /** A point of the picture (0 to 1) on the stage, in pixels. */
  px([x, y]) { return [(x - .5) * this.m.w * this.k + W / 2, (y - .5) * this.m.h * this.k + H / 2]; }
  /** Where the string of the scene crosses the height y. */
  foot(end, y = H) { const f = (this.m.foot[end ? 1 : 0] ?? []).map((p) => this.px(p)); for (let i = 1; i < f.length; i++) if ((f[i][1] - y) * (f[i - 1][1] - y) <= 0 && f[i][1] !== f[i - 1][1]) { const x = mix(f[i - 1][0], f[i][0], (y - f[i - 1][1]) / (f[i][1] - f[i - 1][1])); if (x > -W * .6 && x < W * 1.6) return clamp(x, 5, W - 5); } return null; }
  ask(i) { if (i < 0 || i >= this.m.n || this.got.has(i) || this.asked.has(i) || waiting.size > 9) return; this.asked.add(i); const o = this.o; waiting.set(++ticket, (im) => { this.asked.delete(i); if (!im) return; if (o !== this.o || !this.near) return im.close(); this.got.set(i, im); }); crew[ticket % 3].postMessage({ id: ticket, url: new URL(`frames/${this.id}/${o}/${String(i).padStart(3, '0')}.jpg`, location.href).href }); }
  drop() { for (const im of this.got.values()) im.close(); this.got.clear(); }
  /** Keeps what is around picture f ready, and every tenth one, so that a fast scroll always has something close. */
  stock(f, dir) {
    const n = this.m.n, i = Math.round(f), ahead = 14, back = 5; for (let k = 0; k <= ahead; k++) { this.ask(i + k * dir); if (k <= back) this.ask(i - k * dir); } if (waiting.size < 5) for (let k = 0; k < n; k += 10) this.ask(k);
    for (const [k, im] of this.got) { const d = (k - i) * dir; if (k % 10 && (d > ahead + 4 || d < -back - 4)) { im.close(); this.got.delete(k); } }
  }
  best(i) { if (this.got.has(i)) return i; for (let k = 1; k < this.m.n; k++) { if (this.got.has(i - k)) return i - k; if (this.got.has(i + k)) return i + k; } return -1; }
  draw(f) {
    const i = Math.floor(f), t = Math.round((f - i) * 12) / 12, a = this.best(i), b = a === i && t > 0 && this.got.has(i + 1) ? i + 1 : -1; if (a < 0) return; const key = a + (b < 0 ? 0 : t); if (key === this.was) return; this.was = key;
    const g = this.g; g.globalAlpha = 1; g.drawImage(this.got.get(a), 0, 0); if (b >= 0) { g.globalAlpha = t; g.drawImage(this.got.get(b), 0, 0); }
  }
  quad(f) { const Q = this.m.quad; if (!Q) return null; const i = clamp(Math.floor(f), 0, this.m.n - 2), t = f - i; return Q[i].map((p, k) => this.px([mix(p[0], Q[i + 1][k][0], t), mix(p[1], Q[i + 1][k][1], t)])); }
  tick(y, dt) {
    const d = y - this.top, near = d > -H * 1.9 && d < this.far + H * 1.5; if (near !== this.near) { this.near = near; if (near) this.come?.(); if (!near) { this.drop(); this.p = null; this.leave?.(); } } if (!near) return false;
    const full = this.far * (HOLD[this.id] ?? 1), first = this.id === 'open', goal = calm ? (HOLD[this.id] || first ? 1 : .5) : first ? clamp(d / full) : clamp((d + H * .3) / (full + H * .3)), was = this.p ?? goal; let p = this.p = was + (goal - was) * (1 - Math.exp(-dt * 11)); if (Math.abs(goal - p) < .0004) p = this.p = goal;
    const start = first && tall ? .1 : 0, f = mix(start, 1, p) * (this.m.n - 1); this.f = f; this.stock(f, goal < was ? -1 : 1); if (d > -H && d < this.far + H) { this.draw(f); this.dress(d, p, f); } return p !== goal || (this.was === null) || waiting.size > 0;
  }
  dress(d, p, f) {
    this.extra?.(d, p, f);
  }
}
/** Lays a flat thing (w x h) exactly over four corners: tl tr br bl. */
function pin(el, w, h, [[x0, y0], [x1, y1], [x2, y2], [x3, y3]]) {
  const dx1 = x1 - x2, dx2 = x3 - x2, dx3 = x0 - x1 + x2 - x3, dy1 = y1 - y2, dy2 = y3 - y2, dy3 = y0 - y1 + y2 - y3, q = dx1 * dy2 - dx2 * dy1, g = (dx3 * dy2 - dx2 * dy3) / q, k = (dx1 * dy3 - dx3 * dy1) / q;
  el.style.transform = `matrix3d(${[(x1 - x0 + g * x1) / w, (y1 - y0 + g * y1) / w, 0, g / w, (x3 - x0 + k * x3) / h, (y3 - y0 + k * y3) / h, 0, k / h, 0, 0, 1, 0, x0, y0, 0, 1].map((v) => v.toFixed(8)).join()})`;
}

/* ---------- the places ---------- */
/** Gives a still its depth: what is near and what is far slide a little apart while one scrolls; the photographs stay where they are. */
class Deep {
  static free = []; static all = 0;
  static take() { return Deep.free.pop() ?? (Deep.all < 3 ? (Deep.all++, new Deep()) : null); }
  constructor() {
    const c = this.c = document.createElement('canvas'), g = this.g = c.getContext('webgl2', { alpha: false, antialias: false, powerPreference: 'low-power' }); c.className = 'deep'; if (!g) return;
    const sh = (t, s) => { const q = g.createShader(t); g.shaderSource(q, '#version 300 es\nprecision highp float;' + s); g.compileShader(q); return q; }, P = g.createProgram();
    g.attachShader(P, sh(g.VERTEX_SHADER, 'out vec2 u;void main(){vec2 p=vec2(gl_VertexID&1,gl_VertexID>>1)*2.;u=vec2(p.x,1.-p.y);gl_Position=vec4(p*2.-1.,0,1);}')); g.attachShader(P, sh(g.FRAGMENT_SHADER, 'in vec2 u;out vec4 o;uniform sampler2D a,b;uniform vec2 s;void main(){vec2 v=u;for(int i=0;i<4;i++)v=u-s*(texture(b,v).r*2.-1.);o=vec4(texture(a,v).rgb,1);}')); g.linkProgram(P); g.useProgram(P);
    this.s = g.getUniformLocation(P, 's'); g.uniform1i(g.getUniformLocation(P, 'b'), 1); this.t = [0, 1].map((i) => { const t = g.createTexture(); g.activeTexture(g.TEXTURE0 + i); g.bindTexture(g.TEXTURE_2D, t); for (const [k, v] of [[g.TEXTURE_MIN_FILTER, g.LINEAR], [g.TEXTURE_MAG_FILTER, g.LINEAR], [g.TEXTURE_WRAP_S, g.MIRRORED_REPEAT], [g.TEXTURE_WRAP_T, g.MIRRORED_REPEAT]]) g.texParameteri(g.TEXTURE_2D, k, v); return t; });
  }
  fill(a, b) { const g = this.g; this.c.width = a.width; this.c.height = a.height; g.viewport(0, 0, a.width, a.height); [a, b].forEach((im, i) => { g.activeTexture(g.TEXTURE0 + i); g.texImage2D(g.TEXTURE_2D, 0, g.RGB, g.RGB, g.UNSIGNED_BYTE, im); im.close(); }); this.was = null; }
  draw(x, y) { const k = x.toFixed(5) + y.toFixed(5); if (k === this.was) return; this.was = k; const g = this.g; g.uniform2f(this.s, x, y); g.drawArrays(g.TRIANGLES, 0, 3); }
}
const bits = (u) => fetch(u).then((r) => r.blob()).then((b) => createImageBitmap(b));
let mouse = 0, drift = 0;
class Place {
  constructor(el) {
    this.el = el; this.id = el.id; this.shot = el.dataset.shot; this.long = 'long' in el.dataset; this.stays = this.long || 'stay' in el.dataset; this.box = el.appendChild(Object.assign(document.createElement('div'), { className: 'box' })); this.im = this.box.appendChild(Object.assign(new Image(), { className: 'still', decoding: 'async', alt: el.dataset.label ?? '' })); this.yarn = new Yarn(this.box); this.pegs = this.box.appendChild(Object.assign(document.createElement('div'), { className: 'pegs' })); this.keys = [];
    if (this.stays) { const s = this.stage = document.createElement('div'); s.className = 'stage'; el.style.height = `calc(var(--vh) * ${1 + (el.dataset.stay || el.dataset.long) / 100})`; s.append(...el.childNodes); el.append(s); } else el.prepend(this.box);
    if (this.stays) this.stage.prepend(this.box);
  }
  /** Which still, how large, and where the photographs in it are. */
  measure() {
    const name = tall && STILLS[this.shot + '_t'] ? this.shot + '_t' : this.shot, S = this.S = STILLS[name], a = S.w / S.h, el = this.el; if (!this.stays) el.style.height = clamp(W / a, Math.min(H, W * 2.2), H * 1.32) + 'px';
    this.w = W; this.h = this.stays ? H : el.offsetHeight; this.top = el.offsetTop; this.H = el.offsetHeight; this.k = Math.max((this.long ? 1 : this.w) / S.w, this.h / S.h); this.bw = this.long ? S.w * this.k : W; this.box.style.width = this.bw + 'px'; this.pan = Math.max(0, this.bw - W); this.far = this.H - this.h;
    if (name !== this.name) { this.name = name; this.im.loading = this.top > H * 2.5 ? 'lazy' : 'eager'; this.im.srcset = `stills/${name}_s.jpg ${S.w / 2}w, stills/${name}.jpg ${S.w}w`; this.loose(); for (const k of this.keys) { shelf.splice(shelf.indexOf(k), 1); k.b.remove(); } this.keys = S.photos.map(({ n }, i) => { const { w, h } = LIST[n], b = this.box.appendChild(Object.assign(document.createElement('button'), { className: 'photo' })), alt = `${$('h2', el)?.textContent ?? ''}, picture ${i + 1}`; b.setAttribute('aria-label', alt); const k = { n, b, w, h, im: { alt } }; shelf.push(k); b.onclick = () => hold(shelf.indexOf(k)); return k; }); }
    this.im.sizes = Math.round(S.w * this.k) + 'px'; this.at = S.photos.map((p) => p.at.map((q) => this.px(q)));
    this.keys.forEach(({ b }, i) => { const q = this.at[i], xs = q.map((p) => p[0]), ys = q.map((p) => p[1]), l = Math.min(...xs), t = Math.min(...ys); Object.assign(b.style, { left: l + 'px', top: t + 'px', width: Math.max(...xs) - l + 'px', height: Math.max(...ys) - t + 'px' }); b.style.setProperty('--cut', `polygon(${q.map((p) => `${(p[0] - l).toFixed(1)}px ${(p[1] - t).toFixed(1)}px`).join()})`); });
  }
  px([x, y]) { return [(x - .5) * this.S.w * this.k + this.bw / 2, (y - .5) * this.S.h * this.k + this.h / 2]; }
  /** The string comes in at x, holds the photographs, and leaves at the bottom; gives back where. */
  string(x) {
    const hung = this.el.dataset.hold === 'pegs', way = (tall && this.el.dataset.wayTall || this.el.dataset.way)?.split(' ').map((p) => p.split(',').map((v) => v / 100)), P = [[x, -2]], K = []; let rows = this.at.map((q) => ({ q, x: (q[0][0] + q[1][0]) / 2, y: (q[0][1] + q[1][1]) / 2 }));
    if (this.long) { const mid = (Math.min(...rows.map((r) => r.y)) + Math.max(...rows.map((r) => r.y))) / 2; rows = rows.filter((r) => r.y < mid).sort((a, b) => a.x - b.x); } else rows.sort(tall ? (a, b) => a.y - b.y : (a, b) => (x < W / 2 ? 1 : -1) * (a.x - b.x));
    const mark = (p, cls, r = 0) => K.push(`<i class="${cls}" style="left:${p[0].toFixed(1)}px;top:${p[1].toFixed(1)}px;rotate:${r.toFixed(1)}deg"></i>`), on = (a, b, t, dy) => [mix(a[0], b[0], t), mix(a[1], b[1], t) + dy];
    for (const [i, { q }] of rows.entries()) { const [l, r, br, bl] = q, high = Math.hypot(br[0] - r[0], br[1] - r[1]); if (hung) { const last = P.at(-1)[0] < (l[0] + r[0]) / 2, t = Math.atan2(r[1] - l[1], r[0] - l[0]) * 57.3, A = on(l, r, .14, -1), B = on(l, r, .86, -1); P.push(...(last ? [A, B] : [B, A])); mark(A, 'peg', t); mark(B, 'peg', t); } else { const p = on(l, r, .5, high * .045); P.push(p); mark(p, 'tack'); }
      const n = rows[i + 1]; if (tall && !this.long && (!n || n.y > l[1] + high * .5)) { const s = hung ? Math.sign(P.at(-1)[0] - P.at(-2)[0]) : (n ? n.x > (l[0] + r[0]) / 2 : (l[0] + r[0]) / 2 > W / 2) ? 1 : -1, X = s > 0 ? Math.max(r[0], br[0]) + 9 : Math.min(l[0], bl[0]) - 9; P.push([clamp(X, 4, W - 4), l[1] + high * .5]); } }   // down past the outside of a picture, never over it
    if (way) for (const p of way) P.push(this.px(p)); this.pegs.innerHTML = K.join('');
    const z = P.at(-1), right = this.el.dataset.out ? this.el.dataset.out === 'r' : z[0] - this.pan > W / 2, X = this.pan + (right ? W - W * (tall ? .05 : .06) : W * (tall ? .05 : .06)); if (z[1] < this.h * .8) P.push([mix(z[0], X, .82), mix(z[1], this.h, .42)]); P.push([X, this.h + 2]); this.yarn.thick(tall ? 3.4 : 4.4); this.yarn.way(P); this.was = null; return X - this.pan;
  }
  loose() { this.job = (this.job ?? 0) + 1; if (this.deep) { this.deep.c.remove(); Deep.free.push(this.deep); this.deep = null; } this.asked = false; }
  async deepen() { if (this.asked || calm || this.long) return; this.asked = true; const n = this.name, job = this.job = (this.job ?? 0) + 1, sharp = W * devicePixelRatio > this.S.w * .56 ? '' : '_s', [a, b] = await Promise.all([bits(`stills/${n}${sharp}.jpg`), bits(`stills/${n}_d.jpg`)]).catch(() => []); const d = a && job === this.job && Deep.take(); if (!d || !d.g) { a?.close(); b?.close(); if (d) Deep.free.push(d); return; } d.fill(a, b); this.deep = d; this.put(); this.im.after(d.c); kick(); }
  put() { this.deep?.draw(drift * .006, (tall ? .011 : .02) * this.see); }
  tick(y) {
    const d = y - this.top, near = d > -H * 1.6 && d < this.H + H * .7; if (near !== this.near) { this.near = near; if (near) this.deepen(); else { this.loose(); this.leave?.(); } } if (!near) return; this.see = clamp((d + H) / (this.H + H)) * 2 - 1; this.put();
    const p = this.stays ? clamp(d / (this.far || 1)) : 0; if (this.long && p !== this.was) { this.was = p; this.box.style.transform = `translate3d(${-p * this.pan}px,0,0)`; }
    if (y + H * 1.1 > this.top && d < this.H + H * .1) { this.yarn.show(calm ? 1 : this.long ? (d + H * .75) / (this.far + H * .75) : this.stays ? (d + H * .8) / (H * .9) : (tip - this.top) / this.H, this.long); this.extra?.(d, p); }
  }
}
const places = $$('.place').map((e) => new Place(e)), place = Object.fromEntries(places.map((s) => [s.id, s]));
const scenes = $$('.scene').map((e) => new Scene(e)), scene = Object.fromEntries(scenes.map((s) => [s.id, s]));

/* the first picture: it fills the page, then it hangs over the plaza */
{
  const s = scene.open, im = $('.hang'), cloak = $('.cloak'), shade = $('.shade', s.el), names = $('.names', s.el), yarn = new Yarn(names, 'lead'), go = $('.go'); let drawn = calm ? 1 : 0, began = 0;
  s.fit = () => { yarn.thick(tall ? 7 : clamp(W * .0085, 7, 15)); const a = andAt($('.and', names), names), e = a.at(-1), n = names.getBoundingClientRect().height; yarn.way([...a, ...smooth([e, [e[0] - W * .07, e[1] + H * .07], [W * .13, n + H * .16], [W * .06, n + H * .5], [W * .14, n + H * .95], [W * .3, n + H * 1.6]]).slice(1)], true); yarn.p[0].style.opacity = tall ? .6 : 1; };
  s.extra = (d, p, f) => {
    const Q = s.quad(f), e = soft(p / .2), k = tall ? Math.max(W * 1.62, H * .64 * 1.756) / 2400 : Math.max(W / 2400, H / 1367), w = 2400 * k, h = 1367 * k, x = tall ? (W - w) * .56 : (W - w) / 2, y = tall ? 0 : (H - h) * .35, R = [[x, y], [x + w, y], [x + w, y + h], [x, y + h]], away = clamp((p - .2) / .1);
    pin(im, 2400, 1367, R.map((r, i) => [mix(r[0], Q[i][0], e), mix(r[1], Q[i][1], e)])); im.style.opacity = 1 - away; im.style.visibility = away >= 1 ? 'hidden' : ''; cloak.style.opacity = 1 - soft((p - .1) / .14);
    const up = calm ? 0 : p; names.style.transform = `translate3d(0,${-up * H * 1.5}px,0)`; names.style.visibility = up > .85 ? 'hidden' : ''; go.style.opacity = 1 - clamp(p * 14); shade.style.opacity = 1 - clamp(p * 5);
    if (drawn < 1) { began ||= performance.now(); drawn = clamp((performance.now() - began - 350) / 2100); yarn.show(soft(drawn), true); kick(); } else yarn.show(1, true);
  };
}
/* the hall: the lights go down and the film plays on the screen while one stays there */
let loud = false; const film = $('#film');
{
  const s = place.audi ?? {}, box = $('.film-buttons'), play = $('#play'), snd = $('#loud'); let on = false, stopped = calm, ended = false;
  const say = () => { play.textContent = film.ended ? 'Play again' : film.paused ? 'Play' : 'Pause'; }, roll = () => { film.muted = !loud; film.play().catch(() => { film.muted = true; film.play().catch(() => {}); }); };
  for (const k of ['play', 'pause', 'ended']) film.addEventListener(k, () => { say(); body.classList.toggle('watching', on && !film.paused); });
  play.onclick = film.onclick = () => { if (film.paused) { stopped = false; roll(); } else { stopped = true; film.pause(); } }; snd.onclick = () => noise(!loud);
  film.width = 1920; film.height = 1080; setInterval(() => { if (!film.paused) here(); }, 4000);
  s.near_ = () => { if (film.preload !== 'auto') { film.preload = 'auto'; film.muted = true; film.play().then(() => { if (!on || stopped) { film.pause(); film.currentTime = 0; } }, () => {}); } };   // wakes the player on the way there, so that the page does not stop when the film begins
  s.leave = () => { on = false; film.classList.remove('on'); box.classList.remove('on'); film.pause(); body.classList.remove('watching'); };
  s.fit = () => { if (s.S.screen) pin(film, 1920, 1080, s.S.screen.map((q) => s.px(q))); };
  s.extra = (d) => {
    if (!s.woke && d > -H * 1.05) { s.woke = true; s.near_(); }
    const now = d > -H * .2 && d < s.far + H * .4;
    if (now !== on) { on = now; film.classList.toggle('on', on); box.classList.toggle('on', on); if (on) { film.preload = 'auto'; if (film.ended) film.currentTime = 0; if (!stopped) roll(); } else film.pause(); body.classList.toggle('watching', on && !film.paused); say(); }
  };
}
/* the notebook on the chair */
{
  const s = place.classroom ?? {}, b = $('#book'); let busy = false;
  s.fit = () => { const m = s.S.marks.diary; if (m) { const [x, y] = s.px(m); Object.assign(b.style, { left: clamp(x, 110, W - 110) + 'px', top: Math.min(y, s.h - 40) + 'px' }); } };
  b.onclick = async () => { if (busy) return; busy = true; let on = 0; const r = b.getBoundingClientRect(), { openDiary } = await import('./diary.js'); music?.touch('page'); openDiary({ from: { x: r.x, y: r.y - 20, w: r.width, h: r.width * .7 }, onend: (d) => { on = d; }, onclose: () => { busy = false; if (on > 0) scrollTo({ top: s.top + s.H, behavior: calm ? 'auto' : 'smooth' }); kick(); } }); };
}
/* the last evening: from the red bag the string goes up and writes the "and" between the names again */
if (scene.last) {
  const s = scene.last, shade = $('.shade', s.el), names = $('.names', s.el), yarn = new Yarn(s.stage, 'lead'), down = new Yarn(s.stage, 'lead'); yarn.svg.style.zIndex = down.svg.style.zIndex = 2;
  s.fit = () => { names.style.transform = 'none'; const a = andAt($('.and', names), s.stage).reverse(), b = s.quad(s.m.n - 1)?.[0] ?? [W * .6, H * .6], e = a.at(-1); a.reverse(); yarn.thick(tall ? 6 : clamp(W * .0072, 6, 13)); void e; const z = a.at(-1), way = smooth([b, [b[0] - W * .03, b[1] - H * .05], [mix(b[0], z[0], .5) + W * .05, mix(b[1], z[1], .5)], [z[0] + W * .012, z[1] + H * .07], z]); yarn.way([...way.slice(0, -1), ...a.reverse()], true); down.thick(tall ? 3.4 : 4.4); down.way([[s.from, -2], [mix(s.from, b[0], .12), b[1] * .5], [mix(s.from, b[0], .55), b[1] * .92], b]); };
  s.extra = (d) => { const e = calm ? 1 : clamp((d - s.far * .5) / (s.far * .42)); names.style.opacity = shade.style.opacity = soft((e - .3) / .4); down.show(clamp(e / .4), true); yarn.show(soft((e - .36) / .64), true); };
}

/** Lays the string through the whole page: every place takes it where the one before let it go. */
function lay() { let x = W / 2; for (const el of $('main').children) { if (el.classList.contains('place')) x = place[el.id].string(x); else { const c = scene[el.dataset.scene]; c.from = x; if (el.id === 'opening') x = W * (tall ? .3 : .5); } } }
function measure() { W = document.documentElement.clientWidth; H = $('.stage').offsetHeight; tall = W / H < .8; places.forEach((s) => s.measure()); scenes.forEach((s) => s.measure()); lay(); [...places, ...scenes].forEach((s) => s.fit?.()); kick(); }

/* ---------- every frame, only while something moves ---------- */
let raf = 0, last = 0, tip = null, air = null;
function kick() { if (!raf) raf = requestAnimationFrame(frame); }
function frame(now) {
  raf = 0; const dt = Math.min(.05, Math.max(.001, (now - last) / 1000)); last = now; const y = scrollY; let more = false; for (const s of scenes) more = s.tick(y, dt) || more;
  const aim = y + H * .8; tip = tip === null || calm ? aim : tip + (aim - tip) * (1 - Math.exp(-dt * 9)); if (Math.abs(aim - tip) < .4) tip = aim; else more = true;
  if (Math.abs(mouse - drift) > .004) { drift += (mouse - drift) * (1 - Math.exp(-dt * 4)); more = true; }
  for (const s of places) s.tick(y); const mid = y + H / 2, a = places.findLast((s) => s.top <= mid)?.el.dataset.air ?? 'fair'; if (a !== air) { air = a; music?.place(a); } if (more) kick();
}
addEventListener('scroll', kick, { passive: true }); if (!calm && matchMedia('(hover: hover)').matches) addEventListener('pointermove', (e) => { mouse = e.clientX / W * 2 - 1; kick(); }, { passive: true }); let wait = 0, seen = innerWidth + 'x' + (matchMedia('(pointer: coarse)').matches ? '' : innerHeight);
addEventListener('resize', () => { const s = innerWidth + 'x' + (matchMedia('(pointer: coarse)').matches ? '' : innerHeight); if (s === seen) return; seen = s; clearTimeout(wait); wait = setTimeout(measure, 80); });

/* ---------- places, sound ---------- */
const nav = $('#places'); for (const s of places) { const h = $('h2', s.el); if (!h) continue; const a = document.createElement('a'); a.href = '#' + s.el.id; a.textContent = h.textContent; a.onclick = async (e) => { e.preventDefault(); nav.hidePopover?.(); if (!calm) await $('main').animate([{ opacity: 1 }, { opacity: 0 }], { duration: 160, fill: 'forwards' }).finished; scrollTo({ top: s.top, behavior: 'instant' }); history.replaceState(null, '', a.hash); tip = null; kick(); $('main').getAnimations().forEach((q) => q.cancel()); if (!calm) $('main').animate([{ opacity: 0 }, { opacity: 1 }], { duration: 320 }); h.tabIndex = -1; h.focus({ preventScroll: true }); }; nav.append(a); }
let music = null; const label = $('#sound');
async function noise(on) { loud = on; label.setAttribute('aria-pressed', on); label.textContent = on ? 'Sound on' : 'Sound off'; $('#loud').textContent = on ? 'Sound off' : 'Sound on'; film.muted = !on; if (!music) { const { Sound } = await import('./sound.js'); music = new Sound([1e9, 1e9]); music.place(air ?? 'fair'); } if (music.on !== loud) music.toggle(); }
label.onclick = () => noise(!loud);

/* ---------- a picture in the hand ---------- */
const box = $('#hold'), big = $('img', box); let at = -1, flying = null;
const fit = ({ w, h }) => { const k = Math.min(innerWidth * .92 / w, (innerHeight - 150) / h), a = w * k, b = h * k; return { left: (innerWidth - a) / 2 + 'px', top: (innerHeight - 40 - b) / 2 + 'px', width: a + 'px', height: b + 'px' }; };
function show(i, from) { at = (i + shelf.length) % shelf.length; const s = shelf[at]; big.src = s.im.currentSrc || file(s.n); big.alt = s.im.alt; Object.assign(big.style, fit(s)); const full = new Image(); full.src = file(s.n, true); full.decode().then(() => { if (shelf[at] === s) big.src = full.src; }, () => {}); flying?.cancel(); if (!calm) flying = big.animate(from ?? [{ opacity: 0 }, { opacity: 1 }], { duration: from ? 520 : 260, easing: 'cubic-bezier(.2,.8,.2,1)' }); }
const flight = (s) => { const r = s.b.getBoundingClientRect(), t = fit(s), l = parseFloat(t.left), o = parseFloat(t.top), w = parseFloat(t.width); return { transformOrigin: '0 0', transform: `translate(${r.x - l}px,${r.y - o}px) scale(${r.width / w})` }; };
function hold(i) { box.showModal(); show(i, [flight(shelf[i]), { transformOrigin: '0 0', transform: 'none' }]); $('#close').focus({ preventScroll: true }); music?.touch('lift'); }
async function back() { if (!box.open) return; const s = shelf[at], r = s.b.getBoundingClientRect(); music?.touch('back'); if (!calm) { const seen = r.bottom > 0 && r.top < innerHeight; box.animate([{ opacity: 1 }, { opacity: 0 }], { duration: 300, easing: 'ease-in' }); await big.animate([{ transformOrigin: '0 0', transform: 'none' }, seen ? flight(s) : { opacity: 0 }], { duration: 280, easing: 'ease-in' }).finished; } box.close(); s.b.focus({ preventScroll: true }); }
$('#close').onclick = back; $('#prev').onclick = () => show(at - 1); $('#next').onclick = () => show(at + 1); box.addEventListener('cancel', (e) => { e.preventDefault(); back(); }); box.addEventListener('keydown', (e) => { if (e.key === 'ArrowRight') show(at + 1); if (e.key === 'ArrowLeft') show(at - 1); });
let sx = null; box.addEventListener('pointerdown', (e) => { sx = [e.clientX, e.clientY]; }); box.addEventListener('pointerup', (e) => { if (!sx || e.target.closest('button')) return; const dx = e.clientX - sx[0], dy = e.clientY - sx[1]; sx = null; if (Math.abs(dx) > 40 && Math.abs(dx) > Math.abs(dy)) show(at + (dx < 0 ? 1 : -1)); else if (Math.hypot(dx, dy) < 8 && e.target !== big || dy > 90) back(); });

/* while somebody is here, the rendering of the missing places waits: serve.mjs looks after that */
let told = 0; function here() { if (document.hidden || Date.now() - told < 4000) return; told = Date.now(); fetch('here', { method: 'POST' }).catch(() => {}); }
for (const k of ['wheel', 'pointerdown', 'touchmove', 'keydown']) addEventListener(k, here, { passive: true, capture: true });

await document.fonts.ready; measure(); new ResizeObserver(() => { if ($('main').offsetHeight !== measure.h) { measure.h = $('main').offsetHeight; measure(); } }).observe($('main'));
{ const t = location.hash.length > 1 && document.getElementById(location.hash.slice(1)); if (t) scrollTo({ top: t.offsetTop, behavior: 'instant' }); }
window.page = { scenes, places, get tip() { return tip; } }; body.classList.add('up');
