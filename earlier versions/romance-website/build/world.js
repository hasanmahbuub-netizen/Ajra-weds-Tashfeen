// The campus: loading it, lighting it at any hour, and putting photographs into its light.
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';

export const V = (x, y, z) => new THREE.Vector3(x, y, z);
const col = (r, g, b) => new THREE.Color().setRGB(r, g, b);

// Hours of the night. Colours are linear light. The story blends from one to the next.
export const MOODS = {
  dusk:    { top: col(.020, .034, .105), mid: col(.16, .10, .17), low: col(1.05, .36, .15), sky: col(.13, .135, .24), bounce: col(.20, .10, .085), sun: col(1.9, .72, .30), fog: col(.20, .105, .12), mist: .0021, lamp: .75, win: .22, stars: .25, city: .5 },
  night:   { top: col(.0040, .0075, .024), mid: col(.013, .020, .050), low: col(.050, .046, .075), sky: col(.030, .042, .088), bounce: col(.016, .014, .020), sun: col(0, 0, 0), fog: col(.015, .020, .042), mist: .0026, lamp: 1, win: .34, stars: 1, city: 1 },
  deep:    { top: col(.0026, .005, .017), mid: col(.008, .013, .036), low: col(.030, .030, .055), sky: col(.020, .029, .066), bounce: col(.010, .010, .015), sun: col(0, 0, 0), fog: col(.010, .014, .032), mist: .0026, lamp: .8, win: .16, stars: 1, city: .8 },
  sunrise: { top: col(.10, .20, .42), mid: col(.42, .42, .50), low: col(1.5, .82, .45), sky: col(.30, .37, .54), bounce: col(.20, .15, .12), sun: col(3.4, 2.05, 1.15), fog: col(.62, .45, .38), mist: .0011, lamp: 0, win: .04, stars: 0, city: .06 },
  morning: { top: col(.13, .30, .64), mid: col(.42, .56, .74), low: col(1.0, .86, .70), sky: col(.42, .50, .64), bounce: col(.22, .19, .16), sun: col(4.2, 3.2, 2.2), fog: col(.62, .62, .62), mist: .0009, lamp: 0, win: 0, stars: 0, city: 0 },
};

const blank = new THREE.DataTexture(new Uint8Array([0, 0, 0, 255]), 1, 1);
blank.needsUpdate = true;
export const U = {
  uTop: { value: col(0, 0, 0) }, uMid: { value: col(0, 0, 0) }, uLow: { value: col(0, 0, 0) },
  uSky: { value: col(0, 0, 0) }, uBounce: { value: col(0, 0, 0) }, uSun: { value: col(0, 0, 0) }, uFog: { value: col(0, 0, 0) },
  uSunDir: { value: V(0, 1, 0) }, uSunMat: { value: new THREE.Matrix4() }, uSunMap: { value: null },
  uMist: { value: 0 }, uLamp: { value: 1 }, uWin: { value: .3 }, uStars: { value: 0 }, uCity: { value: 1 },
  uWake: { value: 999 },            // lamps are lit up to this x, so they can come on, or go out, in a wave
  uOut: { value: -999 },
  uLamps: { value: null }, uCells: { value: null },
  uEye: { value: V(0, 0, 0) }, uTime: { value: 0 },
  // the photograph being thrown onto the buildings
  uPhoto: { value: blank }, uPMat: { value: new THREE.Matrix4() }, uPFit: { value: new THREE.Vector2(1, 1) },
  uPEye: { value: V(0, 0, 0) }, uPMap: { value: null }, uPOn: { value: 0 }, uPClean: { value: 0 }, uPBreak: { value: 0 },
  // the photograph lying in the wet floor
  uMirror: { value: blank }, uMOn: { value: 0 }, uMCalm: { value: 0 }, uMC: { value: V(0, 0, 0) }, uMR: { value: V(1, 0, 0) }, uMU: { value: V(0, 1, 0) }, uWet: { value: new THREE.Vector4(0, 0, 1, 0) },
};
export function setMood(a, b, k) {
  for (const [u, key] of [['uTop', 'top'], ['uMid', 'mid'], ['uLow', 'low'], ['uSky', 'sky'], ['uBounce', 'bounce'], ['uSun', 'sun'], ['uFog', 'fog']]) U[u].value.copy(a[key]).lerp(b[key], k);
  for (const [u, key] of [['uMist', 'mist'], ['uLamp', 'lamp'], ['uWin', 'win'], ['uStars', 'stars'], ['uCity', 'city']]) U[u].value = a[key] + (b[key] - a[key]) * k;
}

