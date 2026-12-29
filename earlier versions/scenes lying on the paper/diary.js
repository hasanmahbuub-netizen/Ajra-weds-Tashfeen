// The notebook in the classroom.   import { openDiary, closeDiary } from './diary.js'
// The scenes are drawn into a canvas that lies on the open pages themselves: open(canvas) ... shut(). They take the light and the fold of the paper.
// openDiary({ from: { x, y, w, h }, page: 0, onclose, onend })   from = the place on the screen the book grows out of, optional; onend(d) = one goes on past the last page (1) or back before the first (-1)
// The desk and the empty book are one Blender picture; pages and photographs are live paper on top of it, lit by that same picture.
import * as THREE from 'three'; import { DO, PRINTS, ratio, SPREADS } from './diary/book.js'; import { ink } from './ink.js';
const HERE = new URL('./diary/', import.meta.url).href, W = 5, H = 7, ROWS = 28, PLANE = .24, AREA = 12;
const SUN = new THREE.Vector3(.66, -.5, -.9).normalize(), EYE = new THREE.Vector3(0, -9.6, 17.6), TAN = 18 / 48.5;
const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v)), mix = (a, b, t) => a + (b - a) * t, soft = (t) => { t = clamp(t); return t * t * (3 - 2 * t); }, seq = (n) => Array.from({ length: n }, (_, i) => i / (n - 1));

// ------------------------------------------------ paper that bends (from diary.py)
const S = [...seq(34).map((t) => 1.2 * t), ...seq(40).map((t) => 1.26 + (W - 1.26) * t)], N = S.length;
const REST = S.map((s) => 1.02 * Math.exp(-s / .42) - .028);
const ZR = (() => { const x = [0], z = [.2]; for (let i = 1; i < N; i++) { const m = (REST[i] + REST[i - 1]) / 2, d = S[i] - S[i - 1]; x.push(x[i - 1] + Math.cos(m) * d); z.push(z[i - 1] + Math.sin(m) * d); } return { x, z }; })();
const EDGE = ZR.x[N - 1];
const under = (x) => { x = Math.min(Math.abs(x), EDGE); let a = 0, b = N - 1; while (b - a > 1) { const m = (a + b) >> 1; ZR.x[m] <= x ? a = m : b = m; } return mix(ZR.z[a], ZR.z[b], (x - ZR.x[a]) / (ZR.x[b] - ZR.x[a])); };
/** The sheet when it is turned by p (0 lies right, 1 lies left). dir: which edge the hand pulls. lean: 1 pulls low, -1 pulls high. */
function bend(out, p, dir, lean) {
  const f = (q, lag) => { const e = clamp(q * 2.21 - 1.1 * lag); return e * e * (3 - 2 * e); }, float = p > 0 && p < 1 ? .11 * Math.min(1, p * 14, (1 - p) * 14) : 0;
  for (let r = 0; r <= ROWS; r++) {
    const y = r / ROWS, o = r * N; let x = 0, z = .2, a0 = 0;
    for (let i = 0; i < N; i++) {
      const lag = .8 * (1 - S[i] / W) + .3 * (.5 + lean * (.5 - y)); let e = p <= 0 ? 0 : p >= 1 ? 1 : dir > 0 ? f(p, lag) : 1 - f(1 - p, lag);
      const a = REST[i] * (1 - e) + (Math.PI - REST[i]) * e; if (i) { const m = (a + a0) / 2, d = S[i] - S[i - 1]; x += Math.cos(m) * d; z += Math.sin(m) * d; } a0 = a;
      out.x[o + i] = x; out.z[o + i] = z + float * clamp(S[i] / .35); out.a[o + i] = a;
    }
  }
  return out;
}
const sheet = () => ({ x: new Float32Array(N * (ROWS + 1)), z: new Float32Array(N * (ROWS + 1)), a: new Float32Array(N * (ROWS + 1)) });
const FLAT = [bend(sheet(), 0, 1, 1), bend(sheet(), 1, 1, 1)], V = new THREE.Vector3();
/** A point of the page (units from its top left corner) at height h above the paper. */
function onPage(c, side, u, v, h) {
  const s = clamp(side === 'R' ? u : W - u, 0, W), k = side === 'R' ? h : -h, r = clamp(v / H) * ROWS, r0 = Math.min(ROWS - 1, r | 0), fr = r - r0;
  let a = 0, b = N - 1; while (b - a > 1) { const m = (a + b) >> 1; S[m] <= s ? a = m : b = m; } const fs = (s - S[a]) / (S[b] - S[a]), o = r0 * N, q = o + N;
  const g = (A) => mix(mix(A[o + a], A[o + b], fs), mix(A[q + a], A[q + b], fs), fr), t = g(c.a); return V.set(g(c.x) - Math.sin(t) * k, H / 2 - v, g(c.z) + Math.cos(t) * k);
}

// ------------------------------------------------ light
const GLSL = `
  uniform sampler2D still, sunMap, castMap, nearMap; uniform vec3 paper, sky, sun; uniform float casting, dim;
  const vec3 D = vec3(${SUN.toArray().map((n) => n.toFixed(5))});
  vec2 fall(vec3 p) { return (p.xy + D.xy * (p.z - ${PLANE}) / -D.z) / ${AREA * 2}. + .5; }
  float inside(vec2 q) { vec2 b = step(0., q) * step(q, vec2(1.)); return b.x * b.y; }
  float window(vec3 p) { vec2 q = fall(p); return texture2D(sunMap, q).r * inside(q); }
  // the turning sheet's shadow: x = how much sun it takes, y = how much sky
  vec2 shade(vec3 p) {
    vec2 q = fall(p); float h = 0., n = 0.;
    for (int i = 0; i < 9; i++) { vec2 t = texture2D(castMap, q + vec2(float(i % 3) - 1., float(i / 3) - 1.) * .014).rg; h += t.g; n += t.r; }
    float turn = 6.2832 * fract(52.983 * fract(dot(gl_FragCoord.xy, vec2(.06711, .00584)))), rad = n > .01 ? .0022 + h / n * .0125 : .003, s = 0.;
    for (int i = 0; i < 21; i++) { float r = sqrt((float(i) + .5) / 21.), a = float(i) * 2.39996 + turn; s += texture2D(castMap, q + rad * r * vec2(cos(a), sin(a))).r; }
    vec2 v = p.xy / ${AREA * 2}. + .5; float o = 0.; for (int i = 0; i < 8; i++) { float a = float(i) * .7854; o += textureLod(nearMap, v + .03 * vec2(cos(a), sin(a)), 3.).r; }
    return vec2(s / 21., o / 8.) * casting;
  }
  vec3 shaded(vec3 c, vec3 p, float m) { if (casting < .001) return c; vec2 s = shade(p); vec3 beam = sun * m; return c * (sky * (1. - .62 * s.y) + beam * (1. - s.x)) / (sky + beam); }
`;
const VERT = `attribute vec3 below; attribute float air; uniform mat4 stillView; varying vec2 vUv, vStill; varying vec3 vP, vN; varying float vAir;
  void main() { vUv = uv; vP = position; vN = normal; vAir = air; vec4 q = stillView * vec4(below, 1.); vStill = q.xy / q.w * .5 + .5; gl_Position = projectionMatrix * viewMatrix * vec4(position, 1.); }`;
