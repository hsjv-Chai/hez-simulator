import {gunzipSync} from 'node:zlib';
import assert from 'node:assert/strict';
import {createHash} from 'node:crypto';
import {readFile} from 'node:fs/promises';
import {fileURLToPath} from 'node:url';
process.chdir(fileURLToPath(new URL('../',import.meta.url)));
const text=path=>readFile(path,'utf8');
const sha=(s,encoding='hex')=>createHash('sha256').update(s).digest(encoding);
const map=JSON.parse(await text('public/map-meta.json'));
const records=JSON.parse(await text('lib/places.json'));
assert.equal(records.length,new Set(records.map(r=>r.id)).size);
for(const p of records)assert.ok(p.x>=0&&p.x<=1&&p.y>=0&&p.y<=1,p.id);
for(const f of map.files){
 const buf=await readFile((f.file==='places.json'?'lib/':'public/')+f.file);
 assert.equal(f.sha256,sha(buf),f.file);
}
const html=await text('dist/index.html');
const scripts=Array.from(html.matchAll(/<script>([\s\S]+?)<\/script>/g),m=>m[1]);
assert.equal(scripts.length,1);
const [body]=scripts;
assert(html.includes("script-src 'sha256-"+sha(body,'base64')+"'"));
assert(!/campusArrival|\/api\/ready|本机打包|离线打包|生成投稿包|导入投稿包|带入 GitHub|正在连接私密投稿/.test(html));
assert(!html.includes('<script src='));
const endpoints=['start','photo','finish','withdraw','status'].map(action=>'https://hz2-binjiang-inbox.netlify.app/api/'+action);
for(const action of ['withdraw','status'])endpoints.push('https://hez-binjiang-photo.scentedwatermelon4.chatgpt.site/api/'+action);
assert(!html.includes('https://hez-binjiang-photo.scentedwatermelon4.chatgpt.site/api/start'));
assert(!html.includes('https://hez-binjiang-photo.scentedwatermelon4.chatgpt.site/api/photo'));
assert.deepEqual([...new Set(html.match(/[a-zA-Z0-9-]+\.netlify\.app/g))],['hz2-binjiang-inbox.netlify.app']);
assert(html.includes('connect-src '+endpoints.join(' ')+';'));
assert(!/(?:[A-Z]:\\\\Users\\\\|appgprj_|HZ_OWNER|NETLIFY_AUTH|gh[pousr]_[0-9A-Za-z]{32,}|BEGIN PRIVATE KEY)/.test(html));
const assets=JSON.parse(body.slice('globalThis.__hzAssets='.length,body.indexOf(';\n')));
assert(!/\/structure\/|切换风格|south-gate\.webp|title\.woff2|hz\.look|梦幻|结构解析/.test(html));
assert(html.includes('campus-photo.yml'));
for(const item of ['近期照片','旧照片，年份不详','补充信息','提交照片','照片里的位置','具体位置（选填）','室内或未建模处，建议补充门牌号等，便于准确建模。','WASD','二层样板间','同上一张','多选','全选','剖开看台','感谢你的照片！让我们一起构建记忆中的二中吧！'])assert(html.includes(item),item);
assert(!/下一步，标地点|下一步，确认|拍摄年份|日期不同的照片/.test(html));
assert(!/请补充具体位置|必须补充文字|可补充位置后确认/.test(html));
const model=JSON.parse(await text('lib/coverage.json'));
const packed=[model.exterior,...model.rooms.map(r=>r.file)];
const files=['campus.svg','map-meta.json','qr.png','qr.svg','favicon.svg',
 'picker/overview.svg','picker/ground.svg','picker/plan.json'];
