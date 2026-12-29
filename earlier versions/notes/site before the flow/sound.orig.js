// A quiet pad, made in the browser. Off until it is asked for.
export class Sound {
  constructor(quiet) { this.quiet = quiet; this.on = false; }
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
  set(t) { if (!this.on) return; const q = this.quiet, v = t > q[0] && t < q[1] ? 0 : 1; if (v !== this.v) { this.v = v; this.duck.gain.setTargetAtTime(v, this.c.currentTime, v ? 1.6 : .5); } }
}
