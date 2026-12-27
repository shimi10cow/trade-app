const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1300,height:800}});const errs=[];p.on('pageerror',e=>errs.push(e.message));
await p.goto('http://localhost:8766/index.html');await p.waitForTimeout(5000);
const rows=await p.$$('#lookList tr');await rows[0].click();await p.waitForTimeout(2000);
console.log('rows',rows.length,'btn',(await p.$$eval('#lookQ button',b=>b.map(x=>x.textContent))),'errors',errs);await b.close();})();
