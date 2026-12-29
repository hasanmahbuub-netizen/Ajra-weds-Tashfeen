// node tests/look.mjs <WxH> <world>...: each world at the start and after 1, 2 presses -> shots/w_<world>_<size>_n.jpg   (diary: PAGE=0..12)
import { chromium } from 'playwright-core';
const [, , size, ...names] = process.argv, [width, height] = size.split('x').map(Number), wait = (t) => new Promise((r) => setTimeout(r, t));
const b = await chromium.launch({ executablePath: '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', headless: true, args: ['--use-angle=metal', '--enable-gpu', '--ignore-gpu-blocklist'] });
await Promise.all(names.map(async (n) => { const p = await b.newPage({ viewport: { width, height } }), log = []; p.on('console', (m) => ['error', 'warning'].includes(m.type()) && log.push(m.text().slice(0, 300))); p.on('pageerror', (e) => log.push('PAGE ' + e.message)); p.on('response', (r) => r.status() >= 400 && log.push(r.status() + ' ' + r.url()));
  await p.goto('http://localhost:4321/'); await p.waitForFunction(() => document.body.classList.contains('up')); await p.evaluate(async (n) => { const { openWorld } = await import('./worlds.js'); window.W = openWorld(n, { from: null, title: n }); await W.ready; }, n); await wait(900);
  for (let i = 0; i < 3; i++) { await p.screenshot({ path: `shots/w_${n}_${width}_${i}.jpg`, type: 'jpeg', quality: 80 }); if (i < 2) { await p.evaluate(() => W.press()); await wait(700); } } console.log(n, log.join(' | ') || 'no errors'); await p.close(); }));
await b.close();
