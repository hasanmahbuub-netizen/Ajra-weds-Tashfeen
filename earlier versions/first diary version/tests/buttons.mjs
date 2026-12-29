// node tests/buttons.mjs <WxH> <from> <to>: presses the painted button of each page with a real click, presses once inside, goes back; the last page: closes the diary and opens it again
import { chromium } from 'playwright-core';
const [, , size, a, z] = process.argv, [width, height] = size.split('x').map(Number), wait = (t) => new Promise((r) => setTimeout(r, t)), log = [], phone = width < 700, fps = [];
const b = await chromium.launch({ executablePath: '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', headless: true, args: ['--use-angle=metal', '--enable-gpu', '--ignore-gpu-blocklist'] }), c = await b.newContext({ viewport: { width, height }, hasTouch: phone }), p = await c.newPage();
p.on('console', (m) => ['error', 'warning'].includes(m.type()) && log.push(m.text().slice(0, 300))); p.on('pageerror', (e) => log.push('PAGE ' + e.message)); p.on('response', (r) => r.status() >= 400 && log.push(r.status() + ' ' + r.url()));
await p.goto(`http://localhost:4321/#${a}`); await p.waitForFunction(() => document.body.classList.contains('up')); await wait(900);
const still = async () => { await wait(60); const t = Date.now(); await p.waitForFunction(() => { const d = site.diary(); return d.pos === d.goal; }, null, { timeout: 8000 }); await wait(120); took.push(Date.now() - t); }, took = [];
const names = [, 'morning', 'classroom', 'gallery', 'tea', 'lift', 'falgun', 'boishakh', 'rain', 'hall', 'everybody', 'lights'];
for (let i = +a; i <= +z; i++) { if (phone) { await p.keyboard.press('ArrowRight'); await still(); }
  const r = await p.evaluate(() => { const q = [...document.querySelectorAll('.spots .painted')].map((e) => { const r = e.getBoundingClientRect(); return [e.textContent || e.getAttribute('aria-label'), r.x + r.width / 2, r.y + r.height / 2, r.width, r.height]; }).filter((q) => q[1] > 0 && q[1] < innerWidth); return q; }); if (!r.length) { log.push(`page ${i}: no painted button`); continue; }
  const B = r[0]; await p.mouse.click(B[1], B[2]);
  if (i === 12) { await wait(1100); await p.screenshot({ path: `shots/g_${width}_end0.jpg`, type: 'jpeg' }); await wait(5200); await p.screenshot({ path: `shots/g_${width}_end1.jpg`, type: 'jpeg' }); await p.click('#again'); await wait(1300); await p.screenshot({ path: `shots/g_${width}_end2.jpg`, type: 'jpeg' }); console.log('end ->', await p.evaluate(() => location.hash)); break; }
  await wait(350); if (i === 7) await p.screenshot({ path: `shots/g_${width}_fly.jpg`, type: 'jpeg' }); await p.waitForSelector('#world.there', { timeout: 8000 }).catch(() => log.push(`page ${i}: the world did not open (${B[0]})`));
  const n = await p.evaluate(() => document.querySelector('#world')?.dataset.name); if (n !== names[i]) log.push(`page ${i}: ${n}`); if (await p.isVisible('#world .act')) { await p.click('#world .act'); await wait(300); }
  if (i % 2) await p.keyboard.press('Escape'); else await p.click('#world .leave'); await p.waitForSelector('#world', { state: 'detached', timeout: 5000 }).catch(() => log.push(`page ${i}: did not close`));
  const h = await p.evaluate(() => location.hash); if (h !== '#' + i) log.push(`page ${i}: the diary moved to ${h}`);
  await p.keyboard.press('ArrowRight'); await still(); console.log(i, B[0], Math.round(B[3]) + 'x' + Math.round(B[4])); }
console.log('turns, ms:', took.join(' ')); console.log(size, log.join('\n') || 'no errors'); await b.close();
