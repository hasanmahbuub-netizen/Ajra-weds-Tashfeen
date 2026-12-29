// Music for every section, and under it the sound of the place. Off until somebody touches the page (a browser allows no sound before that).
//   sound.scene('rain')       the piece of that section and what is heard around there, both crossfaded
//   sound.fetch('rain')       has the piece ready before one gets there
//   sound.toggle()            on or off; nothing is loaded or played before the first time
//   sound.touch('lift')       'lift', 'back' (a picture), 'page' (the notebook)
// The pieces: air/m-*.m4a, written and played by air/music.py. The places: air/make.py. Noise and sines, no recordings, nobody else's tune.
const at = (f) => new URL('air/' + f, import.meta.url);
const pick = (a) => a[Math.random() * a.length | 0], between = (a, b) => a + Math.random() * (b - a);
// bed: file and level. some: small sounds now and then: [set, which, seconds between, level, how wide]
const PLACES = {
  morning: { bed: ['morning', .30], some: [['birds', ['doel', 'bulbul', 'sparrow', 'sparrow', 'tailor'], [1.6, 6], .62, .8], ['birds', ['dove'], [11, 26], .5, .6], ['horns', ['horn'], [14, 38], .55, .7]] },
  falgun: { bed: ['morning', .20], some: [['birds', ['bulbul', 'sparrow', 'tailor', 'doel'], [2.5, 8], .5, .8], ['birds', ['koel'], [13, 27], .55, .6]] },
  boishakh: { bed: ['fair', .24], some: [['birds', ['sparrow', 'bulbul'], [7, 18], .35, .8]] },
  rain: { bed: ['rain', .52], some: [['thunder', ['far'], [28, 70], .6, .3]] },
  fair: { bed: ['fair', .42], some: [['birds', ['sparrow', 'bulbul'], [9, 22], .3, .8]] },
  company: { bed: ['fair', .22], some: [['birds', ['sparrow', 'doel'], [8, 20], .32, .8]] },
  canteen: { bed: ['canteen', .40], some: [['clatter', ['spoon', 'spoon', 'plate', 'glass'], [.7, 4.5], .55, .8]] },
  room: { bed: ['room', .50] },
  hallway: { bed: ['hallway', .55], some: [['walkers', ['walk'], [7, 18], .7, .3]] },
  audi: { bed: ['audi', .60], some: [['applause', ['hands'], [22, 48], .5, .1]] },
  twilight: { bed: ['evening', .2], some: [] },   // the bridge, almost silent
  evening: { bed: ['evening', .62], some: [['horns', ['horn'], [22, 55], .35, .7]] },
};
// what is heard around in each section, and how loud its piece is
const SECTIONS = { desk: ['room', .8], campus: ['morning', .95], classroom: ['room', .85], tea: ['canteen', .9], hall: ['audi', 1], expo: ['hallway', .85], rain: ['rain', .9], gallery: ['morning', .9], mirrors: ['none', .8], falgun: ['falgun', 1], boishakh: ['boishakh', 1], everybody: ['fair', 1], lights: ['evening', .95], wedding: ['none', 1] };
const AROUND = .42, SLIDE = 2.6;   // the place stays under the music; seconds from one piece to the next
const FADE = 3, LAP = 2.5, STEP = .2;
const BEATS = ['d..t..t.g.t...t.', 'd..t..t.g.tt..t.', 'd.t.d.t.g..t..t.', 'd..t..t.g.t.t.tt'];
const FLOOR = { rain: 'wet', room: 'tile', canteen: 'tile', hallway: 'tile', audi: 'tile', company: 'stone', twilight: 'tile', none: 'tile' };

