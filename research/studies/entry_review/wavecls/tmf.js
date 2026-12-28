const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1300,height:900}});const errs=[];p.on('pageerror',e=>errs.push(e.message));
await p.goto('http://localhost:8767/index.html');await p.waitForTimeout(9000);const id=process.argv[2];
await p.evaluate(id=>{document.querySelector('#lookList tr[data-id="'+id+'"]').click();},id);await p.waitForTimeout(12000);
console.log(await p.evaluate(()=>[S.tf,[...document.querySelectorAll('#lookQ button')].map(b=>b.textContent).join('|'),[...$('lookGrp').options].map(o=>o.textContent).join(' / ')]));
await p.screenshot({path:process.argv[3]});console.log(errs);await b.close();})();
