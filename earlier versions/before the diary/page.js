// The page: ordinary scrolling, large type, pictures, and the red string that leads through all of it.
// Every place is a still taken in Blender (campus/render/shots.py), with the photographs already hanging in its light (hang.py).
// The whole page is a diary: every place is a double page (one page on a phone), and the scroll turns it.
const $ = (s, e = document) => e.querySelector(s), $$ = (s, e = document) => [...e.querySelectorAll(s)], clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), mix = (a, b, t) => a + (b - a) * t, soft = (x) => { x = clamp(x); return x * x * (3 - 2 * x); };
const calm = matchMedia('(prefers-reduced-motion: reduce)').matches, NS = 'http://www.w3.org/2000/svg', body = document.body;
const json = (u) => fetch(u, { cache: 'no-cache' }).then((r) => r.json()), [LIST, STILLS] = await Promise.all([json('photos/list.json'), json('stills/stills.json')]);
for (const e of $$('.place')) if (e.dataset.shot && !STILLS[e.dataset.shot]) e.remove();   // a place that is still being drawn joins by itself once its picture is there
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
    const s = this.stage = document.createElement('div'), f = this.leaf = document.createElement('div'); s.className = 'stage'; f.className = 'leaf'; f.append(this.box, ...el.childNodes); s.append(f); el.append(s); this.title = !this.shot; if (this.title) this.box.remove();
  }
  /** Which still, how large, and where the photographs in it are. */
  /** The page lies in the middle of the window; it always shows the whole still, so that no photograph is cut. */
  bed(i, n) {
    const a = tall ? .5 : 1.6, m = tall ? 10 : clamp(H * .032, 14, 34), w = Math.min(W - 2 * m - (tall ? 0 : 24), (H - 2 * m) * a), h = tall ? Math.min(H - 2 * m, w / a) : w / a; this.w = Math.round(w); this.h = Math.round(h); this.lx = Math.round((W - this.w) / 2); this.ly = Math.round((H - this.h) / 2);
    Object.assign(this.leaf.style, { left: this.lx + 'px', top: this.ly + 'px', width: this.w + 'px', height: this.h + 'px' }); this.i = i; this.pre = H * TURN; this.rest = H * REST; this.far = calm ? 0 : H * ((this.el.dataset.stay || this.el.dataset.long || 0) / 100);
    this.el.style.zIndex = n - i; if (calm) { this.pre = this.rest = 0; return; } this.el.style.height = this.pre + this.rest + this.far + H * TURN + H + 'px'; this.el.style.marginTop = -(H + H * TURN) + 'px';
  }
  measure() {
    this.top = this.el.offsetTop + this.pre; if (this.title) return; const name = tall && STILLS[this.shot + '_t'] ? this.shot + '_t' : this.shot, S = this.S = STILLS[name], el = this.el;
    this.k = Math.max((this.long ? 1 : this.w) / S.w, this.h / S.h); this.bw = this.long ? S.w * this.k : this.w; this.box.style.width = this.bw + 'px'; this.pan = Math.max(0, this.bw - this.w);
    if (name !== this.name) { this.name = name; this.im.loading = this.top > H * 2.5 ? 'lazy' : 'eager'; this.im.srcset = `stills/${name}_s.jpg ${S.w / 2}w, stills/${name}.jpg ${S.w}w`; this.loose(); for (const k of this.keys) { shelf.splice(shelf.indexOf(k), 1); k.b.remove(); } this.keys = S.photos.map(({ n }, i) => { const { w, h } = LIST[n], b = this.box.appendChild(Object.assign(document.createElement('button'), { className: 'photo' })), alt = `${$('h2', el)?.textContent ?? ''}, picture ${i + 1}`; b.setAttribute('aria-label', alt); const k = { n, b, w, h, im: { alt } }; shelf.push(k); b.onclick = () => hold(shelf.indexOf(k)); return k; }); }
    this.im.sizes = Math.round(S.w * this.k) + 'px'; this.at = S.photos.map((p) => p.at.map((q) => this.px(q)));
    this.keys.forEach(({ b }, i) => { const q = this.at[i], xs = q.map((p) => p[0]), ys = q.map((p) => p[1]), l = Math.min(...xs), t = Math.min(...ys); Object.assign(b.style, { left: l + 'px', top: t + 'px', width: Math.max(...xs) - l + 'px', height: Math.max(...ys) - t + 'px' }); b.style.setProperty('--cut', `polygon(${q.map((p) => `${(p[0] - l).toFixed(1)}px ${(p[1] - t).toFixed(1)}px`).join()})`); });
  }
  px([x, y]) { return [(x - .5) * this.S.w * this.k + this.bw / 2, (y - .5) * this.S.h * this.k + this.h / 2]; }
  /** The string comes in at x, holds the photographs, and leaves at the bottom; gives back where. */
  string(x) { if (this.title) return this.w * .3;
    const hung = this.el.dataset.hold === 'pegs', way = (tall && this.el.dataset.wayTall || this.el.dataset.way)?.split(' ').map((p) => p.split(',').map((v) => v / 100)), P = [[x, -2]], K = []; let rows = this.at.map((q) => ({ q, x: (q[0][0] + q[1][0]) / 2, y: (q[0][1] + q[1][1]) / 2 }));
    if (this.long) { const mid = (Math.min(...rows.map((r) => r.y)) + Math.max(...rows.map((r) => r.y))) / 2; rows = rows.filter((r) => r.y < mid).sort((a, b) => a.x - b.x); } else rows.sort(tall ? (a, b) => a.y - b.y : (a, b) => (x < this.w / 2 ? 1 : -1) * (a.x - b.x));
    const mark = (p, cls, r = 0) => K.push(`<i class="${cls}" style="left:${p[0].toFixed(1)}px;top:${p[1].toFixed(1)}px;rotate:${r.toFixed(1)}deg"></i>`), on = (a, b, t, dy) => [mix(a[0], b[0], t), mix(a[1], b[1], t) + dy];
    for (const [i, { q }] of rows.entries()) { const [l, r, br, bl] = q, high = Math.hypot(br[0] - r[0], br[1] - r[1]); if (hung) { const last = P.at(-1)[0] < (l[0] + r[0]) / 2, t = Math.atan2(r[1] - l[1], r[0] - l[0]) * 57.3, A = on(l, r, .14, -1), B = on(l, r, .86, -1); P.push(...(last ? [A, B] : [B, A])); mark(A, 'peg', t); mark(B, 'peg', t); } else { const p = on(l, r, .5, high * .045); P.push(p); mark(p, 'tack'); }
      const n = rows[i + 1]; if (tall && !this.long && (!n || n.y > l[1] + high * .5)) { const s = hung ? Math.sign(P.at(-1)[0] - P.at(-2)[0]) : (n ? n.x > (l[0] + r[0]) / 2 : (l[0] + r[0]) / 2 > this.w / 2) ? 1 : -1, X = s > 0 ? Math.max(r[0], br[0]) + 9 : Math.min(l[0], bl[0]) - 9; const e = clamp(X, 4, this.w - 4); P.push([e, l[1] + high * .5]); if (n) { const [a, b] = n.q, k = e < (a[0] + b[0]) / 2 ? mix(a[0], b[0], .14) : mix(a[0], b[0], .86); if (k > Math.min(l[0], bl[0]) && k < Math.max(r[0], br[0])) P.push([e, Math.max(br[1], bl[1]) - 4]); } } }   // down past the outside of a picture, never over it
    if (way) for (const p of way) P.push(this.px(p)); this.pegs.innerHTML = K.join('');
    const z = P.at(-1), right = this.el.dataset.out ? this.el.dataset.out === 'r' : z[0] - this.pan > this.w / 2, side = rows.at(-1)?.q, m = this.w * (tall ? .05 : .06), round = !tall && !this.long && side && !way; let X = this.pan + (right ? this.w - m : m);
    if (round) { X = right ? clamp(Math.max(side[1][0], side[2][0]) + 9, X, this.w - 4) : clamp(Math.min(side[0][0], side[3][0]) - 9, 4, X); P.push([X, mix(side[0][1], side[3][1], .5)]); } else if (z[1] < this.h * .8) P.push([mix(z[0], X, .82), mix(z[1], this.h, .42)]);
    P.push([X, this.h + 2]); this.yarn.thick(tall ? 3.4 : 4.4); this.yarn.way(P); this.was = null; return X - this.pan;
  }
  loose() { this.job = (this.job ?? 0) + 1; if (this.deep) { this.deep.c.remove(); Deep.free.push(this.deep); this.deep = null; } this.asked = false; }
  async deepen() { if (this.asked || calm || this.long || this.title) return; this.asked = true; const n = this.name, job = this.job = (this.job ?? 0) + 1, sharp = W * devicePixelRatio > this.S.w * .56 ? '' : '_s', [a, b] = await Promise.all([bits(`stills/${n}${sharp}.jpg`), bits(`stills/${n}_d.jpg`)]).catch(() => []); const d = a && job === this.job && Deep.take(); if (!d || !d.g) { a?.close(); b?.close(); if (d) Deep.free.push(d); return; } d.fill(a, b); this.deep = d; this.put(); this.im.after(d.c); kick(); }
  put() { this.deep?.draw(drift * .006 * this.still, (tall ? .008 : .014) * this.see); }
  tick(y) {
    const d = y - this.top, end = this.rest + this.far, near = d > -H * 1.9 && d < end + H * 1.5; if (near !== this.near) { this.near = near; if (near) this.deepen(); else { this.loose(); this.leave?.(); } } if (!near && !calm) { this.el.classList.remove('in'); return; }
    this.el.classList.toggle('in', calm || d > -this.pre - 2 && d < end + H * TURN); const q = clamp(d / (end || 1)), edge = clamp(Math.min(q, 1 - q) * 5); this.still = edge; this.see = Math.sin(q * Math.PI * 2) * .8; this.put();   // flat again at both ends, so that the turning page is the same picture
    const p = this.stays ? clamp((d - this.rest * .4) / (this.far || 1)) : 0; if (this.long && p !== this.was) { this.was = p; this.box.style.transform = `translate3d(${-p * this.pan}px,0,0)`; }
    if (!this.title) this.yarn.show(calm ? 1 : this.long ? mix(.3, 1, p) : clamp((d + H * TURN * .5) / (H * TURN * .5 + this.rest * .6)), this.long); this.extra?.(d, p);
  }
}
const TURN = .62, REST = .3;   // how much scroll turns a page, and how long it lies still, in windows
const places = $$('.place').map((e) => new Place(e)), place = Object.fromEntries(places.map((s) => [s.id, s]));

