// Not part of the visible page. frames.mjs opens this in a Chrome of its own and takes the pictures of one camera move,
// which index.html then plays with the scroll. ?id=<part of story.js>&w=1600&h=900
import * as T from 'three';
import { Eye, Place, paper, V, HALL, carry } from './world.js';
import { PARTS, HANG, POOL } from './story.js';
import { PICTURES } from './pictures.js';
import { Couple } from './couple.js';
import { Thread } from './thread.js';
import { banner } from './banner.js';
import { air } from './life.js';
const Q = new URLSearchParams(location.search), id = Q.get('id'), w = +Q.get('w') || 1600, h = +Q.get('h') || 900, { clamp, lerp, smoothstep: smooth } = T.MathUtils, tall = h > w;
const run = (a, b) => Array.from({ length: Math.abs(b - a) + 1 }, (_, i) => a + Math.sign(b - a) * i);
// the camera moves are shorter than the old walk: only the best stretch of it
const CUT = {
  audi: { nodes: [7, ...run(30, 35)], per: 9, more: 40, target: [0, -4.95, 2.62], fovs: [62, 60, 58, 56, 54, 50, 46], last: 22 },
  hallway: { nodes: run(1, 11) }, evening: { nodes: run(12, 1), look: null, bag: [.6175, .556] }, morning: { bag: [.6225, .57] }, falgun: { nodes: run(2, 7), per: 11, dwell: 1.4 }, bridge: { nodes: run(1, 11) }, classroom: { nodes: run(8, 10), per: 28, dwell: 2, look: [[-1.5, -5.1, 1.5], [-.7, -3, 1.05], [-.13, -.42, .73]], fov: [68, 62, 52], book: [[-.26, -.45, .73], [0, -.45, .73], [0, -.25, .73], [-.26, -.25, .73]] },
};
const part = { ...PARTS.find((p) => p.id === id), ...CUT[id] }, eye = new Eye(document.querySelector('#eye')), cam = eye.cam, LIST = await (await fetch('photos/list.json')).json();
eye.size(w, h, 2); const P = part.P = new Place(part.place); P.gl = eye.gl; await P.open(); if (part.nodes === 'all') part.nodes = P.data.points.map((_, i) => i + 1);
if (part.nodes[0] === part.nodes[1]) part.nodes = part.nodes.slice(1);

