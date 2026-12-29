// Writes the ink of every page as a clear picture (5 x 7 units, 280 px each); paper.py then soaks it into paper.
// node pages.mjs [0L 3R ...]        words and drawings live here; the photographs are placed in ../site/diary/book.js
import { createRequire } from 'node:module'; import { mkdirSync, readFileSync } from 'node:fs'; import path from 'node:path';
const here = import.meta.dirname, site = path.join(here, '../site'), { chromium } = createRequire(site + '/x.js')('playwright-core');
const out = here + '/ink'; mkdirSync(out, { recursive: true });
const U = 280, ink = '#26273a', red = '#a81f2d', gold = '#d98410', green = '#4f7a3a', blue = '#2f5f8a', pink = '#d6567c';
let seed = 1; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647, R = (a, b) => a + (b - a) * rnd(), f = (n) => n.toFixed(1);
// everything below is in page units; a drawing is stroked with a pen of w hundredths
const P = (d, c = ink, w = 2.2, fill = 'none', x = '') => `<path d="${d}" stroke="${c}" stroke-width="${w}" fill="${fill}" ${x}/>`;
const at = (x, y, s, r, g) => `<g transform="translate(${x * 100} ${y * 100}) rotate(${r}) scale(${s})">${g}</g>`;
const word = (x, y, size, t, c = ink, r = 0, a = 'start') => `<text x="${x * 100}" y="${y * 100}" font-size="${size * 100}" fill="${c}" stroke="none" text-anchor="${a}" transform="rotate(${r} ${x * 100} ${y * 100})">${t}</text>`;
const poly = (p, close) => { let d = `M${f(p[0][0])} ${f(p[0][1])}`; const n = p.length, g = (i) => close ? p[(i + n) % n] : p[Math.max(0, Math.min(n - 1, i))]; for (let i = 0; i < (close ? n : n - 1); i++) { const [a, b, c, e] = [g(i - 1), g(i), g(i + 1), g(i + 2)]; d += `C${f(b[0] + (c[0] - a[0]) / 6)} ${f(b[1] + (c[1] - a[1]) / 6)} ${f(c[0] - (e[0] - b[0]) / 6)} ${f(c[1] - (e[1] - b[1]) / 6)} ${f(c[0])} ${f(c[1])}`; } return d; };

