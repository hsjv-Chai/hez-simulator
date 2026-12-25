// Public UI only. No debug API or network access. Optionally run a copied folder.
import {launch,out,viewer} from './launch.mjs'
import {strict as assert} from 'node:assert'
import {writeFileSync} from 'node:fs'
import {resolve} from 'node:path'
const engine=process.env.ENGINE||'chromium'
const {browser,page,open,shot,errors,network,warnings}=await launch({engine,dpr:2})
page.setDefaultTimeout(20000)
const selected=(target)=>page.locator('body[data-view="'+target+'"]').waitFor()
const click=(sel)=>page.locator(sel).first().click()
const select=(id)=>click('#strip [data-key="'+id+'"]')
const button=m=>'nav [data-mode="'+m+'"]'
const wait=(s)=>page.locator(s).first().waitFor()
const key=(k)=>page.keyboard.press(k)
const sameHeading=(initial,restored)=>{
  const degrees=string=>parseFloat(string.split('(')[1])
  // Orbit damping and CSS serialization can round the last few decimals.
  assert(Math.abs(degrees(restored)-degrees(initial))<.01,initial+' vs '+restored)
}
const engineName=engine+'-qa'
const stat={engine,shots:0,places:0,panos:0}
const hasFull=process.argv.includes('--full')
const stable=()=>wait('#model canvas[data-quality="native"]')
const drag=async(button='left',dx=-150,dy=63)=>{
 // The first point must be on the canvas, not on a clickable place label.
 const [x,y]=await page.evaluate(()=>{
   const host=document.getElementById(document.body.dataset.mode)
   for(const y of [402,510,460,550])for(const x of [691,580,737,881]){
     if(host.contains(document.elementFromPoint(x,y)))return [x,y]
   }
   throw Error('No unobscured point available for drag')
 })
 await page.mouse.move(x,y)
 await page.mouse.down({button})
 await page.mouse.move(x+dx,y+dy,{steps:14})
 await page.mouse.up({button})
}
const attr=(selector,name)=>page.locator(selector).getAttribute(name)
const angle=()=>page.locator('#needle').evaluate(n=>n.style.transform)
try{
  await open(process.env.PAGE||viewer)
  await selected('pano/garden')
  assert.equal(await attr('#pano canvas','data-source'),'8192x4096')
  const panoYaw=await angle()
  await drag()
  await page.waitForTimeout(240)
  assert.notEqual(panoYaw,await angle())
  await click('#north')
  await page.waitForTimeout(130)
  assert.equal(await angle(),'rotate(0deg)')
  await click('#plus')
  await page.waitForTimeout(130)
  assert.ok((await attr('#reset','title')).includes('134%'))
  await key('0')
  await page.waitForTimeout(100)
  assert.equal(panoYaw,await angle())
  await click('#rotate')
  await wait('#rotate[aria-pressed=true]')
  await page.waitForTimeout(200)
  assert.notEqual(panoYaw,await angle())
  await click('#rotate')
  await wait('#rotate[aria-pressed=false]')
  await key('l');assert(await page.isHidden('#markers'))
  await key('l');await wait('#markers .marker:visible')
  await click('#markers .marker:visible')
  await page.waitForFunction(()=>document.body.dataset.view!=='pano/garden')
  await click('#guide')
  await wait('#help[open]')
  await key('Escape')
  assert(await page.isHidden('#help'))
  await key('h');await wait('#restore')
  assert(await page.isHidden('header'))
  await key('Escape');await wait('header')
  await key('g')
  await wait('#library')
  await page.locator('#search').fill('碎心湖')
  await click('#grid .thumb')
  await selected('pano/lake')
  await drag()
  await page.waitForTimeout(1150)
  const lakeYaw=await angle()
  await click('#related')
  await selected('print/lake')
  await page.mouse.move(693,414)
  await page.mouse.wheel(0,-420)
  await page.waitForTimeout(200)
  const old=await attr('#print img','style')
  await drag()
  await page.waitForTimeout(150)
  assert.notEqual(await attr('#print img','style'),old)
  await key('0')
  await page.waitForTimeout(150)
  await click('#pixel')
  await wait('#pixel[aria-pressed=true]')
  const pixels=await page.locator('#print img').evaluate(i=>[i.getBoundingClientRect().width*devicePixelRatio,i.naturalWidth])
  assert(Math.abs(pixels[0]-pixels[1])<1)
  assert((await attr('#download','href')).endsWith('prints/lake.png'))
  await click('#related')
  await selected('pano/lake')
  sameHeading(lakeYaw,await angle())
  await click(button('model'));await selected('model/lake');await stable()
  assert.equal(await attr('#model canvas','data-native'),'1892')
  const start=await angle()
  await drag()
  // A queued WebKit draw can leave the previous quality visible after mouseup.
  // Observe a new heading before testing the subsequent return to full detail.
  await page.waitForFunction(old=>document.querySelector('#needle').style.transform!==old,start)
  await stable()
  assert.notEqual(start,await angle())
  const orbitYaw=await angle()
  await click('#related')
  await selected('print/lake')
  await click(button('model'))
  await selected('model/lake')
  await stable()
  sameHeading(orbitYaw,await angle())
  await drag('right',30,-10)
  await stable()
  await click('#layers');await wait('#options')
  await click('#quality')
  await wait('#model canvas[data-quality=lite]')
  await click('#trees')
  assert(await page.locator('#quality').isDisabled())
  await click('#trees')
  await click('#quality')
  await stable()
  await click('#late')
  await stable()
  await click('#city')
  await page.waitForLoadState('networkidle')
  await page.waitForTimeout(700)
  await stable()
  await click('#layers')
  await shot(engineName+'-lake')
  await click('#aerial')
  await page.waitForTimeout(700);await stable()
  await click('#home');await selected('model/all')
  await page.waitForTimeout(1020);await stable()
  await shot(engineName+'-city')
  await click('#layers')
  await click('#city');await click('#late')
  await click('#layers');await stable()
  await shot(engineName+'-campus')
  await click('#browse')
  await wait('#library')
  await page.locator('#search').fill('钱宁')
  await key('Enter')
  await selected('model/library')
  assert(await page.isHidden('#library'))
  await key('ArrowRight');await selected('model/bell')
  await key('ArrowLeft');await selected('model/library')
  await page.emulateMedia({reducedMotion:'reduce'})
  // Visit all destinations and fixed render images. Include rapid switches.
  for(const m of ['model','pano','print']){
    if(m!=='model'){
      await click(button(m))
      await page.waitForFunction(k=>document.body.dataset.view.startsWith(k+'/'),m)
    }
    const ids=await page.locator('#strip [data-key]').evaluateAll(l=>l.map(e=>e.dataset.key))
    for(const id of ids){
      await page.locator('#strip [data-key="'+id+'"]').evaluate(e=>e.click())
      await selected(m+'/'+id)
      if(m==='model'){
        await stable()
        stat.places++
      }else if(m==='pano'){
        if(hasFull)assert.equal(await attr('#pano canvas','data-source'),'8192x4096')
        assert.equal(await attr('#pano canvas','data-view'),id)
        stat.panos++
      }else {
        const val=await page.locator('#print img').evaluate(el=>[el.complete,el.naturalWidth,el.naturalHeight])
        assert(val[0]&&val[1]>=2304&&val[2]>=1215)
        stat.shots++
      }
    }
  }
  assert.deepEqual([stat.places,stat.panos,stat.shots],[24,10,45])
  await page.evaluate(()=>{
    const m=document.querySelector('nav [data-mode=pano]')
    m.click()
    for(const k of ['stage','lake','bell','entry','garden'])document.querySelector('#strip [data-key='+k+']').click()
    document.querySelector('nav [data-mode=model]').click()
    document.querySelector('nav [data-mode=print]').click()
    document.querySelector('#strip [data-key=plan]').click()
  })
  await selected('print/plan')
  await page.waitForTimeout(650)
  assert((await attr('#print img','src')).endsWith('prints/plan.png'))
  assert.equal(await page.locator('#print img').evaluate(el=>el.naturalWidth),4608)
  await shot(engineName+'-plan')
  await click('#browse')
  await wait('#library')
  const bounds=await page.locator('#grid').evaluate(grid=>{
    const boxes=[...grid.children].map(x=>x.getBoundingClientRect())
    return [grid.clientHeight,grid.scrollHeight,boxes[0].height,boxes[4].top-boxes[0].bottom]
  })
  assert(bounds[1]>bounds[0]&&bounds[2]>70&&bounds[3]>0)
  await shot(engineName+'-index')
  await key('Escape')
  assert.deepEqual(network,[])
  assert.deepEqual(errors,[])
  console.log('Passed',stat)
} catch(e) {
  console.error('At',page.url(),await page.locator('body').getAttribute('data-view'),e)
  await shot(engineName+'-failure')
  process.exitCode=1
} finally {
  console.log('network',network,'errors',errors,'warnings',warnings.slice(0,2))
  writeFileSync(resolve(out,engineName+'.json'),JSON.stringify({stat,network,errors,warnings},null,2))
  await browser.close()
}
