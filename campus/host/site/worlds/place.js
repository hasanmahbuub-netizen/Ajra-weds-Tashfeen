// One glide through a finished place (pictures with depth from many standing points), with the two of them in it; then one looks around. The website moves it (scenes.js).
//   place.html?w=gallery&t=9      one moment, for looking at it alone
import * as T from 'three'; import { Eye, Place, paper, V, HALL, carry } from './world.js'; import { pair, flow, clamp, mix, soft } from './people.js'; import { WORLDS } from './worlds.js'; import { PICTURES } from './pictures.js'; import { banner } from './banner.js'; import { air } from './life.js'; import { show } from './show.js';
const q = new URLSearchParams(location.search), W = WORLDS[q.get('w') || 'gallery'], END = W.end, eye = new Eye(document.getElementById('eye')), cam = eye.cam; cam.rotation.order = 'YXZ';
const LIST = await (await fetch('../photos/list.json')).json(), P = new Place(W.place); P.gl = eye.gl; await P.open(); const way = P.at, nodes = way.map((_, i) => i + 1);
const LIGHT = { morning: [[-.5, .8, .6], '#ffe9c8', 2.3, '#dfe6f2', '#b8a48c', 1.7], room: [[.4, .9, .3], '#fff1de', 1.3, '#e6e0d8', '#a89a8c', 1.6], gallery: [[.6, .8, .5], '#ffe6b8', 1.7, '#efe0c4', '#b08a5c', 1.5], falgun: [[.5, .8, -.35], '#ffd9a0', 2.2, '#e8dcd8', '#a88a70', 1.5], boishakh: [[.5, .8, -.5], '#ffe6c4', 2.4, '#f0e8e0', '#c4a890', 2.0], evening: [[.25, .6, .9], '#ffc890', 2.6, '#a596cc', '#94604a', 1.5] };
/* ---------- photographs in the frames ---------- */
const finish = (im) => { const t = new T.Texture(im); t.flipY = false; t.colorSpace = T.NoColorSpace; t.anisotropy = 8; t.minFilter = T.LinearMipmapLinearFilter; t.generateMipmaps = true; t.needsUpdate = true; t.userData = { a: im.width / im.height }; return t; };
const file = async (n) => finish(await createImageBitmap(await (await fetch(`../photos/${String(n).padStart(3, '0')}${n in big ? '' : '_s'}.jpg`)).blob(), { imageOrientation: 'flipY', colorSpaceConversion: 'none' })), big = {};
const papers = P.data.photos.map((o) => paper({ ...o, screen: o.screen || W.place === 'classroom' && o.name === 'PHOTO_1' })), all = PICTURES[W.set] ?? PICTURES.morning, pool = []; let nb = 0;
const slide = +(q.get('slide') ?? W.slide ?? PICTURES.slides[0]); big[slide] = 1;
const film = W.show ? await show(LIST) : null, reel = film && new T.CanvasTexture(film.canvas); if (reel) { reel.colorSpace = T.NoColorSpace; reel.anisotropy = 8; }
await Promise.all(papers.map(async (p) => {
  if (film && p.U.glow.value) { p.U.map.value = reel; p.shown = 1; p.lamp = 1; HALL.lamp.value.copy(p.centre); HALL.tone.value.set(.5, .47, .44); return; }
  const A = p.w / p.h; let t; if (1 / A > 2.2) { const b = await banner(2 * nb++, LIST).catch(() => null); if (!b) return; t = Array.isArray(b) ? finish(b[1] ?? b[0]) : finish(b); if (Array.isArray(b)) { b[0].flipY = false; t = b[0]; t.userData = { a: b[1].width / b[1].height }; t.needsUpdate = true; } }
  else { let n = slide; if (!p.U.glow.value) { if (!pool.length) pool.push(...all); let k = 0, best = 9; pool.slice(0, 14).forEach((m, i) => { const d = Math.abs(Math.log(LIST[m].w / LIST[m].h / A)) + i * .012; if (d < best) { best = d; k = i; } }); n = pool.splice(k, 1)[0]; } t = await file(n); if (p.U.glow.value) { const a = t.userData.a; p.U.pad.value.set(Math.max(1, A / a), Math.max(1, a / A)); p.lamp = 1; } else { const a = t.userData.a, x = a > A ? A / a : 1, y = a > A ? 1 : a / A; p.U.crop.value.set(x, y, (1 - x) / 2, clamp(1 - (LIST[n]?.y ?? .4) - y / 2, 0, 1 - y)); } }
  p.U.map.value = t; p.shown = 1; if (p.lamp) { HALL.lamp.value.copy(p.centre); HALL.tone.value.set(.5, .47, .44); }
}));
/* ---------- the two ---------- */
const people = new T.Group(), sun = new T.DirectionalLight('#fff', 2), sky = new T.HemisphereLight('#fff', '#888', 1.5); people.add(sun, sun.target, sky); let two = null, thing = null, H = {};
const shades = [], shadeOf = () => { const m = new T.ShaderMaterial({ transparent: true, depthWrite: false, blending: T.CustomBlending, blendSrc: T.OneFactor, blendDst: T.OneMinusSrcAlphaFactor, blendSrcAlpha: T.ZeroFactor, blendDstAlpha: T.OneFactor,
  vertexShader: 'varying vec2 u; void main(){ u = uv * 2. - 1.; vec4 p = viewMatrix * modelMatrix * vec4(position, 1.); gl_Position = projectionMatrix * p; vec4 q = projectionMatrix * vec4(p.xyz * .97, 1.); gl_Position.z = q.z / q.w * gl_Position.w; }', fragmentShader: 'varying vec2 u; void main(){ float r = length(u), a = exp(-r * r * 4.) * smoothstep(1., .6, r); gl_FragColor = vec4(0., 0., 0., .6 * a); }' }), s = new T.Mesh(new T.PlaneGeometry(1.15, .95).rotateX(-Math.PI / 2), m); s.renderOrder = 3; shades.push(s); people.add(s); return s; };
