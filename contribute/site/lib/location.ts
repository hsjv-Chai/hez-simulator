// SPDX-License-Identifier: GPL-3.0-or-later
import raw from './coverage.json';
import placesJson from './places.json';
import type {Details,Place,Target} from './intake';

export type Placement=Pick<Details,'place'|'other'|'target'>;
export type Marked=Placement & {target:Target};
export type MeshFile={url:string;bytes:number;sha256:string;count:number};
export type Vec=[number,number,number];
type Zone={place:string;priority:number;label?:string;polygon:number[][]};
export type Room={
  id:string;place:string;floor:string;label:string;center:Vec;span:number;
  footprints:number[][][];file:MeshFile;
};
type Landmark={place:string;text:string;x:number;y:number};
type ModelIndex={labels:Landmark[];frame:'bj31';extent:[number,number,number,number];zones:Zone[];rooms:Room[];exterior:MeshFile};
export const coverage=raw as unknown as ModelIndex;
const [west,south,east,north]=coverage.extent;
export const bounds={west,south,east,north,width:east-west,height:north-south};
export const places=placesJson as Place[];
export function label(id:string,other=''){
  if(id==='other')return other||'其他位置';
  if(id==='grounds')return '校园场地';
  if(id==='pool')return '原游泳馆';
  return places.find(p=>p.id===id)?.name||'未指定';
}
export const roomById=(id?:string)=>coverage.rooms.find(t=>t.id===id);
export function displayRoom(r:Room){
  const title=r.label.replace(label(r.place),'').trim();
  return r.floor&&!title.includes(r.floor)?r.floor+' '+title:title;
}
export function describe(p:Placement){
  const t=p.target;
  const place=p.place==='other'?'':label(p.place);
  if(!t)return label(p.place,p.other);
  const area=roomById(t.area);
  const room=area?displayRoom(area):'';
  const part=t.kind==='manual'?p.other.trim():t.part;
  const fields=[place,room,room&&part.startsWith(room)?part.slice(room.length):part];
  return fields.filter((s,i)=>s&&fields.indexOf(s)===i).join(' · ')||'校园位置';
}
export function positionRecord(p:Placement){
  const t=p.target;
  if(!t)return '';
  const area=roomById(t.area);
  const source={map:'俯视落点',model:'室外表面',room:'室内表面',manual:'手写位置，平面点仅供参考'}[t.kind];
  return [describe(p),source,area&&area.floor?'楼层 '+area.floor:'',
   '联合场景 31 · '+t.frame+' · 模型坐标（米）',
   'X 东 '+t.x.toFixed(3)+'  Y 北 '+t.y.toFixed(3)+(t.z===null?'':'  Z 高 '+t.z.toFixed(3))].filter(Boolean).join('　');
}
export function inMap(x:number,y:number){
  return x>=west&&x<=east&&y>=south&&y<=north;
}
const round=(n:number)=>Math.round(n*1000)/1000;
export function worldXY(u:number,v:number){
  return {x:round(west+u*bounds.width),y:round(north-v*bounds.height)};
}
export function planXY(x:number,y:number){
  return {u:(x-west)/bounds.width,v:(north-y)/bounds.height};
}
// Ray crossing tests classify a point, never move it. Include polygon edges.
export function inside(x:number,y:number,ring:number[][]){
  let odd=false;
  for(let i=0,j=ring.length-1;i<ring.length;j=i++){
    const [ax,ay]=ring[j],[bx,by]=ring[i];
    if(x>=Math.min(ax,bx)&&x<=Math.max(ax,bx)&&y>=Math.min(ay,by)&&y<=Math.max(ay,by)
      &&Math.abs((x-ax)*(by-ay)-(y-ay)*(bx-ax))<1e-7)return true;
    if((ay>y)!==(by>y)&&x<(bx-ax)*(y-ay)/(by-ay)+ax)odd=!odd;
  }
  return odd;
}
const zones=coverage.zones.slice().sort((a,b)=>b.priority-a.priority);
export const zoneAt=(x:number,y:number)=>zones.find(z=>inside(x,y,z.polygon));
export const inRoom=(r:Room,x:number,y:number)=>r.footprints.some(p=>inside(x,y,p));
export function planMark(x:number,y:number):Marked{
  x=round(x);y=round(y);
  const zone=zoneAt(x,y);
  // Every point on the plan is a location, even outside named polygons.
  return {place:zone?.place||'grounds',other:'',
    target:{frame:'bj31',kind:'map',x,y,z:null,part:zone?.label||''}};
}
export type Hit={x:number;y:number;z:number;part:string;place:string};
export function surfaceMark(hit:Hit,room?:Room,eye?:Vec):Marked {
  const x=round(hit.x),y=round(hit.y),z=round(hit.z);
  const zone=zoneAt(x,y);
  const anonymous=!hit.part||/^(场地边界|草坪|硬地)$/.test(hit.part);
  const place=room?.place||hit.place||zone?.place||(anonymous?'':'grounds');
  if(!place)return planMark(x,y);
  return {place,other:'',target:{frame:'bj31',kind:room?'room':'model',x,y,z,
    part:hit.part||zone?.label||'',...(room?{area:room.id}:{}),
    ...(eye?{virtualEye:eye.map(round) as Vec}:{})}};
}
// The published inbox accepts a separate "other" only on flat manual points.
// A surface description can include the contributor's detail alongside the part
// name. Keep the original 3D hit, room, and view intact for review and export.
const detailSeparator=' · ';
export function editMark(saved:Marked):{point:Marked;detail:string}{
  const t=saved.target;
  if(t.kind==='manual'){
    const point=planMark(t.x,t.y);
    if(saved.place!=='other')point.place=saved.place;
    return {point,detail:saved.other};
  }
  const split=t.part.indexOf(detailSeparator);
  if(split<0)return {point:saved,detail:''};
  return {point:{...saved,target:{...t,part:t.part.slice(0,split)}},
    detail:t.part.slice(split+detailSeparator.length)};
}
export function writtenMark(mark:Marked,text:string):Marked{
  const {point}=editMark(mark);
  const detail=text.trim();
  if(!detail)return point;
  const {x,y,part,kind}=point.target;
  if(kind==='room'||kind==='model'||part){
    return {...point,target:{...point.target,part:part+detailSeparator+detail}};
  }
  return {place:point.place==='grounds'?'other':point.place,other:detail,
    target:{frame:'bj31',kind:'manual',x,y,z:null,part:''}};
}
export function detailLimit(mark:Marked){
  const {part,kind}=mark.target;
  return kind==='map'&&!part?50:Math.min(50,60-part.length-detailSeparator.length);
}
export function validLocation(p:Placement){
  if(!p.place)return false;
  const t=p.target;
  if(!t)return p.place!=='grounds'&&(p.place==='other'?!!p.other.trim():!p.other);
  if(!inMap(t.x,t.y))return false;
  if(t.virtualEye){
    if(t.z===null||t.kind==='map'||t.kind==='manual')return false;
    const [a,b,c]=t.virtualEye,distance=Math.hypot(t.x-a,t.y-b,t.z-c);
    if(distance<.05||distance>1350)return false;
  }
  if(t.kind==='manual')return !!p.other.trim()&&!t.area&&t.z===null;
  if(p.place==='other'||p.other)return false;
  if(t.kind==='room'){
    const room=roomById(t.area);
    if(!room||room.place!==p.place||t.z===null)return false;
    // Include wall faces, jambs and projecting details outside the floor outline.
    return Math.hypot(t.x-room.center[0],t.y-room.center[1])<=room.span+2;
  }
  return t.area===undefined&&(t.kind==='map'?t.z===null:t.z!==null);
}
