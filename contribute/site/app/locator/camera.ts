// SPDX-License-Identifier: GPL-3.0-or-later
import {bounds,type Vec,type Room} from '@/lib/location';

export const clamp=(a:number,lo:number,hi:number)=>Math.max(lo,Math.min(hi,a));
export const near=.14;
const far=1350;
const tan=Math.tan(23*Math.PI/180);
const dot=(a:Vec,b:Vec)=>a[0]*b[0]+a[1]*b[1]+a[2]*b[2];

export type View={eye:Vec;right:Vec;up:Vec;forward:Vec;clip:Float32Array;aspect:number};
export type Pose={focus:Vec;yaw:number;pitch:number;distance:number};
export function camera(s:Pose,aspect:number):View{
 const {focus,yaw,pitch,distance}=s;
 const sy=Math.sin(yaw),cy=Math.cos(yaw),sp=Math.sin(pitch),cp=Math.cos(pitch);
 const right:Vec=[cy,-sy,0],up:Vec=[sy*sp,cy*sp,cp],forward:Vec=[sy*cp,cy*cp,-sp];
 const eye:Vec=[focus[0]-forward[0]*distance,focus[1]-forward[1]*distance,focus[2]-forward[2]*distance];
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
export function home(focus:Vec,room:Room|undefined,aspect:number,passage=false):Pose{
 // The long south corridors are only a few metres wide. Start a little
 // above the floor with a view along the corridor, even on portrait phones.
 if(room?.id.startsWith('zhongyun-south')){
   return {focus:[...focus],distance:clamp(16/Math.min(1.3,aspect),13,24),
     pitch:.77,yaw:clamp(1.5-aspect*.73,.22,1.22)};
 }
 const span=room?room.span*1.2:passage?32:60;
 return {focus:[...focus],distance:clamp(span/(2*tan*Math.min(1,aspect)),4,210),
  pitch:room?1.05:passage?1.19:.9,yaw:passage?0:room?-.16:-.38};
}
function bound(s:Pose,room?:Room){
 const a=s.focus,c=room?.center;
 const margin=room?room.span*.61+1:0;
 a[0]=clamp(a[0],c?c[0]-margin:bounds.west,c?c[0]+margin:bounds.east);
 a[1]=clamp(a[1],c?c[1]-margin:bounds.south,c?c[1]+margin:bounds.north);
 a[2]=clamp(a[2],c?c[2]-.2:.1,c?c[2]+10:75);
}
export function turn(s:Pose,dx:number,dy:number){
 s.yaw-=dx*.006;
 s.pitch=clamp(s.pitch+dy*.005,.065,Math.PI*.499);
}
export function zoom(s:Pose,multiplier:number,room?:Room){
 s.distance=clamp(s.distance*multiplier,room?1.3:2.1,room?Math.max(72,room.span*3.8):630);
}
export function pan(s:Pose,dx:number,dy:number,h:number,room?:Room){
 const u=2*s.distance*tan/h,right=-dx*u,north=dy*u/Math.max(.25,Math.sin(s.pitch));
 s.focus[0]+=right*Math.cos(s.yaw)+north*Math.sin(s.yaw);
 s.focus[1]+=-right*Math.sin(s.yaw)+north*Math.cos(s.yaw);
 bound(s,room);
}
export function walk(s:Pose,keys:Set<string>,dt:number,room?:Room){
 const down=(k:string)=>Number(keys.has('Key'+k));
 const along=down('W')-down('S'),side=down('D')-down('A'),rise=down('E')-down('Q');
 if(!(along||side||rise))return false;
 const speed=clamp(s.distance*.32,room?1.6:3,room?9:48);
 const unit=speed*dt*(keys.has('ShiftLeft')||keys.has('ShiftRight')?2:1)/Math.hypot(along,side,rise);
 // Forward follows the centre ray. Near an overhead view it moves toward
 // the top of the view; at ground level the centre glides over the floor.
 const y=Math.cos(s.pitch),horizontal=along*Math.max(.58,y),vertical=along*Math.sin(s.pitch)*clamp((y-.12)*1.8,0,1);
 s.focus[0]+=(Math.sin(s.yaw)*horizontal+Math.cos(s.yaw)*side)*unit;
 s.focus[1]+=(Math.cos(s.yaw)*horizontal-Math.sin(s.yaw)*side)*unit;
 s.focus[2]+=(rise-vertical)*unit;
 bound(s,room);
 return true;
}
