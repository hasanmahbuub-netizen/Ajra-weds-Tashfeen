import * as T from 'three';
import { Eye, Place, paper, V, HALL, carry } from './world.js';
import { PARTS, HANG, POOL } from './story.js';
import { Sound } from './sound.js';
import { Couple } from './couple.js';
import { Thread } from './thread.js';
import { banner } from './banner.js';
import { Tale } from './tale.js';
import * as Life from './life.js';
const air = Life.air ?? { set: (k, e, c) => Life.petals.place(['room', 'canteen', 'hallway', 'audi', 'none'].includes(k) ? 'in' : 'plaza', e, c), move: (t, c) => Life.petals.move(t, c) };

const $ = (s) => document.querySelector(s), clamp = T.MathUtils.clamp, lerp = T.MathUtils.lerp, ease = (x) => x * x * (3 - 2 * x);
const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
const eye = new Eye($('#eye')), cam = eye.cam, LIST = await (await fetch('photos/list.json')).json();
const PICTURES = await import('./pictures.js').then((m) => m.PICTURES, () => ({}));
const places = {}, texes = new Map(), ST = [], REST = [];   // ST: every standing point of the whole walk, in order
const S = window.S = { s: 0, to: 0, v: 0, oy: 0, op: 0, vy: 0, vp: 0, fade: 1, held: null, fov: 60, dir: 1, ST };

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
const cover = (a, A, f) => { const x = a > A ? A / a : 1, y = a > A ? 1 : a / A; return new T.Vector4(x, y, (1 - x) / 2, f === undefined ? (1 - y) * .62 : clamp(1 - f - y / 2, 0, 1 - y)); };   // keep the faces

function hang(P, set) {
  const H = HANG[P.id] || {}, all = PICTURES[set]?.length ? PICTURES[set] : POOL, pool = [...all]; let i = 0;
  P.papers = P.data.photos.map((q) => paper({ ...q, screen: q.screen || P.id === 'classroom' && q.name === 'PHOTO_1' }));
  for (const p of P.papers) {
    p.place = P; if (p.h / p.w > 2.2) { p.banner = i++; continue; }
    let n = H[p.name];
    if (p.U.glow.value && PICTURES.slides) { p.slides = PICTURES.slides; n = p.slides[0]; }
    if (n === undefined) {
      const A = p.w / p.h; if (!pool.length) pool.push(...all);
      let b = 0, best = 9; pool.slice(0, 14).forEach((m, k) => { const d = Math.abs(Math.log(LIST[m].w / LIST[m].h / A)) + k * .012; if (d < best) { best = d; b = k; } });
      n = pool.splice(b, 1)[0];
    }
    p.n = n; if (n === 'banner') p.big = true;
  }
}
async function put(p) {   // the picture itself is fetched only when somebody comes near
  if (p.asked) return; p.asked = true;
  const t = p.banner !== undefined ? finish(...(await banner(p.banner, LIST))) : await picture(p.n);
  p.U.map.value = t; if (p.slides) fitScreen(p, t.userData.a); else p.U.crop.value.copy(cover(t.userData.a, p.w / p.h, LIST[p.n]?.y)); p.ready = true;
}

