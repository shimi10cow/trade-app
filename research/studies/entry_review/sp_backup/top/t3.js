const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1300,height:800}});const errs=[];p.on('pageerror',e=>errs.push(e.message));
await p.goto('http://localhost:8766/index.html');await p.waitForTimeout(5000);
await p.evaluate(()=>{try{localStorage.setItem('ptlOn','1')}catch(e){}});
await p.evaluate(()=>{S.ptlOn=true; S.tf='H1'; rpStart(Date.parse('2010-02-10T00:00:00Z')/60000); chart.draw();});await p.waitForTimeout(3000);
await p.screenshot({path:'rp1.png'});
const v=await p.evaluate(()=> (S.ptlVis||[]).map(q=>[q.tf,q.kd,Math.round(q.x1),Math.round(q.y1),Math.round(q.x2),Math.round(q.y2)]));console.log(JSON.stringify(v));
if(v.length){const q=v[v.length-1];const box=await p.$('#cv');const bb=await box.boundingBox();const mx=(q[2]+q[4])/2,my=(q[3]+q[5])/2;await p.mouse.click(bb.x+mx,bb.y+my);await p.waitForTimeout(800);await p.screenshot({path:'rp2.png'});
const L=await p.evaluate(()=>{const o=objs()[objs().length-1];return o&&[o.type,o.tf,o.src,o.rt]});console.log('taken',JSON.stringify(L));}
console.log('errors',errs);await b.close();})();
