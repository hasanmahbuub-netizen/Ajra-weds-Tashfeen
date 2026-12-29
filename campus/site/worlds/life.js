// Marigold and red petals on the air of the plaza; dust in the light of the rooms.
import * as T from 'three';
const N = 220; let mesh, U;
export const petals = {
  place(id, eye, calm) {
    eye.life.clear(); if (calm) return; const out = id.startsWith('plaza');
    if (!mesh) {
      const g = new T.InstancedBufferGeometry(); const q = new T.PlaneGeometry(1, 1, 1, 1); g.index = q.index; g.attributes.position = q.attributes.position; g.attributes.uv = q.attributes.uv; g.instanceCount = N;
      g.setAttribute('seed', new T.InstancedBufferAttribute(new Float32Array(Array.from({ length: N * 4 }, () => Math.random())), 4)); U = { t: { value: 0 }, c: { value: new T.Vector3() }, out: { value: 1 } };
      mesh = new T.Mesh(g, new T.ShaderMaterial({ uniforms: U, side: T.DoubleSide, vertexShader: `attribute vec4 seed; uniform float t; uniform vec3 c; varying vec2 u; varying vec3 k; varying float s;
        void main(){ u = uv; vec3 B = vec3(16., 7., 16.); vec3 p = seed.xyz * B; p.y -= t * (.32 + seed.w * .3); p.x += t * .35 + sin(t * (.5 + seed.w) + seed.x * 6.3) * .5; p.z += cos(t * (.4 + seed.y) + seed.z * 6.3) * .5;
          p = mod(p - c, B) - B * .5; float near = smoothstep(.9, 1.8, length(p)) * smoothstep(8., 6., length(p.xz)); p += c; float a = t * (1.2 + seed.y * 2.) + seed.x * 9., b = t * (.8 + seed.z * 1.6);
          vec3 v = position * (.045 + seed.w * .03) * near; v.yz = mat2(cos(a), -sin(a), sin(a), cos(a)) * v.yz; v.xz = mat2(cos(b), -sin(b), sin(b), cos(b)) * v.xz; s = .78 + .22 * abs(sin(a));
          k = seed.y < .5 ? vec3(.98, .68, .12) : seed.y < .8 ? vec3(.95, .42, .10) : vec3(.80, .12, .16); gl_Position = projectionMatrix * viewMatrix * vec4(p + v, 1.); }`,
        fragmentShader: `varying vec2 u; varying vec3 k; varying float s; void main(){ vec2 q = u * 2. - 1.; float r = length(q * vec2(1.25, 1.) + vec2(0., .12 * q.x * q.x)); if (r > .92 - .25 * q.y * q.y * step(0., q.y)) discard; gl_FragColor = vec4(k * s * (.8 + .25 * u.y), 1.); }` })); mesh.frustumCulled = false;
    }
    if (out) eye.life.add(mesh);
  },
  move(t, cam) { if (U) { U.t.value = t; U.c.value.copy(cam.position); } },
};

/* ---------- the air of each place ----------
   air.set(kind, eye, calm) once when the place or its time changes; air.move(t, cam, amount) every frame before eye.draw.
   Everything is drawn in meters among the depth of the pictures. It finds the floor, the roofs and the tents by itself
   from the depth mesh it is drawn with, so rain and petals stay out of the tents and rings lie on the real floor. */