/* ---------- the walk ---------- */
const turn = (a) => Math.atan2(Math.sin(a), Math.cos(a)), has = async (u) => (await fetch(u, { method: 'HEAD' })).ok;
const angles = (from, to) => { const d = to.clone().sub(from); return [Math.atan2(d.x, -d.z), Math.atan2(d.y, Math.hypot(d.x, d.z))]; };
async function lay() {
  await Promise.all(PARTS.map(async (part) => {   // a part joins the walk once all of its pictures are there
    try {
      if (!places[part.place]) { const P = places[part.place] = new Place(part.place); P.gl = eye.gl; P.opening = P.open(); }
      const P = part.P = places[part.place]; await P.opening; if (part.nodes === 'all') part.nodes = P.data.points.map((_, i) => i + 1);
      part.ok = (await Promise.all(part.nodes.flatMap((n) => { const f = `places/${part.place}/${String(n).padStart(2, '0')}_`; return [has(f + 'depth.bin'), has(f + 'nz.jpg')]; }))).every(Boolean);
    } catch { part.ok = false; }
  }));
  const parts = lay.parts = PARTS.filter((p) => p.ok);
  for (const part of parts) {
    const P = part.P, at = part.nodes.map((n) => P.at[n - 1]), step = []; part.nodes.forEach((n, i) => step.push(i ? step[i - 1] + (n === part.nodes[i - 1] ? 0 : 1) : 0)); part.steps = step.at(-1); if (!P.papers) hang(P, part.set);
    part.curve = part.steps ? new T.CatmullRomCurve3(at.filter((_, i) => !i || step[i] !== step[i - 1]), false, 'centripetal') : null; part.first = ST.length;
    part.nodes.forEach((n, i) => {
      const pos = at[i], far = part.ahead ? V(part.ahead) : (at.slice(i + 1).find((q) => q !== pos) ?? pos.clone().multiplyScalar(2).sub(at.slice(0, i).reverse().find((q) => q !== pos) ?? pos)).clone(); const e = part.eyes?.[n]; let [yaw, pitch] = angles(pos, e ? V(e) : part.look ? V(part.look[i]) : far); if (!e && !part.look && !part.ahead) pitch = 0;
      if (!part.look && !e) {   // on the way the eye is drawn to a picture close by, first on one side, then on the other
        let best = null, b = .12; const side = Math.floor(i / 2) % 2 ? 1 : -1;
        for (const p of P.papers) { const [y, q] = angles(pos, p.centre), a = turn(y - yaw), d = p.centre.distanceTo(pos); if (Math.abs(a) > 1.25 || Math.abs(a) < .12 || d < 1 || d > 7) continue; if (p.normal.dot(p.centre.clone().sub(pos)) > 0) continue; const w = Math.sqrt(p.w * p.h) / d * (Math.sign(a) === side ? 1.6 : .7) * (1.4 - Math.abs(a) * .6); if (w > b) { b = w; best = [a, q]; } }
        if (best) { yaw += clamp(best[0], -1, 1) * .34; pitch = lerp(pitch, best[1], .35); }
      }
      if (!i && part.link === 'turn' && ST.length) ({ yaw, pitch } = ST.at(-1));   // the season changes while one stands and looks
      ST.push({ part, P, n, i, c: step[i], pos, yaw, pitch, fov: part.fov?.[i] ?? part.wide?.[n] ?? 66, link: 'walk' });
    });
    part.stop = part.sit ? part.first + part.nodes.indexOf(part.sit) : -1; part.track = track(part);
    ST[part.first].enter = part.link; if (part.first) ST[part.first - 1].link = part.link;
  }
  for (const p of parts) for (const r of p.rests ?? [0, Math.round(p.nodes.length / 2)]) REST.push(Math.min(p.first + p.nodes.length - 1, p.first + r)); if (REST.at(-1) !== ST.length - 1) REST.push(ST.length - 1); S.REST = REST;
  const list = $('#places'); list.replaceChildren(...parts.filter((p) => p.name).map((p) => { const b = document.createElement('button'); b.textContent = p.name; b.onclick = () => { shut(); jump(p.first); }; p.button = b; return b; }));
}
/** The floor along a part, in metres, going on a little past its end while nothing stands in the way. */
function track(part) {
  const at = ST.slice(part.first, part.first + part.nodes.length), end = at.at(-1), H = 1.6, down = (p) => new T.Vector3(p.x, p.y - H, p.z), to = part.ahead ? V(part.ahead).sub(end.pos).setY(0).normalize() : part.steps ? end.pos.clone().sub(at.findLast((a) => a.pos !== end.pos).pos).setY(0).normalize() : new T.Vector3(0, 0, -1);
  const c = part.quiet ? null : part.curve, L = c ? c.getLength() : 0, room = () => { const N = rough(part.first + part.nodes.length - 1); if (!N?.ready) return 0; if (part.seat) return part.seat[0]; let d = 0; for (let k = 1; k < 6; k += .2) { if (part.P.reach(N, to.clone().multiplyScalar(k).setY(-1.42)) < Math.hypot(k, 1.42) - .12) break; d = k; } return Math.max(0, d - .7); }; let more = 0;
  return { L, get len() { more = Math.max(more, room()); return L + more; }, at(m) { const k = clamp(m, 0, L); const pos = down(c ? c.getPointAt(L ? k / L : 0) : end.pos), dir = c && m < L ? c.getTangentAt(clamp(k / L, 0, 1)).setY(0).normalize() : to.clone(); if (m > L) { pos.addScaledVector(to, m - L); if (part.seat) pos.y += T.MathUtils.smoothstep(m - L, 1.2, 1.6) * part.seat[1]; } return { pos, dir }; } };
}
/** How many metres into its part station position s is. */
const metres = (part, s) => { const i = clamp(s - part.first, 0, part.nodes.length - 1), k = Math.floor(i), A = ST[part.first + k], B = ST[Math.min(part.first + part.nodes.length - 1, part.first + k + 1)]; return part.steps ? (A.c + (B.c - A.c) * (i - k)) / part.steps * part.track.L : 0; };
const where = new T.Vector3(), cur = () => ST[Math.round(S.s)];
/** The view turns in one flowing line through the standing points; it does not stop and start at each of them. */
function flow(k, t, q) {
  const A = ST[k], B = ST[k + 1], dif = (a, b) => a && b && a.link === 'walk' && a.part === b.part ? (q === 'yaw' ? turn(b[q] - a[q]) : b[q] - a[q]) : 0, d = dif(A, B), way = (x, y) => (x * y > 0 ? Math.sign(x) * Math.min(Math.abs(x + y) / 2, 3 * Math.abs(x), 3 * Math.abs(y)) : 0);
  const m0 = way(dif(ST[k - 1], A), d), m1 = way(d, dif(B, ST[k + 2])), t2 = t * t, t3 = t2 * t; return A[q] + (t3 - 2 * t2 + t) * m0 + (3 * t2 - 2 * t3) * d + (t3 - t2) * m1;
}
/** Where one stands and looks at s, seen from part of the walk that station k belongs to. */
function stand(k, s) {
  const A = ST[k], B = ST[k + 1], t = s - k;
  if (!B || A.link !== 'walk' || t <= 0) return { pos: where.copy(A.pos).clone(), yaw: A.yaw, pitch: A.pitch, fov: A.fov, both: A.part.quiet };
  const c = A.part.curve, f = (q) => flow(k, t, q); return { pos: c ? c.getPoint(clamp((A.c + t * (B.c - A.c)) / A.part.steps, 0, 1), where).clone() : A.pos.clone(), yaw: f('yaw'), pitch: f('pitch'), fov: f('fov'), both: A.part.quiet };   // both: an upright phone sees wider here, so the two faces fit
}
const gaze = () => { const k = Math.min(ST.length - 1, Math.floor(S.s)), A = ST[k], B = ST[k + 1]; return A.link !== 'walk' && B && S.s - k > .5 ? stand(k + 1, k + 1) : stand(k, S.s); };
const need = (k) => ST[k] && ST[k].P.node(ST[k].n), rough = (k) => ST[k] && ST[k].P.node(ST[k].n, true);
/** The point as well as it can be seen now: small pictures are there first, and grow sharp when the large ones arrive. */
function best(k) {
  const N = need(k), L = ST[k].P.low.get(ST[k].n); if (!N.ready) return L?.ready ? L : N;
  if (!N.seen) { N.seen = performance.now(); if (L?.ready && !calm) { for (let f = 0; f < 6; f++) N.uniforms['l' + f].value = L.tex[f]; N.uniforms.sharp.value = 0; } }
  if (N.uniforms.sharp.value < 1) N.uniforms.sharp.value = Math.min(1, (performance.now() - N.seen) / 450); return N;
}
async function jump(k) {   // straight to another place, by a soft dissolve
  k = clamp(k, 0, ST.length - 1); S.going = k; await rough(k).loading; if (S.going !== k) return; if (S.up) { eye.hold(1); S.fade = 0; }
  S.s = S.to = k; S.v = S.oy = S.op = S.vy = S.vp = 0; S.going = null;
}
/** One swipe carries one on to the next place to rest, one swipe back to the one before. Never more than two ahead. */
function walk(d) {
  if (S.held || S.going != null || !d) return; const A = cur(), back = Math.abs(turn(S.oy)) > 1.75 && !A.part.quiet, q = Math.sign(back ? -d : d), n = ST.length - 1, on = (S.to - S.s) * q > .02;
  const next = (s) => (q > 0 ? REST.find((r) => r > s + .1) ?? n : REST.findLast((r) => r < s - .1) ?? 0); let to = next(on ? S.to : S.s); const most = next(next(S.s)); if (on && (to - most) * q > 0) to = S.to;
  const seat = A.part.stop; if (seat >= 0 && S.sat !== seat && S.s <= seat + .01 && to > seat) to = seat;   // one comes to rest in the seat, and goes on with the next swipe
  const book = A.part.diary ? A.part.first + A.part.nodes.length - 1 : -1;   // at the desk the next swipe opens the notebook; its last page leads on
  if (book >= 0 && !S.read && q > 0 && (to > book || S.s > book - .5)) { to = book; if (S.atBook && performance.now() - S.atBook > 500) notebook(); }
  S.to = to; S.moved = performance.now(); S.dir = q; S.following = !back; $('#hint').classList.add('gone');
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
  const P = p.place, all = P.papers.filter((q) => q.n !== undefined).sort((a, b) => order(a) - order(b)), i = all.indexOf(p); if (i < 0) return; sound.touch?.('lift');
  S.held = { all, u: i, to: i, open: 0, want: 1, v: 0, first: i }; S.to = S.s; document.body.classList.add('holding'); $('#close').focus({ preventScroll: true });
}
const order = (p) => (p.at_ ??= (() => { let b = 0, d = 1e9; ST.forEach((s, i) => { if (s.P !== p.place) return; const e = s.pos.distanceTo(p.centre); if (e < d) { d = e; b = i; } }); return b * 100 + Math.sign(p.centre.x) * 40 + p.centre.z * .5; })());
function putBack() { if (S.held) { if (S.held.want) sound.touch?.('back'); S.held.want = 0; document.body.classList.remove('holding'); } }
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
    const T_ = p.full ?? p.U.map.value; U.map.value = T_; const wall = cover(T_.userData.a, p.w / p.h, LIST[p.n]?.y); U.crop.value.set(lerp(wall.x, 1, o), lerp(wall.y, 1, o), lerp(wall.z, 0, o), lerp(wall.w, 0, o));
    U.size.value.set(m.scale.x, m.scale.y); U.edge.value = o * vh * .014; U.lit.value = lerp(.95, 1 - Math.min(1, Math.abs(d)) * .45, o); const far = Math.abs(i - H.first) > .5;
    U.a.value = clamp(o * 6, 0, 1) * (far ? o : 1); p.away = o > .02 ? 1 : 0; m.renderOrder = k; eye.front.add(m);
  });
  return ease(H.open);
}
const flip = (d) => { const H = S.held; if (H) H.to = clamp(Math.round(H.to) + d, 0, H.all.length - 1); };

