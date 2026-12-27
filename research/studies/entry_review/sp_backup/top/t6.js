const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1300,height:800}});const errs=[];p.on('pageerror',e=>errs.push(e.message));
await p.goto('http://localhost:8766/index.html');await p.waitForTimeout(5000);
const rows=await p.$$('#lookList tr');const txt=[];for(const r of rows)txt.push((await r.textContent()).slice(0,40));console.log(txt.join(' | '));
let k=txt.findIndex(t=>t.includes('2010-02-02'));if(k<0)k=0;await rows[k].click();await p.waitForTimeout(2000);
const bs=await p.$$('#lookQ button');console.log('buttons',bs.length);await bs[0].click();await p.waitForTimeout(300);console.log('note',await p.inputValue('#lookNote'));
await p.screenshot({path:'u1.png'});console.log('errors',errs);await b.close();})();
