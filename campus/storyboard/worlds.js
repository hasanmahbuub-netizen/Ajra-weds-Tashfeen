// Where the camera goes and what the two of them do. Measures as in the Blender sets: metres, x right, y into the picture, z up. "to" is what one looks at.
// cam: [second, [how many standing points along, to x y z, height of the view in degrees]]; tall: the same for an upright phone.
import { soft, clamp, mix, flow } from './people.js';
const beat = (t, from, a, b, every) => { if (t < from) return 0; const c = (t - from) % every; return soft((c - a) / .5) * (1 - soft((c - b) / .6)); };   // comes and goes again and again
/** Both walk side by side along a way [[second, [x, y]], ...], then turn towards "face" and stay. */
function together(way, floor, face, wide = .33) { const end = way.at(-1)[0]; return (t, P, H) => {
  const [x, y] = flow(way, t), [u, v] = flow(way, t + .06), [m, n] = flow(way, t - .06), speed = Math.hypot(u - m, v - n) / .12, go = clamp(speed / .5); let far = 0; for (let k = way[0][0], p = flow(way, k); k < Math.min(t, end); k += .1) { const q = flow(way, k + .1); far += Math.hypot(q[0] - p[0], q[1] - p[1]); p = q; }
  if (speed > .08) H.dir = Math.atan2(-(u - m), v - n); H.dir ??= Math.atan2(-(way[1][1][0] - way[0][1][0]), way[1][1][1] - way[0][1][1]); const f = Math.atan2(-(face[0] - x), face[1] - y), d = Math.atan2(Math.sin(f - H.dir), Math.cos(f - H.dir)), yaw = H.dir + d * soft((t - end + .5) / 1.4);
  P.forEach((p, i) => { const s = i ? -wide : wide; p.put(x + Math.cos(yaw) * s, -(y + Math.sin(yaw) * s) * 1, 0, yaw); p.root.position.y = floor; p.root.position.z = -(y + Math.sin(yaw) * s); p.root.updateMatrixWorld(true); }); return { go, far, yaw, x, y, still: soft((t - end - .7) / .8) }; }; }
