const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1300,height:800}});const errs=[];p.on('console',m=>{if(m.text().startsWith('DBG'))console.log(m.text())});p.on('pageerror',e=>errs.push(e.message));
await p.goto('http://localhost:8766/index.html');await p.waitForTimeout(5000);
const rows=await p.$$('#lookList tr');let k=-1;for(let i=0;i<rows.length;i++){if((await rows[i].textContent()).includes('割れた後')){k=i;break;}}
await rows[k].click();await p.waitForTimeout(2500);
const v=await p.evaluate(()=>S.lkVis.map(v=>[v.q.n,v.x1,v.y1,v.xb,v.yb]));const cv=await p.$('#cv');const bb=await cv.boundingBox();const L=v.find(z=>z[0]===2);
await p.mouse.click(bb.x+(L[1]+L[3])/2,bb.y+(L[2]+L[4])/2);await p.waitForTimeout(800);
const g=()=>p.evaluate(()=>{const o=objs().find(o=>o.chk);return o&&[o.t1,o.p1,o.t2,o.p2]});console.log('took',await g(),'h',JSON.stringify(await p.evaluate(()=>{const o=objs().find(o=>o.chk),G=S.lkG;return [G.tx(o.t2),G.Y(o.p2)]})));
const h=await p.evaluate(()=>{const o=objs().find(o=>o.chk),G=S.lkG;return [G.tx(o.t2),G.Y(o.p2)]});
await p.mouse.move(bb.x+h[0],bb.y+h[1]-41);await p.mouse.down();for(let i=1;i<=10;i++){await p.mouse.move(bb.x+h[0]-8*i,bb.y+h[1]-41+3*i);await p.waitForTimeout(30);}await p.mouse.up();await p.waitForTimeout(1200);
console.log('dragged',await g(),'objs',await p.evaluate(()=>objs().length));await p.screenshot({path:'u5.png'});console.log('errors',errs);await b.close();})();