const HEAD = /* glsl */`
attribute vec4 seed; uniform float t, amt, floorY, px; uniform vec3 c; uniform vec4 field; uniform sampler2D roof;
vec2 h2(vec2 p){ vec3 q = fract(vec3(p.xyx) * vec3(.1031, .1030, .0973)); q += dot(q, q.yzx + 33.33); return fract((q.xx + q.yz) * q.zy); }
vec4 over(vec3 p){ vec2 q = (p.xz - field.xy) / field.z; return all(lessThan(abs(q - .5), vec2(.49))) ? texture2D(roof, q) : vec4(0.); }   // r: roof above here, g: this is floor
float open_(vec3 p){ float r = over(p).r * 25.5; return r < .5 ? 1. : smoothstep(r - .5, r, p.y - floorY); }
float here(){ return smoothstep(0., .25, amt - seed.w * .75); }   // they come one after another
vec3 lift(vec3 p){ return cameraPosition + (p - cameraPosition) * .97; }
/* falls through a box that goes along with the eye; every time it starts again it starts somewhere else */
vec3 fall(vec3 B, float v, vec2 wind, out float edge){
  float lo = max(floorY - .5, c.y - 4.5), y = seed.y * B.y * 7. - t * v, n = floor((y - lo) / B.y); y -= n * B.y;
  vec2 q = (seed.xz + h2(vec2(n + 7., seed.x * 911. + seed.z * 337.))) * B.xz + wind * t;
  vec2 d = mod(q - c.xz, B.xz) - B.xz * .5; edge = smoothstep(.5, .4, length(d) / B.x) * smoothstep(0., .5, y - lo) * smoothstep(0., .8, lo + B.y - y);
  return vec3(d.x + c.x, y, d.y + c.z);
}`;
const common = { t: { value: 0 }, c: { value: new T.Vector3() }, floorY: { value: 0 }, px: { value: 700 }, field: { value: new T.Vector4(0, 0, 1, 0) }, roof: { value: null }, far: { value: null }, eyeAt: { value: new T.Vector3() } };
const quad = (n, seg) => {
  const g = new T.InstancedBufferGeometry(), q = new T.PlaneGeometry(2, 2, seg, seg); g.index = q.index; g.attributes.position = q.attributes.position; g.instanceCount = n;
  g.setAttribute('seed', new T.InstancedBufferAttribute(Float32Array.from({ length: n * 4 }, Math.random), 4)); return g;
};
/** One kind of thing in the air. The alpha of the picture below is kept: the eye uses it to know where it can see. */
function layer(n, seg, uniforms, vert, frag, glow) {
  const m = new T.ShaderMaterial({ uniforms: { ...common, amt: { value: 0 }, ...uniforms }, side: T.DoubleSide, transparent: true, depthWrite: false,
    blending: T.CustomBlending, blendSrc: T.SrcAlphaFactor, blendDst: glow ? T.OneFactor : T.OneMinusSrcAlphaFactor, blendSrcAlpha: T.ZeroFactor, blendDstAlpha: T.OneFactor,
    vertexShader: HEAD + vert, fragmentShader: frag });
  const mesh = new T.Mesh(quad(n, seg), m); mesh.frustumCulled = false; return mesh;
}
const v3 = (h) => new T.Vector3((h >> 16) / 255, (h >> 8 & 255) / 255, (h & 255) / 255);
const GONE = 'gl_Position = vec4(2., 2., 2., 1.);';

/* ---------- leaves, petals, paper: falling, and lying where they fell ---------- */
const SHAPE = {   // distance inside the outline, and the color there; q goes from -1 to 1, tip up
  leaf: `float w = .60 * pow(max(0., 1. - q.y * q.y), .8) * (1. - .28 * q.y); d = w - abs(q.x); float rib = smoothstep(.05, .0, abs(q.x)) + .5 * smoothstep(.12, 0., abs(fract((q.y - abs(q.x) * .8) * 3.5) - .5)); k = col * (.88 + .16 * rib) * (1. - .25 * smoothstep(.12, 0., d) * vS.x);`,
  marigold: `float w = .30 + .46 * smoothstep(-1., .35, q.y); float top = .80 + .06 * sin(q.x * 13. + vS.x * 20.) - .55 * q.x * q.x; d = min(w - abs(q.x) - .3 * smoothstep(-.4, -1., q.y), min(top - q.y, q.y + .96)); k = mix(col * vec3(.92, .72, .6), col * vec3(1.03, 1.12, 1.3), smoothstep(-.9, .7, q.y)) * (.94 + .07 * sin(q.x * 24.));`,
  palash: `float x = q.x + .34 * q.y * q.y - .16; float w = .40 * pow(max(0., 1. - q.y * q.y), .62) * (1. - .2 * q.y); d = w - abs(x); k = mix(col, col * vec3(1.06, 1.45, 1.5), smoothstep(-.1, .34, x) * .55) * (.95 + .05 * sin(x * 40.));`,
  paper: `vec2 p = q + vec2(q.y * (vS.x - .5) * .35, q.x * (vS.y - .5) * .3); d = min(.62 + .2 * vS.y - abs(p.x), .86 - abs(p.y)) + .025 * sin(q.y * 9. + vS.x * 30.) * sin(q.x * 7.); k = col * (.97 + .05 * step(0., p.x + p.y * .3));`,
  confetti: `d = vS.x < .3 ? .78 - length(q) : min(.5 - abs(q.x), .85 - abs(q.y)); k = col;`,
};
const shapeFrag = (s, lying) => `varying vec2 vQ; varying vec4 vS; varying vec3 vK; varying float vA, vL, vB;
float outline(vec2 q, vec3 col, out vec3 k){ float d; ${SHAPE[s]} return d; }
void main(){ vec3 k, n; vec2 q = vQ${lying ? ' * 1.5' : ''}; float d = outline(q, vK, k), f = fwidth(d) * .75 + 1e-4 + vB, a = smoothstep(-f, f, d);
  ${lying ? `float sh = smoothstep(-.42, .22, outline(q + vec2(.16, -.2), vK, n)) * .34; float o = a + sh * (1. - a); gl_FragColor = vec4(k * vL * a / max(o, .001), o * vA);` : 'gl_FragColor = vec4(k * vL, a * vA);'} if (gl_FragColor.a < .004) discard; }`;
