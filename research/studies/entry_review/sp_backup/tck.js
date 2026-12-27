const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1300,height:900}});const errs=[];p.on('pageerror',e=>errs.push(e.message));
await p.goto('http://localhost:8767/index.html');await p.waitForTimeout(9000);const id=process.argv[2];
await p.evaluate(id=>{document.querySelector('#lookList tr[data-id="'+id+'"]').click();},id);await p.waitForTimeout(12000);
await p.evaluate(()=>{const b=[...document.querySelectorAll('#lookQ button')].find(b=>b.textContent.startsWith('消'));b.click();});await p.waitForTimeout(1500);
console.log(await p.evaluate(()=>[S.tf,$('lookNote').value,$('lookDone').textContent,$('lookGrp').options.length]));
await p.screenshot({path:'ck_test.png'});console.log(errs);await b.close();})();
