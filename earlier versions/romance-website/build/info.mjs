import fs from'fs';import{NodeIO}from'@gltf-transform/core';import{ALL_EXTENSIONS}from'@gltf-transform/extensions';import{MeshoptDecoder}from'meshoptimizer';
const b=Buffer.from(JSON.parse(fs.readFileSync('../site/campus.json')).glb,'base64');await MeshoptDecoder.ready;
const io=new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({'meshopt.decoder':MeshoptDecoder});
const d=await io.readBinary(b);const pts=[];let tot=0;
for(const n of d.getRoot().listNodes()){const m=n.getMesh();if(!m)continue;const M=n.getWorldMatrix();for(const p of m.listPrimitives()){const P=p.getAttribute('POSITION'),C=p.getAttribute('COLOR_0');const t=p.getIndices().getCount()/3;tot+=t;let mn=[1e9,1e9,1e9],mx=[-1e9,-1e9,-1e9],e=[],c=[],k=[0,0,0];
for(let i=0;i<P.getCount();i++){P.getElement(i,e);const w=[0,1,2].map(j=>M[j]*e[0]+M[4+j]*e[1]+M[8+j]*e[2]+M[12+j]);for(let j=0;j<3;j++){mn[j]=Math.min(mn[j],w[j]);mx[j]=Math.max(mx[j],w[j])}C.getElement(i,c);k[c[3]>.75?2:c[3]>.25?1:0]++;if(c[3]>.75)pts.push(w)}
console.log(n.getName(),t|0,P.getCount(),mn.map(x=>x|0).join(),mx.map(x=>x|0).join(),k.join('/'))}}
console.log('tris',tot);
// cluster
const cl=[];for(const p of pts){let q=cl.find(c=>Math.hypot(c.x/c.n-p[0],c.y/c.n-p[1],c.z/c.n-p[2])<1.3);if(!q){q={x:0,y:0,z:0,n:0};cl.push(q)}q.x+=p[0];q.y+=p[1];q.z+=p[2];q.n++}
const L=cl.map(c=>[c.x/c.n,c.y/c.n,c.z/c.n].map(v=>+v.toFixed(2)));fs.writeFileSync('lamps.json',JSON.stringify(L));console.log(L.length,JSON.stringify(L))