/* the first page: their picture, and the string writes the "and" */
{
  const s = place.opening, names = $('.names', s.el), yarn = new Yarn(names, 'lead'); let drawn = calm ? 1 : 0, began = 0;
  s.fit = () => { yarn.thick(tall ? 7 : clamp(s.w * .0085, 7, 15)); const w = s.w, h = s.h, a = andAt($('.and', names), names), e = a.at(-1), n = names.getBoundingClientRect().height; yarn.way([...a, ...smooth([e, [e[0] - w * .07, e[1] + h * .07], [w * .13, n + h * .06], [w * .06, n + h * .3]]).slice(1)], true); };
  s.extra = (d) => { if (d < -H * TURN * .5) return; if (drawn < 1) { began ||= performance.now(); drawn = clamp((performance.now() - began) / 1900); yarn.show(soft(drawn), true); kick(); } else yarn.show(1, true); };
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
    if (!s.woke && d > -H * 1.3) { s.woke = true; s.near_(); }
    const now = d > -H * .04 && d < s.far + s.rest + H * .04;
    if (now !== on) { on = now; film.classList.toggle('on', on); box.classList.toggle('on', on); if (on) { film.preload = 'auto'; if (film.ended) film.currentTime = 0; if (!stopped) roll(); } else film.pause(); body.classList.toggle('watching', on && !film.paused); say(); }
  };
}
/* the notebook on the chair */
{
  const s = place.classroom ?? {}, b = $('#book'); let busy = false;
  s.fit = () => { const m = s.S.marks.diary; if (m) { const [x, y] = s.px(m); Object.assign(b.style, { left: clamp(x, 110, s.w - 110) + 'px', top: Math.min(y, s.h - 40) + 'px' }); } };
  b.onclick = async () => { if (busy) return; busy = true; let on = 0; const r = b.getBoundingClientRect(), { openDiary } = await import('./diary.js'); music?.touch('page'); openDiary({ from: { x: r.x, y: r.y - 20, w: r.width, h: r.width * .7 }, onend: (d) => { on = d; }, onclose: () => { busy = false; if (on > 0) scrollTo({ top: s.top + s.rest + H * TURN, behavior: calm ? 'auto' : 'smooth' }); kick(); } }); };
}
/* the end: behind the last page lies the painted diary again; she closes it, and the string writes the "and" once more */
const shut = { el: $('#end'), names: $('#end .names'), look: $('#end .look'), film: $('#closes'), yarn: new Yarn($('.shut'), 'lead'), t: calm ? 1 : 0, began: 0,
  fit() { this.k = desk.k; Object.assign(this.look.style, { width: 2720 * this.k + 'px', height: 1530 * this.k + 'px' }); this.yarn.thick(tall ? 6 : clamp(W * .0066, 6, 12)); const a = andAt($('.and', this.names), $('.shut')), z = a.at(-1), q = [(W - 2720 * this.k) * this.pos + .54 * 2720 * this.k, (H - 1530 * this.k) / 2 + .6 * 1530 * this.k]; this.yarn.way([...a, ...smooth([z, [z[0] - W * .02, z[1] + H * .06], [mix(z[0], q[0], .5) + W * .04, mix(z[1], q[1], .6)], q]).slice(1)].reverse(), true); this.top = this.el.offsetTop + (calm ? 0 : H * TURN); },
  pos: .54, close() { this.shutting = true; this.film.play().catch(() => this.done()); }, done() { this.closed = true; $('.last', this.look).classList.add('on'); kick(); },
  tick(y) {
    const d = y - this.top; this.el.classList.toggle('in', calm || d > -H * TURN - 2); if (d < -H * 1.5 && !calm) { if (this.shutting) { this.film.pause(); this.film.currentTime = 0; this.shutting = this.closed = false; this.t = this.began = 0; $('.last', this.look).classList.remove('on'); } } if (d > -H * 3) this.film.preload = 'auto';
    if (desk.to) { const e = calm ? 0 : 1 - soft(d / (H * .5)), [sx, sy, X, Y] = desk.to; this.look.style.transform = `translate(${mix((W - 2720 * this.k) * this.pos, X, e)}px,${mix((H - 1530 * this.k) / 2, Y, e)}px) scale(${mix(1, sx, e)},${mix(1, sy, e)})`; }
    if (!calm && d > H * .42 && !this.shutting) this.close(); if (this.closed && this.t < 1) { this.began ||= performance.now(); this.t = clamp((performance.now() - this.began) / 2600); kick(); }
    this.names.style.opacity = $('.shade', this.el).style.opacity = soft(this.t / .35); this.yarn.show(soft((this.t - .15) / .85), true);
  } };
