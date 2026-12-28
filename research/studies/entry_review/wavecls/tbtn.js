const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1300,height:900}});const errs=[];p.on('pageerror',e=>errs.push(e.message));
await p.goto('http://localhost:8767/index.html');await p.waitForTimeout(9000);const id=process.argv[2];
await p.evaluate(id=>{document.querySelector('#lookList tr[data-id="'+id+'"]').click();},id);await p.waitForTimeout(10000);
const clk=async q=>{await p.evaluate(q=>{[...document.querySelectorAll('#lookQ button')].find(b=>b.dataset.q===q).click();},q);await p.waitForTimeout(300);};
await p.evaluate(()=>{window.__mut=0;new MutationObserver(m=>window.__mut+=m.length).observe(document.getElementById('lookTxt'),{childList:true,subtree:true});});
await clk('残す（入っていい）');await clk('1.9 の方がいい');await clk('入りが遅い');await clk('うだうだしている');await clk('入りが遅い');
console.log(await p.evaluate(()=>[$('lookNote').value,[...document.querySelectorAll('#lookQ .qrow')].map(r=>r.children.length).join(','),window.__mut]));
await p.screenshot({path:process.argv[3],clip:{x:985,y:90,width:310,height:560}});console.log(errs);await b.close();})();
