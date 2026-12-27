import assert from 'node:assert/strict';
import {createHash} from 'node:crypto';
import {readFile} from 'node:fs/promises';
import {fileURLToPath} from 'node:url';
process.chdir(fileURLToPath(new URL('../',import.meta.url)));
const text=path=>readFile(path,'utf8');
const sha=(s,encoding='hex')=>createHash('sha256').update(s).digest(encoding);
const map=JSON.parse(await text('public/map-meta.json'));
const records=JSON.parse(await text('lib/places.json'));
const art=JSON.parse(await text('lib/artwork.json'));
assert.equal(records.length,new Set(records.map(r=>r.id)).size);
for(const p of records)assert.ok(p.x>=0&&p.x<=1&&p.y>=0&&p.y<=1,p.id);
for(const f of map.files){
 const buf=await readFile((f.file==='places.json'?'lib/':'public/')+f.file);
 assert.equal(f.sha256,sha(buf),f.file);
}
for(const pic of art){
 assert(records.some(p=>p.id===pic.key),pic.key);
 assert(pic.x>=0&&pic.x<=1&&pic.y>=0&&pic.y<=1,pic.id);
 assert(pic.evidence.length&&pic.title&&pic.note&&pic.tip,pic.id);
 if(pic.key==='west-campus')assert(pic.title.includes('备选'));
 for(const k of ['light','dark']){
   const file=await text('public/structure/'+pic.id+'-'+k+'.svg');
   assert(file.includes('viewBox="0 0 1100 500"'));
   assert(!/<script|<foreignObject|javascript:|<image/i.test(file));
 }
}
const html=await text('dist/index.html');
const body=html.match(/<script>([\s\S]+?)<\/script>/)[1];
assert(html.includes("script-src 'sha256-"+sha(body,'base64')+"'"));
assert(!html.includes('<script src='));
assert(html.includes('connect-src https://hez-binjiang-photo.scentedwatermelon4.chatgpt.site/api/ready;'));
assert(!/(?:[A-Z]:\\\\Users\\\\|appgprj_|\.netlify\.app|gh[pousr]_[0-9A-Za-z]{32,}|BEGIN PRIVATE KEY)/.test(html));
const assets=JSON.parse(body.slice('globalThis.__hzAssets='.length,body.indexOf(';\n')));
for(const item of ['campus.svg','south-gate.webp','qr.svg','qr.png','map-meta.json',...art.flatMap(a=>['dark','light'].map(k=>'structure/'+a.id+'-'+k+'.svg'))]){
 const url=assets['/'+item];
 assert.ok(url&&url.startsWith('data:'),item);
 assert.equal(sha(Buffer.from(url.split(',')[1],'base64')),sha(await readFile('public/'+item)),item);
}
console.log('OK',records.length,'places,',art.length,'registered pairs,',Object.keys(assets).length,'inlined assets, script integrity verified');
console.log('SHA-256',sha(html));
