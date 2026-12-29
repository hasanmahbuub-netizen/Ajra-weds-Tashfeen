# puts the cinema moment into fresh copies of the site's files (.orig). Run again after the site changes.
import re,sys
def sub(s,a,b,f):
    assert s.count(a)==1,(f,s.count(a),a[:70]); return s.replace(a,b)
R=lambda f:open('.orig/'+f).read()
# ---- world.js: the house lights can go down, and the screen lights the hall
w=R('world.js')
w=sub(w,"const LOOK = /* glsl */`\n","/** The hall when a film runs: low = how far the lights are down, lamp = where the screen is, tone = the colour it throws. */\nexport const HALL = { low: { value: 0 }, lamp: { value: new T.Vector3() }, tone: { value: new T.Vector3(.5, .5, .5) } };\nconst LOOK = /* glsl */`\nuniform float low; uniform vec3 lamp, tone;\nvec3 night(vec3 c, vec3 w) { vec3 r = w - lamp; return c * mix(vec3(1.), vec3(.075, .07, .1) + tone * 32. / (32. + dot(r, r)), low); }\n",'world')
w=sub(w,"const U = N.uniforms = { at: { value: N.pos } };","const U = N.uniforms = { at: { value: N.pos }, ...HALL };",'world')
w=sub(w,"gl_FragColor = vec4(look(vD), torn","gl_FragColor = vec4(night(look(vD), vD + at), torn",'world')
w=sub(w,"varying float vS; varying vec3 vD; void main(){ vec3 n","varying float vS; varying vec3 vD; uniform vec3 at; void main(){ vec3 n",'world')
w=sub(w,"at: { value: null } };\n  for","at: { value: null }, ...HALL };\n  for",'world')
w=sub(w,"vec3 l = look(vW - at);","vec3 l = night(look(vW - at), vW);",'world')
# ---- story.js
s=R('story.js')
a=[l for l in s.split('\n') if l.startswith("  { id: 'audi'")];assert len(a)==1
full="nodes: [...run(1, 7), ...run(30, 35), ...run(34, 30), ...run(8, 29)]"
if '--trial' in sys.argv: full="nodes: location.search.includes('seat') ? [35] : [7, ...run(30, 35), ...run(34, 30)]"
s=s.replace(a[0],f"""  {{ id: 'audi', pace: 1.2, name: 'AUDI 801', place: 'audi', set: 'audi', air: 'audi', link: 'door', {full},
    // one goes along the row, sits down at 35 and the film begins; the two sit two rows ahead, in the middle
    sit: 35, film: 'film/film.mp4', seats: [[-.29, 6.12, .54], [.29, 6.12, .54]],
    eyes: {{ 7: [0, -4.95, 2.4], 30: [0, -4.95, 2.4], 31: [0, -4.95, 2.5], 32: [0, -4.95, 2.6], 33: [0, -4.95, 2.6], 34: [0, -4.95, 2.6], 35: [0, -4.95, 2.45] }}, wide: {{ 34: 60, 35: 40 }} }},""")
if '--trial' in sys.argv or '--full' in sys.argv: s=s.replace("film/film.mp4","standin.mp4")
elif '--film' not in sys.argv: s=s.replace(" film: 'film/film.mp4',","")
# ---- couple.js: the two in their seats
c=R('couple.js')
c=sub(c,"    if (!this.two) return; const tr = part.track;","    if (!this.two) return; if (part.seats) return this.seat(part); const tr = part.track;",'couple')
c=sub(c,"  /** Puts them into one part of the walk.","""  /** In the hall they have taken their seats already and watch the screen; film: { on, low, tone, past }. */
  seat(part) {
    const F = this.film ?? { low: 0, tone: { x: .5, y: .5, z: .5 } }, t = performance.now() / 1000, c = t % 19, clip = F.past ? 'sit_wave' : F.on && c > 12 && c < 15 ? 'sit_laugh' : 'sit'; this.group.visible = true;
    this.two.forEach((f, i) => { const [x, y, z] = part.seats[i]; f.root.position.set(x, z, -y); f.root.rotation.y = Math.PI; if (!this.moved) { f.play(clip); f.look(F.past ? 'happy' : clip === 'sit_laugh' ? 'laugh' : F.on ? 'wonder' : 'smile', t); } });
    if (this.thread) { const U = this.thread.material.uniforms, [a, b] = part.seats; U.who.value.set((a[0] + b[0]) / 2, a[2], -(a[1] + b[1]) / 2); U.by.value.set(0, 0, 0); }
    this.moved = true; const k = F.low, L = LIGHT.room, W = new T.Color(L[1]).lerp(new T.Color(F.tone.x, F.tone.y, F.tone.z), k);   // the screen is their only lamp when the lights are down
    this.sun.position.set(...L[0]).lerp(new T.Vector3(0, .35, 1), k); this.sun.color.copy(W).convertSRGBToLinear(); this.sun.intensity = GLOW * (L[2] * (1 - k) * .55 + 1.1 * k); this.sky.color.set(L[3]).convertSRGBToLinear(); this.sky.groundColor.set(L[4]).convertSRGBToLinear(); this.sky.intensity = GLOW * L[5] * (.5 - .44 * k);
  }
  /** Puts them into one part of the walk.""",'couple')
