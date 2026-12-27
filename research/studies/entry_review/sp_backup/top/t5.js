const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1300,height:800}});const errs=[];p.on('pageerror',e=>errs.push(e.message));
await p.goto('http://localhost:8766/index.html');await p.waitForTimeout(5000);
const rows=await p.$$('#lookList tr');let k=-1;for(let i=0;i<rows.length;i++){const t=await rows[i].textContent();if(t.includes('2010-02-17')){k=i;break}}
console.log('rows',rows.length,'k',k);await rows[k].click();await p.waitForTimeout(2000);await p.click('#lookQ button[data-q="いらない"]');await p.waitForTimeout(300);
console.log('note',await p.inputValue('#lookNote'));await p.screenshot({path:'ln3.png'});console.log('errors',errs);await b.close();})();