/* ---------- hands: wheel, finger, mouse, keys ---------- */
if (matchMedia('(pointer: coarse)').matches) $('#hint').textContent = 'Swipe up to walk in';
const box = $('#eye'); let drag = null, wheelRest = 0;
addEventListener('wheel', (e) => {
  if (document.body.classList.contains('reading') || e.target.closest?.('#places')) return; e.preventDefault(); const k = e.deltaMode === 1 ? 32 : 1, y = e.deltaY * k, x = e.deltaX * k;
  if (S.held) { const H = S.held, d = Math.abs(x) > Math.abs(y) ? x : y; H.to = clamp(H.to + d * .0022, 0, H.all.length - 1); clearTimeout(wheelRest); wheelRest = setTimeout(() => { H.to = Math.round(H.to); }, 170); return; }
  if (Math.abs(x) > Math.abs(y) * 1.4) S.vy += x * .0009; else wheel(y, performance.now());
}, { passive: false });
/** A trackpad goes on sending long after the fingers have left it; all of that is still the same swipe. A new one is a pause, a turn back or a fresh push. */
const G = { t: 0, sum: 0, ebb: 0, dir: 0, at: 0 };
function wheel(y, t) {
  if (!y) return; const a = Math.abs(y), dir = Math.sign(y), fresh = t - G.t > 170 || dir !== G.dir && a > 3 || t - G.at > 420 && a > 14 && a > G.ebb * 2.2; G.t = t;
  if (fresh) Object.assign(G, { sum: 0, dir, ebb: a, done: false }); if (dir !== G.dir) return; G.sum += a; G.ebb += (a - G.ebb) * .3;
  if (!G.done && G.sum > 5 || G.done && G.sum > 2600) { G.done = true; G.sum = 6; G.at = t; walk(dir); }   // a hand that keeps scrolling keeps going
}
box.addEventListener('pointerdown', (e) => { drag = { x: e.clientX, y: e.clientY, x0: e.clientX, y0: e.clientY, t: performance.now(), far: 0 }; box.setPointerCapture(e.pointerId); if (S.held) S.held.drag = true; });
box.addEventListener('pointermove', (e) => {
  if (!drag) { hover(e); return; }
  const dx = e.clientX - drag.x, dy = e.clientY - drag.y; drag.x = e.clientX; drag.y = e.clientY; drag.far = Math.max(drag.far, Math.hypot(e.clientX - drag.x0, e.clientY - drag.y0));
  if (S.held) { S.held.u = clamp(S.held.u - dx / innerWidth * 1.6, -.3, S.held.all.length - .7); drag.vx = dx; return; }
  const k = cam.fov * Math.PI / 180 / innerHeight * 1.15;
  if (e.pointerType === 'touch' && Math.abs(dy) > Math.abs(dx)) { drag.up = (drag.up ?? 0) - dy; if (Math.abs(drag.up) > (drag.gone ? 330 : 16)) { walk(drag.up); drag.gone = true; drag.up = 0; } return; }   // a finger walks up and down, and looks to the sides
  S.oy -= dx * k; S.op += dy * k; S.vy = -dx * k * 60; S.vp = dy * k * 60; S.dragged = performance.now(); S.following = false;
});
const up = (e) => {
  if (!drag) return; const d = drag; drag = null;
  if (S.held) { const H = S.held; H.drag = false; H.to = clamp(Math.round(H.u - (d.vx || 0) * .03), 0, H.all.length - 1); if (d.far < 6 && e.type === 'pointerup') { const x = e.clientX / innerWidth; x < .22 ? flip(-1) : x > .78 ? flip(1) : Math.abs(e.clientY / innerHeight - .5) > .42 && putBack(); } return; }
  if (d.far < 6 && e.type === 'pointerup') { const p = under(e); if (p?.p && p.p === screenOf(cur().part)) onScreen(); else if (p?.p) lift(p.p); else step(e); }
};
box.addEventListener('pointerup', up); box.addEventListener('pointercancel', up);
const ray = new T.Raycaster(), ndc = new T.Vector2();
const aim = (e) => { ndc.set(e.clientX / innerWidth * 2 - 1, 1 - e.clientY / innerHeight * 2); ray.setFromCamera(ndc, cam); };
function under(e) {
  if (S.going != null || !ST.length) return; const A = cur(); aim(e); const hit = ray.intersectObjects(A.P.papers.filter((p) => p.shown > .5 && p.n !== undefined).map((p) => p.mesh))[0]; if (!hit) return;
  const N = need(Math.round(S.s)), dir = hit.point.clone().sub(N.pos); if (!N.ready || A.P.reach(N, dir) < dir.length() * .93 - .15) return;   // something stands in front of it
  return { p: A.P.papers.find((p) => p.mesh === hit.object) };
}
function hover(e) { if (S.held) { const x = e.clientX / innerWidth; box.style.cursor = x < .22 ? 'w-resize' : x > .78 ? 'e-resize' : 'grab'; return; } box.style.cursor = under(e) ? 'pointer' : 'grab'; }
function step(e) {   // a press on the ground walks there
  aim(e); const k0 = Math.round(S.s), A = ST[k0], d = ray.ray.direction, down = d.y < -.05, foot = down && ray.ray.origin.clone().addScaledVector(d, 1.6 / -d.y), flat = d.clone().setY(0).normalize(); let b = null, best = 1e9;
  for (let k = Math.max(0, k0 - 4); k <= Math.min(ST.length - 1, k0 + 4); k++) { if (k === k0 || ST[k].part !== A.part) continue; const v = ST[k].pos.clone().sub(cam.position).setY(0), a = v.angleTo(flat); if (a > .7) continue; const q = down ? Math.hypot(ST[k].pos.x - foot.x, ST[k].pos.z - foot.z) : a + Math.abs(Math.abs(k - k0) - 2) * .1; if (q < best) { best = q; b = k; } }
  if (b === null) return; S.to = b; S.dir = Math.sign(b - S.s); S.moved = performance.now(); S.following = false; $('#hint').classList.add('gone');
}
const keys = new Set();
addEventListener('keydown', (e) => {
  if (document.body.classList.contains('reading')) return;
  if (S.held) { if (e.key === 'Escape') putBack(); if (e.key === 'ArrowRight') flip(1); if (e.key === 'ArrowLeft') flip(-1); return; }
  if (/^(PageDown|PageUp| )$/.test(e.key) && !e.target.closest?.('button')) { e.preventDefault(); if (!e.repeat) walk(e.key === 'PageUp' || e.shiftKey ? -1 : 1); return; }
  if (/^(Arrow|[wasdWASD]$)/.test(e.key)) { const u = /^(ArrowUp|w)$/i.test(e.key), d = /^(ArrowDown|s)$/i.test(e.key); if ((u || d) && !e.repeat) walk(u ? 1 : -1); keys.add(e.key.toLowerCase()); if (e.key.startsWith('Arrow')) e.preventDefault(); }
});
addEventListener('keyup', (e) => keys.delete(e.key.toLowerCase())); addEventListener('blur', () => keys.clear());
$('#close').onclick = putBack; $('#prev').onclick = () => flip(-1); $('#next').onclick = () => flip(1);
const shut = () => { document.body.classList.remove('choosing'); $('#now').setAttribute('aria-expanded', false); };
$('#now').onclick = () => $('#now').setAttribute('aria-expanded', document.body.classList.toggle('choosing')); box.addEventListener('pointerdown', shut);
async function notebook() {
  if (S.opening) return; S.opening = true; const { openDiary } = await import('./diary.js'); sound.touch?.('page');
  openDiary({ from: S.book, onend: (d) => { S.on = d; }, onclose: () => { S.opening = false; S.read = true; S.moved = performance.now(); if (S.on > 0) walk(1); else if (S.on < 0) walk(-1); else $('#open').focus(); S.on = 0; } });
}
$('#open').onclick = notebook;
const sound = new Sound([1e9, 1e9]); $('#sound').onclick = (e) => { const on = sound.toggle(); e.currentTarget.setAttribute('aria-pressed', on); e.currentTarget.textContent = on ? 'Music on' : 'Music off'; };

