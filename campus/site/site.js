// The whole way: the painted opening -> the real diary -> into the picture of a page, and back -> the diary is closed.   #3 in the address opens page 3 at once.
import { diary, openDiary } from './diary.js'; import { Scene } from './scenes.js'; import { PRINTS } from './diary/book.js';
const $ = (s) => document.querySelector(s), calm = matchMedia('(prefers-reduced-motion: reduce)').matches, soft = 'cubic-bezier(.45,.05,.25,1)', wait = (ms) => new Promise((r) => setTimeout(r, ms));
// in the painted picture (1920 x 1080) the two open pages lie here; the picture moves until they lie exactly on the real ones
const PAGES = { x: 330, y: 109, w: 1262, h: 847 };
let music = null, world = null, section = 'desk', wanted = true; const label = $('#sound');
const sound = { scene(n) { section = n; music?.scene(n); }, fetch(n) { ahead = n; music?.fetch(n); }, touch(k) { music?.touch(k); } }; let ahead = '';
const says = (on) => { label.setAttribute('aria-pressed', on); label.textContent = on ? 'Sound on' : 'Sound off'; };
async function noise(on) { if (on && !music) { const { Sound } = await import('./sound.js'); music ??= new Sound(); music.scene(section); if (ahead) music.fetch(ahead); } if (music && music.on !== on) music.toggle(); says(on); }
label.onclick = (e) => { e.stopPropagation(); wanted = !music?.on; noise(wanted); };
// The music begins with the first touch, wherever it is; a browser lets nothing be heard before that.
const first = (e) => { if (e.target === label || !wanted) return; if (e.type === 'keydown' && /^(Tab|Shift|Meta|Control|Alt|Escape)$/.test(e.key)) return; removeEventListener('pointerup', first, true); removeEventListener('keydown', first, true); if (!music) noise(true); }; addEventListener('pointerup', first, true); addEventListener('keydown', first, true);

/** The painted picture fills the screen; from 0 to 1 it comes to lie over the real diary. aim: which part an upright phone sees. */
const cover = (look, aim = .5) => { const W = innerWidth, H = innerHeight, k = Math.max(W / 1920, H / 1080); look.dataset.k = k; look.style.width = 1920 * k + 'px'; look.style.height = 1080 * k + 'px'; const t = `translate(${(W - 1920 * k) * aim}px,${(H - 1080 * k) / 2}px)`; look.style.transform = t; return t; };
const onto = (look) => { const k = +look.dataset.k, [x, y, w, h] = diary().sheetRect(), one = innerWidth / innerHeight < .95, pw = one ? PAGES.w / 2 : PAGES.w, s = Math.max(w / (pw * k), h / (PAGES.h * k)); return `translate(${x + w / 2 - (PAGES.x + pw / 2) * k * s}px,${y + h / 2 - (PAGES.y + PAGES.h / 2) * k * s}px) scale(${s})`; };

const opening = $('#opening'), film = $('#opening video'), look = $('#opening .look'), ending = $('#ending'); let phase = 'desk';
const aimed = () => { const upright = innerWidth / innerHeight < 1.1; return !upright ? .5 : film.currentTime < 3.4 ? .7 : .5; };   // an upright screen looks at her first, then at the diary
const start = (page, quiet) => openDiary({ page, quiet, onpress: enter, ontouch: touched, onturn: (i, moved) => { history.replaceState(null, '', '#' + i); if (moved) sound.touch('page'); } });
let coming = null;   // the next scene is fetched while its page is being read
const fetchScene = (name, key) => { if (coming?.key === key && coming.phone === diary().phone) return coming; coming?.free(); coming = new Scene(name, key, diary(), { sound, onleave: () => leave() }); coming.ready.catch(() => {}); sound.fetch(name); return coming; };
async function enter(name, key) { if (world) return; if (name === 'end') return finish(); const s = world = fetchScene(name, key); coming = null; try { await s.ready; } catch (e) { console.error('This scene did not open:', e.message); world = null; seen.add(key); diary().spotsAt = ''; diary().place(); return; } history.pushState({ inside: 1 }, ''); s.start(); $('.leave').hidden = false; }
// One is inside until one goes back: by scrolling back, Escape, pinching out, the button here or the browser's own back button.
async function leave(browser) { const s = world; if (!s || s.leaving) return; $('.leave').hidden = true; seen.add(s.key); const back = !browser && history.state?.inside ? new Promise((r) => { addEventListener('popstate', r, { once: true }); setTimeout(r, 1500); history.back(); }) : 0; await Promise.all([s.leave(), back]); world = null; touchedAt = -1e9; since = performance.now(); diary().canvas.focus({ preventScroll: true }); }
addEventListener('popstate', () => leave(true)); $('.leave').onclick = () => leave();

