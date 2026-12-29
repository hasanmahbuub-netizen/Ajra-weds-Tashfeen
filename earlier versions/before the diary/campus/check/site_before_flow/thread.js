// One red thread through the whole walk. It lies in the air a little ahead, always on the way to the next place.
import * as T from 'three';
const N = 420;
export class Thread extends T.Mesh {
  constructor() {
    const g = new T.BufferGeometry(), at = new Float32Array(N * 2 * 2), I = [];
    for (let i = 0; i < N; i++) { at.set([i / (N - 1), -1, i / (N - 1), 1], i * 4); if (i < N - 1) I.push(i * 2, i * 2 + 1, i * 2 + 2, i * 2 + 1, i * 2 + 3, i * 2 + 2); }
    g.setAttribute('at', new T.BufferAttribute(at, 2)); g.setAttribute('p', new T.BufferAttribute(new Float32Array(N * 6), 3)); g.setAttribute('q', new T.BufferAttribute(new Float32Array(N * 6), 3)); g.setAttribute('position', g.attributes.p); g.setIndex(I);
    super(g, new T.ShaderMaterial({ side: T.DoubleSide, uniforms: { t: { value: 0 }, long_: { value: 1 }, who: { value: new T.Vector3(0, -99, 0) }, by: { value: new T.Vector3() } },
      vertexShader: `attribute vec2 at; attribute vec3 p, q; uniform float t, long_; uniform vec3 who, by; varying float side, d, s;
        vec3 sway(vec3 a, float m){ float z = 1. - .94 * smoothstep(4., 11., distance(a, cameraPosition)); vec3 o = a; a.x += sin(m * .55 + t * .35) * .30 + sin(m * 1.7 - t * .5) * .07; a.y += sin(m * .8 + t * .45) * .13 + sin(m * 2.3 + t * .7) * .03; float n = distance(o.xz, who.xz); z *= smoothstep(.5, 2.6, n) * smoothstep(0., 2., long_ - m);   // it runs still between the two of them
          return mix(o, a, z) + by * exp(-n * n * .5); }
        void main(){ float m = at.x * long_; vec3 a = sway(p, m), b = sway(q, m + .05); vec4 A = viewMatrix * vec4(a, 1.), B = viewMatrix * vec4(b, 1.); vec2 n = normalize(vec2(-(B.y - A.y), B.x - A.x) + 1e-6);
          d = -A.z; s = m; side = at.y; A.xy += n * at.y * max(.0055, d * .0011); gl_Position = projectionMatrix * A; }`,
      fragmentShader: `varying float side, d, s; void main(){ if (d < .75) discard; float r = sqrt(1. - side * side * .9), ply = .86 + .14 * sin(s * 190. + side * 2.2); gl_FragColor = vec4(vec3(.80, .07, .10) * (.55 + .6 * r) * ply, 1.); }` }));
    this.frustumCulled = false; this.renderOrder = 1; this.of = null;
  }
  along(part, ST, t) {
    this.material.uniforms.t.value = t; const key = part.id + (part.left ? '+' : ''), sit = part.sit ? part.nodes.indexOf(part.sit) : -1; if (this.of === key) return; this.of = key;
    const done = (this.known ??= new Map()).get(key), A = this.geometry.attributes; if (done) { A.p.array.set(done.p); A.q.array.set(done.q); A.p.needsUpdate = A.q.needsUpdate = true; this.material.uniforms.long_.value = done.L; return; }   // at a door two threads take turns in every frame
    const tie = sit >= 0 && !part.left ? part.knot : part.tie; let at = (sit < 0 ? part.nodes : part.left ? part.nodes.slice(sit) : part.nodes.slice(0, sit + 1)).map((n) => part.P.at[n - 1].clone()); if (part.thread) at = part.thread.map((p) => new T.Vector3(...p)); at = at.filter((p, i) => !i || p.distanceTo(at[i - 1]) > .01);
    const a = at[0].clone().multiplyScalar(2).sub(at[1]), k = at.length - 1, b = at[k].clone().multiplyScalar(2).sub(at[k - 1]), on = b.clone().sub(at[k]).normalize();
    const end = tie ? new T.Vector3(...tie) : at[k].clone().addScaledVector(on, 9); const c = new T.CatmullRomCurve3([a, ...at, ...(tie ? [end] : [b, end])], false, 'centripetal'), L = c.getLength();
    const p = this.geometry.attributes.p, q = this.geometry.attributes.q, v = new T.Vector3(), w = new T.Vector3();
    for (let i = 0; i < N; i++) { const u = i / (N - 1); c.getPointAt(u, v); c.getPointAt(Math.min(1, u + .05 / L), w); if (u >= 1) { c.getPointAt(1 - .05 / L, w); w.sub(v).multiplyScalar(-1).add(v); } for (const e of [0, 1]) { p.setXYZ(i * 2 + e, v.x, v.y - .62, v.z); q.setXYZ(i * 2 + e, w.x, w.y - .62, w.z); } }
    p.needsUpdate = q.needsUpdate = true; this.material.uniforms.long_.value = L; this.known.set(key, { p: p.array.slice(), q: q.array.slice(), L });
  }
}
