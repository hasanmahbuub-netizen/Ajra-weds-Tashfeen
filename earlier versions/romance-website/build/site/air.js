// Everything that lives in the air: the memories in the sky, blossoms, fireflies, kites, strings of light, lanterns, and the brush that paints one place over another.
import * as THREE from 'three';
import { U, V, COMMON } from './world.js';
import { MEMORIES, flight, END, WIPES, DOLLS } from './story.js';
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), sm = (a, b, x) => { x = clamp((x - a) / (b - a)); return x * x * (3 - 2 * x); };
let seed = 11; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
const UVV = 'varying vec2 u;varying vec3 w;void main(){u=uv;vec4 q=modelMatrix*vec4(position,1.);w=q.xyz;gl_Position=projectionMatrix*viewMatrix*q;}';
// how dry the brush is here: long strokes, taken from the painting itself
const BRUSH = `float brush(vec2 p){vec3 c=still(fold(p*vec2(.11,.30)+vec2(.60,.42)));vec3 e=still(fold(p*vec2(.11,.30)+vec2(.611,.42)));return clamp(.5+dot(c-e,vec3(.333))*2.6+.22*sin(dot(c,vec3(9.)))  ,0.,1.);}`;

// A photograph that forms out of brush strokes. r 0..1 is how much of it has been painted.
export function painted(a, h) {
  const m = new THREE.ShaderMaterial({
    uniforms: { ...U, t: { value: null }, r: { value: 0 }, o: { value: 1 }, cr: { value: new THREE.Vector4(0, 0, 1, 1) }, sd: { value: rnd() * 9 } }, transparent: true, depthWrite: false,
    vertexShader: UVV,
    fragmentShader: `${COMMON}${BRUSH}uniform sampler2D t;uniform float r,o,sd;uniform vec4 cr;varying vec2 u;varying vec3 w;
      void main(){vec2 q=(u-.5)*1.12+.5;vec2 e=min(q,1.-q);float b=brush(u+sd),d=length((u-vec2(.5,.56))*vec2(1.,1.15));
        float k=smoothstep(0.,.16,r*1.75-d*.95-b*.62);                         // strokes arrive from the middle outwards
        float edge=smoothstep(-.035,.012,min(e.x,e.y)-b*.085*(1.-.35*r));       // the border stays a brush edge
        vec3 c=texture2D(t,cr.xy+clamp(q,0.,1.)*cr.zw).rgb;c=mix(vec3(dot(c,vec3(.3,.6,.1))),c,1.07)*vec3(1.045,1.005,.955);vec3 s=painting(normalize(w-uEye));
        c=mix(s*1.12+.05,c,smoothstep(.35,1.,k*1.1-(1.-r)*.6));gl_FragColor=vec4(c,k*edge*o);}`,
  });
  const o = new THREE.Mesh(new THREE.PlaneGeometry(1.12, 1.12), m); o.scale.set(h * a, h, 1); return o;
}

