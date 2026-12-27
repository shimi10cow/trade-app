const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1300,height:800}});const errs=[];p.on('pageerror',e=>errs.push(e.message));
await p.goto('http://localhost:8766/index.html');await p.waitForTimeout(5000);
const rows=await p.$$('#lookList tr');let k=-1;for(let i=0;i<rows.length;i++){if((await rows[i].textContent()).includes('割れた後')){k=i;break;}}console.log('rows',rows.length,'k',k);
await rows[k].click();await p.waitForTimeout(2500);await p.screenshot({path:'u2.png'});
const v=await p.evaluate(()=>S.lkVis.map(v=>[v.q.n,Math.round(v.x1),Math.round(v.y1),Math.round(v.x2),Math.round(v.y2)]));console.log('vis',JSON.stringify(v));
const cv=await p.$('#cv');const bb=await cv.boundingBox();const L=v.find(z=>z[0]===2);const mx=(L[1]+L[3])/2,my=(L[2]+L[4])/2;
await p.mouse.click(bb.x+mx,bb.y+my);await p.waitForTimeout(800);
console.log('objs',JSON.stringify(await p.evaluate(()=>objs().filter(o=>o.chk).map(o=>({pk:o.pk,chk:o.chk,t2:o.t2,p2:o.p2})))));
await p.screenshot({path:'u3.png'});
// drag the 2nd point
const o=await p.evaluate(()=>{const l=objs().find(o=>o.chk);return null});
console.log('errors',errs);await b.close();})();
