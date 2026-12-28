const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1300,height:900}});
await p.goto('http://localhost:8767/index.html');await p.waitForTimeout(9000);
for(const id of process.argv.slice(2)){await p.evaluate(id=>{document.querySelector('#lookList tr[data-id="'+id+'"]').click();},id);await p.waitForTimeout(12000);await p.screenshot({path:'ma_'+id.slice(-15)+'.png'});}
await b.close();})();
