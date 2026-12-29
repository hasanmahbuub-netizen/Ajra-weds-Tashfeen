import * as THREE from 'three';
import { loadCampus, buildWorld, setMood, MOODS, U, V } from './world.js';
import { KEYS, PLATES, PANELS, LINES, MOODLINE, SKYLINE, MEMORIES, PACE, END } from './story.js';
import { painted, memories, drift, kites, strings, wipe, lanterns, dolls } from './air.js';
import { Sound } from './sound.js';

const $ = s => document.querySelector(s), root = document.documentElement, D2R = Math.PI / 180;
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), sm = (a, b, x) => { x = clamp((x - a) / (b - a)); return x * x * (3 - 2 * x); }, mix = (a, b, k) => a + (b - a) * k;
const small = Math.min(innerWidth, innerHeight) < 600, Q = new URLSearchParams(location.search);
const canvas = $('#c'), poster = $('#poster');

// on a tall screen the camera turns fully to each photograph in the bridge
if (innerWidth / innerHeight < .8) for (const q of PANELS) if (q.from > 38 && q.from < 45) { const k = KEYS.find(k => k[0] === q.t); if (k) { k[4] = q.c[0]; k[5] = 12.5; k[6] = q.c[2]; k[8] = .96; } }
// ---------- the path: monotone cubic through the keys, so the camera never overshoots a held view
const ang = ([, px, py, pz, lx, ly, lz]) => { const x = lx - px, y = ly - py, z = lz - pz, h = Math.hypot(x, z); return [Math.atan2(x, -z), Math.atan2(y, h)]; };
const T = KEYS.map(k => k[0]), CH = [0, 1, 2, 3, 4, 5].map(() => []);
KEYS.forEach((k, i) => {
  let [yaw, pitch] = ang(k); if (i) { const p = CH[3][i - 1]; while (yaw - p > Math.PI) yaw -= 2 * Math.PI; while (yaw - p < -Math.PI) yaw += 2 * Math.PI; }
  if (Math.hypot(k[4] - k[1], k[6] - k[3]) < 1.01) yaw = 0;
  [k[1], k[2], k[3], yaw, pitch, (k[7] ?? 1) * (innerWidth / innerHeight < .8 ? k[8] ?? 1 : 1)].forEach((v, c) => CH[c].push(v));
});
const SL = CH.map(y => {
  const n = T.length, d = [], m = Array(n).fill(0);
  for (let i = 0; i < n - 1; i++) d.push((y[i + 1] - y[i]) / (T[i + 1] - T[i]));
  for (let i = 1; i < n - 1; i++) if (d[i - 1] * d[i] > 0) { const a = T[i + 1] - T[i], b = T[i] - T[i - 1], w1 = 2 * a + b, w2 = a + 2 * b; m[i] = (w1 + w2) / (w1 / d[i - 1] + w2 / d[i]); }
  return m;
});
function at(t) {
  t = clamp(t, T[0], T.at(-1)); let i = 0; while (i < T.length - 2 && t > T[i + 1]) i++;
  const h = T[i + 1] - T[i], s = (t - T[i]) / h, a = s * s;
  return CH.map((y, c) => (1 + 2 * s) * (1 - s) ** 2 * y[i] + s * (1 - s) ** 2 * h * SL[c][i] + a * (3 - 2 * s) * y[i + 1] + a * (s - 1) * h * SL[c][i + 1]);
}
const LAST = END.last;
const vfov = () => { const a = innerWidth / innerHeight; return a < .8 ? 74 : Math.min(58, 2 * Math.atan(Math.tan(41 * D2R) / a) / D2R); };

