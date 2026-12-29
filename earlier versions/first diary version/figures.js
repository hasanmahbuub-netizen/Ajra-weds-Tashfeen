// The people in the worlds: ink stick figures cut out of the diary's paper. Nothing here knows about the page.
// A figure is 100 units tall, feet (or the seat) at 0 0, up is minus. draw(who, pose, t) gives the inside of an SVG group.
const INK = '#26273a', RED = '#a81f2d', PAPER = '#fbf6ea';
const n = (v) => v.toFixed(1), hash = (a, b) => { const s = Math.sin(a * 127.1 + b * 311.7) * 43758.5453; return s - Math.floor(s) - .5; };
const oval = (x, y, a, b = a) => `M${n(x - a)} ${n(y)}C${n(x - a)} ${n(y - b * 1.34)} ${n(x + a)} ${n(y - b * 1.34)} ${n(x + a)} ${n(y)}C${n(x + a)} ${n(y + b * 1.34)} ${n(x - a)} ${n(y + b * 1.34)} ${n(x - a)} ${n(y)}Z`;
/** One drawing three times: its shadow, the paper it was cut from, the ink. L: [path, colour, width, fill] */
export const cut = (L, rim = 7) => { const under = (c) => L.map(([d, , w, f]) => `<path d="${d}" stroke="${c}" stroke-width="${w + rim}" fill="${f && f !== 'none' ? c : 'none'}"/>`).join(''); return `<g transform="translate(1.6 2)" opacity=".3">${under('#180a04')}</g>${under(PAPER)}${L.map(([d, c, w, f]) => `<path d="${d}" stroke="${c}" stroke-width="${w}" fill="${f || 'none'}"/>`).join('')}`; };

export const PEOPLE = {
  ajra: { hair: 'long', dark: '#2a1a17', top: 'kurti', cloth: '#4f86c6', bow: 1, bindi: 1 },
  tashfeen: { hair: 'messy', dark: '#1d1a20', top: 'shirt', cloth: '#ffffff', glasses: 1, seven: 1 },
};
// everybody else in the class: hair, clothes and glasses taken in turn
const C = ['#d9a02c', '#4d8b6b', '#c25b49', '#7b6aa8', '#3f7f93', '#c97f9b', '#8a9a4a', '#b8633a'], T = ['short', 'long', 'curl', 'scarf', 'short', 'bun', 'cap', 'messy'];
export const friend = (i) => { const h = T[(i * 5 + 2) % 8]; return { hair: h, dark: ['#231a18', '#1d1b22', '#38241a'][i % 3], top: h === 'long' || h === 'bun' || h === 'scarf' ? 'kurti' : 'shirt', cloth: C[(i * 3) % 8], second: C[(i * 3 + 4) % 8], glasses: i % 3 === 1 }; };

