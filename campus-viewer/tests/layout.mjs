import {launch,viewer} from './launch.mjs'
import assert from 'node:assert/strict'
import {writeFileSync} from 'node:fs'
import {resolve} from 'node:path'
import {out} from './launch.mjs'
const engine=process.env.ENGINE||'chromium'
const {browser,page,open,shot,errors,network,warnings}=await launch({engine,width:390,height:844,dpr:2,touch:true})
const report=[]
try{
 await page.emulateMedia({reducedMotion:'reduce'})
 await open(viewer)
 const wait=t=>page.waitForSelector('body[data-view="'+t+'"]',{timeout:25000})
 await wait('pano/garden')
 for(const [width,height] of [[390,844],[320,568],[844,390],[568,320],[768,1024],[1024,768],[1440,900],[1920,1080]]){
   await page.setViewportSize({width,height})
   for(const target of ['pano/garden','model/library','print/entry']){
     await page.evaluate(t=>{location.hash=t},target)
     await wait(target)
     await page.waitForTimeout(target.startsWith('model')?660:220)
     const name=engine+'-layout-'+width+'x'+height+'-'+target.split('/')[0]
     if(width!==1920)await shot(name,50)
     const overlap=await page.evaluate(()=>{
       const f=['#identity','nav','.actions','#info','#context','#tools','#layerBar','footer']
       const rects=f.map(s=>[s,document.querySelector(s).getBoundingClientRect()]).filter(([,r])=>r.width*r.height)
       const issues=[]
       for(const [s,r] of rects){
         if(r.x<-.6||r.y<-.6||r.right>innerWidth+.6||r.bottom>innerHeight+.6)issues.push([s,'offscreen'])
         for(const [o,b] of rects){
           if(o<=s)continue
           if(Math.min(r.right,b.right)-Math.max(r.x,b.x)>2&&Math.min(r.bottom,b.bottom)-Math.max(r.y,b.y)>2)issues.push([s,'overlaps',o])
         }
       }
       const active=document.querySelector('#strip [aria-current=true]').getBoundingClientRect()
       const rail=document.querySelector('#strip').getBoundingClientRect()
       if(active.x<rail.x-3||active.right>rail.right+3)issues.push(['active clipped',active.x,active.right,rail.x,rail.right])
       for(const btn of document.querySelectorAll('nav button,#context button:not([hidden]),.actions button')){
         const r=btn.getBoundingClientRect()
         if(!btn.contains(document.elementFromPoint(r.x+r.width/2,r.y+r.height/2)))issues.push(['covered',btn.id||btn.dataset.mode])
       }
       return issues
     })
     report.push([width,height,target,overlap])
     if(overlap.length)console.log('layout',width,height,target,overlap)
   }
 }
 console.log('Checked',report.length,'layouts')
 await page.locator('#browse').tap()
 await shot(engine+'-gallery')
 assert.equal(await page.locator('#grid button').count(),45)
 assert(await page.locator('#grid').evaluate(grid=>{
   const rows=[...grid.children].map(b=>b.getBoundingClientRect())
   return grid.scrollHeight>grid.clientHeight && rows.every((r,i)=>rows.slice(i+1).every(q=>Math.min(q.right,r.right)-Math.max(q.left,r.left)<1 ||Math.min(q.bottom,r.bottom)-Math.max(q.top,r.top)<1))
 }))
 assert.deepEqual(errors,[]);assert.deepEqual(network,[])
}finally{
  writeFileSync(resolve(out,engine+'-layout.json'),JSON.stringify({report,errors,network},null,2))
  console.log(errors,network,warnings.slice(0,2))
  await browser.close()
}
