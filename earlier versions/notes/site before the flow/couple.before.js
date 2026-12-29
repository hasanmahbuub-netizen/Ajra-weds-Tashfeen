// Ajra and Tashfeen, walking a few steps ahead. They go when the visitor goes, wait when the visitor
// stops, turn round, and wave. Files: char/ajra.glb and char/tashfeen.glb (feet at the origin, facing -Z).
import * as T from 'three';
const LEAD = 4.6, SIDE = .36, clamp = T.MathUtils.clamp, turn = (a) => Math.atan2(Math.sin(a), Math.cos(a));
// where the light comes from in each version of a place, its colour, and the light of the air around
const LIGHT = {
  morning: [[-.2, .5, .8], '#ffe2b8', 1.7, '#c6cfe6', '#a08c7c', 1.5], falgun: [[.3, .7, .7], '#ffd9a0', 2.2, '#e8dcd8', '#a88a70', 1.5], boishakh: [[-.3, .8, .5], '#ffe6c4', 2.4, '#ece4dc', '#b89c84', 1.6],
  rain: [[.2, 1, .1], '#d8e4e0', .7, '#a9b9b6', '#5e6662', 1.5], fair: [[-.2, .6, .8], '#ffd29c', 2.3, '#e6d8da', '#a68870', 1.5], company: [[.5, .7, -.5], '#ffe0bc', 2.1, '#dcdfe8', '#a09080', 1.5],
  evening: [[.1, .9, .3], '#ffb66e', 1.5, '#8d7cc0', '#8a5238', 1.3], room: [[.4, .9, .3], '#fff1de', 1.3, '#e6e0d8', '#a89a8c', 1.6],
};
const shade = () => {   // soft shadow under the feet; it darkens the floor and leaves the rest of the picture alone
  const m = new T.ShaderMaterial({ transparent: true, depthWrite: false, blending: T.CustomBlending, blendSrc: T.ZeroFactor, blendDst: T.SrcColorFactor, blendSrcAlpha: T.ZeroFactor, blendDstAlpha: T.OneFactor, uniforms: { k: { value: .55 } }, polygonOffset: true, polygonOffsetFactor: -4, polygonOffsetUnits: -40,
    vertexShader: 'varying vec2 u; void main(){ u = uv * 2. - 1.; vec4 p = viewMatrix * modelMatrix * vec4(position, 1.); gl_Position = projectionMatrix * p; vec4 q = projectionMatrix * vec4(p.xyz * .97, 1.); gl_Position.z = q.z / q.w * gl_Position.w; }',
    fragmentShader: 'varying vec2 u; uniform float k; void main(){ float r = length(u), a = exp(-r * r * 5.) * smoothstep(1., .6, r); gl_FragColor = vec4(vec3(1. - k * a), 1.); }' });
  const s = new T.Mesh(new T.PlaneGeometry(1.15, .95).rotateX(-Math.PI / 2), m); s.position.y = .012; s.renderOrder = 3; return s;
};
function standin(h, c) {   // only for trying the walk before the real figures are here (?fake)
  const g = new T.Group(), m = (k) => new T.MeshStandardMaterial({ color: k, roughness: .8 }), b = new T.Mesh(new T.CapsuleGeometry(.2, h * .5, 6, 16), m(c)), d = new T.Mesh(new T.SphereGeometry(.17, 24, 16), m('#c58a63')), n = new T.Mesh(new T.SphereGeometry(.035), m('#222'));
  b.position.y = h * .45; d.position.y = h - .17; n.position.set(0, h - .16, -.17); g.add(b, d, n); return { scene: g, animations: [] };
}
class Figure {
  constructor(file, side) {
    this.root = new T.Group(); this.root.add(file.scene, shade()); this.side = side; this.yaw = null; this.now = null; this.clips = {};
    file.scene.traverse((o) => { if (o.isMesh) { o.frustumCulled = false; if (o.material.map) o.material.map.anisotropy = 4; } });
    this.mix = new T.AnimationMixer(file.scene); for (const c of file.animations) this.clips[c.name.toLowerCase().replace(/^.*[|.]/, '')] = this.mix.clipAction(c);
  }
  play(name, speed = 1) { const a = this.clips[name] ?? this.clips.idle; if (!a) return; if (a !== this.now) { a.reset().play(); if (this.now) a.crossFadeFrom(this.now, .45, true); this.now = a; } a.timeScale = speed; }
}
export class Couple {
  constructor(eye) { this.eye = eye; this.group = new T.Group(); this.state = new Map(); this.sun = new T.DirectionalLight('#fff', 2); this.sky = new T.HemisphereLight('#fff', '#888', 1.5); this.group.add(this.sun, this.sun.target, this.sky); }
  async open(fake, stride = 1.3) {
    this.stride = stride;
    const get = async (n) => { const r = await fetch(`char/${n}.glb`, { method: 'HEAD' }).catch(() => null); if (!r?.ok) return null; const { GLTFLoader } = await import('./node_modules/three/examples/jsm/loaders/GLTFLoader.js'); return new GLTFLoader().loadAsync(`char/${n}.glb`); };
    let a = null, t = null; if (fake) { a = standin(1.68, '#3f63b0'); t = standin(1.88, '#eeeae2'); } else [a, t] = await Promise.all([get('ajra'), get('tashfeen')]); if (!a || !t) return this;
    this.two = [new Figure(a, -1), new Figure(t, 1)]; this.two.forEach((f) => this.group.add(f.root)); this.eye.people = this.group; return this;
  }
  /** Once a frame, before the pictures: dt seconds, s where the visitor is, v how fast. */
  move(dt, v, calm) { if (!this.two) return; this.dt = dt; this.rest = Math.abs(v) > .06 ? 0 : (this.rest ?? 0) + dt; this.calm = calm; this.moved = false; for (const f of this.two) f.mix.update(dt); }
  /** Puts them into one part of the walk. track: { at(m) -> { pos, dir } } gives the place m metres along it, len its length. */
  place(part, here, cam) {
    if (!this.two) return; const tr = part.track; this.group.visible = !!tr; if (!tr) return;
    const st = this.state.get(part) ?? { u: here + LEAD, w: 0 }, old = st.u, want = Math.min(tr.len, part.quiet ? tr.len : here + LEAD); this.state.set(part, st);
    const vm = st.here === undefined ? 0 : clamp((here - st.here) / Math.max(this.dt, .004), -4, 4); st.here = here;   // they set off together with the visitor
    const go = clamp((want < tr.len ? vm : 0) + (want - st.u) * 1.7, -4, 4); st.w += (go - st.w) * (1 - Math.exp(-this.dt * 9)); if (this.calm || Math.abs(want - st.u) > 7) { st.u = want; st.w = 0; } else st.u += st.w * this.dt;
    const { pos, dir } = tr.at(st.u), way = Math.atan2(-dir.x, -dir.z), walking = Math.abs(st.w) > .16, r = this.rest;
    this.two.forEach((f) => {
      f.root.position.set(pos.x - dir.z * f.side * SIDE, pos.y, pos.z + dir.x * f.side * SIDE);
      const back = Math.atan2(-(cam.position.x - f.root.position.x), -(cam.position.z - f.root.position.z)), aim = walking ? way + (st.w < 0 ? Math.PI : 0) : r > .8 ? back - f.side * .12 : way; st.yaw ??= {};
      const y = st.yaw[f.side] ?? aim; f.root.rotation.y = st.yaw[f.side] = y + turn(aim - y) * (1 - Math.exp(-this.dt * 4.5));
      if (!this.moved) f.play(walking ? 'walk' : r > 2 && r % 14 < 4.6 && f.side === (Math.floor(r / 14) % 2 ? 1 : -1) ? 'wave' : r > 2 && r % 14 > 8 && r % 14 < 11 ? 'laugh' : 'idle', walking ? clamp(Math.abs(st.w) / this.stride, .6, 1.7) : 1);
    });
    this.moved = true;
    const [d, c, k, a, b, h] = LIGHT[part.air] ?? LIGHT.room; this.sun.position.set(...d); this.sun.color.set(c); this.sun.intensity = k * 1.55; this.sky.color.set(a); this.sky.groundColor.set(b); this.sky.intensity = h * 1.5;
  }
}