// ---------- the words
const lines = LINES.map(l => { const e = document.createElement(l.h ? l.h : 'p'); e.className = 'line ' + (l.c || ''); e.innerHTML = l.s; $('#words').append(e); return { ...l, e, on: -1 }; });
function words(t) {
  for (const l of lines) { const o = sm(l.a, l.a + .35, t) * (l.b === null ? 1 : sm(l.b, l.b - .35, t)); if (Math.abs(o - l.on) > .002) { l.on = o; l.e.style.opacity = o; l.e.style.visibility = o < .01 ? 'hidden' : 'visible'; l.e.style.setProperty('--r', (1 - o) * (t < l.a + .4 ? 1 : -1)); } }
}
// ---------- the quiet version: the same pictures and words, standing still
function quiet() {
  root.classList.add('quiet'); const m = $('#still'); m.hidden = false; const size = small ? 'm' : 'l';
  const fig = (src, alt, cls) => { const f = document.createElement('figure'); f.className = cls; const i = new Image(); i.loading = 'lazy'; i.src = src; i.alt = alt; f.append(i); m.append(f); };
  const say = s => { const p = document.createElement('p'); p.innerHTML = s; m.append(p); };
  const ev = [...LINES.map(l => [l.a, 0, () => say(l.s)]), ...PLATES.filter(p => p.still).map(p => [p.a, 1, () => fig(`plates/${size}/${p.n}.jpg`, p.still, 'wide')]), ...PANELS.map(p => [p.t, 2, () => fig(`photos/${p.f}.jpg`, p.alt, 'pic')]), ...MEMORIES.map(p => [p.t, 2, () => fig(p.v ? `clips/${p.v}.jpg` : `photos/${p.f}.jpg`, p.alt, 'pic')]), [END.photo, 2, () => fig('photos/p22.jpg', END.alt, 'pic')], [END.card, 3, () => say('With love, Anik')]];
  ev.sort((a, b) => a[0] - b[0] || a[1] - b[1]).forEach(e => e[2]());
}
const still = matchMedia('(prefers-reduced-motion: reduce)').matches || Q.has('still');
let renderer;
if (!still) try { renderer = new THREE.WebGLRenderer({ canvas, antialias: !small, powerPreference: 'high-performance', preserveDrawingBuffer: Q.has('test') }); } catch { renderer = null; }
if (!renderer) quiet(); else run().catch(e => { console.error(e); quiet(); });

