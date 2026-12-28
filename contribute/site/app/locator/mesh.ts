// SPDX-License-Identifier: GPL-3.0-or-later
// Metre coordinates always stay in scene 31's original Blender axes.
import {gunzipSync} from 'fflate';
import {asset} from '@/lib/asset';
import {digest} from '@/lib/intake';
import {coverage,type Hit,type MeshFile,type Vec} from '@/lib/location';

type Group={start:number;end:number;place:string;part:string;decor:boolean;lo:Vec;hi:Vec};
export type Geometry={xyz:Float32Array;colors:Uint8Array;groups:Group[]};
type Header={v:number;o:Vec;u:Vec;g:[string,string,string,number,number][]};
const cache=new Map<string,Promise<Geometry>>();
const packs=new Map<string,Promise<ArrayBuffer>>();
async function fetchModel(url:string,limit:number){
 const controller=new AbortController();
 const timeout=setTimeout(()=>controller.abort(),limit);
 try{
   const res=await fetch(url,{credentials:'omit',redirect:'error',referrerPolicy:'no-referrer',signal:controller.signal});
   if(!res.ok)throw Error('mesh');
   return await res.arrayBuffer();
 }finally{clearTimeout(timeout)}
}

async function readBuffer(file:MeshFile){
 const url=asset(file.url);
 if(url.startsWith('data:')){
   const binary=atob(url.slice(url.indexOf(',')+1));
   const data=new Uint8Array(binary.length);
   for(let i=0;i<data.length;i++)data[i]=binary.charCodeAt(i);
   return data.buffer;
 }
 if(!url.startsWith('./picker/'))return fetchModel(url,15000);
 const [base,offset]=url.split('#'),start=Number(offset);
 if(!Number.isSafeInteger(start)||start<0)throw Error('mesh offset');
 let task=packs.get(base);
 if(!task){
  task=fetchModel(base,45000).catch(e=>{packs.delete(base);throw e});
  packs.set(base,task);
 }
 const data=await task;
 return data.slice(start,start+file.bytes);
}
async function unpack(file:MeshFile):Promise<Geometry>{
 const buf=await readBuffer(file);
 if(file.bytes!==buf.byteLength||await digest(buf)!==file.sha256){
   packs.delete(asset(file.url).split('#')[0]);throw Error('mesh digest');
 }
 const raw=gunzipSync(new Uint8Array(buf)),dv=new DataView(raw.buffer,raw.byteOffset,raw.length);
 const offset=4+dv.getUint32(0,true);
 const meta=JSON.parse(new TextDecoder().decode(raw.subarray(4,offset))) as Header;
 if(meta.v!==1||raw.length!==offset+file.count*18)throw Error('mesh length');
 const {o,u}=meta,xyz=new Float32Array(file.count*9),colors=new Uint8Array(file.count*9);
 const groups:Group[]=[];
 let cursor=0;
 for(const [place,part,color,len,decor] of meta.g){
   const start=cursor,end=cursor+len;
   if(len<=0||len%9||end>xyz.length)throw Error('mesh group');
   const lo:Vec=[Infinity,Infinity,Infinity],hi:Vec=[-Infinity,-Infinity,-Infinity];
   for(;cursor<end;cursor++){
     const j=cursor%3,v=dv.getInt16(offset+cursor*2,true)*u[j]+o[j];
     xyz[cursor]=v;lo[j]=Math.min(lo[j],v);hi[j]=Math.max(hi[j],v);
   }
   groups.push({start,end,place,part,decor:!!decor,lo,hi});
   const rgb=parseInt(color.slice(1),16),red=rgb>>16,green=(rgb>>8)&255,blue=rgb&255;
   // Flat face lighting is baked once, shared by WebGL and the CPU fallback.
   for(let k=start;k<end;k+=9){
     const ax=xyz[k+3]-xyz[k],ay=xyz[k+4]-xyz[k+1],az=xyz[k+5]-xyz[k+2];
     const bx=xyz[k+6]-xyz[k],by=xyz[k+7]-xyz[k+1],bz=xyz[k+8]-xyz[k+2];
     const nx=ay*bz-az*by,ny=az*bx-ax*bz,nz=ax*by-ay*bx;
     const length=Math.sqrt(nx*nx+ny*ny+nz*nz)||1;
     const up=Math.abs(nz)/length;
     const sun=Math.abs(nz*.79-nx*.52-ny*.32)/length;
     const light=.70+.22*up+.16*sun;
     const r=Math.min(255,red*light+2),g=Math.min(255,green*light+3),b=Math.min(255,blue*light+(1-up)*7);
     for(let i=k;i<k+9;i+=3){colors[i]=r;colors[i+1]=g;colors[i+2]=b}
   }
 }
 if(cursor!==xyz.length)throw Error('mesh incomplete');
 return {xyz,groups,colors};
}
export function loadGeometry(file:MeshFile){
 const old=cache.get(file.url);
 if(old)return old;
 const data=unpack(file).catch((e)=>{cache.delete(file.url);throw e});
 cache.set(file.url,data);
 if(cache.size>4){
   const first=[...cache.keys()].find(k=>!k.includes('/campus-'));
   if(first)cache.delete(first);
 }
 return data;
}

