const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1300,height:900}});const errs=[];p.on('pageerror',e=>errs.push(e.message));
await p.goto('http://localhost:8767/index.html');await p.waitForTimeout(9000);
const rows=await p.$$('#lookList tr');await rows[15].click();await p.waitForTimeout(2500);
await p.click('#lookNext');await p.waitForTimeout(2500);console.log(await p.evaluate(()=>[S.lookSel.id,S.tf]));
await p.click('#lookPrev');await p.waitForTimeout(2000);console.log(await p.evaluate(()=>[S.lookSel.id,S.tf]));
await p.screenshot({path:'nav.png'});console.log(errs);await b.close();})();
