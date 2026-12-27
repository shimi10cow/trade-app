const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage();const errs=[];p.on('pageerror',e=>errs.push(e.message));
await p.goto('http://localhost:8765/index.html');await p.waitForTimeout(3000);
await p.click('#oldBtn');await p.waitForTimeout(300);console.log(await p.textContent('#oldBtn'));await p.click('#ptlBtn');await p.waitForTimeout(1500);
console.log('errors',errs);await b.close();})();