/* ---------- every frame ---------- */
let tick = 1 / 60, last = performance.now(), slow = 0, quick = 0, scale = 1;
const fit = () => eye.size(innerWidth, innerHeight, Math.min(devicePixelRatio, 2, Math.sqrt(3.2e6 / innerWidth / innerHeight)) * scale);   // finer than the pictures themselves would only cost time
 addEventListener('resize', fit); fit();
const camB = new T.PerspectiveCamera(60, 1, .04, 1200), wide = () => (cam.aspect < 1 ? 1.18 : 1);
const seen = (v) => Math.max(v.fov * wide(), v.both && cam.aspect < 1 ? 84 : 0);
function aimCam(c, v, w) {
  const br = calm ? 0 : 1; c.position.copy(v.pos); c.position.y += Math.sin(w * .8) * .006 * br; c.aspect = cam.aspect; c.fov = lerp(seen(v), Math.max(29, Math.atan(Math.tan(14.8 * Math.PI / 180) / cam.aspect) * 360 / Math.PI), HALL.low.value);   // while the film runs the screen fills the view, upright phones too
  c.quaternion.setFromEuler(eul.set(clamp(v.pitch + S.op, -1.35, 1.35) + Math.sin(w * .5) * .0022 * br, -(v.yaw + S.oy) + Math.sin(w * .37 + 1) * .003 * br, 0, 'YXZ')); c.updateProjectionMatrix(); c.updateMatrixWorld();
}
function show(P, dt) {   // pictures come up as one comes near, each in its own time
  for (const p of P.papers) {
    const d = p.centre.distanceTo(cam.position), reach = p.big ? 80 : p === reel.p ? 60 : p.banner !== undefined ? 16 : 9.5; if (d < reach + 5) put(p);
    const go = p.ready && d < reach ? 1 : p.shown > .5 && d < reach + 9 ? 1 : 0; p.shown += clamp(go - p.shown, -dt * 1.2, dt * (.55 + (p.centre.x * 7.3 % 1 + 1) % 1 * .35)); if (p.big && p.ready) p.shown = 1;
  }
  for (const p of P.papers) if (p.slides && p.ready && !S.held && !p.running) {   // the projector goes on by itself
    p.since = (p.since ?? 0) + dt; if (p.since > 5.5 && !p.next) p.next = picture(p.slides[(p.slides.indexOf(p.n) + 1) % p.slides.length], true);
    if (p.since > 6.5) { p.shown = Math.max(0, p.shown - dt * 3.2); if (p.shown <= 0) { p.next.then((t) => { p.n = p.slides[(p.slides.indexOf(p.n) + 1) % p.slides.length]; p.U.map.value = t; p.U.crop.value.set(1, 1, 0, 0); fitScreen(p, t.userData.a); p.full = null; p.sharp = false; }); p.next = null; p.since = 0; } }
  }
  return P.papers.filter((p) => p.shown > .001 && !p.away);
}
const fitScreen = (p, a) => { const A = p.w / p.h; p.U.pad.value.set(a < A ? A / a : 1, a < A ? 1 : a / A); };   // slides are shown whole
/* ---------- the film in the hall: one sits down, the lights go down, it plays ---------- */
const reel = S.reel = { low: 0, still: 0 }, tiny = Object.assign(document.createElement('canvas'), { width: 1, height: 1 }).getContext('2d', { willReadFrequently: true });
const screenOf = (part) => part.film && part.P.papers.find((p) => p.U.glow.value);
const roll = () => { const v = reel.v; v.muted = !sound.on; v.play().catch(() => { v.muted = true; v.play().catch(() => {}); }); };
function onScreen() { const k = cur().part.stop; if (Math.abs(S.s - k) > .3) { reel.stopped = false; jump(k); } else if (reel.v) { reel.stopped = !reel.stopped; reel.stopped ? reel.v.pause() : roll(); } }   // a press on the screen: sit down, or pause
function film(C, dt) {
  const part = C.part, p = part.P && screenOf(part);
  if (p && !reel.v) { const v = reel.v = Object.assign(document.createElement('video'), { src: part.film, playsInline: true, muted: true, preload: 'auto' }); v.setAttribute('playsinline', ''); const t = reel.t = new T.VideoTexture(v); t.colorSpace = T.NoColorSpace; t.generateMipmaps = false; t.minFilter = T.LinearFilter; reel.p = p; HALL.lamp.value.copy(p.centre); }
  const v = reel.v, sat = part.stop >= 0 && Math.abs(S.s - part.stop) < .3 && !S.held, q = reel.p;   // one sits, with or without a film
  reel.still = sat && Math.abs(S.v) < .05 ? reel.still + dt : 0; if (reel.still > .3 && performance.now() - (S.moved || 0) > 400 || reel.still > 6) S.sat = part.stop;   // the film begins also while the hand still scrolls; after a rest, or six seconds, the next scroll goes on
  else if (!(part.stop >= 0) || Math.abs(S.s - part.stop) > 1) S.sat = null;
  const on = sat && !!p && (reel.on || reel.still > .6); if (on !== !!reel.on) { reel.on = on; document.body.classList.toggle('film', on); if (on) { reel.stopped = calm; if (v.ended) v.currentTime = 0; } else v?.pause(); }
  const aim = on ? (v.ended ? .3 : reel.stopped ? .6 : 1) : 0; reel.low += clamp(aim - reel.low, -dt * .7, dt * .5); HALL.low.value = ease(clamp(reel.low, 0, 1));
  if (on && reel.low > .55 && q.ready && !q.running && v.readyState > 2) { q.running = { map: q.U.map.value, pad: q.U.pad.value.clone() }; q.U.map.value = reel.t; q.U.pad.value.set(1, 1); if (!reel.stopped) roll(); }   // for those who prefer less motion it waits for a press
  if (!on && q?.running && reel.low < .35) { q.U.map.value = q.running.map; q.U.pad.value.copy(q.running.pad); q.running = null; q.since = 0; }
  if (q?.running) {
    if (on && !v.muted !== sound.on) v.muted = !sound.on;
    if ((reel.look = (reel.look ?? 0) + dt) > .12 && v.readyState > 1) { reel.look = 0; tiny.drawImage(v, 0, 0, 1, 1); const d = tiny.getImageData(0, 0, 1, 1).data; (reel.want ??= new T.Vector3()).set(d[0], d[1], d[2]).multiplyScalar(1.5 / 255); }
    if (reel.want) HALL.tone.value.lerp(reel.want, 1 - Math.exp(-dt * 5));
  }
  if (part.stop >= 0) part.left = S.s > part.stop + .05;
  two.film = { on, low: HALL.low.value, tone: HALL.tone.value, past: part.stop >= 0 && S.s > part.stop + 6.5 };
}
function frame(now) {
  requestAnimationFrame(frame); const dt = tick = Math.min(.05, tick + (Math.min(.05, (now - last) / 1000) - tick) * .25), raw = (now - last) / 1000; last = now, S.frames = (S.frames || 0) + 1; if (document.body.classList.contains('reading')) return;
  if (raw > .024) { if (++slow > 50 && scale > .55) { scale *= .85; slow = 0; fit(); } } else { slow = Math.max(0, slow - .5); if (scale < 1 && raw < .018 && !slow) { if (++quick > 600) { scale = Math.min(1, scale / .85); quick = 0; fit(); } } else quick = 0; }   // sharp again once the machine is free
  const n = ST.length - 1, w = now / 1000;
  if (keys.has('arrowup') || keys.has('w')) { if (S.s > S.to - 1.5 && now - S.moved > 600) walk(1); } if (keys.has('arrowdown') || keys.has('s')) { if (S.s < S.to + 1.5 && now - S.moved > 600) walk(-1); }
  if (keys.has('arrowleft') || keys.has('a')) S.vy -= dt * 6; if (keys.has('arrowright') || keys.has('d')) S.vy += dt * 6;
  // one slows down softly before a point whose pictures are still on their way
  let goal = S.to; if (S.to > S.s) { for (let k = Math.floor(S.s) + 1; k <= Math.min(Math.ceil(S.to), S.s + 5); k++) if (!best(k).ready) { goal = Math.min(S.to, Math.max(S.s, k - 1)); break; } }
  // a soft spring: steps begin and end without a jolt
  const K = Math.min(n, Math.floor(S.s)), A0 = ST[K], slowly = ST[K].link !== 'walk' || ST[K + 1]?.n === ST[K].n ? 1.05 : (A0.part.pace ?? 2.2) * 1.75 * (1 + .5 * clamp((Math.abs(S.to - S.s) - 7) / 6, 0, 1)), a0 = (goal - S.s) * 7 - S.v * 5.3, a = a0 * S.v >= 0 ? clamp(a0, -5, 5) : a0; S.lim = (S.lim ?? slowly) + (slowly - (S.lim ?? slowly)) * (1 - Math.exp(-dt * 6)); S.v = clamp(S.v + a * dt, -S.lim, S.lim); const s = clamp(S.s + S.v * dt, 0, n);
  if ([Math.floor(s), Math.min(n, Math.floor(s) + (s % 1 > 0 ? 1 : 0))].every((k) => best(k).ready)) S.s = s; else S.v *= .8;
  if (Math.abs(S.to - S.s) < .0006 && Math.abs(S.v) < .002) { S.s = S.to; S.v = 0; }
  if (!drag) { S.oy += S.vy * dt; S.op += S.vp * dt; const k = Math.exp(-dt * 5); S.vy *= k; S.vp *= k; }
  if (S.following && Math.abs(S.v) > .03 && now - (S.dragged || 0) > 500) { const k = Math.exp(-dt * 1.9 * Math.min(1, Math.abs(S.v) * 1.2)); S.oy = turn(S.oy) * k; S.op *= k; }
  if (A0.link === 'walk' && ST[K + 1]?.n !== A0.n && Math.abs(S.v) > .35 && !A0.part.quiet) sound.step?.(A0.part.air);
  const i = Math.min(n, Math.floor(S.s)), t = S.s - i, A = ST[i], B = ST[i + 1]; S.op = clamp(gaze().pitch + S.op, -1.35, 1.35) - gaze().pitch;
  const on_ = S.dir < 0 ? -1 : 1, far = eye.phone ? 3 : 5; for (let k = 0; k <= far; k++) need(i + k * on_); need(i + 1); need(i - on_); need(S.to);
  { let busy = 0; for (let k = 0; k <= 18 && busy < 4; k++) for (const q of k && k < 6 ? [i + k * on_, i - k * on_] : [i + k * on_]) { const L = rough(q); if (L && !L.ready) busy++; } const L = rough(S.to); void L; }
  const keep = new Set([...Array(far + 3).keys()].map((k) => (k - 2) * on_).concat(1).map((k) => need(i + k)).concat(need(S.to))); for (const P of Object.values(places)) for (const N of [...P.nodes.values()]) if (N.ready && !keep.has(N) && now - N.used > 1500) P.drop(N);
  if (!(S.frames % 60)) for (const P of Object.values(places)) for (const L of [...P.low.values()]) if (L.ready && now - L.used > 8000) P.drop(L);
  const C = cur(); if (C.part !== S.part) { S.part = C.part; place(C.part); }
  const Na = best(i), cross = A.link !== 'walk' && B && t > .0005, l = eye.last.u; let dim = 0; film(C, dt); two.move(dt, S.v, calm, cross, cross && !!(A.part.seats || B.part.seats)); if (!Na.ready) return; const alone = !C.part.seats && !A.part.seats && !B?.part.seats && (cross || !!eye.word?.a); eye.apart = alone; two.apart(alone); S.fade = Math.min(1, S.fade + dt / (calm ? .35 : 1.5));
  if (!cross) {
    l.kind.value = 0; thread.along(A.part, ST, w); aimCam(cam, stand(i, S.s), w); air.move(w, cam); two.place(A.part, metres(A.part, S.s), cam, stand(i, S.s).yaw); const Nb = t > .0005 && B.n !== A.n ? best(i + 1) : null; dim = holding(dt); eye.scene(Na, Nb?.ready ? Nb : null, ease(t), show(A.P, dt)); l.mix_.value = S.fade >= 1 ? 1 : ease(S.fade); l.push.value = 1;
  } else {   // one season melts into the next where one stands; at a door one leans forward into the next room
    const door = A.link === 'door' ? 1 : 0, e = ease(t), va = stand(i, i), vb = stand(i + 1, i + 1), Nb = best(i + 1), fa = seen(va), fb = seen(vb), pa = va.pitch; va.fov *= 1 - .16 * e * door; vb.fov *= 1 + .14 * (1 - e) * door;
    l.kind.value = S.fade >= 1 ? (A.link === 'turn' ? 2 : 1) : 0;
    if (S.fade >= 1) { thread.along(A.part, ST, w); aimCam(cam, va, w); air.move(w, cam); two.place(A.part, metres(A.part, i), cam, va.yaw); eye.scene(Na, null, 0, show(A.P, dt), eye.old); }
    thread.along(B.part, ST, w); aimCam(cam, vb, w); air.move(w, cam); two.place(B.part, metres(B.part, i + 1), cam, vb.yaw); if (Nb.ready) eye.scene(Nb, null, 0, show(B.P, dt)); l.push.value = 0; l.mix_.value = S.fade >= 1 ? e : ease(S.fade); holding(dt);
    if (alone) { aimCam(cam, { ...vb, pitch: lerp(pa, vb.pitch, e) }, w); cam.fov = lerp(fa, fb, e); cam.updateProjectionMatrix(); two.across(e, vb); }   // the two walk through it, in front of both
  }
  const end = tale.move(eye, cam.aspect, S.held ? 1 - ease(S.held.open) : 1); l.dim.value = dim; eye.finish(); S.fov = cam.fov;
  if (end !== undefined) document.body.style.setProperty('--in', A.part.quiet ? clamp(1 - S.s * .7, 0, 1) : end);
  const book = !!C.part.diary && C.i === C.part.nodes.length - 1 && !S.held; if (book !== S.bookNear) { S.bookNear = book; document.body.classList.toggle('book', book); S.atBook = book ? now : 0; if (book) import('./diary.js'); }
  if (C.part.diary && C.i < C.part.nodes.length - 2) S.read = false; if (book) S.book = rect([[-.26, -.45, .73], [0, -.45, .73], [0, -.25, .73], [-.26, -.25, .73]]);
  carry(eye.gl, S.up && Math.abs(S.v) > .02 ? 3 : 6); const soon = ST[Math.min(n, i + 4)].part; if (soon !== C.part && raw < .02) air.ready?.(soon.air, eye);
  if (!S.up) { S.up = true; document.body.classList.add('up'); }
}
const rect = (q) => { const p = q.map((v) => V(v).project(cam)).map((v) => [(v.x + 1) / 2 * innerWidth, (1 - v.y) / 2 * innerHeight]), x = p.map((v) => v[0]), y = p.map((v) => v[1]); return { x: Math.min(...x), y: Math.min(...y), w: Math.max(...x) - Math.min(...x), h: Math.max(...y) - Math.min(...y) }; };
function place(part) {
  $('#now').textContent = part.name ?? 'Places'; document.querySelectorAll('#places button').forEach((b) => b.removeAttribute('aria-current')); part.button?.setAttribute('aria-current', 'true');
  air.set(part.air, eye, calm); sound.place?.(part.air); if (!part.quiet) history.replaceState(null, '', '#' + part.id);
}
const thread = eye.thread = new Thread(), two = new Couple(eye); two.thread = thread; two.open(location.search.includes('fake'));
await lay(); const at = PARTS.find((p) => p.ok && p.id === location.hash.slice(1)); S.s = S.to = at?.first ?? 0;
if (!ST.length) { $('#hint').textContent = 'The campus is still being drawn'; document.body.classList.add('up'); throw new Error('no place is complete yet: see STATUS.md'); }
{ let on = true; const go = () => { if (on) { carry(eye.gl, 12); requestAnimationFrame(go); } }; go(); await rough(S.s).loading; on = false; }
if (!S.s) { const b = ST[0].P.papers.find((p) => p.big); if (b) { await put(b); b.shown = 1; } }
const tale = new Tale({ S, ST, parts: lay.parts, jump, calm });
requestAnimationFrame(frame);
// while somebody walks, the rendering of the missing places waits: serve.mjs looks after that
let told = 0; const here = () => { if (document.hidden || Date.now() - told < 4000) return; told = Date.now(); fetch('here', { method: 'POST' }).catch(() => {}); };
for (const k of ['wheel', 'pointermove', 'pointerdown', 'keydown']) addEventListener(k, here, { passive: true, capture: true }); setInterval(() => { if (reel.on && !reel.v?.ended) here(); }, 4000); here();
Object.assign(S, { two, jump, lift, eye, places, putBack, walk, PARTS, cur });
