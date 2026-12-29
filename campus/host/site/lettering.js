// The words in the worlds, written across the picture by hand with a nearly dry brush, as on an old film poster. They lead the way: what this is, what to look at, what to do next.
//   letters(c, list, t, { W, H, u, phone, fade })     c is measured in units (the screen is W wide), u = dots per unit
//   list: { at: second it starts, stay: seconds, x, y: its left top corner as parts of the screen, tilt, lines: [[text, size, colour, indent]], swash }     on a phone: tall: { x, y, ... }
const calm = matchMedia('(prefers-reduced-motion: reduce)').matches, clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v)), soft = (t) => { t = clamp(t); return t * t * (3 - 2 * t); };
export const CREAM = '#fff6e6', GOLD = '#ffc654', LEAF = '#bfe08c', ROSE = '#ffa690';
const dice = (s) => () => (s = (s * 16807) % 2147483647) / 2147483647;
let hair = null;
/** Long fine scratches, as the hairs of a dry brush leave them. */
function scratches() {
  if (hair) return hair; const k = hair = document.createElement('canvas'); k.width = 1024; k.height = 512; const c = k.getContext('2d'), r = dice(77); c.lineCap = 'round';
  for (let i = 0; i < 620; i++) { const x = r() * 1024, y = r() * 512, l = 40 + r() * 240, w = .5 + r() * r() * 3.4; c.strokeStyle = `rgba(0,0,0,${.25 + r() * .75})`; c.lineWidth = w; c.beginPath(); c.moveTo(x, y); c.quadraticCurveTo(x + l * .5, y + (r() - .5) * 7, x + l, y + (r() - .5) * 9); c.stroke(); }
  for (let i = 0; i < 1500; i++) { c.fillStyle = `rgba(0,0,0,${.3 + r() * .7})`; c.beginPath(); c.arc(r() * 1024, r() * 512, .4 + r() * r() * 2.2, 0, 7); c.fill(); } return k;
}
/** One line as it stands when it is written: its picture, and where each letter ends. */
function brush([text, size, colour = CREAM], u, seed, swash) {
  const s = size * u, r = dice(seed), pad = s * .5, m = document.createElement('canvas').getContext('2d'); m.font = `${s}px Hand`; const L = [...text].map((ch, i, a) => [ch, m.measureText(a.slice(0, i).join('')).width, 1 + (r() - .5) * .1, (r() - .5) * .07, (r() - .5) * .055]), w = m.measureText(text).width;
  const k = document.createElement('canvas'); k.width = Math.ceil(w + 2 * pad); k.height = Math.ceil(s * 1.9); const c = k.getContext('2d'), base = s * 1.12; c.font = m.font; c.fillStyle = c.strokeStyle = colour; c.lineJoin = 'round'; c.lineWidth = s * .018;
  for (const [ch, x, z, a, dy] of L) { c.save(); c.translate(pad + x, base + dy * s); c.rotate(a * .6); c.scale(z, z * 1.03); c.fillText(ch, 0, 0); c.strokeText(ch, 0, 0); c.restore(); }
  if (swash) { const y = base + s * .24, n = 44; c.beginPath(); for (let i = 0; i <= n; i++) { const q = i / n; c.lineTo(pad + w * (q * 1.02 - .01), y + Math.sin(q * 3.1) * -s * .05 - s * .035 * Math.sin(q * 3.14) ** .6 + (r() - .5) * s * .012); } for (let i = n; i >= 0; i--) { const q = i / n; c.lineTo(pad + w * (q * 1.02 - .01), y + Math.sin(q * 3.1) * -s * .05 + s * .04 * Math.sin(q * 3.14) ** .6 * (1 - q * .55) + (r() - .5) * s * .014); } c.fill(); }
  c.globalCompositeOperation = 'destination-out'; c.globalAlpha = .62; const f = clamp(s / 150, .35, 1.6), S = scratches(); c.save(); c.rotate(-.07); for (let x = -80; x < k.width + 200; x += 1024 * f) for (let y = -60; y < k.height + 200; y += 512 * f) c.drawImage(S, x - r() * 60, y - r() * 60, 1024 * f, 512 * f); c.restore();
  const o = document.createElement('canvas'); o.width = k.width; o.height = k.height; const d = o.getContext('2d'); d.shadowColor = 'rgba(28,10,2,.85)'; d.shadowBlur = s * .2; d.drawImage(k, 0, 0); d.shadowBlur = s * .05; d.shadowOffsetY = s * .02; d.drawImage(k, 0, 0); d.shadowColor = 'transparent'; d.drawImage(k, 0, 0);
  return { o, w: w / u, pad: pad / u, W: o.width / u, H: o.height / u, base: base / u, size };
}
const made = new Map();
export const ready = () => document.fonts.load('40px Hand');
export function letters(c, list, t, { W, H, u, phone, fade = 1 }) {
  list.forEach((I, n) => {
    const J = phone && I.tall ? { ...I, ...I.tall } : I, life = t - J.at; if (life < 0 || life > J.stay + 1) return; const big = phone ? .72 : 1, key = [n, u, phone, J.lines.map((l) => l[0]).join('/')].join();
    let B = made.get(key); if (!B) { if (made.size > 24) made.clear(); B = J.lines.map((l, i) => brush([l[0], l[1] * big, l[2]], u, 31 + n * 17 + i * 5, J.swash === i)); made.set(key, B); }
    const go = calm ? clamp(1 - (life - J.stay)) : 1 - soft((life - J.stay) / .9), all = Math.max(...B.map((b, i) => b.w + (J.lines[i][3] ?? 0) * big)); let x = J.x * W, y = J.y * H, k = 1; if (all > W * .9) k = W * .9 / all; x = Math.min(x, W * .96 - all * k);
    c.save(); c.globalAlpha = go * fade; c.translate(x + life * .012, y); c.rotate((J.tilt ?? -3.5) * Math.PI / 180); c.scale(k, k); let start = 0, top = 0;
    B.forEach((b, i) => { const speed = .22 + b.w * (phone ? .19 : .12), p = calm ? 1 : clamp((life - start) / speed), left = (J.lines[i][3] ?? 0) * big; start += speed * .82;
      if (p > 0) { c.save(); if (p < 1) { const e = -b.pad + (b.W) * p, h = b.H; c.beginPath(); c.moveTo(left - b.pad, top - .3); c.lineTo(left + e + h * .22, top - .3); for (let j = 0; j <= 6; j++) c.lineTo(left + e + h * (.22 - .3 * j / 6) + (j % 2 ? .05 : -.04) * b.size, top + h * j / 6); c.lineTo(left - b.pad, top + h + .3); c.closePath(); c.clip(); }
        c.drawImage(b.o, left - b.pad, top, b.W, b.H); c.restore(); }
      top += b.size * .86; }); c.restore();
  });
}
