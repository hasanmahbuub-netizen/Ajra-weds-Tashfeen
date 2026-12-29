import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import { MeshBVH, acceleratedRaycast } from 'three-mesh-bvh';

// Positions are in metres: x runs from the main entrance (-) to the auditorium (+), y is up, -z is north.
const V = (x, y, z) => new THREE.Vector3(x, y, z);
const ABOVE = [
  { name: 'Whole campus', from: V(-150, 122, 122), to: V(-4, 0, 0), lens: 29 },
  { name: 'Entrance from the air', from: V(-130, 40, -30), to: V(-84, 14, 2), lens: 17 },
  { name: 'Back of campus', from: V(165, 75, -85), to: V(40, 5, -5), lens: 30 },
  { name: 'Straight down', from: V(-5, 300, 1), to: V(-5, 0, 0), lens: 38 },
];
const WALK = [
  { name: 'Main entrance', at: V(-127, 1, 6), look: V(-88, 12, -1) },
  { name: 'Court garden', at: V(-48, 5, 8), look: V(-28, 5, -2) },
  { name: 'Plaza', at: V(36, 1, 3), look: V(56, 3, -14) },
  { name: 'Under the bridge', at: V(13, 1, 0), look: V(50, 5, -8) },
  { name: 'Tree passage', at: V(58, 1, -24), look: V(59, 3, -60) },
];
const TAGS = [
  ['Administration', V(-84, 36, 0)], ['NAC building', V(-5, 43, -25)], ['SAC building', V(-15, 43, 25)],
  ['Library', V(80, 35, 15)], ['Auditorium', V(84, 27, -45)],
];
const EYE = 1.65, STEP = 0.7, BODY = 0.4;
const $ = id => document.getElementById(id);
const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
const touch = matchMedia('(pointer: coarse)').matches;

const sunDir = V(-0.7410, 0.6409, 0.2003).normalize();
const SKY = `
vec3 skyColor(float h){
  vec3 a=vec3(.80,.86,.90),b=vec3(.42,.63,.86),c=vec3(.13,.32,.68);
  h=max(h,0.);
  return 1.15*(h<.14?mix(a,b,h/.14):mix(b,c,min((h-.14)/.41,1.)));
}`;
const GRADE = 'vec3 grade(vec3 c){return .18*pow(max(c,0.)*1.057/.18,vec3(CONTRAST));}';

let renderer;
try {
  renderer = new THREE.WebGLRenderer({ canvas: $('view'), antialias: true, powerPreference: 'high-performance' });
} catch (e) {
  $('msg').textContent = 'This browser can’t show 3D. Try the latest Chrome or Safari.';
  throw e;
}
renderer.toneMapping = THREE.AgXToneMapping;
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFShadowMap;
renderer.shadowMap.autoUpdate = false;
let ratio = Math.min(devicePixelRatio, 2);

const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(40, 1, 1, 6000);
// One sun with two shadow maps that are drawn once: a sharp one for the campus, a wide one for the city.
const SUN = new THREE.Color().setRGB(1, .9, .76);
function addSun(half, tall, dist, normalBias, bias) {
  const l = new THREE.DirectionalLight(SUN, 4.5);
  l.target.position.set(-5, 0, -14);
  l.position.copy(l.target.position).addScaledVector(sunDir, dist);
  Object.assign(l.shadow.camera, { left: -half, right: half, top: tall, bottom: -tall, near: 20, far: dist * 2 });
  l.shadow.mapSize.set(4096, 4096);
  l.shadow.bias = bias; l.shadow.normalBias = normalBias; l.shadow.radius = 1.5;
  l.castShadow = true;
  scene.add(l, l.target);
}
addSun(150, 130, 300, .06, -.0004);
addSun(460, 460, 700, 1.1, -.002);

const sky = new THREE.Mesh(new THREE.SphereGeometry(4000, 32, 24), new THREE.ShaderMaterial({
  side: THREE.BackSide, depthWrite: false, defines: { CONTRAST: '1.16' },
  vertexShader: 'varying vec3 d;void main(){d=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
  fragmentShader: `varying vec3 d;${SKY}${GRADE}void main(){gl_FragColor=vec4(grade(skyColor(normalize(d).y)),1.);
    #include <tonemapping_fragment>
    #include <colorspace_fragment>
  }`,
}));
sky.frustumCulled = false;
scene.add(sky);