const mild = (o) => { const m = new T.MeshBasicMaterial(o); m.onBeforeCompile = (s) => { s.fragmentShader = s.fragmentShader.replace('#include <colorspace_fragment>', ''); }; return m; }, hung = [];
if (W.prints) { eye.people = people; const west = [[29, 1, 266], [262, 10, 28], [103, 107, 12], [268, 102, 261], [263, 9, 270]], east = [[53, 0, 260], [258, 105, 259], [28, 2, 272], [256, 101, 267]];   // three in front of every stall, the two of them in the middle of the last one
  const stall = async (x, y, N, s) => { const wood = mild({ color: '#a8792f' }), rope = new T.Mesh(new T.CylinderGeometry(.012, .012, 3.3, 6).rotateX(Math.PI / 2), mild({ color: '#7a1c22' })); rope.position.set(x, 1.72, -y); people.add(rope);
    await Promise.all(N.map(async (n, i) => { const L = LIST[n], wide = L.w > L.h, w = wide ? 1.04 : .86, h = wide ? .8 : 1.12, C = Object.assign(document.createElement('canvas'), { width: Math.round(w * 760), height: Math.round(h * 760) }), c = C.getContext('2d'), b = await createImageBitmap(await (await fetch(`../photos/${String(n).padStart(3, '0')}.jpg`)).blob()), e = 34, iw = C.width - 2 * e, ih = C.height - 2 * e, k = Math.max(iw / b.width, ih / b.height), sw = iw / k, sh = ih / k;
      c.fillStyle = '#fbf8f1'; c.fillRect(0, 0, C.width, C.height); c.drawImage(b, (b.width - sw) / 2, clamp((L.y ?? .4) * b.height - sh * .45, 0, b.height - sh), sw, sh, e, e, iw, ih); const map = new T.CanvasTexture(C); map.colorSpace = T.NoColorSpace; map.anisotropy = 8;
      const g = new T.Group(), m = new T.Mesh(new T.PlaneGeometry(w, h), mild({ map, color: '#f4eee6', side: T.DoubleSide })); m.position.y = -h / 2 - .03; m.rotation.y = s * Math.PI / 2; g.add(m); for (const d of [-1, 1]) { const q = new T.Mesh(new T.BoxGeometry(.03, .1, .035), wood); q.position.set(s * .012, -.03, d * w * .36); g.add(q); }
      g.position.set(x, 1.72, -(y + s * (i - 1) * 1.1)); g.userData = { s, k: i * 1.7 + y }; people.add(g); hung.push(g); })); };
  await Promise.all([...west.map((N, i) => stall(-5.95, -14.95 - 3.62 * i, N, 1)), ...east.map((N, i) => stall(5.15, -20.6 - 3.62 * i, N, -1))]); }
