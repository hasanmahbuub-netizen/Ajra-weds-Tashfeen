// sound and end-of-page check
import P from 'puppeteer-core';
const b=await P.launch({executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',headless:true,args:['--use-angle=metal','--enable-gpu','--mute-audio']});
const p=await b.newPage();p.on('pageerror',e=>console.log('ERR',e.message));p.on('console',m=>m.type()=='error'&&console.log('CON',m.text()));
await p.setViewport({width:1440,height:900});await p.goto('http://127.0.0.1:8765/#test');await p.waitForFunction('window.film&&film.get().loaded>0',{timeout:30000});
await p.click('#sound');for(const f of [20,150,240,470,800,975,1100,1300]){await p.evaluate(f=>film.go(f),f);await new Promise(r=>setTimeout(r,700))}
console.log('sound',await p.$eval('#sound',e=>e.getAttribute('aria-pressed')));
await p.evaluate(()=>scrollTo(0,1e6));await new Promise(r=>setTimeout(r,3000));await p.screenshot({path:'shots/end.jpg',type:'jpeg',quality:85});
console.log('end',await p.evaluate(()=>[document.querySelector('#note').className,document.querySelector('#photo').className,document.querySelector('#again').hidden].join()));await p.click('#again');await new Promise(r=>setTimeout(r,1500));console.log('again',await p.evaluate(()=>scrollY+' '+JSON.stringify(film.get())));await b.close();
