// The NSU Exhibition Hall, built live (no render) after newspaper photographs of it: travertine bays between pillars, washed with light from above,
// a low ceiling of square tiles with louvred lights, pale stone floor, black tables. The length and width are guessed.
//   expo.html   plays       expo.html?t=9   one moment      expo.html?plan   from above
// Metres: x along the hall, y up, z across (+z is the right wall when one comes in).
import * as T from 'three'; import { Reflector } from 'three/addons/objects/Reflector.js'; import { pair, flow, clamp, mix, soft } from './people.js';
const q = new URLSearchParams(location.search), END = 9, V = (x, y, z) => new T.Vector3(x, y, z), LEN = 17, HALF = 4, TOP = 3.1, COVE = 3.55, tall = () => innerWidth < innerHeight;
const renderer = new T.WebGLRenderer({ canvas: document.getElementById('view'), antialias: true, powerPreference: 'high-performance' }); renderer.outputColorSpace = T.LinearSRGBColorSpace; T.ColorManagement.enabled = false;
const scene = new T.Scene(), camera = new T.PerspectiveCamera(50, 1, .08, 60); camera.rotation.order = 'YXZ'; scene.background = new T.Color('#cdb991');
const LAMPS = []; for (const x of [2.1, 5.7, 9.3, 12.9, 16]) for (const z of [-1.8, 1.8]) LAMPS.push(V(x, TOP - .02, z));
const COMMON = `
float h1(vec2 p){ return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
float n2(vec2 p){ vec2 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f); return mix(mix(h1(i), h1(i + vec2(1, 0)), f.x), mix(h1(i + vec2(0, 1)), h1(i + 1.), f.x), f.y); }
float fbm(vec2 p){ float s = 0., a = .5; for (int i = 0; i < 4; i++) { s += a * n2(p); p = p * 2.03 + 7.1; a *= .5; } return s; }
uniform vec3 lamps[${LAMPS.length}];
float joint(vec2 p, vec2 size, float w){ vec2 c = abs(fract(p / size) - .5) * size, f = fwidth(p) + .0001; vec2 d = size * .5 - c; return 1. - smoothstep(w * .5, w * .5 + max(f.x, f.y) * 1.3, min(d.x, d.y)); }
vec3 lightAt(vec3 p, vec3 n){
  float s = 0.; for (int i = 0; i < ${LAMPS.length}; i++) { vec3 d = lamps[i] - p; float r = dot(d, d); d /= sqrt(r); s += max(dot(d, n), 0.) * max(d.y, 0.) / (r + .8); }
  float side = max(0., ${HALF.toFixed(1)} - abs(p.z)), front = max(0., ${LEN.toFixed(1)} - p.x), down = max(0., ${COVE.toFixed(2)} - p.y);
  float wash = exp(-side * 2.4) * (abs(n.z) > .5 ? 1. : .45) + exp(-front * 2.4) * (abs(n.x) > .5 ? 1. : .45); wash = min(wash, 1.) * (1.05 * exp(-down * 1.15) + .3 * exp(-down * .28));
  float up = max(-n.y, 0.), base = .42 + .1 * up + .05 * n.y;
  vec3 l = vec3(.98, .95, .9) * (base + s * .62) + vec3(1.12, .98, .74) * wash * .78;
  float foot = min(1., p.y / .5); if (n.y < .5) l *= .82 + .18 * foot;
  return l; }
vec3 stone(vec2 p, vec3 a, vec3 b, vec2 slab, float gap){ vec2 id = floor(p / slab); float k = h1(id), v = .55 * fbm(vec2(p.x * 1.1 + k * 19., p.y * 17. + 1.6 * fbm(p * 1.4 + k * 7.))) + .45 * fbm(p * 2.3 + k * 31.), fine = n2(vec2(p.x * 26., p.y * 150.)); vec3 c = mix(a, b, smoothstep(.2, .72, v)) * (.93 + .12 * k) * (.97 + .05 * fine); float pit = smoothstep(.78, .9, n2(vec2(p.x * 14., p.y * 70.) + k * 5.)) * .05; return c * (1. - pit) * (1. - .2 * joint(p, slab, gap)); }
`;
const lampsU = { value: LAMPS }, VERT = 'varying vec3 vP, vN; varying vec2 vU; void main(){ vU = uv; vec4 w = modelMatrix * vec4(position, 1.); vP = w.xyz; vN = normalize(mat3(modelMatrix) * normal); gl_Position = projectionMatrix * viewMatrix * w; }';
const surf = (body, uniforms = {}, o = {}) => new T.ShaderMaterial({ uniforms: { lamps: lampsU, ...uniforms }, vertexShader: VERT, fragmentShader: COMMON + 'varying vec3 vP, vN; varying vec2 vU;' + (o.head ?? '') + 'void main(){ vec3 n = normalize(gl_FrontFacing ? vN : -vN), c; vec2 w = abs(n.z) > .5 ? vP.xy : abs(n.x) > .5 ? vP.zy : vP.xz; ' + body + ' gl_FragColor = vec4(min(c, 1.), 1.); }', side: o.side ?? T.FrontSide });
const M = {
  wall: surf('c = stone(w, vec3(.83, .74, .61), vec3(.93, .87, .76), vec2(1.2, .62), .003) * lightAt(vP, n);'),
  pillar: surf('c = stone(w + 3.7, vec3(.66, .54, .44), vec3(.80, .69, .57), vec2(.9, .62), .003) * lightAt(vP, n);'),
  ceiling: surf('float g = joint(vP.xz, vec2(.6), .012); c = vec3(.86, .84, .8) * (.985 + .03 * h1(floor(vP.xz / .02))) * (.86 + .1 * exp(-abs(abs(vP.z) - 3.6) * 1.6)) * (1. - .15 * g);'),
  fascia: surf('c = vec3(.93, .87, .75) * mix(1.02, .86, smoothstep(3.6, 3.1, vP.y));'),
  glow: surf('c = vec3(1., .95, .8);'),
  black: surf('c = vec3(.085, .085, .1) * lightAt(vP, n) * 1.2 + .02 * max(n.y, 0.);'),
  paper: surf('c = vec3(.97, .96, .93) * clamp(lightAt(vP, n) * 1.25, .74, 1.04);'),
  grille: surf('float s = smoothstep(.3, .5, abs(fract(vP.x / .03) - .5)); c = mix(vec3(.2), vec3(.5), s);'),
};
const add = (g, m, x, y, z) => { const o = new T.Mesh(g, m); o.position.set(x, y, z); scene.add(o); return o; }, box = (w, h, d, m, x, y, z) => add(new T.BoxGeometry(w, h, d), m, x, y, z), wide = (w, h, m, x, y, z, ry = 0, rx = 0) => { const o = add(new T.PlaneGeometry(w, h), m, x, y, z); o.rotation.set(rx, ry, 0); return o; };
/* ---------- the room ---------- */
wide(LEN, COVE, M.wall, LEN / 2, COVE / 2, HALF, Math.PI); wide(LEN, COVE, M.wall, LEN / 2, COVE / 2, -HALF); wide(HALF * 2, COVE, M.wall, LEN, COVE / 2, 0, -Math.PI / 2); wide(HALF * 2, COVE, M.wall, 0, COVE / 2, 0, Math.PI / 2);
const ceil = wide(LEN - .4, HALF * 2 - .8, M.ceiling, (LEN - .4) / 2, TOP, 0, 0, Math.PI / 2);
for (const s of [-1, 1]) { wide(LEN, .45, M.fascia, LEN / 2, TOP + .225, s * (HALF - .4), s > 0 ? 0 : Math.PI); wide(LEN, .4, M.glow, LEN / 2, COVE - .02, s * (HALF - .2), 0, Math.PI / 2); } wide(HALF * 2, .45, M.fascia, LEN - .4, TOP + .225, 0, Math.PI / 2); wide(.4, HALF * 2, M.glow, LEN - .2, COVE - .02, 0, 0, Math.PI / 2);
const BAYS = [2.5, 6.3, 10.1, 13.9];
for (const x of [.3, 4.4, 8.2, 12, 16.2]) for (const s of [-1, 1]) box(.62, COVE, .42, M.pillar, x, COVE / 2, s * (HALF - .21)); for (const z of [0]) box(.42, COVE, .62, M.pillar, LEN - .21, COVE / 2, z); for (const s of [-1, 1]) box(.42, COVE, .62, M.pillar, LEN - .21, COVE / 2, s * (HALF - .31));
for (const p of LAMPS) { const g = .26; for (const a of [-1, 1]) for (const b of [-1, 1]) wide(g, g, M.glow, p.x + a * .145, TOP - .006, p.z + b * .145, 0, Math.PI / 2); wide(.6, .6, M.fascia, p.x, TOP - .003, p.z, 0, Math.PI / 2); } for (const x of [3.9, 11.1]) wide(1.2, .16, M.grille, x, TOP - .004, 0, 0, Math.PI / 2);
// a plain dark door in the wall behind
box(.06, 2.2, 1.9, M.black, .03, 1.1, 0); wide(.88, 2.08, surf('c = vec3(.42, .3, .22) * lightAt(vP, n);'), .07, 1.06, -.46, Math.PI / 2); wide(.88, 2.08, surf('c = vec3(.42, .3, .22) * lightAt(vP, n);'), .07, 1.06, .46, Math.PI / 2);
/* the floor: pale stone that mirrors a little */
const floor = new Reflector(new T.PlaneGeometry(LEN, HALF * 2), { textureWidth: 1024, textureHeight: 1024, clipBias: .002, shader: { name: 'floor', uniforms: { color: { value: null }, tDiffuse: { value: null }, textureMatrix: { value: null }, lamps: { value: null } },
  vertexShader: 'uniform mat4 textureMatrix; varying vec4 vR; varying vec3 vP; void main(){ vR = textureMatrix * vec4(position, 1.); vec4 w = modelMatrix * vec4(position, 1.); vP = w.xyz; gl_Position = projectionMatrix * viewMatrix * w; }',
  fragmentShader: COMMON + `uniform sampler2D tDiffuse; varying vec4 vR; varying vec3 vP; void main(){ vec2 r = vR.xy / vR.w; vec3 m = vec3(0.); float a = 6.28 * h1(gl_FragCoord.xy), s = 0.; for (int i = 0; i < 12; i++) { float f = (float(i) + .5) / 12., b = a + f * 15.; vec2 o = vec2(cos(b), sin(b) * 2.2) * sqrt(f) * .011; m += texture2D(tDiffuse, r + o).rgb; s += 1.; } m /= s;
    vec3 v = normalize(cameraPosition - vP); float k = .1 + .5 * pow(1. - max(v.y, 0.), 4.); vec3 c = stone(vP.xz * vec2(1., 1.) + 11., vec3(.93, .84, .70), vec3(1., .93, .80), vec2(1.2, .6), .003) * 1.28 * lightAt(vec3(vP.x, 0., vP.z), vec3(0., 1., 0.)); c *= .8 + .2 * smoothstep(0., .6, ${HALF.toFixed(1)} - abs(vP.z)); gl_FragColor = vec4(min(mix(c, m, k), 1.), 1.); }` } });
