// node shot.mjs <name> <WxH> <query> <seconds...>: pictures at those seconds after the hall opens
import { createRequire } from 'node:module';
const { chromium } = createRequire(import.meta.dirname + '/../../site/')('playwright-core');
const [, , name, size, q, ...at] = process.argv, [width, height] = size.split('x').map(Number), out = (process.env.OUT || '/tmp') + '/';
const b = await chromium.launch({ executablePath: '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', headless: true, args: ['--use-angle=metal', '--enable-gpu', '--ignore-gpu-blocklist'] });
const p = await b.newPage({ viewport: { width, height } }), log = []; p.on('pageerror', (e) => log.push('PAGE ' + e.message)); p.on('console', (m) => ['error', 'warning'].includes(m.type()) && log.push(m.text().slice(0, 300)));
await p.goto(`http://localhost:${process.env.PORT || 4398}/${q}`); await p.waitForFunction(() => document.body.classList.contains('up'), null, { timeout: 25000 }).catch(() => log.push('never came up'));
const t0 = Date.now(); for (const s of at) { await p.waitForTimeout(Math.max(0, s * 1000 - (Date.now() - t0))); await p.screenshot({ path: `${out}${name}_${s}.png` }); console.log(s, JSON.stringify(await p.evaluate(() => ({ s: S.s, on: S.reel?.on, low: +S.reel?.low.toFixed(2), t: S.reel?.v?.currentTime, run: !!S.reel?.p?.running, two: !!S.two.two })))); }
console.log(log.slice(0, 8).join('\n') || 'no errors'); await b.close();
