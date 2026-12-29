// One story from the first scroll to the last: the name of each place as one comes in, the red thread at the
// side that shows how far one has come, and the two names again under the last sky.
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
  /** Once a frame. */
  move() {
    const { s } = this.S, n = this.ST.length - 1; if (this.was === s) return; this.was = s;
    // the place whose door one is nearest to
    let k = -1; this.parts.forEach((p, i) => { if (s >= p.first - .5) k = i; }); const p = this.parts[k];
    const x = p ? s - p.first : -1, come = p ? clamp((x + .5) / .5) : 0, gone = p ? clamp((x - .9) / .9) : 0;
    if (this.k !== k) {
      this.k = k; this.head.replaceChildren(); this.letters = [];
      if (p) { this.head.setAttribute('aria-label', p.name); for (const word of p.name.split(' ')) { const w = document.createElement('span'); w.ariaHidden = 'true'; for (const c of word) { const b = document.createElement('b'), i = document.createElement('i'); i.textContent = c; b.append(i); w.append(b); this.letters.push(i); } this.head.append(w, ' '); } }
      this.knots.forEach((b, i) => { b.classList.toggle('past', i <= k); b.classList.toggle('here', i === k); });
    }
    this.line.style.opacity = s < 1.2 ? clamp(s - .2) : '';   // nothing lies over their faces at the beginning
    if (p) { const L = this.letters.length; this.letters.forEach((e, i) => { const a = this.calm ? 1 : soft(clamp(come * 1.9 - i / L * .9)); e.style.transform = this.calm ? '' : `translateY(${((1 - a) * 108).toFixed(1)}%)`; }); this.head.style.opacity = (this.calm ? come : 1) * (1 - soft(gone)); this.head.style.transform = this.calm ? '' : `translateY(${(-gone * 46).toFixed(1)}px)`; this.head.style.visibility = gone < 1 && come > 0 ? 'visible' : 'hidden'; }
    // the thread grows with the way
    const next = this.parts[k + 1]?.first ?? n, from = k < 0 ? 0 : p.first, a = k < 0 ? 0 : this.at(k), b = k + 1 < this.parts.length ? this.at(k + 1) : 1, done = a + (b - a) * clamp((s - from) / Math.max(1, next - from)); this.way[1].setAttribute('stroke-dashoffset', 1 - done);
    const end = this.parts.at(-1)?.tie && n > 1 ? soft(clamp((s - (n - .75)) / .7)) : 0; if (end !== this.end) { this.end = end; document.body.classList.toggle('end', end > 0); }
    return end;
  }
}