const LIT = `uniform float moving; varying vec2 vUv, vStill; varying vec3 vP, vN; varying float vAir;
  const float N0 = ${(-SUN.z).toFixed(5)};
  // light at this point: the picture's own light while the paper lies still, sun and sky while it is in the air
  vec3 light(vec3 n, float curl, out vec3 through) {
    float m = window(vP), d = dot(n, -D) / N0; vec3 rest = texture2D(still, vStill).rgb / paper;
    rest *= mix(vec3(1.), (sky * (.55 + .45 * n.z) + sun * m * max(d, 0.)) / (sky + sun * m), curl); rest = shaded(rest, vP, m);
    float t = moving * vAir; if (t < .001) { through = vec3(0.); return rest; }
    float gutter = 1. - .5 * exp(-abs(length(vec2(vP.x, vP.z - .2))) / .45);
    vec3 up = sky * (.60 + .36 * n.z + .10 * max(-n.y, 0.)) * gutter + sun * m * max(d, 0.) + sun * .10 * (1. - abs(n.z)); through = sun * m * clamp(-d, 0., 1.) * .42 * t + sky * .05 * t; return mix(rest, up, t);
  }`;
const END = `gl_FragColor.rgb *= 1. - dim; \n#include <colorspace_fragment>\n`;

const isWorld = (q) => String(q.n).startsWith('w-');
let now = null;
export function openDiary(o = {}) { if (now) return now.ready; now = new Diary(o); return now.ready; }
export function closeDiary() { return now ? now.close() : Promise.resolve(); }

class Diary {
  constructor({ from, page = 0, onclose, onend, onpress, onturn, onleave, ontouch, quiet } = {}) {
    Object.assign(this, { from, onclose, onend, onpress, onturn, onleave, ontouch, quiet, faces: new Map(), pos: 0, vel: 0, goal: 0, dir: 1, lean: .8, lifted: null, still: matchMedia('(prefers-reduced-motion: reduce)').matches, off: new AbortController(), back: document.activeElement });
    if (!document.querySelector('link[data-diary]')) { const l = Object.assign(document.createElement('link'), { rel: 'stylesheet', href: new URL('./diary.css', import.meta.url).href }); l.dataset.diary = ''; document.head.append(l); }
    const root = this.root = document.createElement('div'); root.id = 'diary'; root.setAttribute('role', 'region'); root.setAttribute('aria-label', 'The diary of Ajra and Tashfeen');
    root.innerHTML = '<canvas tabindex="0" aria-label="Open notebook. The arrow keys turn the pages."></canvas><div class="spots"></div><p class="said" aria-live="polite"></p><button class="turn back" aria-label="Page before"></button><button class="turn on" aria-label="Next page"></button>';
    this.canvas = root.firstChild; this.spots = root.querySelector('.spots'); document.body.append(root); 
    this.start = page; this.ready = this.load().catch((e) => { console.error('The notebook could not open:', e); this.close(); });
  }
  async load() {
    const gl = this.gl = new THREE.WebGLRenderer({ canvas: this.canvas, antialias: true, powerPreference: 'high-performance' }); gl.autoClear = false; gl.setClearColor(0x1d0d07);
    const get = async (u, o = {}) => createImageBitmap(await (await fetch(HERE + u)).blob(), { imageOrientation: 'flipY', ...o });
    this.get = get; const [desk, sun, lit] = await Promise.all([get('desk.webp'), get('sun.png', { colorSpaceConversion: 'none' }), fetch(HERE + 'light.json').then((r) => r.json())]); if (this.shutting) return;
    const blank = new THREE.DataTexture(new Uint8Array([250, 247, 242, 255]), 1, 1); blank.colorSpace = THREE.SRGBColorSpace; blank.needsUpdate = true; this.blank = blank;
    const target = (mip) => new THREE.WebGLRenderTarget(mip ? 256 : 768, mip ? 256 : 768, { type: THREE.HalfFloatType, format: THREE.RGFormat, generateMipmaps: mip, minFilter: mip ? THREE.LinearMipmapLinearFilter : THREE.LinearFilter, depthBuffer: true });
    this.cast = target(false); this.near = target(true);
    const cam = this.cam = new THREE.Camera(); cam.position.copy(EYE); cam.up.set(0, 0, 1); cam.matrixWorld.lookAt(EYE, new THREE.Vector3(0, -.12, .1), cam.up).setPosition(EYE); cam.matrixAutoUpdate = cam.matrixWorldAutoUpdate = false; cam.matrixWorldInverse.copy(cam.matrixWorld).invert();
    this.lens = new THREE.Matrix4().makePerspective(-TAN * 5, TAN * 5, TAN * 5, -TAN * 5, 5, 32); this.stillView = this.lens.clone().multiply(cam.matrixWorldInverse); this.axes = [0, 1, 2].map((i) => new THREE.Vector3().setFromMatrixColumn(cam.matrixWorld, i));
    const all = this.all = { still: { value: this.tex(desk) }, sunMap: { value: this.tex(sun, false) }, castMap: { value: this.cast.texture }, nearMap: { value: this.near.texture }, paper: { value: new THREE.Color(0xfaf7f2) }, sky: { value: new THREE.Vector3(...lit.sky) }, sun: { value: new THREE.Vector3(...lit.sun) }, dim: { value: 0 }, stillView: { value: this.stillView } };
    this.zero = { value: 0 }; this.one = { value: 0 }; this.film = { value: blank }; this.on = { value: 0 }; this.span = { value: new THREE.Vector2(0, 10) };
    // the desk
    this.scene = new THREE.Scene(); const quad = new THREE.PlaneGeometry(2, 2), view = this.view = { value: new THREE.Vector4(0, 0, 1, 1) };
    const back = this.back3 = new THREE.Mesh(quad, new THREE.ShaderMaterial({ depthTest: false, depthWrite: false, uniforms: { ...all, casting: this.one, view, eye: { value: EYE }, ax: { value: this.axes } },
      vertexShader: `uniform vec4 view; varying vec2 q; void main() { q = position.xy * view.zw + view.xy; gl_Position = vec4(position.xy, 1., 1.); }`,
      fragmentShader: GLSL + `uniform vec3 eye, ax[3]; varying vec2 q; void main() { vec3 c = texture2D(still, q * .5 + .5).rgb, r = (ax[0] * q.x + ax[1] * q.y) * ${TAN.toFixed(6)} - ax[2], p = eye - r * eye.z / r.z; gl_FragColor = vec4(shaded(c, p, window(p)), 1.); ${END} }` }));
    back.frustumCulled = false; back.renderOrder = -9; this.scene.add(back);
    // the turning sheet seen from the sun, and from straight above
    const flat = (body, frag) => new THREE.ShaderMaterial({ side: THREE.DoubleSide, vertexShader: `varying float z; void main() { vec3 p = position; z = max(0., p.z - .2); vec2 q = ${body}; gl_Position = vec4(q / ${AREA}., -p.z * .1, 1.); }`, fragmentShader: `varying float z; void main() { gl_FragColor = ${frag}; }` });
    this.seen = [flat(`p.xy + vec2(${SUN.x.toFixed(5)}, ${SUN.y.toFixed(5)}) * (p.z - ${PLANE}) / ${(-SUN.z).toFixed(5)}`, 'vec4(1., z, 0., 1.)'), flat('p.xy', 'vec4(exp(-z / 1.7), 0., 0., 1.)')]; this.ghost = new THREE.Mesh(quad, this.seen[0]); this.ghost.frustumCulled = false; this.ghosts = new THREE.Scene(); this.ghosts.add(this.ghost);
    this.make(); this.size(true); this.jump(this.start); await this.need(true); if (this.shutting) return; this.listen(); this.draw(); gl.getContext().finish?.();
    this.root.classList.add('on'); this.wake(); if (!this.quiet) { this.canvas.focus({ preventScroll: true }); await this.grow(false); } for (let i = 0; i < 2; i++) this.need();
  }
  tex(img, colour = true) { const t = new THREE.Texture(img); t.flipY = false; t.colorSpace = colour ? THREE.SRGBColorSpace : THREE.NoColorSpace; t.anisotropy = 8; t.generateMipmaps = colour; t.minFilter = colour ? THREE.LinearMipmapLinearFilter : THREE.LinearFilter; t.needsUpdate = true; return t; }