export const POSE = { sit: 0, lean: 0, tilt: 0, look: 0, mouth: 0, blink: 0, lx: -15, ly: -42, rx: 15, ry: -42, step: 0, stride: 0, bob: 0 };
export function draw(who, pose, t = 0, held = {}) {
  const p = { ...POSE, ...pose }, L = [], k = Math.floor(t * 5), j = (i) => hash(i, k) * .9, add = (d, c = INK, w = 2.6, f) => L.push([d, c, w, f]);
  const down = p.sit ? 39 : 0, up = p.bob, S = p.lean * 6, hx = S * 1.5 + p.tilt * 3, hy = -85 + down - up, sh = -68 + down - up, hip = -41 + down - up;
  // legs
  if (p.sit) for (const s of [-1, 1]) { add(`M${s * 4.5} ${hip + 1}Q${s * 11} ${hip} ${s * 9.5} ${hip + 9}L${n(s * 9 + j(s + 3))} ${hip + 28}`, INK, 3); add(`M${s * 9} ${hip + 28}l${s * 5} 1`, INK, 3.6); }
  else for (const s of [-1, 1]) { const a = Math.sin(p.step + (s > 0 ? Math.PI : 0)) * p.stride, lift = Math.max(0, Math.cos(p.step + (s > 0 ? Math.PI : 0))) * p.stride * .35, x = s * 4.5 * (1 - Math.min(1, p.stride / 14)) + a; add(`M${s * 3} ${n(hip)}Q${n(s * 4 + a * .55 + 1)} ${n(hip / 2 - lift)} ${n(x)} ${n(-1.5 - lift)}`, INK, 3); add(`M${n(x)} ${n(-1.5 - lift)}l${p.stride > 1 ? 5 * (p.way || 1) : s * 5} 0`, INK, 3.6); }
  // hair that falls behind
  const long = who.hair === 'long'; if (long) add(`M${n(hx - 12)} ${n(hy - 4)}C${n(hx - 19)} ${n(hy + 14)} ${n(S - 16)} ${n(sh + 14)} ${n(S - 13 + j(1))} ${n(sh + 21)}L${n(S + 13 + j(2))} ${n(sh + 21)}C${n(S + 16)} ${n(sh + 14)} ${n(hx + 19)} ${n(hy + 14)} ${n(hx + 12)} ${n(hy - 4)}Z`, who.dark, 2.4, who.dark);
  if (who.hair === 'scarf') add(`M${n(hx - 13)} ${n(hy)}C${n(hx - 17)} ${n(hy + 14)} ${n(S - 13)} ${n(sh + 6)} ${n(S - 12)} ${n(sh + 9)}L${n(S + 12)} ${n(sh + 9)}C${n(S + 13)} ${n(sh + 6)} ${n(hx + 17)} ${n(hy + 14)} ${n(hx + 13)} ${n(hy)}Z`, who.second, 2.4, who.second);
  // clothes
  const hem = who.top === 'kurti' ? (p.sit ? hip + 9 : hip + 15) : hip + 2, wide = who.top === 'kurti' ? 13 : 10;
  add(`M${n(S - 8)} ${n(sh)}Q${n(S)} ${n(sh - 3)} ${n(S + 8)} ${n(sh)}L${n(wide + j(5))} ${n(hem)}Q0 ${n(hem + 2.5)} ${n(-wide + j(6))} ${n(hem)}Z`, INK, 2.4, who.cloth);
  if (who.bow) for (const q of [-.6, -.2, .2, .6]) add(`M${n(S + q * 8)} ${n(sh + 2)}L${n(q * 13)} ${n(hem - 1)}`, '#e9f1fa', 1.5);
  if (who.seven) add(`M${n(S * .6 - 4)} ${n(sh + 9)}L${n(S * .6 + 4)} ${n(sh + 9)}L${n(S * .6 - .5)} ${n(sh + 20)}`, INK, 2.6);
  // arms: from the shoulder to the hand, the elbow hangs a little
  for (const [s, x, y] of [[-1, p.lx, p.ly + down - up], [1, p.rx, p.ry + down - up]]) { const x0 = S + s * 8, y0 = sh + 3, mx = (x0 + x) / 2, my = (y0 + y) / 2, l = Math.hypot(x - x0, y - y0), b = Math.max(0, 30 - l) * .55; add(`M${n(x0)} ${n(y0)}Q${n(mx + s * b)} ${n(my + b * .6 + 2)} ${n(x + j(s + 9))} ${n(y + j(s + 12))}`, INK, 2.8); add(oval(x, y, 1.7), INK, 1.6, PAPER); }
  // head
  add(oval(hx, hy, 12.6, 12.4), INK, 2.5, '#fff9ee'); const f = p.look * 4.4, a = hy + 1.5;
  if (p.blink) for (const s of [-1, 1]) add(`M${n(hx + f + s * 4.8 - 1.8)} ${n(a)}q1.8 1.6 3.6 0`, INK, 1.8); else for (const s of [-1, 1]) add(oval(hx + f + s * 4.8, a, 1.15, 1.5), INK, 1.2, INK);
  if (who.glasses) { for (const s of [-1, 1]) add(oval(hx + f + s * 4.9, a, 4.1, 4), INK, 1.6); add(`M${n(hx + f - .9)} ${n(a - .6)}q.9 -.9 1.8 0`, INK, 1.6); }
  const m = a + 5.8; if (p.mouth > .5) add(`M${n(hx + f - 3.6)} ${n(m - .6)}Q${n(hx + f)} ${n(m + 1)} ${n(hx + f + 3.6)} ${n(m - .6)}Q${n(hx + f + 2.4)} ${n(m + 4.4)} ${n(hx + f)} ${n(m + 4.4)}Q${n(hx + f - 2.4)} ${n(m + 4.4)} ${n(hx + f - 3.6)} ${n(m - .6)}Z`, INK, 1.6, '#b83244'); else add(`M${n(hx + f - 3)} ${n(m)}q3 2.6 6 0`, INK, 1.8);
  if (who.bindi) add(oval(hx + f * 1.1, hy - 5, .9), RED, 1, RED);
  // hair in front
  const top = (d) => add(d, who.dark, 2.2, who.dark), X = (x) => n(hx + x), Y = (y) => n(hy + y);
  if (long) { top(`M${X(-13)} ${Y(3)}C${X(-16)} ${Y(-18)} ${X(14)} ${Y(-19)} ${X(13)} ${Y(3)}C${X(11)} ${Y(-5)} ${X(4)} ${Y(-9)} ${X(-1)} ${Y(-9.5)}C${X(-6)} ${Y(-8)} ${X(-11)} ${Y(-4)} ${X(-13)} ${Y(3)}Z`); }
  else if (who.hair === 'messy') top(`M${X(-13)} ${Y(0)}C${X(-16)} ${Y(-7)} ${X(-14)} ${Y(-10)} ${X(-16)} ${Y(-13)}L${X(-10)} ${Y(-13)}L${X(-10)} ${Y(-19)}L${X(-4)} ${Y(-15)}L${X(0)} ${Y(-21)}L${X(4)} ${Y(-15.5)}L${X(10)} ${Y(-19)}L${X(10.5)} ${Y(-13)}L${X(16)} ${Y(-12)}C${X(14)} ${Y(-8)} ${X(15)} ${Y(-5)} ${X(13)} ${Y(0)}C${X(11)} ${Y(-5)} ${X(9)} ${Y(-7)} ${X(6)} ${Y(-6)}L${X(2)} ${Y(-9)}L${X(-3)} ${Y(-5.5)}L${X(-6)} ${Y(-8)}C${X(-9)} ${Y(-6)} ${X(-12)} ${Y(-4)} ${X(-13)} ${Y(0)}Z`);
  else if (who.hair === 'curl') { top(`M${X(-13)} ${Y(0)}C${X(-15)} ${Y(-14)} ${X(15)} ${Y(-14)} ${X(13)} ${Y(0)}C${X(8)} ${Y(-8)} ${X(-8)} ${Y(-8)} ${X(-13)} ${Y(0)}Z`); for (let i = 0; i < 7; i++) { const q = Math.PI * (1.02 + i * .16); top(oval(hx + 13 * Math.cos(q), hy + 13 * Math.sin(q), 3.6)); } }
  else if (who.hair === 'scarf') add(`M${X(-13.5)} ${Y(5)}C${X(-17)} ${Y(-20)} ${X(17)} ${Y(-20)} ${X(13.5)} ${Y(5)}C${X(12)} ${Y(-9)} ${X(-12)} ${Y(-9)} ${X(-13.5)} ${Y(5)}Z`, who.second, 2.2, who.second);
  else { top(`M${X(-13)} ${Y(1)}C${X(-15)} ${Y(-18)} ${X(15)} ${Y(-18)} ${X(13)} ${Y(1)}C${X(11)} ${Y(-6)} ${X(5)} ${Y(-8)} ${X(-2)} ${Y(-6)}C${X(-7)} ${Y(-5)} ${X(-11)} ${Y(-5)} ${X(-13)} ${Y(1)}Z`); if (who.hair === 'bun') top(oval(hx, hy - 16, 5, 4.4)); if (who.hair === 'cap') { add(`M${X(-13)} ${Y(-3)}C${X(-14)} ${Y(-19)} ${X(14)} ${Y(-19)} ${X(13)} ${Y(-3)}Z`, who.second, 2.2, who.second); add(`M${X(6)} ${Y(-3)}L${X(20)} ${Y(-1)}`, who.second, 3.4); } }
  if (who.bow) { const bx = hx + 9, by = hy - 11; add(`M${n(bx)} ${n(by)}L${n(bx - 6)} ${n(by - 4.5)}L${n(bx - 6.5)} ${n(by + 3.5)}ZM${n(bx)} ${n(by)}L${n(bx + 6.5)} ${n(by - 4)}L${n(bx + 6)} ${n(by + 4)}Z`, RED, 1.8, '#d4303f'); add(oval(bx, by, 1.6), RED, 1.4, '#d4303f'); }
  const put = (I, x, y, z) => { for (const [d, c, w, q] of I) L.push([move(d, x, y, z), c, w * z, q]); };
  if (held.l) put(held.l, p.lx, p.ly + down - up, held.size || .8); if (held.r) put(held.r, p.rx, p.ry + down - up, held.size || .8);
  return cut(L);
}
/** Moves and scales a path that is written only with absolute M L C Q Z. */
const move = (d, x, y, z) => { let i = 0; return d.replace(/-?\d+(\.\d+)?/g, (v) => n(+v * z + (i++ % 2 ? y : x))); };