export class Sound {
  constructor(quiet = [1e9, 1e9]) { this.quiet = quiet; this.on = false; this.kind = 'none'; this.scenes = new Set(); this.files = new Map(); this.lastStep = 0; }
  toggle() {
    this.on = !this.on;
    if (this.on && !this.c) { this.build(new (window.AudioContext || window.webkitAudioContext)()); document.addEventListener('visibilitychange', () => this.level()); this.timer = setInterval(() => this.fill(this.c.currentTime + 1.5), 500); this.load('touch').catch(() => {}); this.begin(this.kind); if (this.section) this.tune(this.section); }
    this.level(); return this.on;
  }
  /** Loud or silent, whichever the button and the tab ask for. Silent for a while means the whole thing sleeps. */
  level() {
    if (!this.c) return; const c = this.c, open = this.on && !document.hidden; clearTimeout(this.sleep); if (open) c.resume();
    this.out.gain.cancelScheduledValues(c.currentTime); this.out.gain.setTargetAtTime(open ? .95 : 0, c.currentTime, open ? .8 : document.hidden ? .15 : .5);
    if (!open) this.sleep = setTimeout(() => c.suspend(), document.hidden ? 1200 : 3500);
  }
  build(c) {
    this.c = c; this.out = c.createGain(); this.out.gain.value = 0; this.duck = c.createGain(); this.duck.gain.value = 1; this.around = c.createGain(); this.around.connect(this.out);
    this.around.gain.value = AROUND; this.duck.connect(this.out); this.out.connect(c.destination); this.zero = c.currentTime + .1;
  }
  /** The piece of a section. It runs round without a seam; the one before goes while it comes. */
  async tune(name) {
    if (!this.c || this.piece?.name === name) return; const want = this.piece = { name }; let b, L; try { this.lengths ??= await (await fetch(at('music.json'))).json(); b = await this.load('m-' + name); L = this.lengths[name]; } catch (e) { console.warn('music', e); return; }
    if (this.piece !== want) return; const c = this.c, now = c.currentTime; this.quieten(now); const s = c.createBufferSource(), g = c.createGain(); s.buffer = b; s.loop = true; s.loopStart = .1; s.loopEnd = .1 + L;
    g.gain.setValueAtTime(0, now); g.gain.linearRampToValueAtTime(SECTIONS[name][1], now + (this.old ? SLIDE * .8 : .6)); s.connect(g); g.connect(this.duck); s.start(now, .1); Object.assign(want, { s, g, from: now }); this.old = want;
  }
  quieten(now) { const o = this.old; if (!o) return; this.old = null; o.g.gain.cancelScheduledValues(now); const v = Math.min(1, (now - o.from) / (SLIDE * .8)) * SECTIONS[o.name][1]; o.g.gain.setValueAtTime(v, now); o.g.gain.linearRampToValueAtTime(0, now + SLIDE); o.s.stop(now + SLIDE + .1); o.s.onended = () => { o.g.disconnect(); for (const n of [...this.files.keys()]) if (n.startsWith('m-') && ![this.piece?.name, this.ahead, 'desk'].includes(n.slice(2))) this.files.delete(n); }; }
  scene(name) { this.section = name; this.place(SECTIONS[name][0]); if (this.c) this.tune(name); }
  fetch(name) { this.ahead = name; if (this.c && SECTIONS[name]) this.load('m-' + name).catch(() => {}); }
  set(t) { if (!this.on) return; const q = this.quiet, v = t > q[0] && t < q[1] ? 0 : 1; if (v !== this.v) { this.v = v; this.duck.gain.setTargetAtTime(v, this.c.currentTime, v ? 1.6 : .5); } }