export function memories(scene, renderer, loadTex) {
  const g = new THREE.Group(), list = MEMORIES.map(q => { const o = painted(q.a, q.h); o.userData = q; q.mesh = o; o.visible = false; g.add(o); return q; });
  scene.add(g);
  // clouds we pass through, cut out of the painting with the same brush
  const clouds = []; for (let i = 0; i < 15; i++) {
    const m = new THREE.ShaderMaterial({ uniforms: { ...U, at: { value: new THREE.Vector2(.735 + rnd() * .16, .28 + rnd() * .30) }, sd: { value: rnd() * 9 }, o: { value: 0 } }, transparent: true, depthWrite: false, vertexShader: UVV,
      fragmentShader: `${COMMON}${BRUSH}uniform vec2 at;uniform float sd,o;varying vec2 u;varying vec3 w;
        void main(){vec2 p=(u-.5);float b=brush(u*1.6+sd);float bl=.30+.10*sin(p.x*9.+sd)+.07*sin(p.x*17.+sd*3.)-.05*cos(p.y*13.+sd);
          float d=length(p*vec2(1.,1.5+step(p.y,0.)*1.1));float k=smoothstep(.0,.20,bl-d+(b-.5)*.20);
          vec3 c=flow(uS0,uF0,at+p*vec2(.085,.17),uTime*.05);gl_FragColor=vec4(c*1.03,k*o*.96);}` });
    const o = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), m), t = 17.6 + i * .72, side = i % 2 ? 1 : -1; const p = flight.fly(t + .6), s = side * (15 + rnd() * 16), w = 26 + rnd() * 22;
    o.position.set(p[0] - flight.dir[1] * s, p[1] - 9 - rnd() * 7 + (i % 5 === 0 ? 16 : 0), p[2] + flight.dir[0] * s); o.scale.set(w, w * .52, 1); o.visible = false; o.userData.t = t; o.renderOrder = -2; g.add(o); clouds.push(o);
  }
  const yaw = Math.atan2(-flight.dir[0], -flight.dir[1]);
  const load = q => q.job ||= (async () => {
    const t = await loadTex(q.v ? `clips/${q.v}.jpg` : `photos/${q.f}.jpg`); q.still = t; q.mesh.material.uniforms.t.value = t; q.ready = true; q.seen = 0;
    if (q.v) { const v = q.video = Object.assign(document.createElement('video'), { muted: true, loop: true, playsInline: true, preload: 'auto', src: `clips/${q.v}.mp4` }); v.setAttribute('muted', ''); v.setAttribute('playsinline', '');
      v.addEventListener('playing', () => { if (q.vt) return; const x = q.vt = new THREE.VideoTexture(v); x.colorSpace = THREE.NoColorSpace; x.minFilter = THREE.LinearFilter; x.generateMipmaps = false; q.mesh.material.uniforms.t.value = x; }, { once: true }); }
  })().catch(() => { setTimeout(() => { q.job = null; }, 4000); });
  return {
    list, load,
    fit(aspect) { for (const q of list) { const p = flight.fly(q.t), tall = aspect < .8, last = q === list.at(-1), d = last ? 12.8 : tall ? 8.8 : 9.6, s = q.s * (tall ? .42 : Math.min(4.9, 2.2 + aspect * 1.5)), h = q.h * (tall ? .92 : .93), y = last ? 2.9 : 2.5 + q.y * (tall ? .8 : .3);
      q.mesh.scale.set(h * q.a, h, 1); q.mesh.position.set(p[0] + flight.dir[0] * d - flight.dir[1] * s, p[1] + y, p[2] + flight.dir[1] * d + flight.dir[0] * s); q.mesh.rotation.set(0, yaw - Math.sign(q.s) * (tall ? .03 : .08), 0); } },
    set(t, now, dt, cam) {
      const on = t > 15 && t < 28; g.visible = on;
      for (const q of list) {
        if (q.ready && (t < q.t - 9 || t > q.t + 7)) { const m = q.mesh.material.uniforms.t; q.still?.dispose(); q.vt?.dispose(); m.value = null; if (q.video) { q.video.pause(); q.video.removeAttribute('src'); q.video.load(); } q.video = q.vt = q.go = q.job = null; q.ready = false; }
        const near = t > q.t - 5 && t < q.t + 1.6; if (near) load(q); let r = 0;
        if (on && q.ready) { q.seen = Math.min(1, q.seen + dt * 1.6); r = sm(q.t - 1.75, q.t - .45, t) * sm(q.t + .72, q.t + .28, t) * q.seen; if (q === list.at(-1)) r = sm(q.t - 1.5, q.t - .3, t) * q.seen; }
        q.mesh.visible = r > .003; q.mesh.material.uniforms.r.value = r;
        q.mesh.rotation.z = Math.sin(now * .0004 + q.t * 3) * .012;
        if (q.video) { const go = r > .01; if (go !== q.go) { q.go = go; go ? q.video.play().catch(() => {}) : q.video.pause(); } }
      }
      for (const c of clouds) { const d = c.position.distanceTo(cam.position), front = t < c.userData.t + 1.2; c.visible = on && front && d < 150; if (c.visible) { c.quaternion.copy(cam.quaternion); c.material.uniforms.o.value = sm(150, 95, d) * sm(7, 20, d); } }
    },
  };
}