const flakes = (s, n, o) => layer(n, 4, { size: { value: new T.Vector2(...o.size) }, speed: { value: new T.Vector2(...o.speed) }, k1: { value: v3(o.colors[0]) }, k2: { value: v3(o.colors[1]) }, k3: { value: v3(o.colors[2]) }, wide: { value: o.wide || .8 }, wind: { value: new T.Vector2(...(o.wind || [.22, .1])) }, spin: { value: o.spin ?? .3 } }, `
varying vec2 vQ; varying vec4 vS; varying vec3 vK; varying float vA, vL, vB; uniform vec2 size, speed, wind; uniform vec3 k1, k2, k3; uniform float wide, spin;
void main(){
  vec2 r = h2(seed.xz * 517. + 3.), e = h2(seed.yw * 713. + 9.); float edge, v = mix(speed.x, speed.y, r.x);
  vec3 p = fall(vec3(14., 7.5, 14.), v, wind * (.6 + .8 * r.y), edge);
  // it slides on the air to one side, tips over, and slides back
  float w = mix(1.1, 2.3, e.x) * v / .6, a = w * t + seed.x * 40., g = sin(t * .23 + p.x * .12) * .5 + sin(t * .11 + 2.) * .5, sway = mix(.10, .30, e.y); vec2 h = vec2(cos(seed.z * 6.283 + t * .15), sin(seed.z * 6.283 + t * .15));
  p.xz += h * sin(a) * sway + vec2(g, g * .4) * .5; p.y += cos(a * 2.) * sway * .22;
  float d = distance(p, cameraPosition), A = here() * edge * smoothstep(.85, 1.7, d) * open_(p); if (A < .004) { ${GONE} return; }
  float tip = r.y > 1. - spin ? a * 1.3 : cos(a) * 1.05, z = .22 + .3 * e.x; vec3 q = vec3(position.x, position.y, z * position.x * position.x - z * .7 * position.y * position.y), N = normalize(vec3(-2. * z * position.x, 1.4 * z * position.y, 1.));
  float roll = seed.x * 6.283 + t * (e.y - .5) * 1.2; mat2 R = mat2(cos(roll), -sin(roll), sin(roll), cos(roll)); q.xy = R * (q.xy * vec2(wide, 1.)); N.xy = R * N.xy;
  float b = 1.35 + tip; mat2 X = mat2(cos(b), -sin(b), sin(b), cos(b)); q.yz = X * q.yz; N.yz = X * N.yz; mat2 Y = mat2(h.x, -h.y, h.y, h.x); q.xz = Y * q.xz; N.xz = Y * N.xz;
  float s = mix(size.x, size.y, e.y) * .5; p += q * s;
  vQ = position.xy; vS = vec4(r, e); vA = A; vK = e.x < .45 ? k1 : e.x < .8 ? k2 : k3; vK *= .9 + .18 * r.x; float l = dot(N, normalize(vec3(-.45, .8, .35))); vL = .66 + .30 * abs(l) + .10 * max(0., l); vB = .22 * smoothstep(2.2, .9, d);
  gl_Position = projectionMatrix * viewMatrix * vec4(p, 1.); }`, shapeFrag(s));
const lying = (s, n, o) => layer(n, 1, { size: { value: new T.Vector2(...o.size) }, k1: { value: v3(o.colors[0]) }, k2: { value: v3(o.colors[1]) }, k3: { value: v3(o.colors[2]) }, wide: { value: o.wide || .8 } }, `
varying vec2 vQ; varying vec4 vS; varying vec3 vK; varying float vA, vL, vB; uniform vec2 size; uniform vec3 k1, k2, k3; uniform float wide;
void main(){
  vec2 r = h2(seed.xz * 517. + 3.), e = h2(seed.yw * 713. + 9.), B = vec2(19.), q = seed.xz * B; q += (h2(floor(seed.xz * 5.) + 40.) - .5) * 1.6;   // a little gathered together
  vec2 d = mod(q - c.xz, B) - B * .5; vec3 p = vec3(c.x + d.x, floorY + .004, c.z + d.y); vec4 m = over(p); float A = here() * smoothstep(9.4, 6.5, length(d)) * smoothstep(.6, .95, m.g) * step(m.r, .02) * .95;
  if (A < .004) { ${GONE} return; } float a = seed.y * 6.283, s = mix(size.x, size.y, e.y) * .75; vec2 x = mat2(cos(a), -sin(a), sin(a), cos(a)) * (position.xy * vec2(wide, 1.) * s); p.xz += x;
  vQ = position.xy; vS = vec4(r, e); vA = A; vK = (e.x < .45 ? k1 : e.x < .8 ? k2 : k3) * (.84 + .16 * r.x); vL = .88; vB = 0.; gl_Position = projectionMatrix * viewMatrix * vec4(p, 1.); vec4 z = projectionMatrix * viewMatrix * vec4(lift(p), 1.); gl_Position.z = z.z / z.w * gl_Position.w; }`, shapeFrag(s, true));

