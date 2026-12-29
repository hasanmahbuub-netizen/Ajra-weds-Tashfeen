import * as T from 'three';
import { Eye, Place, paper, V } from './world.js';
import { PATHS, ORDER, HANG, POOL } from './story.js';
import { Sound } from './sound.js';
import { banner } from './banner.js';
import { petals } from './life.js';

const $ = (s) => document.querySelector(s), clamp = T.MathUtils.clamp, lerp = T.MathUtils.lerp, ease = (x) => x * x * (3 - 2 * x);
const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
const eye = new Eye($('#eye')), cam = eye.cam, LIST = await (await fetch('photos/list.json')).json();
const places = {}, texes = new Map();
const S = window.S = { path: null, place: null, s: 0, to: 0, v: 0, yaw: 0, pitch: 0, oy: 0, op: 0, vy: 0, vp: 0, pull: 0, fade: 1, busy: false, held: null, papers: [], fov: 60 };

/* ---------- pictures ---------- */
const file = (n, big) => (typeof n === 'string' ? `photos/${n}.jpg` : `photos/${String(n).padStart(3, '0')}${big ? '' : '_s'}.jpg`);
function picture(n, big = false) {
  const k = file(n, big);
  if (!texes.has(k)) texes.set(k, (async () => {
    const im = await createImageBitmap(await (await fetch(k)).blob(), { imageOrientation: 'flipY', colorSpaceConversion: 'none' });
    return finish(new T.Texture(im), im);
  })());
  return texes.get(k);
}
function finish(t, im) { t.flipY = false; t.colorSpace = T.NoColorSpace; t.anisotropy = 8; t.minFilter = T.LinearMipmapLinearFilter; t.generateMipmaps = true; t.needsUpdate = true; t.userData = { a: im.width / im.height }; eye.gl.initTexture(t); return t; }
const cover = (a, A) => { const x = a > A ? A / a : 1, y = a > A ? 1 : a / A; return new T.Vector4(x, y, (1 - x) / 2, (1 - y) * .62); };   // keep faces: they sit in the upper part

function hang(P) {
  if (P.papers) return P.papers;
  const H = HANG[P.id] || {}, pool = [...(POOL[P.id] || Object.keys(LIST).map(Number))]; let i = 0;
  P.papers = P.data.photos.map((q) => paper(q));
  for (const p of P.papers) {
    if (p.h / p.w > 2.2) { p.banner = i++; continue; }
    let n = H[p.name];
    if (n === undefined) {
      const A = p.w / p.h; if (!pool.length) pool.push(...POOL[P.id]);
      let b = 0, best = 9; pool.slice(0, 14).forEach((m, k) => { const d = Math.abs(Math.log(LIST[m].w / LIST[m].h / A)) + k * .012; if (d < best) { best = d; b = k; } });
      n = pool.splice(b, 1)[0];
    }
    p.n = n; if (n === 'banner') p.big = true;
  }
  return P.papers;
}
async function put(p) {   // the picture itself is fetched only when somebody comes near
  if (p.asked) return; p.asked = true;
  const t = p.banner !== undefined ? finish(...(await banner(p.banner, LIST))) : await picture(p.n);
  p.U.map.value = t; p.U.crop.value.copy(cover(t.userData.a, p.w / p.h)); p.ready = true;
}

