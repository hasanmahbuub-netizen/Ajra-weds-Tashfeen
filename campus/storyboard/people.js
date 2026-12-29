// Ajra and Tashfeen for the storyboard: the finished figures and their own clips, played by time so that every moment can be shown again.
import * as T from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
const Y = new T.Vector3(0, 1, 0), a = new T.Vector3(), b = new T.Vector3(), c = new T.Vector3(), q = new T.Quaternion(), r = new T.Quaternion();
export const clamp = (x, l = 0, h = 1) => Math.min(h, Math.max(l, x)), soft = (x) => { x = clamp(x); return x * x * (3 - 2 * x); }, mix = (x, y, k) => x + (y - x) * k;
/** Turns a bone about an axis of the world, on top of its clip. */
function bend(bone, axis, angle) { bone.parent.getWorldQuaternion(q); r.setFromAxisAngle(axis, angle); bone.quaternion.premultiply(q.clone().invert().multiply(r).multiply(q)); bone.updateMatrixWorld(true); }
export class Person {
  constructor(gltf, name, paint) {
    this.name = name; this.root = new T.Group(); this.root.add(gltf.scene); this.bones = {}; this.faces = {}; const done = new Map();
    gltf.scene.traverse((o) => { if (o.isBone) this.bones[o.name] = o; if (!o.isMesh) return; o.frustumCulled = false; const f = /_face_([a-z]+)/.exec(o.name); o.castShadow = !f; if (f) (this.faces[f[1]] ??= []).push(o); if (paint) { if (!done.has(o.material)) done.set(o.material, paint(o.material)); o.material = done.get(o.material); } });
    this.mix = new T.AnimationMixer(gltf.scene); this.acts = {}; for (const k of gltf.animations) { const n = k.name.toLowerCase().replace(/^.*[|.]/, ''), A = this.acts[n] = this.mix.clipAction(k); A.play(); A.setEffectiveWeight(0); }
  }
  /** what: list of [clip, weight, seconds into it] */
  pose(what) { if (this.raw) for (const [o, r] of this.raw) o.quaternion.copy(r); for (const k in this.acts) this.acts[k].setEffectiveWeight(0); for (const [n, w, t] of what) { const A = this.acts[n]; if (!A) throw new Error('no clip ' + n); if (w <= 0) continue; A.setEffectiveWeight(w); A.time = ((t % A.getClip().duration) + A.getClip().duration) % A.getClip().duration; } this.mix.update(0); this.raw ??= Object.values(this.bones).map((o) => [o, new T.Quaternion()]); for (const [o, r] of this.raw) r.copy(o.quaternion); }   // what is bent on top of a clip must not add up from picture to picture
  put(x, y, z, yaw) { this.root.position.set(x, y, z); this.root.rotation.y = yaw; this.root.updateMatrixWorld(true); }
  /** Head and neck towards something; most = the furthest they turn. k = how much of it. */
  look(at, k = 1, most = 1) {
    if (k <= 0) return; const { head, neck, chest } = this.bones; this.root.updateMatrixWorld(true); head.getWorldPosition(a); b.copy(at).sub(a); const yaw = this.root.rotation.y, want = Math.atan2(-b.x, -b.z), d = clamp(Math.atan2(Math.sin(want - yaw), Math.cos(want - yaw)), -most, most) * k, up = clamp(Math.atan2(b.y, Math.hypot(b.x, b.z)), -.4, .4) * k;
    bend(chest, Y, d * .18); bend(neck, Y, d * .3); bend(head, Y, d * .5); c.set(Math.cos(yaw + d), 0, -Math.sin(yaw + d)); bend(head, c, up * .8);
  }
  /** Lean of the upper body: side (towards one's own left +) and forward, in radians. */
  lean(side, fwd = 0) { const yaw = this.root.rotation.y; this.root.updateMatrixWorld(true); if (side) { c.set(-Math.sin(yaw), 0, -Math.cos(yaw)); bend(this.bones.spine1, c, side); } if (fwd) { c.set(Math.cos(yaw), 0, -Math.sin(yaw)); bend(this.bones.spine1, c, -fwd); } }
  /** A hand to a point of the world, by shoulder and elbow. */
  reach(s, at, k = 1) { this.limb(this.bones['upperarm' + s], this.bones['forearm' + s], this.bones['hand' + s], at, k, -1); }
  /** The feet forward and down on the step where they rest: metres in front of the hips' place, and how far below the root. */
  feet(ahead, down = 0, k = 1) { if (k <= 0) return; this.root.updateMatrixWorld(true); const yaw = this.root.rotation.y; for (const s of ['L', 'R']) { const f = this.bones['foot' + s]; f.getWorldPosition(a); const keep = f.getWorldQuaternion(new T.Quaternion()), at = a.clone(); at.x -= Math.sin(yaw) * ahead; at.z -= Math.cos(yaw) * ahead; at.y -= down; this.limb(this.bones['thigh' + s], this.bones['shin' + s], f, at, k, 1); f.parent.getWorldQuaternion(q); f.quaternion.copy(q.invert().multiply(keep)); f.updateMatrixWorld(true); } }
  limb(A, B, C, at, k, way) {
    this.root.updateMatrixWorld(true); const p = A.getWorldPosition(new T.Vector3()), m = B.getWorldPosition(new T.Vector3()), e = C.getWorldPosition(new T.Vector3()), goal = e.clone().lerp(at, k), l1 = p.distanceTo(m), l2 = m.distanceTo(e), d = clamp(p.distanceTo(goal), Math.abs(l1 - l2) + .01, (l1 + l2) * .995);
    const dir = goal.clone().sub(p).normalize(), pole = m.clone().sub(p); pole.addScaledVector(dir, -pole.dot(dir)); if (way < 0) { pole.y -= .25; pole.addScaledVector(dir, -pole.dot(dir)); } pole.normalize(); const x = (l1 * l1 - l2 * l2 + d * d) / (2 * d), knee = p.clone().addScaledVector(dir, x).addScaledVector(pole, Math.sqrt(Math.max(0, l1 * l1 - x * x)));
    const turn = (bone, from, to) => { r.setFromUnitVectors(from.normalize(), to.normalize()); bone.parent.getWorldQuaternion(q); bone.quaternion.premultiply(q.clone().invert().multiply(r).multiply(q)); bone.updateMatrixWorld(true); };
    turn(A, m.clone().sub(p), knee.clone().sub(p)); B.getWorldPosition(m); C.getWorldPosition(e); turn(B, e.clone().sub(m), p.clone().addScaledVector(dir, d).sub(m));
  }
  /** Exactly one face; a blink every few seconds. */
  face(n, t) { const k = this.name === 'ajra' ? 0 : 1.7, blink = (t + k) % 4.3 < .13 && !/happy|laugh/.test(n); const f = blink ? 'blink' : n; for (const i in this.faces) for (const o of this.faces[i]) o.visible = i === f; }
}
export async function pair(paint) { const L = new GLTFLoader(), [x, y] = await Promise.all(['ajra', 'tashfeen'].map((n) => L.loadAsync(`/char/${n}.glb`))); return [new Person(x, 'ajra', paint), new Person(y, 'tashfeen', paint)]; }
/** Values at given times, joined by one flowing curve that begins and ends at rest. K: [[time, [numbers]], ...] */
export function flow(K, t) {
  const n = K.length, i = clamp(K.findLastIndex((k) => k[0] <= t), 0, n - 2), [t0, A] = K[i], [t1, B] = K[i + 1], h = t1 - t0, u = clamp((t - t0) / h);
  const slope = (j, d) => { if (j <= 0 || j >= n - 1) return 0; const [ta, x] = K[j - 1], [tb, y] = K[j], [tc, z] = K[j + 1], s0 = (y[d] - x[d]) / (tb - ta), s1 = (z[d] - y[d]) / (tc - tb), h0 = tb - ta, h1 = tc - tb; if (s0 * s1 <= 0) return 0; const w1 = 2 * h1 + h0, w2 = h1 + 2 * h0; return (w1 + w2) / (w1 / s0 + w2 / s1); };   // never swings past a value
  return A.map((x, d) => { const m0 = slope(i, d) * h, m1 = slope(i + 1, d) * h, u2 = u * u, u3 = u2 * u; return (2 * u3 - 3 * u2 + 1) * x + (u3 - 2 * u2 + u) * m0 + (3 * u2 - 2 * u3) * B[d] + (u3 - u2) * m1; });
}