// Colour and soft light are baked into the model's vertices; the sun and its shadows are live.
// COLOR_0 = square root of the paint colour, alpha 0 matte / 0.5 glass / 1 glowing.
// _IRR    = square root of (sky and bounced light / 4).
function campusMaterial({ opacity = 1 } = {}) {
  const m = new THREE.MeshLambertMaterial({ vertexColors: true, transparent: opacity < 1, opacity, side: THREE.DoubleSide, shadowSide: THREE.DoubleSide });
  m.defines = { CONTRAST: '1.16' };
  m.customProgramCacheKey = () => 'campus' + opacity;
  m.onBeforeCompile = s => {
    s.vertexShader = s.vertexShader
      .replace('#include <common>', '#include <common>\nattribute vec4 _irr;varying vec3 vIrr;')
      .replace('#include <begin_vertex>', '#include <begin_vertex>\nvIrr=_irr.rgb*_irr.rgb*4.;');
    s.fragmentShader = s.fragmentShader
      .replace('#include <common>', `#include <common>\nvarying vec3 vIrr;${SKY}${GRADE}`)
      .replace('#include <color_fragment>', 'diffuseColor.rgb=vColor.rgb*vColor.rgb;float kind=vColor.a;')
      .replace('#include <lights_fragment_maps>', `
        vec3 c0=vDirectionalShadowCoord[0].xyz;
        vec2 edge=abs(c0.xy-.5);
        DirectionalLightShadow sh=directionalLightShadows[0];
        float lit;
        if(max(edge.x,edge.y)<.495&&c0.z<1.)lit=getShadow(directionalShadowMap[0],sh.shadowMapSize,sh.shadowIntensity,sh.shadowBias,sh.shadowRadius,vDirectionalShadowCoord[0]);
        else{sh=directionalLightShadows[1];lit=getShadow(directionalShadowMap[1],sh.shadowMapSize,sh.shadowIntensity,sh.shadowBias,sh.shadowRadius,vDirectionalShadowCoord[1]);}
        reflectedLight.directDiffuse=diffuseColor.rgb*RECIPROCAL_PI*directionalLights[0].color*max(dot(normal,directionalLights[0].direction),0.)*lit;`)
      .replace('#include <opaque_fragment>', `
        outgoingLight+=diffuseColor.rgb*(vIrr+vec3(.025,.028,.034));
        if(kind>.75)outgoingLight=diffuseColor.rgb*2.;
        else if(kind>.25){
          vec3 v=normalize(vViewPosition),r=transpose(mat3(viewMatrix))*reflect(-v,normal);
          float f=.04+.96*pow(1.-clamp(dot(v,normal),0.,1.),5.);
          float open=clamp(dot(vIrr,vec3(1.))*4.,0.,1.);
          outgoingLight+=f*(r.y>0.?skyColor(r.y):vec3(.3,.27,.24))*open;
        }
        float far=max(length(vViewPosition)-300.,0.);
        outgoingLight=mix(outgoingLight,skyColor(0.),1.-exp(-far*far/1.1e6));
        outgoingLight=grade(outgoingLight);
        #include <opaque_fragment>`);
  };
  return m;
}
const solid = campusMaterial();
const mats = { campus: solid, city: solid, glass: campusMaterial({ opacity: .5 }) };

const orbit = new OrbitControls(camera, renderer.domElement);
Object.assign(orbit, { enableDamping: true, dampingFactor: .08, maxPolarAngle: 1.5, minDistance: 25, maxDistance: 420, screenSpacePanning: false, zoomToCursor: true, enabled: false });
orbit.addEventListener('change', () => {
  orbit.target.set(THREE.MathUtils.clamp(orbit.target.x, -200, 200), THREE.MathUtils.clamp(orbit.target.y, -4, 40), THREE.MathUtils.clamp(orbit.target.z, -200, 200));
});

// ---------- View state ----------
let mode = 'above', ready = false, dirty = true, lens = 29, flight = null, tour = null, tourT = 0;
let yaw = 0, pitch = 0, fall = 0;
const feet = V(0, 0, 0), keys = new Set(), stick = { x: 0, y: 0 };
const solids = [], ray = new THREE.Raycaster();
ray.firstHitOnly = true;