floor.material.uniforms.lamps.value = LAMPS; floor.rotation.x = -Math.PI / 2; floor.position.set(LEN / 2, 0, 0); scene.add(floor);
/* ---------- soft shadows on the floor and behind the prints ---------- */
const dark = (w, h, k, soft_) => new T.Mesh(new T.PlaneGeometry(w, h), new T.ShaderMaterial({ transparent: true, depthWrite: false, uniforms: { k: { value: k }, s: { value: new T.Vector2(soft_ / w, soft_ / h) } }, vertexShader: 'varying vec2 u; void main(){ u = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }', fragmentShader: 'varying vec2 u; uniform float k; uniform vec2 s; void main(){ vec2 d = min(u, 1. - u) / s; vec2 e = smoothstep(0., 1., d); gl_FragColor = vec4(.12, .07, .03, k * e.x * e.y); }' }));
const ground = (w, d, k, s, x, z) => { const m = dark(w, d, k, s); m.rotation.x = -Math.PI / 2; m.position.set(x, .006, z); m.renderOrder = 2; scene.add(m); return m; };
/* ---------- tables, with the campus as a white paper model on one and prints lying on the other ---------- */
const table = (x, z, w, d, h = .78) => { box(w, .05, d, M.black, x, h, z); for (const a of [-1, 1]) for (const b of [-1, 1]) box(.05, h, .05, M.black, x + a * (w / 2 - .04), h / 2, z + b * (d / 2 - .04)); for (const b of [-1, 1]) box(w - .1, .04, .03, M.black, x, h - .06, z + b * (d / 2 - .04)); ground(w + .7, d + .7, .5, .5, x, z); };
table(6.6, -1.5, 2.6, 1.1); { const X = 6.6, Z = -1.5, Y = .805, b = (w, h, d, x, z, y = 0) => box(w, h, d, M.paper, X + x, Y + y + h / 2, Z + z); b(2.3, .012, .86, 0, 0); b(1.5, .24, .16, .05, -.28, .012); b(1.5, .24, .16, .05, .26, .012); b(.36, .17, .7, -.88, 0, .012); b(.3, .2, .24, .95, .26, .012); b(.06, .035, .38, .22, -.01, .12); b(.5, .012, .34, -.35, -.01, .012); for (let i = 0; i < 6; i++) b(.02, .11, .02, -1.09, -.25 + i * .1, .012); b(.05, .03, .6, -1.09, 0, .12);
  for (let r = 3; r > 0; r--) { const s = new T.Mesh(new T.CylinderGeometry(.09 + .045 * r, .09 + .045 * r, .012, 40, 1, false, 0, Math.PI), M.paper); s.position.set(X + .93, Y + .012 * (4.4 - r), Z - .02); s.rotation.y = 0; scene.add(s); } }