/* ---------- walking ---------- */
async function enter(id, s = PATHS[id].start ?? 0, how = 'door') {
  const path = PATHS[id], P = places[path.place] ??= new Place(path.place); P.gl = eye.gl;
  S.busy = true; await P.open(); const N = P.node(path.nodes[Math.round(s)]); await N.loading;
  const same = S.place === P;
  if (S.path && !(same && how === 'on')) { eye.hold(how === 'door' ? 1 : 0); S.fade = 0; }
  if (S.place && !same) { const Q = S.place; setTimeout(() => S.place !== Q && [...Q.nodes.values()].forEach((n) => n.ready && Q.drop(n)), 2500); }
  const from = S.path ? look() : null;
  S.path = path; S.id = id; S.place = P; S.s = S.to = s; S.v = 0; S.pull = 0; S.papers = hang(P);
  path.curve = path.nodes.length > 1 ? new T.CatmullRomCurve3(path.nodes.map((n) => P.at[n - 1]), false, 'centripetal') : null;
  if (same && how === 'on' && from) { const g = gaze(); S.oy = turn(from.yaw - g.yaw); S.op = from.pitch - g.pitch; } else { S.oy = S.op = 0; }
  S.vy = S.vp = 0; S.busy = false; petals.place(P.id, eye, calm);
  document.body.dataset.path = id; document.querySelectorAll('nav button[data-go]').forEach((b) => b.setAttribute('aria-current', PATHS[b.dataset.go].name === path.name));
}
const turn = (a) => Math.atan2(Math.sin(a), Math.cos(a));
const where = new T.Vector3(), rest = new T.Vector3();
function spot(s) {   // the curve runs through every standing point at whole numbers
  const { curve, nodes } = S.path; if (!curve) return where.copy(S.place.at[nodes[0] - 1]);
  return curve.getPoint(clamp(s / (nodes.length - 1), 0, 1), where);
}
function mix(list, s) { const i = Math.min(list.length - 1, Math.floor(s)), j = Math.min(list.length - 1, i + 1); return [list[i], list[j], ease(s - i)]; }
function gaze() {
  const [a, b, t] = mix(S.path.look, S.s); rest.copy(V(a)).lerp(V(b), t).sub(spot(S.s));
  return { yaw: Math.atan2(rest.x, -rest.z), pitch: Math.atan2(rest.y, Math.hypot(rest.x, rest.z)) };
}
const look = () => { const g = gaze(); return { yaw: g.yaw + S.oy, pitch: clamp(g.pitch + S.op, -1.35, 1.35) }; };
function walk(d) {   // d in standing points; forward is wherever the eye is turned
  if (S.held || S.busy) return; const back = Math.abs(turn(S.oy)) > 1.75 && !S.path.quiet, n = S.path.nodes.length - 1; let t = S.to + (back ? -d : d);
  if (t > n + .001 && S.path.next && S.s > n - .06) S.pull += t - n; else if (t < 0 && S.path.prev && S.s < .06) S.pull += t; else if (Math.sign(d) !== Math.sign(S.pull)) S.pull = 0;
  S.to = clamp(t, 0, n); S.moved = performance.now(); S.following = !back; $('#hint').classList.add('gone');
  if (S.pull > .5) enter(S.path.next[0], S.path.next[1], S.path.quiet ? 'on' : 'door'); else if (S.pull < -.5) enter(S.path.prev[0], S.path.prev[1], 'door');
}

/* ---------- pictures in the hand ---------- */
const plane = new T.PlaneGeometry(1, 1);
const leaf = () => new T.Mesh(plane, new T.ShaderMaterial({ transparent: true, depthTest: false, uniforms: { map: { value: null }, crop: { value: new T.Vector4(1, 1, 0, 0) }, size: { value: new T.Vector2(1, 1) }, a: { value: 1 }, edge: { value: 0 }, lit: { value: 1 } },
  vertexShader: 'varying vec2 u; void main(){ u = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }',
  fragmentShader: `varying vec2 u; uniform sampler2D map; uniform vec4 crop; uniform vec2 size; uniform float a, edge, lit; void main(){ vec2 m = edge / size, q = (u - m) / (1. - 2. * m); vec3 c = texture2D(map, clamp(q, 0., 1.) * crop.xy + crop.zw).rgb;
    vec2 i = min(q, 1. - q) * size, f = fwidth(q * size) * 1.2; float in_ = edge > .0001 ? smoothstep(0., f.x + 1e-5, i.x) * smoothstep(0., f.y + 1e-5, i.y) : 1.; c = mix(vec3(.975, .965, .945), c, in_) * lit;
    vec2 o = min(u, 1. - u) * size, g = fwidth(u * size) * 1.2; gl_FragColor = vec4(c, a * smoothstep(0., g.x + 1e-5, o.x) * smoothstep(0., g.y + 1e-5, o.y)); }` }));