function setLens(mm) {
  lens = mm;
  const a = camera.aspect, h = 36 / mm / 2, wide = 16 / 9;
  // Same framing as a 16:9 picture that covers the screen, opened up a little on tall phones.
  let half = a > wide ? h / a : h / wide * (a < 1 ? 1.45 : 1);
  camera.fov = Math.min(2 * Math.atan(half) * 180 / Math.PI, 84);
}
function resize() {
  const w = innerWidth, h = innerHeight;
  renderer.setPixelRatio(ratio);
  renderer.setSize(w, h, false);
  camera.aspect = w / h;
  setLens(lens);
  dirty = true;
}
let hintTimer;
function hint(t) {
  $('hint').textContent = t; $('hint').hidden = !t;
  clearTimeout(hintTimer); hintTimer = setTimeout(() => { $('hint').hidden = true; }, 9000);
}
function press(id) { for (const b of $('modes').children) b.setAttribute('aria-pressed', b.id === id); }

function setMode(m) {
  mode = m;
  orbit.enabled = m === 'above' && !flight;
  $('tags').hidden = m !== 'above';
  $('stick').hidden = !(m === 'walk' && touch);
  $('m-tour').textContent = m === 'tour' ? 'Stop tour' : 'Play tour';
  press('m-' + m);
  keys.clear();
  hint(m === 'above' ? (touch ? 'Drag to turn, pinch to zoom, two fingers to move' : 'Drag to turn, scroll to zoom, right-drag to move')
    : m === 'walk' ? (touch ? 'Drag to look, use the circle to walk' : 'Drag to look, W A S D or arrow keys to walk, Shift to run') : '');
  dirty = true;
}
function mark(name) {
  for (const b of $('places').children) {
    const on = b.textContent === name;
    b.setAttribute('aria-pressed', on);
    if (on) $('places').scrollTo({ left: b.offsetLeft - ($('places').clientWidth - b.offsetWidth) / 2, behavior: calm ? 'auto' : 'smooth' });
  }
}

const look = (from, to) => new THREE.Quaternion().setFromRotationMatrix(new THREE.Matrix4().lookAt(from, to, V(0, 1, 0)));
function fly(pos, quat, mm, done) {
  if (calm) { camera.position.copy(pos); camera.quaternion.copy(quat); setLens(mm); dirty = true; done(); return; }
  flight = { p0: camera.position.clone(), q0: camera.quaternion.clone(), l0: lens, pos, quat, mm, done, t: 0, lift: Math.min(camera.position.distanceTo(pos) * .25, 45) };
  orbit.enabled = false;
}
function goAbove(p) {
  setMode('above');
  mark(p.name);
  // Stand further back on tall screens so the campus still fits.
  const from = p.from.clone().sub(p.to).multiplyScalar(camera.aspect < 1 ? 1.25 : 1).add(p.to);
  fly(from, look(from, p.to), p.lens, () => { orbit.target.copy(p.to); orbit.enabled = true; orbit.update(); });
}
function goWalk(p) {
  setMode('walk');
  mark(p.name);
  const g = ground(p.at.x, p.at.y + 1.2, p.at.z);
  feet.set(p.at.x, g ?? p.at.y, p.at.z);
  fall = 0;
  const eye = feet.clone(); eye.y += EYE;
  const q = look(eye, p.look), e = new THREE.Euler().setFromQuaternion(q, 'YXZ');
  yaw = e.y; pitch = e.x;
  fly(eye, q, 19, () => {});
}