table(10.6, -1.7, 1.9, .9);
/* ---------- photographs ---------- */
const LIST = await (await fetch('/photos/list.json')).json(), aniso = 8;
async function print(n, h, x, z, face, y = 1.52, flat = 0) { const L = LIST[n], im = await createImageBitmap(await (await fetch(`/photos/${String(n).padStart(3, '0')}.jpg`)).blob()), w = h * im.width / im.height, e = .035, t = new T.Texture(im); t.flipY = false; t.anisotropy = aniso; t.minFilter = T.LinearMipmapLinearFilter; t.generateMipmaps = true; t.needsUpdate = true;
  const g = new T.Group(), a = new T.Mesh(new T.BoxGeometry(w + 2 * e, h + 2 * e, .02), M.paper), b = new T.Mesh(new T.PlaneGeometry(w, h), surf('c = texture2D(map, vec2(vU.x, 1. - vU.y)).rgb * min(lightAt(vP, n) * 1.06, vec3(1.08, 1.05, 1.)); ', { map: { value: t } }, { head: 'uniform sampler2D map;' })); b.position.z = .0112; g.add(a, b);
  if (flat) { g.position.set(x, .816, z); g.rotation.set(-Math.PI / 2, 0, flat); } else { const s = dark(w + .3, h + .34, .5, .15); s.position.set(0, -.05, -.028); s.renderOrder = 1; g.add(s); g.position.set(x, y, z); g.rotation.y = face; } scene.add(g); return w; }