const hands = Array.from({ length: 7 }, leaf);
async function lift(p) {
  const all = S.papers.filter((q) => q.n !== undefined).sort((a, b) => order(a) - order(b)), i = all.indexOf(p); if (i < 0) return;
  S.held = { all, u: i, to: i, open: 0, want: 1, v: 0, first: i }; S.to = S.s; document.body.classList.add('holding'); $('#close').focus({ preventScroll: true });
}
const order = (p) => (p.at_ ??= (() => { let b = 0, d = 1e9; PATHS[ORDER.find((o) => PATHS[o].place === S.place.id)].nodes.forEach((n, i) => { const e = S.place.at[n - 1].distanceTo(p.centre); if (e < d) { d = e; b = i; } }); return b * 100 + Math.sign(p.centre.x) * 40 + p.centre.z * .5; })());
function putBack() { if (S.held) { S.held.want = 0; document.body.classList.remove('holding'); } }
const q0 = new T.Quaternion(), q1 = new T.Quaternion(), p0 = new T.Vector3(), p1 = new T.Vector3(), eul = new T.Euler();
function holding(dt) {
  const H = S.held; eye.front.clear(); if (!H) return 0;
  H.open += (H.want - H.open) * (1 - Math.exp(-dt * (H.want ? 4.2 : 5.5))); if (!H.drag) { H.u += (H.to - H.u) * (1 - Math.exp(-dt * 6)); }
  if (!H.want && H.open < .004) { H.all.forEach((p) => { p.away = 0; }); S.held = null; return 0; }
  const D = 2, vh = 2 * D * Math.tan(cam.fov * Math.PI / 360), vw = vh * cam.aspect, c = Math.round(H.u);
  const size = (p) => { const a = LIST[p.n]?.w ? LIST[p.n].w / LIST[p.n].h : p.w / p.h, h = Math.min(vh * .78, vw * .86 / a); return [h * a, h, a]; };
  const near = []; for (let k = -3; k <= 3; k++) if (H.all[c + k]) near.push([c + k, H.all[c + k]]);
  let x0 = 0; const xs = new Map([[c, 0]]);
  for (const s of [1, -1]) { x0 = 0; for (let k = 1; k <= 3; k++) { const a = H.all[c + s * (k - 1)], b = H.all[c + s * k]; if (!b) break; x0 += s * (size(a)[0] / 2 + size(b)[0] / 2 + vh * .07); xs.set(c + s * k, x0); } }
  const f = H.u - c, shift = f * Math.abs((xs.get(c + Math.sign(f)) ?? Math.sign(f) * vw * .3));
  H.all.forEach((p) => { p.away = 0; });
  near.sort((a, b) => Math.abs(b[0] - H.u) - Math.abs(a[0] - H.u)).forEach(([i, p], k) => {
    const m = hands[k], d = i - H.u, o = ease(clamp(H.open * 1.25 - Math.min(2, Math.abs(d)) * .12, 0, 1)), [w, h] = size(p), U = m.material.uniforms;
    if (!p.ready) { put(p); return; }
    if (!p.sharp && Math.abs(d) < 1.6 && !p.big) { p.sharp = true; picture(p.n, true).then((t) => { p.full = t; }); }
    p0.set(xs.get(i) - shift, 0, -D - Math.min(1, Math.abs(d)) * .5).applyQuaternion(cam.quaternion).add(cam.position);
    q0.copy(cam.quaternion).multiply(q1.setFromEuler(eul.set(0, -clamp(d, -1, 1) * .22, 0)));
    m.position.copy(p.centre).lerp(p0, o); m.quaternion.copy(p.quat).slerp(q0, o); m.scale.set(lerp(p.w, w, o), lerp(p.h, h, o), 1);
    const T_ = p.full ?? p.U.map.value; U.map.value = T_; const wall = cover(T_.userData.a, p.w / p.h); U.crop.value.set(lerp(wall.x, 1, o), lerp(wall.y, 1, o), lerp(wall.z, 0, o), lerp(wall.w, 0, o));
    U.size.value.set(m.scale.x, m.scale.y); U.edge.value = o * vh * .014; U.lit.value = lerp(.95, 1 - Math.min(1, Math.abs(d)) * .45, o); const far = Math.abs(i - H.first) > .5 && S.place.hidden?.(p);
    U.a.value = clamp(o * 6, 0, 1) * (far ? o : 1); p.away = o > .02 ? 1 : 0; m.renderOrder = k; eye.front.add(m);
  });
  return ease(H.open);
}
const flip = (d) => { const H = S.held; if (H) H.to = clamp(Math.round(H.to) + d, 0, H.all.length - 1); };

