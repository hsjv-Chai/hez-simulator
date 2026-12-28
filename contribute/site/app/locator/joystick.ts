// SPDX-License-Identifier: GPL-3.0-or-later
// Adapted from HZ2-Binjiang contributors (2026), src/stroll.js.
// Only the input is shared. The picker can also fly to a façade or an upper floor.
export type Axes={side:number;along:number};

export function stickAxes(dx:number,dy:number,radius:number):Axes{
 const length=Math.hypot(dx,dy);
 if(length<4||radius<=0)return {side:0,along:0};
 const divisor=Math.max(radius,length);
 return {side:dx/divisor,along:-dy/divisor};
}

// This pad and the canvas are siblings. Capture only the steering finger,
// leaving the canvas its own, independent look / pan / zoom gestures.
export function joystick(el:HTMLDivElement,start:()=>void,change:(began:boolean)=>void){
 const thumb=el.querySelector('b')!;
 let id:number|null=null;
 let axes:Axes={side:0,along:0};
 function steer(e:PointerEvent){
   if(id!==e.pointerId)return;
   const box=el.getBoundingClientRect(),radius=box.width*.314;
   const next=stickAxes(e.clientX-box.left-box.width/2,e.clientY-box.top-box.height/2,radius);
   if(next.side===axes.side&&next.along===axes.along)return;
   const began=!(axes.side||axes.along);
   axes=next;
   thumb.style.transform='translate('+axes.side*radius+'px,'+-axes.along*radius+'px)';
   change(began);
 }
 function down(e:PointerEvent){
   if(id!==null||e.button!==0)return;
   e.preventDefault();
   el.setPointerCapture(e.pointerId);
   id=e.pointerId;el.dataset.held='true';
   start();steer(e);
 }
 function reset(){
   if(id===null)return;
   const old=id;id=null;
   axes={side:0,along:0};
   delete el.dataset.held;
   thumb.style.transform='';
   if(el.hasPointerCapture(old))el.releasePointerCapture(old);
   change(false);
 }
 function up(e:PointerEvent){if(id===e.pointerId)reset()}
 const menu=(e:MouseEvent)=>e.preventDefault();
 const ends=['pointerup','pointercancel','lostpointercapture'] as const;
 el.addEventListener('pointerdown',down);
 el.addEventListener('pointermove',steer);
 el.addEventListener('contextmenu',menu);
 for(const event of ends)el.addEventListener(event,up);
 return {
   get axes(){return axes},
   get held(){return id!==null},
   reset,
   close(){
     reset();
     el.removeEventListener('pointerdown',down);
     el.removeEventListener('pointermove',steer);
     el.removeEventListener('contextmenu',menu);
     for(const event of ends)el.removeEventListener(event,up);
   }
 };
}