shut.film.addEventListener('ended', () => shut.done()); if (calm) $('.last', shut.look).classList.add('on');

/* the turning page: both sides of it are copies of the pages, cut at the spine */
const turner = { el: $('main').appendChild(Object.assign(document.createElement('div'), { className: 'turner', ariaHidden: 'true', inert: true })), at: -2,
  copy(s, side) { const f = document.createElement('div'); f.className = 'face ' + side; const c = s ? s.leaf.cloneNode(true) : null; if (c) { for (const e of $$('video, canvas, .film-buttons, .dim, .sr', c)) e.remove(); for (const e of $$('img', c)) { e.loading = 'eager'; e.decoding = 'sync'; } if (s.el.id) f.id = 'of-' + s.el.id; for (const e of $$('[id]', c)) e.removeAttribute('id'); c.style.left = side === 'front' && !tall ? -s.w / 2 + 'px' : 0; c.style.top = 0; c.style.visibility = 'visible'; c.style.opacity = 1; c.style.clipPath = ''; f.append(c); } f.append(Object.assign(document.createElement('i'), { className: 'light' })); return f; },
  tick(y) {
    if (calm) return; const L = this.list ??= [desk, ...places], s = L.find((s) => { const t = y - s.top - s.rest - s.far; return t > 0 && t < H * TURN; }); if (!s) { if (this.at > -2) { this.el.classList.remove('on'); L[this.at + 1].leaf.style.clipPath = L[this.at + 1].leaf.style.transform = ''; L[this.at + 1].stage.classList.remove('half'); this.at = -2; } return; }
    const n = places[s.i + 1] ?? desk, e = soft((y - s.top - s.rest - s.far) / (H * TURN)); if (this.at !== s.i) { if (this.at > -2) { L[this.at + 1].leaf.style.clipPath = ''; L[this.at + 1].stage.classList.remove('half'); } this.at = s.i; this.build(s, n); }
    const a = -180 * e; this.leaf.style.transform = `rotateY(${tall ? a * .62 : a}deg)`; const shade = Math.sin(e * Math.PI); this.el.style.setProperty('--dark', (shade * .5).toFixed(3));
    s.stage.classList.add('half'); s.leaf.style.clipPath = tall ? 'inset(0 100% 0 0)' : 'inset(-40px 50% -40px -40px)';
  },
  build(s, n) { const l = this.leaf = document.createElement('div'); l.className = 'turn'; Object.assign(this.el.style, { left: s.lx + 'px', top: s.ly + 'px', width: s.w + 'px', height: s.h + 'px' }); l.append(this.copy(s, 'front'), this.copy(tall ? null : n, 'back')); this.el.replaceChildren(l); this.el.classList.add('on'); music?.touch('page'); } };