// Blossoms by day, fireflies by night: a small box of air that travels with the camera
export function drift(scene, small) {
  const n = small ? 90 : 170, g = new THREE.InstancedBufferGeometry(); g.index = new THREE.PlaneGeometry(1, 1).index; g.attributes = new THREE.PlaneGeometry(1, 1).attributes;
  const a = new Float32Array(n * 4); for (let i = 0; i < n * 4; i++) a[i] = rnd(); g.setAttribute('s', new THREE.InstancedBufferAttribute(a, 4)); g.instanceCount = n;
  const u = { ...U, petal: { value: 0 }, fire: { value: 0 }, box: { value: 15 } };
  const m = new THREE.Mesh(g, new THREE.ShaderMaterial({ uniforms: u, transparent: true, depthWrite: false, side: THREE.DoubleSide,
    vertexShader: `attribute vec4 s;uniform vec3 uEye;uniform float uTime,petal,fire,box;varying vec2 u;varying vec4 k;varying float f;
      void main(){u=uv*2.-1.;float T=uTime;vec3 p=s.xyz*box*2.+vec3(T*(.35+s.w*.35),-T*(.32+s.x*.3)*(1.-fire*.8),T*.18);p+=vec3(sin(T*.7+s.w*40.),.4*sin(T*1.1+s.y*30.),cos(T*.6+s.x*50.))*.5;
        p=mod(p-uEye,box*2.)-box;float d=length(p);float a=T*(1.+s.y*1.6)+s.w*60.,b=T*(.7+s.x)+s.z*50.;
        vec3 q=vec3(position.xy*mix(.07+.07*s.w,.16,fire),0.);
        mat3 X=mat3(1.,0.,0.,0.,cos(a),sin(a),0.,-sin(a),cos(a)),Z=mat3(cos(b),sin(b),0.,-sin(b),cos(b),0.,0.,0.,1.);
        vec4 v=viewMatrix*vec4(uEye+p,1.);if(fire>.5)v.xyz+=q;else v.xyz+=X*Z*q;
        gl_Position=projectionMatrix*v;f=step(s.w,max(petal,fire));k=vec4(s.xyz,smoothstep(1.2,3.,d)*smoothstep(box,box*.6,d)*(fire>.5?.35+.65*pow(.5+.5*sin(T*(1.+s.x)+s.y*40.),3.):1.));}`,
    fragmentShader: `uniform float fire;varying vec2 u;varying vec4 k;varying float f;void main(){if(f<.5)discard;float r=length(u);
      if(fire>.5){float g=pow(max(1.-r,0.),3.)*.55+smoothstep(.22,.0,r);gl_FragColor=vec4(1.,.84,.46,g*k.w);return;}
      float e=length(u*vec2(1.5,1.))+.35*max(u.y,0.)*abs(u.x)*-2.;float al=smoothstep(1.,.86,e)*step(-1.,u.y);vec3 c=mix(vec3(1.,.80,.84),vec3(.96,.48,.58),k.x*.8+.2*u.y);gl_FragColor=vec4(c,al*k.w);}` }));
  m.frustumCulled = false; m.renderOrder = 6; scene.add(m);
  return t => { const inB = t > 38.36 && t < 45.05, fire = t > 27.95 && t < 57.8 ? 1 : 0; const p = fire ? 0 : t > 57.8 ? sm(58, 59.9, t) * .8 : t < 2.5 ? .7 : t < 9 ? .45 : t < 15 ? .6 : .85 * sm(27.9, 27.2, t);
    u.fire.value = fire; u.petal.value = p; m.visible = !inB && !(t > 45 && t < 57.8); };
}

