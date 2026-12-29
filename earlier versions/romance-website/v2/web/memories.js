// Places where the film stands still and its pictures can be looked through, one by one, at whatever pace the hand sets.
// book: the notebook on the desk, its pages turn. f: the frame that holds. from: where the first picture hangs in that frame (x, y, w, h as shares of the wide film). deep: pictures come out of the wall of photographs.
export const PLACES = [
  { k: 'a', f: 308, book: true, from: [.385, .61, .17, .2], r: [], alt: 'Ajra and Tashfeen' },
  { k: 'b', f: 415, deep: true, r: [], alt: 'Friends together' },
  { k: 'c', f: 584, from: [.343, .245, .372, .49], r: [], alt: 'Ajra and Tashfeen' },
  { k: 'd', f: 668, from: [.098, .4, .147, .205], pinned: true, r: [], alt: 'The whole group' },
];
const RATIO = {"a": [0.75, 0.75, 0.75, 0.75, 1.336, 0.75, 0.75, 0.75, 0.75, 0.75, 0.75, 0.462], "b": [1.333, 1.778, 1.333, 0.75, 1.778, 1.333, 1.333, 1.333, 1.333, 1.333], "c": [1.333, 0.562, 0.75, 0.75, 0.75, 0.562, 0.75, 0.75], "d": [1.333, 1.333, 1.333, 1.333, 0.75, 1.333, 1.778, 1.778, 1.778, 1.333, 0.75, 1.778, 1.333, 0.75]};
const cl = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v)), sm = v => v * v * (3 - 2 * v), mix = (a, b, t) => a + (b - a) * t;
export class Memories {
  constructor(el) {
    this.el = el; this.v = -1; this.at = null;
    for (const p of PLACES) {
      p.r = RATIO[p.k]; p.n = p.r.length; p.box = document.createElement('div'); p.box.className = 'set' + (p.book ? ' book' : p.from && !p.pinned ? ' slide' : ' print'); p.box.hidden = true;
      p.im = p.r.map((r, i) => { const m = new Image(); m.alt = p.alt; m.decoding = 'async'; m.draggable = false; if (!p.book) p.box.append(m); return m; }); el.append(p.box);
    }
    this.line = document.createElement('i'); this.line.className = 'line'; el.append(this.line);
    this.size();
  }
  size() {
    const W = innerWidth, H = innerHeight, tall = W < H; this.W = W; this.H = H; this.step = cl(H * .55, 300, 460);
    for (const p of PLACES) {
      if (p.book) { this.bind(p, tall); continue; }
      const mh = H * (tall ? .66 : .78), mw = W * (tall ? .86 : .7); let x = 0;
      p.w = p.r.map(r => Math.min(mw, mh * r)); p.h = p.w.map((w, i) => w / p.r[i]); const gap = tall ? W * .1 : W * .06;
      p.c = p.w.map((w, i) => (x = i ? x + p.w[i - 1] / 2 + w / 2 + gap : 0)); p.im.forEach((m, i) => { m.style.width = p.w[i] + 'px'; m.style.height = p.h[i] + 'px'; });
      p.len = (p.n + 1) * this.step;                       // one step of scroll for each picture, and one to arrive and leave
    }
  }
  // the notebook: two pages side by side, or one at a time on an upright screen. A leaf carries a page on its front and one on its back.
  bind(p, tall) {
    const { W, H } = this, h = tall ? Math.min(H * .66, W * .88 / .74) : Math.min(H * .84, W * .43 / .74), w = h * .74, one = tall, N = p.im.length;
    p.pw = w; p.one = one; p.n = one ? N : N / 2; p.len = (p.n + 1) * this.step; p.box.textContent = '';
    const el = (c, on, ...kids) => { const e = document.createElement('div'); e.className = c; e.append(...kids); on?.append(e); return e; };
    p.bk = el('bk' + (one ? ' one' : ''), p.box); p.bk.style.cssText = `width:${one ? w : w * 2}px;height:${h}px`;
    const page = (i, on, c) => { const r = p.r[i], mw = w * .76, mh = h * .74, q = Math.min(mw, mh * r), f = el('ph', null, p.im[i]); p.im[i].style.cssText = `width:${q}px;height:${q / r}px`;
      f.style.transform = `translate(${(i * 29 % 7 - 3) * w * .008}px,${(i * 17 % 5 - 2) * h * .012}px) rotate(${((i * 41 % 9) - 4) * .55}deg)`; return el('pg ' + c, on, f); };
    if (!one) page(0, p.bk, 'l'); page(N - 1, p.bk, 'r'); p.lf = [];
    for (let j = 0; j < p.n - 1; j++) { const l = el('lf', p.bk); l.style.cssText = one ? 'left:0;width:100%' : 'left:50%;width:50%'; page(one ? j : j * 2 + 1, l, 'r'); if (one) el('pg l back', l); else page(j * 2 + 2, l, 'l back'); p.lf.push(l); }
  }
  leaf(p, v, open, shut) {
    const { W, H } = this, s = Math.max(W / 16, H / 9) * 1.025, q = p.from, e = open, bw = p.one ? p.pw : p.pw * 2, z = mix(q[2] * 16 * s / bw, 1, e), o = p.one ? 0 : 1;
    const x = o * mix((q[0] + q[2] / 2 - .5) * 16 * s, 0, e), y = mix(o * (q[1] + q[3] / 2 - .5) * 9 * s, 0, e), out = 1 - shut;
    p.bk.style.opacity = cl((v + 1) / .1) * cl(shut * 1.6); p.bk.style.transform = `translate(-50%,-50%) translate3d(${x}px,${y + out * H * .5}px,0) scale(${z * (1 - out * .3)}) rotateX(${(1 - e) * 56 + out * 40}deg) rotateZ(${(1 - e) * 22}deg)`;
    p.lf.forEach((l, j) => { const t = cl(v - j), a = -180 * t, up = Math.sin(t * Math.PI); l.style.transform = `translateZ(${(t > .5 ? j + 1 : p.lf.length - j) * .6}px) rotateY(${a}deg)`; l.style.setProperty('--sh', up * .5); if (p.one) { l.style.opacity = t > .62 ? cl((1 - t) / .38) : 1; l.style.visibility = t >= 1 ? 'hidden' : 'visible'; } });
  }
  near(f) { for (const p of PLACES) if (Math.abs(p.f - f) < 170 && !p.got) { p.got = true; p.im.forEach((m, i) => { m.src = `m/${p.k}${i}.webp`; }); } }
  // u: how far along the held stretch the scroll is, 0 to n + 1. Returns how much the room should fall back (0 to 1).
  show(p, u, dt, rest) {
    if (p !== this.at) { if (this.at) this.at.box.hidden = true; this.at = p; if (p) { p.box.hidden = false; this.v = u < 1 ? -1 : p.n; } this.line.style.opacity = 0; }
    if (!p) return 0;
    let v = u - 1; const n = p.n;
    if (v > -.45 && v < n - .55) { const c = cl(Math.round(v), 0, n - 1), d = v - c; v = rest ? c : c + Math.sign(d) * Math.abs(d * 2) ** 1.7 / 2; }   // linger on each picture, pass quickly between them
    this.v += (v - this.v) * Math.min(1, dt * 7); if (Math.abs(v - this.v) < .0006) this.v = v; v = this.v;
    const open = sm(cl((v + 1) / .8)), shut = sm(cl((n - v) / .85)), k = Math.min(open, shut), i0 = cl(Math.floor(v), 0, n - 1), i1 = Math.min(n - 1, i0 + 1), cam = p.book ? 0 : mix(p.c[i0], p.c[i1], cl(v - i0)) + Math.max(0, v - n + 1) * this.W * .8;
    const { W, H } = this, tall = W < H, s = Math.max(W / 16, H / 9);
    if (p.book) { this.leaf(p, v, open, shut); this.line.style.opacity = k * .9; this.line.style.setProperty('--p', cl((v + 1) / n)); return k; }
    p.im.forEach((m, i) => {
      let x = 0, y = 0, z = 1, a = 1, t = 0; const d = i - v, side = i % 2 ? 1 : -1;
      if (p.deep) {
        if (d > 4 || d < -1.1) { m.style.visibility = 'hidden'; return; }
        if (d >= 0) { z = 1 / (1 + d * 2.1); x = side * W * (tall ? .2 : .3) * (1 - Math.exp(-d * 1.4)) * z ** .35; y = (i % 3 - 1) * H * .13 * (1 - Math.exp(-d)) ; a = cl((4 - d) / 1.2) * open; }
        else { z = 1 + -d * 1.5; x = -side * W * -d * -d * 1.5 * -1; a = cl(1 + d * 1.15) * shut; }
      } else {
        if (i === 0 && v < 0 && p.from && !tall) { const q = p.from, e = sm(cl((v + 1) / .95)), fw = q[2] * 16 * s * 1.025; z = mix(Math.max(fw / p.w[0], q[3] * 9 * s * 1.025 / p.h[0]), 1, e); x = mix((q[0] + q[2] / 2 - .5) * 16 * s * 1.025, 0, e); y = mix((q[1] + q[3] / 2 - .5) * 9 * s * 1.025, 0, e); a = cl((v + 1) / .12); }
        else { x = p.c[i] - cam + (v < 0 ? (1 - open) * W * .6 : 0); a = k; if (Math.abs(x) - p.w[i] / 2 > W * .6) { m.style.visibility = 'hidden'; return; } z = 1 - Math.min(.12, Math.abs(d) * .08); }
        if (p.pinned) t = (i * 37 % 5 - 2) * .5;
      }
      m.style.visibility = 'visible'; m.style.opacity = a; m.style.zIndex = p.deep ? 50 - i : 1; m.style.transform = `translate3d(${x - p.w[i] / 2}px,${y - p.h[i] / 2}px,0) scale(${z}) rotate(${t}deg)`;
    });
    this.line.style.opacity = k * .9; this.line.style.setProperty('--p', cl((v + 1) / n));
    return k;
  }
}
