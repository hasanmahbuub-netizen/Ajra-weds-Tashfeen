// Page 1, rough: one glide over and through the first painted campus to the steps, then looking around.
//   campus.html            plays, then one looks around by dragging
//   campus.html?t=12       one moment, still        campus.html?plan    from straight above
import * as L from './look.js'; import { pair, flow, soft, clamp, mix } from './people.js';
const { renderer, camera, scene, V, THREE } = L, q = new URLSearchParams(location.search);
export const END = 10, tall = () => innerWidth < innerHeight;
// seconds, [where x y z, looking at x y z, lens]
const WIDE = [
  [0, [-150, 122, 122, -4, 0, 0, 29]], [2.3, [-141, 62, 44, -80, 14, 0, 24]], [3.7, [-84, 53, 6, 14, 2, -2, 20]], [4.9, [-42, 31, 0, 36, 2, -5, 19]],
  [6.6, [-2, 7.6, -1, 56, 2.4, -10, 19]], [7.9, [26, 3.2, -3.2, 60, 1.6, -11.4, 20]], [8.9, [45, 2.1, -7.2, 60.8, 1.35, -11.7, 22]], [END, [56.9, 1.5, -10.7, 60.9, 1.2, -11.72, 27]],
];
const TALL = WIDE.map(([t, k]) => [t, [...k]]);   // an upright screen looks along the campus, so all of it still fits
TALL[0][1] = [-240, 196, 52, -16, 0, -2, 29]; TALL[1][1] = [-124, 66, 14, -76, 14, 0, 25]; TALL[2][1] = [-76, 54, 5, 20, 3, -3, 19]; TALL[3][1] = [-38, 32, 0, 36, 4, -5, 19]; TALL[7][1] = [56.7, 1.55, -10.7, 60.9, 1.12, -11.72, 27];
const path = () => (tall() ? TALL : WIDE);
export const at = (t) => flow(path(), t);
const SEAT = { x: 60.88, y: .36 }, HOW = [{ z: -12.08, yaw: Math.PI / 2 - .1, way: [[17.2, [66.2, -17.6]], [21.4, [63.2, -14.3]], [23.6, [60.2, -12.12]]] }, { z: -11.36, yaw: Math.PI / 2 + .1, way: [[17.5, [67.4, -7.6]], [21.6, [63.4, -9.7]], [24, [60.2, -11.34]]] }];
let two;
/** What the two of them do at second t: they come from two sides, sit down, turn to each other, laugh, and go on like that. */
function act(t) { t += 17;   // they sit down just as one arrives
  two.forEach((P, i) => {
    const H = HOW[i], O = HOW[1 - i], sit0 = H.way[2][0] + .55, s = soft((t - sit0) / 1), [wx, wz] = flow(H.way, t), [nx, nz] = flow(H.way, t + .05), v = Math.hypot(nx - wx, nz - wz) / .05, go = clamp(v / .7);
    let far = 0; for (let k = H.way[0][0], p = flow(H.way, k); k < Math.min(t, 24.2); k += .1) { const n = flow(H.way, k + .1); far += Math.hypot(n[0] - p[0], n[1] - p[1]); p = n; }
    const walkYaw = Math.atan2(-(nx - wx), -(nz - wz)); H.last = v > .12 ? walkYaw : H.last ?? H.yaw; const back = soft((t - H.way[2][0] + .5) / .9), d = Math.atan2(Math.sin(H.yaw - H.last), Math.cos(H.yaw - H.last)), yaw = v > .12 && back <= 0 ? walkYaw : H.last + d * back;
    const g = L.ground(wx, 2.4, wz) ?? .8; H.g = H.g === undefined || Math.abs(t - (H.t ?? -9)) > .3 ? g : mix(H.g, g, .2); H.t = t;
    const c = (t + i * .0) % 15, laugh = soft((c - 11.6) / .5) * (1 - soft((c - 14.2) / .6)), talk = soft((t - 25.6) / .9) * (1 - .75 * soft((c - 4.4) / .7) * (1 - soft((c - 8.8) / .7)));
    P.pose([['walk', (1 - s) * go, far / .977], ['idle', (1 - s) * (1 - go), t], ['sit', s * (1 - laugh), t], ['sit_laugh', s * laugh, t]]);
    P.put(mix(wx, SEAT.x, s), mix(H.g, SEAT.y, s), mix(wz, H.z, s), yaw); if (s > 0) P.feet((i ? .24 : .17) * s, i ? .03 : .05, s);
    if (talk * s > 0) P.look(V(60.7, 1.47 - i * .06, O.z), talk * s, i ? .5 : .75); P.face(laugh > .4 ? 'laugh' : talk > .6 && s > .8 ? (i ? 'happy' : 'smile') : 'smile', t);
  });
  L.shade(two[0].root.position.clone().add(two[1].root.position).multiplyScalar(.5).add(V(0, .7, 0)), t < 22 ? 9 : 3.2);
}
const look = { yaw: 0, pitch: 0 }, dirTo = new THREE.Vector3(); let t = 0;
export function draw(now) {
  t = now; act(t); const [x, y, z, a, b, c, mm] = at(Math.min(t, END)); camera.position.set(x, y, z); camera.lookAt(a, b, c);
  if (t >= END) { dirTo.set(a - x, b - y, c - z); const yaw = Math.atan2(-dirTo.x, -dirTo.z), pitch = Math.atan2(dirTo.y, Math.hypot(dirTo.x, dirTo.z)); camera.rotation.set(clamp(pitch + look.pitch, -1.2, 1.2), yaw + look.yaw, 0, 'YXZ'); }
  const open = clamp(Math.abs(look.yaw) / .8 + Math.abs(look.pitch) / .6); L.setLens(mix(mm, 19, t >= END ? open : 0), mix(1.45, 1.75, soft((t - 7) / 3)));
  camera.near = Math.max(.12, Math.min(3, y * .04)); camera.updateProjectionMatrix(); camera.updateMatrixWorld(); L.sky.position.copy(camera.position); renderer.render(scene, camera);
}
export function size(r = Math.min(devicePixelRatio, 2)) { renderer.setPixelRatio(r); renderer.setSize(innerWidth, innerHeight, false); camera.aspect = innerWidth / innerHeight; }
size(); await L.open(); two = await pair(L.painted); two.forEach((p) => scene.add(p.root)); camera.rotation.order = 'YXZ';
window.film = { draw, look, at, END, path, L, HOW }; addEventListener('resize', () => { size(); draw(t); });
const el = renderer.domElement; let drag = null;
el.addEventListener('pointerdown', (e) => { drag = [e.clientX, e.clientY]; el.setPointerCapture(e.pointerId); }); el.addEventListener('pointerup', () => { drag = null; });
el.addEventListener('pointermove', (e) => { if (!drag || t < END) return; const s = camera.fov / innerHeight * Math.PI / 180; look.yaw += (e.clientX - drag[0]) * s; look.pitch = clamp(look.pitch + (e.clientY - drag[1]) * s, -1, 1); drag = [e.clientX, e.clientY]; });
if (q.has('t')) draw(+q.get('t'));
else if (q.has('plan')) { two.forEach((p) => { p.root.visible = false; }); camera.up.set(0, 0, -1); camera.position.set(-10, 300, 0); camera.lookAt(-10, 0, 0); camera.near = 1; camera.fov = +q.get('plan') || 40; camera.updateProjectionMatrix(); camera.updateMatrixWorld(); L.shade(V(0, -50, 0)); renderer.render(scene, camera); window.toPlan = (p) => { const v = V(...p).project(camera); return [(v.x + 1) / 2, (1 - v.y) / 2]; }; }
else { draw(0); let t0 = null, run = !q.has('wait'); const say = () => parent !== window && parent.postMessage({ t, end: END, world: 'campus' }, location.origin); addEventListener('message', (e) => { if (e.origin !== location.origin) return; if (e.data === 'play') { t = 0; look.yaw = look.pitch = 0; t0 = null; run = true; } if (e.data === 'pause') run = !run; });
  let last = performance.now(); (function go(n) { requestAnimationFrame(go); const dt = Math.min(.05, (n - last) / 1000); last = n; if (!run || document.hidden) return; draw(t + (dt > 0 ? dt : 0)); say(); })(last); }
window.ready = true;
