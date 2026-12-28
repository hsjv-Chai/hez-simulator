// SPDX-License-Identifier: GPL-3.0-or-later
import {bounds,worldXY,planXY,inMap,planMark,surfaceMark,type Room,type Vec,type Marked} from '@/lib/location';
import {approach,camera,clamp,home,lookAt,lookDrag,near,pan,project,ray,turn,walk,zoom,type Pose,type View} from './camera';
import {intersect,type Geometry} from './mesh';
import {renderer} from './graphics';
import {pointers} from './pointers';
import {joystick} from './joystick';

export type Command='in'|'out'|'home'|'north';
export type Handle={mark:(p?:Marked)=>void;command:(c:Command)=>void;close:()=>void};
type Choose=(value:Marked)=>void;
// Pivot only the flag around its point. At the top of the plan an upright
// pin would disappear outside the frame, especially on a small phone.
export function pinTurn(u:number,v:number){
 if(u<.055||u>.945)return (u<.5?1:-1)*(v<.18?135:v>.82?45:90);
 return v<.18?180:0;
}
function pin(el:HTMLElement,u:number,v:number,show:boolean){
 el.hidden=!show||u<0||v<0||u>1||v>1;
 if(!el.hidden){
   el.style.left=(100*u)+'%';el.style.top=(100*v)+'%';
   el.style.transform='rotate('+pinTurn(u,v)+'deg)';
 }
}

export function attachPlan(el:HTMLDivElement,img:HTMLImageElement,marker:HTMLElement,choice:Marked|undefined,choose:Choose):Handle{
 let scale=1,dx=0,dy=0,width=0,height=0,p=choice;
 const artwork=img.parentElement!;
 const measure=()=>{
   const unit=Math.min(el.clientWidth/bounds.width,el.clientHeight/bounds.height);
   return {w:bounds.width*unit,h:bounds.height*unit};
 };
 function draw(){
   const {w,h}=measure();
   if(!width&&w>0){
     scale=p?clamp(1550/w,1.7,4.5):clamp(.79*el.clientHeight/h,1,2.6);
     if(p){
       const {u,v}=planXY(p.target.x,p.target.y);
       dx=(.5-u)*w*scale;dy=(.5-v)*h*scale;
     }
   }
   width=w*scale;height=h*scale;
   const padx=Math.max(0,(width-el.clientWidth)*.5),pady=Math.max(0,(height-el.clientHeight)*.5);
   dx=clamp(dx,-padx,padx);dy=clamp(dy,-pady,pady);
   artwork.style.width=width+'px';artwork.style.height=height+'px';
   artwork.style.fontSize=clamp(width/31,8,15.5)+'px';
   artwork.style.setProperty('--label-alpha',String(clamp((3600-width)/880,0,1)));
   artwork.style.transform='translate('+(dx+(el.clientWidth-width)*.5)+'px,'+(dy+(el.clientHeight-height)*.5)+'px)';
   if(p){
     const {u,v}=planXY(p.target.x,p.target.y);
     pin(marker,.5+(dx+(u-.5)*width)/el.clientWidth,.5+(dy+(v-.5)*height)/el.clientHeight,true);
   }else marker.hidden=true;
 }
 function resize(ratio:number,u=.5,v=.5){
   const next=clamp(scale/ratio,1,20),s=next/scale;
   dx=dx*s+(1-s)*(u-.5)*el.clientWidth;
   dy=dy*s+(1-s)*(v-.5)*el.clientHeight;
   scale=next;draw();
 }
 function tap(u:number,v:number){
   const a=.5+((u-.5)*el.clientWidth-dx)/width,b=.5+((v-.5)*el.clientHeight-dy)/height;
   if(a<0||a>1||b<0||b>1)return;
   const {x,y}=worldXY(a,b);
   choose(planMark(x,y));
 }
 const off=pointers(el,{tap,scale:resize,drag:(x,y)=>{dx+=x;dy+=y;draw()},rest:draw});
 function down(e:KeyboardEvent){
   if(e.key==='Enter'||e.key===' ')tap(.5,.5);
   else if(e.key==='+'||e.key==='=')resize(.7);
   else if(e.key==='-')resize(1.43);
   else if(e.key.startsWith('Arrow')){
     dx+=(e.key==='ArrowLeft'?1:e.key==='ArrowRight'?-1:0)*(e.shiftKey?2:22);
     dy+=(e.key==='ArrowUp'?1:e.key==='ArrowDown'?-1:0)*(e.shiftKey?2:22);
     draw();
   }else return;
   e.preventDefault();
 }
 el.addEventListener('keydown',down);
 const observer=new ResizeObserver(draw);observer.observe(el);draw();
 return {
   mark(v){p=v;draw()},
   command(c){if(c==='home'||c==='north'){scale=1;dx=0;dy=0;draw()}else resize(c==='in'?.66:1.5)},
   close(){off();observer.disconnect();el.removeEventListener('keydown',down)}
 };
}

