// Takes the camera moves that index.html plays with the scroll: node frames.mjs [part ...]   (without a part: every finished place that has none yet)
// --foot: measures again only where the thread leaves the picture, and keeps the pictures.
// Writes frames/<part>/wide/000.jpg ..., frames/<part>/tall/000.jpg ..., and frames/<part>/move.json last, so a part counts only when it is whole.
import { chromium } from 'playwright-core'; import fs from 'node:fs'; import path from 'node:path';
const root = import.meta.dirname, src = fs.readFileSync(path.join(root, 'story.js'), 'utf8').replace(/location\.search/g, "''"), { PARTS } = await import('data:text/javascript,' + encodeURIComponent(src));
const whole = (p) => { try { const d = path.join(root, 'places', p.place), n = p.nodes === 'all' ? JSON.parse(fs.readFileSync(path.join(d, 'place.json'))).points.map((_, i) => i + 1) : p.nodes; return n.every((k) => ['depth.bin', ...['px', 'nx', 'py', 'ny', 'pz', 'nz'].map((f) => f + '.jpg')].every((f) => { const s = fs.statSync(path.join(d, `${String(k).padStart(2, '0')}_${f}`)); return s.size > 0 && Date.now() - s.mtimeMs > 20000; })); } catch { return false; } };
// which places the page may show, in the order of the story
const index = () => fs.writeFileSync(path.join(root, 'frames', 'list.json'), JSON.stringify(PARTS.map((p) => p.id).filter((id) => fs.existsSync(path.join(root, 'frames', id, 'move.json')))));
const asked = process.argv.slice(2).filter((a) => !a.startsWith('--')), test = process.argv.find((a) => a.startsWith('--test='))?.slice(7);
const list = PARTS.filter((p) => whole(p) && (asked.length ? asked.includes(p.id) : !fs.existsSync(path.join(root, 'frames', p.id, 'move.json')))); if (!list.length) { console.log('nothing to do'); process.exit(); }
const b = await chromium.launch({ executablePath: '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', headless: true, args: ['--use-angle=metal', '--enable-gpu', '--ignore-gpu-blocklist'] });
for (const part of list) {
  const move = {}, dir = path.join(root, 'frames', part.id), tmp = test ? test : dir;
  for (const [name, w, h] of [['wide', 1600, 900], ['tall', 810, 1440]]) {
    const p = await b.newPage({ viewport: { width: 400, height: 300 } }); p.on('pageerror', (e) => console.log(part.id, 'PAGE', e.message)); p.on('console', (m) => m.type() === 'error' && console.log(part.id, m.text().slice(0, 200)));
    await p.goto(`http://localhost:${process.env.PORT || 4321}/shoot.html?id=${part.id}&w=${w}&h=${h}`); await p.waitForFunction(() => window.ok, null, { timeout: 60000 });
    const n = await p.evaluate(() => window.count), quad = [], foot = []; fs.mkdirSync(path.join(tmp, name), { recursive: true });
    const only = process.argv.includes('--foot'), which = only ? [0, n - 1] : test ? [0, .2, .4, .6, .8, 1].map((x) => Math.round(x * (n - 1))) : Array.from({ length: n }, (_, i) => i);
    for (const i of which) { const r = await p.evaluate((i) => window.shot(i), i); if (!only) fs.writeFileSync(path.join(tmp, name, (test ? part.id + '_' : '') + String(i).padStart(3, '0') + '.jpg'), Buffer.from(r.jpg, 'base64')); quad.push(r.quad); foot.push(i % 4 && i !== n - 1 ? null : r.foot); }
    if (only) { const old = JSON.parse(fs.readFileSync(path.join(dir, 'move.json')))[name]; move[name] = { ...old, foot: [foot[0], foot.at(-1)] }; await p.close(); continue; }
    move[name] = { n, w, h, quad: quad[0] ? quad : undefined, foot: [foot[0], foot.at(-1)] }; await p.close();
  }
  if (!test) fs.writeFileSync(path.join(dir, 'move.json'), JSON.stringify(move)), index(); console.log(part.id, 'done', move.wide.n);
}
await b.close();
