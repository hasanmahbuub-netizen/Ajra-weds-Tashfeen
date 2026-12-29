// The worlds behind the diary's buttons.   const w = openWorld('morning', { from: {x,y,w,h}, onclose, sound })
// Three kinds: a place from Blender with paper figures in it (places), real photographs (reels), a piece of the painted film.
import { cut, draw, friend, PEOPLE, THING } from './figures.js';
const calm = matchMedia('(prefers-reduced-motion: reduce)').matches, pad = (v) => String(v).padStart(3, '0'), clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v)), mix = (a, b, t) => a + (b - a) * t, soft = (t) => { t = clamp(t); return t * t * (3 - 2 * t); }, wait = (ms) => new Promise((r) => setTimeout(r, calm ? Math.min(ms, 60) : ms));
const el = (tag, cls, html) => { const e = document.createElement(tag); if (cls) e.className = cls; if (html) e.innerHTML = html; return e; };
const CUT = [6, 105], file = (v) => typeof v === 'string' ? `worlds/${v}.jpg` : `${CUT.includes(v) ? 'diary' : 'photos'}/${pad(v)}.jpg`;   // CUT: only the cropped versions may be shown
let places = null; const marks = () => places ??= fetch('worlds/places.json').then((r) => r.json());

/** A still from Blender and one drawing over it, in the still's own measure. */
class Place {
  constructor(root, name) { this.root = root; this.name = name; this.actors = []; this.extra = []; this.alive = true; }
  async load() {
    const all = await marks(); this.tall = innerWidth / innerHeight < .8; const P = this.P = all[this.name + (this.tall ? '_t' : '')], [w, h] = P.size; this.w = w; this.h = h;
    this.img = el('img'); this.img.alt = ''; this.img.src = `worlds/${this.name}${this.tall ? '_t' : ''}.jpg`; this.box = el('div', 'stage'); this.box.innerHTML = `<svg viewBox="0 0 ${w} ${h}" preserveAspectRatio="xMidYMid slice" fill="none" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"></svg>`; this.box.prepend(this.img); this.svg = this.box.lastChild; this.root.append(this.box); await this.img.decode();
  }
  at(k) { const m = this.P.marks[k]; return m && [m[0] * this.w, m[1] * this.h]; }
  g(cls) { const g = document.createElementNS('http://www.w3.org/2000/svg', 'g'); if (cls) g.setAttribute('class', cls); this.svg.append(g); return g; }
  /** Somebody standing (or sitting) at a mark. tall: how many of the 100 units lie between the mark and the one above it. */
  actor(who, key, units = 100, pose = {}) { const a = this.at(key + '0'), b = this.at(key + '1'); if (!a || !b) return null; const q = { who, x: a[0], y: a[1], s: (a[1] - b[1]) / units, pose: { ...pose }, to: { ...pose }, held: {}, g: this.g(), on: true, seed: this.actors.length }; this.actors.push(q); return q; }
  /** What the window shows of the picture: left, top, right, bottom. */
  seen() { const k = Math.max(innerWidth / this.w, innerHeight / this.h), a = innerWidth / k / 2, b = innerHeight / k / 2; return [this.w / 2 - a, this.h / 2 - b, this.w / 2 + a, this.h / 2 + b]; }
  /** Steps back until the feet are in the window, and in from the sides. side: how many units somebody needs to each side. */
  back(list, low = .955, side = 19) { const [x0, y0, x1, y1] = this.seen(), eye = this.h * .5, floor = y0 + (y1 - y0) * low, k = Math.min(1, (floor - eye) / (Math.max(...list.map((q) => q.y)) - eye)); for (const q of list) { q.y = eye + (q.y - eye) * k; q.s *= k; q.x = clamp(q.x, x0 + side * q.s, x1 - side * q.s); q.on = true; } }
  move(a, to) { Object.assign(a.to, to); for (const k in to) a.pose[k] ??= 0; a.on = true; }
  paint(a, t) { a.g.setAttribute('transform', `translate(${a.x.toFixed(1)} ${a.y.toFixed(1)}) scale(${a.s.toFixed(3)})`); a.g.innerHTML = draw(a.who, a.pose, t + a.seed, a.held); }
  thing(name, x, y, s) { const g = this.g(); g.innerHTML = cut(THING[name], 5); const o = { g, x, y, s, r: 0, set() { g.setAttribute('transform', `translate(${this.x.toFixed(1)} ${this.y.toFixed(1)}) rotate(${this.r.toFixed(1)}) scale(${this.s.toFixed(3)})`); } }; o.set(); return o; }
  /** Drawn at twelve pictures a second, like a hand-made film. */
  run() { let last = 0; const f = (now) => { if (!this.alive) return; this.raf = requestAnimationFrame(f); if (now - last < 80) return; const dt = Math.min(.2, (now - last) / 1000); last = now; const t = now / 1000; this.tick?.(t, dt);
    for (const a of this.actors) { let busy = false; for (const k in a.to) { const d = a.to[k] - (a.pose[k] ?? 0); if (Math.abs(d) > .01) { a.pose[k] = (a.pose[k] ?? 0) + d * (1 - Math.exp(-dt * 11)); busy = true; } } const wink = !calm && (t + a.seed * 1.37) % 4.3 < .12; if (wink !== !!a.pose.blink) { a.pose.blink = wink ? 1 : 0; busy = true; } if (busy || a.on || a.live) { this.paint(a, calm ? 0 : t); a.on = false; } } }; this.raf = requestAnimationFrame(f); }
  /** Runs f(0..1) over some time. */
  over(ms, f) { return new Promise((ok) => { if (calm) { f(1); return ok(); } const t0 = performance.now(), step = () => { if (!this.alive) return ok(); const t = Math.min(1, (performance.now() - t0) / ms); f(t); t < 1 ? setTimeout(step, 33) : ok(); }; step(); }); }
  stop() { this.alive = false; cancelAnimationFrame(this.raf); }
}

