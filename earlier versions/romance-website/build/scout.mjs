import{createRequire}from'module';const{chromium}=createRequire('/opt/node-tools/node_modules/x.js')('playwright');import http from'http';import fs from'fs';
const R='/root/site',ty={js:'text/javascript',html:'text/html',json:'application/json',jpg:'image/jpeg'};
const sv=http.createServer((q,s)=>{const f=R+q.url.split('?')[0];try{const b=fs.readFileSync(f);s.setHeader('content-type',ty[f.split('.').pop()]);s.end(b)}catch{s.statusCode=404;s.end()}}).listen(8130);
const b=await chromium.launch({executablePath:'/opt/pw-browsers/chromium-1243/chrome-linux64/chrome',args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
const p=await b.newPage();p.on('console',m=>m.type()!='log'&&!/GPU stall|GL Driver/.test(m.text())&&console.log(m.text().slice(0,1500)));p.on('pageerror',e=>console.log('ERR',e.message));
await p.goto('http://localhost:8130/scout.html');await p.waitForFunction(()=>window.ok,null,{timeout:120000});
const S=JSON.parse(fs.readFileSync(process.argv[2]));let i=0;for(const o of S){const u=await p.evaluate(o=>shot(o),o);fs.writeFileSync(`/tmp/sc${i++}.jpg`,Buffer.from(u.split(',')[1],'base64'))}
await b.close();sv.close();
