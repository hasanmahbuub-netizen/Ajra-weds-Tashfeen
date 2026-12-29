// Copied from earlier versions/before the diary/site/world.js; only the addresses are changed.
// The campus: pictures taken in every direction from standing points, given back their depth,
// so that walking from one point to the next moves near things past far things.
import * as T from 'three';
const FACES = ['px', 'nx', 'py', 'ny', 'pz', 'nz'];
export const V = (p) => new T.Vector3(p[0], p[2], -p[1]);   // Blender axes to page axes
const small = Math.min(screen.width, screen.height) < 600 ? { resizeWidth: 1024, resizeHeight: 1024, resizeQuality: 'high' } : {};   // a phone keeps a quarter of it in memory
const crew = Array.from({ length: 3 }, () => new Worker(new URL('./face.js', import.meta.url))), sent = new Map(); let next = 0;
for (const w of crew) w.onmessage = ({ data }) => { const [ok, no] = sent.get(data.id); sent.delete(data.id); data.e ? no(new Error(data.e)) : ok(data); };
const load = (u, most) => new Promise((ok, no) => { sent.set(++next, [ok, no]); crew[next % 3].postMessage({ id: next, url: new URL(u, location.href).href, most }); });
/** Pictures go to the graphics chip in strips, a few thousandths of a second in each frame, into places that are used again and again. */
const jobs = [], spare = new Map();
export function carry(gl, ms) {
  const c = gl.getContext(), end = performance.now() + ms; if (!jobs.length) return;
  c.pixelStorei(c.UNPACK_FLIP_Y_WEBGL, false); c.pixelStorei(c.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false); c.pixelStorei(c.UNPACK_ALIGNMENT, 4); c.pixelStorei(c.UNPACK_COLORSPACE_CONVERSION_WEBGL, c.NONE); c.bindBuffer(c.PIXEL_UNPACK_BUFFER, null); c.activeTexture(c.TEXTURE0);
  do {
    const J = jobs[0], n = J.n, rows = Math.min(128, n - J.y); if (J.N.gone) { jobs.shift(); J.done(null); continue; }
    if (!J.t) { J.t = spare.get(n)?.pop(); if (!J.t) { J.t = c.createTexture(); c.bindTexture(c.TEXTURE_2D, J.t); c.texStorage2D(c.TEXTURE_2D, 1, c.RGBA8, n, n); for (const [k, v] of [[c.TEXTURE_MIN_FILTER, c.LINEAR], [c.TEXTURE_MAG_FILTER, c.LINEAR], [c.TEXTURE_WRAP_S, c.CLAMP_TO_EDGE], [c.TEXTURE_WRAP_T, c.CLAMP_TO_EDGE]]) c.texParameteri(c.TEXTURE_2D, k, v); } }
    c.bindTexture(c.TEXTURE_2D, J.t); c.texSubImage2D(c.TEXTURE_2D, 0, 0, J.y, n, rows, c.RGBA, c.UNSIGNED_BYTE, J.d, J.y * n * 4); J.y += rows;
    if (J.y >= n) { jobs.shift(); const t = new T.ExternalTexture(J.t); t.userData = { t: J.t, n }; J.done(t); }
  } while (jobs.length && performance.now() < end);
  gl.resetState();
}
const keepTex = (t) => { const { t: g, n } = t.userData; if (!spare.has(n)) spare.set(n, []); spare.get(n).push(g); };

/** The hall when a film runs: low = how far the lights are down, lamp = where the screen is, tone = the colour it throws. */
export const HALL = { low: { value: 0 }, lamp: { value: new T.Vector3() }, tone: { value: new T.Vector3(.5, .5, .5) } };
const LOOK = /* glsl */`
uniform float low; uniform vec3 lamp, tone;
vec3 night(vec3 c, vec3 w) { vec3 r = w - lamp; return c * mix(vec3(1.), vec3(.075, .07, .1) + tone * 32. / (32. + dot(r, r)), low); }
uniform sampler2D f0, f1, f2, f3, f4, f5;
#ifdef GROWS
uniform sampler2D l0, l1, l2, l3, l4, l5; uniform float sharp;
#define PIC(f, l, q) (sharp >= 1. ? texture2D(f, q).rgb : mix(texture2D(l, q).rgb, texture2D(f, q).rgb, sharp))
#else
#define PIC(f, l, q) texture2D(f, q).rgb
#endif
vec3 look(vec3 d) {
  vec3 s = vec3(-d.x, d.y, d.z), a = abs(s);
  if (a.x >= a.y && a.x >= a.z) { vec2 q = vec2(s.x > 0. ? -s.z : s.z, -s.y) / a.x * .5 + .5; return s.x > 0. ? PIC(f0, l0, q) : PIC(f1, l1, q); }
  if (a.y >= a.z) { vec2 q = vec2(s.x, s.y > 0. ? s.z : -s.z) / a.y * .5 + .5; return s.y > 0. ? PIC(f2, l2, q) : PIC(f3, l3, q); }
  vec2 q = vec2(s.z > 0. ? s.x : -s.x, -s.y) / a.z * .5 + .5; return s.z > 0. ? PIC(f4, l4, q) : PIC(f5, l5, q);
}`;