// Kites, as over Dhaka's rooftops in winter
export function kites(scene) {
  const P = []; for (const [t, s, y, d] of [[17.2, -14, 5, 30], [18.4, 17, 9, 26], [19.6, -18, 10, 30], [20.8, 14, -4, 24], [22, 19, 10, 28], [23.1, -15, 8, 26], [24.4, 16, 9, 24], [25.4, -13, 8, 28], [26, 12, 8, 24]]) { const p = flight.fly(t); P.push([p[0] + flight.dir[0] * d - flight.dir[1] * s, p[1] + y, p[2] + flight.dir[1] * d + flight.dir[0] * s, 1.5]); }
  P.push([-104, 23, -13, 1.5], [-96, 31, -6, 1.7], [-88, 27, -22, 1.6], [-20, 86, -10, 3.4], [6, 70, 26, 3.0], [-2, 98, -40, 3.6], [30, 108, 10, 3.6]);
  const C = [[.95, .27, .30], [.99, .72, .22], [.20, .58, .62], [.93, .43, .58], [.35, .33, .72], [.98, .55, .25]], g = new THREE.BufferGeometry(), pos = [], uvs = [], at = [], c1 = [], c2 = [];
  P.forEach(([x, y, z, k], i) => {
    const quad = (v, w) => { for (const j of [0, 1, 2, 0, 2, 3]) { pos.push(v[j][0] * k, v[j][1] * k, 0); uvs.push(...w[j]); at.push(x, y, z, i * 1.7); c1.push(...C[i % 6]); c2.push(...C[(i + 2) % 6]); } };
    quad([[0, 1], [-.82, .12], [0, -1], [.82, .12]], [[0, 1], [-1, 0], [0, -1], [1, 0]]);
    for (let s = 0; s < 9; s++) { const a = -1 - s * .34, b = a - .34, w = .045 * (1 - s / 12); quad([[-w, a], [w, a], [w, b], [-w, b]], [[9, s], [9, s], [9, s + 1], [9, s + 1]]); }
  });
  for (const [n, a, s] of [['position', pos, 3], ['uv', uvs, 2], ['at', at, 4], ['ca', c1, 3], ['cb', c2, 3]]) g.setAttribute(n, new THREE.Float32BufferAttribute(a, s));
  const m = new THREE.Mesh(g, new THREE.ShaderMaterial({ uniforms: U, side: THREE.DoubleSide,
    vertexShader: `attribute vec4 at;attribute vec3 ca,cb;uniform float uTime;varying vec2 u;varying vec3 a,b;void main(){u=uv;a=ca;b=cb;float T=uTime+at.w*3.;float tail=uv.x>5.?uv.y:0.;
      vec2 p=position.xy;p.x+=sin(T*2.4-tail*.8)*tail*.075;float r=.30*sin(T*.7)+.25*sin(at.w*5.);p=mat2(cos(r),sin(r),-sin(r),cos(r))*p;
      vec4 v=viewMatrix*vec4(at.xyz+vec3(sin(T*.31)*1.6,sin(T*.43)*1.1,cos(T*.27)*1.4),1.);v.xy+=p;v.z+=.25*sin(T)*position.x;gl_Position=projectionMatrix*v;}`,
    fragmentShader: `varying vec2 u;varying vec3 a,b;void main(){vec3 c=a;if(u.x<5.){c=u.x*u.y>0.?a:b;c*=.9+.14*u.y;float s=min(abs(u.x),abs(u.y));c=mix(c*.55,c,smoothstep(.0,.05,s));}else c=mix(b,a,step(.5,fract(u.y*.5)));gl_FragColor=vec4(c,1.);}` }));
  m.frustumCulled = false; scene.add(m); return t => { m.visible = t < 2.5 || (t > 14.8 && t < 27.95) || t > 58.4; };
}