/* pictures on the walls, as in the walk */
const file = (n, big) => (typeof n === 'string' ? `photos/${n}.jpg` : `photos/${String(n).padStart(3, '0')}${big ? '' : '_s'}.jpg`);
const finish = (t, im) => { t.flipY = false; t.colorSpace = T.NoColorSpace; t.anisotropy = 16; t.minFilter = T.LinearMipmapLinearFilter; t.generateMipmaps = true; t.needsUpdate = true; t.userData = { a: im.width / im.height }; return t; };
const picture = async (n, big) => { const im = await createImageBitmap(await (await fetch(file(n, big))).blob(), { imageOrientation: 'flipY', colorSpaceConversion: 'none' }); return finish(new T.Texture(im), im); };
const cover = (a, A, f) => { const x = a > A ? A / a : 1, y = a > A ? 1 : a / A; return new T.Vector4(x, y, (1 - x) / 2, f === undefined ? (1 - y) * .62 : clamp(1 - f - y / 2, 0, 1 - y)); };
{
  const H = HANG[part.place] || {}, all = PICTURES[part.set]?.length ? PICTURES[part.set] : POOL, pool = [...all]; let i = 0; const at = part.nodes.map((n) => P.at[n - 1]);
  P.papers = P.data.photos.map((q) => paper({ ...q, screen: q.screen || part.place === 'classroom' && q.name === 'PHOTO_1' }));
  for (const p of P.papers) {
    if (p.h / p.w > 2.2) { p.banner = i++; continue; } let n = H[p.name]; if (p.U.glow.value) n = PICTURES.slides[0];
    if (n === undefined) { const A = p.w / p.h; if (!pool.length) pool.push(...all); let b = 0, best = 9; pool.slice(0, 14).forEach((m, k) => { const d = Math.abs(Math.log(LIST[m].w / LIST[m].h / A)) + k * .012; if (d < best) { best = d; b = k; } }); n = pool.splice(b, 1)[0]; }
    p.n = n;
  }
  await Promise.all(P.papers.map(async (p) => {
    const near = Math.min(...at.map((a) => a.distanceTo(p.centre))); if (near > 22 && p.n !== 'banner') return; p.shown = 1;
    const t = p.banner !== undefined ? finish(...(await banner(p.banner, LIST))) : await picture(p.n, near < 4.5 || p.U.glow.value > 0); p.U.map.value = t;
    if (p.U.glow.value) { const a = t.userData.a, A = p.w / p.h; p.U.pad.value.set(a < A ? A / a : 1, a < A ? 1 : a / A); } else p.U.crop.value.copy(cover(t.userData.a, p.w / p.h, LIST[p.n]?.y));
  }));
}
/* the way of the camera: one soft line through the standing points */
const pts = part.nodes.map((n) => P.at[n - 1]), curve = new T.CatmullRomCurve3(pts, false, 'centripetal'), N = pts.length - 1;
const ang = (a, b) => { const d = b.clone().sub(a); return [Math.atan2(d.x, -d.z), Math.atan2(d.y, Math.hypot(d.x, d.z))]; };
const view = pts.map((p, i) => { const o = part.target ?? part.look?.[i] ?? part.ahead, [yaw, pitch] = o ? ang(p, V(o)) : ang(p, pts[Math.min(N, i + 1)].clone().add(i === N ? p.clone().sub(pts[N - 1]) : new T.Vector3())); return { yaw, pitch: o && (part.look || part.target) ? pitch : pitch * .5, fov: part.fovs?.[i] ?? part.fov?.[i] ?? 62 }; });
view.forEach((v, i) => { if (i) v.yaw = view[i - 1].yaw + Math.atan2(Math.sin(v.yaw - view[i - 1].yaw), Math.cos(v.yaw - view[i - 1].yaw)); });
const flow = (k, t, q) => { const g = (i) => view[clamp(i, 0, N)][q], [a, b, c, d] = [g(k - 1), g(k), g(k + 1), g(k + 2)]; return b + .5 * t * (c - a + t * (2 * a - 5 * b + 4 * c - d + t * (3 * (b - c) + d - a))); };
const count = +Q.get('n') || Math.min(112, N * (part.per ?? 8)) + (part.more ?? 0), walkTo = 1 - (part.more ?? 0) / count;

