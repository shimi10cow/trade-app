const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1300,height:900},deviceScaleFactor:3});
await p.goto('http://localhost:8767/index.html');await p.waitForTimeout(9000);
const [id,x,y,w,h]=process.argv.slice(2);
await p.evaluate(id=>{const tr=document.querySelector('#lookList tr[data-id="'+id+'"]');tr&&tr.click();},id);await p.waitForTimeout(12000);
await p.screenshot({path:'zoom.png',clip:{x:+x,y:+y,width:+w,height:+h}});await b.close();})();
