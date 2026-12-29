// Ajra and Tashfeen, walking a few steps ahead. They go when the visitor goes, wait when the visitor
// stops, turn round, and wave. Files: char/ajra.glb and char/tashfeen.glb (feet at the origin, facing -Z).
import * as T from 'three';
const LEAD = 4.6, SIDE = .33, clamp = T.MathUtils.clamp, turn = (a) => Math.atan2(Math.sin(a), Math.cos(a));
// where the light comes from in each version of a place, its colour, and the light of the air around
const GLOW = 1.5;
const LIGHT = {
  morning: [[-.2, .5, .8], '#ffe2b8', 1.7, '#c6cfe6', '#a08c7c', 1.5], falgun: [[.3, .7, .7], '#ffd9a0', 2.2, '#e8dcd8', '#a88a70', 1.5], boishakh: [[-.3, .8, .5], '#ffe6c4', 2.4, '#ece4dc', '#b89c84', 1.6],
  rain: [[.2, 1, .1], '#d8e4e0', .7, '#a9b9b6', '#5e6662', 1.5], fair: [[-.2, .6, .8], '#ffd29c', 2.3, '#e6d8da', '#a68870', 1.5], company: [[.5, .7, -.5], '#ffe0bc', 2.1, '#dcdfe8', '#a09080', 1.5],
  twilight: [[.1, .9, .3], '#f0b8c0', .8, '#c9b2e0', '#c08a78', 1.4],
  evening: [[.1, .9, .3], '#ffb66e', 1.5, '#8d7cc0', '#8a5238', 1.3], room: [[.4, .9, .3], '#fff1de', 1.3, '#e6e0d8', '#a89a8c', 1.6],
};
const shades = [], shade = () => {   // soft shadow under the feet; it darkens the floor and leaves the rest of the picture alone
  const m = new T.ShaderMaterial({ transparent: true, depthWrite: false, blending: T.CustomBlending, blendSrc: T.OneFactor, blendDst: T.OneMinusSrcAlphaFactor, blendSrcAlpha: T.ZeroFactor, blendDstAlpha: T.OneFactor, uniforms: { k: { value: .55 } }, polygonOffset: true, polygonOffsetFactor: -4, polygonOffsetUnits: -40,
    vertexShader: 'varying vec2 u; void main(){ u = uv * 2. - 1.; vec4 p = viewMatrix * modelMatrix * vec4(position, 1.); gl_Position = projectionMatrix * p; vec4 q = projectionMatrix * vec4(p.xyz * .97, 1.); gl_Position.z = q.z / q.w * gl_Position.w; }',
    fragmentShader: 'varying vec2 u; uniform float k; void main(){ float r = length(u), a = exp(-r * r * 5.) * smoothstep(1., .6, r); gl_FragColor = vec4(0., 0., 0., k * a); }' }); shades.push(m);
  const s = new T.Mesh(new T.PlaneGeometry(1.15, .95).rotateX(-Math.PI / 2), m); s.position.y = .012; s.renderOrder = 3; return s;
};
function standin(h, c) {   // only for trying the walk before the real figures are here (?fake)
  const g = new T.Group(), m = (k) => new T.MeshStandardMaterial({ color: k, roughness: .8 }), b = new T.Mesh(new T.CapsuleGeometry(.2, h * .5, 6, 16), m(c)), d = new T.Mesh(new T.SphereGeometry(.17, 24, 16), m('#c58a63')), n = new T.Mesh(new T.SphereGeometry(.035), m('#222'));
  b.position.y = h * .45; d.position.y = h - .17; n.position.set(0, h - .16, -.17); g.add(b, d, n); return { scene: g, animations: [] };
}
class Figure {
  constructor(file, side) {
    this.root = new T.Group(); this.root.add(file.scene, shade()); this.side = side; this.yaw = null; this.now = null; this.clips = {};
    file.scene.traverse((o) => { if (o.isMesh) { o.frustumCulled = false; if (o.material.map) o.material.map.anisotropy = 4;
      // the page keeps its colours as they look on screen, so the figures' light is rolled off softly and turned into that here
      o.material.onBeforeCompile = (m) => { m.fragmentShader = m.fragmentShader.replace('#include <colorspace_fragment>', 'vec3 c_ = 1. - exp(-gl_FragColor.rgb * 1.25); gl_FragColor.rgb = mix(c_ * 12.92, 1.055 * pow(c_, vec3(1. / 2.4)) - .055, step(.0031308, c_));'); }; } });
    this.mix = new T.AnimationMixer(file.scene); for (const c of file.animations) this.clips[c.name.toLowerCase().replace(/^.*[|.]/, '')] = this.mix.clipAction(c);
  }
  /** Exactly one face at a time; a blink every few seconds. */
  look(face, t) {
    if (!this.faces) { this.faces = {}; this.root.traverse((o) => { const m = /_face_([a-z]+)/.exec(o.name); if (m) { (this.faces[m[1]] ??= []).push(o); o.castShadow = false; } }); this.next = t + 2 + this.side; }
    if (t > this.next + .12) this.next = t + 2.8 + Math.random() * 2.4;
    const f = t > this.next && face !== 'happy' && face !== 'laugh' ? 'blink' : face; if (f === this.face) return; this.face = f;
    for (const k in this.faces) for (const o of this.faces[k]) o.visible = k === f;
  }
  play(name, speed = 1) { const a = this.clips[name] ?? this.clips.idle; if (!a) return; if (a !== this.now) { a.reset().play(); if (this.now) a.crossFadeFrom(this.now, .45, true); this.now = a; } a.timeScale = speed; }
  /** The pose at once, without a blend: at a door two rooms are drawn in one frame, and in one of them they sit. */
  snap(name) { const a = this.clips[name] ?? this.clips.idle; if (!a) return; for (const c of Object.values(this.clips)) if (c === a || c.isRunning()) { c.enabled = true; if (!c.isRunning()) c.play(); c.stopFading().stopWarping().setEffectiveWeight(c === a ? 1 : 0); } this.now = a; this.mix.update(0); }
}
export class Couple {
  constructor(eye) { this.eye = eye; this.group = new T.Group(); this.state = new Map(); this.sun = new T.DirectionalLight('#fff', 2); this.sky = new T.HemisphereLight('#fff', '#888', 1.5); this.group.add(this.sun, this.sun.target, this.sky); }
  async open(fake, stride = .977) {
    this.stride = stride;
    const get = async (n) => { const r = await fetch(`char/${n}.glb`, { method: 'HEAD' }).catch(() => null); if (!r?.ok) return null; const { GLTFLoader } = await import('./node_modules/three/examples/jsm/loaders/GLTFLoader.js'); return new GLTFLoader().loadAsync(`char/${n}.glb`); };
    let a = null, t = null; if (fake) { a = standin(1.68, '#3f63b0'); t = standin(1.88, '#eeeae2'); } else [a, t] = await Promise.all([get('ajra'), get('tashfeen')]); if (!a || !t) return this;
    this.two = [new Figure(a, 1), new Figure(t, -1)]; this.two.forEach((f) => this.group.add(f.root)); this.eye.people = this.group; return this;
  }
  /** Once a frame, before the pictures: dt seconds, s where the visitor is, v how fast. */
  move(dt, v, calm, between, seats) { if (!this.two) return; this.seats = seats; this.between = between; this.from = this.to_ = null; this.dt = dt; this.rest = Math.abs(v) > .06 ? 0 : (this.rest ?? 0) + dt; this.calm = calm; this.moved = false; for (const f of this.two) f.mix.update(dt); }
  /** In the hall they have taken their seats already and watch the screen; film: { on, low, tone, past }. */
  seat(part) {
    const F = this.film ?? { low: 0, tone: { x: .5, y: .5, z: .5 } }, t = performance.now() / 1000, c = t % 19, clip = F.past ? 'sit_wave' : F.on && c > 12 && c < 15 ? 'sit_laugh' : 'sit'; this.group.visible = true;
    this.two.forEach((f, i) => { const [x, y, z] = part.seats[i]; f.root.position.set(x, z, -y); f.root.rotation.y = Math.PI; if (this.seats) f.snap('sit'); if (!this.moved) { if (!this.seats) f.play(clip); f.look(F.past ? 'happy' : clip === 'sit_laugh' ? 'laugh' : F.on ? 'wonder' : 'smile', t); } });
    if (this.thread) { const U = this.thread.material.uniforms, [a, b] = part.seats; U.who.value.set((a[0] + b[0]) / 2, a[2], -(a[1] + b[1]) / 2); U.by.value.set(0, 0, 0); }
    this.moved = true; const k = F.low, L = LIGHT.room, W = new T.Color(L[1]).lerp(new T.Color(F.tone.x, F.tone.y, F.tone.z), k);   // the screen is their only lamp when the lights are down
    this.sun.position.set(...L[0]).lerp(new T.Vector3(0, .35, 1), k); this.sun.color.copy(W).convertSRGBToLinear(); this.sun.intensity = GLOW * (L[2] * (1 - k) * .55 + 1.1 * k); this.sky.color.set(L[3]).convertSRGBToLinear(); this.sky.groundColor.set(L[4]).convertSRGBToLinear(); this.sky.intensity = GLOW * L[5] * (.5 - .44 * k);
  }
  /** Puts them into one part of the walk. track: { at(m) -> { pos, dir } } gives the place m metres along it, len its length. */
  place(part, here, cam, yaw) {
    if (!this.two) return; if (part.seats) return this.seat(part); const tr = part.track; this.group.visible = !!tr; if (!tr) return;
    const st = this.state.get(part) ?? { u: here + LEAD, w: 0 }, old = st.u, want = Math.min(tr.len, part.quiet ? tr.len : here + LEAD); this.state.set(part, st);
    const vm = st.here === undefined ? 0 : clamp((here - st.here) / Math.max(this.dt, .004), -4, 4); st.here = here;   // they set off together with the visitor
    const go = clamp((want < tr.len ? vm : 0) + (want - st.u) * 1.7, -4, 4); st.w += (go - st.w) * (1 - Math.exp(-this.dt * 9)); if (this.calm || Math.abs(want - st.u) > 7) { st.u = want; st.w = 0; } else st.u += st.w * this.dt;
    const { pos, dir } = tr.at(st.u), way = Math.atan2(-dir.x, -dir.z), walking = Math.abs(st.w) > .16, r = this.rest;
    // seen from where one stands: how far, and how much to the side. They never leave the picture.
    const at = this.at ?? cam.position, ex = pos.x - at.x, ez = pos.z - at.z, half = Math.atan(Math.tan(cam.fov * Math.PI / 360) * cam.aspect), away = Math.max(part.quiet ? 0 : 2.7, Math.hypot(ex, ez)), most = Math.max(0, half * .72 - Math.atan(.6 / away)), side = clamp(turn(Math.atan2(ex, -ez) - yaw), -most, most);
    st.side = st.side === undefined || this.calm ? side : st.side + (side - st.side) * (1 - Math.exp(-this.dt * 5)); const px = at.x + Math.sin(yaw + st.side) * away, pz = at.z - Math.cos(yaw + st.side) * away;
    if (this.thread) { const U = this.thread.material.uniforms; U.who.value.set(px, pos.y, pz); U.by.value.set(px - pos.x, 0, pz - pos.z); } pos.x = px; pos.z = pz;
    // they turn as a pair, round the point between them, so Ajra stays on Tashfeen's right and their glances meet
    const back = Math.atan2(-(cam.position.x - pos.x), -(cam.position.z - pos.z)), aim = walking ? way + (st.w < 0 ? Math.PI : 0) : r > .8 ? back : way, y0 = st.yaw ?? aim, left = turn(aim - y0);
    const y = st.yaw = this.calm ? aim : y0 + clamp(left * (1 - Math.exp(-this.dt * 4)), -this.dt * 3.2, this.dt * 3.2), turning = Math.abs(left) > .5, c0 = r % 26, now = performance.now() / 1000;
    // on the steps they sit down
    const sit = part.seat && !this.between && !walking && !turning && st.u > tr.len - .12 && r > 1.2; st.k = clamp((st.k ?? 0) + (sit ? 1 : -1.6) * this.dt / .8, 0, 1); const down = st.k * st.k * (3 - 2 * st.k) * .5; pos.addScaledVector(dir, down);
    const clip = sit ? (c0 > 4 && c0 < 8 ? 'sit_wave' : c0 > 14 && c0 < 17 ? 'sit_laugh' : 'sit') : walking ? 'walk_together' : turning ? 'walk' : r < 1.6 ? 'idle' : c0 < 5.6 ? 'wave' : c0 < 10 ? 'idle' : c0 < 14 ? 'look_at_each_other' : c0 < 17 ? 'laugh' : 'idle';
    const face = clip.endsWith('wave') ? 'happy' : clip.endsWith('laugh') ? 'laugh' : clip === 'look_at_each_other' ? 'glance' : 'smile';
    this.two.forEach((f) => {
      f.root.position.set(pos.x + Math.cos(y) * f.side * SIDE, pos.y, pos.z - Math.sin(y) * f.side * SIDE); f.root.rotation.y = y;
      if (this.seats) f.snap(clip); if (!this.moved) { if (!this.seats) f.play(clip, walking ? clamp(Math.abs(st.w) / this.stride, .6, 2) : 1); f.look(face, now); }
    });
    this.moved = true;
    if (this.between && !this.seats) { const r = { side: st.side, away, up: pos.y - at.y, face: turn(y + yaw), air: part.air }; this.from = this.to_ ?? r; this.to_ = r; }
    this.light(part.air);
  }
  /** While one place turns into the next they stay on the screen: e goes from 0 to 1, v is where the eye is. */
  across(e, v) {
    if (!this.two || !this.from || !this.to_) return; const A = this.from, B = this.to_, mix = (a, b) => a + (b - a) * e, side = mix(A.side, B.side), away = mix(A.away, B.away), yaw = v.yaw + side, y = A.face + turn(B.face - A.face) * e - v.yaw, x = v.pos.x + Math.sin(yaw) * away, z = v.pos.z - Math.cos(yaw) * away;
    this.group.visible = true; for (const f of this.two) { f.root.position.set(x + Math.cos(y) * f.side * SIDE, v.pos.y + mix(A.up, B.up), z - Math.sin(y) * f.side * SIDE); f.root.rotation.y = y; }
    this.light(A.air); const s = this.sun, h = this.sky, k = [s.position.clone(), s.color.clone(), s.intensity, h.color.clone(), h.groundColor.clone(), h.intensity]; this.light(B.air);
    s.position.lerpVectors(k[0], s.position, e); s.color.lerpColors(k[1], s.color, e); s.intensity = mix(k[2], s.intensity); h.color.lerpColors(k[3], h.color, e); h.groundColor.lerpColors(k[4], h.groundColor, e); h.intensity = mix(k[5], h.intensity);
  }
  /** Their shadow darkens the floor in the picture, or is laid over it when they are drawn by themselves. */
  apart(on) { if (this.alone === on) return; this.alone = on; for (const m of shades) { m.blendSrcAlpha = on ? T.OneFactor : T.ZeroFactor; m.blendDstAlpha = on ? T.OneMinusSrcAlphaFactor : T.OneFactor; m.needsUpdate = true; } }
  light(kind) {
    const [d, c, k, a, b, h] = LIGHT[kind] ?? LIGHT.room; this.sun.position.set(...d); this.sun.color.set(c).convertSRGBToLinear(); this.sun.intensity = k * GLOW; this.sky.color.set(a).convertSRGBToLinear(); this.sky.groundColor.set(b).convertSRGBToLinear(); this.sky.intensity = h * GLOW;
  }
}
