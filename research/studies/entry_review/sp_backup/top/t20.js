const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1300,height:900}});const errs=[];p.on('pageerror',e=>errs.push(e.message));
await p.goto('http://localhost:8766/index.html');await p.waitForTimeout(9000);
const n=+process.argv[2], tf=process.argv[3];
const rows=await p.$$('#lookList tr');await rows[n].click();await p.waitForTimeout(2500);
if(tf){await p.click('button:text-is("'+tf+'")');await p.waitForTimeout(2000);}
await p.screenshot({path:'v'+n+(tf||'')+'.png'});console.log('errors',errs,await p.evaluate(()=>JSON.stringify({lk:(S.lkVis||[]).map(v=>[v.q.lab,Math.round(v.x1),Math.round(v.x2)]),pt:(S.ptlVis||[]).map(v=>[v.tf,v.kd,Math.round(v.x1),Math.round(v.x2)])})));await b.close();})();
