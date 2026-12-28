import {build} from 'esbuild';
import {readFile,writeFile,mkdir} from 'node:fs/promises';
import {createHash} from 'node:crypto';
import {fileURLToPath} from 'node:url';
import path from 'node:path';
process.chdir(fileURLToPath(new URL('../',import.meta.url)));
const read=f=>readFile(f,'utf8');
const source=await read('lib/intake.ts');
const origin=source.match(/export const SITE = '(https:\/\/[^']+)'/)[1];
const target=['chrome94','firefox100','safari15.4'];
const arrival=await build({
 entryPoints:['offline/route.ts'],platform:'browser',bundle:true,minify:true,write:false,format:'iife',target,charset:'utf8',
 define:{PLACE_IDS:JSON.stringify(JSON.parse(await read('lib/places.json')).map(row=>row.id))}
});
const pre=arrival.outputFiles[0].text.replace(/<\/script/gi,'<\\/script').replaceAll('\r\n','\n');
const preHash=createHash('sha256').update(pre).digest('base64');
const bundle=await build({
 entryPoints:['offline/start.tsx'],platform:'browser',bundle:true,minify:true,write:false,format:'iife',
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
const js=('globalThis.__hzAssets='+JSON.stringify(assets)+';\n'+result('.js')).replace(/<\/script/gi,'<\\/script').replaceAll('\r\n','\n');
const cspHash=createHash('sha256').update(js).digest('base64');
const css=result('.css');
const notice=(await read('THIRD-PARTY.md')).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;');
const app=`<!doctype html>
<html lang="zh-CN"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="referrer" content="no-referrer"><meta name="theme-color" content="#ffffff">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'sha256-${preHash}' 'sha256-${cspHash}'; style-src 'unsafe-inline'; font-src data:; img-src blob: data:; media-src blob:; connect-src ${origin}/api/ready; base-uri 'none'; form-action 'none'; object-src 'none'">
<title>杭二拾光 · 校园照片投稿</title><link rel="icon" href="${await uri('favicon.svg')}">
<style>${css}</style></head>
<body><div id="root"><main id="arrival"><div><h1>杭二拾光</h1>
<p role="status">正在连接私密投稿…</p><button type="button" id="stay">其他投稿方式</button><a href="${origin}/" rel="noreferrer">直接打开</a>
<noscript>请用开启了 JavaScript 的浏览器打开。</noscript>
</div></main></div><script>${pre}</script><script>${js}</script>
<!-- HZ2-Binjiang contributors, CC BY 4.0. Map data: OpenFreeMap, OpenMapTiles, OpenStreetMap contributors, ODbL. GPL-3.0-or-later source at https://github.com/hsjv-Chai/hez-simulator/tree/main/contribute/site (pending review: https://github.com/hsjv-Chai/hez-simulator/tree/feature/campus-photo/contribute/site)
--><template id="licenses">${notice}</template></body></html>\n`;
await mkdir('dist',{recursive:true});
await writeFile('dist/index.html',app.replaceAll('\r\n','\n'));
console.log('dist/index.html',Buffer.byteLength(app),'bytes',Object.keys(assets).length,'embedded files');
