const { chromium } = require('playwright');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const origin = process.argv[2];
const production = 'https://sebastian-ojeda.pages.dev';
const urls = Array.from(fs.readFileSync('dist/sitemap-0.xml','utf8').matchAll(/<loc>([^<]+)<\/loc>/g), m=>new URL(m[1]).pathname);
assert.equal(urls.length,20);
async function inspect(browser,width){
  const p=await browser.newPage({viewport:{width,height:870}});
  p.setDefaultTimeout(12000);
  const errors=[];
  p.on('pageerror', e=>errors.push(e.message));
  p.on('response', r=>{if(r.status()>=400)errors.push(r.url())});
  for(const path of urls){
    const response=await p.goto(origin+path,{waitUntil:'load',timeout:30000});
    assert.equal(response.status(),200,path);
    const current=await p.locator('link[rel="canonical"]').getAttribute('href');
    assert.equal(current,production+path);
    const trama=!/gasflow|hms-elite|agentic-engineering-governance/.test(path);
    if(trama)assert.equal(await p.locator('script[src="/trama-x/atlas.js"]').count(),1,path);
    const status=await p.evaluate(async()=>{
      await document.fonts.ready;
      const images=[...document.images];
      for(const img of images) img.loading='eager';
      await Promise.all(images.map(i=>i.decode().catch(()=>null)));
      return {overflow:document.documentElement.scrollWidth>innerWidth+1,
              missing:images.filter(i=>!i.naturalWidth).map(i=>i.src)};
    });
    assert.deepEqual(status,{overflow:false,missing:[]},path);
    if(path==='/'||path==='/es/'){
      await p.screenshot({path:'home-'+width+'-'+(path==='/'?'en':'es')+'.png'});
      const from=p.locator('[name="from"][value="user"]');
      const before=await p.locator('[data-got]').innerText();
      await from.evaluate(input=>input.click());
      assert.notEqual(await p.locator('[data-got]').innerText(),before);
      await p.locator('a.language').focus();
      await p.keyboard.press('Enter');
      await p.waitForURL(origin+(path==='/'?'/es/':'/'));
    }
  }
  assert.deepEqual(errors,[]);
  console.log('Verified',width,urls.length);
  await p.close();
}
(async()=>{
 const browser=await chromium.launch({channel:'chrome'});
 try{
  const results=await Promise.allSettled([390,1440].map(width=>inspect(browser,width)));
  for(const r of results)if(r.status==='rejected'){console.error(r.reason);process.exitCode=1}
 }finally{await browser.close()}
})();
