// node tests/opening.mjs <WxH>: the whole way, first screen -> video -> diary -> a page -> its world -> back -> the end, with pictures in shots/f_<width>_*.jpg
import { chromium } from 'playwright-core';
const [width, height] = process.argv[2].split('x').map(Number), wait = (t) => new Promise((r) => setTimeout(r, t)), log = []; let n = 0;
const b = await chromium.launch({ executablePath: '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', headless: true, args: ['--use-angle=metal', '--enable-gpu', '--ignore-gpu-blocklist'] }), p = await b.newPage({ viewport: { width, height }, hasTouch: width < 700 });
p.on('console', (m) => ['error', 'warning'].includes(m.type()) && log.push(m.text().slice(0, 300))); p.on('pageerror', (e) => log.push('PAGE ' + e.message)); p.on('response', (r) => r.status() >= 400 && log.push(r.status() + ' ' + r.url()));
const shot = async (k) => { await p.screenshot({ path: `shots/f_${width}_${String(n++).padStart(2, '0')}_${k}.jpg`, type: 'jpeg', quality: 80 }); };
await p.goto('http://localhost:4321/'); await p.waitForFunction(() => document.body.classList.contains('up')); await wait(500); await shot('first'); await p.click('#begin'); await wait(2500); await shot('film');
await p.waitForFunction(() => document.querySelector('#opening video').ended, null, { timeout: 20000 }); await wait(100); await shot('filmend'); await wait(600); await shot('zoom'); await wait(350); await shot('blend'); await wait(900); await shot('diary');
await p.keyboard.press('ArrowRight'); await wait(450); await shot('turn'); await wait(1600); await shot('page'); 
const r = await p.evaluate(() => { const d = site.diary(), k = d.painted?.() ?? null; return [d.page ?? d.i, k]; }); console.log(JSON.stringify(r)); await b.close(); console.log(log.join('\n') || 'no errors');