/* ---------- hands: wheel, finger, mouse, keys ---------- */
const box = $('#eye'); let drag = null, wheelRest = 0;
addEventListener('wheel', (e) => {
  if (document.body.classList.contains('reading')) return; e.preventDefault(); const k = e.deltaMode === 1 ? 32 : 1, y = e.deltaY * k, x = e.deltaX * k;
  if (S.held) { const H = S.held, d = Math.abs(x) > Math.abs(y) ? x : y; H.to = clamp(H.to + d * .0022, 0, H.all.length - 1); clearTimeout(wheelRest); wheelRest = setTimeout(() => { H.to = Math.round(H.to); }, 170); return; }
  if (Math.abs(x) > Math.abs(y) * 1.4) S.vy += x * .0009; else walk(clamp(y, -90, 90) * .0021);
}, { passive: false });
box.addEventListener('pointerdown', (e) => { drag = { x: e.clientX, y: e.clientY, x0: e.clientX, y0: e.clientY, t: performance.now(), far: 0 }; box.setPointerCapture(e.pointerId); if (S.held) S.held.drag = true; });
box.addEventListener('pointermove', (e) => {
  if (!drag) { hover(e); return; }
  const dx = e.clientX - drag.x, dy = e.clientY - drag.y; drag.x = e.clientX; drag.y = e.clientY; drag.far = Math.max(drag.far, Math.hypot(e.clientX - drag.x0, e.clientY - drag.y0));
  if (S.held) { S.held.u = clamp(S.held.u - dx / innerWidth * 1.6, -.3, S.held.all.length - .7); drag.vx = dx; return; }
  const k = cam.fov * Math.PI / 180 / innerHeight * 1.15; S.oy -= dx * k; S.op += dy * k; S.vy = -dx * k * 60; S.vp = dy * k * 60; S.dragged = performance.now(); S.following = false;
});
const up = (e) => {
  if (!drag) return; const d = drag; drag = null;
  if (S.held) { const H = S.held; H.drag = false; H.to = clamp(Math.round(H.u - (d.vx || 0) * .03), 0, H.all.length - 1); if (d.far < 6 && e.type === 'pointerup') { const x = e.clientX / innerWidth; x < .22 ? flip(-1) : x > .78 ? flip(1) : Math.abs(e.clientY / innerHeight - .5) > .42 && putBack(); } return; }
  if (d.far < 6 && e.type === 'pointerup') { const p = under(e); if (p?.p) lift(p.p); else if (p?.go) p.go(); else if (S.path) step(e); }
};
box.addEventListener('pointerup', up); box.addEventListener('pointercancel', up);
const ray = new T.Raycaster(), ndc = new T.Vector2();
const aim = (e) => { ndc.set(e.clientX / innerWidth * 2 - 1, 1 - e.clientY / innerHeight * 2); ray.setFromCamera(ndc, cam); };
const here = () => S.place.node(S.path.nodes[Math.round(S.s)]);
function under(e) {
  if (!S.place || S.busy) return; aim(e); const hit = ray.intersectObjects(S.papers.filter((p) => p.shown > .5 && p.n !== undefined).map((p) => p.mesh))[0]; if (!hit) return;
  const N = here(), dir = hit.point.clone().sub(N.pos); if (!N.ready || S.place.reach(N, dir) < dir.length() * .93 - .15) return;   // something stands in front of it
  return { p: S.papers.find((p) => p.mesh === hit.object) };
}
function hover(e) { if (S.held) { const x = e.clientX / innerWidth; box.style.cursor = x < .22 ? 'w-resize' : x > .78 ? 'e-resize' : 'grab'; return; } box.style.cursor = under(e) ? 'pointer' : 'grab'; }
function step(e) {   // a click on the ground walks to the nearest standing point that way
  aim(e); const n = S.path.nodes.length - 1; let b = null, best = .55; const d = ray.ray.direction.clone().setY(0).normalize();
  for (let i = 0; i <= n; i++) { if (Math.abs(i - S.s) < .4) continue; const v = S.place.at[S.path.nodes[i] - 1].clone().sub(cam.position); if (v.length() > 9) continue; v.setY(0).normalize(); const a = v.angleTo(d) + Math.abs(i - S.s) * .02; if (a < best) { best = a; b = i; } }
  if (b === null) return; if (ray.ray.direction.y < -.05) { const f = ray.ray.origin.clone().addScaledVector(ray.ray.direction, 1.6 / -ray.ray.direction.y); let m = 1e9; for (let i = 0; i <= n; i++) { const q = S.place.at[S.path.nodes[i] - 1].distanceTo(f.clone().setY(cam.position.y)); if (q < m && Math.sign(i - S.s) === Math.sign(b - S.s)) { m = q; b = i; } } }
  S.to = clamp(b, S.s - 3, S.s + 3); S.to = Math.round(S.to); S.following = false; $('#hint').classList.add('gone');
}
const keys = new Set();
addEventListener('keydown', (e) => {
  if (document.body.classList.contains('reading')) return;
  if (S.held) { if (e.key === 'Escape') putBack(); if (e.key === 'ArrowRight') flip(1); if (e.key === 'ArrowLeft') flip(-1); return; }
  if (/^(Arrow|[wasdWASD]$)/.test(e.key)) { keys.add(e.key.toLowerCase()); if (e.key.startsWith('Arrow')) e.preventDefault(); }
});
addEventListener('keyup', (e) => keys.delete(e.key.toLowerCase())); addEventListener('blur', () => keys.clear());
$('#close').onclick = putBack; $('#prev').onclick = () => flip(-1); $('#next').onclick = () => flip(1);
document.querySelectorAll('nav button[data-go]').forEach((b) => { b.onclick = () => { putBack(); enter(b.dataset.go); }; });
const sound = new Sound([1e9, 1e9]); $('#sound').onclick = (e) => { const on = sound.toggle(); e.currentTarget.setAttribute('aria-pressed', on); e.currentTarget.textContent = on ? 'Music on' : 'Music off'; };