// ---------- Walking ----------
function cast(o, d, far) { ray.set(o, d); ray.near = 0; ray.far = far; return ray.intersectObjects(solids, false)[0]; }
const DOWN = V(0, -1, 0);
function ground(x, y, z, far = 60) { const h = cast(V(x, y, z), DOWN, far); return h ? h.point.y : null; }
function blocked(d, dist) {
  for (const h of [STEP + .12, 1.45]) {
    const hit = cast(V(feet.x, feet.y + h, feet.z), d, dist + BODY);
    if (hit) return hit.face.normal.clone().transformDirection(hit.object.matrixWorld);
  }
}
function walk(dt) {
  const k = (...c) => c.some(x => keys.has(x)) ? 1 : 0;
  let f = k('KeyW', 'ArrowUp') - k('KeyS', 'ArrowDown') - stick.y, s = k('KeyD') - k('KeyA') + stick.x;
  const turn = k('ArrowLeft') - k('ArrowRight');
  if (turn) { yaw += turn * dt * 1.6; dirty = true; }
  const len = Math.hypot(f, s);
  if (len > .05) {
    const v = (k('ShiftLeft', 'ShiftRight') ? 9 : 4.2) * Math.min(len, 1) * dt;
    const d = V(s, 0, -f).normalize().applyAxisAngle(V(0, 1, 0), yaw);
    let n = blocked(d, v);
    if (n) {   // slide along the wall
      n.y = 0; n.normalize(); d.addScaledVector(n, -d.dot(n)); d.y = 0;
      if (d.length() < .1 || blocked(d.clone().normalize(), v)) d.set(0, 0, 0);
    }
    const nx = feet.x + d.x * v, nz = feet.z + d.z * v;
    if (ground(nx, feet.y + STEP, nz) !== null) { feet.x = nx; feet.z = nz; }
    dirty = true; mark('');
  }
  const g = ground(feet.x, feet.y + STEP, feet.z);
  if (g !== null && Math.abs(g - feet.y) > .002) {
    if (g > feet.y) { feet.y = Math.min(g, feet.y + dt * 5); fall = 0; }
    else { fall += 14 * dt; feet.y = Math.max(g, feet.y - Math.max(fall, 3) * dt); }
    dirty = true;
  } else fall = 0;
  camera.position.set(feet.x, feet.y + EYE, feet.z);
  camera.rotation.set(pitch, yaw, 0, 'YXZ');
}

// ---------- Tour: the camera path that came with the model, 24 pictures a second ----------
const TILT = new THREE.Quaternion().setFromAxisAngle(V(1, 0, 0), -Math.PI / 2);
function tourPose(t) {
  const i = Math.min(t * 24 / 7, tour.length - 1.001), a = tour[Math.floor(i)], b = tour[Math.floor(i) + 1], u = i % 1;
  const pos = p => V(p[0], p[2], -p[1]), rot = p => TILT.clone().multiply(new THREE.Quaternion(p[3], p[4], p[5], p[6]));
  return { pos: pos(a).lerp(pos(b), u), quat: rot(a).slerp(rot(b), u), lens: a[7] + (b[7] - a[7]) * u };
}
const TOUR_START = 2;
function startTour() {
  setMode('tour'); mark('');
  tourT = TOUR_START;
  const p = tourPose(tourT);
  fly(p.pos, p.quat, p.lens, () => {});
}

// ---------- Input ----------
const el = renderer.domElement;
let drag = null;
el.addEventListener('pointerdown', e => {
  el.focus({ preventScroll: true });
  if (mode === 'walk' && !drag) { drag = { id: e.pointerId, x: e.clientX, y: e.clientY }; el.setPointerCapture(e.pointerId); }
  if (mode === 'above') mark('');
});
el.addEventListener('pointermove', e => {
  if (!drag || e.pointerId !== drag.id || flight) return;
  const s = camera.fov / innerHeight * Math.PI / 180;
  yaw += (e.clientX - drag.x) * s; pitch = THREE.MathUtils.clamp(pitch + (e.clientY - drag.y) * s, -1.4, 1.4);
  drag.x = e.clientX; drag.y = e.clientY; dirty = true;
});
for (const t of ['pointerup', 'pointercancel']) el.addEventListener(t, e => { if (drag?.id === e.pointerId) drag = null; });
const pad = $('stick');
function moveStick(e) {
  const r = pad.getBoundingClientRect(), x = (e.clientX - r.left - r.width / 2) / 44, y = (e.clientY - r.top - r.height / 2) / 44, l = Math.max(1, Math.hypot(x, y));
  stick.x = x / l; stick.y = y / l;
  pad.firstElementChild.style.transform = `translate(${stick.x * 34}px,${stick.y * 34}px)`;
}
pad.addEventListener('pointerdown', e => { pad.setPointerCapture(e.pointerId); moveStick(e); });
pad.addEventListener('pointermove', e => { if (pad.hasPointerCapture(e.pointerId)) moveStick(e); });
for (const t of ['pointerup', 'pointercancel']) pad.addEventListener(t, () => { stick.x = stick.y = 0; pad.firstElementChild.style.transform = ''; });
addEventListener('keydown', e => {
  if (mode !== 'walk' || e.metaKey || e.ctrlKey || e.altKey) return;
  if (/^(Key[WASD]|Arrow|Shift)/.test(e.code)) { keys.add(e.code); if (e.code.startsWith('Arrow')) e.preventDefault(); }
});
addEventListener('keyup', e => keys.delete(e.code));
addEventListener('blur', () => keys.clear());
addEventListener('resize', resize);