// Strings of small lights between the two walls, for the evening
export function strings(scene) {
  const p = [], s = []; for (let i = 0; i < 11; i++) { const x0 = -17 + i * 3.1, x1 = x0 + (i % 2 ? 3.4 : -2.6), y = 25.5 + (i % 3) * 1.6; for (let k = 0; k <= 30; k++) { const f = k / 30; p.push(x0 + (x1 - x0) * f, y - 3.6 * (1 - (2 * f - 1) ** 2), -12.6 + 25.2 * f); s.push(rnd()); } }
  for (const x of [17.32, 20.08]) for (let k = 0; k < 74; k++) { const z = 14 - k * .4; p.push(x, 14.05 - .32 * Math.abs(Math.sin(k * .3927)), z); s.push(rnd()); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); g.setAttribute('s', new THREE.Float32BufferAttribute(s, 1));
  const u = { uTime: U.uTime, o: { value: 0 }, px: { value: 800 } };
  const m = new THREE.Points(g, new THREE.ShaderMaterial({ uniforms: u, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending,
    vertexShader: 'attribute float s;uniform float uTime,px,o;varying float a;void main(){vec4 v=viewMatrix*vec4(position+vec3(0.,.12*sin(uTime*.8+position.x),0.),1.);gl_Position=projectionMatrix*v;a=o*(.75+.25*sin(uTime*(1.+s*2.)+s*40.))*smoothstep(1.,3.,-v.z);gl_PointSize=clamp(px*(position.y<14.1&&abs(position.x-18.7)<1.5?.20:.62)/max(-v.z,.3),2.5,90.);}',
    fragmentShader: 'varying float a;void main(){float r=length(gl_PointCoord-.5)*2.;gl_FragColor=vec4(vec3(1.,.72,.38)*(pow(max(1.-r,0.),2.6)*.6+smoothstep(.24,.06,r))*a,1.);}' }));
  m.frustumCulled = false; scene.add(m); return (t, H, tn) => { u.px.value = H / (2 * tn); u.o.value = sm(27.9, 28.2, t); m.visible = t > 27.9 && t < 45.05; };
}

// The sky brushed across the whole screen, between two places
export function wipe(scene) {
  const u = { ...U, k: { value: 0 }, asp: { value: 1 } }, m = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), new THREE.ShaderMaterial({ uniforms: u, transparent: true, depthTest: false, depthWrite: false,
    vertexShader: 'varying vec2 u;void main(){u=uv;gl_Position=vec4(position.xy,0.,1.);}',
    fragmentShader: `${COMMON}${BRUSH}uniform float k,asp;varying vec2 u;void main(){vec2 p=(u-.5)*vec2(asp,1.);float b=brush(vec2(p.x+p.y*.35,p.y-p.x*.25)*1.5+3.);
      float s=(u.x*.62+u.y*.38);float a=k<1.?smoothstep(0.,.10,k*1.72-s-b*.6):smoothstep(0.,.10,s+b*.6-(k-1.)*1.72);
      vec2 q=vec2(.66+p.x*.16,.55+p.y*.42);vec3 c=mix(flow(uS0,uF0,q,uTime*.1),flow(uS1,uF1,q,uTime*.1),uSk);gl_FragColor=vec4(c,a);}` }));
  m.frustumCulled = false; m.renderOrder = 50; scene.add(m);
  return (t, asp) => { let k = 0; for (const [c, h] of WIPES) if (Math.abs(t - c) < h) k = 1 + (t - c) / h; u.k.value = k; u.asp.value = asp; m.visible = k > 0 && k < 2; };
}

