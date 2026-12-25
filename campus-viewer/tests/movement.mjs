import { launch, viewer, out } from './launch.mjs'
import { writeFileSync } from 'node:fs'
import { resolve } from 'node:path'
import assert from 'node:assert/strict'
const engine=process.env.ENGINE||'chromium'
const {page,browser,errors,network,warnings,open}=await launch({engine})
const report={}
try{
  // Observe actual draw submissions, not just the refresh callback frequency.
  await page.addInitScript(()=>{
    const proto=WebGL2RenderingContext.prototype
    window.drawn=0
    for(const name of ['drawArrays','drawElements','drawElementsInstanced']){
      const draw=proto[name]
      proto[name]=function(...args){window.drawn++;return draw.apply(this,args)}
    }
  })
  await open(viewer)
  for(const [mode,id] of [['pano','garden'],['model','all'],['model','lake']]){
    await page.evaluate(view=>location.hash=view,mode+'/'+id)
    await page.waitForSelector('body[data-view="'+mode+'/'+id+'"]',{timeout:20000})
    if(mode==='model')await page.waitForSelector('#model canvas[data-quality=native]',{timeout:12000})
    await page.waitForTimeout(700)
    const selector='#'+mode+' canvas'
    const hardware=await page.evaluate(sel=>{
      const canvas=document.querySelector(sel),gl=canvas.getContext('webgl2'),ext=gl.getExtension('WEBGL_debug_renderer_info')
      return [ext?gl.getParameter(ext.UNMASKED_RENDERER_WEBGL):gl.getParameter(gl.RENDERER),canvas.width,canvas.height]
    },selector)
    const results=[]
    for(let pass=0;pass<2;pass++){
      const [cx,cy]=await page.evaluate(sel=>{
        const canvas=document.querySelector(sel)
        for(const y of [505,410,460,535,380])for(const x of [680,721,610,805,555]){
          if(document.elementFromPoint(x,y)===canvas)return [x,y]
        }
        throw Error('No clear patch of canvas')
      },selector)
      await page.mouse.move(cx,cy)
      await page.mouse.down()
      const stats=await page.evaluate(async ([sel,cx,cy])=>{
        const c=document.querySelector(sel)
        const t=[],sizes=[],draws=[]
        let prev=window.drawn,heading=document.querySelector('#needle').style.transform
        const start=performance.now()
        let now=start
        do{
          now=await new Promise(done=>requestAnimationFrame(done))
          const dx=Math.sin((now-start)*.00295)*306
          c.dispatchEvent(new PointerEvent('pointermove',{pointerId:1,pointerType:'mouse',bubbles:true,buttons:1,clientX:cx+dx,clientY:cy+Math.sin((now-start)*.0022)*51}))
          if(now-start>350&&window.drawn>prev){
            t.push(now);sizes.push(c.width);draws.push(window.drawn-prev)
          }
          prev=window.drawn
        }while(now-start<3850)
        if(t.length<2)throw Error('No draw submissions during drag '+sel+' at '+cx+','+cy+' state '+c.dataset.quality)
        const d=t.slice(1).map((p,i)=>p-t[i]).sort((a,b)=>a-b)
        return {fps:+(1000*(t.length-1)/(t.at(-1)-t[0])).toFixed(1),frames:t.length,ms50:+d[Math.floor(.5*d.length)].toFixed(2),ms95:+d[Math.floor(.95*d.length)].toFixed(2),widths:[...new Set(sizes)],maxDraws:Math.max(...draws),rotated:heading!==document.querySelector('#needle').style.transform}
      },[selector,cx,cy])
      await page.mouse.up()
      if(mode==='model'){
        const t=Date.now()
        await page.waitForSelector('#model canvas[data-quality=native]',{timeout:5000})
        stats.settle=Date.now()-t
      }
      await page.waitForTimeout(1080)
      const count=await page.evaluate(()=>window.drawn)
      await page.waitForTimeout(250)
      stats.idleDraws=(await page.evaluate(()=>window.drawn))-count
      assert(stats.rotated && stats.frames>2)
      assert.equal(stats.idleDraws,0)
      results.push(stats)
    }
    report[mode+'/'+id]={hardware,results}
    console.log(mode+'/'+id,JSON.stringify(report[mode+'/'+id]))
  }
  assert.deepEqual(errors,[]);assert.deepEqual(network,[])
}finally{
  writeFileSync(resolve(out,engine+'-motion.json'),JSON.stringify({report,errors,network,warnings},null,2))
  await browser.close()
}
