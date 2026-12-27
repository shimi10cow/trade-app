const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1300,height:900}});const errs=[];p.on('pageerror',e=>errs.push(e.message));
await p.goto('http://localhost:8767/index.html');await p.waitForTimeout(9000);
const rows=await p.$$('#lookList tr');await rows[+process.argv[2]].click();await p.waitForTimeout(3000);
console.log(await p.evaluate(()=>[S.tf,S.lookSel.id,objs().filter(o=>o.src==='dw'&&o.chk===S.lookSel.id).map(o=>o.note).join(','),bars()?bars().T.length:0]));
await p.screenshot({path:'w'+process.argv[2]+'.png'});console.log(errs);await b.close();})();
