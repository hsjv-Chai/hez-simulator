export const clamp=(n,min,max)=>Math.max(min,Math.min(max,n))
export const rad=Math.PI/180
export const reduceMotion=()=>matchMedia('(prefers-reduced-motion: reduce)').matches
export function gestures(node,{drag,zoom,stop=()=>{},release=()=>{},double}){
  const pointers=new Map()
  let mid=null,span=0,lastTap=null
  function track(){
    const [p,q]=pointers.values()
    if(!p)return [null,0]
    if(!q)return [[p.x,p.y],0]
    return [[(p.x+q.x)*.5,(p.y+q.y)*.5],Math.hypot(p.x-q.x,p.y-q.y)]
  }
  node.addEventListener('pointerdown',e=>{
    if(e.button!==0)return
    node.setPointerCapture(e.pointerId)
    node.classList.add('grabbing')
    pointers.set(e.pointerId,{x:e.clientX,y:e.clientY,startX:e.clientX,startY:e.clientY,t:performance.now(),single:pointers.size===0})
    if(pointers.size>1){ for(const p of pointers.values())p.single=false;lastTap=null}
    ;[mid,span]=track()
    stop()
  })
  node.addEventListener('pointermove',e=>{
    const p=pointers.get(e.pointerId)
    if(!p||!mid)return
    p.x=e.clientX;p.y=e.clientY
    const [next,d]=track()
    if(span>5&&d>5)zoom(d/span,...mid)
    drag(next[0]-mid[0],next[1]-mid[1],next[0],next[1],e.timeStamp)
    mid=next;span=d
  })
  function finish(e){
    const p=pointers.get(e.pointerId)
    if(!p)return
    pointers.delete(e.pointerId)
    ;[mid,span]=track()
    if(!pointers.size){
      node.classList.remove('grabbing')
      if(e.type==='pointerup'&&p.single)release()
      if(e.type==='pointerup'&&p.single&&e.pointerType==='touch'&&performance.now()-p.t<360&&Math.hypot(p.x-p.startX,p.y-p.startY)<10){
        if(lastTap&&p.t-lastTap.t<360&&Math.hypot(p.x-lastTap.x,p.y-lastTap.y)<24){
          double(p.x,p.y);lastTap=null
        }else lastTap=p
      }
    }
  }
  for(const t of ['pointerup','pointercancel','lostpointercapture'])node.addEventListener(t,finish)
  node.addEventListener('dblclick',e=>{e.preventDefault();double(e.clientX,e.clientY)})
  node.addEventListener('wheel',e=>{
    e.preventDefault()
    const delta=e.deltaY*(e.deltaMode===1?18:e.deltaMode===2?node.clientHeight:1)
    zoom(Math.exp(-clamp(delta*(e.ctrlKey?.012:.00175),-.55,.55)),e.clientX,e.clientY)
  },{passive:false})
  // Safari trackpad pinch.
  let prev=1
  node.addEventListener('gesturestart',e=>{prev=1;e.preventDefault()})
  node.addEventListener('gesturechange',e=>{e.preventDefault();zoom(e.scale/prev,e.clientX,e.clientY);prev=e.scale})
}