/* ---------- every frame ---------- */
let last = performance.now(), slow = 0, scale = 1;
const fit = () => eye.size(innerWidth, innerHeight, Math.min(devicePixelRatio, 2) * scale); addEventListener('resize', fit); fit();
function frame(now) {
  requestAnimationFrame(frame); const dt = Math.min(.05, (now - last) / 1000); last = now; if (!S.path || S.busy && !S.place) return;
  if (dt > .024) { if (++slow > 50 && scale > .55) { scale *= .85; slow = 0; fit(); } } else slow = Math.max(0, slow - .5);
  const P = S.place, nodes = S.path.nodes, n = nodes.length - 1;
  if (keys.has('arrowup') || keys.has('w')) walk(dt * 1.1); if (keys.has('arrowdown') || keys.has('s')) walk(-dt * 1.1);
  if (keys.has('arrowleft') || keys.has('a')) S.vy -= dt * 6; if (keys.has('arrowright') || keys.has('d')) S.vy += dt * 6;
  // a soft spring: steps begin and end without a jolt
  const a = (S.to - S.s) * 9 - S.v * 6; S.v = clamp(S.v + a * dt, -1.35, 1.35); let s = clamp(S.s + S.v * dt, 0, n);
  const need = [Math.floor(s), Math.min(n, Math.floor(s) + 1)].map((i) => P.node(nodes[i])); if (need.every((N) => N.ready)) S.s = s; else S.v *= .8;
  if (!drag) { S.oy += S.vy * dt; S.op += S.vp * dt; const k = Math.exp(-dt * 5); S.vy *= k; S.vp *= k; }
  if (S.following && Math.abs(S.v) > .03 && now - (S.dragged || 0) > 500) { const k = Math.exp(-dt * 1.9 * Math.min(1, Math.abs(S.v) * 1.6)); S.oy = turn(S.oy) * k; S.op *= k; }
  const l = look(); S.op = l.pitch - gaze().pitch; const i = Math.floor(S.s), t = S.s - i; cam.position.copy(spot(S.s));
  const w = now / 1000, br = calm ? 0 : 1; cam.quaternion.setFromEuler(eul.set(l.pitch + Math.sin(w * .5) * .0022 * br, -l.yaw + Math.sin(w * .37 + 1) * .003 * br, 0, 'YXZ')); cam.position.y += Math.sin(w * .8) * .006 * br;
  const [fa, fb, ft] = mix(S.path.fov || [64], S.s), wide = cam.aspect < 1 ? 1.18 : 1; S.fov = lerp(fa, fb, S.path.fov ? ft : 0) * wide; cam.fov = S.fov; cam.updateProjectionMatrix(); cam.updateMatrixWorld();
  for (let k = -1; k <= 2; k++) { const j = i + k; if (j >= 0 && j <= n) P.node(nodes[j]); }
  if (P.nodes.size > 6) [...P.nodes.values()].filter((N) => N.ready && !nodes.slice(Math.max(0, i - 1), i + 3).includes(N.n)).sort((a, b) => a.used - b.used).slice(0, P.nodes.size - 6).forEach((N) => P.drop(N));
  // pictures come up as one comes near, each in its own time
  for (const p of S.papers) {
    const d = p.centre.distanceTo(cam.position), reach = p.big ? 80 : p.banner !== undefined ? 16 : 8.5; if (d < reach + 5) put(p);
    const go = p.ready && d < reach ? 1 : p.shown > .5 && d < reach + 9 ? 1 : 0; p.shown += clamp(go - p.shown, -dt * 1.2, dt * (.55 + (p.centre.x * 7.3 % 1 + 1) % 1 * .35)); if (p.big && p.ready && S.path.quiet) p.shown = 1;
  }
  const dim = holding(dt), papers = S.papers.filter((p) => p.shown > .001 && !p.away); eye.last.u.dim.value = dim;
  S.fade = Math.min(1, S.fade + dt / (calm ? .35 : 1.5)); eye.last.u.mix_.value = S.fade >= 1 ? 1 : ease(S.fade);
  petals.move(w, cam); const Na = P.node(nodes[i]), Nb = t > .0005 && i < n ? P.node(nodes[i + 1]) : null; if (Na.ready) eye.draw(Na, Nb?.ready ? Nb : null, ease(t), papers);
  document.body.style.setProperty('--in', S.path.quiet ? clamp(1 - S.s * 1.4, 0, 1) : 0); if (S.path.quiet && S.s > n - .02) enter(...S.path.next, 'on');
  if (!S.up) { S.up = true; document.body.classList.add('up'); }
}
await enter(location.hash.slice(1) in PATHS ? location.hash.slice(1) : 'arrive', undefined, 'on'); if (S.path.quiet) { const b = S.papers.find((p) => p.big); await put(b); b.shown = 1; }
requestAnimationFrame(frame);
S.enter = enter; S.lift = lift; S.eye = eye; S.PATHS = PATHS; S.putBack = putBack;
