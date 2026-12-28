import {strict as ok} from 'node:assert'
import {planMark,worldXY,planXY,surfaceMark,validLocation,editMark,writtenMark,detailLimit,describe,coverage} from '../lib/location';
import {approach,camera,home,lookAt,lookDrag,pan,project,ray,turn,walk,zoom} from '../app/locator/camera';
import {stickAxes} from '../app/locator/joystick';
import {submission} from '../lib/form';
import {POLICY} from '../lib/intake';
import {readFileSync} from 'node:fs';
import {loadGeometry,intersect,openStands} from '../app/locator/mesh';
import type {MeshFile,Vec} from '../lib/location';
export async function check(){
const entries=[]
for(let i=0;i<181;i++)for(let j=0;j<121;j++){
 const [u,v]=[i/180,j/120],xy=worldXY(u,v),uv=planXY(xy.x,xy.y)
 ok(Math.abs(uv.u-u)<.000002&&Math.abs(uv.v-v)<.000002)
}
const test=(p:any)=>submission.safeParse({details:{...p,pin:null,credit:'',permit:'model',attest:true,policy:POLICY,direction:'不确定',taken:'近期照片',note:''},manifest:[{sha:'0'.repeat(64),w:220,h:222,bytes:2048}]}).success
for(const x of [101.1,101.3,102.74,103.22,104.4]){
  const q=planMark(x,112)
  ok.equal(q.target.x,x)
  if(x>101.14&&x<104.34)ok.equal(q.target.part,'看台后南北通道')
  entries.push(q)
}
ok.notEqual(entries[2].target.x,entries[3].target.x)
ok.equal(test(entries[2]),true)
const blank=planMark(-235,268)
ok.equal(test(blank),true)
ok.equal(blank.place,'grounds');ok.equal(blank.target.kind,'map')
ok.deepEqual(writtenMark(blank,'   '),blank)
ok.deepEqual(writtenMark(writtenMark(blank,'二楼连廊'),''),blank)
for(let i=0;i<=54;i++)for(let j=0;j<=30;j++){
 const q=planMark(-249+i*10,-19+j*10)
 ok(test(q));ok.deepEqual(writtenMark(q,' '),q)
 const named=writtenMark(q,'东侧 · 203')
 ok(test(named));ok.equal(editMark(named).detail,'东侧 · 203')
 ok.deepEqual(editMark(named).point,q)
}
ok(!test({place:'other',other:''}))
ok.equal(test(writtenMark(blank,'校门附近新建连廊')),true)
// Legacy submissions used a single mark. New clients bind each mark to its own file.
const details={...entries[2],pin:null,credit:'',permit:'model',attest:true,policy:POLICY,direction:'不确定',taken:'近期照片',note:''};
const assignments=[blank,entries[2],entries[1],writtenMark(blank,'校门附近新建连廊')];
const manifest=Array.from({length:9},(_,i)=>({sha:String(i).repeat(64),w:640,h:480,bytes:2048,location:assignments[i%4]}));
const checkBatch=(m:unknown)=>submission.safeParse({details,manifest:m});
const result=checkBatch(manifest);
ok(result.success);
ok.deepEqual(result.data.manifest,manifest);
ok.deepEqual(result.data.details.target,manifest[0].location.target);
ok(checkBatch(manifest.map(({location,...old})=>old)).success);
ok(!checkBatch([...manifest,manifest[0]]).success);
for(const location of [undefined,{...blank,target:undefined},{...blank,place:'other'},{...entries[1],target:{...entries[1].target,x:1200}}]){
 ok(!checkBatch([manifest[0],{...manifest[1],location}]).success);
}
console.log('Independent, shared and legacy locations, limits and incomplete batches OK');
ok.equal(test({place:'stand',other:''}),true)
ok.equal(test({place:'other',other:'旧包'}),true)
for(let i=1;i<20;i++){
 const p={eye:[102,112,8] as [number,number,number],yaw:0.32*i,pitch:.073*i,distance:30}
 const c=camera(p,1.34)
 const [x,y]=[i/20,.3]
 const f=ray(c,x,y),q=project(c.clip,c.eye[0]+37*f[0],c.eye[1]+37*f[1],c.eye[2]+37*f[2])
 ok(Math.abs(q.u-x)<.000002&&Math.abs(q.v-y)<.000002)
 const origin=p.eye.slice()
 walk(p,new Set(['KeyW']),.04)
 ok(c.forward.reduce((n,d,i)=>n+d*(p.eye[i]-origin[i]),0)>0)
}
// Free-look is about the actual eye, including during an interrupted fly-in.
let turns=0;
const distance=(a:Vec,b:Vec)=>Math.hypot(a[0]-b[0],a[1]-b[1],a[2]-b[2]);
for(const room of [undefined,...coverage.rooms]){
 for(const aspect of [.41,.67,1,1.6,2.21]){
   const target:Vec=room?[...room.center]:[156,112,.05];
   const finish=home(target,room,aspect);
   for(const t of [0,.08,.3,.91,1]){
     const s=approach(finish,t,room);
     const saved:Vec=[...s.eye],before=camera(s,aspect),range=s.distance;
     const aim=project(before.clip,...target);
     ok(Math.abs(aim.u-.5)<1e-5&&Math.abs(aim.v-.5)<1e-5);
     lookDrag(s,72,-58,620);
     const after=camera(s,aspect);
     ok(distance(before.forward,after.forward)>.1);
     ok.deepEqual(after.eye,saved);
     const shifted=project(after.clip,...target);
     ok(shifted.u<.5&&shifted.v>.5,'drag right and up must move the old target left and down');
     for(let j=0;j<120;j++){
       turn(s, .19,Math.sin(j*.13)*.16);
       const view=camera(s,aspect);
       ok.deepEqual(view.eye,saved);
       ok.equal(s.distance,range);
       ok(distance(ray(view,.5,.5),view.forward)<1e-10);
       turns++;
     }
     s.yaw=0;ok.deepEqual(camera(s,aspect).eye,saved);
     const restore=lookAt(saved,target);
     ok.deepEqual(restore.eye,saved);
     ok(distance(camera(restore,aspect).forward,before.forward)<1e-8);
   }
 }
}
// W follows the new camera ray, S reverses it. Right and left strafe.
// Use an elevated sample away from the motion limits.
for(const heading of [-2.8,-1.3,0,.75,2.1,9.1]){
 for(const pitch of [-1.4,-.4,0,.3,1.41]){
   const p={eye:[8,80,40] as Vec,yaw:0,pitch:0,distance:37};
   turn(p,heading,pitch);
   const c=camera(p,.75);
   for(const [key,axis,sign] of [['W',c.forward,1],['S',c.forward,-1],['D',c.right,1],['A',c.right,-1]] as const){
     const origin:Vec=[...p.eye];
     walk(p,new Set(['Key'+key]),.05);
     const shift=p.eye.map((v,i)=>v-origin[i]) as Vec;
     const step=Math.hypot(...shift);
     ok(step>0&&Math.abs(shift.reduce((d,v,i)=>d+v*axis[i]*sign,0)/step-1)<1e-10);
   }
   ok(distance(c.eye,p.eye)<1e-10);
   const start:Vec=[...p.eye];
   pan(p,40,15,725);ok(distance(p.eye,start)>.2);
   pan(p,-40,-15,725);ok(distance(p.eye,start)<1e-9);
   zoom(p,.8);zoom(p,1/.8);ok(distance(p.eye,start)<1e-9);
 }
}
// Steering has a 4 CSS-pixel dead zone and a circular travel limit.
ok.deepEqual(stickAxes(2,-2,30),{side:0,along:0});
ok.deepEqual(stickAxes(0,0,0),{side:0,along:0});
ok.deepEqual(stickAxes(0,-15,30),{side:0,along:.5});
ok.deepEqual(stickAxes(90,-120,30),{side:.6,along:.8});
let moves=0;
for(const room of [undefined,...coverage.rooms]){
 for(const yaw of [-1.4,0,1.6,Math.PI]){
  for(const pitch of [-.96,0,1.17]){
   const start:Vec=room?[room.center[0],room.center[1],room.center[2]+8]:[105,85,33];
   const pose=()=>({eye:[...start] as Vec,yaw,pitch,distance:24});
   const full=pose(),half=pose(),diag=pose();
   walk(full,new Set(['KeyW']),.05,room);
   walk(half,new Set(),.05,room,stickAxes(0,-15,30));
   walk(diag,new Set(),.05,room,stickAxes(45,-45,30));
   ok(Math.abs(distance(half.eye,start)*2-distance(full.eye,start))<1e-10);
   ok(Math.abs(distance(diag.eye,start)-distance(full.eye,start))<1e-10);
   for(const [key,dx,dy] of [['W',0,-1],['S',0,1],['A',-1,0],['D',1,0]] as const){
    const thumb=pose(),keyed=pose(),axis=stickAxes(65*dx,65*dy,30);
    for(let f=0;f<7;f++){
      turn(thumb,.1,.035);turn(keyed,.1,.035);
      walk(thumb,new Set(),1/60,room,axis);
      walk(keyed,new Set(['Key'+key]),1/60,room);
      ok.deepEqual(thumb.eye,keyed.eye);
      moves++;
    }
    ok.equal(walk(thumb,new Set(),.05,room,stickAxes(0,0,30)),false);
    ok.deepEqual(thumb.eye,keyed.eye);
   }
  }
 }
}
console.log('Analog stick',moves,'keyboard-equivalent steps, diagonal, half-speed and release OK');
console.log('Fixed-eye turns',turns,'plus forward, strafe, pan and dolly checks OK');
console.log('21901 plan roundtrips, two distinct points, legacy/manual form, ray & heading checks OK',coverage.zones.length)
const globalAssets:Record<string,string>={};
Object.assign(globalThis,{__hzAssets:globalAssets})
const include=(file:MeshFile)=>{globalAssets[file.url]='data:application/octet-stream;base64,'+readFileSync('public'+file.url).toString('base64')};
include(coverage.exterior);
for(const r of coverage.rooms)include(r.file);

const scene=await loadGeometry(coverage.exterior);
const cut=openStands(scene);
const lanes=coverage.zones.find(z=>z.label==='看台后南北通道')!;
function xCenter(y:number){
 const points=lanes.polygon,edges=[];
 for(let i=0;i<points.length;i++){
   const [a,b]=points[i],[c,d]=points[(i+1)%points.length];
   if(Math.min(b,d)<=y&&y<Math.max(b,d))edges.push(a+(y-b)*(c-a)/(d-b))
 }
 ok.equal(edges.length,2);return (edges[0]+edges[1])*.5;
}

let shown=0,cutOK=0,total=0,centre=0,cameraOK=0,diffs=new Map<string,number>();
for(let i=0;i<414;i++){
 const y=67.4+i*.25;
 for(let j=-5;j<=5;j++){
   const x=xCenter(y)+.26*j;
   const top=intersect(scene,[x,y,80],[0,0,-1]);
   const surface=intersect(cut,[x,y,80],[0,0,-1]);
   const z=surface?.z||0;
   const cam=camera(home([x,y,z],undefined,.47,true),.47);
   const aim=intersect(cut,cam.eye,ray(cam,.5,.5));
   if(aim?.part===lanes.label)cameraOK++;
   if(top?.part===lanes.label)shown++;
   if(surface?.part===lanes.label){cutOK++;if(j===0)centre++}
   else{
     const part=surface?.part+' '+z.toFixed(2);
     diffs.set(part,(diffs.get(part)||0)+1)
   }
   total++;
 }
}
console.log('passage', {total,shown,cutOK,centre,cameraOK},[...diffs].slice(0,6),'before and cut',scene.xyz.length/9,cut.xyz.length/9)
ok.equal(centre,414)
ok.equal(cutOK,total);ok.equal(cameraOK,total)
ok(shown<cutOK)
for(const row of coverage.labels)ok.equal(planMark(row.x,row.y).place,row.place,row.text)
ok.equal(coverage.rooms.length,7)
ok.equal(coverage.rooms.some(r=>r.place==='pool'),false)
for(const r of coverage.rooms){
 const m=await loadGeometry(r.file)
 const [x,y]=r.center
 let count=0,missed=0;const parts=new Set<string>();
 for(let i=-30;i<=30;i++)for(let j=-30;j<=30;j++){
   const hit=intersect(m,[x+r.span*i/60,y+r.span*j/60,90],[0,0,-1])
   if(!hit)continue
   const location=surfaceMark(hit,r)
   if(!validLocation(location))missed++;
   count++;parts.add(hit.part)
 }
 const cam=camera(home([...r.center],r,.52),.52)
 const center=intersect(m,cam.eye,cam.forward)
 console.log(r.id,'entry',planMark(x,y).place,'selected',count,'parts',parts.size,'invalid',missed,'center',center?.part)
 ok.equal(planMark(x,y).place,r.place)
 ok.equal(missed,0);ok(count>10)
 if(center){
   const result=surfaceMark(center,r,cam.eye)
   ok(test(result))
   ok.deepEqual(writtenMark(result,'   '),result)
   for(const detail of ['203 室 · 靠门','南'.repeat(detailLimit(result))]){
     const named=writtenMark(result,detail)
     ok(test(named));ok.equal(named.target.area,r.id)
     ok.deepEqual(editMark(named),{point:result,detail})
     ok.deepEqual(writtenMark(named,''),result)
     ok(describe(named).includes(detail))
   }
   ok(!test({...result,target:{...result.target,virtualEye:[-1,0,1e6]}}))
   ok(!test({...result,target:{...result.target,virtualEye:[result.target.x,result.target.y,result.target.z]}}))
   ok(!test({...result,place:'stand'}))
   ok(!test({...result,target:{...result.target,z:null}}))
   ok(!test({...result,target:{...result.target,x:1200}}))
   ok(!test({...result,target:{...result.target,area:'unknown'}}))
   ok(describe(result).includes(r.label))
 }
}
}