# ---- main.js
m=R('main.js')
m=sub(m,"import { Eye, Place, paper, V } from './world.js';","import { Eye, Place, paper, V, HALL } from './world.js';",'main')
m=re.sub(r"let \[yaw, pitch\] = angles\(pos, part\.look \? V\(part\.look\[i\]\) : far\); if \(!part\.look && !part\.ahead\) pitch = 0;\n      if \(!part\.look\) \{",
 "const e = part.eyes?.[n]; let [yaw, pitch] = angles(pos, e ? V(e) : part.look ? V(part.look[i]) : far); if (!e && !part.look && !part.ahead) pitch = 0;\n      if (!part.look && !e) {",m); assert 'const e = part.eyes' in m
m=sub(m,"fov: part.fov?.[i] ?? 66, link: 'walk' });","fov: part.fov?.[i] ?? part.wide?.[n] ?? 66, link: 'walk' });",'main')
m=sub(m,"    part.track = track(part);","    part.stop = part.sit ? part.first + part.nodes.indexOf(part.sit) : -1; part.track = track(part);",'main')
m=sub(m,"S.moved = performance.now(); S.dir = Math.sign(q) || S.dir; S.following = !back;","const seat = A.part.stop; if (seat >= 0 && S.sat !== seat && S.s <= seat + .01 && S.to > seat) S.to = seat;   // one comes to rest in the seat, and goes on with the next scroll\n  S.moved = performance.now(); S.dir = Math.sign(q) || S.dir; S.following = !back;",'main')
m=sub(m,"const p = under(e); if (p?.p) lift(p.p); else step(e);","const p = under(e); if (p?.p && p.p === screenOf(cur().part)) onScreen(); else if (p?.p) lift(p.p); else step(e);",'main')
m=sub(m,"for (const p of P.papers) if (p.slides && p.ready && !S.held) {","for (const p of P.papers) if (p.slides && p.ready && !S.held && !p.running) {",'main')
m=sub(m,"reach = p.big ? 80 : ","reach = p.big ? 80 : p === reel.p ? 60 : ",'main')
m=sub(m,"c.fov = v.fov * wide();","c.fov = lerp(v.fov * wide(), Math.max(29, Math.atan(Math.tan(14.8 * Math.PI / 180) / cam.aspect) * 360 / Math.PI), HALL.low.value);   // while the film runs the screen fills the view, upright phones too",'main')
m=sub(m,"function frame(now) {","""/* ---------- the film in the hall: one sits down, the lights go down, it plays ---------- */
const reel = S.reel = { low: 0, still: 0 }, tiny = Object.assign(document.createElement('canvas'), { width: 1, height: 1 }).getContext('2d', { willReadFrequently: true });
const screenOf = (part) => part.film && part.P.papers.find((p) => p.U.glow.value);
const roll = () => { const v = reel.v; v.muted = !sound.on; v.play().catch(() => { v.muted = true; v.play().catch(() => {}); }); };
function onScreen() { const k = cur().part.stop; if (Math.abs(S.s - k) > .3) { reel.stopped = false; jump(k); } else if (reel.v) { reel.stopped = !reel.stopped; reel.stopped ? reel.v.pause() : roll(); } }   // a press on the screen: sit down, or pause
function film(C, dt) {
  const part = C.part, p = part.P && screenOf(part);
  if (p && !reel.v) { const v = reel.v = Object.assign(document.createElement('video'), { src: part.film, playsInline: true, muted: true, preload: 'auto' }); v.setAttribute('playsinline', ''); const t = reel.t = new T.VideoTexture(v); t.colorSpace = T.NoColorSpace; t.generateMipmaps = false; t.minFilter = T.LinearFilter; reel.p = p; HALL.lamp.value.copy(p.centre); }
  const v = reel.v, sat = part.stop >= 0 && Math.abs(S.s - part.stop) < .3 && !S.held, q = reel.p;   // one sits, with or without a film
  reel.still = sat && performance.now() - (S.moved || 0) > 700 ? reel.still + dt : 0; if (reel.still > .3) S.sat = part.stop; else if (!(part.stop >= 0) || Math.abs(S.s - part.stop) > 1) S.sat = null;
  const on = sat && !!p && (reel.on || reel.still > .6); if (on !== !!reel.on) { reel.on = on; document.body.classList.toggle('film', on); if (on) { reel.stopped = calm; if (v.ended) v.currentTime = 0; } else v?.pause(); }
  const aim = on ? (v.ended ? .3 : reel.stopped ? .6 : 1) : 0; reel.low += clamp(aim - reel.low, -dt * .7, dt * .5); HALL.low.value = ease(clamp(reel.low, 0, 1));
  if (on && reel.low > .55 && q.ready && !q.running && v.readyState > 2) { q.running = { map: q.U.map.value, pad: q.U.pad.value.clone() }; q.U.map.value = reel.t; q.U.pad.value.set(1, 1); if (!reel.stopped) roll(); }   // for those who prefer less motion it waits for a press
  if (!on && q?.running && reel.low < .35) { q.U.map.value = q.running.map; q.U.pad.value.copy(q.running.pad); q.running = null; q.since = 0; }
  if (q?.running) {
    if (on && !v.muted !== sound.on) v.muted = !sound.on;
    if ((reel.look = (reel.look ?? 0) + dt) > .12 && v.readyState > 1) { reel.look = 0; tiny.drawImage(v, 0, 0, 1, 1); const d = tiny.getImageData(0, 0, 1, 1).data; (reel.want ??= new T.Vector3()).set(d[0], d[1], d[2]).multiplyScalar(1.5 / 255); }
    if (reel.want) HALL.tone.value.lerp(reel.want, 1 - Math.exp(-dt * 5));
  }
  two.film = { on, low: HALL.low.value, tone: HALL.tone.value, past: part.stop >= 0 && S.s > part.stop + 6.5 };
}
function frame(now) {""",'main')
m=sub(m," two.move(dt, S.v, calm, cross);"," film(C, dt); two.move(dt, S.v, calm, cross);",'main')
if '--trial' in sys.argv:   # the test pictures of the hall lie in hall/
    m=sub(m,"const f = `places/${part.place}/${String(n)","const f = `${part.place === 'audi' ? 'hall' : 'places'}/${part.place}/${String(n)",'main')
    w=sub(w,"await fetch(`places/${this.id}/place.json`)","await fetch(`${this.id === 'audi' ? 'hall' : 'places'}/${this.id}/place.json`)",'world')
    w=sub(w,"base = `places/${this.id}/${id}_`","base = `${this.id === 'audi' ? 'hall' : 'places'}/${this.id}/${id}_`",'world')
