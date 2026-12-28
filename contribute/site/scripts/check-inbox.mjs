// Offline test of the exact server build. No network, production secrets, or real images.
import assert from 'node:assert/strict';
import {createHash,randomBytes} from 'node:crypto';
import {run,storeFor} from '../dist/inbox/functions/inbox.mjs';
const host='hz2-binjiang-inbox.netlify.app', here='https://'+host, origin='https://loughshinny102.github.io';
const version='9'.repeat(24);
assert.equal(storeFor(host,version),'hz2-campus-v1');
assert.equal(storeFor(version+'--'+host,version),'hz2-qa-'+version);
assert.equal(storeFor('other.example',version),null);
assert.equal(storeFor('a'.repeat(24)+'--'+host,version),null);
const sha=data=>createHash('sha256').update(data).digest('hex');
const tables=new Map();
let serial=0;
const db={
  async getWithMetadata(key){return structuredClone(tables.get(key)??null)},
  async get(key,opts){const a=tables.get(key);if(!a)return null;return opts.type==='stream'?new Blob([a.data]).stream():structuredClone(a.data)},
  async getMetadata(key){const t=tables.get(key);return t?{etag:t.etag,metadata:t.metadata}:null},
  async setJSON(k,v,options){return this.set(k,v,options)},
  async set(k,v,{onlyIfMatch,onlyIfNew,metadata={}}={}){
    if((onlyIfNew&&tables.has(k))||(onlyIfMatch&&tables.get(k)?.etag!==onlyIfMatch))return {modified:false};
    const etag=String(++serial);tables.set(k,{data:structuredClone(v),etag,metadata});return {modified:true,etag};
  },
  async list({prefix}){return {blobs:[...tables.keys()].filter(k=>k.startsWith(prefix)).map(key=>({key}))}},
  async delete(k){tables.delete(k)}
};
const req=async (action,status,body,opts={})=>{
  const method=opts.method||'POST',picture=action==='photo';
  const headers={'x-campus-client':'web','content-type':picture?'image/jpeg':'application/json',
   origin:opts.origin||origin,...opts.headers};
  const r=await run(db,new Request(here+'/api/'+action,{
    method,headers,body:method!=='POST'?null:picture?body:JSON.stringify(body)
  }),'192.0.2.1');
  assert.equal(r.status,status,action+' HTTP '+r.status);
  const allowed=opts.origin===undefined&&['start','photo','finish','status','withdraw'].includes(action);
  assert.equal(r.headers.get('access-control-allow-origin'),allowed?origin:null);
  assert.equal(r.headers.get('access-control-allow-credentials'),null);
  assert.match(r.headers.get('cache-control'),/no-store/);
  return r;
};
const post=async(...a)=>(await req(...a)).json();
const privateCall=(action,s,body,cookie='')=>req(action,s,body,{origin:here,headers:{cookie}});
const preflight={method:'OPTIONS',headers:{'access-control-request-method':'POST'}};
await req('start',204,null,preflight);
await req('start',403,null,{...preflight,origin:'https://example.com'});
await req('list',403,null,preflight);
await req('list',403,{});
await privateCall('list',403,{});
await req('status',400,{receipt:'TEST'.repeat(6)});
const location={place:'grounds',other:'',target:{frame:'bj31',kind:'map',x:110,y:111,z:null,part:''}};
const details={...location,attest:true,policy:'2026-12-b',permit:'model',credit:'',taken:'近期照片',direction:'不确定',note:'',pin:null};
const card=Buffer.from('/9j/4AAQSkZJRgABAQAAAQABAAD/2wBDAAgGBgcGBQgHBwcJCQgKDBQNDAsLDBkSEw8UHRofHh0aHBwgJC4nICIsIxwcKDcpLDAxNDQ0Hyc5PTgyPC4zNDL/2wBDAQkJCQwLDBgNDRgyIRwhMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjL/wAARCAAUABgDASIAAhEBAxEB/8QAFQABAQAAAAAAAAAAAAAAAAAAAAb/xAAUEAEAAAAAAAAAAAAAAAAAAAAA/8QAFQEBAQAAAAAAAAAAAAAAAAAAAAb/xAAUEQEAAAAAAAAAAAAAAAAAAAAA/9oADAMBAAIRAxEAPwCSAXafAAAAAAf/2Q==','base64');
// A legal APP2 payload can make a JPEG large without a multi-megabyte binary fixture.
const segment=Buffer.alloc(65002);
segment.set([255,226,253,232]);segment.write('ICC_PROFILE\0',4);
const big=Buffer.concat([card.subarray(0,2),...Array(100).fill(segment),card.subarray(2)]);
const meta=(p,x=110)=>({bytes:p.length,sha:sha(p),w:24,h:20,location:{...location,target:{...location.target,x}}});
const manifest=[meta(card),meta(big,171)];
await post('start',400,{details,manifest:[meta(card),meta(card)]});
await post('start',400,{details,manifest:[{...meta(card),location:undefined}]});
const {id,receipt}=await post('start',201,{details,manifest});
assert.match(receipt,/^1[A-HJ-NP-Z2-9]{23}$/);
assert(!JSON.stringify([...tables.values()]).includes(receipt));
await post('finish',409,{receipt});
assert.equal((await post('status',200,{receipt})).stage,'receiving');
const send=(slot,content,part=0,status=200)=>post('photo',status,content,{headers:{
  'x-campus-receipt':receipt,'x-campus-index':String(slot),'x-campus-part':String(part)
}});
await send(0,randomBytes(card.length),0,400);
await send(0,card);
const chunk=3*1024*1024;
await send(1,big.subarray(chunk*2),2,409);
await send(1,big.subarray(0,chunk),0);
await send(1,big.subarray(0,chunk),0);
await send(1,big.subarray(chunk,chunk*2),1);
await send(1,big.subarray(chunk*2),2);
const submitted=await post('finish',200,{receipt});
assert.equal(submitted.count,2);
assert.deepEqual(await post('finish',200,{receipt}),submitted);
assert.equal(submitted.stage,'pending');
for(const f of ['details','manifest','receipt','proof'])assert(!(f in submitted));
await send(0,card,0,409);
const view='view?id='+id+'&slot=1';
await req(view,403,null,{origin:here,method:'GET'});
const secret='TEST'.repeat(5);
await db.set('owner/once',(Date.now()+600000)+'.'+sha(secret));
const session=r=>r.headers.get('set-cookie').split(';')[0];
const owner=session(await privateCall('login',200,{code:secret}));
await privateCall('login',403,{code:secret});
const invitation=await privateCall('join',200,{});
const guest=session(invitation), {code}=await invitation.json();
await privateCall('list',403,{},guest);
await privateCall('grant',200,{code,label:'QA'},owner);
const item=(await (await privateCall('list',200,{},guest)).json()).items[0];
assert.deepEqual(item.manifest,manifest);
assert(!('proof' in item));
const image=await req(view,200,null,{origin:here,method:'GET',headers:{cookie:guest}});
assert.equal(sha(Buffer.from(await image.arrayBuffer())),sha(big));
await privateCall('erase',403,{id},guest);
const advance={id,stage:'checking',updated:item.updated};
await privateCall('advance',200,advance,guest);
await privateCall('advance',409,advance,guest);
await privateCall('revoke',200,{code},owner);
await privateCall('list',403,{},guest);
assert.equal((await post('status',200,{receipt})).stage,'checking');
await post('withdraw',200,{receipt});
await post('status',404,{receipt});
await req(view,404,null,{origin:here,method:'GET',headers:{cookie:owner}});
await privateCall('logout',200,{},owner);
await privateCall('list',403,{},owner);
assert(![...tables.keys()].some(k=>/^(work|feed|image|record)\//.test(k)));
console.log('Inbox OK: origin and receipt isolation, 3-part upload, consistency, roles, withdrawal and private image removal');