// Sky lanterns, let go all over the city; together they draw the two of them
export async function lanterns(scene, o, count, still) {
  const im = new Image(); im.src = `photos/${o.f}.jpg`; await im.decode();
  const a = o.crop[2] * im.width / (o.crop[3] * im.height), h = 300, w = Math.round(h * a), cv = Object.assign(document.createElement('canvas'), { width: w, height: h }), g = cv.getContext('2d', { willReadFrequently: true });
  g.drawImage(im, o.crop[0] * im.width, o.crop[1] * im.height, o.crop[2] * im.width, o.crop[3] * im.height, 0, 0, w, h);
  const d = g.getImageData(0, 0, w, h).data, BIG = 260, n = count + BIG, to = new Float32Array(n * 3), co = new Float32Array(n * 3), fr = new Float32Array(n * 3), sd = new Float32Array(n * 2);
  const cum = new Float64Array(w * h); let sum = 0;
  for (let i = 0; i < w * h; i++) { const l = (d[i * 4] * .3 + d[i * 4 + 1] * .55 + d[i * 4 + 2] * .15) / 255, x = i % w / w - .5, y = (i / w | 0) / h - .5; sum += (.015 + clamp((l - .06) / .75) ** 1.5) * sm(.60, .34, Math.hypot(x, y * .92 - .03)) * sm(.5, .44, Math.max(Math.abs(x), Math.abs(y))); cum[i] = sum; }
  const f = V(.68, 0, -.733), r = V(.733, 0, .68);
  for (let i = 0; i < n; i++) {
    const dist = i < count ? 60 + 420 * rnd() ** .8 : 9 + 120 * rnd() ** 1.4, side = (rnd() - .5) * 2 * dist * .95; fr.set([-78 + f.x * dist + r.x * side, i < count ? 4 + rnd() * 22 : 8 + rnd() * 16, 78 + f.z * dist + r.z * side], i * 3); sd[i * 2] = rnd(); sd[i * 2 + 1] = i < count ? 0 : 1;
    if (i >= count) continue;
    const q = (i + rnd()) / count * sum; let lo = 0, hi = w * h - 1; while (lo < hi) { const m = lo + hi >> 1; if (cum[m] < q) lo = m + 1; else hi = m; }
    to.set([((lo % w + rnd()) / w - .5) * a, .5 - ((lo / w | 0) + rnd()) / h, 0], i * 3);
    const c = [d[lo * 4] / 255, d[lo * 4 + 1] / 255, d[lo * 4 + 2] / 255], mx = Math.max(...c, .001), up = Math.max(.5, Math.min(1, mx * 1.25)) / mx; co.set([c[0] * up * 1.55, c[1] * up * 1.2, c[2] * up * .82], i * 3);
  }
  const geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.BufferAttribute(fr, 3)); geo.setAttribute('to', new THREE.BufferAttribute(to, 3)); geo.setAttribute('co', new THREE.BufferAttribute(co, 3)); geo.setAttribute('sd', new THREE.BufferAttribute(sd, 2));
  const u = { g: { value: 0 }, o: { value: 0 }, w: { value: -1 }, s: { value: 100 }, px: { value: 1 }, fp: { value: 800 }, time: { value: 0 }, rise: { value: 0 }, C: { value: V(0, 0, 0) }, X: { value: V(1, 0, 0) }, Y: { value: V(0, 1, 0) } };
  const mesh = new THREE.Points(geo, new THREE.ShaderMaterial({
    uniforms: u, transparent: true, depthTest: true, depthWrite: false, blending: THREE.AdditiveBlending,
    vertexShader: `attribute vec3 to,co;attribute vec2 sd;uniform float g,o,s,px,fp,time,rise,w;uniform vec3 C,X,Y;varying vec3 c;varying float a,big;
      void main(){big=sd.y;float q=sd.x,k=big>.5?0.:clamp(g*1.7-q*.7,0.,1.);k=k*k*(3.-2.*k);
      float up=max(rise*1.5-q*.8,0.);vec3 st=position;st.y+=up*(big>.5?62.+50.*fract(q*7.):95.)+max(time,0.)*0.;st.xz+=up*vec2(9.,5.)*sin(q*30.+up*2.)+vec2(sin(time*.5+q*50.),cos(time*.4+q*70.))*.5;
      vec3 e=C+X*to.x*s+Y*(to.y*s+.0025*s*sin(time*.9+q*44.));vec3 p=mix(st,e,k);p+=Y*sin(k*3.14159)*(6.+14.*q)+X*sin(k*3.14159)*16.*sin(q*40.);
      vec4 v=viewMatrix*vec4(p,1.);gl_Position=projectionMatrix*v;
      c=mix(mix(vec3(1.,.62,.28),vec3(1.,.78,.46),q),co,k*k);float born=smoothstep(q*.55,q*.55+.12,rise);
      float gone=big>.5?smoothstep(.9,.2,w):smoothstep(w-.12,w+.02,length(to.xy)+q*.08);
      a=o*born*(.82+.18*sin(time*(1.+q*2.)+q*50.))*gone*(big>.5?1.:mix(step(q,.16)*.9+.10,1.,k));
      float far=clamp(fp*1.1/max(-v.z,1.),2.2*px,60.*px);gl_PointSize=big>.5?clamp(fp*2.6/max(-v.z,1.),5.*px,150.*px):mix(far*.8,px*(2.0+1.9*fract(q*31.)),k);}`,
    fragmentShader: `varying vec3 c;varying float a,big;void main(){vec2 p=gl_PointCoord*2.-1.;float r=length(p);
      if(big>.5){vec2 q=p*vec2(2.1,1.75);float x=abs(q.x)/(.78-.22*q.y*step(0.,q.y)+.0);float body=smoothstep(1.,.86,x)*smoothstep(-1.,-.72,q.y+.25*q.x*q.x*-1.)*smoothstep(.95,.86,q.y);
        float fl=exp(-dot(vec2(q.x*1.5,q.y-.75),vec2(q.x*1.5,q.y-.75))*1.5);vec3 k=mix(vec3(.78,.22,.07),vec3(1.,.78,.40),clamp(fl*1.15+.12,0.,1.));gl_FragColor=vec4((k*body*.95+vec3(1.,.5,.2)*pow(max(1.-r,0.),2.2)*.22)*a,1.);return;}
      gl_FragColor=vec4(c*a*smoothstep(1.,.2,r)*.95,1.);}`,
  })); mesh.frustumCulled = false; mesh.renderOrder = 9; scene.add(mesh);
  const photo = painted(a, 1); photo.material.depthTest = false; photo.renderOrder = 10; photo.userData = { f: o.f, alt: END.alt, far: true }; photo.material.uniforms.t.value = still; photo.material.uniforms.cr.value.set(o.crop[0], 1 - o.crop[1] - o.crop[3], o.crop[2], o.crop[3]); photo.visible = false; scene.add(photo);
  return {
    photo,
    // k: camera state at the held view; the picture fills most of the height and leaves room for the words
    fit(k, fv, asp, dpr, H) {
      const D = 150, dir = V(Math.sin(k[3]) * Math.cos(k[4]), Math.sin(k[4]), -Math.cos(k[3]) * Math.cos(k[4])), X = V(Math.cos(k[3]), 0, Math.sin(k[3])), Y = new THREE.Vector3().crossVectors(X, dir), th = Math.tan(fv / 2 * Math.PI / 180), vh = 2 * D * th;
      const s = Math.min(vh * (asp < .8 ? .68 : .63), vh * asp * .88 / a); u.s.value = s; u.X.value.copy(X); u.Y.value.copy(Y); u.C.value.set(k[0], k[1], k[2]).addScaledVector(dir, D).addScaledVector(Y, vh * (.5 - .055) - s / 2 - (asp < .8 ? vh * .06 : 0));
      photo.position.copy(u.C.value); const hd = u.C.value.clone().sub(V(k[0], k[1], k[2])).normalize(); U.uHole.value.set(hd.x, hd.y, hd.z, 0); photo.scale.set(s * a, s, 1); photo.up.copy(Y); photo.lookAt(photo.position.clone().sub(dir)); u.px.value = dpr * Math.max(.75, Math.min(innerWidth, innerHeight) / 800); u.fp.value = H * dpr / (2 * th);
    },
    set(t, now) { mesh.visible = t > END.rise && t < END.photoOn + .4; u.o.value = sm(END.rise, END.rise + .3, t); u.rise.value = clamp((t - END.rise) / 3.2) + Math.max(0, t - END.rise - 3.2) * .12; u.g.value = clamp((t - END.gather) / (END.a - END.gather)); u.w.value = -.2 + 1.4 * clamp((t - END.wave - .35) / 1.4); u.time.value = now / 1000 % 1000;
      U.uHole.value.w = .82 * sm(END.gather + 1, END.a, t) * sm(END.photo + .6, END.wave, t);
      const r = sm(END.photo - .3, END.photoOn, t); photo.visible = r > .003; photo.material.uniforms.r.value = r; },
  };
}

