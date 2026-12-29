const {chromium}=require('/opt/node-tools/node_modules/playwright');(async()=>{const b=await chromium.launch();
for(const [n,w,h] of [['w',1280,720],['m',390,844]]){const p=await b.newPage({viewport:{width:w,height:h}});p.on('console',c=>c.text().includes('404')||console.log(c.type(),c.text().slice(0,160)));p.on('pageerror',e=>console.log('ERR',e.message));
await p.goto('http://127.0.0.1:8771/#test');await p.waitForFunction("window.film&&film.get().stills>100",null,{timeout:40000});await p.waitForTimeout(2500);
let i=0;for(const [x,u] of [[306,0],[308,.12],[308,.35],[308,1],[308,1.5],[308,2],[308,3.4],[308,5],[308,6.6],[415,2],[668,3],[584,2]]){await p.evaluate(`film.go(${x},${u})`);await p.waitForTimeout(1600);await p.screenshot({path:`/tmp/z${n}${String(i++).padStart(2,'0')}.jpg`,type:'jpeg'})}
await p.close()}
await b.close()})()