export const COMMON = `
precision highp float;precision highp sampler2D;
uniform vec3 uTop,uMid,uLow,uSky,uBounce,uSun,uFog,uSunDir,uEye,uPEye,uMC,uMR,uMU;
uniform float uMist,uLamp,uWin,uStars,uCity,uWake,uOut,uTime,uPOn,uPClean,uPBreak,uMOn,uMCalm;
uniform mat4 uSunMat,uPMat;uniform vec2 uPFit;uniform vec4 uWet;
uniform sampler2D uSunMap,uPhoto,uPMap,uMirror,uLamps,uCells;
float h1(vec3 p){p=fract(p*vec3(.1031,.1030,.0973));p+=dot(p,p.yzx+33.33);return fract((p.x+p.y)*p.z);}
vec3 lin(vec3 c){return c*c*(c*.305306+.682171)+c*.012523;}
vec3 srgb(vec3 c){return mix(c*12.92,1.055*pow(max(c,1e-5),vec3(1./2.4))-.055,step(.0031308,c));}
vec3 film(vec3 x){x*=1.25;x=(x*(2.51*x+.03))/(x*(2.43*x+.59)+.14);return srgb(clamp(x,0.,1.));}
vec3 skyCol(vec3 d){
  float h=max(d.y,0.);vec2 s=normalize(uSunDir.xz+1e-4);
  float side=pow(.5+.5*dot(normalize(d.xz+1e-4),s),1.6);
  vec3 low=mix(uMid*.9,uLow,side);
  vec3 c=mix(low,uMid,smoothstep(0.,.24,h));return mix(c,uTop,smoothstep(.08,.62,h));
}
// The photograph as light: xyz colour (display space), w how much of it lands here.
vec4 thrown(vec3 w,vec3 n,bool far){
  if(uPOn<.002)return vec4(0.);
  vec4 q=uPMat*vec4(w,1.);if(q.w<.1)return vec4(0.);
  vec2 ndc=q.xy/q.w,uv=ndc/uPFit*.5+.5;
  vec2 e=min(uv,1.-uv);float m=smoothstep(0.,.004,min(e.x,e.y));
  if(m<=0.)return vec4(0.);
  if(!far){
    vec2 s=ndc*.5+.5;float z=q.z/q.w*.5+.5;
    float d=texture2D(uPMap,s).r;
    if(z>d+.00012)return vec4(0.);
    m*=smoothstep(.0,.10,abs(dot(n,normalize(uPEye-w)))+uPClean*.1);
  }
  return vec4(texture2D(uPhoto,uv).rgb,m*uPOn);
}`;