const R = Math.PI, L_ = 0, zr = HALF - .035, F = -Math.PI / 2, jobs = [];
const RIGHT = [[2, 0], [105, 102], [9, 3], [107]], LEFT = [[343, 50], [253], [260, 268], [28]];
BAYS.forEach((x, i) => { const r = RIGHT[i], l = LEFT[i]; r.forEach((n, k) => jobs.push(print(n, r.length > 1 ? 1.35 : 1.6, x + (r.length > 1 ? (k - .5) * 1.42 : 0), zr, R, 1.55))); l.forEach((n, k) => jobs.push(print(n, LIST[n].w > LIST[n].h ? 1.5 : 1.35, x + (l.length > 1 ? (k - .5) * -1.42 : 0), -zr, L_, 1.55))); });
jobs.push(print(101, 1.75, LEN - .035, -1.85, F, 1.6), print(109, 1.75, LEN - .035, 1.85, F, 1.6), print(1, .5, 10.1, -1.72, 0, 0, .08), print(104, .5, 10.62, -1.66, 0, 0, -.05), print(12, .5, 11.15, -1.74, 0, 0, .12)); await Promise.all(jobs);
/* ---------- the two, before the last picture ---------- */
const sun = new T.DirectionalLight('#fff0d8', 2.1), sky = new T.HemisphereLight('#f4ead8', '#b39a78', 2.3); sun.position.set(-1.2, 2.4, 1.7); scene.add(sun, sky); { sun.color.convertSRGBToLinear(); sky.color.convertSRGBToLinear(); sky.groundColor.convertSRGBToLinear(); }
const two = await pair((m) => { m.onBeforeCompile = (s) => { s.fragmentShader = s.fragmentShader.replace('#include <colorspace_fragment>', 'vec3 c_ = 1. - exp(-gl_FragColor.rgb * 1.25); gl_FragColor.rgb = mix(c_ * 12.92, 1.055 * pow(c_, vec3(1. / 2.4)) - .055, step(.0031308, c_));'); }; return m; }), feet = two.map(() => ground(.8, .7, .55, .34, 0, 0)); two.forEach((p) => scene.add(p.root));
const cyc = (t, from, a, b, every) => { if (t < from) return 0; const c = (t - from) % every; return soft((c - a) / .55) * (1 - soft((c - b) / .7)); };
function act(t) { const [a, b] = two, X = [13.5, 14.12], Z = .8, point = cyc(t, 3, .6, 4.4, 12), laugh = cyc(t, 3, 4, 7.4, 12), sway = .02 * Math.sin(t * .8);
  a.pose([['idle', 1 - laugh, t], ['laugh', laugh, t]]); b.pose([['idle', 1 - laugh * .9, t + 1.7], ['laugh', laugh * .9, t + .4]]); a.put(X[0], 0, Z, Math.PI + .12); b.put(X[1], 0, Z - .06, Math.PI + .34); two.forEach((p, i) => feet[i].position.set(p.root.position.x, .007, p.root.position.z));
  a.lean(-.05 + sway, .04 + .05 * point); b.lean(.05, .1 * point); if (point) a.reach('L', V(13.62, 1.52, Z + .62), point); const face = (p, y) => { const r = p.root.position; return V(r.x, y, r.z); }, pic = V(13.9, 1.6, 4);
  a.look(pic, 1 - laugh, .7); a.look(face(b, 1.7), laugh, .3); b.look(pic, 1 - laugh * .9, .7); b.look(face(a, 1.48), laugh * .9, .85); a.face(laugh > .4 ? 'laugh' : point > .5 ? 'happy' : 'smile', t); b.face(laugh > .4 ? 'laugh' : point > .5 ? 'wonder' : 'smile', t); }
