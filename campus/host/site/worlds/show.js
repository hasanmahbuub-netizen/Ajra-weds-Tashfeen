// The photographs on the hall's screen as one moving film: drawn live from the pictures, runs round and round. No words.
const clamp = (x) => Math.min(1, Math.max(0, x)), ease = (x) => { x = clamp(x); return x < .5 ? 4 * x ** 3 : 1 - (-2 * x + 2) ** 3 / 2; };
const W = 1600, H = 900, IN = .7;
// [kind, pictures, seconds]
const PARTS = [['three', [0, 109, 101], 2.6], ['full', [106], 2.2], ['two', [13, 14], 2.4], ['strip', [104, 103, 9, 102, 105, 10, 1], 3.4], ['full', [4], 2.2], ['three', [6, 108, 7], 2.6], ['two', [12, 107], 2.4], ['strip', [343, 50, 260, 258, 268, 248, 3], 3.4]];
export async function show(LIST) {
  const pics = {}; await Promise.all([...new Set(PARTS.flatMap((p) => p[1]))].map(async (n) => { const b = await (await fetch(`../photos/${String(n).padStart(3, '0')}.jpg`)).blob(); pics[n] = await createImageBitmap(b, { resizeWidth: 1100, resizeQuality: 'high' }); }));
  const canvas = Object.assign(document.createElement('canvas'), { width: W, height: H }), c = canvas.getContext('2d'), all = PARTS.reduce((s, p) => s + p[2], 0);
  /** One picture filling a box; zoom grows, and it wanders a little. The faces stay in view. */
  const fill = (n, x, y, w, h, zoom, dx = 0, seat = .45) => { const b = pics[n], k = Math.max(w / b.width, h / b.height) * zoom, sw = w / k, sh = h / k, face = LIST[n]?.y ?? .4, sx = Math.min(b.width - sw, Math.max(0, (b.width - sw) * (.5 + dx))), sy = Math.min(b.height - sh, Math.max(0, b.height * face - sh * seat)); c.drawImage(b, sx, sy, sw, sh, x, y, w, h); };
  const draw = { full: ([n], u) => fill(n, 0, 0, W, H, 1.04 + .16 * u, (u - .5) * .5, .6),
    two: (N, u, t) => N.forEach((n, i) => { const e = ease((t + .45) / .9 - i * .2), w = W / 2 - 6; c.save(); c.beginPath(); c.rect(i * (w + 12), 0, w, H); c.clip(); fill(n, i * (w + 12), (1 - e) * H * (i ? -1 : 1), w, H, 1.16 - .1 * u, (i ? 1 : -1) * (u - .5) * .3); c.restore(); }),
    three: (N, u, t) => N.forEach((n, i) => { const e = ease((t + .45) / .9 - i * .16), w = (W - 24) / 3, x = i * (w + 12); c.save(); c.beginPath(); c.rect(x, 0, w, H); c.clip(); fill(n, x, (1 - e) * H * (i % 2 ? -1 : 1), w, H, 1.02 + .12 * u); c.restore(); }),
    strip: (N, u) => { const h = 740, w = 560, g = 26, len = N.length * (w + g), x0 = 120 - (len - W + 240) * (u * .9 + .05); N.forEach((n, i) => { const x = x0 + i * (w + g); if (x > -w && x < W) { c.fillStyle = '#f4f1ea'; c.fillRect(x - 12, 68, w + 24, h + 24); fill(n, x, 80, w, h, 1.02, .0); } }); } };
  const part = (i, t) => { const [k, N, s] = PARTS[i]; c.fillStyle = k === 'strip' ? '#201c22' : '#f4f1ea'; c.fillRect(0, 0, W, H); draw[k](N, clamp(t / (s + IN)), t); };
  return { canvas, draw(t) { t = ((t % all) + all) % all; let i = 0; while (t >= PARTS[i][2]) t -= PARTS[i++][2]; const e = ease(t / IN), last = (i - 1 + PARTS.length) % PARTS.length; c.setTransform(1, 0, 0, 1, 0, 0);
    if (e < 1) { c.save(); c.translate(-W * .25 * e, 0); part(last, PARTS[last][2] + t); c.restore(); c.save(); c.beginPath(); c.rect(W * (1 - e), 0, W * e + 2, H); c.clip(); c.translate(W * .25 * (1 - e), 0); part(i, t); c.restore(); } else part(i, t); } };
}
