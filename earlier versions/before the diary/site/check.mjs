// node check.mjs <name> <WxH> <hash> "<script run in the page>" ...: a picture after each script
import { chromium } from 'playwright-core'; import { mkdirSync } from 'node:fs';
const [, , name, size, hash, ...steps] = process.argv, [width, height] = size.split('x').map(Number); mkdirSync('shots', { recursive: true });
const b = await chromium.launch({ executablePath: '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', headless: true, args: ['--use-angle=metal', '--enable-gpu', '--ignore-gpu-blocklist'] });
const p = await b.newPage({ viewport: { width, height }, deviceScaleFactor: 1 }); const log = []; p.on('console', (m) => ['error', 'warning'].includes(m.type()) && log.push(m.text().slice(0, 400))); p.on('pageerror', (e) => log.push('PAGE ' + e.message)); p.on('requestfailed', (r) => log.push('FAILED ' + r.url())); p.on('response', (r) => r.status() >= 400 && log.push(r.status() + ' ' + r.url()));
await p.goto(`http://localhost:4321/${process.env.Q || ''}#${hash}`); await p.waitForFunction(() => document.body.classList.contains('up'), null, { timeout: 25000 }).catch(() => log.push('never came up')); await p.waitForTimeout(1200);
let i = 0; for (const s of ['0', ...steps]) { const r = await p.evaluate(`(async()=>{ const wait=(t)=>new Promise(r=>setTimeout(r,t)); return (${s}); })()`).catch((e) => 'ERR ' + e.message.slice(0, 200)); if (r && s !== '0') console.log(i, JSON.stringify(r)); await p.screenshot({ path: `shots/${name}_${i++}.jpg`, quality: 80, type: 'jpeg' }); }
console.log(log.slice(0, 12).join('\n') || 'no errors'); await b.close();
