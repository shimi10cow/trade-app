const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1300,height:900}});const errs=[];p.on('pageerror',e=>errs.push(e.message));
await p.goto('http://localhost:8767/index.html');await p.waitForTimeout(9000);
const ids=process.argv.slice(2);
for(const id of ids){await p.evaluate(id=>{const tr=document.querySelector('#lookList tr[data-id="'+id+'"]');tr&&tr.click();},id);await p.waitForTimeout(12000);
 console.log(await p.evaluate(()=>[S.lookSel&&S.lookSel.id,S.tf,S.rp.on,objs().filter(o=>o.src==='dw'&&o.chk===S.lookSel.id).length, !$('dwGhost').hidden]));
 await p.screenshot({path:'now_'+id.slice(-18)+'.png'}); await p.evaluate(()=>{const b=document.getElementById('ab2'); b&&!b.closest('[hidden]')&&b.click();}); await p.waitForTimeout(3000); await p.screenshot({path:'now2_'+id.slice(-18)+'.png'});}
console.log(errs);await b.close();})();
