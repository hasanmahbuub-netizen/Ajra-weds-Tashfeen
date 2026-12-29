import{createRequire}from'module';const{chromium}=createRequire('/opt/node-tools/node_modules/x.js')('playwright');import http from'http';import fs from'fs';
const R='/root/site',ty={js:'text/javascript',css:'text/css',html:'text/html',json:'application/json',jpg:'image/jpeg'};const port=8140+Math.floor(Math.random()*50);
const sv=http.createServer((q,s)=>{const f=R+q.url.split('?')[0].replace(/\/$/,'/index.html');try{const b=fs.readFileSync(f);s.setHeader('content-type',ty[f.split('.').pop()]||'');s.end(b)}catch{s.statusCode=404;s.end()}}).listen(port);
const [w,h,ts,out,q]=[+process.argv[2],+process.argv[3],process.argv[4].split(',').map(Number),process.argv[5]||'x',process.argv[6]||'test'];
const b=await chromium.launch({executablePath:'/opt/pw-browsers/chromium-1243/chrome-linux64/chrome',args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
const p=await b.newPage({viewport:{width:w,height:h},deviceScaleFactor:1});await p.route(/fonts\.g/,r=>r.abort());
p.on('console',m=>!/GPU stall|GL Driver|ERR_FAILED|Failed to load/.test(m.text())&&console.log(m.text().slice(0,1800)));p.on('pageerror',e=>console.log('ERR',e.stack));
await p.goto(`http://localhost:${port}/?${q}`);await p.waitForSelector('html.ready',{timeout:140000}).catch(()=>console.log('not ready'));await p.addStyleTag({content:'*{transition:none!important}'});
for(const t of ts){const z=Date.now();await p.evaluate(t=>window.go(t),t);await p.screenshot({path:`/tmp/${out}_${t}.jpg`,quality:85,type:'jpeg'});console.log(t,Date.now()-z)}
await b.close();sv.close();
