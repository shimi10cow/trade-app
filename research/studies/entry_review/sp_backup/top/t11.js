const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1300,height:800}});const errs=[];p.on('pageerror',e=>errs.push(e.message));p.on('console',m=>{if(m.type()==='error')errs.push(m.text())});
await p.goto('http://localhost:8766/index.html');await p.waitForTimeout(5000);
const rows=await p.$$('#lookList tr');let k=-1;for(let i=0;i<rows.length;i++){if((await rows[i].textContent()).includes('2010-03-0')){k=i;break;}}
await rows[k].click();await p.waitForTimeout(2500);
const n0=await p.evaluate(()=>objs().length);
const cv=await p.$('canvas');const bb=await cv.boundingBox();
// draw a new trend line
const tools=await p.$$('.tools button, #tools button');console.log('tools',tools.length);
await p.evaluate(()=>{const b=[...document.querySelectorAll('button')].find(x=>x.textContent.trim()==='／');b&&b.click();});
await p.mouse.move(bb.x+300,bb.y+300);await p.mouse.down();await p.mouse.move(bb.x+500,bb.y+200,{steps:5});await p.mouse.up();await p.waitForTimeout(500);
await p.mouse.click(bb.x+300,bb.y+300);await p.waitForTimeout(200);await p.mouse.click(bb.x+500,bb.y+200);await p.waitForTimeout(500);
const n1=await p.evaluate(()=>objs().length);
const last=await p.evaluate(()=>{const o=objs();return o.slice(-2).map(x=>({type:x.type,chk:x.chk,rt:x.rt,at:x.at}))});
// tap numbered line
const v=await p.evaluate(()=>S.lkVis&&S.lkVis.map(v=>[v.x1,v.y1,v.x2,v.y2,v.q.n]));
console.log('objs',n0,n1,JSON.stringify(last),'vis',JSON.stringify(v),'sel',await p.evaluate(()=>S.lookSel.id),'errs',errs);
await p.screenshot({path:'u7.png'});await b.close();})();
