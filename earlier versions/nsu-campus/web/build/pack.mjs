import fs from'fs';import{Document,NodeIO}from'@gltf-transform/core';import{ALL_EXTENSIONS}from'@gltf-transform/extensions';import{meshopt}from'@gltf-transform/functions';import{MeshoptEncoder}from'meshoptimizer';
const D='/tmp/w/raw/',d=new Document(),b=d.createBuffer(),sc=d.createScene();const R=(n,T)=>{const x=fs.readFileSync(D+n);return new T(x.buffer.slice(x.byteOffset,x.byteOffset+x.length))};
const mt=d.createMaterial('m');
for(const n of JSON.parse(fs.readFileSync(D+'list.json'))){const A=(k,T,t,z)=>d.createAccessor().setBuffer(b).setType(t).setArray(R(n+'.'+k,T)).setNormalized(!!z);
const p=d.createPrimitive().setMaterial(mt).setIndices(A('f',Uint32Array,'SCALAR')).setAttribute('POSITION',A('p',Float32Array,'VEC3')).setAttribute('NORMAL',A('n',Float32Array,'VEC3')).setAttribute('COLOR_0',A('c',Uint8Array,'VEC4',1)).setAttribute('_IRR',A('i',Uint8Array,'VEC4',1));
sc.addChild(d.createNode(n).setMesh(d.createMesh(n).addPrimitive(p)))}
await MeshoptEncoder.ready;
await d.transform(meshopt({encoder:MeshoptEncoder,level:'high',quantizePosition:16,quantizeNormal:8}));
const io=new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({'meshopt.encoder':MeshoptEncoder});
fs.mkdirSync('site',{recursive:true});await io.write('site/campus.glb',d);console.log(fs.statSync('site/campus.glb').size/1e6,d.getRoot().listNodes().map(n=>n.getName()).length)
