import { env } from 'cloudflare:workers';
import { z } from 'zod';
import { getChatGPTUser } from '../../chatgpt-auth';
import {types,clean,submission} from '@/lib/form';
import {
  digest,GATE,
  type Stage, type Details, type PhotoMeta, type Reviewer, type Track
} from '@/lib/intake';
import { validateJpeg } from '@/lib/jpeg';

export const dynamic='force-dynamic';

const ATT = {
  'Cache-Control':'private, no-store, max-age=0',
  'X-Content-Type-Options':'nosniff',
  'Referrer-Policy':'no-referrer',
  'Cross-Origin-Resource-Policy':'same-origin',
  'X-Frame-Options':'DENY',
  'Content-Security-Policy':"default-src 'none'; frame-ancestors 'none'; sandbox"
};
function json(v:unknown, status=200){return Response.json(v,{status,headers:ATT})}
class Problem extends Error {
  constructor(public status:number,msg:string){ super(msg) }
}
function check(ok:unknown, status=400, msg='请检查填写的内容。'): asserts ok {
  if(!ok)throw new Problem(status,msg);
}
function problem(e:unknown) {
  if(e instanceof Problem)return json({error:e.message},e.status);
  if(e instanceof z.ZodError || e instanceof SyntaxError)
    return json({error:'表单信息不完整或格式有误，请检查后重试。'},400);
  return json({error:'服务暂时不可用，请稍后再试。请先保留原片和回执。'},503);
}
function sql(s:string,...args:(string|number)[]) {
  const a=env.DB.prepare(s);
  return args.length?a.bind(...args):a;
}
const hour=3600000,day=24*hour;
type Row={id:string;created:number;updated:number;stage:string;details:string;manifest:string;timeline:string;bytes:number};
type Role=Reviewer['role'];
const modelCols='id,created,updated,stage,details,manifest,timeline,bytes';
const symbols='ABCDEFGHJKLMNPQRSTUVWXYZ23456789';
function key(n=12){
  return Array.from(crypto.getRandomValues(new Uint8Array(n)),b=>symbols[b&31]).join('');
}
function hash(s:string){return digest(new TextEncoder().encode(s).buffer)}
function objectKey(id:string,slot:number){return 'intake/v1/'+id+'/'+slot+'.jpg'}
function meta(row:Row):PhotoMeta[]{return JSON.parse(row.manifest)}
function progress(row:Row) {
  return {id:row.id,stage:row.stage,created:row.created,updated:row.updated,
    timeline:JSON.parse(row.timeline) as Track[],count:meta(row).length};
}
function adminRow(row:Row) {
  return {...progress(row),details:JSON.parse(row.details) as Details,manifest:meta(row)};
}
// The Pages front end needs only anonymous submission and receipt actions.
// It never sends cookies or receives access to review, membership or photos.
const pagesOrigin=new URL(GATE).origin;
const publicActions=new Set(['start','photo','finish','status','withdraw']);
function fromPages(req:Request){
  return req.headers.get('origin')===pagesOrigin && publicActions.has(which(req));
}
function pagesReply(response:Response){
  response.headers.set('Access-Control-Allow-Origin',pagesOrigin);
  response.headers.set('Vary','Origin');
  response.headers.set('Cross-Origin-Resource-Policy','cross-origin');
  return response;
}
export function OPTIONS(req:Request){
  if(!fromPages(req)||req.headers.get('access-control-request-method')!=='POST'){
    return new Response(null,{status:403,headers:ATT});
  }
  return pagesReply(new Response(null,{status:204,headers:{...ATT,
    'Access-Control-Allow-Methods':'POST',
    'Access-Control-Allow-Headers':'Content-Type, X-Campus-Client, X-Campus-Receipt, X-Campus-Index',
    'Access-Control-Max-Age':'600'
  }}));
}
function cleanOrigin(req:Request) {
  check(req.headers.get('x-campus-client')==='web',403,'请在投稿页内完成操作。');
  if(fromPages(req))return;
  const origin=req.headers.get('origin');
  const host=new URL(req.url);
  const local=import.meta.env.DEV && ['127.0.0.1','localhost','[::1]'].includes(host.hostname);
  const same=origin && (origin===host.origin || (local && new URL(origin).host===host.host));
  check((!origin||same)
    && !['cross-site','same-site'].includes(req.headers.get('sec-fetch-site')||''),403,'请在投稿页内完成操作。');
}
async function readBytes(req:Request,limit:number){
  const len=req.headers.get('content-length');
  if(len!==null) check(Number(len)<=limit,413,'文件太大，请缩小后重试。');
  const reader=req.body?.getReader();check(reader);
  const buf=new Uint8Array(len===null?limit:Number(len));let used=0;
  for(;;){
    const {value,done}=await reader.read();
    if(done)break;
    if(used+value.byteLength>buf.length){await reader.cancel();throw new Problem(413,'文件超出限制。')}
    buf.set(value,used);used+=value.byteLength;
  }
  return used===buf.length?buf.buffer:buf.buffer.slice(0,used);
}
async function readJson(req:Request){
  check(req.headers.get('content-type')?.split(';')[0]==='application/json',415);
  return JSON.parse(new TextDecoder().decode(await readBytes(req,which(req)==='start'?24576:14000))) as unknown;
}
async function budget(scope:string, span:number, max:number, bytes=0, quota=0) {
  const bucket=Math.floor(Date.now()/span);
  const row=await sql(`INSERT INTO budgets (scope,until,writes,bytes) VALUES(?,?,1,?)
    ON CONFLICT(scope) DO UPDATE SET writes=writes+1,bytes=bytes+excluded.bytes
    WHERE budgets.writes<? AND budgets.bytes+excluded.bytes<=? RETURNING writes`,
    scope+'/'+bucket,(bucket+1)*span,bytes,max,quota).first();
  check(row,429,'这段时间投稿较多，请稍后再试。');
}
async function limitWrites(req:Request,bytes:number) {
  // Rotate a server-only random salt daily. No raw IP, device ID or referrer is persisted.
  const slot=Math.floor(Date.now()/day);
  const saltKey='salt/'+slot;
  await sql("INSERT INTO budgets SELECT ?,?,0,0 WHERE NOT EXISTS (SELECT 1 FROM budgets WHERE scope LIKE ?)",saltKey+'/'+key(24),(slot+1)*day,saltKey+'/%').run();
  const rec=await sql("SELECT scope FROM budgets WHERE scope LIKE ? ORDER BY rowid LIMIT 1",saltKey+'/%').first<{scope:string}>();
  check(rec,503,'服务正在准备中。');
  const who=await hash(rec.scope+'/'+(req.headers.get('cf-connecting-ip')||'shared'));
  await budget('uploads/'+who,hour,96,bytes,512*1024*1024);
  await budget('daily',day,1500,bytes,3*1024*1024*1024);
}
async function account():Promise<{info:Reviewer;identity:string}> {
  const user=await getChatGPTUser();
  if(!user)return {info:{role:'signedout'},identity:''};
  const identity=user.userId;
  const email=env.HZ_OWNER_EMAIL?.trim().toLowerCase() ||
    (import.meta.env.DEV?'seedy@sites.test':'');
  // Only the configured Sites owner may bind the unique first owner role.
  if(email && user.email.trim().toLowerCase()===email){
    await sql("INSERT OR IGNORE INTO reviewers (code,identity,role,created,label) VALUES('owner',?,'owner',?,'')",identity,Date.now()).run();
  }
  const r=await sql('SELECT role,code FROM reviewers WHERE identity=?',identity).first<{role:Role;code:string}>();
  const info:Reviewer={role:r?.role||'visitor'};
  if(r?.role==='invited')info.code=r.code;
  return {identity,info};
}
function authorized(u:Reviewer,ownerOnly=false) {
  check(u.role==='owner'||(!ownerOnly&&u.role==='reviewer'),403,'仅对经授权的审核员开放。');
}
async function byCode(code:string,allowCancelling=false){
  const rec=await sql('SELECT '+modelCols+' FROM batches WHERE receipt_hash=?',await hash(code)).first<Row>();
  check(rec && (allowCancelling||rec.stage!=='purging'),404,'回执码无效，或投稿已经撤回。');
  return rec;
}
async function drop(row:Row){
  await sql("UPDATE batches SET stage='purging',updated=? WHERE id=?",Date.now(),row.id).run();
  await env.BUCKET.delete(meta(row).map((_,i)=>objectKey(row.id,i)));
  await sql("DELETE FROM batches WHERE id=? AND stage='purging'",row.id).run();
}
async function tidyOld() {
  const now=Date.now();
  const stale=await sql('SELECT '+modelCols+" FROM batches WHERE (stage='receiving' AND created<?) OR stage='purging' LIMIT 12",now-day).all<Row>();
  for(const r of stale.results)await drop(r);
  await env.DB.batch([
    sql('DELETE FROM budgets WHERE until<?',now),
    sql("DELETE FROM reviewers WHERE role='invited' AND created<?",now-2*day)
  ]);
}
async function start(req:Request,body:unknown){
  const {details,manifest}=submission.parse(body);
  check(new Set(manifest.map(m=>m.sha)).size===manifest.length,400,'请删除这一组里的重复照片。');
  const bytes=manifest.reduce((a,b)=>a+b.bytes,0);
  await limitWrites(req,bytes);
  await tidyOld();
  const receipt=key(24),id=key(),now=Date.now();
  await sql(`INSERT INTO batches (id,receipt_hash,created,updated,stage,details,manifest,bytes,timeline)
    VALUES (?,?,?,?,'receiving',?,?,?,'[]')`,
    id,await hash(receipt),now,now,JSON.stringify(details),JSON.stringify(manifest),bytes).run();
  return json({id,receipt},201);
}
async function addImage(req:Request) {
  check(req.headers.get('content-type')==='image/jpeg',415,'只可上传处理好的照片。');
  const rec=await byCode(types.code.parse(req.headers.get('x-campus-receipt')));
  check(rec.stage==='receiving'&&rec.created>Date.now()-day,409,'此投稿已提交或过期。');
  const i=types.slot.parse(Number(req.headers.get('x-campus-index')??'-1'));
  const file=meta(rec)[i];check(file);
  const path=objectKey(rec.id,i);
  const data=await readBytes(req,file.bytes);
  check(data.byteLength===file.bytes && (await digest(data))===file.sha,400,'照片传输不完整，请重试。');
  check(validateJpeg(new Uint8Array(data),file.w,file.h),415,'这张照片格式异常，请重新选择或转换成 JPG。');
  await env.BUCKET.put(path,data,{httpMetadata:{contentType:'image/jpeg'},customMetadata:{sha:file.sha}});
  const still=await sql('SELECT stage FROM batches WHERE id=?',rec.id).first<{stage:string}>();
  if(!still||still.stage==='purging'){
    await env.BUCKET.delete(path);
    throw new Problem(409,'此投稿已撤回。');
  }
  return json({received:i});
}
async function finish(rec:Row) {
  if(rec.stage!=='receiving')return json(progress(rec));
  check(rec.created>Date.now()-day,409,'上传已过期，请重新发起。');
  const files=meta(rec);
  const seen=await Promise.all(files.map((_,i)=>env.BUCKET.head(objectKey(rec.id,i))));
  check(seen.every((s,i)=>s?.size===files[i].bytes && s?.customMetadata?.sha===files[i].sha),409,'部分照片还没有传完，请重试。');
  const at=Date.now(),timeline=[{stage:'pending',at}];
  const result=await sql("UPDATE batches SET stage='pending',timeline=?,updated=? WHERE id=? AND stage='receiving'",JSON.stringify(timeline),at,rec.id).run();
  check(result.meta.changes,409,'投稿状态已变动，请查收回执。');
  return json(progress({...rec,stage:'pending',updated:at,timeline:JSON.stringify(timeline)}));
}
async function staff(action:string,body:unknown,accountInfo:Awaited<ReturnType<typeof account>>){
  const {identity,info}=accountInfo;
  if(action==='join'){
    check(identity,403);
    check(info.role==='visitor'||info.role==='invited',409);
    const stamp=Date.now();
    await sql("DELETE FROM reviewers WHERE identity=? AND role='invited' AND created<?",identity,stamp-2*day).run();
    await sql("INSERT OR IGNORE INTO reviewers VALUES (?,?,'invited',?,'')",key(),identity,stamp).run();
    const r=await sql("SELECT code,created FROM reviewers WHERE identity=? AND role='invited'",identity).first();
    check(r,409);return json(r);
  }
  authorized(info,true);
  if(action==='team'){
    return json((await sql("SELECT code,label,created FROM reviewers WHERE role='reviewer' ORDER BY created").all()).results);
  }
  if(action==='grant'){
    const {code,label}=z.object({code:types.grant,label:clean(22)}).strict().parse(body);
    check(label,400,'请填写审核员代称。');
    const result=await sql("UPDATE reviewers SET role='reviewer',label=?,created=? WHERE code=? AND role='invited' AND created>?",
      label,Date.now(),code,Date.now()-2*day).run();
    check(result.meta.changes,404,'协作码无效、已用或过期。');
    return json({ok:true});
  }
  if(action==='revoke'){
    const {code}=z.object({code:types.grant}).strict().parse(body);
    const result=await sql("DELETE FROM reviewers WHERE code=? AND role='reviewer'",code).run();
    check(result.meta.changes,404,'该审核员已移除。');
    return json({ok:true});
  }
  throw new Problem(404,'没有此操作。');
}
async function review(action:string,body:unknown) {
  const u=await account();
  if(['team','join','grant','revoke'].includes(action))return staff(action,body,u);
  authorized(u.info);
  if(action==='list'){
    await tidyOld();
    const {stage,before}=z.object({stage:types.stage.optional(),before:z.number().int().positive().optional()}).strict().parse(body);
    const q='SELECT '+modelCols+" FROM batches WHERE stage NOT IN ('receiving','purging') AND rowid<?"+
      (stage?' AND stage=?':'')+' ORDER BY rowid DESC LIMIT 31';
    const page=await sql(q.replace('SELECT id,','SELECT rowid AS pos,id,'),before||Number.MAX_SAFE_INTEGER,...stage?[stage]:[]).all<Row & {pos:number}>();
    const records=page.results.slice(0,30);
    return json({items:records.map(adminRow),next:page.results.length>30?records[29].pos:null});
  }
  if(action==='advance'){
    const {id,stage,updated}=z.object({id:types.id,stage:types.stage,updated:z.number().int()}).strict().parse(body);
    const row=await sql('SELECT '+modelCols+" FROM batches WHERE id=? AND updated=? AND stage NOT IN ('receiving','purging')",id,updated).first<Row>();
    check(row,409,'此记录已更新或被撤回，请刷新。');
    if(row.stage===stage)return json(adminRow(row));
    const at=Math.max(Date.now(),updated+1),timeline=JSON.parse(row.timeline) as Track[];
    timeline.push({stage,at});
    const trail=JSON.stringify(timeline.slice(-64));
    const r=await sql("UPDATE batches SET stage=?,updated=?,timeline=? WHERE id=? AND updated=? AND stage NOT IN ('receiving','purging')",stage,at,trail,id,updated).run();
    check(r.meta.changes,409,'此记录已更新或被撤回，请刷新。');
    return json(adminRow({...row,updated:at,stage,timeline:trail}));
  }
  if(action==='erase'){
    authorized(u.info,true);
    const {id}=z.object({id:types.id}).strict().parse(body);
    const row=await sql('SELECT '+modelCols+" FROM batches WHERE id=? AND stage NOT IN ('receiving','purging')",id).first<Row>();
    check(row,404,'投稿已撤回。');await drop(row);return json({ok:true});
  }
  throw new Problem(404,'没有此操作。');
}