/* ---------- mist ---------- */
let cloud;
function noise() {   // soft cloud that repeats without a seam
  if (cloud) return cloud; const S = 256, f = new Float32Array(S * S); let amp = .5;
  for (const n of [4, 8, 16, 32, 64]) {
    const g = Float32Array.from({ length: n * n }, Math.random), at = (x, y) => g[(y % n) * n + x % n];
    for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) { const u = x / S * n, v = y / S * n, i = u | 0, j = v | 0, a = u - i, b = v - j, p = a * a * (3 - 2 * a), q = b * b * (3 - 2 * b); f[y * S + x] += amp * ((at(i, j) * (1 - p) + at(i + 1, j) * p) * (1 - q) + (at(i, j + 1) * (1 - p) + at(i + 1, j + 1) * p) * q); }
    amp *= .5;
  }
  cloud = new T.DataTexture(Uint8Array.from(f, (v) => v / .97 * 255), S, S, T.RedFormat); cloud.wrapS = cloud.wrapT = T.RepeatWrapping; cloud.minFilter = cloud.magFilter = T.LinearFilter; cloud.needsUpdate = true; return cloud;
}
const mist = (n, o) => layer(n, 1, { cloud: { value: noise() }, col: { value: v3(o.color) }, thick: { value: o.thick }, tall: { value: o.tall }, flow: { value: o.flow || .16 } }, `
varying vec2 vQ, vO; varying vec3 vW; varying float vA; uniform float tall, flow;
void main(){
  vec2 r = h2(seed.xz * 517. + 3.), B = vec2(44.), q = seed.xz * B + vec2(flow, flow * .35) * t * (.6 + .8 * r.x), d = mod(q - c.xz, B) - B * .5; float l = length(d);
  float A = (1. - field.w) * here() * smoothstep(3.5, 9., l) * smoothstep(21.5, 15., l); if (A < .004) { ${GONE} return; }
  vec2 s = vec2(mix(4.5, 8., r.y), tall * mix(.7, 1.2, r.x)); vec3 p = vec3(c.x + d.x, floorY + s.y * .92, c.z + d.y); vec2 x = normalize(vec2(-d.y, d.x)); p.xz += x * position.x * s.x; p.y += position.y * s.y;
  vQ = position.xy; vW = p; vO = r * 9. + vec2(t * .006 * (1. + r.x), t * .002); vA = A; gl_Position = projectionMatrix * viewMatrix * vec4(p, 1.); }`,
`varying vec2 vQ, vO; varying vec3 vW; varying float vA; uniform sampler2D cloud, far; uniform vec3 col, eyeAt; uniform float thick, floorY;
void main(){ vec3 w = vW - eyeAt; float l = length(w), z = texture2D(far, vec2(atan(w.x, -w.z) / 6.28318531 + 1., acos(clamp(w.y / l, -1., 1.)) / 3.14159265)).r * 32., soft = z > 31.8 ? 1. : smoothstep(0., 2.4, z - l) * smoothstep(0., .5, vW.y - floorY + .1);   // thins out before it touches anything
  vec2 e = 1. - vQ * vQ; float n = texture2D(cloud, vQ * vec2(.21, .09) + vO).r * .65 + texture2D(cloud, vQ * vec2(.45, .2) - vO * 1.7).r * .35; gl_FragColor = vec4(col, soft * vA * thick * e.x * e.x * e.y * smoothstep(.28, .72, n)); }`);

