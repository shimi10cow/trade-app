const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage();const errs=[];p.on('pageerror',e=>errs.push(e.message));
await p.goto('http://localhost:8765/index.html');await p.waitForTimeout(4000);
const n=await p.evaluate(()=>document.querySelectorAll('#lookList tr').length);console.log('errors',errs,'rows',n);
const tr=await p.$('#lookList tr');if(tr){await tr.click();await p.waitForTimeout(1500);await p.screenshot({path:'../look.png'});}
await b.close();})();