function which(req:Request){
  return new URL(req.url).pathname.replace(/\/+$/,'').split('/').pop()||'';
}
export async function POST(req:Request) {
  const response=await handlePost(req);
  return fromPages(req)?pagesReply(response):response;
}
async function handlePost(req:Request) {
  try {
    cleanOrigin(req);
    const action=which(req);
    if(action==='photo')return await addImage(req);
    const body=await readJson(req);
    if(action==='start')return await start(req,body);
    if(['status','finish','withdraw'].includes(action)){
      const {receipt}=z.object({receipt:types.code}).strict().parse(body);
      const row=await byCode(receipt,action==='withdraw');
      if(action==='withdraw'){await drop(row);return json({removed:true})}
      if(action==='finish')return await finish(row);
      return json(progress(row));
    }
    return await review(action,body);
  }catch(e){return problem(e)}
}
export async function GET(req:Request) {
  try{
    const action=which(req);
    if(action==='ready'){
      // Compatibility for the older QR page. New pages need no readiness check.
      await Promise.all([sql('SELECT 1 FROM batches LIMIT 0').all(),env.BUCKET.head('service/check')]);
      return Response.json({service:'hz2-photo',version:1},{headers:{...ATT,
        'Access-Control-Allow-Origin':pagesOrigin,
        'Cross-Origin-Resource-Policy':'cross-origin'}});
    }
    if(action==='me')return json((await account()).info);
    if(action!=='view')throw new Problem(404,'无此内容。');
    authorized((await account()).info);
    const q=new URL(req.url).searchParams;
    const id=types.id.parse(q.get('id')),slot=types.slot.parse(Number(q.get('slot')??-1));
    const row=await sql("SELECT id,manifest FROM batches WHERE id=? AND stage NOT IN ('receiving','purging')",id).first<Row>();
    check(row&&meta(row)[slot],404,'照片已移除。');
    const obj=await env.BUCKET.get(objectKey(id,slot));
    check(obj,404,'照片已移除。');
    return new Response(obj.body,{headers:{...ATT,'Content-Type':'image/jpeg','Content-Length':String(obj.size),
      'Content-Disposition':(q.get('save')==='1'?'attachment':'inline')+'; filename="HZ2-'+id+'-'+(slot+1)+'.jpg"'}});
  }catch(e){return problem(e)}
}
