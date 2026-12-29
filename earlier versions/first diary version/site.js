// The whole way: the painted opening -> the real diary -> a page's world and back -> the diary is closed.   #3 in the address opens page 3 at once.
import { diary, openDiary } from './diary.js'; import { openWorld } from './worlds.js';
const $ = (s) => document.querySelector(s), calm = matchMedia('(prefers-reduced-motion: reduce)').matches, soft = 'cubic-bezier(.45,.05,.25,1)', wait = (ms) => new Promise((r) => setTimeout(r, ms));
// in the painted picture (1920 x 1080) the two open pages lie here; the picture moves until they lie exactly on the real ones
const PAGES = { x: 330, y: 109, w: 1262, h: 847 };
let music = null, world = null, air = 'room'; const label = $('#sound');
const sound = { place(a) { air = a; music?.place(a); }, touch(k) { music?.touch(k); } };
label.onclick = async () => { if (!music) { const { Sound } = await import('./sound.js'); music = new Sound([1e9, 1e9]); music.place(air); } const on = music.toggle(); label.setAttribute('aria-pressed', on); label.textContent = on ? 'Sound on' : 'Sound off'; };

/** The painted picture fills the screen; from 0 to 1 it comes to lie over the real diary. aim: which part an upright phone sees. */
const cover = (look, aim = .5) => { const W = innerWidth, H = innerHeight, k = Math.max(W / 1920, H / 1080); look.dataset.k = k; look.style.width = 1920 * k + 'px'; look.style.height = 1080 * k + 'px'; const t = `translate(${(W - 1920 * k) * aim}px,${(H - 1080 * k) / 2}px)`; look.style.transform = t; return t; };
const onto = (look) => { const k = +look.dataset.k, [x, y, w, h] = diary().sheetRect(), one = innerWidth / innerHeight < .95, pw = one ? PAGES.w / 2 : PAGES.w, s = Math.max(w / (pw * k), h / (PAGES.h * k)); return `translate(${x + w / 2 - (PAGES.x + pw / 2) * k * s}px,${y + h / 2 - (PAGES.y + PAGES.h / 2) * k * s}px) scale(${s})`; };

const opening = $('#opening'), film = $('#opening video'), look = $('#opening .look'), ending = $('#ending'); let phase = 'desk';
const aimed = () => { const upright = innerWidth / innerHeight < 1.1; return !upright ? .5 : film.currentTime < 3.4 ? .7 : .5; };   // an upright screen looks at her first, then at the diary
const start = (page, quiet) => openDiary({ page, quiet, onpress: enter, onturn: (i, moved) => { history.replaceState(null, '', '#' + i); if (moved) sound.touch('page'); } });
function enter(name, from, title) { if (world) return; if (name === 'end') return finish(); diary().away = true; world = openWorld(name, { from, title, sound, onclose: () => { world = null; const d = diary(); if (d) { d.away = false; d.canvas.focus({ preventScroll: true }); } } }); }

$('#begin').onclick = async () => { if (phase !== 'desk') return; phase = 'film'; const ready = start(0, true); $('#opening .words').classList.add('off'); opening.classList.add('playing');
  if (!calm) { film.addEventListener('playing', () => film.classList.add('on'), { once: true }); const done = new Promise((r) => { film.addEventListener('ended', r, { once: true }); film.addEventListener('error', r, { once: true }); setTimeout(() => opening.addEventListener('click', r, { once: true }), 400); setTimeout(r, 15000); }); film.ontimeupdate = () => { if (phase === 'film') cover(look, aimed()); }; film.play().catch(() => setTimeout(() => opening.click(), 500)); await done; }
  await ready; phase = 'diary'; film.pause(); const from = look.style.transform, to = onto(look); look.style.transform = to; look.classList.add('soft'); if (!calm) { opening.animate([{ opacity: 1 }, { opacity: 1, offset: .38 }, { opacity: 0 }], { duration: 1500, easing: 'linear', fill: 'forwards' }); await look.animate([{ transform: from }, { transform: to }], { duration: 1500, easing: soft }).finished; }
  opening.hidden = true; diary()?.canvas.focus({ preventScroll: true }); };

async function finish() { const d = diary(); if (!d || phase === 'end') return; phase = 'end'; d.away = true; const L = $('#ending .look'), v = $('#ending video'), last = $('#ending .shut'), words = $('#ending .words'); ending.hidden = false; words.classList.add('off'); last.classList.remove('on'); v.classList.remove('on'); ending.classList.add('playing'); const to = cover(L), from = onto(L); v.currentTime = 0; sound.touch('page');
  if (!calm) { ending.animate([{ opacity: 0 }, { opacity: 1 }], { duration: 650, fill: 'both' }); await L.animate([{ transform: from }, { transform: from, offset: .3 }, { transform: to }], { duration: 1500, easing: soft, fill: 'backwards' }).finished; v.addEventListener('playing', () => v.classList.add('on'), { once: true }); await v.play().then(() => new Promise((r) => { v.addEventListener('ended', r, { once: true }); setTimeout(r, 6000); }), () => {}); }
  last.classList.add('on'); ending.classList.remove('playing'); words.classList.remove('off'); $('#again').focus({ preventScroll: true }); }
$('#again').onclick = async () => { const d = diary(); d.jump(0); d.need(true); d.away = false; phase = 'diary'; d.wake(); if (!calm) await ending.animate([{ opacity: 1 }, { opacity: 0 }], { duration: 700, fill: 'both' }).finished; ending.hidden = true; ending.getAnimations().forEach((a) => a.cancel()); d.canvas.focus({ preventScroll: true }); };

cover(look, aimed()); addEventListener('resize', () => { if (phase === 'desk' || phase === 'film') cover(look, aimed()); if (phase === 'end') cover($('#ending .look')); });
const page = parseInt(location.hash.slice(1), 10); if (page > 0) { phase = 'diary'; opening.hidden = true; await start(page, true); } else $('#begin').focus({ preventScroll: true });
window.site = { diary, get world() { return world; }, enter, finish, sound }; document.body.classList.add('up');