// ---- drawings, each about 100 across, centred on 0 0
const marigold = (c = gold) => { let s = ''; for (const [r, n, k] of [[42, 15, 7], [31, 13, 6], [20, 10, 5], [10, 7, 4]]) { const p = []; const o = R(0, 1); for (let i = 0; i < n * 4; i++) { const a = o + i / (n * 4) * 6.283; p.push([(r + (i % 4 === 0 ? -k : i % 4 === 2 ? k * .6 : k * .35) + R(-1, 1)) * Math.cos(a), (r + (i % 4 === 0 ? -k : i % 4 === 2 ? k * .6 : k * .35) + R(-1, 1)) * Math.sin(a)]); } s += P(poly(p, 1), c, 2.2, r === 42 ? '#f3a52b38' : 'none'); } return s; };
const leaf = (L, w, c = green, fill = '#4f7a3a22') => P(`M0 0C${L * .3} ${-w} ${L * .75} ${-w * .8} ${L} 0C${L * .7} ${w * .75} ${L * .3} ${w * .9} 0 0`, c, 2.2, fill) + P(`M2 0C${L * .4} ${-w * .1} ${L * .7} ${w * .1} ${L * .9} 0`, c, 1.5);
const heartLeaf = (s = 1) => `<g transform="scale(${s})">` + P('M0 0C-6 -14 -30 -20 -34 2C-37 24 -14 38 2 58C12 36 36 22 32 0C28 -20 6 -14 0 0Z', green, 2.4, '#5b8f3c26') + P('M0 2C1 20 0 38 2 54M0 18C-8 14 -16 14 -22 18M1 28C8 22 16 20 22 21', green, 1.5) + '</g>';
const bow = (c = red) => P('M-9 -7C-30 -32 -58 -34 -62 -26C-68 -8 -66 16 -58 27C-48 32 -26 20 -9 8M9 -7C30 -32 58 -34 62 -26C68 -8 66 16 58 27C48 32 26 20 9 8', c, 3, '#c9273626') + P('M-13 0C-13 -16 13 -16 13 0C13 16 -13 16 -13 0Z', c, 3, '#c9273640') + P('M-52 -12C-42 -8 -34 -5 -24 -3M-50 12C-42 10 -34 7 -24 4M52 -12C42 -8 34 -5 24 -3M50 12C42 10 34 7 24 4', c, 1.8);
const web = (r, a0, a1, n, rings) => { let s = '', A = []; for (let i = 0; i <= n; i++) A.push((a0 + (a1 - a0) * i / n + (i && i < n ? R(-2.4, 2.4) : 0)) * Math.PI / 180); const len = A.map(() => r * R(.82, 1.06)); A.forEach((a, i) => s += P(`M0 0L${f(len[i] * Math.cos(a))} ${f(len[i] * Math.sin(a))}`, ink, 1.9)); for (let k = 1; k <= rings; k++) { let q = r * .93 * Math.pow(k / rings, 1.25), d = ''; A.forEach((a, i) => { const x = q * Math.cos(a), y = q * Math.sin(a); if (!i) d += `M${f(x)} ${f(y)}`; else { const m = (A[i - 1] + a) / 2, sag = q * .84; d += `Q${f(sag * Math.cos(m))} ${f(sag * Math.sin(m))} ${f(x)} ${f(y)}`; } }); s += P(d, ink, 1.6); } return s; };
const spider = P('M-7 0C-9 -12 9 -12 7 0C10 14 6 22 0 23C-6 22 -10 14 -7 0Z', ink, 2.2, ink) + P('M-6 -3C-16 -12 -20 -16 -20 -28M6 -3C16 -12 20 -16 20 -28M-8 3C-20 -2 -26 -2 -32 -10M8 3C20 -2 26 -2 32 -10M-8 8C-20 10 -25 14 -29 24M8 8C20 10 25 14 29 24M-6 14C-14 20 -16 28 -15 38M6 14C14 20 16 28 15 38', ink, 2.2);
const football = (() => { const c = (r, n, o) => Array.from({ length: n }, (_, i) => [r * Math.cos(o + i / n * 6.283), r * Math.sin(o + i / n * 6.283)]); let s = P('M46 -4C48 24 26 47 0 46C-26 47 -48 26 -46 0C-47 -26 -24 -47 1 -46C25 -47 45 -26 46 -6', ink, 2.6), p = c(15, 5, -1.571); s += P('M' + p.map((q) => q.map(f).join(' ')).join('L') + 'Z', ink, 2.2, '#26273acc'); p.forEach(([x, y], i) => { const a = -1.571 + i / 5 * 6.283, h = [30 * Math.cos(a), 30 * Math.sin(a)]; s += P(`M${f(x)} ${f(y)}L${f(h[0])} ${f(h[1])}`, ink, 2); const l = [45 * Math.cos(a - .3), 45 * Math.sin(a - .3)], r = [45 * Math.cos(a + .3), 45 * Math.sin(a + .3)], e = [38 * Math.cos(a - .36), 38 * Math.sin(a - .36)], g = [38 * Math.cos(a + .36), 38 * Math.sin(a + .36)]; s += P(`M${f(h[0])} ${f(h[1])}L${f(e[0])} ${f(e[1])}L${f(l[0])} ${f(l[1])}Q${f(47 * Math.cos(a))} ${f(47 * Math.sin(a))} ${f(r[0])} ${f(r[1])}L${f(g[0])} ${f(g[1])}Z`, ink, 1.8, '#26273acc'); const b = a + .628, e2 = [38 * Math.cos(b - .27), 38 * Math.sin(b - .27)], g2 = [38 * Math.cos(b + .27), 38 * Math.sin(b + .27)]; s += P(`M${f(e2[0])} ${f(e2[1])}L${f(g2[0])} ${f(g2[1])}`, ink, 1.8); }); return s; })();
const fan = (() => { let s = P('M-8 46C-54 30 -62 -22 -36 -44C-14 -60 14 -60 36 -44C62 -22 54 30 8 46Z', gold, 2.6, '#f3a52b1c') + P('M-6 38C-42 26 -48 -16 -28 -36C-10 -48 10 -48 28 -36C48 -16 42 26 6 38', red, 1.8) + P('M-4 40L-5 98M4 40L6 98M-5 98Q0 103 6 98', ink, 2.6) + P('M-7 52L7 56M-7 60L7 64', red, 2); for (let i = 0; i < 8; i++) { const a = i / 8 * 6.283; s += `<g transform="translate(0 -4) rotate(${a * 57.3}) translate(5 0)">${P('M0 0C5 -7 15 -7 20 0C15 7 5 7 0 0Z', red, 1.9, '#a81f2d22')}</g>`; } return s; })();
const cup = P('M-34 -14C-33 14 -24 34 -8 36L12 36C27 34 35 14 36 -14', ink, 2.6) + P('M-34 -14C-30 -23 32 -23 36 -14C32 -5 -30 -5 -34 -14Z', ink, 2.4, '#b9753f55') + P('M35 -6C54 -12 58 14 30 17', ink, 2.6) + P('M-52 40C-30 51 34 51 56 40C40 35 -36 35 -52 40', ink, 2.4) + P('M-12 -34C-20 -46 -4 -52 -12 -66M10 -34C2 -46 18 -52 10 -66', ink, 1.8);
const rose = (c) => P('M-2 -4C-8 -12 6 -16 9 -6C12 6 -8 11 -13 0C-17 -14 2 -25 15 -14C28 0 12 21 -5 18C-24 14 -26 -10 -14 -22M14 -14C28 -10 30 14 14 24C2 31 -14 28 -21 16', c, 2.4, c + '22') + P('M2 27C4 44 2 60 -4 78', green, 2.4) + `<g transform="translate(1 52) rotate(-32)">${leaf(26, 9)}</g>`;
const tie = P('M-9 -40L9 -40L6 -26L-6 -26Z', ink, 2.4, '#26273a33') + P('M-6 -26L-15 34L0 50L15 34L6 -26', ink, 2.4, '#26273a14') + [[-3, -10], [5, 4], [-6, 16], [6, 28], [-2, 36]].map(([x, y]) => P(`M${x} ${y}l2 2`, ink, 3)).join('');
const shades = P('M-60 -14H60V-6H52V4H46V12H18V4H12V-4H-10V4H-16V12H-44V4H-50V-6H-60Z', ink, 2, ink) + P('M-42 -6h6v6h-6zM-36 0h6v6h-6zM22 -6h6v6h-6zM28 0h6v6h-6z', '#fff', 0, '#fbf8f3');
const bulbs = (() => { const p = (t) => [500 * t, 26 + 62 * Math.sin(t * 9.4) ** 2]; let d = Array.from({ length: 41 }, (_, i) => p(i / 40)), s = P(poly(d), ink, 2); for (let i = 1; i < 14; i++) { const [x, y] = p(i / 14); s += `<g transform="translate(${f(x)} ${f(y)}) rotate(${f(R(-8, 8))})">${P('M-3 0L-3 7L3 7L3 0', ink, 2.2, ink)}${P('M-4 8C-13 16 -8 28 0 28C8 28 13 16 4 8Z', gold, 2.2, '#f6b32a4d')}</g>`; } return s; })();
const amp = P('M34 36C16 22 -18 -8 -17 -26C-15 -42 12 -42 12 -25C12 -8 -30 2 -31 22C-31 42 4 44 30 4', gold, 7);
const arrowDown = P('M0 -40C2 -10 -1 14 0 38M-18 18C-10 26 -5 32 0 40C6 31 12 25 20 19', red, 4.2);
const stroke = (w, c) => P(`M0 0C${w * .3} -5 ${w * .55} 4 ${w} -2`, c, 2.6);