/* ---------- dust, fireflies ---------- */
const dust = (n, o) => layer(n, 1, { col: { value: v3(o.color) }, bright: { value: o.bright }, shafts: { value: o.shafts ? 1 : 0 } }, `
varying vec2 vQ; varying float vA; uniform float bright, shafts;
void main(){
  vec2 r = h2(seed.xz * 517. + 3.), e = h2(seed.yw * 713. + 9.); vec3 B = vec3(7., 4., 7.), w = vec3(.03, -.012, .02) + (vec3(r, e.x) - .5) * .05, q = seed.xyz * B + w * t;
  q += vec3(sin(t * .31 + e.x * 20.), sin(t * .23 + r.x * 20.), cos(t * .27 + e.y * 20.)) * .09; vec3 d = mod(q - c, B) - B * .5, p = c + d; float l = length(d);
  float lit = .35 + .65 * pow(.5 + .5 * sin(t * mix(.5, 1.7, r.y) + e.y * 40.), 3.); if (shafts > .5) lit *= .16 + .84 * smoothstep(.1, .75, sin(p.x * 1.15 + p.y * .9 + p.z * .35) * .5 + .5);
  float A = here() * bright * lit * smoothstep(.8, 1.15, l) * smoothstep(3.4, 2.2, l); if (A < .004) { ${GONE} return; }
  float s = mix(.0011, .0026, e.x * e.x) + .0016 * smoothstep(2., .8, l), m = 1.1 * l / px; A *= min(1., s * s / (m * m) + .25); s = max(s, m);   // never thinner than a dot of the screen, only fainter
  vec4 v = viewMatrix * vec4(p, 1.); v.xy += position.xy * s; vQ = position.xy; vA = A; gl_Position = projectionMatrix * v; }`,
`varying vec2 vQ; varying float vA; uniform vec3 col; void main(){ float r = dot(vQ, vQ); if (r > 1.) discard; gl_FragColor = vec4(col, vA * (1. - r) * (1.2 - .5 * (1. - r))); }`, true);
const fireflies = (n) => layer(n, 1, {}, `
varying vec2 vQ; varying float vA;
void main(){
  vec2 r = h2(seed.xz * 517. + 3.), e = h2(seed.yw * 713. + 9.), B = vec2(22.), q = seed.xz * B; float s = mix(.16, .34, r.x), k = t * s;
  q += vec2(sin(k * 1.7 + r.y * 40.) + .5 * sin(k * 3.9 + e.x * 40.), cos(k * 1.3 + e.y * 40.) + .5 * sin(k * 4.7 + r.x * 40.)) * 1.1; vec2 d = mod(q - c.xz, B) - B * .5;
  vec3 p = vec3(c.x + d.x, floorY + .25 + 2.3 * seed.y * seed.y + .25 * sin(k * 2.9 + e.x * 30.) + .1 * sin(k * 7. + e.y * 9.), c.z + d.y); float l = distance(p, cameraPosition);
  float T0 = mix(2.6, 5.2, e.x), f = fract(t / T0 + e.y), on = smoothstep(0., .16, f) * smoothstep(.62, .22, f); on *= .55 + .45 * h2(vec2(floor(t / T0 + e.y), seed.x * 99.)).x;
  float A = (1. - field.w) * here() * on * smoothstep(1., 2.2, l) * smoothstep(10.8, 8., length(d)); if (A < .004) { ${GONE} return; }
  vec4 v = viewMatrix * vec4(p, 1.); v.xy += position.xy * max(.13, 9. * l / px); vQ = position.xy; vA = A; gl_Position = projectionMatrix * v; }`,
`varying vec2 vQ; varying float vA; void main(){ float r = length(vQ); if (r > 1.) discard; float core = exp(-r * r * 190.), halo = pow(1. - r, 3.2) * .30 + exp(-r * r * 26.) * .28; gl_FragColor = vec4(mix(vec3(1., .70, .26), vec3(1., .95, .70), core), vA * min(1., core + halo)); }`, true);