for(const entry of packed){
 if(!/^\/picker\/[a-z0-9-]+-[a-f0-9]{12}\.dat$/.test(entry.url))throw Error('Unexpected model path');
 files.push(entry.url.slice(1));
}
const plan=JSON.parse(await text('public/picker/plan.json'));
assert.equal(model.frame,'bj31');
assert.deepEqual(model.extent,[plan.west,plan.south,plan.east,plan.north]);
assert.deepEqual(model.labels,plan.labels);
for(const item of plan.files){
 const v=await readFile('public/picker/'+item.file);
 assert.equal(sha(v),item.sha256);
 assert.doesNotMatch(v.toString(),/<script|<foreignObject|onload=|xlink:href="https?:/i);
}
for(const f of packed){
 const buf=await readFile('public'+f.url);
 assert.equal(buf.byteLength,f.bytes);
 assert.equal(sha(buf),f.sha256);
 assert(f.url.endsWith(f.sha256.slice(0,12)+'.dat'));
 const raw=gunzipSync(buf),offset=raw.readUInt32LE(0)+4;
 const meta=JSON.parse(raw.subarray(4,offset));
 assert.equal(meta.v,1);
 assert.equal(f.count*18+offset,raw.length);
 assert.equal(meta.g.reduce((n,v)=>n+v[3],0),f.count*9);
 for(const [place,part,color,n] of meta.g){
  assert(!place||records.some(p=>p.id===place));
  assert(!part.includes(" · ")&&part.length<=60&&/^#[0-9a-f]{6}$/i.test(color)&&n>0&&n%9===0);
 }
}
assert.deepEqual(Object.keys(assets).sort(),files.map(p=>'/'+p).sort());
for(const item of files){
 const url=assets['/'+item];
 assert.ok(url&&url.startsWith('data:'),item);
 assert.equal(sha(Buffer.from(url.split(',')[1],'base64')),sha(await readFile('public/'+item)),item);
}
console.log('OK',records.length,'places,',Object.keys(assets).length,'inlined assets, script integrity verified');
console.log(model.zones.length,'outline zones,',model.rooms.length,'indoor slices,',packed.reduce((n,r)=>n+r.bytes,0),'geometry bytes');
console.log('SHA-256',sha(html));
const lean=await text('dist/pages/index.html');
assert(Buffer.byteLength(lean)<500000,'Keep the two interactive 2D plans within the landing page budget');
const inline=Array.from(lean.matchAll(/<script>([\s\S]+?)<\/script>/g),m=>m[1]);
assert.equal(inline.length,1);
assert(lean.includes("script-src 'sha256-"+sha(inline[0],'base64')+"'"));
const values=JSON.parse(inline[0].slice('globalThis.__hzAssets='.length,inline[0].indexOf(';\n')));
const [overview,before,from,length,after]=JSON.parse(gunzipSync(Buffer.from(values['/picker/plans.gz'],'base64')));
assert.equal(overview,await text('public/picker/overview.svg'));
assert.equal(before+overview.slice(from,from+length)+after,await text('public/picker/ground.svg'));
for(const key of ['/qr.png','/qr.svg','/favicon.svg','/picker/plan.json'])assert.equal(values[key],assets[key]);
const gate=(await text('lib/intake.ts')).match(/export const GATE = '(https:\/\/[^']+)'/)[1];
const layers=new Set();
for(const entry of packed){
 const [path,off]=values[entry.url].split('#');
 assert.match(path,/^\.\/picker\/(inside|outside)-[a-f0-9]{12}\.dat$/);
 assert(path.startsWith(entry===model.exterior?'./picker/outside-':'./picker/inside-'));
 const data=await readFile('dist/pages/'+path.slice(2));
 assert(path.endsWith(sha(data).slice(0,12)+'.dat'));
 assert.equal(sha(data.subarray(Number(off), Number(off)+entry.bytes)),entry.sha256);
 layers.add(new URL(path,gate).href);
}
assert.equal(layers.size,2);
assert(lean.includes('connect-src '+[...endpoints,...layers].join(' ')+';'));
console.log('Pages',Buffer.byteLength(lean),'bytes, both plans, common packs and connection rules verified',sha(lean));
await import('./check-location.mjs');