const STAND = { lx: -14, ly: -42, rx: 14, ry: -42 };
const KIND = {
  // They come in from two sides and meet on the path.
  async morning(W) {
    const p = W.place = new Place(W.root, 'morning'); await p.load(); const a = p.actor(PEOPLE.ajra, 'a', 100, STAND), t = p.actor(PEOPLE.tashfeen, 't', 100, STAND), ax = a.x, tx = t.x, far = p.tall ? .27 : .24; let met = false; p.back([a, t], p.tall ? .84 : .855); a.live = t.live = !calm;
    const start = () => { a.x = p.w * (.5 - far); t.x = p.w * (.5 + far); p.move(a, { look: .9, stride: 0, mouth: 0, ...STAND }); p.move(t, { look: -.9, stride: 0, mouth: 0, ...STAND }); }; start(); p.run(); W.label('Walk up to each other');
    return async () => { if (met) { start(); met = false; W.label('Walk up to each other'); return; } const a0 = a.x, t0 = t.x; a.to.way = 1; t.to.way = -1; a.pose.way = 1; t.pose.way = -1; p.move(a, { stride: 12 }); p.move(t, { stride: 14 });
      await p.over(3600, (k) => { const e = soft(k); a.x = mix(a0, ax, e); t.x = mix(t0, tx, e); a.pose.step = a.to.step = e * 26; t.pose.step = t.to.step = e * 23 + 1; for (const q of [a, t]) q.pose.bob = q.to.bob = Math.abs(Math.sin(q.pose.step)) * 2 * (1 - k); a.on = t.on = true; });
      p.move(a, { stride: 0, mouth: 1, rx: 21, ry: -74, look: 1 }); p.move(t, { stride: 0, look: -1, lx: -22, ly: -76, tilt: -1 }); await wait(900); p.move(a, { rx: 14, ry: -44 }); p.move(t, { lx: -14, ly: -44, mouth: 1 }); met = true; W.label('Once more'); };
  },
  // All of us. Whoever is pressed puts a hand up.
  async classroom(W) {
    const p = W.place = new Place(W.root, 'classroom'); await p.load(); const G = '03', B = '04', row = (k) => +(k === 'HERO' ? 16 : k === 'EMPTY' ? 17 : k), names = Object.keys(p.P.marks).filter((k) => k.endsWith('_0')).map((k) => k.slice(0, -2)).filter((k) => { const m = p.P.marks[k + '_0'], q = p.P.marks[k + '_1']; return m && q && m[0] > .03 && m[0] < .97 && (k === G || k === B || (row(k) > 6 && row(k) < 25)); }).sort((a, b) => p.P.marks[a + '_0'][1] - p.P.marks[b + '_0'][1]);
    names.forEach((k, i) => { const f = friend(i); if (f.hair === PEOPLE.tashfeen.hair) { f.hair = 'short'; f.glasses = false; } const who = k === G ? PEOPLE.ajra : k === B ? PEOPLE.tashfeen : f, front = k === G || k === B, q = p.actor(who, k + '_', front ? 62 : 60, { sit: 1, look: ((i * 7) % 5 - 2) * .28, tilt: ((i * 3) % 5 - 2) * .3, lx: -11, ly: -40, rx: 11, ry: -40 }); q.k = k; if (front) { const [, y0, , y1] = p.seen(), low = y0 + (y1 - y0) * .84; q.y = Math.min(q.y, low); } }); p.svg.classList.add('touch');
    const up = async (q, ms = 1500) => { p.move(q, { rx: 21, ry: -112, mouth: 1 }); await wait(ms); p.move(q, { rx: 11, ry: -40, mouth: 0 }); };
    p.actors.forEach((q) => { q.g.style.cursor = 'pointer'; q.g.addEventListener('click', () => up(q)); }); const hero = p.actors.find((q) => q.k === G), other = p.actors.find((q) => q.k === B); if (hero && other) { const s = Math.sign(other.x - hero.x); hero.pose.look = hero.to.look = s * .8; other.pose.look = other.to.look = -s * .8; }
    p.run(); W.label('Throw the paper plane'); const plane = p.thing('plane', -400, -400, 6), seats = p.actors.filter((q) => q.y > p.h * .45 && q.x > p.w * .06 && q.x < p.w * .94); let from = other ?? seats[0], i = 0;
    return async () => { let to = seats[(i += 5) % seats.length]; if (to === from) to = seats[(i += 1) % seats.length]; const x0 = from.x + from.s * 12, y0 = from.y - from.s * 62, x1 = to.x + to.s * 14, y1 = to.y - to.s * 66, up0 = p.h * .2; p.move(from, { rx: 23, ry: -96 }); await wait(260); let px = x0, py = y0; const way = x1 < x0 ? -1 : 1;
      for (const q of p.actors) p.move(q, { look: clamp((x1 - q.x) / (p.w * .3), -1, 1) });
      await p.over(1700, (k) => { const e = mix(k, soft(k), .5), x = mix(x0, x1, e), y = mix(y0, y1, e) - Math.sin(e * Math.PI) * up0; plane.r = Math.atan2(y - py, (x - px) * way + .01) * 57.3 * way; plane.x = x; plane.y = y; plane.s = mix(from.s, to.s, e) * 1.15; px = x; py = y; plane.set(); if (way < 0) plane.g.setAttribute('transform', plane.g.getAttribute('transform') + ' scale(-1 1)'); });
      p.move(from, { rx: 11, ry: -40 }); from = to; up(to, 1300); };
  },
  // Gossip: they take turns, only in drawings.
  async gallery(W) {
    const p = W.place = new Place(W.root, 'gallery'); await p.load(); const rest = { sit: 1, lx: -11, ly: -38, rx: 11, ry: -38 }, a = p.actor(PEOPLE.ajra, 'a', 54, { ...rest, look: .8 }), t = p.actor(PEOPLE.tashfeen, 't', 54, { ...rest, look: -.8 }), TALK = [['a', 'cup', 'clock'], ['t', 'ball'], ['a', 'bow', 'note'], ['t', 'spider'], ['a', 'camera'], ['t', 'cup', 'cup'], ['a', 'heart']], b = p.g('bubble'); let i = 0; if (!p.tall) { p.back([a, t], .82); a.x = p.w * .345 - 21 * a.s; t.x = p.w * .345 + 21 * t.s; } else { a.x -= 2 * a.s; t.x += 4 * t.s; } a.live = t.live = !calm; p.run();
    const say = () => { const [who, ...what] = TALK[i++ % TALK.length], q = who === 'a' ? a : t, o = who === 'a' ? t : a, d = who === 'a' ? -1 : 1, s = q.s * 1.12, w = what.length > 1 ? 40 : 25;
      let cx = q.x + d * s * (p.tall ? 10 : 34), cy = q.y - s * 92; cx = clamp(cx, (w + 5) * s + p.w * .12, p.w * .88 - (w + 5) * s);
      const L = [[`M${-w} -2C${-w} -24 ${w} -24 ${w} -2C${w} 16 ${-w} 20 ${-w} -2Z`, '#26273a', 2.4, '#ffffff'], [`M${-d * 9} 11L${clamp((q.x - cx) / s - -d * 0, -w, w) * .8} ${p.tall ? 27 : 26}L${-d * 9 + 9} 11`, '#26273a', 2.4, '#ffffff']];
      b.innerHTML = cut([L[1], L[0]], 5) + what.map((k, n) => `<g transform="translate(${what.length > 1 ? n * 34 - 17 : 0} -3)">${THING[k].map(([d, c, w, f]) => `<path d="${d}" stroke="${c}" stroke-width="${w}" fill="${f || 'none'}"/>`).join('')}</g>`).join(''); b.setAttribute('transform', `translate(${cx} ${cy}) scale(${s})`); if (!calm) b.animate([{ opacity: 0 }, { opacity: 1 }], 200);
      p.move(q, { mouth: 1, lean: -d * .5, tilt: -d, [d < 0 ? 'rx' : 'lx']: -d * 20, [d < 0 ? 'ry' : 'ly']: -62 }); p.move(o, { mouth: 0, lean: d * .6, tilt: d * .8, lx: -11, ly: -38, rx: 11, ry: -38 }); setTimeout(() => { if (p.alive) p.move(o, { mouth: 1 }); }, 700); setTimeout(() => { if (p.alive) p.move(q, { mouth: 0, lx: -11, ly: -38, rx: 11, ry: -38 }); }, 1500); };
    say(); W.label('And then?'); return say;
  },
  // Tashfeen takes the pictures; what comes out of the camera are the real ones.
  async falgun(W) {
    const p = W.place = new Place(W.root, 'falgun'); await p.load(); const a = p.actor(PEOPLE.ajra, 'a', 100, { ...STAND, look: .8 }), t = p.actor(PEOPLE.tashfeen, 't', 100, { look: -.9, lx: -15, ly: -80, rx: -7, ry: -77, tilt: -.6 }); t.held = { l: THING.camera, size: .85 }; if (!p.tall) t.x = p.w * .622; p.back([t], p.tall ? .84 : .95); p.back([a], .84, 25); a.live = t.live = !calm; p.run();
    const flash = el('div', 'flash'), prints = el('div', 'prints'); W.root.append(flash, prints); W.label('Press the shutter'); const POSES = [{ lx: -24, ly: -84, rx: 15, ry: -50, tilt: 1, mouth: 1 }, { lx: -13, ly: -52, rx: 13, ry: -52, tilt: -1.4, mouth: 0 }, { lx: -23, ly: -96, rx: 23, ry: -96, tilt: 0, mouth: 1 }, { ...STAND, rx: 22, ry: -84, tilt: 1.4, mouth: 1 }], ALT = ['Ajra in yellow, marigolds round her wrist', 'Ajra in red', 'Ajra in red, smiling', 'Ajra in red under a blue sky']; let i = 0;
    return async () => { const k = i++ % 4; p.move(a, POSES[k]); await wait(420); if (!calm) flash.animate([{ opacity: 0 }, { opacity: .95, offset: .12 }, { opacity: 0 }], { duration: 520 }); W.sound?.touch('lift'); if (prints.children.length > 3) prints.firstChild.remove(); const f = el('figure', '', `<img src="worlds/falgun-${k + 1}.jpg" alt="${ALT[k]}">`); f.style.setProperty('--r', [-5, 3, -2, 6][k] + 'deg'); prints.append(f); await wait(1500); };
  },
  // One stall, two people.
  async boishakh(W) {
    const p = W.place = new Place(W.root, 'boishakh'); await p.load(); const a = p.actor(PEOPLE.ajra, 'a', 100, { ...STAND, look: -.8 }), t = p.actor(PEOPLE.tashfeen, 't', 100, { ...STAND, look: -.8 }); if (p.tall) { p.move(a, { look: .9 }); p.move(t, { look: -.9 }); } p.back([a, t], p.tall ? .8 : .95, p.tall ? 31 : 36); { const near = 44 * a.s; if (!p.tall) a.x = Math.min(a.x, t.x - near); } a.live = t.live = !calm; p.run(); const [cx, cy] = p.at('c'), GOODS = p.tall ? [['fan', a, 'r'], ['pot', t, 'l'], ['bangles', a, 'l'], ['horse', t, 'r']] : [['fan', a, 'l'], ['pot', t, 'r'], ['bangles', a, 'r'], ['horse', t, 'l']], X = { l: -20, r: 20 }, Y = -60; let i = 0; W.label('Pick something');
    return async () => { const n = i++ % 5; if (n === 4) { for (const q of [a, t]) { q.held = {}; p.move(q, { ...STAND, mouth: 0 }); } W.label('Pick something'); return; } const [what, q, h] = GOODS[n], th = p.thing(what, cx, cy, q.s * .6), x1 = q.x + X[h] * q.s, y1 = q.y + Y * q.s; for (const o of [a, t]) p.move(o, { look: o === q ? (p.tall ? (q === a ? .9 : -.9) : -.9) : clamp((q.x - o.x) / 100, -1, 1) }); p.move(q, { [h + 'x']: X[h], [h + 'y']: Y });
      await p.over(900, (k) => { const e = soft(k); th.x = mix(cx, x1, e); th.y = mix(cy, y1, e) - Math.sin(e * Math.PI) * p.h * .12; th.r = Math.sin(e * Math.PI) * -14; th.s = mix(q.s * .6, q.s * .9, e); th.set(); }); th.g.remove(); q.held = { ...q.held, [h]: THING[what], size: .9 }; q.on = true; p.move(q, { mouth: 1 }); setTimeout(() => p.alive && p.move(q, { mouth: 0 }), 1200); if (n === 3) W.label('Put it all back'); };
  },
  // The projector. They are on the slides.
  async hall(W) {
    const p = W.place = new Place(W.root, 'hall'); await p.load(); const c = ['tl', 'tr', 'br', 'bl'].map((k) => p.at(k)), [x, x2] = [Math.min, Math.max].map((f) => f(...c.map((q) => q[0]))), [y, y2] = [Math.min, Math.max].map((f) => f(...c.map((q) => q[1]))), w = x2 - x, h = y2 - y, S = [['109', .75, 'Our group', 'a team of two'], ['013', .75, 'The problem', 'one tie'], ['002', .75, 'The result', 'see figure 1'], ['229', 1.7777, 'Any questions?', '']], g = p.g(), id = 'scr'; let i = 0; p.svg.insertAdjacentHTML('afterbegin', `<defs><clipPath id="${id}"><rect x="${x}" y="${y}" width="${w}" height="${h}"/></clipPath><radialGradient id="beam"><stop offset=".55" stop-color="#fff" stop-opacity="0"/><stop offset="1" stop-color="#2a1a10" stop-opacity=".12"/></radialGradient><radialGradient id="spill"><stop offset="0" stop-color="#ffeccf" stop-opacity=".34"/><stop offset="1" stop-color="#ffeccf" stop-opacity="0"/></radialGradient></defs><ellipse cx="${x + w / 2}" cy="${y + h / 2}" rx="${w * 1.05}" ry="${h * 1.15}" fill="url(#spill)"/>`); g.setAttribute('clip-path', `url(#${id})`);
    const slide = ([n, r, a, b], k) => { const H = r > 1 ? h * .74 : h * .84, wd = H * r, top = r > 1 ? h * .06 : h * .08, left = r > 1 ? (w - wd) / 2 : w * .06; return `<rect x="${x}" y="${y}" width="${w + 1}" height="${h}" fill="#fdfaf3"/><image href="diary/${n}.jpg" x="${x + left}" y="${y + top}" width="${wd}" height="${H}" preserveAspectRatio="xMidYMid slice"/>` + (r > 1 ? `<text x="${x + w / 2}" y="${y + h * .94}" font-size="${h * .12}" text-anchor="middle" fill="#a81f2d">${a}</text>` : `<text x="${x + left + wd + w * .045}" y="${y + h * .42}" font-size="${h * .155}" fill="#a81f2d">${a}</text><text x="${x + left + wd + w * .045}" y="${y + h * .57}" font-size="${h * .1}" fill="#26273a">${b}</text><text x="${x + w * .95}" y="${y + h * .93}" font-size="${h * .06}" text-anchor="end" fill="#26273a" opacity=".6">${k + 1} of 4</text>`) + `<rect x="${x}" y="${y}" width="${w}" height="${h}" fill="url(#beam)"/>`; };
    const now = document.createElementNS('http://www.w3.org/2000/svg', 'g'), next = now.cloneNode(); g.append(now, next); now.innerHTML = slide(S[0], 0); await Promise.all(S.map(([n]) => { const m = new Image(); m.src = `diary/${n}.jpg`; return m.decode().catch(() => {}); })); W.label('Next slide');
    return async () => { i = (i + 1) % 4; next.innerHTML = slide(S[i], i); await p.over(520, (k) => next.setAttribute('transform', `translate(${w * (1 - soft(k))} 0)`)); now.innerHTML = next.innerHTML; next.innerHTML = ''; W.label(i === 3 ? 'From the top' : 'Next slide'); };
  },
  // The rain scene of the painted film. It clears up at the end.
  async rain(W) {
    const v = el('video', 'film'); Object.assign(v, { src: 'film/rain.mp4', muted: true, playsInline: true, preload: 'auto', poster: 'worlds/rain.jpg' }); v.setAttribute('aria-label', 'Two painted people wait under a yellow umbrella until the sky clears'); const back = el('img', 'blur'); back.src = 'worlds/rain.jpg'; back.alt = ''; W.root.append(back, v); W.label(''); v.onended = () => { if (!W.shutting) { W.label('Rain again'); W.sound?.place('morning'); } }; W.onshown = () => v.play().catch(() => W.label('Play')); W.onleave = () => v.pause();
    return () => { v.currentTime = 0; W.label(''); W.sound?.place('rain'); return v.play().catch(() => W.label('Play')); };
  },
  tea: (W) => reel(W, [['tea'], [323], [327, 105], [37], [102, 5], [331]], 'Pass it on'),
  everybody: (W) => reel(W, [[344], [343, 50], [17], [348], [47, 209], [15], [345], [298], [63]], 'Next picture'),
  // Every floor another mirror.
  async lift(W) {
    const L = [7, 6, 11, 372, 373], shaft = el('div', 'shaft', '<div class="cabin"></div><div class="door l"></div><div class="door r"></div><div class="lintel"><span></span></div>'), cabin = shaft.firstChild, num = shaft.querySelector('span'); W.root.append(shaft); let i = 0, open = false; num.textContent = '8'; const show = (n) => { cabin.innerHTML = `<img class="blur" src="${file(n)}" alt=""><img src="${file(n)}" alt="A mirror picture">`; return cabin.lastChild.decode().catch(() => {}); }; await show(L[0]); W.label('Press the button');
    return async () => { if (open) { shaft.classList.remove('open'); await wait(850); i = (i + 1) % L.length; const f = show(L[i]), to = 8 - i; await wait(350); num.textContent = to === 1 ? '1' : to; await Promise.all([f, wait(350)]); } W.sound?.touch('lift'); shaft.classList.add('open'); open = true; await wait(900); W.label(i === L.length - 1 ? 'Back to the top' : 'Next floor'); };
  },
  // Dark, then the lamps.
  async lights(W) {
    const R = await reel(W, [[3], [35], [83, 364], [369]], 'Next picture'), s = el('div', 'bulbs'), tall = innerWidth / innerHeight < .8, n = tall ? 9 : 19; let d = 'M-10 40', dots = '', x0 = -10; const P = (t, r) => { const u = (t * (tall ? 2 : 4)) % 1; return 4 + Math.sin(u * Math.PI) * (tall ? 74 : 52); };
    for (const r of [0]) { d = ''; for (let i = 0; i <= 80; i++) d += `${i ? 'L' : 'M'}${(i / 80 * 1000).toFixed(1)} ${P(i / 80 + r * .11, r).toFixed(1)}`; dots += `<path d="${d}" stroke="#1b1210" stroke-width="2.4"/>`; for (let i = 0; i < n; i++) { const t = (i + .5) / n; dots += `<g class="bulb" style="--i:${i * 2 + r}" transform="translate(${(t * 1000).toFixed(1)} ${(P(t + r * .11, r) + 9).toFixed(1)})"><circle r="17" class="halo"/><circle r="6.4" class="glass"/></g>`; } }
    s.innerHTML = `<svg viewBox="0 0 1000 220" preserveAspectRatio="xMidYMin ${tall ? 'slice' : 'meet'}" fill="none" aria-hidden="true">${dots}</svg>`; W.root.append(s); W.root.classList.add('dark'); let on = false; W.label('Switch them on');
    return async () => { if (on) return R(); on = true; W.root.classList.add('lit'); await wait(1500); W.label('Next picture'); };
  },
};