for (const [list, go] of [[ABOVE, goAbove], [WALK, goWalk]]) for (const p of list) {
  const b = document.createElement('button');
  b.textContent = p.name; b.onclick = () => go(p);
  $('places').append(b);
}
const tags = TAGS.map(([name, at]) => {
  const b = document.createElement('button');
  b.className = 'tag'; b.textContent = name;
  b.onclick = () => { const d = camera.position.clone().sub(at).setY(0).normalize(); goAbove({ name, from: at.clone().addScaledVector(d, 75).setY(at.y + 28), to: at.clone().setY(12), lens: 26 }); };
  $('tags').append(b);
  return { b, at };
});
$('m-above').onclick = () => goAbove(ABOVE[0]);
$('m-walk').onclick = () => goWalk(WALK[0]);
$('m-tour').onclick = () => mode === 'tour' ? goAbove(ABOVE[0]) : startTour();
$('m-full').onclick = () => (document.fullscreenElement ? document.exitFullscreen() : document.documentElement.requestFullscreen()).catch(() => { $('m-full').hidden = true; });
document.addEventListener('fullscreenchange', () => { $('m-full').textContent = document.fullscreenElement ? 'Exit full screen' : 'Full screen'; });
if (!document.fullscreenEnabled) $('m-full').hidden = true;

// ---------- Frame loop: draws only when something changed ----------
const p3 = V(0, 0, 0);
function placeTags() {
  if (mode !== 'above') return;
  const W = innerWidth, H = innerHeight, used = [];
  for (const { b, at } of tags) {
    p3.copy(at).project(camera);
    const w = b.offsetWidth, x = (p3.x + 1) / 2 * W - w / 2, y = (1 - p3.y) / 2 * H - 34;
    const clash = used.some(u => x < u[0] + u[2] + 6 && x + w + 6 > u[0] && Math.abs(y - u[1]) < 40);
    const show = !flight && p3.z < 1 && x > 8 && x + w < W - 8 && y > 76 && y < H - 150 && !clash;
    b.style.visibility = show ? '' : 'hidden';
    if (show) { b.style.transform = `translate(${x | 0}px,${y | 0}px)`; used.push([x, y, w]); }
  }
}
const ease = t => t < .5 ? 4 * t ** 3 : 1 - (-2 * t + 2) ** 3 / 2;
let last = 0, slow = 0, moving = 0;
function frame(now) {
  requestAnimationFrame(frame);
  const dt = Math.min((now - last) / 1000, .05), raw = now - last;
  last = now;
  if (!ready) return;
  if (flight) {
    const f = flight; f.t = Math.min(f.t + dt / 1.8, 1);
    const u = ease(f.t);
    camera.position.lerpVectors(f.p0, f.pos, u); camera.position.y += Math.sin(u * Math.PI) * f.lift;
    camera.quaternion.slerpQuaternions(f.q0, f.quat, u); setLens(f.l0 + (f.mm - f.l0) * u);
    if (f.t === 1) { flight = null; f.done(); }
    dirty = true;
  } else if (mode === 'walk') walk(dt);
  else if (mode === 'tour') {
    tourT += dt;
    if (tourT * 24 / 7 >= tour.length - 1.01) goAbove(ABOVE[0]);
    else { const p = tourPose(tourT); camera.position.copy(p.pos); camera.quaternion.copy(p.quat); setLens(p.lens); }
    dirty = true;
  } else if (orbit.update()) dirty = true;
  if (!dirty) { moving = 0; return; }
  dirty = false;
  camera.near = mode === 'above' && !flight ? Math.max(1, camera.position.y * .04) : .15;
  camera.updateProjectionMatrix();
  camera.updateMatrixWorld();
  sky.position.copy(camera.position);
  renderer.render(scene, camera);
  placeTags();
  // Lower the sharpness a step if the computer can't keep up.
  if (++moving > 5) slow = raw > 30 ? slow + 1 : Math.max(0, slow - 1);
  if (slow > 25 && ratio > 1) { ratio = Math.max(1, ratio - .5); slow = 0; resize(); }
}
requestAnimationFrame(frame);

