// SPDX-License-Identifier: GPL-3.0-or-later
import {bounds,type Vec,type Room} from '@/lib/location';
import type {Axes} from './joystick';

export const clamp=(a:number,lo:number,hi:number)=>Math.max(lo,Math.min(hi,a));
export const near=.14;
const far=1350;
const tan=Math.tan(23*Math.PI/180);
const dot=(a:Vec,b:Vec)=>a[0]*b[0]+a[1]*b[1]+a[2]*b[2];

export type View={eye:Vec;right:Vec;up:Vec;forward:Vec;clip:Float32Array;aspect:number};
// The eye is the sole source of the camera's position. Distance only controls
// framing, movement speed and the step size for dolly/pan. It is not a pivot.
export type Pose={eye:Vec;yaw:number;pitch:number;distance:number};

function axes(yaw:number,pitch:number){
 const sy=Math.sin(yaw),cy=Math.cos(yaw),sp=Math.sin(pitch),cp=Math.cos(pitch);
 const right:Vec=[cy,-sy,0],up:Vec=[sy*sp,cy*sp,cp],forward:Vec=[sy*cp,cy*cp,-sp];
 return {right,up,forward};
}
export function camera(s:Pose,aspect:number):View{
 // Keep an immutable snapshot of the displayed frame for click rays.
 const eye:Vec=[...s.eye];
 const {right,up,forward}=axes(s.yaw,s.pitch);
 const sx=1/(tan*aspect),sy2=1/tan,sz=(far+near)/(far-near),tz=-2*near*far/(far-near);
 const clip=new Float32Array(16);
 for(let i=0;i<3;i++){
   clip[i*4]=right[i]*sx;clip[i*4+1]=up[i]*sy2;clip[i*4+2]=forward[i]*sz;clip[i*4+3]=forward[i];
 }
 clip[12]=-dot(eye,right)*sx;clip[13]=-dot(eye,up)*sy2;
 clip[15]=-dot(eye,forward);clip[14]=-dot(eye,forward)*sz+tz;
 return {eye,right,up,forward,clip,aspect};
}
export function project(m:Float32Array,x:number,y:number,z:number){
 const w=m[3]*x+m[7]*y+m[11]*z+m[15];
 return {u:.5+.5*(m[0]*x+m[4]*y+m[8]*z+m[12])/w,v:.5-.5*(m[1]*x+m[5]*y+m[9]*z+m[13])/w,w};
}
export function ray(c:View,u:number,v:number):Vec{
 const x=(2*u-1)*c.aspect*tan,y=(1-2*v)*tan,scale=1/Math.sqrt(1+x*x+y*y);
 return c.forward.map((f,i)=>(f+c.right[i]*x+c.up[i]*y)*scale) as Vec;
}

export function lookAt(eye:Vec,point:Vec):Pose{
 const x=point[0]-eye[0],y=point[1]-eye[1],z=eye[2]-point[2];
 return {eye:[...eye],yaw:Math.atan2(x,y),pitch:Math.atan2(z,Math.hypot(x,y)),distance:Math.hypot(x,y,z)};
}
export function home(point:Vec,room:Room|undefined,aspect:number,passage=false,close=false):Pose{
 const corridor=room?.id.startsWith('zhongyun-south');
 const span=room?room.span*1.2:passage?32:60;
 const yaw=corridor?clamp(1.5-aspect*.73,.22,1.22):passage?0:room?-.16:-.38;
 const pitch=corridor ? .77:room?1.05:passage?1.19:.9;
 const fit=corridor?clamp(16/Math.min(1.3,aspect),13,24):clamp(span/(2*tan*Math.min(1,aspect)),4,210);
 const distance=close?Math.min(fit,room?9:32):fit;
 const f=axes(yaw,pitch).forward;
 return {eye:point.map((v,i)=>v-f[i]*distance) as Vec,yaw,pitch,distance};
}
// Only the initial automatic approach moves the eye. No angular orbit.
// At any time the caller can adopt the visible frame without a jump.
export function approach(end:Pose,t:number,room?:Room):Pose{
 const back=end.distance*(room ? .9:2.65)*(1-clamp(t,0,1))**3;
 const f=axes(end.yaw,end.pitch).forward;
 return {...end,eye:end.eye.map((v,i)=>v-f[i]*back) as Vec,distance:end.distance+back};
}
export function turn(s:Pose,right:number,down:number){
 s.yaw+=right;
 s.pitch=clamp(s.pitch+down,-Math.PI*.499,Math.PI*.499);
}
export function lookDrag(s:Pose,dx:number,dy:number,height:number){
 const angle=clamp(2*tan*1.55/Math.max(1,height),.00145,.0034);
 turn(s,dx*angle,dy*angle);
}
function move(s:Pose,dx:number,dy:number,dz:number,room?:Room){
 const e=s.eye,c=room?.center,margin=room?Math.max(42,room.span*2.5):240;
 // A fit on a tall phone or an interrupted fly-in may start outside the
 // normal limits. Permit a gradual return, never teleport or clamp on look.
 const step=(n:number,d:number,lo:number,hi:number)=>clamp(n+d,Math.min(n,lo),Math.max(n,hi));
 e[0]=step(e[0],dx,(c?.[0]??bounds.west)-margin,(c?.[0]??bounds.east)+margin);
 e[1]=step(e[1],dy,(c?.[1]??bounds.south)-margin,(c?.[1]??bounds.north)+margin);
 e[2]=step(e[2],dz,(c?.[2]??0)+.25,c?c[2]+Math.max(margin,75):650);
}
export function zoom(s:Pose,multiplier:number,room?:Room){
 const min=room?1.3:2.1,max=room?Math.max(72,room.span*3.8):630;
 const distance=clamp(s.distance*multiplier,Math.min(min,s.distance),Math.max(max,s.distance));
 const shift=s.distance-distance,f=axes(s.yaw,s.pitch).forward;
 move(s,f[0]*shift,f[1]*shift,f[2]*shift,room);
 s.distance=distance;
}
export function pan(s:Pose,dx:number,dy:number,h:number,room?:Room){
 const u=2*s.distance*tan/Math.max(h,1);
 const {right:r,up:v}=axes(s.yaw,s.pitch);
 move(s,(dy*v[0]-dx*r[0])*u,(dy*v[1]-dx*r[1])*u,dy*v[2]*u,room);
}
export function walk(s:Pose,keys:Set<string>,dt:number,room?:Room,stick?:Axes){
 const down=(k:string)=>Number(keys.has('Key'+k));
 const along=down('W')-down('S')+(stick?.along??0);
 const side=down('D')-down('A')+(stick?.side??0),rise=down('E')-down('Q');
 if(!(along||side||rise))return false;
 const {right:r,forward:f}=axes(s.yaw,s.pitch);
 const speed=clamp(s.distance*.32,room?1.6:3,room?9:48);
 const x=along*f[0]+side*r[0],y=along*f[1]+side*r[1],z=along*f[2]+rise;
 const unit=speed*dt*(keys.has('ShiftLeft')||keys.has('ShiftRight')?2:1)/Math.max(1,Math.hypot(x,y,z));
 move(s,x*unit,y*unit,z*unit,room);
 return true;
}
