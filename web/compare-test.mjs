import {chromium} from 'playwright';
import path from 'node:path';
import fs from 'node:fs';
import {pathToFileURL,fileURLToPath} from 'node:url';
import assert from 'node:assert/strict';
const root=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'..');
const dest=path.join(root,'review','compare');fs.mkdirSync(dest,{recursive:true});
const url=pathToFileURL(path.join(root,'build','新旧对照.html')).href;
const browser=await chromium.launch({headless:true,channel:process.env.BROWSER_CHANNEL||'chrome'});
const report={errors:[],requests:[],checks:[],views:[]};
try {
 for(const mobile of [false,true]){
  const c=await browser.newContext({viewport:mobile?{width:390,height:844}:{width:1440,height:900},isMobile:mobile,hasTouch:mobile,offline:true,deviceScaleFactor:1});
  const p=await c.newPage();p.setDefaultTimeout(16000);
  p.on('pageerror',e=>report.errors.push(e.message));p.on('request',req=>{if(/^https?:/.test(req.url()))report.requests.push(req.url())});
  const shot=async n=>{await p.screenshot({path:path.join(dest,n+'.png'),fullPage:true});report.checks.push(n)};
  const id=async key=>p.waitForSelector('figure[data-id="'+key+'"]');
  await p.goto(url+(mobile?'#37':''));await id(mobile?'37':'04');
  assert.equal(await p.locator('nav button').count(),27);
  assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));
  await shot(mobile?'phone':'desktop');
  const r=await p.locator('#slide').boundingBox();
  if(mobile)await p.touchscreen.tap(r.x+r.width*.25,r.y+80);
  else { await p.mouse.move(r.x+r.width*.5,r.y+60);await p.mouse.down();await p.mouse.move(r.x+r.width*.25,r.y+80,{steps:16});await p.mouse.up() }
  assert(Math.abs(+await p.locator('#slide').inputValue()-25)<2);
  for(const val of [0,100,49]){
   await p.click('[data-pct="'+val+'"]');assert.equal(+await p.locator('#slide').inputValue(),val);
   if(!mobile&&val===0)await shot('clear')
  }
  if(!mobile){
   await p.keyboard.press('ArrowLeft');await id('31');await shot('last');
   await p.keyboard.press('ArrowRight');await id('04');
   for(let i=0;i<27;i++){
    const first=await p.locator('figure').getAttribute('data-id');
    await p.locator('nav button').nth(i).click();
    if(i>0)await p.waitForFunction(prev=>document.querySelector('figure').dataset.id!==prev,first);
    await p.evaluate(()=>Promise.all([...document.querySelectorAll('figure img')].map(im=>im.decode())));
    const data=await p.evaluate(()=>({id:document.querySelector('figure').dataset.id,ok:[...document.querySelectorAll('figure img')].every(im=>im.naturalWidth===1620&&im.naturalHeight===1080)}));
    assert(data.ok);report.views.push(data.id)
   }
   assert.equal(new Set(report.views).size,27)
  }else{await p.tap('#next');await id('38');await shot('park')}
  await c.close()
 }
 assert(!report.errors.length&&!report.requests.length);
}finally{await browser.close();fs.writeFileSync(path.join(dest,'test.json'),JSON.stringify(report,null,2));console.log(report)}