/* ---------- the glide ---------- */
const WIDE = [[0, [.9, 1.75, -.3, 9, 1.35, .35, 58]], [2.6, [3.6, 1.62, .1, 8, 1.42, 2.6, 56]], [5.4, [7.6, 1.55, .9, 12.4, 1.42, 2.9, 52]], [7.4, [10.6, 1.52, 2.1, 13.9, 1.36, 1.2, 49]], [END, [12.35, 1.5, 2.75, 13.92, 1.24, .78, 47]]];
const TALL = [[0, [.9, 1.75, 0, 9, 1.4, .6, 74]], [2.6, [3.4, 1.62, .1, 8, 1.42, 3.2, 72]], [5.4, [7.4, 1.55, .9, 12.4, 1.42, 3.0, 68]], [7.4, [10.3, 1.52, 2.1, 13.8, 1.3, 1.2, 64]], [END, [12.2, 1.5, 2.8, 13.82, 1.12, .8, 60]]];
const keys = () => tall() ? TALL : WIDE, at = (s) => flow(keys(), Math.min(s, END)), look = { yaw: 0, pitch: 0 }; let t = 0;
function draw(s) { t = s; const K = at(t); camera.position.set(K[0], K[1], K[2]); const dx = K[3] - K[0], dy = K[4] - K[1], dz = K[5] - K[2], open = t >= END ? clamp(Math.abs(look.yaw) / .8 + Math.abs(look.pitch) / .6) : 0; camera.rotation.set(clamp(Math.atan2(dy, Math.hypot(dx, dz)) + look.pitch, -1.2, 1.2), Math.atan2(-dx, -dz) + look.yaw, 0); camera.fov = mix(K[6], Math.max(60, K[6]), open); camera.updateProjectionMatrix(); camera.updateMatrixWorld(); act(t); renderer.render(scene, camera); }
const size = (r = Math.min(devicePixelRatio, 2)) => { renderer.setPixelRatio(r); renderer.setSize(innerWidth, innerHeight, false); camera.aspect = innerWidth / innerHeight; const p = Math.min(1, 1024 / Math.max(innerWidth, innerHeight)); floor.getRenderTarget().setSize(Math.round(innerWidth * p), Math.round(innerHeight * p)); };
size(); window.film = { draw, look, at, END, two }; addEventListener('resize', () => { size(); draw(t); });
const el = renderer.domElement; let drag = null; el.addEventListener('pointerdown', (e) => { drag = [e.clientX, e.clientY]; el.setPointerCapture(e.pointerId); }); el.addEventListener('pointerup', () => { drag = null; });
el.addEventListener('pointermove', (e) => { if (!drag || t < END) return; const s = camera.fov / innerHeight * Math.PI / 180; look.yaw += (e.clientX - drag[0]) * s; look.pitch = clamp(look.pitch + (e.clientY - drag[1]) * s, -1, 1); drag = [e.clientX, e.clientY]; });
if (q.has('t')) draw(+q.get('t'));
else if (q.has('plan')) { two.forEach((p) => { p.root.visible = false; }); feet.forEach((f) => { f.visible = false; }); scene.children.filter((o) => o.isMesh && o.position.y > 2.9).forEach((o) => { o.visible = false; }); const o = new T.OrthographicCamera(-9, 9, 9 * innerHeight / innerWidth, -9 * innerHeight / innerWidth, .1, 30); o.position.set(LEN / 2, 12, 0); o.up.set(0, 0, -1); o.lookAt(LEN / 2, 0, 0); o.updateMatrixWorld(); renderer.render(scene, o); window.toPlan = (p) => { const v = V(...p).project(o); return [(v.x + 1) / 2, (1 - v.y) / 2]; }; }
else { draw(0); let run = !q.has('wait'), last = performance.now(); const say = () => parent !== window && parent.postMessage({ t, end: END, world: 'expo' }, location.origin); addEventListener('message', (e) => { if (e.origin !== location.origin) return; if (e.data === 'play') { t = 0; look.yaw = look.pitch = 0; run = true; } if (e.data === 'pause') run = !run; });
  (function go(n) { requestAnimationFrame(go); const dt = clamp((n - last) / 1000, 0, .05); last = n; if (!run || document.hidden) return; draw(t + dt); say(); })(last); }
window.ready = true;
