import {z} from 'zod';
import {types,clean} from '../lib/form';
import {tidy,type Reviewer} from '../lib/intake';
import {check,day,hash,json,random,read,reserve,unchanged,type DB} from './shared';

const cookieName='__Host-hz2-review';
const age=30*day, invitation=2*day;
const members='reviewer/';
type Member={created:number;code:string;label:string;proof:string;role:'invited'|'reviewer';expires:number};
type Owner={proof:string;expires:number};
type Visitor={info:Reviewer;key?:string};
const plain:Visitor={info:{role:'signedout'}};

function cookie(value:string,seconds:number,body:unknown){
  const r=json(body);
  r.headers.set('Set-Cookie',cookieName+'='+value+'; Path=/; Max-Age='+seconds+'; HttpOnly; Secure; SameSite=Strict');
  return r;
}
export async function identity(db:DB,req:Request):Promise<Visitor>{
  const raw=(req.headers.get('cookie')||'').split(';').map(s=>s.trim()).find(s=>s.startsWith(cookieName+'='))?.slice(cookieName.length+1);
  if(!raw||!(/^(owner|[A-HJ-NP-Z2-9]{12})\.[A-HJ-NP-Z2-9]{40}$/.test(raw)))return plain;
  const [id,token]=raw.split('.');
  const key=id==='owner'?'owner/session':members+id;
  const rec=await read<Member|Owner>(db,key);
  if(!rec||rec.data.expires<=Date.now()||rec.data.proof!==hash(token))return plain;
  if(id==='owner')return {info:{role:'owner'},key};
  const m=rec.data as Member;
  if(m.role==='invited')return {info:{role:'invited',code:m.code},key};
  return m.role==='reviewer'?{info:{role:'reviewer'},key}:plain;
}
export function staff(v:Visitor,owner=false){
  check(v.info.role==='owner'||(!owner&&v.info.role==='reviewer'),403,'仅对经授权的审核员开放。');
}
// Site owner creates a one-time login through their authenticated Netlify CLI.
// This service cannot issue its own owner credentials, even on an empty store.
export async function login(db:DB,ip:string,body:unknown){
  const {code}=z.object({code:z.string().max(50).transform(tidy).pipe(z.string().regex(/^[A-HJ-NP-Z2-9]{20}$/))}).strict().parse(body);
  await reserve(db,ip,0,'login');
  const rec=await db.getWithMetadata('owner/once',{type:'text'});
  const [deadline,proof]=rec?.data.split('.')??[];
  check(rec?.etag&&Number(deadline)>Date.now()&&proof===hash(code),403,'登录码无效或已过期，请重新生成。');
  unchanged(await db.set('owner/once','used',{onlyIfMatch:rec.etag}));
  const token=random(40);
  await db.setJSON('owner/session',{proof:hash(token),expires:Date.now()+age} satisfies Owner);
  return cookie('owner.'+token,age/1000,{ok:true});
}
export async function logout(db:DB,req:Request){
  const current=await identity(db,req);
  if(current.key){
    const item=await read<Owner|Member>(db,current.key);
    const token=(req.headers.get('cookie')||'').split(';').map(s=>s.trim()).find(s=>s.startsWith(cookieName+'='))?.split('.').at(-1);
    if(item&&token&&hash(token)===item.data.proof)
      await db.setJSON(current.key,{...item.data,expires:0,proof:''},{onlyIfMatch:item.etag});
  }
  return cookie('',0,{ok:true});
}
async function roster(db:DB){
  const listing=await db.list({prefix:members});
  const results:Pick<Member,'label'|'code'|'created'>[]=[];
  for(let i=0;i<listing.blobs.length;i+=12){
    await Promise.all(listing.blobs.slice(i,i+12).map(async ({key})=>{
      const m=(await read<Member>(db,key))?.data;
      if(!m)return;
      if(Date.now()>=m.expires){await db.delete(key);return}
      if(m.role==='reviewer')results.push({code:m.code,label:m.label,created:m.created});
    }));
  }
  return results.sort((a,b)=>a.created-b.created);
}
export async function team(db:DB,user:Visitor,ip:string,action:string,body:unknown){
  if(action==='join'){
    if(user.info.role==='invited')return json({code:user.info.code});
    check(user.info.role==='signedout',409);
    await reserve(db,ip,0,'join');
    const code=random(12),token=random(40),created=Date.now();
    const record:Member={code,created,label:'',proof:hash(token),role:'invited',expires:created+invitation};
    unchanged(await db.setJSON(members+code,record,{onlyIfNew:true}));
    return cookie(code+'.'+token,age/1000,{code});
  }
  staff(user,true);
  if(action==='team')return json(await roster(db));
  if(action==='grant'){
    const {code,label}=z.object({code:types.grant,label:clean(22)}).strict().parse(body);
    check(label,400,'请填写审核员代称。');
    const m=await read<Member>(db,members+code);
    check(m&&m.data.role==='invited'&&m.data.expires>Date.now(),404,'协作码无效、已使用或已过期。');
    unchanged(await db.setJSON(members+code,{...m.data,role:'reviewer',label,expires:m.data.created+age},{onlyIfMatch:m.etag}));
    return json({ok:true});
  }
  check(action==='revoke',404);
  const {code}=z.object({code:types.grant}).strict().parse(body);
  const m=await read<Member>(db,members+code);
  check(m?.data.role==='reviewer',404,'审核员已移除。');
  unchanged(await db.setJSON(members+code,{...m.data,expires:0,proof:''},{onlyIfMatch:m.etag}));
  return json({ok:true});
}
