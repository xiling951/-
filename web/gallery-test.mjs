import {chromium} from 'playwright';
import path from 'node:path';
import fs from 'node:fs';
import {pathToFileURL,fileURLToPath} from 'node:url';
import assert from 'node:assert/strict';
const root=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'..');
const out=path.join(root,'review','gallery');
fs.mkdirSync(out,{recursive:true});
const start=pathToFileURL(path.join(root,'build','作品导览.html')).href;
const browser=await chromium.launch({channel:process.env.BROWSER_CHANNEL||'chrome',headless:true});
let result={errors:[],requests:[],checks:[]};
try{
 for(const [label,width,height] of [['desktop',1400,930],['phone',390,844]]){
    const context=await browser.newContext({viewport:{width,height},isMobile:width<500,hasTouch:width<500,offline:true});
    const p=await context.newPage();
    p.on('pageerror',e=>result.errors.push(e.message));
    p.on('request', r=>{if(/^https?:/.test(r.url()))result.requests.push(r.url())});
    await p.goto(start);
    const imgs=p.locator('.shot img');
    assert.equal(await imgs.count(),54);
    assert(await imgs.evaluateAll(els=>els.every(el=>el.naturalWidth>100)));
    const loaded=async()=>{await p.locator('#hero').evaluate(el=>el.decode());assert.equal(await p.locator('#hero').evaluate(el=>el.naturalWidth),2688)};
    await loaded();
    const overflow=await p.evaluate(()=>document.documentElement.scrollWidth>innerWidth+1);
    assert(!overflow,label+' overflow');
    const rect=await p.locator('#hero').boundingBox();
    assert(rect.x>=0&&rect.x+rect.width<=width&&Math.abs(rect.width/rect.height-1.5)<0.01,label+' clipped cover '+JSON.stringify(rect));
    assert((await p.locator('#film').boundingBox()).y<height,label+' video controls below the fold');
    await p.screenshot({path:path.join(out,label+'.png'),fullPage:true});
    const links=await p.locator('a').evaluateAll(as=>as.map(a=>a.href).filter(s=>s.startsWith('file:')));
    for(const ref of links)assert(fs.existsSync(fileURLToPath(ref)),ref);
    assert(links.length>=11);
    assert.equal(await p.locator('.shot[data-pair="1"]').count(),27);
    assert.equal(await p.locator('.shot[data-pano="1"]').count(),15);
    await p.evaluate(()=>location.hash='#51');await p.waitForSelector('.shot[data-id="51"][aria-current="true"]');
    await loaded();
    for(const id of ['pair','walk','pano'])assert((await p.locator('#'+id).getAttribute('href')).endsWith('#51'));
    await p.screenshot({path:path.join(out,label+'-51.png'),fullPage:true});
    result.checks.push([label,'links and deep links',links.length]);
    await p.locator('.shot[data-id="54"]').click();await loaded();
    await p.locator('#next').click();await loaded();
    assert((await p.locator('#count').innerText()).startsWith('01'));
    await p.keyboard.press('ArrowLeft');await loaded();
    assert((await p.locator('#count').innerText()).startsWith('54'));
    result.checks.push([label,'keyboard and wrap']);
    for(const [key,seconds] of [['film',52],['fx',6.0]]){
      await p.locator('#'+key).click();
      await p.waitForFunction(t=>{const v=document.querySelector('#movie');return Math.abs(v.duration-t)<.1&&v.readyState>=2&&v.currentTime>.02&&v.videoWidth===1920},seconds);
      result.checks.push([label,key,seconds]);
    }
    await p.locator('#still').click();
    assert(await p.locator('#movie').evaluate(v=>v.paused&&v.hidden));
    await context.close();
 }
 assert.equal(result.errors.length+result.requests.length,0);
 console.log('Passed',result);
}finally{
 await browser.close();
 fs.writeFileSync(path.join(out,'test.json'),JSON.stringify(result,null,2));
}
