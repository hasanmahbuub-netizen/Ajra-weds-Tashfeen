// The campus: loading it, lighting it at any hour, and putting photographs into its light.
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';

export const V = (x, y, z) => new THREE.Vector3(x, y, z);
const col = (r, g, b) => new THREE.Color().setRGB(r, g, b);

// Hours of the night. Colours are linear light. The story blends from one to the next.
export const MOODS = {
  dawn:   { top: col(.20, .36, .86), mid: col(.62, .55, .80), low: col(1.15, .74, .55), sky: col(.50, .47, .62), bounce: col(.30, .21, .19), sun: col(3.0, 1.95, 1.35), fog: col(.80, .60, .60), mist: .0010, lamp: .2, win: .12, city: .1 },
  gold:   { top: col(.16, .22, .72), mid: col(.60, .32, .60), low: col(1.35, .62, .26), sky: col(.44, .33, .44), bounce: col(.34, .19, .14), sun: col(3.5, 1.85, .95), fog: col(.95, .50, .36), mist: .0011, lamp: .25, win: .16, city: .15 },
  dusk:   { top: col(.045, .035, .22), mid: col(.30, .085, .42), low: col(1.05, .30, .24), sky: col(.20, .12, .25), bounce: col(.17, .085, .08), sun: col(0, 0, 0), fog: col(.42, .15, .27), mist: .0014, lamp: .85, win: .36, city: .8 },
  // inside the bridge the light is close and warm
  inside: { top: col(.045, .035, .22), mid: col(.30, .085, .42), low: col(1.05, .30, .24), sky: col(.17, .095, .11), bounce: col(.11, .055, .05), sun: col(0, 0, 0), fog: col(.30, .13, .17), mist: .001, lamp: .45, win: .36, city: .9 },
  night:  { top: col(.006, .014, .075), mid: col(.016, .038, .15), low: col(.05, .075, .24), sky: col(.075, .085, .17), bounce: col(.075, .05, .04), sun: col(0, 0, 0), fog: col(.022, .034, .10), mist: .0018, lamp: 1, win: .36, city: 1 },
};

const blank = new THREE.DataTexture(new Uint8Array([0, 0, 0, 255]), 1, 1);
blank.needsUpdate = true;
export const U = {
  uTop: { value: col(0, 0, 0) }, uMid: { value: col(0, 0, 0) }, uLow: { value: col(0, 0, 0) },
  uSky: { value: col(0, 0, 0) }, uBounce: { value: col(0, 0, 0) }, uSun: { value: col(0, 0, 0) }, uFog: { value: col(0, 0, 0) },
  uSunDir: { value: V(0, 1, 0) }, uSunMat: { value: new THREE.Matrix4() }, uSunMap: { value: null },
  uMist: { value: 0 }, uLamp: { value: 1 }, uWin: { value: .3 }, uCity: { value: 1 },
  uWake: { value: 999 },            // lamps are lit up to this x, so they can come on, or go out, in a wave
  uOut: { value: -999 },
  uLamps: { value: null }, uCells: { value: null },
  uEye: { value: V(0, 0, 0) }, uTime: { value: 0 },
  // the photograph being thrown onto the buildings
  uPhoto: { value: blank }, uPMat: { value: new THREE.Matrix4() }, uPFit: { value: new THREE.Vector2(1, 1) },
  uPEye: { value: V(0, 0, 0) }, uPMap: { value: null }, uPOn: { value: 0 }, uPClean: { value: 0 }, uPBreak: { value: 0 }, uPSweep: { value: 1 },
  // two path-traced renders, each seen from where it was made, laid over the real-time campus
  uT0: { value: blank }, uD0: { value: null }, uM0: { value: new THREE.Matrix4() }, uE0: { value: V(0, 0, 0) }, uW0: { value: 0 }, uB0: { value: new THREE.Vector2(.0001, 0) },
  uT1: { value: blank }, uD1: { value: null }, uM1: { value: new THREE.Matrix4() }, uE1: { value: V(0, 0, 0) }, uW1: { value: 0 }, uB1: { value: new THREE.Vector2(.0001, 0) },
  // the painted skies: the one overhead and the one arriving, with the direction every stroke flows
  uS0: { value: blank }, uS1: { value: blank }, uF0: { value: blank }, uF1: { value: blank }, uSk: { value: 0 }, uSkyDim: { value: 1 }, uLift: { value: 0 }, uHole: { value: new THREE.Vector4(0, 1, 0, 0) },
  uRip: { value: 1 }, uTexel: { value: 1.4 / 2048 }, uDim: { value: 1 },
  // the photograph lying in the wet floor
  uMirror: { value: blank }, uMOn: { value: 0 }, uMCalm: { value: 0 }, uMC: { value: V(0, 0, 0) }, uMR: { value: V(1, 0, 0) }, uMU: { value: V(0, 1, 0) }, uWet: { value: new THREE.Vector4(0, 0, 1, 0) },
};
export function setMood(a, b, k) {
  for (const [u, key] of [['uTop', 'top'], ['uMid', 'mid'], ['uLow', 'low'], ['uSky', 'sky'], ['uBounce', 'bounce'], ['uSun', 'sun'], ['uFog', 'fog']]) U[u].value.copy(a[key]).lerp(b[key], k);
  for (const [u, key] of [['uMist', 'mist'], ['uLamp', 'lamp'], ['uWin', 'win'], ['uCity', 'city']]) U[u].value = a[key] + (b[key] - a[key]) * k;
}