const worker = new Worker(new URL('./mesh.js', import.meta.url)), asked = new Map(); let turn_ = 0;
worker.onmessage = ({ data }) => { asked.get(data.id)(data); asked.delete(data.id); };
const bend = (buf, dw, dh, at, most) => new Promise((done) => { asked.set(++turn_, done); worker.postMessage({ id: turn_, buf, dw, dh, at, most }, [buf]); });

export class Place {
  constructor(id) { this.id = id; this.nodes = new Map(); this.low = new Map(); }
  async open() {
    this.data ??= await (await fetch(`../places/${this.id}/place.json?v=${STAMPS[this.id]}`)).json();
    this.at = this.data.points.map(V);
    return this;
  }
  /** Standing point n (from 1): its depth as a mesh, its six pictures. */
  node(n, low = false) {
    const all = low ? this.low : this.nodes; let N = all.get(n);
    if (N) { N.used = performance.now(); return N; }
    N = { n, ready: false, used: performance.now(), pos: this.at[n - 1], tex: [], low }; all.set(n, N);
    N.loading = this.fill(N).catch((e) => { console.error(e); all.delete(n); });
    return N;
  }
  async fill(N) {
    const id = String(N.n).padStart(2, '0'), base = `../places/${this.id}/${id}_`;
    const [buf, ...im] = await Promise.all([fetch(base + 'depth.bin?v=' + STAMPS[this.id]).then((r) => r.arrayBuffer()), ...FACES.map((f) => load(`${base}${f}.jpg?v=${STAMPS[this.id]}`, N.low ? 384 : small.resizeWidth ?? 4096))]);
    const { D, P, C, dw, dh } = await bend(buf, this.data.dw, this.data.dh, N.pos.toArray(), N.low ? 320 : small.resizeWidth ? 640 : 4096), W = dw + 1; N.depth = D; N.dw = dw; N.dh = dh;
    const index = (this.index ??= {}); if (!index[dw]) {   // the same for every point of a place
      const I = new Uint32Array(dw * (dh - 1) * 6); let q = 0;
      for (let j = 0; j < dh - 1; j++) for (let i = 0; i < dw; i++) { const k = j * W + i; I[q++] = k; I[q++] = k + W; I[q++] = k + 1; I[q++] = k + 1; I[q++] = k + W; I[q++] = k + W + 1; }
      index[dw] = new T.BufferAttribute(I, 1);
    }
    const g = new T.BufferGeometry(); g.setAttribute('position', new T.BufferAttribute(P, 3)); g.setAttribute('sure', new T.BufferAttribute(C, 1)); g.setIndex(index[dw]);
    g.boundingSphere = new T.Sphere(N.pos, 1e4); N.geo = g;
    const U = N.uniforms = { at: { value: N.pos }, sharp: { value: 1 }, ...HALL };
    for (let k = 0; k < 6; k++) {
      const t = await new Promise((done) => jobs.push({ N, n: im[k].n, d: new Uint8Array(im[k].d), y: 0, done })); im[k].d = null; if (!t) return; N.tex.push(t); U['f' + k] = { value: t }; U['l' + k] = { value: t };
    }
    N.mat = new T.ShaderMaterial({ uniforms: U, defines: { GROWS: 1 }, side: T.DoubleSide,
      vertexShader: `attribute float sure; varying float vS; varying vec3 vD; uniform vec3 at; void main(){ vS = sure; vD = position - at; gl_Position = projectionMatrix * viewMatrix * vec4(position, 1.); }`,
      fragmentShader: LOOK + `varying float vS; varying vec3 vD; uniform vec3 at; void main(){ vec3 n = normalize(cross(dFdx(vD), dFdy(vD))); float flat_ = abs(dot(n, normalize(vD)));
        bool torn = vS < .8 && flat_ < .2;   // a sheet stretched from the edge of one thing to the next: nothing is really there, so anything real goes in front of it
        gl_FragDepth = torn ? .99992 + .00005 * gl_FragCoord.z : gl_FragCoord.z; gl_FragColor = vec4(night(look(vD), vD + at), torn ? 0. : max(vS, .6)); }` });
    N.mesh = new T.Mesh(g, N.mat); N.mesh.frustumCulled = false; N.born = performance.now(); N.ready = true;
  }
  /** How far one can see from point n towards a direction. */
  reach(N, dir) {
    const { dw, dh } = N, a = (Math.atan2(dir.x, -dir.z) / (2 * Math.PI) + 1) % 1, t = Math.acos(T.MathUtils.clamp(dir.y / dir.length(), -1, 1)) / Math.PI;
    return N.depth[Math.round(t * (dh - 1)) * dw + Math.round(a * dw) % dw];
  }
  drop(N) { N.gone = true; N.tex.forEach(keepTex); N.geo?.setIndex(null).dispose(); N.mat?.dispose(); (N.low ? this.low : this.nodes).delete(N.n); }
}