  // ---------------------------------------------- pages and what is on them
  grid(us, vs) { const g = new THREE.BufferGeometry(), n = us.length, m = vs.length, uv = [], ix = []; for (const v of vs) for (const u of us) uv.push(u, 1 - v); for (let j = 0; j < m - 1; j++) for (let i = 0; i < n - 1; i++) { const a = j * n + i; ix.push(a, a + n, a + 1, a + 1, a + n, a + n + 1); } for (const [k, s] of [['position', 3], ['below', 3], ['normal', 3], ['air', 1]]) g.setAttribute(k, new THREE.BufferAttribute(new Float32Array(n * m * s), s)); g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); g.setIndex(ix); return g; }
  make() {
    const add = (g, m, order, group) => { const o = new THREE.Mesh(g, m); o.frustumCulled = false; o.renderOrder = order; group.add(o); return o; };
    for (let i = 0; i < SPREADS; i++) for (const side of 'LR') {
      const key = i + side, group = new THREE.Group(), u = { ...this.all, casting: { value: 0 }, moving: { value: 0 }, map: { value: this.blank }, other: { value: this.blank }, film: this.film, fon: this.on, span: this.span, sx: { value: side === 'R' ? W : 0 } }; group.visible = false; this.scene.add(group);
      const us = side === 'R' ? S.map((s) => s / W) : S.map((s) => 1 - s / W).reverse();
      const page = add(this.grid(us, seq(ROWS + 1)), new THREE.ShaderMaterial({ uniforms: u, vertexShader: VERT, fragmentShader: GLSL + LIT + `uniform sampler2D map, other, film; uniform float fon, sx; uniform vec2 span;
        void main() { vec3 t, n = normalize(vN), l = light(n, 0., t), c = texture2D(map, vUv).rgb; vec3 o = texture2D(other, vec2(1. - vUv.x, vUv.y)).rgb; 
          if (fon > .001) { c = mix(c, paper, smoothstep(0., .5, fon)); vec2 q = vec2((sx + vUv.x * 5. - span.x) / span.y, vUv.y); if (q.x > 0. && q.x < 1.) { vec4 f = texture2D(film, q); float a = f.a * smoothstep(0., .06, fon); c = mix(c, f.rgb, a); l = mix(l, vec3(1.) * mix(1., dot(l, vec3(.333)), .35), a * .62); } }
          gl_FragColor = vec4(c * l + c * o * t, 1.); ${END} }` }), 0, group);
      const prints = (PRINTS[key] || []).map(([n, x, y, w, tilt, tape, alt], k) => {
        const a = ratio(n), b = .12, h = (w - 2 * b) / a + 2 * b, up = { value: 0 }, un = { ...u, map: { value: null }, here: { value: 0 }, up, size: { value: new THREE.Vector2(w, h) }, tone: { value: new THREE.Color([0xb3222e, 0xe9a22a][tape]) }, seed: { value: i * 3.7 + k * 1.9 } };
        const g = this.grid(seq(20), seq(20));
        const photo = add(g, new THREE.ShaderMaterial({ side: THREE.DoubleSide, transparent: true, forceSinglePass: true, polygonOffset: true, polygonOffsetFactor: -1.5, polygonOffsetUnits: -6, uniforms: un, vertexShader: VERT, fragmentShader: GLSL + LIT + `uniform sampler2D map; uniform vec2 size; uniform float up, here, fon;
          void main() { vec3 t, n = normalize(vN) * (gl_FrontFacing ? 1. : -1.), l = light(n, 1. - up, t); vec2 p = vUv * size, q = (p - ${b}) / (size - ${2 * b}), e = min(q, 1. - q) * (size - ${2 * b}); float k = smoothstep(-.004, .006, min(e.x, e.y));
          vec3 edge = vec3(.955, .935, .895), c = gl_FrontFacing ? mix(edge * (.93 + .07 * smoothstep(-.05, -.004, min(e.x, e.y))), texture2D(map, clamp(q, 0., 1.)).rgb, k * here) : edge;
          vec2 r = min(p, size - p); c *= .9 + .1 * smoothstep(0., .02, min(r.x, r.y)); l = mix(l, vec3(1.), up); gl_FragColor = vec4(c * l + c * t * .3 * (1. - up), 1.); gl_FragColor.rgb /= mix(1., 1. - dim, up); gl_FragColor.a = 1. - smoothstep(0., .3, fon); ${END} }` }), 3, group);
        const shadow = add(this.grid(seq(26), seq(12)), new THREE.ShaderMaterial({ transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -1, uniforms: un, vertexShader: VERT, fragmentShader: `uniform vec2 size; uniform float up, fon; varying vec2 vUv; varying vec3 vP;
          void main() { vec2 p = (vUv - .5) * (size + .9); float s = mix(.05, .1, 1. - vUv.y) + up * .3; vec2 d = abs(p) - size * .5 + s * .6; float r = length(max(d, 0.)) + min(max(d.x, d.y), 0.); float a = 1. - smoothstep(-s, s * 1.5, r); gl_FragColor = vec4(.10, .045, .02, a * .5 * (1. - up) * (1. - smoothstep(0., .3, fon))); }` }), 1, group);
        const strip = add(this.grid(seq(10), seq(14)), new THREE.ShaderMaterial({ transparent: true, depthWrite: false, uniforms: un, vertexShader: VERT, fragmentShader: GLSL + LIT + `uniform vec3 tone; uniform float up, seed, fon;
          float hash(float n) { return fract(sin(n * 12.9898 + seed) * 43758.5); }
          void main() { vec3 t, n = normalize(vN), l = light(n, 0., t); float y = vUv.y * 17., tooth = abs(fract(y) - .5) * .022 + mix(hash(floor(vUv.y * 5.)), hash(floor(vUv.y * 5.) + 1.), fract(vUv.y * 5.)) * .022, x = min(vUv.x, 1. - vUv.x) - tooth, a = smoothstep(0., .006, x) * smoothstep(0., .03, min(vUv.y, 1. - vUv.y));
          float stripe = smoothstep(.40, .47, abs(fract(vUv.x * 9. + vUv.y * 1.1) - .5) * 2. - .1); vec3 c = mix(tone, vec3(.97, .92, .82), stripe * .8) * (.95 + .05 * sin(vUv.x * 90. + seed)); gl_FragColor = vec4(c * l, a * .84 * (1. - clamp(up * 3., 0., 1.)) * (1. - smoothstep(0., .3, fon))); ${END} }` }), 5, group);
        return { n, x, y, w, h, alt, key, side, t: -tilt * Math.PI / 180, spin: (((i * 7 + k * 5) % 9) - 4) * 1.6 * Math.PI / 180, photo, shadow, strip, up, here: un.here, map: un.map };
      });
      this.faces.set(key, { key, i, side, group, page, prints, u, state: '' });
    }
  }
  /** Lays a face down as the sheet c is bent. press flattens the photographs so two pages can close on each other. */
  lay(face, c, p, press) {
    const tag = p > 0 && p < 1 ? '' : `${p} ${press.toFixed(3)}`; if (tag && face.state === tag) return; face.state = tag; const { side } = face, flying = p > 0 && p < 1;
    const put = (g, f, n, m) => { const P = g.attributes.position.array, B = g.attributes.below.array, A = g.attributes.air.array, uv = g.attributes.uv.array; for (let k = 0; k < n * m; k++) { f(uv[k * 2], 1 - uv[k * 2 + 1]); P[k * 3] = V.x; P[k * 3 + 1] = V.y; P[k * 3 + 2] = V.z; const x = clamp(V.x, -EDGE + .03, EDGE - .03), z = under(x); B[k * 3] = x; B[k * 3 + 1] = clamp(V.y, -H / 2 + .03, H / 2 - .03); B[k * 3 + 2] = z; A[k] = flying ? soft((V.z - z - .12) / .75) : 0; } g.computeVertexNormals(); for (const a of ['position', 'below', 'normal', 'air']) g.attributes[a].needsUpdate = true; };
    put(face.page.geometry, (u, v) => onPage(c, side, u * W, v * H, .004), N, ROWS + 1);
    for (const q of face.prints) {
      const cs = Math.cos(q.t), sn = Math.sin(q.t), place = (x, y, h) => onPage(c, side, q.x + x * cs + y * sn, q.y - x * sn + y * cs, .006 + h * press);
      put(q.photo.geometry, (u, v) => place((u - .5) * q.w, (v - .5) * q.h, .022 + .05 * Math.abs(2 * u - 1) ** 5 * v + .035 * v ** 3), 20, 20); q.flat = q.photo.geometry.attributes.position.array.slice();
      const lx = SUN.x * .06, ly = -SUN.y * .06; put(q.shadow.geometry, (u, v) => { place((u - .5) * (q.w + .9) + lx, (v - .5) * (q.h + .9) + ly, .008 / press); }, 26, 12);
      const cq = Math.cos(q.spin), sq = Math.sin(q.spin); put(q.strip.geometry, (u, v) => { const x0 = (u - .5) * 1.12, y0 = (v - .5) * .36, x = x0 * cq - y0 * sq, y = x0 * sq + y0 * cq; place(x, y - q.h / 2 + .03, y > -.03 ? .036 : .036 - .028 * Math.min(1, (-y - .03) / .06)); }, 10, 14);
      if (q.up.value > 0) this.raise(q);
    }
  }
  /** Brings a photograph from the page to the reader. */
  raise(q) {
    const e = soft(q.up.value), P = q.photo.geometry.attributes.position.array, [cx, cy, hw, hh] = this.view.value.toArray(), d = 9, [X, Y, Z] = this.axes;
    const k = Math.min(.9 * 2 * hw * TAN * d / q.w, .8 * 2 * hh * TAN * d / q.h), ox = cx * TAN * d, oy = (cy + hh * .05) * TAN * d, uv = q.photo.geometry.attributes.uv.array;
    for (let i = 0; i < 400; i++) { const x = ox + (uv[i * 2] - .5) * q.w * k, y = oy + (uv[i * 2 + 1] - .5) * q.h * k; for (let c = 0; c < 3; c++) { const a = 'xyz'[c], to = EYE[a] + X[a] * x + Y[a] * y - Z[a] * d; P[i * 3 + c] = mix(q.flat[i * 3 + c], to, e); } }
    q.photo.geometry.attributes.position.needsUpdate = true; q.photo.geometry.computeVertexNormals();
  }
  /** Loads the pages near the open one and lets go of the far ones. */
  async need(wait) {
    const i = Math.round(this.turn().q), jobs = [];
    for (const f of this.faces.values()) {
      const near = Math.abs(f.i - i) <= (f.i > i ? 2 : 1);
      if (near && !f.got) { f.got = Promise.all([this.get(`page-${f.key}.webp`).then((b) => { if (!f.got) return b.close(); f.u.map.value = this.tex(b); this.warm(f.u.map.value); this.pair(f); }), ...f.prints.map((q) => this.get(String(q.n).padStart(3, '0') + '.jpg', this.phone ? { resizeWidth: q.n === 106 ? 1200 : 1000, resizeQuality: 'high' } : {}).then((b) => { if (!f.got) return b.close(); q.map.value = this.tex(b); q.here.value = 1; this.warm(q.map.value); }))]).then(() => this.wake()).catch((e) => { f.got = null; console.warn('A page did not load:', e.message); }); }
      if (!near && f.got && Math.abs(f.i - i) > 2) { f.got = null; this.drop(f); }
      if (near && f.i === i) jobs.push(f.got);
    }
    if (wait) await Promise.all(jobs);
  }
  warm(t) { (this.cold ||= []).push(t); if (!this.raf) this.idle(); }
  /** Pictures go to the graphics chip one at a time while nothing moves, so a page never stutters. */
  idle() { clearTimeout(this.rest); this.rest = setTimeout(() => { if (this.shutting || this.raf || this.hand || !this.gl) return; const t = this.cold?.shift(); if (!t) return; if (t.image && !t.gone) this.gl.initTexture(t); this.idle(); }, 30); }
  /** Each side of a sheet knows the ink on its other side, for the light that comes through. */
  pair(f) { const o = this.faces.get(f.side === 'R' ? f.i + 1 + 'L' : f.i - 1 + 'R'); if (o) { o.u.other.value = f.u.map.value; f.u.other.value = o.u.map.value; } }
  drop(f) { const free = (t) => { if (t && t !== this.blank) { t.gone = true; t.dispose(); t.image?.close?.(); } }; free(f.u.map.value); f.u.map.value = this.blank; this.pair(f); for (const q of f.prints) { free(q.map.value); q.map.value = null; q.here.value = 0; } }

  // ---------------------------------------------- where we are. Laptop: one step is a spread. Phone: left page, right page, turn.
  get last() { return this.phone ? SPREADS * 2 - 1 : SPREADS - 1; }
  turn(pos = this.pos) { pos = clamp(pos, 0, this.last); if (!this.phone) return { q: pos, side: .5 }; const i = Math.floor(pos / 2), v = pos - i * 2; return v <= 1 ? { q: i, side: v } : { q: i + v - 1, side: 1 - soft(v - 1) }; }
  jump(spread) { this.pos = this.goal = clamp(this.phone ? spread * 2 : spread, 0, this.last); this.vel = 0; this.tell(); }
  go(d) { if (this.scenery) return this.onleave?.(d); if (this.lifted) return this.lift(null); const to = clamp(Math.round(this.goal) + d, 0, this.last); if (Math.abs(to - this.pos) > 2.2) return; if (to === this.goal) { if (this.onend && Math.abs(this.pos - this.goal) < .05) { this.onend(d); this.close(); } return; } this.goal = to; this.lean = .8; this.used(); if (this.still) { this.pos = to; this.vel = 0; } this.tell(); this.need(); this.wake(); }
  used() { this.root.classList.add('used'); }
  size(first) {
    const w = this.root.clientWidth, h = this.root.clientHeight, a = w / h, was = this.phone; if (!w || !h) return; this.w = w; this.h = h; const at = first ? 0 : this.turn().q; this.phone = a < .95; this.root.classList.toggle('one', this.phone);
    if (!first && was !== this.phone) { if (this.scenery) this.onleave?.(0); this.jump(Math.round(at)); } this.gl.setPixelRatio(Math.min(devicePixelRatio, this.phone ? 2.5 : 2)); this.gl.setSize(w, h, false); this.wake(); this.spotsAt = '';
  }
  ndc(x, y, z) { const v = new THREE.Vector3(x, y, z).applyMatrix4(this.stillView); return v; }
  frame() {
    const { side } = this.turn(), a = this.w / this.h, top = this.ndc(0, H / 2, .2).y, low = this.ndc(0, -H / 2, .2).y, wide = this.ndc(EDGE, -H / 2, .2).x; let hw, cx, cy;
    if (this.phone) { hw = Math.min(Math.max(wide / 2 / .935, (top - low) / 2 / .8 * a), a, .8); cx = mix(-1, 1, side) * Math.max(0, Math.min(wide / 2, 1 - hw)); cy = (top + low) / 2 + .02; }
    else { const z = soft(this.on.value) * .5, fit = Math.max((top - low) / 2 / .95 * a, wide / .97); hw = mix(.985, Math.min(.985, fit), z * 2); cx = 0; }
    const hh = hw / a; if (!this.phone) cy = mix(low - .035 * hh + hh * .965, (top + low) / 2, soft(this.on.value)); cy = clamp(cy, -1 + hh, 1 - hh); this.view.value.set(cx, cy, hw, hh);
    this.cam.projectionMatrix.makeScale(1 / hw, 1 / hh, 1).multiply(new THREE.Matrix4().makeTranslation(-cx, -cy, 0)).multiply(this.lens); this.cam.projectionMatrixInverse.copy(this.cam.projectionMatrix).invert();
  }

  // ---------------------------------------------- drawing, only while something moves
  wake() { if (!this.raf && !this.shutting) { this.then = performance.now(); this.raf = requestAnimationFrame((t) => this.tick(t)); } }
  tick(t) {
    this.raf = 0; const dt = Math.min(.034, Math.max(.001, (t - this.then) / 1000)); this.then = t; let busy = false;
    if (!this.hand?.on) { const k = 34, c = 11.4, n = 4; for (let i = 0; i < n; i++) { this.vel += (k * (this.goal - this.pos) - c * this.vel) * dt / n; this.pos += this.vel * dt / n; } if (Math.abs(this.goal - this.pos) < .002 && Math.abs(this.vel) < .03) { this.pos = this.goal; this.vel = 0; } else busy = true; }
    for (const f of this.faces.values()) for (const q of f.prints) { const to = this.lifted === q ? 1 : 0; if (q.up.value !== to) { const s = this.still ? 1 : dt / .55; q.up.value = to ? Math.min(1, q.up.value + s) : Math.max(0, q.up.value - s); f.state = ''; busy = true; } }
    if (this.scenery) { busy = true; const g = this.scenery, k = this.still ? 1 : dt / .8; this.on.value = g.leaving ? Math.max(0, this.on.value - k) : Math.min(1, this.on.value + k); g.paint(dt, this.on.value); this.film.value.needsUpdate = true; if (g.leaving && this.on.value === 0) { this.scenery = null; g.done(); } }
    if (busy && this.tool && Math.abs(this.goal - this.pos) > .01) this.unhand(); this.draw(); if (busy) { this.raf = requestAnimationFrame((t) => this.tick(t)); } else { this.place(); this.idle(); }
  }
  draw() {
    if (this.shutting === 2) return; const { q } = this.turn(), i = Math.min(SPREADS - 1, Math.floor(q)), p = q - i; this.frame();
    const show = new Map(), under = (k) => clamp(k * 1.6 - .2, .12, 1); if (p <= .0004) { show.set(i + 'L', 1); show.set(i + 'R', 0); this.moving = false; }
    else { if (!this.moving) { this.moving = true; this.dir = (this.hand?.d || Math.sign(this.goal - this.pos) || 1); } show.set(i + 'L', 1); show.set(i + 1 + 'R', 0); show.set(i + 'R', p); show.set(i + 1 + 'L', p); }
    const on = p > .0004, near = soft(Math.min(p, 1 - p) * 11); let lifting = 0; if (on) bend(this.sheet ||= sheet(), p, this.dir, this.lean);
    for (const f of this.faces.values()) {
      const s = show.get(f.key); f.group.visible = s !== undefined; if (s === undefined) continue; const fly = on && ((f.i === i && f.side === 'R') || (f.i === i + 1 && f.side === 'L')), gap = f.side === 'L' ? Math.min(1, (1 - p) * 14) : Math.min(1, p * 14), room = (.11 * gap - .003) / .075, covered = on && !fly && gap < .08;
      const press = !on ? 1 : fly ? under(f.i === i ? 1 - p : p) : Math.min(under(f.i === i ? 1 - p : p), room > .8 ? 1 : Math.max(.01, room));
      this.lay(f, fly ? this.sheet : FLAT[f.side === 'L' ? 1 : 0], s, press); f.u.casting.value = on && !fly ? near : 0; for (const q of f.prints) q.photo.visible = q.shadow.visible = q.strip.visible = !covered; f.u.moving.value = fly ? 1 : 0; for (const q of f.prints) if (q.up.value > 0) lifting = Math.max(lifting, soft(q.up.value));
    }
    const gl = this.gl; this.one.value = on ? near : 0; this.all.dim.value = .72 * lifting;
    if (on) { this.ghost.geometry = this.faces.get(i + 'R').page.geometry; const a = gl.getClearAlpha(); gl.setClearColor(0, 0); [this.cast, this.near].forEach((t, k) => { this.ghost.material = this.seen[k]; gl.setRenderTarget(t); gl.clear(); gl.render(this.ghosts, this.cam); }); gl.setRenderTarget(null); gl.setClearColor(0x1d0d07, a); }
    gl.clear(); gl.render(this.scene, this.cam);
  }

  // ---------------------------------------------- a scene on the open pages
  /** paint(dt, k) draws into the canvas; k goes 0..1 while the scene comes and back to 0 when it leaves. input(kind, x, y) gets the hand, in page units. */
  open(canvas, { paint, input }) {
    if (this.scenery) return; this.lift(null); this.unhand(); const t = this.tex(canvas); t.flipY = true; t.generateMipmaps = false; t.minFilter = THREE.LinearFilter; this.film.value = t; this.span.value.set(...(this.phone ? [W, W] : [0, W * 2]));
    this.scenery = { paint, input, leaving: false }; this.root.classList.add('scene'); this.wake();
  }
  shut() { const g = this.scenery; if (!g) return Promise.resolve(); return g.gone ||= new Promise((r) => { g.leaving = true; g.done = () => { this.film.value.dispose(); this.film.value = this.blank; this.on.value = 0; this.root.classList.remove('scene'); this.spotsAt = ''; r(); }; this.wake(); }); }
  /** The print of a page keeps what its scene ended with. */
  keep(k, picture) { const q = this.faces.get(k).prints[0]; if (!q?.map.value) return picture.close?.(); const was = q.map.value; q.map.value = this.tex(picture); was.dispose(); was.image?.close?.(); this.wake(); }
  unhand() { this.tool?.remove(); this.tool = null; }

  // ---------------------------------------------- hands
  /** Screen point -> the page under it. */
  touch(x, y) { const [cx, cy, hw, hh] = this.view.value.toArray(), nx = cx + (x / this.w * 2 - 1) * hw, ny = cy + (1 - y / this.h * 2) * hh, [X, Y, Z] = this.axes, r = X.clone().multiplyScalar(nx * TAN).addScaledVector(Y, ny * TAN).sub(Z), k = (.24 - EYE.z) / r.z; return { x: EYE.x + r.x * k, y: EYE.y + r.y * k }; }
  press(k) { const b = DO[k]; if (!b || this.scenery || Math.abs(this.pos - this.goal) > .02) return; if (b[1] === 'next') return this.go(1); this.used(); this.unhand(); this.onpress?.(b[1], k); }
  /** Where the print of a world lies on the screen. */
  rect(k) { const q = this.faces.get(k).prints[0]; if (!q) return null; const [a, b, c, d] = this.box(q.x, q.y, q.w, q.h, q.t, q.side); return { x: a, y: b, w: c, h: d }; }
  box(x0, y0, w, h, t, side) { const [cx, cy, hw, hh] = this.view.value.toArray(), X = [], Y = []; for (const [a, b] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) { const v = this.ndc(x0 + a * w / 2 - (side === 'L' ? EDGE : 0), H / 2 - y0 - b * h / 2, .24); X.push(((v.x - cx) / hw + 1) / 2 * this.w); Y.push((1 - (v.y - cy) / hh) / 2 * this.h); } const x = Math.min(...X), y = Math.min(...Y); return [x, y, Math.max(...X) - x, Math.max(...Y) - y]; }
  /** The open pages on the screen; on a phone the one page. */
  sheetRect() { const L = this.box(W / 2, H / 2, W, H, 0, 'L'), R = this.box(W / 2, H / 2, W, H, 0, 'R'); return this.phone ? L : [L[0], L[1], R[0] + R[2] - L[0], L[3]]; }
  hit(x, y) { const p = this.touch(x, y), i = Math.round(this.turn().q), side = p.x < 0 ? 'L' : 'R', u = side === 'R' ? p.x : p.x + EDGE, v = H / 2 - p.y; if (Math.abs(p.x) > EDGE || v < 0 || v > H) return null; const f = this.faces.get(i + side); return { side, world: null, print: f.prints.find((q) => { const dx = u - q.x, dy = v - q.y, c = Math.cos(q.t), s = Math.sin(q.t); return Math.abs(dx * c - dy * s) < q.w / 2 && Math.abs(dx * s + dy * c) < q.h / 2; }) }; }
  lift(q) { if (q && (Math.abs(this.pos - this.goal) > .02 || !q.here.value)) return; const was = this.lifted; this.lifted = q || null; this.root.classList.toggle('lifted', !!q); if (q) { this.used(); this.root.querySelector('.said').textContent = q.alt; } else if (was) this.tell(); this.wake(); }
  tell() { const { q, side } = this.turn(this.goal), i = Math.round(q); this.root.classList.toggle('first', this.goal === 0); this.root.classList.toggle('end', this.goal === this.last); this.onturn?.(i, this.pos !== this.goal); this.unhand(); const here = this.phone ? [side < .5 ? 'L' : 'R'] : ['L', 'R'], seen = here.flatMap((s) => (PRINTS[i + s] || []).map((r) => r[6])); this.root.querySelector('.said').textContent = seen.join('. ') + ''; }
  /** Real buttons over the photographs, for the keyboard and for screen readers. */
  place() {
    const { q, side } = this.turn(), i = Math.round(q), tag = `${i} ${side} ${this.w} ${this.h}`; if (this.spotsAt === tag || this.scenery) return; this.spotsAt = tag; const held = this.spots.contains(document.activeElement); this.spots.replaceChildren(); const [cx, cy, hw, hh] = this.view.value.toArray();
    for (const s of this.phone ? [side < .5 ? 'L' : 'R'] : ['L', 'R']) { for (const r of this.faces.get(i + s).prints) if (!isWorld(r)) this.spot(this.box(r.x, r.y, r.w, r.h, r.t, s), r.alt, () => this.lift(this.lifted === r ? null : r)); const k = DO[i + s]; if (k && !this.scenery) { this.unhand(); const w = 3.5; this.tool = ink(k[0], { box: this.box(2.62, k[2] || 5.94, w, w * .365, 0, s), host: this.root, touched: () => { this.used(); this.ontouch?.(); }, done: () => setTimeout(() => this.press(i + s), 160) }); this.tool.scene = k[1]; requestAnimationFrame(() => this.tool?.show()); } }
    if (held) this.canvas.focus({ preventScroll: true });
  }
  spot([x, y, w, h], label, act) { const b = document.createElement('button'); b.setAttribute('aria-label', label); b.style.cssText = `left:${x}px;top:${y}px;width:${w}px;height:${h}px`; b.onclick = act; this.spots.append(b); return b; }
  listen() {
    const c = this.canvas, on = (el, k, f, o = {}) => el.addEventListener(k, f, { signal: this.off.signal, ...o }), px = (e) => { const r = c.getBoundingClientRect(); return [e.clientX - r.left, e.clientY - r.top]; };
    on(window, 'resize', () => this.size()); on(this.root.querySelector('.back'), 'click', () => this.go(-1)); on(this.root.querySelector('.turn.on'), 'click', () => this.go(1));
    on(window, 'keydown', (e) => { if (this.away || e.metaKey || e.ctrlKey || e.altKey) return; const d = { ArrowRight: 1, ArrowDown: 1, PageDown: 1, ArrowLeft: -1, ArrowUp: -1, PageUp: -1 }[e.key]; if (d) { e.preventDefault(); e.stopImmediatePropagation(); this.go(d); } else if (e.key === 'Escape' && this.scenery) { e.preventDefault(); this.onleave?.(0); } else if (e.key === 'Escape') { e.preventDefault(); e.stopImmediatePropagation(); this.lift(null); } }, { capture: true });
    const spot = (x, y) => { const p = this.touch(x, y); return [p.x + (this.phone ? 0 : EDGE), H / 2 - p.y]; }; on(c, 'pointerdown', (e) => { if (e.button || this.hand) return; this.ontouch?.(); const [x, y] = px(e); if (this.scenery) { this.scenery.hand = e.pointerId; c.setPointerCapture(e.pointerId); this.scenery.input('down', ...spot(x, y)); return; } this.hand = { id: e.pointerId, x, y, at: this.pos, t: performance.now(), on: false, v: 0, lx: x }; c.setPointerCapture(e.pointerId); });
    on(c, 'pointermove', (e) => {
      const [x, y] = px(e), g = this.hand; if (this.scenery) { if (this.scenery.hand === e.pointerId) this.scenery.input('move', ...spot(x, y)); return; } if (!g) { if (e.pointerType === 'mouse') { const h = this.lifted ? null : this.hit(x, y); this.root.classList.toggle('hot', !!(h?.world || (h?.print && isWorld(h.print)))); c.style.cursor = this.lifted || h?.print || h?.world ? 'pointer' : h ? 'grab' : 'default'; } return; } if (e.pointerId !== g.id || this.lifted) return;
      const dx = x - g.x; if (!g.on) { if (Math.abs(dx) < 7 || Math.abs(dx) < Math.abs(y - g.y) * .8) return; g.on = true; g.d = dx < 0 ? 1 : -1; g.base = clamp(Math.round(this.pos), 0, this.last); g.at = this.pos; g.x0 = x; this.used(); const P = this.touch(g.x, g.y); this.lean = P.y > 1.2 ? -1 : 1; g.from = P.x; c.style.cursor = 'grabbing'; this.vel = 0; this.moving = this.moving && Math.abs(this.pos - Math.round(this.pos)) > .0005; }
      const move = x - g.x0, lo = Math.max(0, g.base - 1), hi = Math.min(this.last, g.base + 1); let to;
      if (this.phone) to = g.at - move / (this.w * .86);
      else { // the edge of the sheet stays under the hand
        const X = this.touch(x, y).x, reach = g.d > 0 ? Math.max(3.2, g.from + EDGE * .85) : Math.max(3.2, EDGE * .85 - g.from), done = clamp((g.d > 0 ? g.from - X : X - g.from) / reach, -.0, 1); to = g.at + g.d * follow(done); }
      to = clamp(to, lo, hi); const t = performance.now(), dtm = Math.max(1, t - (g.lt || g.t)); g.v = mix(g.v, (to - this.pos) / dtm * 1000, .5); g.lt = t; this.pos = to; this.wake();
    });
    const up = (e) => { if (this.scenery?.hand === e.pointerId) { this.scenery.hand = null; this.scenery.input('up', ...spot(...px(e))); return; } const g = this.hand; if (!g || e.pointerId !== g.id) return; this.hand = null; c.style.cursor = ''; const [x, y] = px(e);
      if (!g.on) { if (e.type === 'pointerup' && Math.hypot(x - g.x, y - g.y) < 9 && performance.now() - g.t < 600) { if (this.lifted) return this.lift(null); const h = this.hit(x, y); if (h?.world) this.press(h.world); else if (h?.print) isWorld(h.print) ? this.press(h.print.key) : this.lift(h.print); else if (h) this.go(h.side === 'R' ? 1 : -1); } else if (e.type === 'pointerup' && e.pointerType === 'touch' && Math.abs(y - g.y) > 50) this.go(y < g.y ? 1 : -1); return; }
      const v = performance.now() - (g.lt || 0) > 90 ? 0 : clamp(g.v, -5, 5), lo = Math.max(0, g.base - 1), hi = Math.min(this.last, g.base + 1); let to = Math.round(this.pos + v * .16); if (Math.abs(v) < .5) to = Math.round(this.pos); this.goal = clamp(to, lo, hi); this.vel = v * .6; if (this.still) { this.pos = this.goal; this.vel = 0; } this.tell(); this.need(); this.wake(); };
    on(c, 'pointerup', up); on(c, 'pointercancel', up);
    let sum = 0, last = 0, held = false, size = 0; on(this.root, 'wheel', (e) => { e.preventDefault(); e.stopPropagation(); if (e.ctrlKey || this.hand) return; const d = Math.abs(e.deltaX) > Math.abs(e.deltaY) ? e.deltaX : e.deltaY, t = e.timeStamp; if (t - last > 200) { sum = 0; held = false; } else if (held && Math.abs(d) > size * 1.7 + 12 && t - this.wheeled > 550) { sum = 0; held = false; } last = t; size = Math.abs(d); if (held) return; sum += d * (e.deltaMode ? 30 : 1); if (Math.abs(sum) > 24) { held = true; this.wheeled = t; this.go(sum > 0 ? 1 : -1); } }, { passive: false });
    on(c, 'webglcontextlost', (e) => e.preventDefault()); on(c, 'webglcontextrestored', () => { for (const f of this.faces.values()) f.state = ''; this.wake(); });
  }

  // ---------------------------------------------- opening and closing
  grow(back) {
    if (this.still) return this.root.animate([{ opacity: 0 }, { opacity: 1 }], { duration: 180, direction: back ? 'reverse' : 'normal', fill: 'both' }).finished;
    const [cx, cy, hw, hh] = this.view.value.toArray(), sx = (n) => ((n - cx) / hw + 1) / 2 * this.w, sy = (n) => (1 - (n - cy) / hh) / 2 * this.h, a = this.ndc(-EDGE - .25, -H / 2 - .18, .1), b = this.ndc(0, H / 2 + .18, .1), x = Math.max(0, sx(a.x)), r = Math.min(this.w, sx(-a.x)), y = Math.max(0, sy(b.y)), l = Math.min(this.h, sy(a.y)), f = this.from, k = f ? Math.max(f.w / (r - x), f.h / (l - y)) : .94;
    const T = f ? `translate(${f.x + f.w / 2 - k * (x + r) / 2}px,${f.y + f.h / 2 - k * (y + l) / 2}px) scale(${k})` : `translate(${this.w * .03}px,${this.h * .03}px) scale(.94)`;
    const A = { transform: T, clipPath: `inset(${y}px ${this.w - r}px ${this.h - l}px ${x}px round 8px)`, opacity: 0, offset: 0 }, B = { opacity: 1, offset: .22 }, C = { transform: 'none', clipPath: 'inset(0px 0px 0px 0px round 0px)', opacity: 1, offset: 1 };
    return this.root.animate([A, B, C], { duration: back ? 520 : 820, easing: back ? 'cubic-bezier(.5,0,.75,.3)' : 'cubic-bezier(.2,.75,.2,1)', direction: back ? 'reverse' : 'normal', fill: 'both' }).finished;
  }
  close() {
    return this.closing ||= (async () => {
      this.shutting = 1; cancelAnimationFrame(this.raf); this.off.abort(); if (this.root.classList.contains('on')) { this.lifted = null; await this.grow(true).catch(() => {}); } this.shutting = 2;
      const free = (o) => { o.traverse((m) => { m.geometry?.dispose(); m.material?.dispose?.(); }); };
      if (this.scene) { for (const f of this.faces.values()) { f.got = null; this.drop(f); } free(this.scene); this.seen.forEach((m) => m.dispose()); for (const k of ['still', 'sunMap']) { const t = this.all[k].value; t.dispose(); t.image?.close?.(); } this.blank.dispose(); this.cast.dispose(); this.near.dispose(); }
      if (this.gl) { this.gl.dispose(); this.gl.forceContextLoss(); } this.root.remove(); document.body.classList.remove('reading'); this.back?.focus?.({ preventScroll: true }); now = null; this.onclose?.();
    })();
  }
}
/** How far the sheet is turned when its edge has travelled this part of the way across. */
const TRAVEL = (() => { const c = sheet(), e0 = EDGE, m = ((ROWS / 2) | 0) * N + N - 1; return seq(41).map((p) => (e0 - bend(c, p, 1, 1).x[m]) / (2 * e0)); })();
function follow(d) { for (let i = 1; i < 41; i++) if (TRAVEL[i] >= d) return clamp((i - 1 + (d - TRAVEL[i - 1]) / Math.max(1e-6, TRAVEL[i] - TRAVEL[i - 1])) / 40); return 1; }
export const diary = () => now;