const VERT = `
attribute vec4 color;attribute vec4 _irr;
varying vec3 vW,vN,vC;varying vec2 vK;
void main(){
  vec4 w=modelMatrix*vec4(position,1.);vW=w.xyz;vN=normalize(mat3(modelMatrix)*normal);
  vC=color.rgb*color.rgb;vec3 i=_irr.rgb*_irr.rgb*4.;
  vK=vec2(color.a,clamp(dot(i,vec3(.3,.45,.25))/.95,0.,1.2));
  gl_Position=projectionMatrix*viewMatrix*w;
}`;
const FRAG = `
${COMMON}
varying vec3 vW,vN,vC;varying vec2 vK;
float sunLit(vec3 w,vec3 n){
  vec4 q=uSunMat*vec4(w+n*.22,1.);vec3 s=q.xyz*.5+.5;
  if(max(abs(q.x),abs(q.y))>.995)return 1.;
  float a=0.;const float r=1./2048.;
  for(int i=0;i<4;i++){vec2 o=vec2(float(i&1)-.5,float(i>>1)-.5)*r*1.3;a+=step(s.z-.0007,texture2D(uSunMap,s.xy+o).r);}
  return a*.25;
}
void main(){
  vec3 N=normalize(vN);if(!gl_FrontFacing)N=-N;
  vec3 V=uEye-vW;float dist=length(V);V/=dist;
  vec3 alb=vC;float kind=vK.x,ao=vK.y;
  vec3 light=uSky*ao*(.62+.38*N.y)+uBounce*(.35+.65*ao);
  float sl=dot(uSun,vec3(1.));
  if(sl>.004){float nl=dot(N,uSunDir);if(nl>0.)light+=uSun*nl*sunLit(vW,N);}
  float wet=uWet.w*smoothstep(uWet.z,uWet.z*.7,distance(vW.xz,uWet.xy))*smoothstep(.93,.99,N.y);
  vec3 gloss=vec3(0.);vec3 Nr=N;
  if(wet>0.){
    vec2 p=vW.xz;float a=mix(.030,.0035,uMCalm);
    Nr=normalize(vec3(a*(sin(p.x*1.9+uTime*1.1)+sin(p.y*3.3-uTime*1.5+p.x)+.7*sin(p.x*6.1-uTime*2.1)),1.,a*(cos(p.y*2.3-uTime)+sin(p.x*2.9+p.y*1.3+uTime*1.7)+.7*cos(p.y*7.-uTime*1.9))));
  }
  vec3 R=reflect(-V,Nr);
  // nearby lamps: eight at most, found through a coarse grid
  if(uLamp>.01){
    vec2 g=floor((vW.xz-vec2(-140.,-116.))/10.);
    if(g.x>=0.&&g.y>=0.&&g.x<28.&&g.y<18.){
      for(int k=0;k<2;k++){
        vec4 id=texture2D(uCells,(vec2(g.x*2.+float(k),g.y)+.5)/vec2(56.,18.));
        for(int j=0;j<4;j++){
          float i=id[j];if(i<0.)break;
          vec4 L=texture2D(uLamps,vec2((i+.5)/64.,.5));
          float on=smoothstep(2.,-6.,L.x-uWake)*smoothstep(-6.,2.,L.x-uOut);
          vec3 d=L.xyz-vW;float r2=dot(d,d);float w=max(0.,1.-r2/(L.w*L.w));
          if(w<=0.||on<=0.)continue;
          vec3 ld=d*inversesqrt(r2+.01);
          light+=vec3(1.,.60,.26)*on*w*w*uLamp*max(dot(N,ld)*.86+.14,0.)*9./(1.6+r2*.32);
          if(wet>0.)gloss+=vec3(1.,.58,.24)*on*w*pow(max(dot(R,ld),0.),90.)*1.6*wet;
        }
      }
    }
  }
  vec3 c=alb*light;
  #ifdef CITY
  if(abs(N.y)<.3&&vW.y>0.){
    vec2 t=normalize(vec2(-N.z,N.x)+1e-5);vec2 q=vec2(dot(vW.xz,t)/2.9,vW.y/3.2);
    vec2 id=floor(q),f=fract(q);float h=h1(vec3(id,floor(dot(vW.xz,N.xz)/3.)+7.));
    vec2 aw=fwidth(q);float fade=clamp(1.6-max(aw.x,aw.y)*1.6,0.,1.);
    float box=smoothstep(.20,.20+aw.x,f.x)*smoothstep(.78+aw.x,.78,f.x)*smoothstep(.28,.28+aw.y,f.y)*smoothstep(.76+aw.y,.76,f.y);
    float lit=step(h,.30);vec3 wc=mix(vec3(1.,.55,.22),vec3(.86,.88,1.),step(.235,h))*(.35+h*2.6);
    c=mix(c,c*.35,box*fade*(1.-lit)*uCity*.5);
    c+=wc*uCity*mix(.045,lit*box*.95,fade);
  }
  #endif
  if(kind>.75)c=mix(alb*light,vec3(1.9,1.25,.66),clamp(uLamp*1.4,0.,1.)*smoothstep(2.,-6.,vW.x-uWake)*smoothstep(-6.,2.,vW.x-uOut));
  else if(kind>.25){
    vec3 id=floor((vW+N*.4)/vec3(3.1,3.4,3.1));float h=h1(id+3.);
    vec3 rr=reflect(-V,N);float f=.05+.95*pow(1.-clamp(dot(V,N),0.,1.),5.);
    c=c*.5+f*skyCol(vec3(rr.x,abs(rr.y),rr.z))*clamp(ao*1.6,0.,1.);
    float lit=smoothstep(uWin+.02,uWin-.02,h);
    float cur=.72+.28*sin(dot(vW.xz,vec2(9.,9.)));
    c+=lit*mix(vec3(1.,.50,.18),vec3(1.,.74,.44),h1(id+9.))*(.35+.9*h1(id+5.))*cur*fract(vW.y/3.4+.3);
  }
  if(wet>0.){
    float F=.05+.75*pow(1.-max(dot(V,N),0.),2.2);
    c*=mix(1.,.55,wet);c+=gloss+skyCol(vec3(R.x,abs(R.y),R.z))*F*wet*.5;
    if(uMOn>0.){
      vec3 q=cross(uMR,uMU);float t=dot(uMC-vW,q)/dot(R,q);
      if(t>0.){vec3 h=vW+R*t-uMC;vec2 uv=vec2(dot(h,uMR)/dot(uMR,uMR),dot(h,uMU)/dot(uMU,uMU))*.5+.5;
        vec2 e=min(uv,1.-uv);float m=smoothstep(0.,.02,min(e.x,e.y));
        if(m>0.)c=mix(c,lin(texture2D(uMirror,uv).rgb)*1.15,m*uMOn*wet*clamp(.35+F,0.,.92));}
    }
  }
  float fogK=1.-exp(-dist*uMist*(.35+1.1*exp(-max(vW.y,0.)*.06)));
  float farK=1.-exp(-pow(max(dist-260.,0.)/620.,2.));
  c=mix(c,uFog,fogK);c=mix(c,skyCol(vec3(-V.x,.0,-V.z)),farK);
  vec3 o=film(c);
  vec4 p=thrown(vW,N,false);
  if(p.w>0.){
    vec3 a=min(alb*2.1+.16,1.);float shade=.62+.38*abs(dot(N,normalize(uPEye-vW)));
    vec3 onWall=srgb(clamp(lin(p.rgb)*a*shade*1.35+c*.35,0.,1.));
    o=mix(o,mix(onWall,p.rgb,uPClean),p.w);
  }
  o+=(h1(vec3(gl_FragCoord.xy,fract(uTime)))-.5)/170.;
  gl_FragColor=vec4(o,1.);
}`;
const DOME = `
${COMMON}
varying vec3 d;
void main(){
  vec3 v=normalize(d);vec3 c=skyCol(v);
  float s=max(dot(v,uSunDir),0.);c+=uSun*(pow(s,900.)*6.+pow(s,24.)*.10+pow(s,5.)*.035);
  if(uStars>.01&&v.y>.02){
    vec3 g=v*150.,i=floor(g),f=fract(g)-.5;float h=h1(i);
    float r=length(f-(vec3(h1(i+5.),h1(i+7.),h1(i+11.))-.5)*.5);
    float tw=.65+.35*sin(uTime*(1.+h*3.)+h*60.);
    c+=step(.975,h)*smoothstep(.13,.0,r)*tw*uStars*smoothstep(.02,.35,v.y)*vec3(.75,.82,1.)*.8;
  }
  vec3 o=film(c);vec4 p=thrown(uEye+v*900.,-v,true);o=mix(o,p.rgb,p.w);
  gl_FragColor=vec4(o+(h1(vec3(gl_FragCoord.xy,1.))-.5)/170.,1.);
}`;