// ---------------------------------------------- it leads by itself
// A page is read for a few seconds, then its drawing moves by itself, and one falls into the picture. Inside, one stays as long as one likes; after coming back the page turns. A hand on the page takes over; nine quiet seconds later it goes on.
const seen = new Set(), pause = $('#pause'); let since = performance.now(), touchedAt = -1e9, leads = !calm, spot = '', nudged = false;
function touched() { touchedAt = performance.now(); } const show = () => { pause.textContent = leads ? 'Pause' : 'Go on'; }; show();
pause.onclick = () => { leads = !leads; touchedAt = -1e9; since = performance.now() - 2500; show(); const v = world?.films || []; world && !leads ? v.forEach((x) => x.pause()) : 0; if (world) { world.held = !leads; if (leads && world.going) world.scene.v && world.play(world.scene.v); } };
setInterval(() => {
  const d = diary(), t = performance.now(); if (phase !== 'diary' || !d?.root.classList.contains('on') || world || d.lifted || d.hand || d.raf || document.hidden) { if (!world) since = Math.max(since, t - 400); return; }
  const { q, side } = d.turn(), i = Math.round(q), left = d.phone && side < .5, key = i + 'R', here = key + left; if (here !== spot) { spot = here; since = t; nudged = false; } const isScene = PRINTS[key]?.some((p) => String(p[0]).startsWith('w-'));
  if (isScene && d.tool && !left && !seen.has(key) && t - since > 700) { const T = d.tool.scene; T && fetchScene(T, key); } if (!leads || t - touchedAt < 9000) return; const r = t - since;
  if (left) { if (r > 3600) d.go(1); return; } if (seen.has(key)) { if (r > 1500) d.go(1); return; } const read = d.phone ? 2600 : 4200;
  if (r > read && !nudged) { nudged = true; d.tool?.nudge(); } if (r > read + 1500 && d.tool) { since = t + 4000; d.tool.play(); }
}, 200);

const begin = $('#begin').onclick = async () => { if (phase !== 'desk') return; phase = 'film'; const ready = start(0, true); $('#opening .words').classList.add('off'); opening.classList.add('playing');
  if (!calm) { film.addEventListener('playing', () => film.classList.add('on'), { once: true }); const done = new Promise((r) => { film.addEventListener('ended', r, { once: true }); film.addEventListener('error', r, { once: true }); setTimeout(() => opening.addEventListener('click', r, { once: true }), 400); setTimeout(r, 15000); }); film.ontimeupdate = () => { if (phase === 'film') cover(look, aimed()); }; film.play().catch(() => setTimeout(() => opening.click(), 500)); await done; }
  await ready; phase = 'diary'; film.pause(); const from = look.style.transform, to = onto(look); look.style.transform = to; look.classList.add('soft'); if (!calm) { opening.animate([{ opacity: 1 }, { opacity: 1, offset: .38 }, { opacity: 0 }], { duration: 1500, easing: 'linear', fill: 'forwards' }); await look.animate([{ transform: from }, { transform: to }], { duration: 1500, easing: soft }).finished; }
  opening.hidden = true; pause.hidden = false; since = performance.now(); diary()?.canvas.focus({ preventScroll: true }); };

async function finish() { const d = diary(); if (!d || phase === 'end') return; phase = 'end'; d.away = true; pause.hidden = true; d.unhand(); const L = $('#ending .look'), v = $('#ending video'), last = $('#ending .shut'), words = $('#ending .words'); ending.hidden = false; words.classList.add('off'); last.classList.remove('on'); v.classList.remove('on'); ending.classList.add('playing'); const to = cover(L), from = onto(L); v.currentTime = 0; sound.touch('page'); sound.scene('wedding');
  if (!calm) { ending.animate([{ opacity: 0 }, { opacity: 1 }], { duration: 650, fill: 'both' }); await L.animate([{ transform: from }, { transform: from, offset: .3 }, { transform: to }], { duration: 1500, easing: soft, fill: 'backwards' }).finished; v.addEventListener('playing', () => v.classList.add('on'), { once: true }); await v.play().then(() => new Promise((r) => { v.addEventListener('ended', r, { once: true }); setTimeout(r, 6000); }), () => {}); }
  last.classList.add('on'); ending.classList.remove('playing'); words.classList.remove('off'); $('#again').focus({ preventScroll: true }); }
$('#again').onclick = async () => { const d = diary(); sound.scene('desk'); d.jump(0); d.need(true); d.away = false; phase = 'diary'; seen.clear(); pause.hidden = false; spot = ''; d.wake(); if (!calm) await ending.animate([{ opacity: 1 }, { opacity: 0 }], { duration: 700, fill: 'both' }).finished; ending.hidden = true; ending.getAnimations().forEach((a) => a.cancel()); d.canvas.focus({ preventScroll: true }); };

cover(look, aimed()); addEventListener('resize', () => { if (phase === 'desk' || phase === 'film') cover(look, aimed()); if (phase === 'end') cover($('#ending .look')); });
const page = parseInt(location.hash.slice(1), 10); if (page > 0) { phase = 'diary'; opening.hidden = true; await start(page, true); pause.hidden = false; } else { $('#begin').focus({ preventScroll: true }); opening.addEventListener('click', () => phase === 'desk' && begin()); if (!calm) setTimeout(() => phase === 'desk' && begin(), 5200); }
window.site = { diary, get world() { return world; }, get leads() { return leads; }, set leads(v) { leads = v; show(); }, seen, leave, enter, finish, sound, music: () => music }; document.body.classList.add('up');