// Nearest double-sided triangle hit. Labels are read after intersection;
// no nearest-landmark distance or building-centre substitution is used.
export function intersect(mesh:Geometry,origin:Vec,dir:Vec,min=.05):Hit|null{
 const [ox,oy,oz]=origin,[dx,dy,dz]=dir,p=mesh.xyz;
 let best=Infinity,hit:Group|undefined;
 for(const group of mesh.groups){
   if(group.decor)continue;
   let begin=min,end=best;
   for(let d=0;d<3;d++){
     const o=origin[d],l=group.lo[d],h=group.hi[d],a=dir[d];
     if(Math.abs(a)<1e-10){if(o<l-1e-5||o>h+1e-5){end=-1;break}continue}
     const t1=(l-o)/a,t2=(h-o)/a;
     begin=Math.max(begin,Math.min(t1,t2));end=Math.min(end,Math.max(t1,t2));
   }
   if(end+1e-6<begin)continue;
   for(let k=group.start;k<group.end;k+=9){
     const x=p[k],y=p[k+1],z=p[k+2];
     const ax=p[k+3]-x,ay=p[k+4]-y,az=p[k+5]-z;
     const bx=p[k+6]-x,by=p[k+7]-y,bz=p[k+8]-z;
     const qx=dy*bz-dz*by,qy=dz*bx-dx*bz,qz=dx*by-dy*bx;
     const det=ax*qx+ay*qy+az*qz;
     if(Math.abs(det)<1e-10)continue;
     const tx=ox-x,ty=oy-y,tz=oz-z;
     const u=(tx*qx+ty*qy+tz*qz)/det;
     if(u< -1e-6||u>1.000001)continue;
     const fx=ty*az-tz*ay,fy=tz*ax-tx*az,fz=tx*ay-ty*ax;
     const v=(dx*fx+dy*fy+dz*fz)/det;
     if(v< -1e-6||u+v>1.000001)continue;
     const t=(bx*fx+by*fy+bz*fz)/det;
     if(t>=min&&t<best){best=t;hit=group}
   }
 }
 return hit?{x:ox+dx*best,y:oy+dy*best,z:oz+dz*best,part:hit.part,place:hit.place}:null;
}

// Pull a narrow section out of the upper gallery over the passage. The
// north end of the lane curves, so use its survey polygon, not a rectangle.
// The renderer and hit tests both receive exactly the same clipped geometry.
type Face=Vec[];
type Plane=(p:Vec)=>number;
function split(face:Face,plane:Plane):[Face,Face]{
 const kept:Face=[],inside:Face=[];
 let a=face[face.length-1],d=plane(a);
 for(const b of face){
   const e=plane(b);
   if((d>=0)!==(e>=0)){
     const u=d/(d-e);
     const x:Vec=[a[0]+(b[0]-a[0])*u,a[1]+(b[1]-a[1])*u,a[2]+(b[2]-a[2])*u];
     kept.push(x);inside.push(x);
   }
   (e>=0?inside:kept).push(b);
   a=b;d=e;
 }
 return [kept,inside];
}
function section(){
 const polygon=coverage.zones.find(z=>z.label==='看台后南北通道')!.polygon;
 const levels=Array.from(new Set(polygon.map(p=>p[1]))).sort((a,b)=>a-b);
 const strips=levels.slice(1).map((high,i)=>{
   const low=levels[i],at=(y:number)=>polygon.filter(p=>p[1]===y).map(p=>p[0]);
   const a=at(low),b=at(high);
   const edge=(p:number,q:number)=>(y:number)=>p+(y-low)/(high-low)*(q-p);
   const west=edge(Math.min(...a),Math.min(...b)),east=edge(Math.max(...a),Math.max(...b));
   const planes:Plane[]=[p=>p[2]-2.6,p=>p[0]-west(p[1])+.42,p=>east(p[1])+.42-p[0],
     p=>p[1]-low,p=>high-p[1]];
   return {planes,low,high,west:Math.min(...a,...b)-.42,east:Math.max(...a,...b)+.42};
 });
 return strips;
}
const sections=new WeakMap<Geometry,Geometry>();
export function openStands(mesh:Geometry):Geometry{
 const previous=sections.get(mesh);
 if(previous)return previous;
 const strips=section(),groups:Group[]=[];
 const xyz=new Float32Array(mesh.xyz.length),colors=new Uint8Array(mesh.colors.length);
 let end=0;
 for(const group of mesh.groups){
   const start=end;
   if(group.place==='stand'&&group.part.includes('顶棚'))continue;
   if(group.place==='canopy'&&/膜顶|弧梁/.test(group.part))continue;
   if(group.place!=='stand'||group.lo[0]>105.8||group.hi[2]<2.6){
     end+=group.end-group.start;
     xyz.set(mesh.xyz.subarray(group.start,group.end),start);
     colors.set(mesh.colors.subarray(group.start,group.end),start);
   }else{
     for(let i=group.start;i<group.end;i+=9){
       const v=mesh.xyz;
       const point=(j:number):Vec=>[v[j],v[j+1],v[j+2]];
       let parts:Face[]=[[point(i),point(i+3),point(i+6)]];
       const left=Math.min(v[i],v[i+3],v[i+6]),right=Math.max(v[i],v[i+3],v[i+6]);
       const bottom=Math.min(v[i+1],v[i+4],v[i+7]),top=Math.max(v[i+1],v[i+4],v[i+7]);
       for(const strip of strips){
         if(left>=strip.east||right<=strip.west||bottom>=strip.high||top<=strip.low)continue;
         const outside:Face[]=[];
         for(let face of parts)for(const plane of strip.planes){
           const [kept,rest]=split(face,plane);
           if(kept.length>=3)outside.push(kept);
           face=rest;
           if(face.length<3)break;
         }
         parts=outside;
       }
       for(const face of parts)for(let j=2;j<face.length;j++){
         xyz.set(face[0],end);xyz.set(face[j-1],end+3);xyz.set(face[j],end+6);
         colors.set(mesh.colors.subarray(i,i+9),end);end+=9;
       }
     }
   }
   if(end>start)groups.push({...group,start,end});
 }
 const cut={groups,xyz:xyz.subarray(0,end),colors:colors.subarray(0,end)};
 sections.set(mesh,cut);
 return cut;
}
