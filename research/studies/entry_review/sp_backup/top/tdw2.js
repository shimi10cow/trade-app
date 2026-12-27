const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1300,height:900}});const errs=[];p.on('pageerror',e=>errs.push(e.message));
await p.goto('http://localhost:8767/index.html');await p.waitForTimeout(9000);
const rows=await p.$$('#lookList tr');await rows[+process.argv[2]].click();await p.waitForTimeout(3000);
const info=()=>p.evaluate(()=>{const o=objs().filter(o=>o.src==='dw'&&o.chk===S.lookSel.id);return {n:o.length,live:o.filter(x=>!x.no).length,G:!!S.lkG}});
console.log('seeded',await info());
// find a point on screen: first live dw obj
const xy=await p.evaluate(()=>{const G=S.lkG,o=objs().find(o=>o.src==='dw'&&o.chk===S.lookSel.id&&!o.no&&o.note===(process.argv[3]||'5'));const r=document.getElementById('cv').getBoundingClientRect();return {x:r.left+G.tx(o.t1)+10,y:r.top+G.Y(o.p1)-6,t:o.t1,p:o.p1}});
console.log('pt',xy);
await p.mouse.move(xy.x,xy.y);await p.mouse.down();await p.mouse.move(xy.x+30,xy.y+40,{steps:5});await p.mouse.up();await p.waitForTimeout(800);
console.log('after drag',await p.evaluate(()=>{const o=objs().find(o=>o.src==='dw'&&o.note===(process.argv[3]||'5')&&o.chk===S.lookSel.id);return [o.t1,o.p1,S.pick]}));
await p.screenshot({path:'dwe1.png'});
console.log('sel panel', (await p.evaluate(()=>document.getElementById('selBox')?document.getElementById('selBox').innerText:document.body.innerText.match(/テキスト[^\n]*/g)))) ;
// add a point
await p.click('#dwAdd');console.log('flag',await p.evaluate(()=>[S.dwAdd,S.pick]));await p.evaluate(()=>{window._tp=0;const f=dwTap;dwTap=(t,q)=>{_tp++;return f(t,q)};const g=rpTap;rpTap=t=>{const r=g(t);window._rp=r;return r}});const r=await p.evaluate(()=>{const c=document.getElementById('cv').getBoundingClientRect();return {x:c.left+250,y:c.top+250}});await p.mouse.click(r.x,r.y);await p.waitForTimeout(800);
console.log('after add',await info(),await p.evaluate(()=>[window._tp,window._rp,S.dwAdd]));
await p.screenshot({path:'dwe2.png'});console.log('errors',errs);await b.close();})();