# ---- thread.js: it leads to the seat and ends between the two; after the film it leads on to the stage
h=R('thread.js')
h=sub(h,"if (this.of === part) return; this.of = part;","const key = part.id + (part.left ? '+' : ''), sit = part.sit ? part.nodes.indexOf(part.sit) : -1; if (this.of === key) return; this.of = key;",'thread')
h=sub(h,"let at = part.nodes.map(","const tie = sit >= 0 && !part.left ? part.knot : part.tie; let at = (sit < 0 ? part.nodes : part.left ? part.nodes.slice(sit) : part.nodes.slice(0, sit + 1)).map(",'thread')
h=h.replace("part.tie ? new T.Vector3(...part.tie)","tie ? new T.Vector3(...tie)").replace("...(part.tie ? [end]","...(tie ? [end]")
m=sub(m,"  two.film = { on,","  if (part.stop >= 0) part.left = S.s > part.stop + .05;\n  two.film = { on,",'main')
s=sub(s,"sit: 35,","sit: 35, knot: [0, 1.25, -6.3],",'story')
y=R('style.css')+"\nbody.film nav, body.film #sound { opacity: .28; transition: opacity 1.2s; } body.film nav:hover, body.film #sound:hover, body.film nav:focus-within, body.film #sound:focus-visible { opacity: 1; transition-duration: .2s; }\n"
out='.' if '--trial' in sys.argv or '--full' in sys.argv else 'for_site'
import os; os.makedirs(out,exist_ok=True)
for f,t in(('world.js',w),('story.js',s),('couple.js',c),('main.js',m),('thread.js',h),('style.css',y)): open(f'{out}/{f}','w').write(t)
print('ok',out)
