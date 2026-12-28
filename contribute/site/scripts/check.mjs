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
const body=html.match(/<script>([\s\S]+?)<\/script>/)[1];
assert(html.includes("script-src 'sha256-"+sha(body,'base64')+"'"));
assert(!html.includes('<script src='));
assert(html.includes('connect-src https://hez-binjiang-photo.scentedwatermelon4.chatgpt.site/api/ready;'));
assert(!/(?:[A-Z]:\\\\Users\\\\|appgprj_|\.netlify\.app|gh[pousr]_[0-9A-Za-z]{32,}|BEGIN PRIVATE KEY)/.test(html));
const assets=JSON.parse(body.slice('globalThis.__hzAssets='.length,body.indexOf(';\n')));
assert(!/\/structure\/|切换风格|south-gate\.webp|title\.woff2|hz\.look|建模|模型|梦幻|结构解析/.test(html));
assert(html.includes('campus-photo.yml'));
for(const item of ['近期照片','旧照片，年份不详','补充信息','生成投稿包'])assert(html.includes(item),item);
assert(!/下一步，标地点|下一步，确认|拍摄年份|日期不同的照片/.test(html));
assert.deepEqual(Object.keys(assets).sort(),['campus.svg','map-meta.json','qr.png','qr.svg','favicon.svg'].map(p=>'/'+p).sort());
for(const item of ['campus.svg','map-meta.json','qr.png','qr.svg','favicon.svg']){
 const url=assets['/'+item];
 assert.ok(url&&url.startsWith('data:'),item);
 assert.equal(sha(Buffer.from(url.split(',')[1],'base64')),sha(await readFile('public/'+item)),item);
}
console.log('OK',records.length,'places,',Object.keys(assets).length,'inlined assets, script integrity verified');
console.log('SHA-256',sha(html));
