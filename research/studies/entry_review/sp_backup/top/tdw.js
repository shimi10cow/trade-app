const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1300,height:900}});const errs=[];p.on('pageerror',e=>errs.push(e.message));
await p.goto('http://localhost:8767/index.html');await p.waitForTimeout(9000);
const n=+process.argv[2];const rows=await p.$$('#lookList tr');console.log('rows',rows.length);await rows[n].click();await p.waitForTimeout(3000);
await p.screenshot({path:'dw'+n+'.png'});console.log('errors',errs, await p.evaluate(()=>S.tf+' '+S.lookSel.id+' '+$('lookQ').innerText.replace(/\n/g,'|')));await b.close();})();
