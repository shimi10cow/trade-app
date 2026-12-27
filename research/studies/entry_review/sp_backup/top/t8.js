const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1300,height:800}});const errs=[];p.on('pageerror',e=>errs.push(e.message));
await p.goto('http://localhost:8766/index.html');await p.waitForTimeout(5000);
const rows=await p.$$('#lookList tr');let k=-1;for(let i=0;i<rows.length;i++){if((await rows[i].textContent()).includes('割れた後')){k=i;break;}}
await rows[k].click();await p.waitForTimeout(2500);
const v=await p.evaluate(()=>S.lkVis.map(v=>[v.q.n,v.x1,v.y1,v.x2,v.y2,v.xb,v.yb]));const cv=await p.$('#cv');const bb=await cv.boundingBox();const L=v.find(z=>z[0]===2);
await p.mouse.click(bb.x+(L[1]+L[3])/2,bb.y+(L[2]+L[4])/2);await p.waitForTimeout(800);
const h=await p.evaluate(()=>{const G=chart.G||null;return null});
const before=await p.evaluate(()=>{const o=objs().find(o=>o.chk);return [o.t2,o.p2]});
// drag 1st handle (start point) 40px down
await p.mouse.move(bb.x+L[1],bb.y+L[2]);await p.mouse.down();await p.mouse.move(bb.x+L[1],bb.y+L[2]+40,{steps:8});await p.mouse.up();await p.waitForTimeout(800);
const after=await p.evaluate(()=>{const o=objs().find(o=>o.chk);return [o.t1,o.p1,o.t2,o.p2,o.chk,o.rt]});console.log('before',before,'after',after);
// draw a new line with the line tool
await p.click('button[title*="マグネット"], button[data-m="mag"]').catch(()=>{});await p.mouse.move(bb.x+L[5],bb.y+L[6]);await p.mouse.down();await p.mouse.move(bb.x+L[5]+50,bb.y+L[6]+30,{steps:8});await p.mouse.up();await p.waitForTimeout(600);
console.log('2nd drag',await p.evaluate(()=>{const o=objs().find(o=>o.chk);return [o.t2,o.p2]}));
await p.click('button[data-m="t"]');await p.mouse.click(bb.x+300,bb.y+300);await p.mouse.click(bb.x+600,bb.y+400);await p.waitForTimeout(600);
await p.click('button[data-m="pan"]');await p.waitForTimeout(300);
console.log('chk objs',JSON.stringify(await p.evaluate(()=>objs().filter(o=>o.chk).map(o=>[o.type,o.pk||'new',o.chk]))));
await p.screenshot({path:'u4.png'});console.log('errors',errs);await b.close();})();
