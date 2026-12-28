// SPDX-License-Identifier: GPL-3.0-or-later
// A short tap and a drag have separate lifecycles. Releasing the last finger
// after a pinch must never replace a previously confirmed point.
type Actions={
  start?:()=>void;
  tap:(u:number,v:number)=>void;
  drag:(x:number,y:number,panning:boolean)=>void;
  scale:(ratio:number,u:number,v:number)=>void;
  rest:()=>void;
};
export function pointers(el:HTMLElement,a:Actions){
 type Pt={x:number;y:number};
 const fingers=new Map<number,Pt>();
 let started:Pt={x:0,y:0},moved=false;
 const pos=(e:PointerEvent)=>({x:e.clientX,y:e.clientY});
 const two=()=>{
   const [f,g]=fingers.values();
   return {x:(f.x+g.x)/2,y:(f.y+g.y)/2,d:Math.hypot(f.x-g.x,f.y-g.y)};
 };
 function down(e:PointerEvent){
   if(e.button!==0&&e.button!==1&&e.button!==2)return;
   if(!fingers.size){a.start?.();started=pos(e);moved=e.button!==0}
   else moved=true;
   fingers.set(e.pointerId,pos(e));
   el.focus({preventScroll:true});el.setPointerCapture(e.pointerId);
 }
 function move(e:PointerEvent){
   const last=fingers.get(e.pointerId);
   if(!last)return;
   if(!moved&&Math.hypot(e.clientX-started.x,e.clientY-started.y)<5)return;
   moved=true;
   const before=fingers.size===2?two():null;
   const next=pos(e);fingers.set(e.pointerId,next);
   if(before){
     const pair=two(),box=el.getBoundingClientRect();
     if(before.d>5&&pair.d>5)a.scale(before.d/pair.d,(before.x-box.x)/box.width,(before.y-box.y)/box.height);
     a.drag(pair.x-before.x,pair.y-before.y,true);
   }else if(fingers.size===1)a.drag(next.x-last.x,next.y-last.y,!!(e.buttons&6)||e.shiftKey);
 }
 function up(e:PointerEvent){
   if(!fingers.has(e.pointerId))return;
   const clicked=e.type==='pointerup'&&!moved&&e.button===0&&fingers.size===1&&Math.hypot(e.clientX-started.x,e.clientY-started.y)<6;
   fingers.delete(e.pointerId);
   if(el.hasPointerCapture(e.pointerId))el.releasePointerCapture(e.pointerId);
   if(!fingers.size){
     if(clicked){
       const box=el.getBoundingClientRect();
       a.tap((e.clientX-box.left)/box.width,(e.clientY-box.top)/box.height);
     }
     a.rest();
   }
 }
 let timer=0;
 function wheel(e:WheelEvent){
   if(!e.deltaY)return;
   e.preventDefault();
   const box=el.getBoundingClientRect();
   const factor=e.deltaMode===1?15:e.deltaMode===2?box.height:1;
   a.scale(Math.exp(Math.min(.55,Math.max(-.55,e.deltaY*factor*.0016))),(e.clientX-box.x)/box.width,(e.clientY-box.y)/box.height);
   window.clearTimeout(timer);timer=window.setTimeout(a.rest,125);
 }
 const context=(e:MouseEvent)=>e.preventDefault();
 el.addEventListener('pointerdown',down);
 el.addEventListener('pointermove',move);
 el.addEventListener('pointerup',up);
 el.addEventListener('pointercancel',up);
 el.addEventListener('lostpointercapture',up);
 el.addEventListener('wheel',wheel,{passive:false});
 el.addEventListener('contextmenu',context);
 return ()=>{
   window.clearTimeout(timer);fingers.clear();
   el.removeEventListener('pointerdown',down);
   el.removeEventListener('pointermove',move);
   el.removeEventListener('pointerup',up);
   el.removeEventListener('pointercancel',up);
   el.removeEventListener('lostpointercapture',up);
   el.removeEventListener('wheel',wheel);
   el.removeEventListener('contextmenu',context);
 };
}
