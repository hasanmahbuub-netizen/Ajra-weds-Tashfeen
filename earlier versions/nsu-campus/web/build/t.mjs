import{chromium}from'playwright';import http from'http';import fs from'fs';
const PORT=+(process.env.PORT||8123);const R='/tmp/web/site',ty={js:'text/javascript',html:'text/html',json:'application/json',jpg:'image/jpeg',glb:'model/gltf-binary'};
const sv=http.createServer((q,s)=>{const f=R+(q.url=='/'?'/index.html':q.url);try{const b=fs.readFileSync(f);s.setHeader('content-type',ty[f.split('.').pop()]);s.end(b)}catch{s.statusCode=404;s.end()}}).listen(PORT);
const [w,h,mob,...shots]=process.argv.slice(2);
const b=await chromium.launch({executablePath:'/opt/pw-browsers/chromium-1243/chrome-linux64/chrome',args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
const c=await b.newContext({viewport:{width:+w,height:+h},hasTouch:mob=='1',isMobile:mob=='1',reducedMotion:'reduce'});const p=await c.newPage();
p.on('console',m=>m.type()!='log'&&!/GPU stall|GL Driver/.test(m.text())&&console.log(m.type(),m.text().slice(0,900)));p.on('pageerror',e=>console.log('ERR',e.message));
await p.route('https://cdn.jsdelivr.net/npm/**',r=>{const u=r.request().url().replace(/.*\/npm\//,'').replace(/@[\d.]+/,'');r.fulfill({path:'/tmp/web/node_modules/'+u,contentType:'text/javascript'})});
await p.route('https://fonts.*/**',r=>r.abort());
let t=Date.now();await p.goto('http://localhost:'+PORT+'/');await p.waitForFunction(()=>window.campus&&!campus.busy,null,{timeout:200000});console.log('ready ms',Date.now()-t);
for(const s of shots){t=Date.now();
 if(s=='start')await p.waitForTimeout(2500);
 else if(s[0]=='T')await p.evaluate(n=>{campus.startTour();campus.setTour(n)},+s.slice(1)),await p.waitForTimeout(3500);
 else if(s[0]=='P'){const o=await p.evaluate(()=>{const c=campus,out=[];for(const w of c.WALK){c.goWalk(w);const a=[];let ms=performance.now();c.keys.add('KeyW');for(let i=0;i<600;i++){c.walk(1/60);if(i%100==99)a.push(c.feet.toArray().map(x=>+x.toFixed(1)).join(' '))}c.keys.clear();out.push(w.name+' '+((performance.now()-ms)/600).toFixed(2)+'ms: '+a.join(' | '))}return out});console.log(o.join('\n'));await p.waitForTimeout(1500)}
 else if(s[0]=='K'){await p.focus('#view');for(let i=0;i<3;i++){await p.keyboard.down('KeyW');await p.waitForTimeout(+s.slice(1)*333);console.log(JSON.stringify(await p.evaluate(()=>campus.feet.toArray().map(x=>+x.toFixed(2)))))}await p.keyboard.up('KeyW');await p.waitForTimeout(800)}
 else await p.evaluate(n=>{const l=[...campus.ABOVE,...campus.WALK].find(x=>x.name.startsWith(n));(campus.WALK.includes(l)?campus.goWalk:campus.goAbove)(l)},s),await p.waitForTimeout(500),await p.waitForFunction(()=>!campus.busy,null,{timeout:120000}),await p.waitForTimeout(1500);
 await p.screenshot({path:`/tmp/w/s_${mob}_${s.replace(/\W/g,'')}.jpg`,type:'jpeg',quality:88});
 console.log(s,Date.now()-t,JSON.stringify(await p.evaluate(()=>[campus.feet.toArray().map(x=>+x.toFixed(2)),campus.draws.triangles,campus.draws.calls])))}
await b.close();sv.close()
