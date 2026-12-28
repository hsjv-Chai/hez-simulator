import {z} from 'zod';
import {submissionFor,types} from '../lib/form';
import {INBOX_POLICY,PART_BYTES,isNewReceipt,tidy,type Batch,type PhotoMeta} from '../lib/intake';
import {validateJpeg} from '../lib/jpeg';
import {batchID,bodyOf,check,day,hash,json,Problem,random,read,reserve,unchanged,type DB} from './shared';

type Row=Omit<Batch,'stage'> & {stage:Batch['stage']|'receiving'|'purging';proof:string};
export type State={data:Row;etag:string};
const validate=submissionFor(INBOX_POLICY);
const code=z.string().max(45).transform(tidy).refine(isNewReceipt);
const index=(r:Row)=>r.created+'-'+r.id;
export const image=(id:string,i:number)=>'image/'+id+'/'+i;
function parts(meta:PhotoMeta){return Math.ceil(meta.bytes/PART_BYTES)}
function progress({id,count,stage,created,updated,timeline}:Row){
  return {id,count,stage,created,updated,timeline};
}
export function reviewData(r:Row){
  return {...progress(r),manifest:r.manifest,details:r.details};
}
export async function byID(db:DB,id:string){
  return read<Row>(db,'record/'+id);
}
export function ready(rec:State|null):rec is State {
  return !!rec&&!['receiving','purging'].includes(rec.data.stage);
}
async function lookup(db:DB,receipt:string,cancelling=false){
  const rec=await byID(db,batchID(receipt));
  check(rec&&rec.data.proof===hash(receipt)&&(cancelling||rec.data.stage!=='purging'),404,'回执码无效，或投稿已经撤回。');
  return rec;
}
export async function drop(db:DB,rec:State){
  const r=rec.data;
  const task='work/'+index(r);
  await db.set(task,'purge');
  if(r.stage!=='purging'){
    const removed=await db.setJSON('record/'+r.id,{...r,stage:'purging'},{onlyIfMatch:rec.etag});
    // Do not delete files on a stale read. Retrying with the receipt is safe.
    if(!removed.modified){
      const latest=await byID(db,r.id);
      if(!latest)return;
      if(latest.data.stage!=='purging')throw new Problem(409,'投稿刚刚更新，请再次撤回。');
    }
  }
  const files=r.manifest.flatMap((m,i)=>{
    const key=image(r.id,i);
    return [key,...Array.from({length:parts(m)-1},(_,p)=>key+'/'+p)];
  });
  await Promise.all([...files,'feed/'+index(r)].map(k=>db.delete(k)));
  await db.delete('record/'+r.id);
  await db.delete(task);
}

