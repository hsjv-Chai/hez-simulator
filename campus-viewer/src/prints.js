import { gestures,clamp } from './gestures.js'

export function createPrint(host,update){
  let image=null,item=null,active=false,token=0
  let w=0,h=0,fit=1,scale=1,x=0,y=0,scheduled=0
  function draw(){
    scheduled=0
    if(!active||!item||!image)return
    const dx=Math.max(0,(item.width*fit*scale-w)/2)
    const dy=Math.max(0,(item.height*fit*scale-h)/2)
    x=clamp(x,-dx,dx);y=clamp(y,-dy,dy)
    image.style.transform='translate3d('+x+'px,'+y+'px,0) scale('+scale+')'
    host.classList.toggle('zoomed',scale>1.001)
    update({zoom:scale,oneToOne:Math.abs(fit*scale*(devicePixelRatio||1)-1)<.005})
  }
  function request(){
    if(!scheduled&&active)scheduled=requestAnimationFrame(draw)
  }
  function resize(){
    if(!active||!image)return
    w=Math.max(1,host.clientWidth);h=Math.max(1,host.clientHeight)
    fit=Math.min(w/item.width,h/item.height)
    image.style.width=item.width*fit+'px'
    image.style.height=item.height*fit+'px'
    request()
  }
  function reset(){
    scale=1;x=0;y=0;request()
  }
  function zoom(factor,cx,cy,exact=false){
    if(!active||!image)return
    const rect=host.getBoundingClientRect()
    const px=Number.isFinite(cx)?cx-rect.left-w*.5:0,py=Number.isFinite(cy)?cy-rect.top-h*.5:0
    const next=clamp(scale*factor,exact?0:Math.min(1,scale),Math.max(9,3/fit))
    x=px+(x-px)*next/scale;y=py+(y-py)*next/scale
    scale=next
    request()
  }
  gestures(host,{
    drag(dx,dy){x+=dx;y+=dy;request()},zoom,
    double(cx,cy){if(scale>1.04)reset();else zoom(Math.max(2.35,1/(fit*(devicePixelRatio||1))),cx,cy)}
  })
  new ResizeObserver(resize).observe(host)
  async function show(shot){
    const mine=++token
    const resume=!active&&item===shot&&image
    active=true
    if(!image||item!==shot){
      const img=new Image()
      img.alt=shot.name+' · 原版渲染'
      img.draggable=false
      img.src='assets/prints/'+shot.id+'.png'
      await img.decode()
      if(mine!==token)return
      if(img.naturalWidth!==shot.width||img.naturalHeight!==shot.height)throw Error('原图不完整')
      host.replaceChildren(img);image=img;item=shot
    }
    if(!resume)reset()
    resize()
    await new Promise(requestAnimationFrame)
  }
  return {show,reset,resize,zoom,pixels(){zoom(1/(fit*scale*(devicePixelRatio||1)),undefined,undefined,true)},hide(){token++;active=false}}
}
