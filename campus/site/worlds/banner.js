// The tall roll-up banners along the walk, drawn here so the lettering stays sharp.
const SETS = [
  { n: 102, bg: '#b3202c', ink: '#fff4e2', a: 'Ajra', b: '& Tashfeen' }, { n: 1, bg: '#f2b632', ink: '#54190f', a: 'Two', b: 'from here' },
  { n: 0, bg: '#1f5a4c', ink: '#fbeecb', a: 'Tashfeen', b: '& Ajra' }, { n: 109, bg: '#17315c', ink: '#ffe9c9', a: 'Best', b: 'in class' },
  { n: 101, bg: '#d9577a', ink: '#fff3ea', a: 'Ajra', b: '& Tashfeen' }, { n: 104, bg: '#e8752b', ink: '#fff6e3', a: 'Open', b: 'every day' },
  { n: 9, bg: '#5a2350', ink: '#ffe3c2', a: 'Tashfeen', b: '& Ajra' }, { n: 3, bg: '#141c3a', ink: '#ffd98a', a: 'Late', b: 'classes' },
];
export async function banner(i, LIST) {
  const s = SETS[i % SETS.length], W = 620, H = 1620, c = new OffscreenCanvas(W, H), g = c.getContext('2d'); await document.fonts.load('80px "Young Serif"');
  const im = await createImageBitmap(await (await fetch(`../photos/${String(s.n).padStart(3, '0')}.jpg`)).blob());
  g.fillStyle = s.bg; g.fillRect(0, 0, W, H); const h = 1010, k = Math.max(W / im.width, h / im.height), x = (im.width - W / k) / 2, y = (im.height - h / k) * .35; g.drawImage(im, x, y, W / k, h / k, 0, 0, W, h);
  // a scalloped edge, like the cut paper strung over the plaza
  g.beginPath(); for (let q = 0; q <= 8; q++) g.arc(q * W / 8, h + 6, W / 16 + 2, 0, 7); g.fill();
  g.fillStyle = s.ink; g.textAlign = 'center'; let z = 150; do { g.font = `${--z}px "Young Serif"`; } while (Math.max(g.measureText(s.a).width, g.measureText(s.b).width) > W - 90); g.fillText(s.a, W / 2, h + 130 + z * .75); g.fillText(s.b, W / 2, h + 130 + z * 1.85);
  for (let q = 0; q < 9; q++) { g.beginPath(); g.arc(70 + q * 60, H - 92, q % 2 ? 7 : 13, 0, 7); g.fill(); }
  const f = new OffscreenCanvas(W, H), t = f.getContext('2d'); t.translate(0, H); t.scale(1, -1); t.drawImage(c, 0, 0);
  const { Texture } = await import('three'); const b = f.transferToImageBitmap(); return [new Texture(b), b];
}
