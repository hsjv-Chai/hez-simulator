import {build} from 'esbuild';
import {readFile,writeFile,mkdir} from 'node:fs/promises';
import {gzipSync} from 'node:zlib';
import {createHash} from 'node:crypto';
import {fileURLToPath} from 'node:url';
import path from 'node:path';
process.chdir(fileURLToPath(new URL('../',import.meta.url)));
const read=f=>readFile(f,'utf8');
const source=await read('lib/intake.ts');
const legacy=source.match(/export const SITE = '(https:\/\/[^']+)'/)[1];
const origin=source.match(/export const INBOX = '(https:\/\/[^']+)'/)[1];
const gate=source.match(/export const GATE = '(https:\/\/[^']+)'/)[1];
const target=['chrome94','firefox100','safari15.4'];
const bundle=await build({
 entryPoints:['pages/start.tsx'],platform:'browser',bundle:true,minify:true,write:false,format:'iife',
 target,define:{'process.env.NODE_ENV':'"production"'},
 legalComments:'inline',outdir:'dist',charset:'utf8',
});
function result(ext){return bundle.outputFiles.find(f=>f.path.endsWith(ext)).text}
const types={'.svg':'image/svg+xml','.png':'image/png','.json':'application/json','.dat':'application/octet-stream'};
const uri=async f=>'data:'+types[path.extname(f)]+';base64,'+(await readFile('public/'+f)).toString('base64');
const assets={};
const model=JSON.parse(await read('lib/coverage.json'));
const packed=[model.exterior,...model.rooms.map(r=>r.file)];
const files=['campus.svg','map-meta.json','qr.png','qr.svg','favicon.svg',
 'picker/overview.svg','picker/ground.svg','picker/plan.json'];
for(const entry of packed){
 if(!/^\/picker\/[a-z0-9-]+-[a-f0-9]{12}\.dat$/.test(entry.url))throw Error('Unexpected model path');
 files.push(entry.url.slice(1));
}
for(const f of files){
 assets['/'+f]=await uri(f);
}
async function emit(directory,values,extra=''){
const js=('globalThis.__hzAssets='+JSON.stringify(values)+';\n'+result('.js')).replace(/<\/script/gi,'<\\/script').replaceAll('\r\n','\n');
const cspHash=createHash('sha256').update(js).digest('base64');
const css=result('.css');
const notice=(await read('THIRD-PARTY.md')).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;');
const app=`<!doctype html>
<html lang="zh-CN"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="referrer" content="no-referrer"><meta name="theme-color" content="#ffffff">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'sha256-${cspHash}'; style-src 'unsafe-inline'; font-src data:; img-src blob: data:; media-src blob:; connect-src ${origin}/api/start ${origin}/api/photo ${origin}/api/finish ${origin}/api/withdraw ${origin}/api/status ${legacy}/api/withdraw ${legacy}/api/status${extra}; base-uri 'none'; form-action 'none'; object-src 'none'">
<title>杭二拾光 · 校园照片投稿</title><link rel="icon" href="${await uri('favicon.svg')}">
<style>${css}</style></head>
<body><div id="root"><noscript>请用开启了 JavaScript 的浏览器打开。</noscript></div><script>${js}</script>
<!-- HZ2-Binjiang contributors, CC BY 4.0. Map data: OpenFreeMap, OpenMapTiles, OpenStreetMap contributors, ODbL. GPL-3.0-or-later source at https://github.com/hsjv-Chai/hez-simulator/tree/main/contribute/site (pending review: https://github.com/hsjv-Chai/hez-simulator/tree/feature/campus-photo/contribute/site)
--><template id="licenses">${notice}</template></body></html>\n`;
await mkdir(directory,{recursive:true});
await writeFile(directory+'/index.html',app.replaceAll('\r\n','\n'));
console.log(directory+'/index.html',Buffer.byteLength(app),'bytes');
}

// Keep a self-contained build for reproducible, offline picker tests.
await emit('dist',assets);
// The public QR page embeds both 2D plans. No fetch is needed to pin or confirm a point.
// Keep all rooms in a common file so requests never name a particular room.
const fast=Object.fromEntries(['/favicon.svg','/qr.svg','/qr.png','/picker/plan.json'].map(k=>[k,assets[k]]));
const overview=await read('public/picker/overview.svg'),ground=await read('public/picker/ground.svg');
const common=ground.indexOf('<metadata>');
const from=overview.indexOf('<metadata>');
let shared=0;
if(from>=0&&common>=0){
 while(from+shared<overview.length&&overview[from+shared]===ground[common+shared])shared++;
}
const pack=shared>0?[overview,ground.slice(0,common),from,shared,ground.slice(common+shared)]:[overview,ground,0,0,''];
fast['/picker/plans.gz']=gzipSync(JSON.stringify(pack),{level:9}).toString('base64');
const allowed=[];
await mkdir('dist/pages/picker',{recursive:true});
for(const [name,entries] of [['outside',[model.exterior]],['inside',model.rooms.map(r=>r.file)]]){
 const parts=await Promise.all(entries.map(entry=>readFile('public'+entry.url)));
 const data=Buffer.concat(parts);
 const rel='picker/'+name+'-'+createHash('sha256').update(data).digest('hex').slice(0,12)+'.dat';
 await writeFile('dist/pages/'+rel,data);
 allowed.push(new URL(rel,gate).href);
 let offset=0;
 for(const [i,f] of entries.entries()){
   fast[f.url]='./'+rel+'#'+offset;
   offset+=parts[i].length;
 }
}
await emit('dist/pages',fast,' '+allowed.join(' '));