if (W.act) {
  two = await pair((m) => { m.onBeforeCompile = (s) => { s.fragmentShader = s.fragmentShader.replace('#include <colorspace_fragment>', 'vec3 c_ = 1. - exp(-gl_FragColor.rgb * 1.25); gl_FragColor.rgb = mix(c_ * 12.92, 1.055 * pow(c_, vec3(1. / 2.4)) - .055, step(.0031308, c_));'); }; return m; });
  two.forEach((p) => { people.add(p.root); shadeOf(); }); eye.people = people; const [d, c, k, a, b, h] = LIGHT[W.light], G = 1.5; sun.position.set(...d); sun.color.set(c).convertSRGBToLinear(); sun.intensity = k * G; sky.color.set(a).convertSRGBToLinear(); sky.groundColor.set(b).convertSRGBToLinear(); sky.intensity = h * G;
  const mat = (c, r = .5) => { const m = new T.MeshStandardMaterial({ color: new T.Color(c).convertSRGBToLinear(), roughness: r }); m.onBeforeCompile = (s) => { s.fragmentShader = s.fragmentShader.replace('#include <colorspace_fragment>', 'gl_FragColor.rgb = pow(1. - exp(-gl_FragColor.rgb * 1.25), vec3(1. / 2.2));'); }; return m; };
  if (W.camera) { thing = new T.Group(); const b = new T.Mesh(new T.BoxGeometry(.15, .1, .07), mat('#1d1d20')), l = new T.Mesh(new T.CylinderGeometry(.036, .04, .09, 28).rotateX(Math.PI / 2), mat('#141416', .3)), g = new T.Mesh(new T.CylinderGeometry(.028, .028, .004, 28).rotateX(Math.PI / 2), mat('#5a6f94', .1)), h = new T.Mesh(new T.BoxGeometry(.055, .035, .05), mat('#26262a')); l.position.z = -.075; g.position.z = -.121; h.position.y = .064; thing.add(b, l, g, h); people.add(thing); }
  for (const [x, y] of W.tea ?? []) { const g = new T.Group(), glass = new T.Mesh(new T.CylinderGeometry(.034, .027, .085, 24), mat('#a4561f', .2)), foam = new T.Mesh(new T.CylinderGeometry(.0335, .0335, .006, 24), mat('#d9a06a')); foam.position.y = .044; g.add(glass, foam); g.position.set(x, .805, -y); people.add(g); }
}
/* ---------- the eye ---------- */
const tall = () => innerWidth < innerHeight, keys = () => (tall() && W.tall ? W.tall : W.cam), look = { yaw: 0, pitch: 0 }, a = new T.Vector3(), b = new T.Vector3(); let t = 0;
const line = way.length > 2 ? new T.CatmullRomCurve3(way, false, 'centripetal') : null;
/** The camera stays on the line through the standing points, there the pictures are true. First number: how many points along. */
const at = (s) => { const [k, ...K] = flow(keys(), Math.min(s, END)), p = line.getPoint(clamp(k / (way.length - 1))); return [p.x, -p.z, p.y, ...K]; };
/** Between which two standing points a place lies, and how far from the first to the second. */
function between(p) { let best = [0, 0, 1e9]; for (let k = 0; k < way.length - 1; k++) { a.copy(way[k + 1]).sub(way[k]); const u = clamp(b.copy(p).sub(way[k]).dot(a) / a.lengthSq()), d = b.copy(way[k]).addScaledVector(a, u).distanceTo(p); if (d < best[2]) best = [k, u, d]; } return best; }
const node = (k) => P.node(nodes[clamp(k, 0, way.length - 1)]), want = (s) => { const [k, u] = between(V(at(s))); return u < .002 ? [k] : u > .998 ? [k + 1] : [k, k + 1]; };
const ready = (s) => want(s).every((k) => node(k).ready);
function tend(s) { const need = new Set([0, .6, 1.4, 2.4, 3.6].flatMap((d) => want(s + d)).slice(0, 7)); need.forEach((k) => node(k)); for (const [n, N] of P.nodes) if (N.ready && !need.has(nodes.indexOf(n)) && P.nodes.size > 6) P.drop(N); }
const go = async (s) => { for (const k of want(s)) node(k); while (!ready(s)) { carry(eye.gl, 60); await new Promise((r) => setTimeout(r, 8)); } };
function draw(s) {
  t = s; const K = at(t); cam.position.copy(V(K)); b.copy(V(K.slice(3))).sub(cam.position); cam.rotation.set(clamp(Math.atan2(b.y, Math.hypot(b.x, b.z)) + look.pitch, -1.3, 1.3), Math.atan2(-b.x, -b.z) + look.yaw, 0);
  const open = t >= END ? clamp(Math.abs(look.yaw) / .8 + Math.abs(look.pitch) / .6) : 0, f = mix(K[6], Math.max(K[6], 62), open); cam.fov = tall() ? (W.tall ? f : Math.min(82, 2 * Math.atan(Math.tan(f * Math.PI / 360) * 1.5) * 180 / Math.PI)) : f; cam.updateProjectionMatrix(); cam.updateMatrixWorld();
  if (two) { W.act(t, two, H, thing); two.forEach((p, i) => { const r = p.root.position; shades[i].position.set(r.x, r.y + .012 - (W.place === 'plaza_morning' ? .01 : /class|canteen/.test(W.place) ? .14 : 0), r.z); shades[i].visible = true; }); }
  for (const g of hung) g.rotation.z = g.userData.s * (.035 * Math.sin(t * 1.3 + g.userData.k) + .02 * Math.sin(t * 2.1 + g.userData.k * 2)); if (film) { film.draw(t); reel.needsUpdate = true; }
  if (W.dark) HALL.low.value = soft((t - W.dark[0]) / (W.dark[1] - W.dark[0])) * (1 - .72 * open); air.move(performance.now() / 1000, cam, 1);
  const [k, u] = between(cam.position); const A = node(k), B = node(k + 1); carry(eye.gl, 3); if (!A.ready || !B.ready) { if (!A.ready && !B.ready) return; eye.scene(A.ready ? A : B, null, 0, papers); } else eye.scene(A, B, u, papers); eye.finish();
}
const size = (r = Math.min(devicePixelRatio, 1.5)) => eye.size(innerWidth, innerHeight, r);
size(); air.set(W.air, eye, q.has('t')); await go(0); window.film = { draw, go, look, at, END, keys, W, P, eye, two }; addEventListener('resize', () => { size(); draw(t); });
/** How the website plays it (scenes.js): may(s) = the pictures for that second are there; tend(s) fetches what comes next, a few milliseconds each frame. */
Object.assign(window.film, { may: (s) => ready(Math.min(s, END)), tend(s, ms = 3) { tend(Math.min(s, END)); carry(eye.gl, ms); }, fov: () => cam.fov, canvas: eye.gl.domElement });
if (q.has('t')) await go(+q.get('t')); draw(+q.get('t') || 0); window.ready = true;
