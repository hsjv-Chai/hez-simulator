import { launch, original, viewer,out } from './launch.mjs'
import { writeFileSync } from 'node:fs'
import { resolve } from 'node:path'
const former=process.argv.includes('old')
const {page,browser,errors,network,warnings,open,shot}=await launch()
const target=former?'#scene canvas':'#model canvas'
try {
 const t=Date.now()
 await open(former?original:viewer,former?'':'#model/all')
 await page.waitForSelector(target,{timeout:40000})
 await page.locator(former?'#wait':'#loading').waitFor({state:'hidden',timeout:40000})
 const startup=Date.now()-t
 await page.waitForTimeout(1100)
 const hardware=await page.evaluate(s=>{
   const c=document.querySelector(s),gl=c.getContext('webgl2'),i=gl.getExtension('WEBGL_debug_renderer_info')
   return [i?gl.getParameter(i.UNMASKED_RENDERER_WEBGL):gl.getParameter(gl.RENDERER),c.width,c.height]
 },target)
 const name=former?'original':'new'
 await shot(name)
 const results=[]
 for(let pass=0;pass<2;pass++){
   await page.mouse.move(670,435)
   await page.mouse.down()
   const result=await page.evaluate(async s=>{
     const c=document.querySelector(s)
     const t=[],sizes=[]
     const start=performance.now()
     let now=start
     do{
       now=await new Promise(done=>requestAnimationFrame(done))
       const dx=Math.sin((now-start)*.00295)*335
       c.dispatchEvent(new PointerEvent('pointermove',{pointerId:1,pointerType:'mouse',bubbles:true,buttons:1,clientX:670+dx,clientY:435+Math.sin((now-start)*.0022)*56}))
       if(now-start>350){t.push(now);sizes.push(c.width)}
     }while(now-start<3850)
     const d=t.slice(1).map((p,i)=>p-t[i]).sort((a,b)=>a-b)
     return {fps:+(1000*(t.length-1)/(t.at(-1)-t[0])).toFixed(1),frames:t.length,ms50:+d[Math.floor(.5*d.length)].toFixed(2),ms95:+d[Math.floor(.95*d.length)].toFixed(2),widths:[...new Set(sizes)]}
   },target)
   await page.mouse.up()
   await page.waitForTimeout(950)
   results.push(result)
   await shot(name+'-rotated'+pass)
 }
 const result={name,hardware,startup,results,errors,network,warnings:warnings.slice(0,3)}
 console.log(JSON.stringify(result,null,2))
 writeFileSync(resolve(out,name+'-benchmark.json'),JSON.stringify(result,null,2))
}finally {await browser.close()}