/** Real photographs, one large picture (or two upright ones) at a time. */
async function reel(W, list, label) {
  const tall = innerWidth / innerHeight < 1.05, L = tall ? list.flat().map((n) => [n]) : list, box = el('div', 'reel'); W.root.append(box); let i = 0; const make = async (s) => { const d = el('div', 'shot n' + s.length, `<img class="blur" src="${file(s[0])}" alt="">` + s.map((n) => `<img src="${file(n)}" alt="A photograph">`).join('')); await Promise.all([...d.children].map((m) => m.decode().catch(() => {}))); return d; }; let now = await make(L[0]), next = make(L[1 % L.length]); box.append(now); W.label(label);
  const go = async (d = 1) => { i = (i + d + L.length) % L.length; const n = d === 1 ? await next : await make(L[i]); const old = now; now = n; box.append(n); W.sound?.touch('page'); if (!calm) { old.animate([{ transform: 'none', opacity: 1 }, { transform: `translateX(${-7 * d}%) scale(.96)`, opacity: 0 }], { duration: 620, easing: 'cubic-bezier(.4,0,.2,1)', fill: 'forwards' }); await n.animate([{ transform: `translateX(${46 * d}%) rotate(${2 * d}deg)`, opacity: 0 }, { opacity: 1, offset: .4 }, { transform: 'none', opacity: 1 }], { duration: 680, easing: 'cubic-bezier(.2,.75,.2,1)' }).finished; } old.remove(); next = make(L[(i + 1) % L.length]); };
  W.back = () => go(-1); return () => go(1);
}