/* ---------- rain ---------- */
const WIND = 'vec2(sin(t * .19) * .5 + .9, sin(t * .13 + 1.) * .35 + .2)';
const rain = (n, near) => layer(n, 1, {}, `
varying vec2 vQ; varying float vA;
void main(){
  vec2 r = h2(seed.xz * 517. + 3.); float edge, v = mix(7.4, 9.4, r.x); vec3 B = ${near ? 'vec3(10., 7., 10.)' : 'vec3(27., 10., 27.)'}, p = fall(B, v, vec2(.9, .2), edge); vec2 g = ${WIND} + (r - .5) * .5;
  p.xz += (g - vec2(.9, .2)) * (p.y - floorY) * -.11;   // the wind leans on all of it together
  vec3 to = cameraPosition - p; float d = length(to), A = here() * edge * ${near ? 'smoothstep(.85, 1.7, d)' : 'smoothstep(4., 6.5, d)'} * open_(p); if (A < .004) { ${GONE} return; }
  vec3 dir = normalize(vec3(g.x, -v, g.y)), x = normalize(cross(dir, to));
  float w = mix(.0011, .0021, r.y) + .0022 * smoothstep(3., .9, d), k = px / d, W = max(.7, w * k), len = v * ${near ? '.0115' : '.021'} * mix(.7, 1.2, r.y);
  // drops come in curtains: thicker here, thinner there
  A *= min(1., w * k / W * 1.15) * ${near ? '.46 * mix(1., .45, smoothstep(3., .9, d))' : '.58'} * (.55 + .45 * sin(p.x * .31 + t * .5 + sin(p.z * .23 - t * .3) * 2.));
  p += x * position.x * W / k + dir * position.y * len; vQ = position.xy; vA = A; gl_Position = projectionMatrix * viewMatrix * vec4(p, 1.); }`,
`varying vec2 vQ; varying float vA; void main(){ float a = 1. - vQ.y * vQ.y; gl_FragColor = vec4(.83, .865, .90, vA * a * (1. - vQ.x * vQ.x * .85)); }`);
const RINGLIFE = '.42';
const rings = (n) => layer(n, 1, {}, `
varying vec2 vQ; varying float vA, vF;
void main(){
  float T0 = ${RINGLIFE} * (1.15 + seed.w * .5), k = t / T0 + seed.y, n = floor(k), f = fract(k); vec2 B = vec2(18.), q = (seed.xz + h2(vec2(n, seed.x * 911. + seed.z * 337.))) * B, d = mod(q - c.xz, B) - B * .5; float l = length(d);
  vec3 p = vec3(c.x + d.x, floorY + .003, c.z + d.y); vec4 m = over(p); float A = here() * smoothstep(8.4, 5.5, l) * smoothstep(.6, .95, m.g) * step(m.r, .02); if (A < .004) { ${GONE} return; }
  float s = mix(.018, .062, h2(vec2(seed.z * 77., n)).x); p.xz += position.xy * s; vQ = position.xy; vF = f; vA = A; gl_Position = projectionMatrix * viewMatrix * vec4(p, 1.); vec4 z = projectionMatrix * viewMatrix * vec4(lift(p), 1.); gl_Position.z = z.z / z.w * gl_Position.w; }`,
`varying vec2 vQ; varying float vA, vF; void main(){ float r = length(vQ), R = .12 + .80 * sqrt(vF), w = .09 + fwidth(r); if (r > 1.) discard;
  float a = exp(-pow((r - R) / w, 2.)), b = exp(-pow((r - R + w * 1.5) / w, 2.)) * .6 + exp(-pow((r - R * .5) / w, 2.)) * .25 * step(.25, vF), up = .5 + .5 * vQ.y / max(r, .01), o = (1. - vF) * (1. - vF);
  gl_FragColor = vec4(vec3(mix(.16, .93, a / (a + b + .001))), vA * o * (a * mix(.16, .52, up) + b * .30)); }`);
const splash = (n) => layer(n, 1, {}, `
varying vec2 vQ; varying float vA;
void main(){
  float T0 = .2 + seed.w * .08, k = t / T0 + seed.y, n = floor(k), f = fract(k); vec2 B = vec2(21.), g = h2(vec2(n, seed.x * 911. + seed.z * 337.)), q = (seed.xz + g) * B, d = mod(q - c.xz, B) - B * .5; float l = length(d);
  float a = g.x * 40., v = .35 + g.y * .55; vec3 p = vec3(c.x + d.x + cos(a) * f * .05, floorY + .006 + v * f * T0 - 4.9 * f * f * T0 * T0, c.z + d.y + sin(a) * f * .05); vec4 m = over(p);
  float A = here() * smoothstep(1.2, 2., l) * smoothstep(10.4, 7., l) * smoothstep(.6, .95, m.g) * step(m.r, .02) * (1. - f * .7); if (A < .004) { ${GONE} return; }
  float e = distance(p, cameraPosition), s = mix(.0016, .0034, g.y), w = max(s, .75 * e / px); A *= min(1., s / w * 1.1); vec4 z = viewMatrix * vec4(p, 1.); z.xy += position.xy * vec2(1., 1.7) * w; vQ = position.xy; vA = A * .62; gl_Position = projectionMatrix * z; vec4 y = projectionMatrix * vec4(z.xyz * .97, 1.); gl_Position.z = y.z / y.w * gl_Position.w; }`,
`varying vec2 vQ; varying float vA; void main(){ float r = dot(vQ, vQ); if (r > 1.) discard; gl_FragColor = vec4(.90, .93, .96, vA * (1. - r)); }`);