export async function loadCampus(url, bytes, onProgress) {
  const r = await fetch(url);
  if (!r.ok) throw new Error(url + ' ' + r.status);
  const parts = []; let n = 0;
  for (const rd = r.body.getReader(); ;) {
    const { done, value } = await rd.read();
    if (done) break;
    parts.push(value); n += value.length; onProgress(Math.min(n / bytes, 1));
  }
  const text = atob(JSON.parse(await new Blob(parts).text()).glb), buf = new Uint8Array(text.length);
  for (let i = 0; i < text.length; i++) buf[i] = text.charCodeAt(i);
  return new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(buf.buffer, '');
}

export function buildWorld(renderer, gltf, lamps, size) {
  const scene = new THREE.Scene();
  const mat = (defines = {}) => new THREE.ShaderMaterial({ uniforms: U, vertexShader: VERT, fragmentShader: FRAG, side: THREE.DoubleSide, defines });
  const solid = mat(), city = mat({ CITY: 1 }), glass = mat();
  glass.transparent = true; glass.fragmentShader = FRAG.replace('gl_FragColor=vec4(o,1.)', 'gl_FragColor=vec4(o,p.w>0.?p.w:.34)');
  const campus = new THREE.Group();
  gltf.scene.updateMatrixWorld(true);
  const meshes = [];
  gltf.scene.traverse(o => { if (o.isMesh) meshes.push(o); });
  for (const m of meshes) {
    const kind = m.name.split('_')[0];
    m.material = kind === 'city' ? city : kind === 'glass' ? glass : solid;
    m.applyMatrix4; campus.add(m);
    m.matrixAutoUpdate = false;
  }
  // meshes keep the world matrices they had inside the file
  gltf.scene.updateMatrixWorld(true);
  scene.add(campus);
  const land = new THREE.Mesh(new THREE.CircleGeometry(3900, 48).rotateX(-Math.PI / 2), new THREE.ShaderMaterial({
    uniforms: U, vertexShader: 'varying vec3 w;void main(){vec4 q=modelMatrix*vec4(position,1.);w=q.xyz;gl_Position=projectionMatrix*viewMatrix*q;}',
    fragmentShader: `${COMMON}varying vec3 w;void main(){vec3 v=w-uEye;float d=length(v);vec3 c=vec3(.16,.17,.11)*(uSky+uSun*max(uSunDir.y,0.)*.8);
      float k=1.-exp(-pow(max(d-260.,0.)/620.,2.));vec3 o=film(mix(c,skyCol(vec3(v.x,0.,v.z)),k));vec4 p=thrown(w,vec3(0.,1.,0.),true);gl_FragColor=vec4(mix(o,p.rgb,p.w),1.);}`,
  }));
  land.position.y = -6; scene.add(land);
  const sky = new THREE.Mesh(new THREE.SphereGeometry(4000, 32, 24), new THREE.ShaderMaterial({
    uniforms: U, side: THREE.BackSide, depthWrite: false,
    vertexShader: 'varying vec3 d;void main(){d=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}', fragmentShader: DOME,
  }));
  sky.frustumCulled = false; sky.renderOrder = -1; scene.add(sky);

  // ---- lamps: a list, and a grid that says which eight are nearest
  const list = new Float32Array(64 * 4), cells = new Float32Array(56 * 18 * 4).fill(-1);
  lamps.forEach((l, i) => list.set([...l, l[1] > 15 ? 13 : 16], i * 4));
  for (let gz = 0; gz < 18; gz++) for (let gx = 0; gx < 28; gx++) {
    const cx = -135 + gx * 10, cz = -111 + gz * 10;
    const near = lamps.map((l, i) => [Math.hypot(Math.max(Math.abs(l[0] - cx) - 5, 0), Math.max(Math.abs(l[2] - cz) - 5, 0)), i]).filter(a => a[0] < 16).sort((a, b) => a[0] - b[0]).slice(0, 8);
    near.forEach(([, i], k) => { cells[(gz * 56 + gx * 2) * 4 + k] = i; });
  }
  const ft = (d, w, h) => { const t = new THREE.DataTexture(d, w, h, THREE.RGBAFormat, THREE.FloatType); t.needsUpdate = true; return t; };
  U.uLamps.value = ft(list, 64, 1); U.uCells.value = ft(cells, 56, 18);
  const lg = new THREE.BufferGeometry().setAttribute('position', new THREE.Float32BufferAttribute(lamps.flat(), 3));
  const halo = new THREE.Points(lg, new THREE.ShaderMaterial({
    uniforms: { ...U, uPx: { value: 1 } }, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending,
    vertexShader: `uniform float uPx,uLamp,uWake,uOut,uPClean;varying float a;void main(){vec4 v=viewMatrix*vec4(position,1.);gl_Position=projectionMatrix*v;gl_Position.z-=.0006*gl_Position.w;
      float on=smoothstep(2.,-6.,position.x-uWake)*smoothstep(-6.,2.,position.x-uOut);float z=max(-v.z,.1);
      a=uLamp*on*smoothstep(1.2,5.,z)*mix(1.,.45,smoothstep(40.,200.,z))*(1.-uPClean);gl_PointSize=clamp(uPx*5.2/z,3.,uPx*.5);}`,
    fragmentShader: 'varying float a;void main(){float r=length(gl_PointCoord-.5)*2.;float g=pow(max(1.-r,0.),2.6)*.55+smoothstep(.16,.0,r)*.8;gl_FragColor=vec4(vec3(1.,.66,.34)*g*a,1.);}',
  }));
  halo.frustumCulled = false; scene.add(halo);

  // ---- depth pictures, for the sun's shadows and for what the thrown photograph can reach
  const depthMat = new THREE.MeshBasicMaterial({ side: THREE.DoubleSide, colorWrite: false });
  const target = s => { const t = new THREE.WebGLRenderTarget(s, s); t.depthTexture = new THREE.DepthTexture(s, s, THREE.UnsignedIntType); t.depthTexture.minFilter = t.depthTexture.magFilter = THREE.NearestFilter; return t; };
  const sunRT = target(size), proRT = target(size);
  U.uSunMap.value = sunRT.depthTexture; U.uPMap.value = proRT.depthTexture;
  const shelf = new THREE.Scene(); shelf.overrideMaterial = depthMat;
  function depth(rt, cam) {
    glass.visible = false; shelf.add(campus);
    renderer.setRenderTarget(rt); renderer.clear(); renderer.render(shelf, cam); renderer.setRenderTarget(null);
    scene.add(campus); glass.visible = true;
  }
  const sunCam = new THREE.OrthographicCamera(-150, 150, 130, -130, 10, 700);
  function aimSun(dir) {
    U.uSunDir.value.copy(dir).normalize();
    sunCam.position.copy(U.uSunDir.value).multiplyScalar(330).add(V(-5, 0, -14)); sunCam.lookAt(-5, 0, -14); sunCam.updateMatrixWorld();
    depth(sunRT, sunCam);
    U.uSunMat.value.multiplyMatrices(sunCam.projectionMatrix, sunCam.matrixWorldInverse);
  }
  function aimPhoto(cam, tex, fitX, fitY) {
    U.uPhoto.value = tex; U.uPFit.value.set(fitX, fitY); U.uPEye.value.copy(cam.position);
    U.uPMat.value.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse);
    depth(proRT, cam);
  }
  return { scene, campus, sky, halo, aimSun, aimPhoto, shelf, depth };
}
