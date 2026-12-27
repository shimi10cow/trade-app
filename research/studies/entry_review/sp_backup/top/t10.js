const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1300,height:800}});const errs=[];p.on('pageerror',e=>errs.push(e.message));
await p.goto('http://localhost:8766/index.html');await p.waitForTimeout(5000);
const rows=await p.$$('#lookList tr');let k=-1;for(let i=0;i<rows.length;i++){if((await rows[i].textContent()).includes('2010-02-0')){k=i;break;}}
await rows[k].click();await p.waitForTimeout(2500);await p.screenshot({path:'u6.png'});console.log('btn',(await p.$$('#lookQ button')).length,'errors',errs);await b.close();})();