const AIR = { morning: 'morning', classroom: 'room', gallery: 'hallway', tea: 'canteen', lift: 'none', falgun: 'falgun', boishakh: 'boishakh', rain: 'rain', hall: 'audi', everybody: 'fair', lights: 'evening' };
export function openWorld(name, { from, title = '', onclose, sound } = {}) {
  const root = el('div', 'world'), bar = el('div', 'bar', '<button class="act"></button>'), leave = el('button', 'leave', 'Back to the diary'), act = bar.firstChild, off = new AbortController(), back = document.activeElement; root.id = 'world'; root.setAttribute('role', 'dialog'); root.setAttribute('aria-modal', 'true'); root.setAttribute('aria-label', title); root.dataset.name = name;
  const W = { root, sound, label(t) { act.textContent = t; act.hidden = !t; } }; let press = null, busy = false; const use = async (f) => { if (!f || busy || W.shutting) return; busy = true; root.classList.add('busy'); try { await f(); } finally { busy = false; root.classList.remove('busy'); } };
  const fly = (rev) => { if (calm || !from) return root.animate([{ opacity: 0 }, { opacity: 1 }], { duration: 200, direction: rev ? 'reverse' : 'normal', fill: 'both' }).finished; const w = innerWidth, h = innerHeight, k = Math.max(from.w / w, from.h / h), ix = (w - from.w / k) / 2, iy = (h - from.h / k) / 2; return root.animate([{ transform: `translate(${from.x + from.w / 2 - w * k / 2}px,${from.y + from.h / 2 - h * k / 2}px) scale(${k})`, clipPath: `inset(${iy}px ${ix}px round 6px)`, opacity: 0 }, { opacity: 1, offset: .16 }, { transform: 'none', clipPath: 'inset(0px 0px round 0px)', opacity: 1 }], { duration: rev ? 620 : 900, easing: rev ? 'cubic-bezier(.5,0,.6,.4)' : 'cubic-bezier(.3,.7,.15,1)', direction: rev ? 'reverse' : 'normal', fill: 'both' }).finished; };
  W.close = async () => { if (W.shutting) return; W.shutting = true; off.abort(); W.onleave?.(); root.classList.add('leaving'); sound?.place('room'); await fly(true).catch(() => {}); W.place?.stop(); root.remove(); back?.focus?.({ preventScroll: true }); onclose?.(); };
  document.body.append(root); root.style.visibility = 'hidden'; const on = (e, k, f, o) => e.addEventListener(k, f, { signal: off.signal, ...o });
  on(act, 'click', () => use(press)); on(leave, 'click', () => W.close()); on(window, 'keydown', (e) => { if (e.key === 'Escape') { e.preventDefault(); W.close(); } else if (e.key === 'ArrowRight' && !e.repeat) use(press); else if (e.key === 'ArrowLeft' && W.back) use(W.back); else if (e.key === 'Tab') { e.preventDefault(); const L = [leave, act].filter((b) => !b.hidden); L[(L.indexOf(document.activeElement) + 1) % L.length].focus(); } });
  on(window, 'resize', () => { if (W.place?.P && W.place.tall !== innerWidth / innerHeight < .8) W.close(); });   // a turned phone: back to the page, the figures stand for one shape
  let sx = null; on(root, 'pointerdown', (e) => { sx = [e.clientX, e.clientY]; }); on(root, 'pointerup', (e) => { if (!sx) return; const dx = e.clientX - sx[0], dy = e.clientY - sx[1]; sx = null; if (Math.abs(dx) > 45 && Math.abs(dx) > Math.abs(dy)) use(dx > 0 && W.back ? W.back : press); });
  W.ready = (async () => { try { press = await KIND[name](W); } catch (e) { console.error('This world did not open:', e); root.remove(); off.abort(); onclose?.(); return; } if (W.shutting) return; root.append(leave, bar); root.style.visibility = ''; sound?.place(AIR[name]); if (from !== null) await fly(false); if (W.shutting) return; root.getAnimations().forEach((a) => a.cancel()); root.classList.add('there'); act.focus({ preventScroll: true }); W.onshown?.(); })();
  W.press = () => use(press); return W;
}
