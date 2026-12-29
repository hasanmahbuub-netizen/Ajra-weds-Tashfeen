// One story from the first scroll to the last: the name of each place as one comes in, the red thread at the
// side that shows how far one has come, and the two names again under the last sky.
import { CanvasTexture, LinearFilter } from 'three';
const clamp = (x) => Math.min(1, Math.max(0, x)), soft = (x) => x * x * (3 - 2 * x), NS = 'http://www.w3.org/2000/svg';
export class Tale {
  constructor({ S, ST, parts, jump, calm }) {
    Object.assign(this, { S, ST, calm, jump, parts: parts.filter((p) => p.name) });
    this.head = Object.assign(document.createElement('h2'), { id: 'chapter' }); this.head.setAttribute('aria-live', 'polite');
    this.line = Object.assign(document.createElement('div'), { id: 'line' }); this.line.setAttribute('aria-hidden', 'true');   // the Places list says the same to a keyboard or a screen reader
    const svg = document.createElementNS(NS, 'svg'); this.way = ['rest', 'done'].map((c) => { const p = document.createElementNS(NS, 'path'); p.setAttribute('class', c); svg.append(p); return p; });
    this.svg = svg; this.line.append(svg); this.knots = this.parts.map((p, i) => { const b = document.createElement('button'); b.tabIndex = -1; b.innerHTML = '<span></span>'; b.firstChild.textContent = p.name; b.onclick = () => jump(p.first); this.line.append(b); return b; });
    document.body.append(this.head, this.line); document.querySelector('#again').onclick = () => jump(0);
    addEventListener('resize', () => this.size()); this.size();
  }
  /** The thread hangs along the side with a small sway; a knot for each place. */
  size() {
    const h = this.h = this.line.clientHeight, w = 28, n = this.parts.length, x = (y) => w / 2 + Math.sin(y / h * 9.5) * 5 + Math.sin(y / h * 23) * 1.6; if (!h) return;
    this.svg.setAttribute('viewBox', `0 0 ${w} ${h}`); let d = ''; for (let i = 0; i <= 120; i++) { const y = i / 120 * h; d += `${i ? 'L' : 'M'}${x(y).toFixed(2)} ${y.toFixed(2)}`; }
    this.way.forEach((p) => p.setAttribute('d', d)); this.way[1].setAttribute('pathLength', 1); this.way[1].setAttribute('stroke-dasharray', '1 2'); this.knots.forEach((b, i) => { const y = this.at(i) * h; b.style.top = y + 'px'; b.style.left = x(y) + 'px'; }); this.was = null; void n;
  }
  at(i) { return .04 + .9 * i / Math.max(1, this.parts.length); }
  /** The name of the place stands large in the air behind the two of them: it slides in as the place opens, waits while one rests, and slides away. */
  write(name) {
    const c = this.sheet ??= document.createElement('canvas'), g = c.getContext('2d'), f = '300px "Young Serif", serif'; g.font = f; g.letterSpacing = '-8px'; const w = Math.ceil(g.measureText(name).width) + 80;
    c.width = Math.min(4096, w); c.height = 420; g.font = f; g.letterSpacing = '-8px'; g.textBaseline = 'alphabetic'; g.shadowColor = 'rgb(40 8 8 / .55)'; g.shadowBlur = 26; g.fillStyle = '#fff4e2'; g.fillText(name, 40, 300); this.shape = c.width / c.height;
    this.map?.dispose(); this.map = new CanvasTexture(c); this.map.colorSpace = ''; this.map.generateMipmaps = false; this.map.minFilter = LinearFilter; this.map.premultiplyAlpha = false;
  }
  name(eye, aspect, open) {
    const p = this.parts[this.k]; if (!p || !this.map) { eye.word = null; return; } const x = this.S.s - p.first, w = Math.min(.9, .36 * this.shape / aspect), h = w * aspect / this.shape, side = 1 + w;
    const way = x < 0 ? soft(clamp(-x / .5)) * side : -Math.pow(clamp(x / 2.4), 1.6) * side, a = (this.calm ? 1 - clamp(Math.abs(x) * 1.2) : x > 2.4 ? 0 : 1) * open * (document.body.classList.contains('choosing') ? 0 : 1);
    eye.word = { map: this.map, x: this.calm ? 0 : way, y: aspect < 1 ? .34 : .3, w, h, a };
  }
  /** Once a frame. */
  move(eye, aspect, open) {
    this.name(eye, aspect, open);
    const { s } = this.S, n = this.ST.length - 1; if (this.was === s) return this.end; this.was = s;
    // the place whose door one is nearest to
    let k = -1; this.parts.forEach((p, i) => { if (s >= p.first - .5) k = i; }); const p = this.parts[k];
    
    if (this.k !== k) {
      this.k = k; this.head.replaceChildren();
      if (p) { this.head.textContent = p.name; this.write(p.name); }
      this.knots.forEach((b, i) => { b.classList.toggle('past', i <= k); b.classList.toggle('here', i === k); });
    }
    this.line.style.opacity = s < 1.2 ? clamp(s - .2) : '';   // nothing lies over their faces at the beginning
    // the thread grows with the way
    const next = this.parts[k + 1]?.first ?? n, from = k < 0 ? 0 : p.first, a = k < 0 ? 0 : this.at(k), b = k + 1 < this.parts.length ? this.at(k + 1) : 1, done = a + (b - a) * clamp((s - from) / Math.max(1, next - from)); this.way[1].setAttribute('stroke-dashoffset', 1 - done);
    const end = this.parts.at(-1)?.tie && n > 1 ? soft(clamp((s - (n - .75)) / .7)) : 0; if (end !== this.end) { this.end = end; document.body.classList.toggle('end', end > 0); }
    return end;
  }
}
