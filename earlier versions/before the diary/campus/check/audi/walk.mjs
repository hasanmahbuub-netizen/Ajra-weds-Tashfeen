// walks from the door to the seat with the wheel, lets the film run, goes on: node walk.mjs
import { createRequire } from 'node:module';
const { chromium } = createRequire(import.meta.dirname + '/../../site/')('playwright-core'), out = (process.env.OUT || '/tmp') + '/';
const b = await chromium.launch({ executablePath: '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', headless: true, args: ['--use-angle=metal', '--enable-gpu', '--ignore-gpu-blocklist'] });
const p = await b.newPage({ viewport: { width: +process.env.W || 1440, height: +process.env.H || 810 } }), log = []; p.on('pageerror', (e) => log.push('PAGE ' + e.message));
await p.goto(`http://localhost:${process.env.PORT || 4398}/#audi`); await p.waitForFunction(() => document.body.classList.contains('up'), null, { timeout: 25000 }); await p.waitForTimeout(1500);
const st = () => p.evaluate(() => { const q = S.PARTS.find((a) => a.id === 'audi'); return { point: +(S.s - q.first).toFixed(2), seat: q.stop - q.first, on: !!S.reel.on, low: +S.reel.low.toFixed(2), t: +(S.reel.v?.currentTime ?? 0).toFixed(1), playing: S.reel.v ? !S.reel.v.paused : null }; });
const shot = async (n) => { await p.screenshot({ path: out + (process.env.N || 'w') + '_' + n + '.png' }); console.log(n, JSON.stringify(await st())); };
const wheel = (ms) => p.evaluate((ms) => new Promise((ok) => { const e = document.querySelector('#eye'), t = performance.now(), i = setInterval(() => { e.dispatchEvent(new WheelEvent('wheel', { deltaY: 40, bubbles: true, cancelable: true })); if (performance.now() - t > ms) { clearInterval(i); ok(); } }, 60); }), ms);
await shot('door'); await wheel(2600); await shot('row'); await wheel(9000); await shot('pushing'); await p.waitForTimeout(6000); await shot('film'); await wheel(1800); await p.waitForTimeout(2500); await shot('leaving');
await p.evaluate(() => { const q = S.PARTS.find((a) => a.id === 'audi'); S.jump(q.first); }); await p.waitForTimeout(1500); await shot('again');
const c = await p.evaluate(() => { const v = S.reel.p.centre.clone().project(S.eye.cam); return [(v.x + 1) / 2 * innerWidth, (1 - v.y) / 2 * innerHeight]; }); await p.mouse.click(...c); await p.waitForTimeout(3500); await shot('pressed');
console.log(log.join('\n') || 'no errors'); await b.close();