/* ---------- which of them, where ---------- */
const LEAF = { size: [.050, .085], speed: [.42, .75], colors: [0x9a7a42, 0x7f7a36, 0xb07434], wide: .8, spin: .35 };
const GOLD = { size: [.030, .048], speed: [.38, .62], colors: [0xf2a01c, 0xf07c16, 0xf6bd30], wide: .85, spin: .3 };
const PALASH = { size: [.040, .062], speed: [.5, .78], colors: [0xe2491c, 0xd83416, 0xee6a22], wide: .8, spin: .4 };
const PAPER = { size: [.026, .050], speed: [.55, .9], colors: [0xc6202a, 0xf4efe2, 0xf0b322], wide: .8, spin: .55, wind: [.34, .16] };
const BITS = { size: [.018, .030], speed: [.5, .85], colors: [0xe4577c, 0xf0b440, 0x2f9c94], wide: .9, spin: .7 };
const KIND = {
  morning: () => [mist(46, { color: 0xf3ebe2, thick: .46, tall: 1.2 }), dust(150, { color: 0xffedd0, bright: .5 }), lying('leaf', 90, LEAF), flakes('leaf', 46, LEAF)],
  falgun: () => [lying('marigold', 620, GOLD), lying('palash', 240, PALASH), flakes('marigold', 700, GOLD), flakes('palash', 260, PALASH), dust(90, { color: 0xffe6b8, bright: .4 })],
  boishakh: () => [lying('paper', 150, PAPER), flakes('paper', 240, PAPER), dust(110, { color: 0xffe2b0, bright: .45 })],
  rain: () => [mist(46, { color: 0xc3cad0, thick: .4, tall: 2.1, flow: .5 }), rings(6500), rain(15000, false), splash(4200), rain(3000, true)],
  fair: () => [lying('confetti', 280, BITS), flakes('confetti', 200, BITS), flakes('marigold', 90, GOLD), dust(60, { color: 0xffedd0, bright: .35 })],
  company: () => [dust(80, { color: 0xfff2dc, bright: .35 })],
  twilight: () => [dust(50, { color: 0xe8c8e0, bright: .3 })],
  evening: () => [mist(34, { color: 0xb9a3a8, thick: .24, tall: 1.2, flow: .1 }), fireflies(260)],
  room: () => [dust(1100, { color: 0xfff0d2, bright: .85, shafts: true })],
  none: () => [],
};
const made = new Map();   // kind -> its layers and how much of it is there
const SAME = { canteen: 'room', gallery: 'room', classroom: 'room', hallway: 'room', audi: 'room', bridge: 'twilight' };
let want = 'none', eyeOf = null, clock = 40 + Math.random() * 400, before = 0, still = false;

/* What is above and below every spot, read once from the depth of each standing point. It belongs to that point, so two
   views on the screen at once (one place melting into the next) each keep their own floor and roofs. */
