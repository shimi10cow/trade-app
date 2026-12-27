const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1300,height:900}});const errs=[];p.on('pageerror',e=>errs.push(e.message));
await p.goto('http://localhost:8766/index.html');await p.waitForTimeout(5000);
const rows=await p.$$('#lookList tr');await rows[3].click();await p.waitForTimeout(2000); await p.click('text=H4'); await p.waitForTimeout(1500);
const el=await p.$('#lookSel');await el.screenshot({path:'u12.png'});await p.screenshot({path:'u13.png'});console.log('errors',errs, await p.evaluate(()=>JSON.stringify({n:(S.lkVis||[]).length,tf:S.tf,rp:S.rp.t,lns:S.lookSel.lns.map(q=>[q.lab,q.t0,q.t1])})));await b.close();})();