// Two dolls, rendered stitch by stitch. The scroll brings him down; then time lets them breathe.
export function dolls(scene, renderer, small) {
  const N = DOLLS.frames, pics = Array(N), u = { a: { value: null }, b: { value: null }, k: { value: 0 }, box: { value: new THREE.Vector4(1, 1, 0, 0) }, o: { value: 0 }, tall: { value: 1 } };
  const blank = () => { const t = new THREE.Texture(); t.colorSpace = THREE.NoColorSpace; t.generateMipmaps = false; t.minFilter = THREE.LinearFilter; t.premultiplyAlpha = false; t.flipY = false; return t; }, A = blank(), B = blank(); u.a.value = A; u.b.value = B;
  const m = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), new THREE.ShaderMaterial({ uniforms: u, transparent: true, premultipliedAlpha: true, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor, depthTest: false, depthWrite: false,
    vertexShader: 'uniform vec4 box;uniform float tall;varying vec2 u;void main(){u=vec2(uv.x,(1.-uv.y)*tall);gl_Position=vec4(position.xy*box.xy+box.zw,0.,1.);}',
    fragmentShader: 'uniform sampler2D a,b;uniform float k,o;varying vec2 u;void main(){vec2 z=vec2(u.x,u.y>1.?2.-u.y:u.y);vec4 p=texture2D(a,z),q=texture2D(b,z);p.rgb*=p.a;q.rgb*=q.a;gl_FragColor=mix(p,q,k)*o;}' }));
  m.frustumCulled = false; m.renderOrder = 12; m.visible = false; scene.add(m);
  let job = null, have = 0, ia = -1, ib = -1;
  const load = () => job ||= (async () => {
    const get = async i => { if (pics[i]) return; const r = await fetch(`dolls/${String(i).padStart(2, '0')}.webp`); if (!r.ok) throw 0; pics[i] = await createImageBitmap(await r.blob(), { premultiplyAlpha: 'none', ...(small ? { resizeWidth: 600, resizeHeight: 800, resizeQuality: 'high' } : {}) }); have++; };
    // the first and last pictures first, so there is always something to show
    const order = [0, N - 1, 28, 14, 21, 7, ...Array(N).keys()].filter((x, i, a) => a.indexOf(x) === i); for (let i = 0; i < order.length; i += 6) await Promise.allSettled(order.slice(i, i + 6).map(get)); if (have < N) throw 0;
  })().catch(() => { setTimeout(() => { job = null; }, 4000); });
  const near = i => { for (let d = 0; d < N; d++) { if (pics[i - d]) return i - d; if (pics[i + d]) return i + d; } return -1; };
  const put = (t, i) => { t.image = pics[i]; t.needsUpdate = true; };
  return { load, set(t, now, asp, pitch, pitch0, tn) {
    if (t > DOLLS.from - 7 && t < DOLLS.to + 4) load(); else if (have) { pics.forEach(b => b?.close()); pics.fill(undefined); have = 0; job = null; ia = ib = -1; } m.visible = have > 0 && t > DOLLS.from && t < DOLLS.to; if (!m.visible) return;
    const D = DOLLS.drop, d = clamp((t - DOLLS.a) / (DOLLS.b - DOLLS.a)); let i, j, k;
    if (d < 1) { const f = d * (D - 1); i = Math.floor(f); k = f - i; j = Math.min(D - 1, i + 1); } else { const L = N - D, f = (now / 1000 * 6.5) % L; i = D + Math.floor(f); j = D + (Math.floor(f) + 1) % L; k = f % 1; }
    i = near(i); j = near(j); if (i !== ia) { if (i === ib) { const p = A.image; A.image = B.image; B.image = p; A.needsUpdate = B.needsUpdate = true; ib = ia; } else put(A, i); ia = i; } if (j !== ib) { put(B, j); ib = j; } u.k.value = k;
    const h = asp < .8 ? Math.min(1, asp / .60 * 1.06) : Math.min(1.18, .9 + asp * .14), w = h * .75 / asp, fall = -Math.tan(pitch - pitch0) / tn; // the picture is 3:4, standing on the lower edge
    const H = Math.max(1, h); u.tall.value = H / h; u.box.value.set(w, H, 0, H - 1 + Math.min(0, fall)); u.o.value = 1; // on a tall screen the brick runs on downwards
  } };
}