const at = (x, y, z) => ({ x, y: z, z: -y });
export const WORLDS = {
  classroom: { place: 'classroom', set: 'classroom', air: 'room', light: 'room', nodes: [7, 6, 5, 4, 3, 2], end: 9, slide: 229,
    cam: [[0.0, [0, -.75, -4, 1.3, 64]], [2.65, [1.3, -.2, -2.6, 1.2, 62]], [5.29, [3, .1, -.6, 1.0, 58]], [7.41, [4.4, .36, -.05, .98, 50]], [9.0, [5, .3, -.1, .98, 42]]], tall: [[0.0, [0, .42, -4, 1.2, 74]], [2.65, [1.3, .3, -2.6, 1.1, 74]], [5.29, [3, .3, -.6, .95, 74]], [7.41, [4.4, .36, -.05, .92, 66]], [9.0, [5, .3, -.1, .92, 56]]],
    act(t, P) { const [a, b] = P, c = t % 11, look = beat(t, 4, 2, 6.4, 11), laugh = beat(t, 4, 3.4, 6, 11);
      a.pose([['sit', 1 - laugh, t], ['sit_laugh', laugh, t]]); b.pose([['sit', 1, t + 2]]); a.put(0, .14, .02, Math.PI); b.put(.75, .14, .02, Math.PI); a.feet(-.02, .14); b.feet(-.02, .14);
      b.lean(0, .16); b.reach('R', at(.46 + .012 * Math.sin(t * 7) + .03 * Math.sin(t * .9), -.42 + .01 * Math.cos(t * 8.3), .8)); b.look(at(.46, -.5, .72), 1 - look * .8, .6); if (look) b.look(at(0, -.1, 1.2), look * .7, .7);
      a.lean(-.1 * look, .06); a.look(at(.6, -.35, .85 + .3 * laugh), Math.max(.35, look), .95); a.face(laugh > .4 ? 'laugh' : 'smile', t); b.face(laugh > .6 ? 'happy' : 'smile', t); } },
  canteen: { bare: true, place: 'canteen', set: 'canteen', air: 'canteen', light: 'room', nodes: [2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13], end: 9,
    cam: [[0.0, [0, -.2, 4, 1.35, 62]], [3.18, [4.2, -.5, 7, 1.2, 60]], [5.82, [8.6, -1.2, 7, 1.05, 56]], [7.68, [10.5, -1.28, 6.8, 1.02, 52]], [9.0, [11.15, -1.32, 6.72, 1.0, 47]]], tall: [[0.0, [0, -.9, 6, 1.5, 62]], [3.18, [4.2, -1.1, 7, 1.25, 60]], [5.82, [8.6, -1.25, 6.9, 1.05, 60]], [7.68, [10.4, -1.28, 6.75, .98, 66]], [9.0, [10.9, -1.28, 6.72, .95, 66]]], tea: [[-1.12, 6.5], [-1.2, 6.95]],
    act(t, P) { const [a, b] = P, laugh = beat(t, 5, 1.2, 4.4, 9), sip = beat(t, 5, 5.4, 7.4, 9); P.forEach((p, i) => { p.pose([['sit', 1 - laugh, t + i], ['sit_laugh', laugh, t]]); p.put(-1.28, .14, i ? -7.42 : -6.02, i ? Math.PI : 0); p.feet(.1, .14); const s = i ? -1 : 1; p.lean(0, .2);
        p.reach('L', at(-1.28 - s * .2, i ? 7.0 : 6.44, .84)); p.reach('R', at(-1.28 + s * .16, i ? 6.98 : 6.46, .84 + .0)); p.look(at(-1.28 + .25, i ? 6.1 : 7.3, i ? 1.22 : 1.3), 1, .5); p.face(laugh > .4 ? 'laugh' : i && sip > .4 ? 'happy' : 'smile', t); }); } },
  hall: { place: 'audi', set: 'audi', air: 'audi', light: 'none', show: true, nodes: [2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15], end: 10, dark: [3.5, 7],
    cam: [[0.0, [0, .6, -3, 2.0, 62]], [3.53, [5, 0, -4, 2.3, 58]], [6.47, [8.6, 0, -4.9, 2.4, 52]], [10.0, [10.6, 0, -4.95, 2.82, 42]]], tall: [[0.0, [0, .3, -3, 2.0, 72]], [3.53, [5, 0, -4, 2.3, 72]], [6.47, [8.4, 0, -4.9, 2.4, 72]], [10.0, [10.6, 0, -4.95, 2.45, 68]]] },
  gallery: { place: 'plaza_morning', set: 'morning', air: 'room', light: 'morning', nodes: [6, 5, 4, 3, 2, 1], end: 8,
    cam: [[0, [.95, 1.1, 3, 1.5, 70]], [2.6, [1.6, .8, 2.5, 1.2, 62]], [5.6, [3.7, .25, 1.2, .98, 50]], [8, [4.95, -.1, .8, 1.02, 40]]], tall: [[0, [.4, 0, 3, 1.5, 80]], [2.6, [1.5, -.1, 2.5, 1.15, 76]], [5.6, [3.6, -.3, 1.2, 1, 64]], [8, [4.95, -.4, .8, .98, 52]]],
    act(t, P) { const [a, b] = P, w = beat(t, 3, 1, 5, 11), laugh = beat(t, 3, 4.2, 7.6, 11), X = [-.72, -.12], Y = .8, Z = .33;
      P.forEach((p, i) => { p.pose([['sit', 1 - laugh, t + i], ['sit_laugh', laugh, t]]); p.put(X[i], Z, -Y, Math.PI + (i ? .16 : -.16)); p.feet(.06, .01); }); a.lean(-.2 * w - .04, .05); b.lean(.13 * w + .03, .04);
      a.reach('L', at(X[0] + .24, Y - .26, Z + 1.03), w * .8); a.look(at(X[1], Y - .11, Z + 1.22), Math.max(.55, w), 1); b.look(at(X[0], Y - .3, Z + 1.07), .5 + .4 * laugh, .7); a.face(laugh > .4 ? 'laugh' : 'smile', t); b.face(laugh > .3 ? 'laugh' : w > .5 ? 'wonder' : 'smile', t); } },
  falgun: { place: 'plaza_falgun', set: 'falgun', air: 'falgun', light: 'falgun', nodes: [1, 2, 3, 4, 5, 6, 7], end: 9, camera: true,
    cam: [[0.0, [0, -.1, -16, 1.9, 66]], [3.0, [1.7, 0, -16, 1.6, 62]], [6.3, [4.6, .0, -15, .75, 56]], [9.0, [6, .02, -15, .42, 50]]], tall: [[0.0, [0, 0, -16, 2.0, 76]], [3.0, [1.6, 0, -16, 1.6, 74]], [6.3, [3.8, 0, -15, .7, 74]], [9.0, [4.9, .0, -15, .45, 72]]],
    act(t, P, H, G) { const [a, b] = P, pose = beat(t, 1, 5.4, 9.6, 10), hi = beat(t, 1, 5.4, 7.6, 10), F = -.585, y = -14.7; a.pose([['wave', hi, t], ['laugh', pose * (1 - hi), t], ['idle', (1 - pose) * (1 - hi), t]]); b.pose([['idle', 1, t]]); a.put(1.08, F, -y, 0); b.put(-1.12, F, -y - .1, 0);
      a.root.rotation.y = 1.0 + .16 * Math.sin(t * .7); b.root.rotation.y = -1.36; a.root.updateMatrixWorld(true); b.root.updateMatrixWorld(true); const dip = .1 * pose; b.lean(0, .12 + dip);
      const e = at(-1.12 + .3, y + .06, F + 1.67 - dip * .4); a.look(e, 1, .8); b.look(at(1.1, y, F + 1.5), 1, .5); b.reach('R', at(-1.12 + .28, y - .1, F + 1.56 - dip * .4)); b.reach('L', at(-1.12 + .3, y + .17, F + 1.56 - dip * .4)); a.lean(-.08 * Math.sin(t * .8), 0);
      G.position.set(e.x + .06, e.y - .02, e.z); G.rotation.set(0, -Math.PI / 2, 0); G.userData.flash = clamp(1 - Math.abs(((t - 1) % 10) - 8.6) / .09); a.face(pose > .4 ? 'laugh' : 'smile', t); b.face('smile', t); } },
  boishakh: { place: 'plaza_boishakh', set: 'boishakh', air: 'boishakh', light: 'boishakh', nodes: [7, 8, 9, 10, 11, 12, 13, 14], end: 9, prints: true,
    cam: [[0, [0, 0, -20, 1.45, 64]], [2, [.5, -1.6, -20, 1.2, 58]], [4.4, [2.2, -5.9, -17.8, .95, 46]], [6.8, [4.9, -5.9, -20.4, .92, 38]], [9, [7, -5.9, -22.2, .92, 30]]],
    tall: [[0, [0, 0, -20, 1.6, 76]], [2, [.5, -1.6, -20, 1.2, 70]], [4.4, [2.2, -5.9, -17.8, .95, 60]], [6.8, [4.9, -5.9, -20.4, .92, 50]], [9, [7, -5.9, -22.2, .92, 40]]] },
  lights: { place: 'plaza_evening', set: 'evening', air: 'evening', light: 'evening', nodes: [14, 13, 12, 11, 10, 9, 8, 7, 6], end: 9,
    cam: [[0.0, [0, 0, -4, 2.0, 64]], [3.18, [2.6, 0, -4, 1.5, 60]], [6.35, [5.4, .05, -6, .75, 54]], [9.0, [6.8, .05, -7.6, .42, 47]]],
    walk: together([[0, [.1, -4.6]], [.4, [.1, -4.9]], [7.6, [0, -8.6]]], -.585, [0, -12], .29),
    act(t, P, H) { const [a, b] = P, w = this.walk(t, P, H), look = Math.max(w.still * (1 - .8 * beat(t, 9, 6, 9, 11)), 0), up = w.still * beat(t, 9, 6, 9, 11); P.forEach((p, i) => { p.pose([['walk_together', w.go, w.far / .977], ['idle', 1 - w.go, t + i]]); }); const hand = { x: w.x, y: -.585 + .78, z: -(w.y - .1) }; a.reach('L', hand, w.still); b.reach('R', hand, w.still); a.lean(-.05 * w.still); const h = (p) => ({ x: p.root.position.x, y: p.root.position.y + (p.name === 'ajra' ? 1.5 : 1.7), z: p.root.position.z }); const x = h(a), y = h(b);
      a.look(y, look, .85); b.look(x, look, .85); if (up) { a.look(at(.4, -12, 4), up, .5); b.look(at(-.4, -12, 4), up, .5); } a.face(look > .5 ? 'happy' : up > .5 ? 'wonder' : 'smile', t); b.face('smile', t); } },
};