// ---- the alpona: a border as it is painted on a floor, in red
const alpona = (() => {
  let s = ''; const x0 = 44, x1 = 440, y0 = 44, y1 = 656;
  const kolka = P('M0 0C-20 -6 -26 -30 -10 -42C6 -54 28 -44 27 -26C26 -13 12 -9 7 -18C5 -25 12 -30 17 -26', red, 2.6, '#a81f2d14') + P('M-3 -7C-14 -14 -15 -29 -5 -35C5 -41 17 -37 19 -31', red, 1.6);
  const corner = (() => { let c = ''; for (const [r, n, L, w, o] of [[14, 5, 26, 8, 9], [46, 6, 24, 7.5, 7.5]]) for (let i = 0; i < n; i++) c += `<g transform="rotate(${o + i * (90 - 2 * o) / (n - 1)}) translate(${r} 0)">${P(`M0 0C${L * .3} ${-w} ${L * .7} ${-w} ${L} 0C${L * .7} ${w} ${L * .3} ${w} 0 0Z`, red, 2.2, '#a81f2d1c')}</g>`; c += P('M12 0A12 12 0 0 1 0 12M43 0A43 43 0 0 1 0 43M75 0A75 75 0 0 1 0 75', red, 2.4) + P('M0 0', red, 2); for (let i = 0; i < 9; i++) { const a = (4 + i * 10.2) * Math.PI / 180; c += `<circle cx="${f(83 * Math.cos(a))}" cy="${f(83 * Math.sin(a))}" r="2.3" fill="${red}" stroke="none"/>`; } return c; })();
  for (const [x, y, r] of [[x0, y0, 0], [x1, y0, 90], [x1, y1, 180], [x0, y1, 270]]) s += `<g transform="translate(${x} ${y}) rotate(${r})">${corner}</g>`;
  const run = (len, n) => { let c = '', p = []; for (let i = 0; i <= n * 8; i++) p.push([len * i / (n * 8), 11 + 7 * Math.sin(i / 8 * 6.283)]); c += P(poly(p), red, 2.3); for (let i = 0; i < n * 2; i++) { const x = len * (i + .5) / (n * 2), up = i % 2 ? 1 : -1; c += `<g transform="translate(${f(x)} ${11 - up * 7 * -1}) rotate(${up > 0 ? -62 : 62})">${P('M0 0C6 -5 13 -5 18 0C13 5 6 5 0 0Z', red, 1.9, '#a81f2d26')}</g><circle cx="${f(x)}" cy="${11 + up * 14}" r="0" />`; } c += P(`M0 -6L${len} -6`, red, 2) + P(`M0 28L${len} 28`, red, 2); for (let i = 0; i < n * 3; i++) c += `<circle cx="${f(len * (i + .5) / (n * 3))}" cy="35" r="1.9" fill="${red}" stroke="none"/>`; return c; };
  const w = x1 - x0 - 190, h = y1 - y0 - 190;
  s += `<g transform="translate(${x0 + 95} ${y0})">${run(w, 5)}</g><g transform="translate(${x1 - 95} ${y1}) rotate(180)">${run(w, 5)}</g><g transform="translate(${x0} ${y1 - 95}) rotate(-90)">${run(h, 10)}</g><g transform="translate(${x1} ${y0 + 95}) rotate(90)">${run(h, 10)}</g>`;
  const mid = (cx, cy, k) => { let c = ''; for (const [r, n, L, q] of [[11, 8, 24, 8], [40, 16, 17, 6]]) for (let i = 0; i < n; i++) c += `<g transform="rotate(${i / n * 360 + (n > 8 ? 11 : 0)}) translate(${r} 0)">${P(`M0 0C${L * .3} ${-q} ${L * .7} ${-q} ${L} 0C${L * .7} ${q} ${L * .3} ${q} 0 0Z`, n > 8 ? red : gold, 2.1, n > 8 ? '#a81f2d1c' : '#f3a52b38')}</g>`; for (const r of [8, 37.5, 60]) c += `<circle r="${r}" stroke="${red}" stroke-width="2.3"/>`; for (let i = 0; i < 24; i++) c += `<circle cx="${f(67 * Math.cos(i / 24 * 6.283))}" cy="${f(67 * Math.sin(i / 24 * 6.283))}" r="2" fill="${red}" stroke="none"/>`; return `<g transform="translate(${cx} ${cy}) scale(${k})">${c}</g>`; };
  return s + mid(242, 478, .92) + `<g transform="translate(158 500) rotate(-24) scale(.72)">${kolka}</g><g transform="translate(326 500) scale(-.72 .72) rotate(-24)">${kolka}</g>`;
})();
const vine = (pts, n) => { let s = P(poly(pts), green, 2.6); for (let i = 1; i < pts.length; i++) { const [x, y] = pts[i]; s += `<g transform="translate(${x} ${y}) rotate(${i % 2 ? 55 : -60}) scale(${n || .55})">${heartLeaf()}</g>`; } return s; };