/* the opening: the film runs by itself once; with the scroll one goes into the page of the diary */
const desk = { el: $('#desk'), look: $('.look'), film: $('#opens'), full: $('.look .full'), go: $('.desk .go'), stage: $('.desk'), i: -1, rest: 0, far: 0, top: 0,
  leaf: $('.desk').appendChild(Object.assign(document.createElement('div'), { className: 'leaf' })),
  /** Where the painted pages (468 to 2255 across, 155 to 1355 down, in a picture of 2720 x 1530) have to come to lie: exactly on the pages of the website. */
  fit() { const s = places[0]; Object.assign(this, { w: s.w, h: s.h, lx: s.lx, ly: s.ly, far: calm ? 0 : H * .5 }); Object.assign(this.leaf.style, { left: s.lx + 'px', top: s.ly + 'px', width: s.w + 'px', height: s.h + 'px' }); const kx = tall ? s.h / 1200 : s.w / 1787, ky = s.h / 1200, im = this.pic ??= this.leaf.appendChild(Object.assign(new Image(), { src: 'film/desk-last.jpg', alt: '' })), x = tall ? s.w / 2 - 1813 * kx : -468 * kx, y = -155 * ky; Object.assign(im.style, { position: 'absolute', maxWidth: 'none', width: 2720 * kx + 'px', height: 1530 * ky + 'px', left: x + 'px', top: y + 'px' }); const k = Math.max(W / 2720, H / 1530); this.k = k; Object.assign(this.look.style, { width: 2720 * k + 'px', height: 1530 * k + 'px' }); this.to = [kx / k, ky / k, s.lx + x, s.ly + y]; this.aim(); this.el.style.height = calm ? '' : H * (1.5 + TURN) + 'px'; },
  done() { this.full.classList.add('on'); this.go.classList.add('on'); this.aim(); },
  begin() { const f = this.film; if (calm) return this.done(); f.addEventListener('playing', () => f.classList.add('on'), { once: true }); f.addEventListener('ended', () => this.done(), { once: true }); f.addEventListener('error', () => this.done(), { once: true }); f.addEventListener('timeupdate', () => this.aim()); if (scrollY < H * .5) f.play().catch(() => this.done()); else this.done(); this.aim(); },
  aim() { const t = this.full.classList.contains('on') ? 1 : this.film.duration ? clamp(this.film.currentTime / this.film.duration) : 0, s = t < .427 ? .7 : .5; this.pos = W / H < 1.2 ? s : .5; this.put(); },   // an upright screen looks at her first, and at the diary from the cut in the film on
  put(e = this.e ?? 0) { if (!this.to) return; this.e = e; const [sx, sy, x, y] = this.to; this.look.style.transform = `translate(${mix((W - 2720 * this.k) * this.pos, x, e)}px,${mix((H - 1530 * this.k) / 2, y, e)}px) scale(${mix(1, sx, e)},${mix(1, sy, e)})`; },
  tick(y) { const p = calm ? 0 : clamp(y / (this.far || 1)), e = soft(p / .9); if (p > .02 && !this.full.classList.contains('on')) { this.film.pause(); this.done(); }
    this.put(e); this.stage.style.visibility = !calm && y >= this.far + H * TURN ? 'hidden' : '';
    const on = clamp((p - .88) / .12); this.leaf.style.opacity = on; this.leaf.style.visibility = on && this.stage.style.visibility !== 'hidden' ? 'visible' : 'hidden'; this.look.style.visibility = p >= 1 ? 'hidden' : ''; this.go.style.opacity = p > .05 ? 0 : ''; } };