async function run() {
  renderer.outputColorSpace = THREE.LinearSRGBColorSpace; renderer.info.autoReset = true;
  const size = small ? 'm' : 'l', bar = $('#bar');
  root.classList.add('live');
  const cam = new THREE.PerspectiveCamera(50, 1, .15, 7000); cam.rotation.order = 'YXZ';
  let W = 0, H = 0, dpr = Math.min(devicePixelRatio || 1, small ? 2 : 1.75), fv = 50;
  // a picture of the first frame is on screen before anything else
  poster.src = `poster_${innerWidth < innerHeight * .8 ? 'tall' : 'wide'}.jpg`;

  // ---------- pictures
  const TL = new THREE.TextureLoader(), aniso = Math.min(8, renderer.capabilities.getMaxAnisotropy());
  const tex = async (u, mip) => { const t = await TL.loadAsync(u); t.colorSpace = THREE.NoColorSpace; t.generateMipmaps = mip; t.minFilter = mip ? THREE.LinearMipmapLinearFilter : THREE.LinearFilter; t.anisotropy = mip ? aniso : 1; return t; };
  const [k1, k2] = [.8, .2]; let pc = 0, pp = 0; const prog = () => { bar.style.transform = `scaleX(${pc * k1 + pp * k2})`; };
  const lamps = await (await fetch('lamps.json')).json();
  const gltfP = loadCampus('campus.json', 12.25e6, x => { pc = x; prog(); });
  for (const p of PLATES) p.cam = Object.assign(new THREE.PerspectiveCamera(p.f, p.a2 || 1, p.p[1] > 60 ? 20 : .25, p.p[1] > 60 ? 1500 : 700), {}), p.cam.position.set(...p.p), (p.p[1] > 400 && p.cam.up.set(0, 0, -1)), p.cam.lookAt(...p.l), p.cam.updateMatrixWorld(), p.cam.matrixWorldInverse.copy(p.cam.matrixWorld).invert();
  const need = i => { const p = PLATES[i]; if (p && !p.job) p.job = tex(`plates/${size}/${p.n}.jpg`, false).then(t => { renderer.initTexture(t); p.tex = t; }, () => { setTimeout(() => { p.job = null; }, 4000); }); return p?.job; };
  const first = [need(0), need(1), need(PLATES.length - 1)].map(j => j.then(() => { pp += 1 / 3; prog(); }));

  const gltf = await gltfP, world = buildWorld(renderer, gltf, lamps, small ? 1024 : 2048);
  // photographs hanging in the building
  const hang = new THREE.Group(), picks = [];
  for (const q of PANELS) {
    // painted straight onto the place it belongs to: a brush edge, no frame
    const n = V(...q.n).normalize(), o = painted(q.a, q.h);
    o.position.set(...q.c).addScaledVector(n, .06); o.lookAt(o.position.clone().add(n)); o.userData = q; q.mesh = o; hang.add(o); picks.push(o);
  }
  world.scene.add(hang);
  const wantPhoto = q => q.job ||= tex(`photos/${q.f}.jpg`, true).then(t => { renderer.initTexture(t); q.mesh.material.uniforms.t.value = t; q.lit = 0; }, () => { setTimeout(() => { q.job = null; }, 4000); });
  const glassP = PANELS[0]; U.uMC.value.set(...glassP.c); glassP.mesh.updateMatrixWorld(); U.uMR.value.setFromMatrixColumn(glassP.mesh.matrixWorld, 0).multiplyScalar(.5); U.uMU.value.setFromMatrixColumn(glassP.mesh.matrixWorld, 1).multiplyScalar(.5); first.push(wantPhoto(glassP));
  await Promise.all(first);

  // ---------- the painted skies
  const skies = {}, sky = n => skies[n] ||= { job: Promise.all([tex(`sky/l/${n}.jpg`, false), tex(`sky/flow_${n}.png`, false)]).then(([a, b]) => { a.wrapS = b.wrapS = THREE.RepeatWrapping; a.needsUpdate = b.needsUpdate = true; renderer.initTexture(a); skies[n].t = a; skies[n].f = b; }, () => { setTimeout(() => { delete skies[n]; }, 4000); }) };
  await sky('dawn').job;
  function paint(t) {
    let m = 0; while (m < SKYLINE.length - 2 && t > SKYLINE[m + 1][0]) m++;
    const a = sky(SKYLINE[m][1]), b = sky(SKYLINE[m + 1][1]), nx = SKYLINE[m + 2]; if (nx) sky(nx[1]);
    const A = a.t ? a : skies.dawn, B = b.t ? b : A; U.uS0.value = A.t; U.uF0.value = A.f; U.uS1.value = B.t; U.uF1.value = B.f;
    U.uSk.value = SKYLINE[m][1] === SKYLINE[m + 1][1] ? 0 : clamp((t - SKYLINE[m][0]) / (SKYLINE[m + 1][0] - SKYLINE[m][0]));
  }
  // ---------- everything in the air
  const tall = innerWidth < innerHeight * .8, sc = world.scene, mem = memories(sc, renderer, u => tex(u, true)), petals = drift(sc, small), kite = kites(sc), fairy = strings(sc), brush = wipe(sc), pair = dolls(sc, renderer, small);
  const lan = await lanterns(sc, { f: END.f, crop: tall ? END.tall : END.crop }, small ? 24000 : 56000, await tex(`photos/${END.f}.jpg`, true));
  picks.push(...mem.list.map(q => q.mesh), lan.photo);
  world.aimSun(V(-.67, .46, .54));

  // ---------- which two renders light the walls at this moment
  const slot = [null, null];
  function plates(t) {
    let i = 0; while (i < PLATES.length - 1 && t > PLATES[i].b) i++;            // the plate we are in, or heading for
    const inside = t >= PLATES[i].a || i === 0, a = inside ? i : i - 1, b = inside ? Math.min(i + 1, PLATES.length - 1) : i;
    const k = inside ? 0 : sm(PLATES[a].b, PLATES[b].a, t);
    for (const j of [a, b, b + 1, b + 2, a - 1]) need(j);
    PLATES.forEach((p, j) => { if (p.tex && (j < a - 2 || j > b + 3) && !(p.side && t < 6)) { p.tex.dispose(); p.tex = null; p.job = null; const s = slot.indexOf(j); if (s >= 0) { slot[s] = null; U['uT' + s].value = U.uPhoto.value; } } });
    const mate = PLATES[a].with && inside ? PLATES.findIndex(p => p.n === PLATES[a].with) : -1; if (mate >= 0) need(mate);
    const put = (s, j) => { if (slot[s] !== j && PLATES[j].tex) { slot[s] = j; world.aimPlate(s, PLATES[j]); } return slot[s] === j; };
    const other = s => (s ? 0 : 1);
    let sa = slot.indexOf(a), sb = slot.indexOf(b);
    if (sa < 0) { sa = sb >= 0 ? other(sb) : 0; if (!put(sa, a)) sa = -1; }
    if (a === b) sb = -1; else if (sb < 0) { sb = sa >= 0 ? other(sa) : 1; if (!put(sb, b)) sb = -1; }
    const w = [0, 0]; if (sa >= 0) w[sa] = sb >= 0 ? 1 - k : 1; if (sb >= 0) w[sb] = sa >= 0 ? k : 1;
    if (mate >= 0 && sa >= 0) { const o = other(sa); if (slot[o] === mate || put(o, mate)) w[o] = 1; }
    U.uW0.value = w[0]; U.uW1.value = w[1];
  }

  // ---------- size, pointer, scroll
  function resize() { W = innerWidth; H = innerHeight; renderer.setPixelRatio(dpr); renderer.setSize(W, H, false); fv = vfov(); cam.aspect = W / H; mem.fit(cam.aspect); const k = at(END.a); lan.fit(k, fv * k[5], cam.aspect, dpr, H); }
  addEventListener('resize', resize); resize();
  const track = $('#track'); track.style.height = `${(PACE.at(-1)[0] + 1) * 92}vh`;
  const LONG = PACE.at(-1)[0], goal = () => { const s = clamp(scrollY / Math.max(1, track.offsetHeight - innerHeight)) * LONG; let i = 0; while (i < PACE.length - 2 && s > PACE[i + 1][0]) i++; const [a, x] = PACE[i], [b, y] = PACE[i + 1]; return x + (y - x) * (s - a) / (b - a); };
  // turning the phone keeps the place in the story
  let part = 0, wide = innerWidth; const room = () => track.offsetHeight - innerHeight;
  addEventListener('scroll', () => { if (innerWidth === wide) part = scrollY / Math.max(1, room()); }, { passive: true });
  addEventListener('resize', () => { if (innerWidth !== wide) { wide = innerWidth; scrollTo(0, part * room()); } });
  canvas.addEventListener('webglcontextrestored', () => location.reload());
  const px = { x: 0, y: 0, tx: 0, ty: 0 };
  if (matchMedia('(hover:hover)').matches) addEventListener('pointermove', e => { px.tx = e.clientX / W * 2 - 1; px.ty = e.clientY / H * 2 - 1; });

  let t = goal(), last = performance.now(), slow = 0, frames = 0, playing = false, open = false;
  const end = $('#end'), shade = $('#shade');
  function draw(dt, now) {
    const k = at(t), s = 1 - .9 * sm(END.gather, END.a, t);
    px.x += (px.tx - px.x) * (1 - Math.exp(-dt * 2.5)); px.y += (px.ty - px.y) * (1 - Math.exp(-dt * 2.5));
    const sway = small ? .5 : 1, bx = (Math.sin(now * .00037) * .10 + px.x * .32) * s * sway, by = (Math.sin(now * .00052) * .05 - px.y * .16) * s * sway;
    cam.rotation.set(k[4], -k[3], 0); cam.position.set(k[0] + Math.cos(k[3]) * bx, k[1] + by, k[2] + Math.sin(k[3]) * bx);
    cam.rotation.y -= px.x * .012 * s; cam.fov = clamp(fv * k[5], 20, 86); cam.updateProjectionMatrix(); cam.updateMatrixWorld();
    U.uEye.value.copy(cam.position); U.uTime.value = now / 1000 % 1000; world.sky.position.copy(cam.position);
    let m = 0; while (m < MOODLINE.length - 2 && t > MOODLINE[m + 1][0]) m++;
    setMood(MOODS[MOODLINE[m][1]], MOODS[MOODLINE[m + 1][1]], sm(MOODLINE[m][0], MOODLINE[m + 1][0], t));
    plates(t); paint(t);
    if (glassP.lit !== undefined) { U.uMirror.value = glassP.mesh.material.uniforms.t.value; U.uMOn.value = glassP.lit * sm(2.4, 3.1, t) * sm(7.4, 6.6, t); U.uMCalm.value = sm(2.4, 4.2, t); }
    for (const q of PANELS) {
      if (!q.set) { q.set = 1; if (q.from > 38 && q.from < 45) { q.mesh.material.depthTest = false; q.mesh.renderOrder = 3; } } const near = t > q.t - 5 && t < q.t + 5; q.mesh.visible = t > q.from && t < q.to && q.lit > 0; if (near) wantPhoto(q); else if (q !== glassP && q.lit !== undefined && (t < q.t - 9 || t > q.t + 9)) { const u = q.mesh.material.uniforms.t; u.value?.dispose(); u.value = null; q.lit = undefined; q.job = null; }
      if (q.lit !== undefined) { q.lit = Math.min(1, q.lit + dt * 1.6 + .001); q.mesh.material.uniforms.r.value = q.lit * (q.up ? sm(4.4, 5.9, t) * sm(8.3, 7.5, t) : sm(q.t - 4.2, q.t - 2.6, t)); }
    }
    const lift = sm(15.4, 17.3, t) * (t < 27.95 ? 1 : 0); U.uLift.value = lift; world.campus.visible = world.land.visible = world.halo.visible = lift < .999;
    U.uSkyDim.value = 1 - .5 * sm(END.gather, END.a - 1, t) * sm(END.photo + .6, END.wave, t);
    mem.set(t, now, dt, cam); petals(t); kite(t); fairy(t, H * dpr, Math.tan(cam.fov * D2R / 2)); brush(t, cam.aspect); lan.set(t, now); pair.set(t, now, cam.aspect, k[4], at(49)[4], Math.tan(cam.fov * D2R / 2)); words(t);
    shade.style.opacity = t > 15 && t < 27.9 ? .55 : 1; end.classList.toggle('on', t > END.card);
    root.classList.toggle('begun', t > .25); root.classList.toggle('over', t > END.card); root.classList.toggle('day', t > 16.4 && t < 27.6); sound.set(t);
    renderer.render(world.scene, cam);
  }
  const sound = new Sound([-9, -8]);
  function tick(now) {
    const dt = Math.min(.1, (now - last) / 1000); last = now;
    if (playing) { const y = scrollY + dt * innerHeight * pace(t); scrollTo(0, y); if (y >= track.offsetHeight - innerHeight - 2) play(false); }
    const g = goal(); t += (g - t) * (1 - Math.exp(-dt * 3.6)); if (Math.abs(g - t) < 1e-4) t = g;
    if (!open) draw(dt, now);
    // keep it fluid: if frames come late for a while, draw fewer pixels
    if (dt > .03 && dt < .1) slow++; if (++frames === 60) { if (slow > 28 && dpr > .8) { dpr = Math.max(.75, dpr * .8); resize(); } frames = slow = 0; }
    requestAnimationFrame(tick);
  }
  const pace = t => { for (const h of END.linger) if (t > h[0] && t < h[1]) return .22; return .42; };
  function play(on) { playing = on; $('#play').setAttribute('aria-pressed', on); $('#play span').textContent = on ? 'Pause' : 'Play'; }
  $('#play').onclick = () => { if (!playing && t > LAST - .3) scrollTo(0, 0); play(!playing); };
  for (const e of ['wheel', 'touchstart', 'keydown']) addEventListener(e, ev => { if (playing && !ev.target.closest?.('button')) play(false); }, { passive: true });
  $('#sound').onclick = e => { const on = sound.toggle(); e.currentTarget.setAttribute('aria-pressed', on); e.currentTarget.querySelector('span').textContent = on ? 'Sound on' : 'Sound off'; };
  $('#again').onclick = () => { scrollTo({ top: 0, behavior: 'auto' }); };

  // tap a photograph to hold it
  const ray = new THREE.Raycaster(), view = $('#view');
  canvas.addEventListener('click', e => {
    ray.setFromCamera(new THREE.Vector2(e.clientX / W * 2 - 1, 1 - e.clientY / H * 2), cam);
    const h = ray.intersectObjects(picks.filter(p => p.visible), false)[0]; if (!h) return; const q = h.object.userData; if (h.distance > 60 && !q.far) return;
    if (q.v) return; view.querySelector('img').src = `photos/${q.f}.jpg`; view.querySelector('img').alt = q.alt; play(false); view.showModal(); open = true;
  });
  view.addEventListener('close', () => { open = false; last = performance.now(); }); view.onclick = () => view.close();

  if (Q.has('test')) { window.go = async x => { t = x; for (let i = 0; i < 3; i++) { plates(t); PANELS.forEach(q => t > q.t - 5 && t < q.t + 5 && wantPhoto(q)); if (t > 40 && t < 53) await pair.load(); MEMORIES.forEach(q => { if (t > q.t - 5 && t < q.t + 2) mem.load(q); q.seen = 1; }); paint(t); await Promise.all([...PLATES, ...PANELS, ...MEMORIES, ...Object.values(skies)].map(p => p.job)); } PANELS.forEach(q => { if (q.lit !== undefined) { q.lit = 1; } }); draw(0, 1000); }; window.R = renderer; window.P = PLATES; }
  draw(0, performance.now()); root.classList.add('ready'); $('#status').textContent = '';
  if (!Q.has('test')) requestAnimationFrame(n => { last = n; tick(n); });
}