const CELL = .4, G = 128, SPAN = G * CELL, fields = new WeakMap();
function read(geo, pos) {
  let F = fields.get(geo); if (F) return F; const P = geo.attributes.position.array, S = geo.attributes.sure.array, n = S.length, hi = new Float32Array(G * G).fill(-1e3), lo = new Float32Array(G * G).fill(1e3), x = pos.x - SPAN / 2, z = pos.z - SPAN / 2, tall = new Uint16Array(400);
  for (let i = 0, leap = n > 3e5 ? 7 : 2; i < n; i += leap) {
    if (S[i] < .5) continue; const y = P[i * 3 + 1] - pos.y, a = Math.floor((P[i * 3] - x) / CELL), b = Math.floor((P[i * 3 + 2] - z) / CELL); if (y > 60 || a < 1 || b < 1 || a > G - 2 || b > G - 2) continue;
    const k = b * G + a; if (y > .5 && y > hi[k]) hi[k] = y; if (y < lo[k]) lo[k] = y;
  }
  // the floor is the height that most spots have in common; the exact one is what lies straight below, if the two agree
  for (let k = 0; k < G * G; k++) { const h = -lo[k] / .05 | 0; if (lo[k] < -.4 && h < 399) { tall[h]++; tall[h + 1]++; } } let best = 0; for (let h = 1; h < 400; h++) if (tall[h] > tall[best]) best = h;
  const down = P[(n - 2) * 3 + 1] - pos.y, f = best ? (Math.abs(down + best * .05) < .12 ? down : -best * .05) : -1.6, D = new Uint8Array(G * G * 4), roofed = (k) => hi[k] > f + 2;
  for (let b = 1; b < G - 1; b++) for (let a = 1; a < G - 1; a++) {
    const k = b * G + a, N = [k - 1, k + 1, k - G, k + G]; let h = hi[k], l = lo[k];
    if (!roofed(k)) { let c = 0, m = 0; for (const q of N) if (roofed(q)) { c++; m += hi[q]; } h = c > 1 ? m / c : -1e3; }   // between two spots of roof there is roof
    if (l > 900) { let c = 0; for (const q of N) if (Math.abs(lo[q] - f) < .07) c++; if (c > 1) l = f; }
    D[k * 4] = h < -900 ? 0 : Math.min(255, (h - f) * 10); D[k * 4 + 1] = Math.abs(l - f) < .07 ? 255 : 0;
  }
  const mid = G / 2; let low = 0; for (let b = -4; b < 4; b++) for (let a = -4; a < 4; a++) { const h = D[((mid + b) * G + mid + a) * 4]; if (h && h < 60) low++; }
  let W = 1; while (Math.abs(P[W * 3] - pos.x) < 1e-4 && Math.abs(P[W * 3 + 2] - pos.z) < 1e-4) W++;   // the first row of the mesh is the point straight above
  const w = W - 1, h = n / W, E = new Uint8Array(w * h); for (let j = 0; j < h; j++) for (let i = 0; i < w; i++) { const k = (j * W + i) * 3; E[j * w + i] = Math.min(255, Math.hypot(P[k] - pos.x, P[k + 1] - pos.y, P[k + 2] - pos.z) * 255 / 32); }
  const far = new T.DataTexture(E, w, h, T.RedFormat); far.wrapS = T.RepeatWrapping; far.minFilter = far.magFilter = T.LinearFilter; far.needsUpdate = true; geo.addEventListener('dispose', () => far.dispose());
  const tex = new T.DataTexture(D, G, G); tex.minFilter = tex.magFilter = T.LinearFilter; tex.needsUpdate = true; geo.addEventListener('dispose', () => tex.dispose());
  F = { tex, far, pos, floor: pos.y + f, at: new T.Vector4(x, z, SPAN, low > 32 ? 1 : 0) }; fields.set(geo, F); return F;
}
const size = new T.Vector2();
function before_(gl, scene, cam) {   // called by three.js for each thing in each view
  const m = scene.children.find((o) => o.geometry?.attributes.sure), F = m && read(m.geometry, m.material.uniforms.at.value);
  common.c.value.copy(cam.position); common.px.value = gl.getRenderTarget() ? gl.getRenderTarget().height / (2 * Math.tan(cam.fov * Math.PI / 360)) : 700;
  if (F) { common.roof.value = F.tex; common.far.value = F.far; common.eyeAt.value.copy(F.pos); common.field.value.copy(F.at); common.floorY.value = air.floor ?? F.floor; } this.material.uniformsNeedUpdate = true;
}
export const air = {
  floor: null,   // height of the floor in page units, only if it should not be found by itself
  get kind() { return want; },
  /** Changes what is in the air. The old fades while the new comes, about two seconds. */
  set(kind, eye, calm = false) {
    kind = SAME[kind] ?? kind; if (!(kind in KIND)) { console.warn('air: no such kind', kind); kind = 'none'; }
    eyeOf = eye; still = calm; want = calm ? 'none' : kind;
    if (calm) { for (const K of made.values()) { K.w = 0; K.layers.forEach((m) => m.removeFromParent()); } return; }
    if (!made.has(want)) made.set(want, { w: 0, layers: KIND[want]() });
  },
  /** Optional: reads the floor and roofs of a standing point ahead of time (5 to 10 ms, once), so the first view of it costs nothing. */
  learn(N) { if (N?.geo) read(N.geo, N.pos); },
  /** Makes what will be in the air soon ready, so nothing has to be built while one walks. */
  ready(kind, eye) { kind = SAME[kind] ?? kind; if (made.has(kind) || !(kind in KIND) || still) return; const K = { w: 0, layers: KIND[kind]() }, s = new T.Scene(); made.set(kind, K); s.add(...K.layers); if (K.layers.length) eye.gl.compile(s, eye.cam); K.layers.forEach((m) => m.removeFromParent()); },
  /** t in seconds, amount from 0 to 1. Call it before the view is drawn; twice in a frame does no harm. */
  move(t, cam, amount = 1) {
    if (!eyeOf || still) return; const dt = Math.min(.25, Math.max(0, t - before)); before = t; clock += dt; common.t.value = clock;
    for (const [k, K] of made) {
      K.w = Math.min(1, Math.max(0, K.w + (k === want ? dt : -dt) / 2)); const a = K.w * Math.min(1, Math.max(0, amount));
      K.layers.forEach((m, i) => { m.renderOrder = i + 1; m.onBeforeRender = before_; m.material.uniforms.amt.value = a; if (a > .001 && !m.parent) eyeOf.life.add(m); else if (a <= .001 && m.parent) m.removeFromParent(); });
    }
  },
};