// the button every right-hand page has: a patch of red paint with the words left open in it
const button = (t, y = 5.98) => { const w = Math.max(1.75, t.length * .172 + .75), x0 = (2.62 - w / 2) * 100, x1 = (2.62 + w / 2) * 100, a = y * 100 - 31, z = y * 100 + 31; return P(`M${x0 + 14} ${a + 2}C${x0 + 60} ${a - 3} ${x1 - 60} ${a + 3} ${x1 - 13} ${a - 1}C${x1 + 5} ${a + 6} ${x1 + 5} ${z - 8} ${x1 - 11} ${z + 1}C${x1 - 70} ${z + 4} ${x0 + 70} ${z - 3} ${x0 + 12} ${z}C${x0 - 5} ${z - 9} ${x0 - 5} ${a + 9} ${x0 + 14} ${a + 2}Z`, red, 3, red) + word(2.62, y + .15, .46, t, '#fbf8f3', 0, 'middle'); };
// name, caption, button; the print of the world is stuck between them (book.js)
const right = (name, l1, l2, press, extra = '') => word(.72, 1.08, Math.min(.98, 9.9 / name.length), name, red, -1.5) + word(.76, 1.8, .43, l1, ink, -1) + word(.76, 2.22, .43, l2, ink, -1) + button(press) + extra;
const two = (x, y, a, b, c = ink, r = -4) => word(x, y, .5, a, c, r) + word(x, y + .48, .5, b, c, r);