export function attachModel(el:HTMLCanvasElement,marker:HTMLElement,compass:SVGSVGElement,pad:HTMLDivElement,mesh:Geometry,
   room:Room|undefined,choice:Marked|undefined,choose:Choose,software:boolean,onMiss:()=>void):Handle{
 const painter=renderer(el,mesh,room,software);
 const keys=new Set<string>();
 let state:Pose,view:View,frame=0,last=0,hold=false;
 let current=choice,point:Vec|undefined;
 function position(p?:Marked):Vec|undefined{
   const t=p?.target;
   if(!t)return;
   const top=t.z??intersect(mesh,[t.x,t.y,130],[0,0,-1])?.z??0;
   return [t.x,t.y,top];
 }
 function focus(force=false){
   let goal:Vec=point?[...point]:[0,110,0];
   const eye=current?.target.virtualEye;
   if(eye&&point){
     // A façade or the back of a cabinet can be invisible from the default
     // direction. Return to the chosen side, with the point at screen centre.
     state=lookAt(eye,point);
     return;
   }
   if(room&&!force){
     goal=[...room.center];
     if(point&&room.id.startsWith('zhongyun-south'))goal[0]=point[0];
     goal[2]+=.65;
   }
   const pass=current?.target.part==='看台后南北通道';
   state=home(goal,room,el.clientWidth/Math.max(1,el.clientHeight),pass,force&&!!point);
 }
 function request(){if(!frame)frame=requestAnimationFrame(draw)}
 let shown:Pose|undefined,started=0;
 let animating=!choice?.target.virtualEye&&!window.matchMedia('(prefers-reduced-motion: reduce)').matches;
 function takeControl(){
   if(!animating)return;
   // Freeze the current displayed eye before the very first input delta.
   animating=false;
   if(shown)state=shown;
   request();
 }
 function draw(now:number){
   frame=0;
   const w=el.clientWidth,h=el.clientHeight;
   if(!w||!h)return;
   const dt=Math.min(.06,Math.max(0,(now-last)/1000));last=now;
   const active=walk(state,keys,dt,room,stick.axes);
   let pose=state;
   if(animating){
     if(!started)started=now;
     const t=(now-started)/(room?410:610);
     pose=approach(state,t,room);
     animating=t<1;
   }
   shown=pose;
   view=camera(pose,w/h);painter.draw(view,w,h,hold||active||animating);
   compass.style.transform='rotate('+(-state.yaw)+'rad)';
   if(point){
     const {u,v,w:depth}=project(view.clip,...point);pin(marker,u,v,depth>near);
   }else marker.hidden=true;
   if(active||animating)request();
 }
 point=position(current);focus();
 function pick(u:number,v:number){
   if(!view)return;
   takeControl();
   const d=ray(view,u,v),hit=intersect(mesh,view.eye,d,near);
   if(hit&&inMap(hit.x,hit.y)){
     choose(surfaceMark(hit,room,view.eye));return;
   }
   // The unmodelled ground is a real point on the z=0 plane, not a
   // guessed landmark. A missing interior stays with the chosen building.
   if(!room&&d[2]<-1e-5){
     const scale=-view.eye[2]/d[2];
     const x=view.eye[0]+d[0]*scale,y=view.eye[1]+d[1]*scale;
     if(scale>0&&inMap(x,y)){choose(planMark(x,y));return}
   }
   onMiss();
 }
 // If the two touches overlap in either order, the look finger must not
 // replace the pin, even if the user releases the stick first.
 let steering=false;
 const stick=joystick(pad,()=>{
   steering=true;takeControl();
   el.focus({preventScroll:true});
 },began=>{
   if(began)last=performance.now(); // discard time spent idle before movement
   request();
 });
 const off=pointers(el,{
   start:()=>{steering=stick.held;takeControl()},
   tap:(u,v)=>{if(!steering)pick(u,v)},
   drag:(dx,dy,panning)=>{
     if(panning)pan(state,dx,dy,el.clientHeight,room);
     else lookDrag(state,dx,dy,el.clientHeight);
     hold=true;request();
   },
   scale:(s)=>{takeControl();zoom(state,s,room);hold=true;request()},
   rest:()=>{hold=false;request()}
 });
 const movement=new Set(['KeyW','KeyA','KeyS','KeyD','KeyQ','KeyE','ShiftLeft','ShiftRight']);
 function down(e:KeyboardEvent){
   if(e.ctrlKey||e.metaKey||e.altKey||e.isComposing||document.hidden)return;
   const field=e.target as HTMLElement|null;
   if(field?.closest('input,textarea,select,[contenteditable=true]'))return;
   if(movement.has(e.code)){
     keys.add(e.code);
     if(!e.code.startsWith('Shift')){e.preventDefault();takeControl();request()}
     return;
   }
   if(field!==el)return;
   if(!['Enter',' ','=','+','-','ArrowLeft','ArrowRight','ArrowUp','ArrowDown'].includes(e.key))return;
   takeControl();
   if(e.key==='Enter'||e.key===' ')pick(.5,.5);
   else if(e.key==='='||e.key==='+')zoom(state,.78,room);
   else if(e.key==='-')zoom(state,1.28,room);
   else {
     const step=(e.shiftKey?1:4)*Math.PI/180;
     turn(state,e.key==='ArrowLeft'?-step:e.key==='ArrowRight'?step:0,
       e.key==='ArrowUp'?-step:e.key==='ArrowDown'?step:0);
   }
   e.preventDefault();request();
 }
 const up=(e:KeyboardEvent)=>{if(keys.delete(e.code))request()};
 const stop=()=>{keys.clear();stick.reset();steering=true;hold=false;request()};
 const onFocus=(e:FocusEvent)=>{if((e.target as HTMLElement)?.matches?.('input,select,textarea'))stop()};
 const observer=new ResizeObserver(request);observer.observe(el);
 window.addEventListener('keydown',down);window.addEventListener('keyup',up);
 window.addEventListener('blur',stop);document.addEventListener('visibilitychange',stop);
 document.addEventListener('focusin',onFocus);
 request();
 return {
   mark(p){current=p;point=position(current);request()},
   command(c){
     takeControl();
     if(c==='home'){stop();focus(true)}
     else if(c==='north')state.yaw=0;
     else zoom(state,c==='in'?.7:1.43,room);
     request();el.focus({preventScroll:true});
   },
   close(){
     off();stick.close();observer.disconnect();cancelAnimationFrame(frame);
     window.removeEventListener('keydown',down);window.removeEventListener('keyup',up);
     window.removeEventListener('blur',stop);document.removeEventListener('visibilitychange',stop);
     document.removeEventListener('focusin',onFocus);painter.drop();
   }
 };
}
