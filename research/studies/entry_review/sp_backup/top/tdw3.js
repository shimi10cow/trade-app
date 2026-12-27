const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1300,height:900}});const errs=[];p.on('pageerror',e=>errs.push(e.message));
await p.goto('http://localhost:8767/index.html');await p.waitForTimeout(9000);
const rows=await p.$$('#lookList tr');await rows[12].click();await p.waitForTimeout(3000);
await p.click('#dwAdd');console.log('dwAdd',await p.evaluate(()=>S.dwAdd), await p.evaluate(()=>document.getElementById('dwAdd').getBoundingClientRect().y));
await p.evaluate(()=>{window._tp=[];const f=dwTap;window.dwTap=(t,q)=>{_tp.push([t,q]);return f(t,q)}});
const r=await p.evaluate(()=>{const c=document.getElementById('cv').getBoundingClientRect();return {x:c.left+400,y:c.top+400}});await p.mouse.click(r.x,r.y);await p.waitForTimeout(800);
console.log(await p.evaluate(()=>[S.dwAdd, objs().filter(o=>o.src==='dw').length, S.pick, S.mode]));
console.log(errs);await b.close();})();