/** A photograph on a wall, a table or a banner. It takes the light that falls on the paper there. */
export function paper(quad) {
  const g = new T.BufferGeometry(), [bl, br, tr, tl] = [quad.bl, quad.br, quad.tr, quad.tl].map(V);
  g.setAttribute('position', new T.BufferAttribute(new Float32Array([bl, br, tr, tl].flatMap((v) => v.toArray())), 3));
  g.setAttribute('uv', new T.BufferAttribute(new Float32Array([0, 0, 1, 0, 1, 1, 0, 1]), 2)); g.setIndex([0, 1, 2, 0, 2, 3]);
  const w = bl.distanceTo(br), h = bl.distanceTo(tl), centre = bl.clone().add(tr).multiplyScalar(.5), x = br.clone().sub(bl).normalize(), y = tl.clone().sub(bl).normalize(), z = x.clone().cross(y);
  const U = { map: { value: null }, crop: { value: new T.Vector4(1, 1, 0, 0) }, shown: { value: 0 }, pad: { value: new T.Vector2(1, 1) }, glow: { value: quad.screen ? 1 : 0 }, at: { value: null }, ...HALL };
  for (let k = 0; k < 6; k++) U['f' + k] = { value: null };
  const m = new T.Mesh(g, new T.ShaderMaterial({ uniforms: U, side: T.DoubleSide,
    vertexShader: `varying vec2 vU; varying vec3 vW; void main(){ vU = uv; vW = position; vec4 p = viewMatrix * vec4(position, 1.); gl_Position = projectionMatrix * p; vec4 q = projectionMatrix * vec4(p.xyz * .965, 1.); gl_Position.z = q.z / q.w * gl_Position.w; }`,
    fragmentShader: LOOK + `varying vec2 vU; varying vec3 vW; uniform vec3 at; uniform sampler2D map; uniform vec4 crop; uniform vec2 pad; uniform float shown, glow;
      void main(){ vec3 l = night(look(vW - at), vW); vec2 q = (vec2(gl_FrontFacing ? vU.x : 1. - vU.x, vU.y) - .5) * pad + .5; vec3 p = texture2D(map, q * crop.xy + crop.zw).rgb; if (glow > .5 && (q.x < 0. || q.x > 1. || q.y < 0. || q.y > 1.)) p = vec3(.055, .05, .06);
        float e = smoothstep(0., .35, shown * 1.35 - (1. - vU.y) * .22 - length(vU - .5) * .18);   // it comes up like a print in its bath
        vec3 lit = p * mix(min(l * 1.16, vec3(1.12)), vec3(1.), glow);
        gl_FragColor = vec4(mix(l, mix(l * (.55 + .45 * p), lit, e), smoothstep(0., .25, shown)), 1.); }` }));
  m.frustumCulled = true; m.visible = false; g.computeBoundingSphere();
  return { name: quad.name, mesh: m, w, h, centre, quat: new T.Quaternion().setFromRotationMatrix(new T.Matrix4().makeBasis(x, y, z)), normal: z, U, shown: 0 };
}

