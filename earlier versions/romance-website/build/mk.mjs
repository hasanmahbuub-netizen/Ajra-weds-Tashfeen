import fs from'fs';const s=await import('/root/site/story.js?'+Date.now());
const ev={e1:1.7,c1:1.6,c2:1.6,w1:1.5,w2:1.5,m1:1.6,m2:1.6,s1:1.5,s2:1.5,b1:1,b2:1,p0:1.9,pn:2,pd:1.35,r1:2,r2:2.2,r3:.6},md={e1:'dusk',pd:'day',r1:'night',r2:'night',r3:'sunrise'};
const N=['c1','c2','w1','w2','m1','m2','s1','s2'];
fs.writeFileSync('/root/b/final.json',JSON.stringify({photos:s.PANELS.map(q=>({f:fs.existsSync(`/root/site/photos/${q.f}.jpg`)?`/root/site/photos/${q.f}.jpg`:null,c:q.c,n:q.n,h:q.h,k:q.f=='p23'?1.6:Math.abs(q.c[2])>12?.5:.45,only:q.f=='p23'?['c1','c2']:Math.abs(q.c[2])>12?N:['b1','b2']})),shots:process.argv[2].split(',').map(n=>s.PLATES.find(p=>p.n==n)).map(p=>({name:p.n,m:md[p.n]||'blue',p:p.p,l:p.l,f:p.f,a:p.a2||1,w:p.a2?1240:1600,ev:ev[p.n]}))},null,0));
