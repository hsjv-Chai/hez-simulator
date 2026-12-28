import type {Store} from '@netlify/blobs';
import {createHash,randomBytes} from 'node:crypto';
import {z} from 'zod';
import {GATE} from '../lib/intake';

export type DB = Pick<Store,'get'|'getWithMetadata'|'list'|'getMetadata'|'set'|'setJSON'|'delete'>;
export const hour=3_600_000, day=24*hour;
const alphabet='ABCDEFGHJKLMNPQRSTUVWXYZ23456789';
export function random(n:number){
  return Array.from(randomBytes(n),c=>alphabet[c&31]).join('');
}
export function hash(value:string|Uint8Array){
  return createHash('sha256').update(value).digest('hex');
}
// The public ID is not a receipt. An independent full digest is checked on lookup.
export function batchID(receipt:string){
  return Array.from(createHash('sha256').update('batch/'+receipt).digest().subarray(0,12),v=>alphabet[v&31]).join('');
}
export class Problem extends Error {
  constructor(public status:number,message:string){super(message)}
}
export function check(value:unknown,status=400,message='请检查填写的内容。'): asserts value {
  if(!value)throw new Problem(status,message);
}
export function unchanged(result:{modified:boolean}){
  check(result.modified,409,'投稿或权限已经变动，请刷新后重试。');
}
export const protection={
  'Cache-Control':'private, no-store, max-age=0',
  'Netlify-CDN-Cache-Control':'no-store',
  'X-Content-Type-Options':'nosniff',
  'Content-Security-Policy':"default-src 'none'; frame-ancestors 'none'; sandbox",
  'Cross-Origin-Resource-Policy':'same-origin',
  'Referrer-Policy':'no-referrer',
  'X-Frame-Options':'DENY'
};
export function json(value:unknown,status=200){
  return Response.json(value,{status,headers:protection});
}
export function problem(e:unknown){
  if(e instanceof Problem)return json({error:e.message},e.status);
  if(e instanceof z.ZodError||e instanceof SyntaxError)return json({error:'信息不完整，请检查后重试。'},400);
  return json({error:'收件暂时中断，请保留本页，稍后重试。'},503);
}
export const pagesOrigin=new URL(GATE).origin;
export async function bodyOf(req:Request,limit:number){
  check(req.body,400);
  const len=Number(req.headers.get('content-length')||0);
  check(Number.isSafeInteger(len)&&len>=0&&len<=limit,413,'文件超出限制。');
  const body=await req.arrayBuffer();
  check(body.byteLength<=limit,413,'文件超出限制。');
  return body;
}
export async function input(req:Request,limit=4096):Promise<unknown>{
  check(req.headers.get('content-type')?.split(';')[0]==='application/json',415);
  return JSON.parse(new TextDecoder().decode(await bodyOf(req,limit)));
}
export async function read<T>(db:DB,key:string){
  const rec=await db.getWithMetadata(key,{type:'json'});
  if(!rec)return null;
  check(rec.etag,503,'读取失败，请稍后重试。');
  return {data:rec.data as T,etag:rec.etag};
}

// One short-lived document per UTC day. Keep only daily salted counters.
// Conditional writes prevent simultaneous requests from silently losing updates.
type Meter={salt:string;bytes:number;groups:number;byNetwork:Record<string,{n:number;b:number}>};
export async function reserve(db:DB,ip:string,bytes:number,scope:'start'|'join'|'login'){
  const now=Date.now(), bucket=Math.floor(now/day), k='limits/'+scope+'/'+bucket;
  for(let tries=0;tries<6;tries++){
    const prev=await read<Meter>(db,k);
    const m:Meter=prev?.data??{salt:random(32),bytes:0,groups:0,byNetwork:{}};
    const who=hash(m.salt+Math.floor(now/hour)+'/'+ip).slice(0,32);
    const n=m.byNetwork[who]??{n:0,b:0};
    check(m.groups<(scope==='start'?1500:300)&&m.bytes+bytes<=3*1024**3&&
      n.n<(scope==='start'?96:20)&&n.b+bytes<=512*1024**2,429,'这段时间请求较多，请稍后重试。');
    m.byNetwork[who]={n:n.n+1,b:n.b+bytes};m.groups++;m.bytes+=bytes;
    const put=await db.setJSON(k,m,prev?{onlyIfMatch:prev.etag}:{onlyIfNew:true});
    if(put.modified){
      if(!prev){
        const old=await db.list({prefix:'limits/'+scope+'/'});
        await Promise.all(old.blobs.filter(b=>Number(b.key.split('/')[2])<bucket).map(b=>db.delete(b.key)));
      }
      return;
    }
  }
  throw new Problem(429,'请求较多，请稍后重试。');
}