/** Two points seen at once, each trusted where it can see, over the picture that was there before. */
export class Eye {
  constructor(canvas) {
    this.phone = !!small.resizeWidth; const gl = this.gl = new T.WebGLRenderer({ canvas, antialias: false, powerPreference: 'high-performance', preserveDrawingBuffer: false });
    gl.debug.checkShaderErrors = false; gl.outputColorSpace = T.LinearSRGBColorSpace; gl.autoClear = false; T.ColorManagement.enabled = false;
    this.cam = new T.PerspectiveCamera(60, 1, .04, 1200); this.A = new T.Scene(); this.front = new T.Scene(); this.life = new T.Group();
    const rt = (o = {}) => new T.WebGLRenderTarget(4, 4, { samples: 4, generateMipmaps: false, ...o });
    this.ta = rt(); this.tb = rt(); this.view = rt({ samples: 0 }); this.old = rt({ samples: 0 });
    this.flat = new T.OrthographicCamera(-1, 1, 1, -1, 0, 1); const quad = new T.PlaneGeometry(2, 2), pass = (u, f) => { const s = new T.Scene(), m = new T.ShaderMaterial({ uniforms: u, depthTest: false, depthWrite: false, vertexShader: 'varying vec2 u; void main(){ u = uv; gl_Position = vec4(position.xy, 0., 1.); }', fragmentShader: 'varying vec2 u;' + f }); s.add(new T.Mesh(quad, m)); return { s, u }; };
    this.join = pass({ a: { value: null }, b: { value: null }, t: { value: 0 } }, `uniform sampler2D a, b; uniform float t;
      void main(){ vec4 p = texture2D(a, u), q = texture2D(b, u); float x = (1. - t) * (p.a * p.a + .015), y = t * (q.a * q.a + .015); gl_FragColor = vec4((p.rgb * x + q.rgb * y) / (x + y), 1.); }`);
    this.last = pass({ now: { value: null }, was: { value: null }, mix_: { value: 1 }, push: { value: 0 }, kind: { value: 0 }, dim: { value: 0 }, px: { value: new T.Vector2() }, asp: { value: 1 }, dusk: { value: 0 } }, `uniform sampler2D now, was; uniform float mix_, push, kind, dim, asp; uniform vec2 px;
      float n2(vec2 p){ vec2 i = floor(p), f = fract(p); f = f*f*(3.-2.*f); 
        #define H(q) fract(sin(dot(q, vec2(41.3, 289.1))) * 43758.5)
        return mix(mix(H(i), H(i+vec2(1,0)), f.x), mix(H(i+vec2(0,1)), H(i+vec2(1,1)), f.x), f.y); }
      void main(){ vec3 c = texture2D(now, u).rgb;
        if (dim > .001) { vec3 s = vec3(0.); float r = dim * 15.; for (int i = 0; i < 24; i++) { float k = float(i), a = k * 2.39996, d = sqrt((k + .5) / 24.) * r; s += texture2D(now, u + vec2(cos(a), sin(a)) * d * px).rgb; } c = mix(c, s / 24. * mix(1., .5, dim), smoothstep(0., .25, dim)); }
        if (mix_ < 1. && kind > 1.5) {   // the day goes by: its light crosses the place and leaves the next hour behind it
          vec3 w = texture2D(was, u).rgb; float p = u.x + (u.y - .5) * .25, f = mix_ * 1.9 - .45, m = 1. - smoothstep(f - .3, f + .3, p), g = exp(-pow((p - f) / .24, 2.)) * sin(3.1416 * mix_);
          c = mix(w, c, m); c += vec3(1., .60, .34) * g * .30 * (.35 + c); }
        else if (mix_ < 1. && kind > .5) {   // two leaves of a door slide apart
          float o = mix_ * .52, d = abs(u.x - .5); vec3 w = texture2D(was, vec2(u.x + (u.x < .5 ? o : -o), u.y)).rgb; float open_ = smoothstep(o, o - 2. * px.x, d);
          w *= 1. - .30 * exp(-(d - o) * 40.) * smoothstep(0., .04, mix_); c *= 1. - .45 * exp(-(o - d) * 26.) * (1. - mix_); c = mix(w, c, open_); }
        else if (mix_ < 1.) { vec2 v = (u - .5) / (1. + push * mix_ * .35) + .5; vec3 w = texture2D(was, v).rgb; float m = n2(u * vec2(asp, 1.) * 3.) * .55 + n2(u * vec2(asp, 1.) * 9.) * .15 + length((u - .5) * vec2(asp, 1.)) * .3; c = mix(w, c, smoothstep(m - .28, m + .28, mix_ * 1.56 - .28)); }
        vec2 q = u - .5; c *= 1. - dot(q, q) * .26; gl_FragColor = vec4(c + (fract(sin(dot(gl_FragCoord.xy, vec2(12.9898, 78.233))) * 43758.5453) - .5) / 255., 1.); }`);
  }
  size(w, h, dpr) { this.gl.setPixelRatio(dpr); this.gl.setSize(w, h, false); const W = Math.round(w * dpr), H = Math.round(h * dpr); for (const t of [this.ta, this.tb, this.view, this.old]) t.setSize(W, H); this.cam.aspect = w / h; this.last.u.px.value.set(1 / W, 1 / H); this.last.u.asp.value = w / h; }
  /** Keeps what is on screen, to dissolve out of. */
  hold(push = 0) { [this.view, this.old] = [this.old, this.view]; this.last.u.mix_.value = 0; this.last.u.push.value = push; }
  pass(N, papers, target) {
    const s = this.A; s.clear(); s.add(N.mesh); if (this.life.children.length) s.add(this.life); if (this.thread) s.add(this.thread); if (this.people?.visible && !this.apart) s.add(this.people);
    for (const p of papers) { p.U.at.value = N.pos; for (let k = 0; k < 6; k++) p.U['f' + k].value = N.tex[k]; p.mesh.visible = p.shown > .001; p.U.shown.value = p.shown; s.add(p.mesh); }
    this.gl.setRenderTarget(target); this.gl.clear(); this.gl.render(s, this.cam);
  }
  /** One view, from the standing point Na towards Nb, into a picture. */
  scene(Na, Nb, t, papers, target = this.view) {
    const g = this.gl; this.pass(Na, papers, this.ta); const both = Nb && t > .0005; if (both) this.pass(Nb, papers, this.tb);
    const j = this.join.u; j.a.value = this.ta.texture; j.b.value = both ? this.tb.texture : this.ta.texture; j.t.value = both ? t : 0;
    g.setRenderTarget(target); g.render(this.join.s, this.flat);
  }
  /** What stays on the screen while the world changes: the name of the place, and before it the two of them. */
  over() {
    const g = this.gl, w = this.word;
    if (!this.lay) { const quad = new T.PlaneGeometry(2, 2), mk = (u, f, o) => { const s = new T.Scene(), m = new T.Mesh(quad, new T.ShaderMaterial({ uniforms: u, transparent: true, depthTest: false, depthWrite: false, vertexShader: 'varying vec2 u; uniform vec4 box; void main(){ u = uv; gl_Position = vec4(position.xy * box.zw + box.xy, 0., 1.); }', fragmentShader: f, ...o })); m.frustumCulled = false; s.add(m); return { s, u }; };
      this.lay = { word: mk({ map: { value: null }, box: { value: new T.Vector4() }, a: { value: 1 } }, 'varying vec2 u; uniform sampler2D map; uniform float a; void main(){ vec4 c = texture2D(map, u); gl_FragColor = vec4(c.rgb, c.a * a); }', {}),
        two: mk({ map: { value: null }, box: { value: new T.Vector4(0, 0, 1, 1) } }, 'varying vec2 u; uniform sampler2D map; void main(){ gl_FragColor = texture2D(map, u); }', { blending: T.CustomBlending, blendSrc: T.OneFactor, blendDst: T.OneMinusSrcAlphaFactor }), scene: new T.Scene() }; }
    const L = this.lay, people = this.apart && this.people?.visible;
    if (people) { const a = g.getClearAlpha(); g.setClearColor(0, 0); L.scene.add(this.people); g.setRenderTarget(this.ta); g.clear(); g.render(L.scene, this.cam); g.setRenderTarget(null); g.setClearColor(0, a); }
    if (w && w.a > .003) { L.word.u.map.value = w.map; L.word.u.box.value.set(w.x, w.y, w.w, w.h); L.word.u.a.value = w.a; g.render(L.word.s, this.flat); }
    if (people) { L.two.u.map.value = this.ta.texture; g.render(L.two.s, this.flat); }
  }
  finish() {
    const g = this.gl, l = this.last.u; l.now.value = this.view.texture; l.was.value = this.old.texture; g.setRenderTarget(null); g.clear(); g.render(this.last.s, this.flat); this.over();
    if (this.front.children.length) { g.clearDepth(); g.render(this.front, this.cam); }
  }
}

const STAMPS = {"audi": "86bbfe94", "canteen": "aadbb331", "classroom": "754887e8", "plaza_boishakh": "5b4761b2", "plaza_evening": "a37301ad", "plaza_falgun": "f2ac90ac", "plaza_morning": "23b361dd"};
