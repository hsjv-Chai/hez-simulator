import {z} from 'zod';
import type {Stage} from '../lib/intake';
import {types} from '../lib/form';
import {check,json,protection,unchanged,type DB} from './shared';
import {byID,cleanup,drop,image,ready,reviewData} from './receive';
import {identity,staff,team} from './identity';

export async function view(db:DB,req:Request){
  staff(await identity(db,req));
  const q=new URL(req.url).searchParams;
  const id=types.id.parse(q.get('id')),slot=types.slot.parse(Number(q.get('slot')??'-1'));
  const row=await byID(db,id);
  check(ready(row)&&row.data.manifest[slot],404,'照片已移除。');
  const stream=await db.get(image(id,slot),{type:'stream'});
  check(stream,404,'照片已移除。');
  return new Response(stream,{headers:{...protection,'Content-Type':'image/jpeg',
    'Content-Disposition':(q.get('save')==='1'?'attachment':'inline')+'; filename="HZ2-'+id+'-'+(slot+1)+'.jpg"'}});
}

async function list(db:DB,body:unknown){
  await cleanup(db);
  const {stage,before}=z.object({stage:types.stage.optional(),before:z.string().regex(/^\d{13}-[A-HJ-NP-Z2-9]{12}$/).optional()}).strict().parse(body);
  const all=(await db.list({prefix:'feed/'})).blobs.map(b=>b.key.slice(5))
    .filter(k=>!before||k<before).sort().reverse();
  const items=[];
  let cursor:string|undefined;
  // Bound the cost of scanning a sparse filter; use a compound cursor for simultaneous posts.
  for(let i=0;i<Math.min(120,all.length);i+=10){
    const slice=all.slice(i,i+10);
    const rows=await Promise.all(slice.map(k=>byID(db,k.slice(-12))));
    for(const [n,r] of rows.entries()){
      cursor=slice[n];
      if(ready(r)&&(!stage||r.data.stage===stage))items.push(reviewData(r.data));
      if(items.length===30)break;
    }
    if(items.length===30)break;
  }
  return json({items,next:cursor&&cursor!==all.at(-1)?cursor:null});
}
export async function review(db:DB,req:Request,ip:string,action:string,body:unknown){
  const user=await identity(db,req);
  if(['team','join','grant','revoke'].includes(action))return team(db,user,ip,action,body);
  staff(user);
  if(action==='list')return list(db,body);
  if(action==='erase'){
    staff(user,true);
    const {id}=z.object({id:types.id}).strict().parse(body);
    const item=await byID(db,id);
    check(ready(item),404,'照片已移除。');
    await drop(db,item);
    return json({ok:true});
  }
  check(action==='advance',404);
  const {id,updated,stage}=z.object({id:types.id,updated:z.number().int(),stage:types.stage}).strict().parse(body);
  const rec=await byID(db,id);
  check(ready(rec)&&updated===rec.data.updated,409,'此记录已更新或被撤回，请刷新。');
  if(rec.data.stage===stage)return json(reviewData(rec.data));
  const at=Math.max(updated+1,Date.now()), event:{stage:Stage;at:number}={stage,at};
  const next={...rec.data,stage,updated:at,timeline:[...rec.data.timeline,event].slice(-64)};
  unchanged(await db.setJSON('record/'+id,next,{onlyIfMatch:rec.etag}));
  return json(reviewData(next));
}