const pages = {
  '0L': alpona + word(2.38, 2.06, 1.02, 'Ajra', red, -2, 'middle') + at(2.5, 2.78, .62, 0, amp) + word(2.42, 3.84, .93, 'Tashfeen', red, -2, 'middle'),
  '0R': button('turn the page', 6.42) + at(4.3, .55, .5, 10, marigold()) + at(.62, 6.38, .5, -14, marigold()) + at(4.55, 6.46, .4, 8, marigold('#d9780c')),
  '1L': vine([[20, 700], [40, 640], [28, 590], [46, 540], [30, 480]]) + word(1.05, 6.35, .56, 'a wall of leaves', green, -3),
  '1R': right('First morning', 'A quiet plaza,', 'and two people in it.', 'walk in'),
  '2L': two(.5, 4.7, 'two', 'thumbs', ink, 3) + word(.8, 3.12, .44, 'best behaviour', ink, -2),
  '2R': right('Classroom', 'The whole class is here.', 'Mind the paper plane.', 'take a seat'),
  '3L': two(3.62, 1.6, 'one', 'thumb') + two(.55, 4.75, 'two', 'roses', ink, 3) + at(.9, 5.75, .95, -10, rose(red)) + at(1.45, 5.85, .8, 12, rose(pink)),
  '3R': right('The gallery', 'Good steps for sitting,', 'better ones for talking.', 'listen in'),
  '4L': two(3.62, 1.4, 'leaning', 'in') + two(.42, 4.6, 'a spider', 'each', pink, 2) + at(.95, 5.75, .7, 12, spider),
  '4R': right('Tea', 'Small glasses,', 'long tables.', 'sit down', at(4.1, 1.5, .8, 4, cup)),
  '5L': two(3.68, 1.4, 'going', 'down') + at(4.1, 2.75, .7, 4, arrowDown) + two(.75, 4.8, 'masks', 'on', red, 3) + at(1.05, 6.0, .72, 12, spider),
  '5R': right('Mirrors', 'If there is a mirror,', 'there is a picture.', 'call the lift'),
  '6L': word(1.0, 6.3, .54, 'marigolds', gold, -3) + word(1.1, 6.72, .44, 'on her wrist', ink, -3) + at(3.75, 6.22, .74, 0, marigold()) + at(4.3, 6.55, .45, 0, marigold('#d9780c')) + `<g transform="translate(372 588) rotate(-68)">${leaf(40, 12)}</g>`,
  '6R': right('Falgun', 'Red leaves overhead.', 'Hold still, Ajra.', 'take her picture', at(4.35, .85, .55, 0, marigold())),
  '7L': two(3.65, 1.5, 'arms', 'folded') + at(1.05, 5.0, 1.02, -14, fan),
  '7R': right('Boishakh', 'One stall, all clay.', 'Only the two of them.', 'see the stall'),
  '8L': word(.95, 6.5, .56, 'deal with it', ink, -3) + at(4.02, 6.3, .55, -8, shades),
  '8R': right('Rain', 'One yellow umbrella.', 'It is enough for two.', 'wait it out'),
  '9L': two(3.62, 1.35, 'hold', 'still') + at(4.12, 2.75, .95, 9, tie) + two(.55, 5.0, 'no tie', 'here', ink, 3),
  '9R': right('Presentation', 'The slides are ready.', 'The tie, nearly.', 'next slide'),
  '10L': word(1.0, 6.35, .56, 'the whole corridor', ink, -3) + at(1.0, 6.56, 1, -3, stroke(300, gold)),
  '10R': right('Everybody', 'Somebody always blinks.', 'Try to count them.', 'come in, all of you'),
  '11L': at(0, .08, 1, 0, bulbs) + word(1.75, 6.62, .56, 'look up', gold, -2),
  '11R': right('Lights', 'The lamps do most', 'of the work.', 'switch them on'),
  '12L': word(.95, 6.4, .54, 'under the big sign', ink, -2) + at(1.0, 6.6, 1, -2, stroke(300, blue)),
  '12R': word(2.55, 2.15, 1.12, 'Ajra', red, -3, 'middle') + word(2.55, 2.9, .74, 'weds', gold, -3, 'middle') + word(2.55, 3.92, 1.12, 'Tashfeen', red, -3, 'middle') + at(1.65, 4.85, .75, -8, bow(red)) + at(3.45, 4.9, .7, 10, football) + button('close the diary', 6.05) + at(.75, .8, .62, 0, marigold()) + at(1.32, .6, .44, 0, marigold('#d9780c')) + at(4.3, .72, .56, 0, marigold()) + at(3.75, .55, .42, 0, marigold('#d9780c')),
};
const b = await chromium.launch({ executablePath: '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome' });
const p = await b.newPage({ viewport: { width: 5 * U, height: 7 * U } }), font = readFileSync(`${site}/node_modules/@fontsource/covered-by-your-grace/files/covered-by-your-grace-latin-400-normal.woff2`).toString('base64');
for (const k of process.argv.length > 2 ? process.argv.slice(2) : Object.keys(pages)) {
  // the filter gives every line the small shake and swelling of a real pen
  await p.setContent(`<style>@font-face{font-family:G;src:url(data:font/woff2;base64,${font})}body{margin:0;overflow:hidden}text{font-family:G}</style><svg width="${5 * U}" height="${7 * U}" viewBox="0 0 500 700" fill="none" stroke-linecap="round" stroke-linejoin="round"><filter id="h" x="0" y="0" width="100%" height="100%" filterUnits="userSpaceOnUse"><feTurbulence type="fractalNoise" baseFrequency=".022" numOctaves="3" seed="${k.charCodeAt(0) + k.charCodeAt(1)}"/><feDisplacementMap in="SourceGraphic" scale="4.2" xChannelSelector="R" yChannelSelector="G"/></filter><g filter="url(#h)">${pages[k]}</g></svg>`);
  await p.evaluate(() => document.fonts.load('40px G').then(() => document.fonts.ready)); await p.screenshot({ path: `${out}/${k}.png`, omitBackground: true });
}
await b.close();
