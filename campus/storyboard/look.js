// The first painted campus, NSU_Campus_Painted_v8, in exactly the look of the artifact "NSU campus in 3D".
// Sun, sky, materials and ground are copied word for word from earlier versions/nsu-campus/web/app.js.
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import { MeshBVH, acceleratedRaycast } from 'bvh';
export const V = (x, y, z) => new THREE.Vector3(x, y, z);
export const renderer = new THREE.WebGLRenderer({ canvas: document.getElementById('view'), antialias: true, powerPreference: 'high-performance' });
const sunDir = V(-0.7410, 0.6409, 0.2003).normalize();
const SKY = `
vec3 skyColor(float h){
  vec3 a=vec3(.80,.86,.90),b=vec3(.42,.63,.86),c=vec3(.13,.32,.68);
  h=max(h,0.);
  return 1.15*(h<.14?mix(a,b,h/.14):mix(b,c,min((h-.14)/.41,1.)));
}`;
const GRADE = 'vec3 grade(vec3 c){return .18*pow(max(c,0.)*1.057/.18,vec3(CONTRAST));}';


renderer.toneMapping = THREE.AgXToneMapping;
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFShadowMap;



export const scene = new THREE.Scene();
export const camera = new THREE.PerspectiveCamera(40, 1, 1, 6000);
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
addSun(150, 130, 300, .06, -.0004);
const suns = scene.children.filter((o) => o.isDirectionalLight), near = suns[2];
near.shadow.mapSize.set(1024, 1024); near.shadow.radius = 2; near.shadow.bias = -.0015; near.shadow.normalBias = .012;
/** The small shadow follows the two of them. */
export function shade(at, r = 5) { near.target.position.copy(at); near.position.copy(at).addScaledVector(sunDir, 30); Object.assign(near.shadow.camera, { left: -r, right: r, top: r, bottom: -r, near: 5, far: 45 }); near.shadow.camera.updateProjectionMatrix(); near.target.updateMatrixWorld(); near.updateMatrixWorld(); }
suns.forEach((l, i) => { l.shadow.autoUpdate = i === 2; });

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
        vec3 c2=vDirectionalShadowCoord[2].xyz;if(max(abs(c2.x-.5),abs(c2.y-.5))<.495&&c2.z<1.){sh=directionalLightShadows[2];lit*=getShadow(directionalShadowMap[2],sh.shadowMapSize,sh.shadowIntensity,sh.shadowBias,sh.shadowRadius,vDirectionalShadowCoord[2]);}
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
// The pair, painted with the same sun, the same shadows and the same film curve as the campus.
export function painted(from) {
  const m = new THREE.MeshLambertMaterial({ map: from.map ?? null, color: from.color, transparent: from.transparent, alphaTest: from.alphaTest, side: from.side, depthWrite: from.depthWrite });
  m.defines = { CONTRAST: '1.16' }; m.customProgramCacheKey = () => 'pair';
  m.onBeforeCompile = (s) => { s.fragmentShader = s.fragmentShader
    .replace('#include <common>', `#include <common>\n${SKY}${GRADE}`)
    .replace('#include <lights_fragment_maps>', `vec3 c0=vDirectionalShadowCoord[0].xyz;DirectionalLightShadow sh=directionalLightShadows[0];float lit=1.;
      if(c0.z<1.)lit=getShadow(directionalShadowMap[0],sh.shadowMapSize,sh.shadowIntensity,sh.shadowBias,sh.shadowRadius,vDirectionalShadowCoord[0]);
      vec3 c2=vDirectionalShadowCoord[2].xyz;if(max(abs(c2.x-.5),abs(c2.y-.5))<.495&&c2.z<1.){sh=directionalLightShadows[2];lit*=getShadow(directionalShadowMap[2],sh.shadowMapSize,sh.shadowIntensity,sh.shadowBias,sh.shadowRadius,vDirectionalShadowCoord[2]);}
      reflectedLight.directDiffuse=diffuseColor.rgb*RECIPROCAL_PI*directionalLights[0].color*max(dot(normal,directionalLights[0].direction),0.)*lit;`)
    .replace('#include <opaque_fragment>', `vec3 up=(viewMatrix*vec4(0.,1.,0.,0.)).xyz;outgoingLight+=diffuseColor.rgb*mix(vec3(.42,.36,.31),vec3(.62,.70,.82),dot(normal,up)*.5+.5);outgoingLight=grade(outgoingLight);
      #include <opaque_fragment>`); };
  return m;
}
const solid = campusMaterial();
const mats = { campus: solid, city: solid, glass: campusMaterial({ opacity: .5 }) };


export const solids = [], ray = new THREE.Raycaster(); ray.firstHitOnly = true;
export function cast(o, d, far = 400) { ray.set(o, d); ray.near = 0; ray.far = far; return ray.intersectObjects(solids, false)[0]; }
export const ground = (x, y, z) => { const h = cast(V(x, y, z), V(0, -1, 0)); return h ? h.point.y : null; };
/** Same framing as in the artifact, opened up on an upright phone. */
export function setLens(mm, tall = 1.45) { const a = camera.aspect, h = 36 / mm / 2, wide = 16 / 9, half = a > wide ? h / a : h / wide * (a < 1 ? tall : 1); camera.fov = Math.min(2 * Math.atan(half) * 180 / Math.PI, 84); }
export async function open() {
  const text = atob((await (await fetch('/nsu/campus.json')).json()).glb), bytes = Uint8Array.from(text, (c) => c.charCodeAt(0));
  const gltf = await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(bytes.buffer, ''), meshes = [];
  gltf.scene.traverse((o) => { if (o.isMesh) meshes.push(o); });
  for (const m of meshes) { const kind = m.name.split('_')[0]; m.material = mats[kind]; m.castShadow = kind !== 'glass'; m.receiveShadow = false; m.matrixAutoUpdate = false; m.updateMatrix(); }
  scene.add(gltf.scene); gltf.scene.updateMatrixWorld(true);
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
  for (const m of meshes) if (!m.name.startsWith('city')) { m.geometry.boundsTree = new MeshBVH(m.geometry); m.raycast = acceleratedRaycast; solids.push(m); }
  suns[0].shadow.needsUpdate = suns[1].shadow.needsUpdate = true; camera.updateMatrixWorld(); renderer.render(scene, camera);
  for (const m of meshes) m.castShadow = false;   // from now on only the pair is drawn into the small shadow
}
export { THREE, SKY, GRADE, sky };