/** Lays the string through the whole diary: every page takes it where the one before let it go. */
function lay() { let x = W / 2; for (const s of places) x = s.string(x); }
function measure() { W = document.documentElement.clientWidth; H = $('.desk').offsetHeight; tall = W / H < .8; places.forEach((s, i) => s.bed(i, places.length)); $('#end').style.cssText = calm ? '' : `margin-top:${-(H + H * TURN)}px;height:${H * (1.55 + TURN)}px`; places.forEach((s) => s.measure()); lay(); [...places, desk, shut].forEach((s) => s.fit?.()); if (turner.at > -2) turner.build(turner.list[turner.at + 1], places[turner.at + 1] ?? desk); kick(); }

/* ---------- every frame, only while something moves ---------- */
let raf = 0, last = 0, tip = null, air = null;
function kick() { if (!raf) raf = requestAnimationFrame(frame); }
function frame(now) {
  raf = 0; const dt = Math.min(.05, Math.max(.001, (now - last) / 1000)); last = now; let more = false; const to = scrollY; tip = tip === null || calm || Math.abs(to - tip) > H * 3 ? to : tip + (to - tip) * (1 - Math.exp(-dt * 14)); if (Math.abs(to - tip) < .3) tip = to; else more = true; const y = tip;   // a wheel comes in jumps: the page follows it softly
  if (Math.abs(mouse - drift) > .004) { drift += (mouse - drift) * (1 - Math.exp(-dt * 4)); more = true; }
  desk.tick(y); for (const s of places) s.tick(y); turner.tick(y); shut.tick(y); const mid = y + H * TURN / 2, a = places.findLast((s) => s.top <= mid)?.el.dataset.air ?? 'fair'; if (a !== air) { air = a; music?.place(a); } if (more) kick();
}
addEventListener('scroll', kick, { passive: true }); if (!calm && matchMedia('(hover: hover)').matches) addEventListener('pointermove', (e) => { mouse = e.clientX / W * 2 - 1; kick(); }, { passive: true }); let wait = 0, seen = innerWidth + 'x' + (matchMedia('(pointer: coarse)').matches ? '' : innerHeight);
addEventListener('resize', () => { const s = innerWidth + 'x' + (matchMedia('(pointer: coarse)').matches ? '' : innerHeight); if (s === seen) return; seen = s; clearTimeout(wait); wait = setTimeout(measure, 80); });

/* ---------- places, sound ---------- */
const nav = $('#places'); for (const s of places) { const h = $('h2', s.el); if (!h) continue; const a = document.createElement('a'); a.href = '#' + s.el.id; a.textContent = h.textContent; a.onclick = async (e) => { e.preventDefault(); nav.hidePopover?.(); if (!calm) await $('main').animate([{ opacity: 1 }, { opacity: 0 }], { duration: 160, fill: 'forwards' }).finished; scrollTo({ top: s.top + s.rest * .4, behavior: 'instant' }); history.replaceState(null, '', a.hash); tip = null; kick(); $('main').getAnimations().forEach((q) => q.cancel()); if (!calm) $('main').animate([{ opacity: 0 }, { opacity: 1 }], { duration: 320 }); h.tabIndex = -1; h.focus({ preventScroll: true }); }; nav.append(a); }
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
{ const t = location.hash.length > 1 && document.getElementById(location.hash.slice(1)); if (t) scrollTo({ top: place[t.id] ? place[t.id].top + place[t.id].rest * .4 : t.offsetTop, behavior: 'instant' }); }
desk.begin(); window.page = { places, get tip() { return tip; } }; body.classList.add('up');