// Work keys contain timestamps and random IDs only. Never list the image store on a public request.
export async function cleanup(db:DB){
  const cut=Date.now()-day;
  const work=await db.list({prefix:'work/'});
  const todo=work.blobs.filter(b=>Number(b.key.slice(5,18))<cut).sort((a,b)=>a.key.localeCompare(b.key)).slice(0,6);
  await Promise.all(todo.map(async ({key})=>{
    const rec=await byID(db,key.slice(-12));
    if(rec&&(rec.data.stage==='purging'||(rec.data.stage==='receiving'&&rec.data.created<cut)))await drop(db,rec);
    else await db.delete(key);
  }));
}
export async function start(db:DB,ip:string,input:unknown){
  const {details,manifest}=validate.parse(input);
  check(manifest.every(f=>f.location),400,'请为每张照片标记位置。');
  check(new Set(manifest.map(m=>m.sha)).size===manifest.length,400,'请删除这一组里的重复照片。');
  const size=manifest.reduce((s,m)=>s+m.bytes,0);
  await reserve(db,ip,size,'start');
  await cleanup(db);
  const receipt='1'+random(23), id=batchID(receipt), now=Date.now();
  const row:Row={id,proof:hash(receipt),details,manifest,count:manifest.length,
    stage:'receiving',created:now,updated:now,timeline:[]};
  unchanged(await db.set('work/'+index(row),'upload',{onlyIfNew:true}));
  unchanged(await db.setJSON('record/'+id,row,{onlyIfNew:true}));
  return json({id,receipt},201);
}
async function keepIfActive(db:DB,id:string,k:string,temporary:boolean){
  const current=await byID(db,id);
  if(!current||current.data.stage==='purging'||(temporary&&current.data.stage!=='receiving')){
    await db.delete(k);
    throw new Problem(409,'这组投稿已结束。');
  }
}
export async function addImage(db:DB,req:Request){
  check(req.headers.get('content-type')==='image/jpeg',415,'只可上传处理好的照片。');
  const receipt=code.parse(req.headers.get('x-campus-receipt'));
  const {data:r}=await lookup(db,receipt);
  check(r.stage==='receiving'&&r.created>Date.now()-day,409,'此投稿已提交或过期。');
  const i=types.slot.parse(Number(req.headers.get('x-campus-index')??'-1'));
  const f=r.manifest[i];check(f);
  const count=parts(f);
  const part=Number(req.headers.get('x-campus-part')??(count===1?'0':'-1'));
  check(Number.isInteger(part)&&part>=0&&part<count);
  const expected=Math.min(PART_BYTES,f.bytes-PART_BYTES*part);
  const bit=await bodyOf(req,expected);
  check(bit.byteLength===expected,400,'照片传输不完整，请重试。');
  const path=image(r.id,i);
  if(part+1<count){
    const k=path+'/'+part;
    await db.set(k,bit);
    await keepIfActive(db,r.id,k,true);
    return json({received:i,part});
  }
  const keys=Array.from({length:count-1},(_,p)=>path+'/'+p);
  let file=bit;
  if(keys.length){
    const chunks=await Promise.all(keys.map(k=>db.get(k,{type:'arrayBuffer'})));
    const img=new Uint8Array(f.bytes);
    chunks.forEach((v,p)=>{
      check(v&&v.byteLength===PART_BYTES,409,'请继续上传，重新传送这张照片。');
      img.set(new Uint8Array(v),p*PART_BYTES);
    });
    img.set(new Uint8Array(bit),part*PART_BYTES);
    file=img.buffer;
  }
  const bytes=new Uint8Array(file);
  check(hash(bytes)===f.sha,400,'照片传输不完整，请重试。');
  check(validateJpeg(bytes,f.w,f.h),415,'这张照片格式异常，请重新选择或转换成 JPG。');
  await db.set(path,file,{metadata:{sha:f.sha,bytes:f.bytes}});
  await keepIfActive(db,r.id,path,false);
  await Promise.all(keys.map(k=>db.delete(k)));
  return json({received:i,part});
}
export async function receiptAction(db:DB,action:string,body:unknown){
  const {receipt}=z.object({receipt:code}).strict().parse(body);
  const rec=await lookup(db,receipt,action==='withdraw');
  if(action==='withdraw'){await drop(db,rec);return json({removed:true})}
  const r=rec.data;
  if(action==='status'||r.stage!=='receiving')return json(progress(r));
  check(action==='finish',404);
  check(r.created>Date.now()-day,409,'这组上传已过期，请重新提交。');
  const blobs=await Promise.all(r.manifest.map((_,i)=>db.getMetadata(image(r.id,i))));
  check(blobs.every((b,i)=>b?.metadata.sha===r.manifest[i].sha&&Number(b?.metadata.bytes)===r.manifest[i].bytes),
    409,'部分照片还没有传完，请继续上传。');
  const at=Date.now();
  const submitted:Row={...r,stage:'pending',updated:at,timeline:[{stage:'pending',at}]};
  await db.set('feed/'+index(r),'1');
  const written=await db.setJSON('record/'+r.id,submitted,{onlyIfMatch:rec.etag});
  if(!written.modified){
    const current=await byID(db,r.id);
    if(ready(current))return json(progress(current.data));
    await db.delete('feed/'+index(r));
    throw new Problem(409,'投稿状态已经变动，请查询回执。');
  }
  await db.delete('work/'+index(r));
  return json(progress(submitted));
}