export const COMMON = `
precision highp float;precision highp sampler2D;
uniform vec3 uTop,uMid,uLow,uSky,uBounce,uSun,uFog,uSunDir,uEye,uPEye,uMC,uMR,uMU;
uniform float uMist,uLamp,uWin,uCity,uWake,uOut,uTime,uPOn,uPClean,uPBreak,uMOn,uMCalm;
uniform mat4 uSunMat,uPMat;uniform vec2 uPFit;uniform vec4 uWet;
uniform float uDim,uPSweep,uW0,uW1,uRip,uTexel;uniform mat4 uM0,uM1;uniform vec3 uE0,uE1;uniform vec2 uB0,uB1;uniform sampler2D uT0,uT1,uD0,uD1;
uniform sampler2D uSunMap,uPhoto,uPMap,uMirror,uLamps,uCells;
uniform sampler2D uS0,uS1,uF0,uF1;uniform float uSk,uSkyDim,uLift;uniform vec4 uHole;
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
// Where a direction falls on the painting (north in the middle, straight up at the top).
vec2 onSky(vec3 v){return vec2(atan(v.x,-v.z)/6.2831853+.5+(v.y<0.?.11*(1.-exp(v.y*9.)):0.),clamp(1.-(90.-asin(clamp(abs(v.y),0.,1.))*57.29578)/100.,.002,.998));}
vec2 fold(vec2 p){return vec2(p.x,abs(fract(p.y*.5)*2.-1.)*.86+.12);}   // repeats without a seam
vec3 still(vec2 p){return mix(texture2D(uS0,p).rgb,texture2D(uS1,p).rgb,uSk);}
vec3 flow(sampler2D s,sampler2D f,vec2 p,float T){
  vec2 d=(texture2D(f,p).xy*2.-1.)*vec2(.0075,.027);float a=fract(T),b=fract(T+.5);
  return mix(texture2D(s,p+d*(.5-a)).rgb,texture2D(s,p+d*(.5-b)).rgb,abs(a*2.-1.));
}
// The living painting: strokes move along themselves, and one sky is painted over the other.
vec3 painting(vec3 v){
  vec2 p=onSky(v);float T=uTime*.055;vec3 a=vec3(0.),b=a;
  if(uSk<.999)a=flow(uS0,uF0,p,T);if(uSk>.001)b=flow(uS1,uF1,p,T);
  float n=dot(uSk<.5?a:b,vec3(.4));n=fract(n*3.);
  vec3 c=mix(a,b,smoothstep(0.,1.,clamp(uSk*1.6-n*.6,0.,1.)));
  vec3 g=still(fold(p*vec2(7.,5.)));                                   // finer bristles close up
  return c*(1.+(dot(g,vec3(.333))-dot(still(fold(p*vec2(7.,5.)+.004)),vec3(.333)))*.55);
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
  return vec4(texture2D(uPhoto,uv).rgb,m*smoothstep(-.1,.0,uPSweep*1.12-length(uv-vec2(.5,.42))));
}
// One render: its colour where this point could be seen from its camera, and how sure we are.
vec4 seen(sampler2D t,sampler2D dm,mat4 M,vec3 eye,vec2 nf,vec3 w,vec3 n,bool far,vec2 rip){
  vec4 q=M*vec4(w,1.);if(q.w<.05)return vec4(0.);
  vec2 uv=q.xy/q.w*.5+.5,e=min(uv,1.-uv);float m=smoothstep(0.,.03,min(e.x,e.y));if(m<=0.)return vec4(0.);
  float A=2.*nf.x*nf.y,S=nf.y+nf.x,D=nf.y-nf.x;
  if(far){float d=texture2D(dm,uv).r;m*=step(.99999,max(d,max(texture2D(dm,uv+uTexel).r,texture2D(dm,uv-uTexel).r)));}
  else{
    // the nearest of five neighbours in depth, so a one-pixel edge never opens a crack
    float c=max(abs(dot(n,normalize(eye-w))),.12),bias=.05+q.w*(.0022/c+.0015),g=1e9;
    for(int i=0;i<5;i++){vec2 o=i==0?vec2(0.):vec2(i<3?1.:-1.,(i&1)==0?1.:-1.)*uTexel;float d=texture2D(dm,uv+o).r;g=min(g,q.w-A/(S-(d*2.-1.)*D));}
    m*=smoothstep(bias*2.,bias,g);
  }
  return vec4(texture2D(t,uv+rip).rgb,m);
}
vec4 render(vec3 w,vec3 n,bool far,vec2 rip){
  vec4 a=vec4(0.),b=vec4(0.);
  if(uW0>.001)a=seen(uT0,uD0,uM0,uE0,uB0,w,n,far,rip);
  if(uW1>.001)b=seen(uT1,uD1,uM1,uE1,uB1,w,n,far,rip);
  float x=a.w*uW0,y=b.w*uW1;if(x+y<.0005)return vec4(0.);
  return vec4((a.rgb*x+b.rgb*y)/(x+y),max(a.w*smoothstep(0.,.10,uW0),b.w*smoothstep(0.,.10,uW1)));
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
varying vec3 vW,vN,vC;varying vec2 vK;float cover=0.;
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
  if(vC.g>vC.r*1.12&&vC.g>vC.b*1.25&&(N.y<.97||vW.y>1.5)){float q=h1(floor(vW/vec3(7.,40.,7.)));vec3 f=q<.4?vec3(.85,.24,.20):q<.72?vec3(.86,.34,.46):vec3(.55,.36,.78);alb=f*(.35+vC.g*2.2);}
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
  c=mix(c,uFog,fogK);
  vec3 o=mix(film(c),still(onSky(-V))*uSkyDim,max(farK,uLift));
  if(uW0+uW1>.001){
    vec2 rip=vec2(0.);
    if(N.y>.9&&uRip>0.){float g=uRip*smoothstep(26.,3.,dist)*.0016;vec2 q=vW.xz;
      rip=g*vec2(sin(q.x*3.1+uTime*1.3+sin(q.y*2.3-uTime*.9))+.6*sin(q.y*7.3-uTime*2.1),cos(q.y*3.7-uTime*1.1+q.x)+.6*sin(q.x*6.1+uTime*1.7));}
    vec4 r=render(vW,N,false,rip);r.w*=1.-uLift;o=mix(o,r.rgb,r.w);cover=r.w;
    // the hanging photograph, lying in the wet floor of the lower court
    if(uMOn>0.&&N.y>.9&&vW.y<-3.2){
      vec2 q=vW.xz;float a=mix(.020,.006,uMCalm);
      vec3 M=normalize(vec3(a*(sin(q.x*2.3+uTime*1.1)+.6*sin(q.y*4.1-uTime*1.7+q.x)+.4*sin(q.x*9.-uTime*2.6)),1.,a*(cos(q.y*2.7-uTime*.9)+.6*sin(q.x*3.7+q.y+uTime*1.4))));
      vec3 R=reflect(-V,M),k=normalize(cross(uMR,uMU));float t=dot(uMC-vW,k)/dot(R,k);
      if(t>0.){vec3 h=vW+R*t-uMC;vec2 uv=vec2(dot(h,uMR)/dot(uMR,uMR),dot(h,uMU)/dot(uMU,uMU))*.5+.5,e=min(uv,1.-uv);
        float m=smoothstep(.0,.07,min(e.x,e.y)-.02*sin(uv.x*41.)*sin(uv.y*37.))*uMOn*mix(.84,.95,pow(1.-max(dot(V,N),0.),2.));
        o=mix(o,texture2D(uMirror,uv).rgb*(.92+.28*dot(o,vec3(.6))),m);}
    }
  }
  vec4 p=thrown(vW,N,true);
  if(p.w>0.){
    vec3 a=min(alb*2.1+.16,1.);float shade=.62+.38*abs(dot(N,normalize(uPEye-vW)));
    vec3 onWall=srgb(clamp(lin(p.rgb)*a*shade*1.35+c*.35,0.,1.));
    o=mix(o,mix(onWall,p.rgb,uPClean),p.w);
  }
  o*=uDim*mix(1.,uSkyDim,.35);o+=(h1(vec3(gl_FragCoord.xy,fract(uTime)))-.5)/170.;
  gl_FragColor=vec4(o,1.);
}`;
const DOME = `
${COMMON}
varying vec3 d;
void main(){vec3 v=normalize(d);gl_FragColor=vec4(painting(v)*uSkyDim*(1.-uHole.w*smoothstep(.86,.975,dot(v,uHole.xyz)))+(h1(vec3(gl_FragCoord.xy,1.))-.5)/170.,1.);}`;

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
  glass.transparent = true; glass.fragmentShader = FRAG.replace('gl_FragColor=vec4(o,1.)', 'gl_FragColor=vec4(o,p.w>0.?p.w:mix(.34,1.,min(uW0+uW1,1.)*cover))');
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
      float k=1.-exp(-pow(max(d-260.,0.)/620.,2.));vec3 o=mix(film(c),still(onSky(v/d))*uSkyDim,max(k,uLift));vec4 r=render(w,vec3(0.,1.,0.),true,vec2(0.));o=mix(o,r.rgb,r.w);vec4 p=thrown(w,vec3(0.,1.,0.),true);gl_FragColor=vec4(mix(o,p.rgb,p.w)*uDim,1.);}`,
  }));
  land.position.y = -6; scene.add(land);
  const sky = new THREE.Mesh(new THREE.SphereGeometry(4000, 32, 24), new THREE.ShaderMaterial({
    uniforms: U, side: THREE.BackSide, depthWrite: false,
    vertexShader: 'varying vec3 d;void main(){d=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}', fragmentShader: DOME,
  }));
  sky.frustumCulled = false; sky.renderOrder = 5; scene.add(sky);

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
  const api = {};
  function depth(rt, cam, seeGlass) {
    const v = campus.visible; campus.visible = true; glass.visible = !!seeGlass; shelf.add(campus);
    renderer.setRenderTarget(rt); renderer.clear(); renderer.render(shelf, cam); renderer.setRenderTarget(null);
    scene.add(campus); glass.visible = true; campus.visible = v;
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
  U.uTexel.value = 1.4 / size;
  const plateRT = [target(size), target(size)];
  U.uD0.value = plateRT[0].depthTexture; U.uD1.value = plateRT[1].depthTexture;
  function aimPlate(i, p) {
    U['uT' + i].value = p.tex; U['uE' + i].value.copy(p.cam.position); U['uB' + i].value.set(p.cam.near, p.cam.far);
    U['uM' + i].value.multiplyMatrices(p.cam.projectionMatrix, p.cam.matrixWorldInverse);
    depth(plateRT[i], p.cam, true);
  }
  return Object.assign(api, { aimPlate, land, scene, campus, sky, halo, aimSun, aimPhoto, shelf, depth });
}
