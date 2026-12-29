import {chromium} from 'playwright';
import path from 'node:path';
import fs from 'node:fs';
import {pathToFileURL,fileURLToPath} from 'node:url';
import assert from 'node:assert/strict';
const root=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'..');
const draft=process.argv.includes('--proof');
const dest=path.join(root,'review',draft?'panorama-proof':'panorama');fs.mkdirSync(dest,{recursive:true});
const url=pathToFileURL(path.join(root,draft?'work/全景样片.html':'build/九龙湖全景.html')).href;
const summary={errors:[],requests:[],checks:[],modes:[],views:[]};
const shot=async(p,name)=>{await p.screenshot({path:path.join(dest,name+'.png'),timeout:30000});console.log(name);summary.checks.push(name)};
const browser=await chromium.launch({headless:true,channel:process.env.BROWSER_CHANNEL||'chrome'});
try{
 for(let mode of ['desktop','mobile','software']){
  const mobile=mode==='mobile';
  const ctx=await browser.newContext({viewport:mobile?{width:390,height:844}:mode==='desktop'?{width:1440,height:900}:{width:965,height:672},isMobile:mobile,hasTouch:mobile,offline:true,deviceScaleFactor:1});
  const p=await ctx.newPage();p.setDefaultTimeout(22000);
  p.on('pageerror',e=>summary.errors.push(e.message));p.on('console',m=>{if(m.type()==='error')summary.errors.push(m.text())});p.on('request',q=>{if(/^https?:/.test(q.url()))summary.requests.push(q.url())});
  if(mode==='software')await p.addInitScript(()=>{const get=HTMLCanvasElement.prototype.getContext;HTMLCanvasElement.prototype.getContext=function(kind,...a){return kind==='webgl2'?null:get.call(this,kind,...a)}});
  await p.goto(url+(mobile?'#33':''),{timeout:60000});
  const ready=async sid=>{await p.waitForSelector('canvas[data-view="'+sid+'"]',{timeout:36000});await p.waitForTimeout(180)};
  await ready(mobile?'33':'04');
  summary.modes.push(await p.locator('canvas').getAttribute('data-mode'));
  assert.equal(await p.locator('nav button').count(),15);assert.equal(await p.locator('#atlas button').count(),15);
  await shot(p,mode);
  if(mode==='desktop'){
   await p.mouse.move(502,358);await p.mouse.down();await p.mouse.move(177,402,{steps:8});await p.mouse.up();await p.mouse.wheel(0,-140);await p.waitForTimeout(180);
   assert.notEqual(await p.locator('#magnify').innerText(),'1.0×');
   await shot(p,'drag');
   await p.keyboard.press('r');await p.waitForTimeout(180);assert.equal(await p.locator('#magnify').innerText(),'1.0×');
   await p.locator('#turn').click();await p.waitForTimeout(660);await p.locator('#turn').click();
   await p.locator('#map').click();await shot(p,'locations');
   await p.locator('#atlas button').nth(2).click();await ready('36');
   await p.keyboard.press('h');await shot(p,'clean');await p.keyboard.press('Escape');
   for(const btn of await p.locator('nav button').all()){
    const sid=await btn.getAttribute('data-id');await btn.click({timeout:16000});await ready(sid);summary.views.push(sid);
    assert.equal(await p.locator('nav button[aria-current=true]').count(),1);
    await shot(p,'s'+sid)
   }
   await p.keyboard.press('ArrowRight');await ready('04');
   await p.keyboard.press('ArrowLeft');await ready('19');
  }
  if(mobile){
   await p.tap('#map');await shot(p,'mobile-map');
   await p.tap('#atlas button:nth-of-type(2)');await ready('34');
   await p.tap('#plus');await p.waitForTimeout(280);await shot(p,'mobile-zoom');
   await p.tap('#clean');assert(await p.locator('#restore').isVisible());await p.tap('#restore');
  }
  if(mode==='software'){await p.keyboard.press('ArrowRight');await ready('34');await shot(p,'fallback')}
  await ctx.close();
 }
 assert.equal(new Set(summary.views).size,15);assert.equal(summary.modes[2],'canvas');assert.equal(summary.errors.length,0);assert.equal(summary.requests.length,0);
}finally{await browser.close();fs.writeFileSync(path.join(dest,'test.json'),JSON.stringify(summary,null,2));console.log(summary)}
