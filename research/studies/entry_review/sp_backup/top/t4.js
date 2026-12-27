const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1300,height:800}});const errs=[];p.on('pageerror',e=>errs.push(e.message));
await p.goto('http://localhost:8766/index.html');await p.waitForTimeout(5000);
await p.evaluate(()=>{S.ptlOn=true; S.tf='H1'; rpStart(Date.parse('2010-02-10T00:00:00Z')/60000); chart.draw();});await p.waitForTimeout(3000);
const v=await p.evaluate(()=> (S.ptlVis||[]).map(q=>[q.tf,q.kd,q.x1,q.y1,q.x2,q.y2]));const q=v[v.length-1];
const bb=await (await p.$('#cv')).boundingBox();await p.mouse.click(bb.x+(q[2]+q[4])/2,bb.y+(q[3]+q[5])/2);await p.waitForTimeout(800);
await p.click('.cc-pop button.del');await p.waitForTimeout(800);
const n=await p.evaluate(()=>[(S.ptlVis||[]).length, objs().filter(o=>o.src).map(o=>[o.src,!!o.no,!!o.del])]);console.log('before',v.length,'after',JSON.stringify(n),'errors',errs);
await p.screenshot({path:'rp3.png'});await b.close();})();
