import {launch} from './launch.mjs'
const engine=process.env.ENGINE||'chromium'
const {browser,page,open,shot,errors,network,warnings}=await launch({engine,dpr:1.5})
const wait=target=>page.locator('body[data-view="'+target+'"]').waitFor({timeout:20000})
const show=async target=>{
  await page.evaluate(t=>location.hash=t,target)
  await wait(target)
  await shot(engine+'-'+target.replace('/','-'),target.startsWith('model')?1900:370)
}
try{
 await open()
 await page.waitForTimeout(1300)
 console.log(await page.evaluate(()=>[document.body.dataset.view,document.querySelector('#error').innerText,document.querySelector('#loading').hidden,[...document.querySelectorAll('canvas')].map(c=>[c.width,c.height,c.dataset.source])]))
 await shot(engine+'-start')
 if(errors.length)console.log(errors)
 await wait('pano/garden')
 for(const target of (process.argv.length>2?process.argv.slice(2):['pano/stage','pano/bell','print/bell','model/all','model/spring','model/lake','model/academy']))await show(target)
}finally{
 console.log('errors',errors,'network',network,'warnings',warnings.slice(0,4))
 await browser.close()
}