// ---- small things, about 24 across, absolute paths only
const star = (k, r, q) => Array.from({ length: k * 2 }, (_, i) => { const a = i / k * Math.PI - Math.PI / 2, s = i % 2 ? q : r; return `${i ? 'L' : 'M'}${n(s * Math.cos(a))} ${n(s * Math.sin(a))}`; }).join('') + 'Z';
export const THING = {
  cup: [['M-9 -4C-9 5 -6 10 -2 10L3 10C7 10 9 5 9 -4Z', INK, 2, '#c98a4b'], ['M9 -2C15 -3 15 6 7 6', INK, 2], ['M-3 -8C-6 -12 0 -13 -3 -17M3 -8C0 -12 6 -13 3 -17', INK, 1.5]],
  ball: [[oval(0, 0, 10), INK, 2, '#ffffff'], [star(5, 4.6, 3.8), INK, 1.4, INK], ['M0 -5L0 -10M5 -1L9 -4M3 4L6 8M-3 4L-6 8M-5 -1L-9 -4', INK, 1.6]],
  bow: [['M0 0L-11 -8L-12 7ZM0 0L11 -8L12 7Z', RED, 2, '#d4303f'], [oval(0, 0, 3), RED, 2, '#d4303f']],
  spider: [['M-5 -5L-10 -11M5 -5L10 -11M-6 -1L-13 -3M6 -1L13 -3M-6 3L-13 7M6 3L13 7M-4 6L-8 13M4 6L8 13', INK, 1.8], [oval(0, 0, 6, 7), INK, 2, RED], ['M-4 -2L-1 1L-4 2ZM4 -2L1 1L4 2Z', '#ffffff', 1, '#ffffff']],
  clock: [[oval(0, 0, 10), INK, 2, '#ffffff'], ['M0 -6L0 0L5 3', INK, 2]],
  note: [['M-5 7L-5 -8L7 -11L7 4', INK, 2.2], [oval(-8, 7, 3.4, 2.6), INK, 1.6, INK], [oval(4, 4, 3.4, 2.6), INK, 1.6, INK]],
  heart: [['M0 9C-16 -2 -9 -13 0 -5C9 -13 16 -2 0 9Z', RED, 2, '#d4303f']],
  camera: [['M-12 -7L-5 -7L-3 -11L4 -11L6 -7L12 -7L12 8L-12 8Z', INK, 2.2, '#4a4c63'], [oval(0, 0, 5.4), INK, 2, '#dfe9f2'], [oval(0, 0, 2), INK, 1.4, INK]],
  pot: [['M-5 -11L5 -11L4 -6C13 -3 12 10 5 11L-5 11C-12 10 -13 -3 -4 -6Z', INK, 2, '#c8623a'], ['M-9 0L9 0M-9 4L9 4', '#fbf6ea', 1.5]],
  fan: [[oval(0, -6, 10), INK, 2, '#e9b13c'], [star(6, 7, 3).replace(/-?\d+(\.\d+)?/g, ((i) => (v) => n(+v - (i++ % 2 ? 6 : 0)))(0)), RED, 1.5, '#d4303f'], ['M0 4L0 16', INK, 3]],
  horse: [['M-9 11L-8 0C-8 -4 -2 -4 2 -4L4 -13L7 -16L12 -10L8 -7L8 11L4 11L3 3L-4 3L-5 11Z', INK, 2, '#c8623a'], ['M4 -8L-1 -5M-10 0L-13 5', RED, 2]],
  bangles: [[oval(-3, 0, 8), RED, 2.4], [oval(1, 1, 8), '#d98410', 2.4], [oval(5, 2, 8), '#2f7f6b', 2.4]],
  plane: [['M-13 -3L14 -8L-3 8L-5 1Z', INK, 1.8, '#ffffff'], ['M14 -8L-5 1', INK, 1.6]],
};
