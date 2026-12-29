// A quiet pad, made in the browser. Off until it is asked for.
export class Sound {
  constructor() { this.on = false; }
  toggle() {
    this.on = !this.on;
    if (this.on && !this.c) this.build();
    if (this.c) { this.c.resume(); this.out.gain.setTargetAtTime(this.on ? .5 : 0, this.c.currentTime, .8); }
    return this.on;
  }
  build() {
    const c = this.c = new (window.AudioContext || window.webkitAudioContext)();
    this.out = c.createGain(); this.out.gain.value = 0; this.duck = c.createGain(); this.duck.gain.value = 1;
    const len = 3.6 * c.sampleRate, ir = c.createBuffer(2, len, c.sampleRate);
    for (let ch = 0; ch < 2; ch++) { const d = ir.getChannelData(ch); for (let i = 0; i < len; i++) d[i] = (Math.random() * 2 - 1) * (1 - i / len) ** 2.6; }
    const verb = c.createConvolver(); verb.buffer = ir; const wet = c.createGain(); wet.gain.value = .55;
    this.low = c.createBiquadFilter(); this.low.type = 'lowpass'; this.low.frequency.value = 900;
    this.low.connect(this.duck); this.low.connect(verb); verb.connect(wet); wet.connect(this.duck); this.duck.connect(this.out); this.out.connect(c.destination);
    this.next = c.currentTime + .1; this.bar = 0; this.timer = setInterval(() => this.fill(), 500); this.fill();
  }
  note(f, t, d, g, type = 'sine') {
    const c = this.c, o = c.createOscillator(), a = c.createGain(); o.type = type; o.frequency.value = f; o.detune.value = Math.random() * 8 - 4;
    a.gain.setValueAtTime(0, t); a.gain.linearRampToValueAtTime(g, t + d * .35); a.gain.linearRampToValueAtTime(0, t + d); o.connect(a); a.connect(this.low); o.start(t); o.stop(t + d + .1);
  }
  key(f, t, g) {
    const c = this.c; for (const [m, v] of [[1, 1], [2, .28], [3, .07]]) { const o = c.createOscillator(), a = c.createGain(); o.frequency.value = f * m; a.gain.setValueAtTime(0, t); a.gain.linearRampToValueAtTime(g * v, t + .012); a.gain.exponentialRampToValueAtTime(.0001, t + 3.2 / m); o.connect(a); a.connect(this.low); o.start(t); o.stop(t + 3.4); }
  }
  fill() {
    const hz = n => 440 * 2 ** ((n - 69) / 12), CH = [[50, 57, 62, 66, 69], [47, 54, 59, 62, 69], [43, 55, 59, 62, 66], [45, 52, 57, 61, 64]], MEL = [[78, 0, 76, 74], [73, 0, 74, 0], [71, 74, 0, 78], [76, 0, 73, 0]];
    while (this.next < this.c.currentTime + 1.5) {
      const b = this.bar++ % 4, t = this.next, L = 6.4;
      CH[b].forEach((n, i) => { this.note(hz(n), t, L * 1.5, i ? .035 : .07, i > 2 ? 'triangle' : 'sine'); });
      MEL[b].forEach((n, i) => { if (n && (this.bar > 4 || i === 0)) this.key(hz(n), t + i * L / 4 + Math.random() * .03, .075); });
      this.next += L;
    }
  }
  // the places: birds in the morning, a pen in the classrooms, steps on the bridge, wind in the sky, crickets at night
  hiss(t, d, g, f, q = 1) {
    const c = this.c, s = c.createBufferSource(), b = c.createBiquadFilter(), a = c.createGain(); s.buffer = this.air; s.loop = true; b.type = 'bandpass'; b.frequency.value = f; b.Q.value = q;
    a.gain.setValueAtTime(0, t); a.gain.linearRampToValueAtTime(g, t + d * .2); a.gain.linearRampToValueAtTime(0, t + d); s.connect(b); b.connect(a); a.connect(this.near); s.start(t, Math.random() * 1.5); s.stop(t + d + .05);
  }
  sweep(t, d, f0, f1, g) { const c = this.c, o = c.createOscillator(), a = c.createGain(); o.frequency.setValueAtTime(f0, t); o.frequency.exponentialRampToValueAtTime(f1, t + d); a.gain.setValueAtTime(0, t); a.gain.linearRampToValueAtTime(g, t + d * .3); a.gain.linearRampToValueAtTime(0, t + d); o.connect(a); a.connect(this.near); o.start(t); o.stop(t + d + .05); }
  at(p) {
    if (!this.on) return; const c = this.c, now = c.currentTime;
    if (!this.near) {
      this.near = c.createGain(); this.near.connect(this.out); this.air = c.createBuffer(1, 2 * c.sampleRate, c.sampleRate); const d = this.air.getChannelData(0); for (let i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1;
      const s = c.createBufferSource(), f = c.createBiquadFilter(); s.buffer = this.air; s.loop = true; f.type = 'lowpass'; f.frequency.value = 420; this.wind = c.createGain(); this.wind.gain.value = 0; s.connect(f); f.connect(this.wind); this.wind.connect(this.near); s.start(); this.soon = now;
    }
    const sky = Math.max(0, 1 - Math.abs(p - 975) / 75), open = p < 195 || p > 1040 ? .12 : 0; this.wind.gain.setTargetAtTime(.02 + open * .25 + sky * .3, now, .4);
    const step = Math.floor(p / 14); if (step !== this.step && p > 752 && p < 850) this.hiss(now, .09, .16, 190 + Math.random() * 60, .8); this.step = step;
    if (now < this.soon) return;
    if (p < 190) { const f = 2600 + Math.random() * 1400, n = 2 + Math.random() * 3 | 0; for (let i = 0; i < n; i++) this.sweep(now + i * .13, .09, f * (1 + Math.random() * .1), f * 1.35, .012); this.soon = now + 1.2 + Math.random() * 2.6; }
    else if ((p > 225 && p < 262) || (p > 450 && p < 496)) { for (let i = 0; i < 4; i++) this.hiss(now + i * .16, .12, .05, 3200 + Math.random() * 900, 1.4); this.soon = now + .8 + Math.random() * .5; }
    else if (p > 1050) { for (let i = 0; i < 6; i++) this.sweep(now + i * .055, .035, 4300, 4350, .0055); this.soon = now + .9 + Math.random() * .7; }
    else this.soon = now + .3;
  }
}