const loaded = async (n) => { const M = P.node(n); let on = true; const go = () => { if (on) { carry(eye.gl, 20); setTimeout(go); } }; go(); await M.loading; on = false; return M; };
if (part.bag) {   // the thread is tied to the red bag on the steps: where the bag stands in the last wide picture
  const c = new T.PerspectiveCamera(view[N].fov, 16 / 9, .04, 1200); c.position.copy(pts[N]); c.quaternion.setFromEuler(new T.Euler(view[N].pitch, -view[N].yaw, 0, 'YXZ')); c.updateMatrixWorld(); const d = new T.Vector3(part.bag[0] * 2 - 1, 1 - part.bag[1] * 2, .5).unproject(c).sub(c.position).normalize(), M = await loaded(part.nodes[N]), q = c.position.clone().addScaledVector(d, P.reach(M, d) - .03); part.tie = [q.x, q.y + .62, q.z];
}
const thread = eye.thread = new Thread(); const ST = part.nodes.map((n) => ({ pos: P.at[n - 1], part })); part.left = false; if (part.sit) part.sit = part.nodes.at(-1); thread.along(part, ST, 0);
let two = null; if (part.seats) { two = new Couple(eye); await two.open(false); HALL.lamp.value.copy(P.papers.find((p) => p.U.glow.value).centre); HALL.tone.value.set(.42, .36, .34); eye.apart = false; }
air.set(part.air, eye, false);
const out = new OffscreenCanvas(w, h), g = out.getContext('2d', { alpha: false }); g.imageSmoothingQuality = 'high';
const corners = (p) => { const q = p.mesh.geometry.attributes.position; return [3, 2, 1, 0].map((i) => { const v = new T.Vector3().fromBufferAttribute(q, i).project(cam); return [(v.x + 1) / 2, (1 - v.y) / 2].map((x) => +x.toFixed(5)); }); };   // tl tr br bl
const spot = (q) => q.map((v) => { const p = V(v).project(cam); return [(p.x + 1) / 2, (1 - p.y) / 2].map((x) => +x.toFixed(5)); });
const mark = P.papers.find((p) => p.n === 'banner' || part.film && p.U.glow.value) ?? null;
/** The same soft swing that the shader in thread.js gives the thread. */
function sway(a, m) { const u = thread.material.uniforms, t = u.t.value, L = u.long_.value, n = Math.hypot(a.x - u.who.value.x, a.z - u.who.value.z), z = (1 - .94 * smooth(a.distanceTo(cam.position), 4, 11)) * smooth(n, .5, 2.6) * smooth(L - m, 0, 2), S = Math.sin; a.x += (S(m * .55 + t * .35) * .30 + S(m * 1.7 - t * .5) * .07) * z; a.y += (S(m * .8 + t * .45) * .13 + S(m * 2.3 + t * .7) * .03) * z; return a.addScaledVector(u.by.value, Math.exp(-n * n * .5)); }
/** Where the thread comes in from below, across the picture: 0 left, 1 right; null if it is not there. */
function foot() { const a = thread.geometry.attributes.p, L = thread.material.uniforms.long_.value, pts2 = []; for (let i = 0; i < a.count; i += 2) { const v = sway(new T.Vector3().fromBufferAttribute(a, i), i / (a.count - 2) * L), z = -v.clone().applyMatrix4(cam.matrixWorldInverse).z; if (z < .3) continue; v.project(cam); pts2.push([+((v.x + 1) / 2).toFixed(4), +((1 - v.y) / 2).toFixed(4)]); if (pts2.length > 60) break; } return pts2.filter((p) => p[1] > .3 && p[1] < 1.6).slice(0, 40); }
let clock = 0;
window.count = count; window.shot = async (i) => {
  const s = i / (count - 1), m = clamp(s / walkTo, 0, 1) * N, k = Math.min(N - 1, Math.floor(m)), t0 = m - k, t1 = smooth(t0, 0, 1), dw = part.dwell ?? .65, t = dw > 1 ? lerp(t1, smooth(t1, 0, 1), dw - 1) : lerp(t0, t1, dw), mm = k + t, end = clamp((s - walkTo) / (1 - walkTo || 1), 0, 1), e = smooth(end, 0, 1);
  const A = await loaded(part.nodes[k]), B = await loaded(part.nodes[k + 1]); for (const M of [...P.nodes.values()]) if (M.ready && ![k, k + 1].some((q) => part.nodes[q] === M.n)) P.drop(M);
  cam.position.copy(curve.getPoint(mm / N)); let fov = flow(k, t0, 'fov'); if (part.last) fov = lerp(fov, part.last, e); if (tall) { fov = part.id === 'opening' ? Math.max(fov * 1.18, 60) : part.last ? lerp(fov * 1.25, Math.atan(Math.tan(16 * Math.PI / 180) / (w / h)) * 360 / Math.PI, e) : fov * 1.18; }
  cam.fov = fov; cam.quaternion.setFromEuler(new T.Euler(flow(k, t0, 'pitch'), -flow(k, t0, 'yaw'), 0, 'YXZ')); cam.updateProjectionMatrix(); cam.updateMatrixWorld();
  HALL.low.value = part.film ? smooth(end, .1, .85) : 0; thread.material.uniforms.t.value = s * 3;
  if (two) { two.film = { on: end > .5, low: HALL.low.value, tone: HALL.tone.value }; two.move(1 / 30, 0, false, false, true); two.place(part, 0, cam, 0); }
  if (!clock) for (let j = 0; j < 90; j++) air.move(clock += .1, cam); air.move(clock += .05, cam);
  eye.last.u.mix_.value = 1; eye.last.u.dim.value = 0; eye.scene(A, part.nodes[k + 1] === part.nodes[k] ? null : B, smooth(t, .22, .78), P.papers.filter((p) => p.shown)); eye.finish();
  g.drawImage(eye.gl.domElement, 0, 0, w, h); const b = await out.convertToBlob({ type: 'image/jpeg', quality: .84 }), r = new FileReader(); await new Promise((ok) => { r.onload = ok; r.readAsDataURL(b); });
  return { jpg: r.result.split(',')[1], quad: part.book ? spot(part.book) : part.bag ? spot([[part.tie[0], -part.tie[2], part.tie[1] - .62]]) : mark ? corners(mark) : null, foot: foot() };
};
Object.assign(window, { eye, P, two, part, mark }); window.ok = true;