  /* ---------- the place around ---------- */
  place(kind) { if (kind === this.kind) return; this.kind = kind; if (this.c) this.begin(kind); }
  load(name) {
    if (!this.files.has(name)) { const p = fetch(at(name + '.m4a')).then((r) => { if (!r.ok) throw new Error(`${name} ${r.status}`); return r.arrayBuffer(); }).then((b) => this.c.decodeAudioData(b)); p.catch(() => this.files.delete(name)); this.files.set(name, p); }
    return this.files.get(name);
  }
  async begin(kind) {
    const c = this.c, P = PLACES[kind], want = this.want = {}, names = P ? [P.bed[0], ...(P.some || []).map((s) => s[0]), ...(P.dhol ? ['dhol'] : [])] : []; let B = [];
    try { this.sets ??= await (await fetch(at('sets.json'))).json(); B = await Promise.all(names.map((n) => this.load(n))); } catch (e) { console.warn('sound', e); return; }
    if (this.want !== want) return; const now = c.currentTime;   // somebody walked on while it was loading
    for (const s of this.scenes) { if (s.end) continue; const g = s.g.gain, v = Math.min(1, (now - s.from) / FADE); g.cancelScheduledValues(now); g.setValueAtTime(v, now); g.linearRampToValueAtTime(0, now + FADE); s.end = now + FADE; }
    if (!P) return; const g = c.createGain(); g.connect(this.around); g.gain.setValueAtTime(0, now); g.gain.linearRampToValueAtTime(1, now + FADE);
    const S = { P, g, from: now, names, buf: Object.fromEntries(names.map((n, i) => [n, B[i]])), bed: now, offset: Math.random(), next: (P.some || []).map((s) => now + between(.5, 1) * s[2][0]), bar: Math.ceil((now - this.zero) / (16 * STEP)), rest: 1, last: {} };
    this.scenes.add(S); this.fill(now + 1.5);
  }
  /** Writes down everything that is to be heard before the given time. */
  fill(until) {
    const now = this.c.currentTime;
    for (const S of this.scenes) {
      if (S.end) { if (now > S.end + .2) { S.g.disconnect(); this.scenes.delete(S); const used = new Set(['touch', ...[...this.files.keys()].filter((n) => n.startsWith('m-')), ...[...this.scenes].flatMap((s) => s.names), ...(PLACES[this.kind] ? [PLACES[this.kind].bed[0], ...(PLACES[this.kind].some || []).map((s) => s[0]), 'dhol'] : [])]); for (const n of this.files.keys()) if (!used.has(n)) this.files.delete(n); } continue; }
      while (S.bed < until) this.lay(S);
      (S.P.some || []).forEach(([set, kinds, every, level, wide], i) => { while (S.next[i] < until) { const d = this.small(set, pick(kinds), Math.max(now, S.next[i]), level * between(.55, 1), between(-wide, wide), S.g, S.buf[set], between(.97, 1.03), S.last); S.next[i] += d + between(...every); } });
      if (S.P.dhol) while (this.zero + S.bar * 16 * STEP < until) this.beat(S);
    }
  }
  /** One length of a bed. The next one comes in over its end, from another spot, so there is no seam to hear. */
  lay(S) {
    const c = this.c, [name, level] = S.P.bed, b = S.buf[name], t = Math.max(S.bed, c.currentTime), first = t - S.from < .1, usable = b.duration - .3, skip = first ? S.offset * (usable - 14) : 0, d = usable - skip, s = c.createBufferSource(), g = c.createGain(), N = 33;
    s.buffer = b; const up = new Float32Array(N), dn = new Float32Array(N); for (let i = 0; i < N; i++) { up[i] = Math.sin(i / (N - 1) * Math.PI / 2) * level; dn[i] = Math.cos(i / (N - 1) * Math.PI / 2) * level; }
    if (first) g.gain.setValueAtTime(level, t); else { g.gain.setValueAtTime(0, t); g.gain.setValueCurveAtTime(up, t, LAP); } g.gain.setValueCurveAtTime(dn, t + d - LAP, LAP); s.connect(g); g.connect(S.g); s.start(t, .15 + skip, d); S.bed = t + d - LAP;
  }
  small(set, kind, t, level, pan, to, buf, rate = 1, last = {}) {
    const T = this.sets[set][kind], c = this.c; let i = Math.random() * T.length | 0; if (T.length > 1 && last[set + kind] === i) i = (i + 1) % T.length; last[set + kind] = i;   // never the same one twice running
    const [a, d] = T[i], s = c.createBufferSource(), g = c.createGain(), p = c.createStereoPanner?.(); s.buffer = buf; s.playbackRate.value = rate; g.gain.value = level; s.connect(g); if (p) { p.pan.value = pan; g.connect(p); p.connect(to); } else g.connect(to); s.start(t, a, d + .06); return d / rate;
  }
  beat(S) {   // a drum somewhere behind the buildings, on the beat of the pad, that plays a while and rests a while
    const t = this.zero + S.bar++ * 16 * STEP; if (--S.rest > 0) return; if (S.rest <= -6 && Math.random() < .4) { S.rest = 2 + (Math.random() * 3 | 0); return; }
    const soft = Math.min(1, .5 + -S.rest * .25);
    [...pick(BEATS)].forEach((k, i) => { if (k === '.') return; const q = t + i * STEP + between(0, .012) + (i % 2 ? .012 : 0); if (q > this.c.currentTime) this.small('dhol', { d: 'dha', g: 'ge', t: 'ta' }[k], q, S.P.dhol * soft * (i ? between(.55, .85) : 1), .22, S.g, S.buf.dhol, between(.985, 1.015), S.last); });
  }

  /* ---------- small touches ---------- */
  async quietly(kind, level, pan = 0, rate = 1) { if (!this.on || !this.c || document.hidden) return; try { const b = await this.load('touch'); this.sets ??= await (await fetch(at('sets.json'))).json(); if (this.on) this.small('touch', kind, this.c.currentTime, level, pan, this.out, b, rate, this.recent ??= {}); } catch {} }
  touch(kind) { if (kind in { lift: 1, back: 1, page: 1 }) this.quietly(kind, .8, 0, between(.95, 1.06)); }
  step(kind = this.kind) { const now = performance.now(); if (now - this.lastStep < 430) return; this.lastStep = now; this.foot = -(this.foot || 1); this.quietly(FLOOR[kind] ?? 'stone', between(.5, .75), this.foot * .12, between(.94, 1.06)); }
}
