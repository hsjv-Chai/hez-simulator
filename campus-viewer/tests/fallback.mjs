import { launch, viewer } from './launch.mjs'
import { strict as assert } from 'node:assert'
const {browser,page,open,shot,errors,network}=await launch({gl:false,width:1100,height:760,dpr:1})
try{
  await open(process.env.PAGE||viewer)
  await page.waitForSelector('body[data-view="print/garden"]',{timeout:9500})
  assert.equal(await page.locator('#print img').evaluate(img=>img.naturalWidth),3008)
  await page.keyboard.press('ArrowRight')
  await page.waitForSelector('body[data-view="print/drop"]',{timeout:5000})
  await shot('no-webgl')
  assert.deepEqual(errors,[]);assert.deepEqual(network,[])
  console.log('Original PNG viewer is usable offline with WebGL disabled.')
}finally{await browser.close()}
