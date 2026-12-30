const {chromium}=require(process.env.PW_MODULE||'playwright'), fs=require('node:fs'), assert=require('node:assert/strict')
const {pathToFileURL}=require('node:url')
const [dir,tmp,mode]=process.argv.slice(2)
const url=pathToFileURL(dir+'/gallery/index.html').href
const one=mode==='quick', full=mode==='full'
const cases=one?[[1480,940,1]]:full?[[1280,820,1],[1920,1080,1],[1920,1080,2],[3840,2160,1]]:[[1440,900,1]]
;(async()=>{
 const browser=await chromium.launch({channel:'chrome',headless:true,args:['--disable-background-timer-throttling','--enable-unsafe-swiftshader']})
 try{
  const report=[]
  for(const [width,height,dpr] of cases){
   const context=await browser.newContext({viewport:{width,height},deviceScaleFactor:dpr})
   const page=await context.newPage()
   page.setDefaultTimeout(45000)
   const errors=[]
   page.on('console',m=>{if(m.type()==='error')errors.push(m.text().slice(0,120))})
   page.on('pageerror',e=>errors.push(e.message))
   const view=async(tag)=>{
     const data=await page.evaluate(()=>[document.documentElement.scrollWidth,innerWidth,document.querySelector('h2').textContent,document.getElementById('notice').hidden])
     assert.equal(data[0],data[1]);assert.equal(data[3],true)
     if(one||width===1280)await page.screenshot({path:tmp+'/'+tag+'.png',fullPage:true})
     console.log('OK',tag,data[2],width,dpr)
   }
   const go=async(p)=>{await page.goto(url+'#'+p);await page.waitForFunction(s=>location.hash==='#'+s,p)}
   const live=async(k,t)=>{
     await go('live/'+k+'/'+t)
     await page.waitForFunction(t=>document.querySelector('canvas').dataset.rendered===String(t)&&document.getElementById('notice').hidden,t)
     assert.equal(await page.locator('#frame').innerText(),String(t).padStart(3,'0'))
     await view(k)
   }
   await live('train',224)
   assert.match(await page.locator('#info').innerText(),/14.00 圈/)
   await page.click('#previous');assert.equal(await page.locator('#frame').innerText(),'223')
   await page.click('#next')
   await page.click('#start');await page.click('#play')
   await page.waitForFunction(()=>Number(document.querySelector('#frame').textContent)>1)
   await page.click('#play')
   await page.click('#end')
   await page.click('#speed');await page.click('#speed');await page.click('#speed')
   const box=await page.locator('#space').boundingBox()
   await page.mouse.move(box.x+120,box.y+110)
   await page.mouse.down();await page.mouse.move(box.x+167,box.y+132,{steps:3});await page.mouse.up()
   await page.mouse.wheel(0,-140);await page.click('#reset')
   await live('diff',440)
   assert.match(await page.locator('#info').innerText(),/136.8 rpm/)
   await live('motor',18)
   if(one||width===1280){
    for(const [k,t] of [['frame',670],['steer',462],['box',259],['skin',600],['parts',799]])await live(k,t)
   }
   const gl=await page.evaluate(()=>document.querySelector('canvas').getContext('webgl2').getError())
   assert.equal(gl,0)
   if(!one){
     await go('plate/Front')
     await page.waitForFunction(()=>document.querySelector('#photo').naturalWidth===3840)
     await view('plate')
     await page.click('#gray')
     await page.waitForFunction(()=>document.querySelector('#photo').src.includes('clay')&&document.querySelector('#photo').naturalWidth===3840)
     await view('gray')
     await page.click('#gray')
     await page.keyboard.press('ArrowRight');await page.waitForURL(url+'#plate/Rear')
     await page.goBack();await page.waitForURL(url+'#plate/Front')
     await page.reload();await page.waitForSelector('#photo')
     const clips=width===1280?['Chain','Firing','Shift','Split','Bend','Back','Ride','Explode']:['Shift']
     for(const k of clips){
       await go('film/'+k)
       await page.waitForFunction(()=>document.querySelector('video').currentTime>.05)
       await page.evaluate(()=>{let v=document.querySelector('video');v.pause();v.currentTime=1})
       await page.waitForFunction(()=>Math.abs(document.querySelector('video').currentTime-1)<.01&&!document.querySelector('video').seeking)
       await page.waitForTimeout(180)
       await view(k)
       if(k==='Shift')assert.match(await page.locator('#same').getAttribute('href'),/box\/242$/)
     }
     await page.click('#same');await page.waitForSelector('#space')
     await page.waitForFunction(()=>document.querySelector('#notice').hidden)
     await go('files');await view('files')
   }
   if(errors.length)throw Error(errors.join(' | '))
   report.push({width,height,dpr,errors,gl})
   await context.close()
  }
  fs.writeFileSync(tmp+'/screen-'+mode+'.json',JSON.stringify(report,null,2))
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