// ---------- Loading ----------
const BYTES = 12.24e6;
async function load(url) {
  const r = await fetch(url);
  if (!r.ok) throw new Error(url + ' ' + r.status);
  const parts = []; let n = 0;
  for (const rd = r.body.getReader(); ;) {
    const { done, value } = await rd.read();
    if (done) break;
    parts.push(value); n += value.length;
    $('bar').style.width = Math.min(n / BYTES * 92, 92) + '%';
    $('msg').textContent = `Loading the campus, ${(n / 1e6).toFixed(1)} MB`;
  }
  const text = atob(JSON.parse(await new Blob(parts).text()).glb), bytes = new Uint8Array(text.length);
  for (let i = 0; i < text.length; i++) bytes[i] = text.charCodeAt(i);
  return bytes.buffer;
}
try {
  const [buf, path] = await Promise.all([load('campus.json'), fetch('tour.json').then(r => r.json())]);
  tour = path;
  $('msg').textContent = 'Setting up the light';
  await new Promise(r => setTimeout(r, 30));
  const gltf = await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(buf, '');
  const meshes = [];
  gltf.scene.traverse(o => { if (o.isMesh) meshes.push(o); });
  for (const m of meshes) {
    const kind = m.name.split('_')[0];
    m.material = mats[kind];
    m.castShadow = kind !== 'glass';
    m.receiveShadow = false;   // campusMaterial reads the shadow maps itself
    m.matrixAutoUpdate = false; m.updateMatrix();
  }
  scene.add(gltf.scene);
  gltf.scene.updateMatrixWorld(true);
  const land = new THREE.Mesh(new THREE.CircleGeometry(3900, 48).rotateX(-Math.PI / 2), new THREE.ShaderMaterial({
    defines: { CONTRAST: '1.16' },
    vertexShader: 'varying vec3 p;void main(){vec4 v=modelViewMatrix*vec4(position,1.);p=v.xyz;gl_Position=projectionMatrix*v;}',
    fragmentShader: `varying vec3 p;${SKY}${GRADE}void main(){float d=max(length(p)-300.,0.);gl_FragColor=vec4(grade(mix(vec3(.49,.53,.27)*1.05,skyColor(0.),1.-exp(-d*d/1.1e6))),1.);
      #include <tonemapping_fragment>
      #include <colorspace_fragment>
    }`,
  }));
  land.position.y = -6;
  scene.add(land);
  resize();
  const s = ABOVE[0], from = s.from.clone().sub(s.to).multiplyScalar(camera.aspect < 1 ? 1.25 : 1).add(s.to);
  camera.position.copy(from); setLens(s.lens); orbit.target.copy(s.to); orbit.update();
  renderer.shadowMap.needsUpdate = true;
  renderer.compile(scene, camera);
  for (const m of meshes) if (!m.name.startsWith('city')) {
    m.geometry.boundsTree = new MeshBVH(m.geometry);
    m.raycast = acceleratedRaycast;
    solids.push(m);
    $('bar').style.width = 92 + 8 * solids.length / meshes.length + '%';
    await new Promise(r => setTimeout(r));
  }
  ready = true;
  $('load').hidden = true;
  $('modes').hidden = $('places').hidden = false;
  setMode('above'); mark(s.name);
  requestAnimationFrame(() => setTimeout(() => $('poster').classList.add('gone'), 120));
} catch (e) {
  console.error(e);
  $('msg').textContent = 'The campus didn’t load. Check your connection and reload the page.';
}
