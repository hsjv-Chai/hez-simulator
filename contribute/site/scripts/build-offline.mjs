import {build} from 'esbuild';
import {readFile,writeFile,readdir,mkdir} from 'node:fs/promises';
import {createHash} from 'node:crypto';
import {fileURLToPath} from 'node:url';
import path from 'node:path';
process.chdir(fileURLToPath(new URL('../',import.meta.url)));
const read=f=>readFile(f,'utf8');
const source=await read('lib/intake.ts');
const origin=source.match(/export const SITE = '(https:\/\/[^']+)'/)[1];
const bundle=await build({
 entryPoints:['offline/start.tsx'],platform:'browser',bundle:true,minify:true,write:false,format:'iife',
 target:['chrome94','firefox100','safari15.4'],define:{'process.env.NODE_ENV':'"production"'},
 legalComments:'inline',outdir:'dist',charset:'utf8',external:['/title.woff2'],
});
function result(ext){return bundle.outputFiles.find(f=>f.path.endsWith(ext)).text}
const types={'.svg':'image/svg+xml','.png':'image/png','.webp':'image/webp','.woff2':'font/woff2','.json':'application/json'};
const uri=async f=>'data:'+types[path.extname(f)]+';base64,'+(await readFile('public/'+f)).toString('base64');
const assets={};
for(const f of ['campus.svg','map-meta.json','south-gate.webp','qr.png','qr.svg',...(await readdir('public/structure')).filter(f=>/^[a-z0-9-]+-(dark|light)\.svg$/.test(f)).map(f=>'structure/'+f)]){
 assets['/'+f]=await uri(f);
}
const js=('globalThis.__hzAssets='+JSON.stringify(assets)+';\n'+result('.js')).replace(/<\/script/gi,'<\\/script').replaceAll('\r\n','\n');
const cspHash=createHash('sha256').update(js).digest('base64');
const css=result('.css').replaceAll('/title.woff2',await uri('title.woff2'));
const notice=(await read('THIRD-PARTY.md')+'\n\n'+await read('public/OFL-title.txt')).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;');
const app=`<!doctype html>
<html lang="zh-CN"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="referrer" content="no-referrer"><meta name="theme-color" content="#211d30">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'sha256-${cspHash}'; style-src 'unsafe-inline'; font-src data:; img-src blob: data:; media-src blob:; connect-src ${origin}/api/ready; base-uri 'none'; form-action 'none'; object-src 'none'">
<title>杭二拾光 · 校园照片投稿</title><link rel="icon" href="${await uri('favicon.svg')}">
<style>${css}
#arrival{display:grid;place-items:center;text-align:center;min-height:100svh;background:radial-gradient(ellipse at 12% 12%,#654758,#241f30 70%,#151521);color:#fff8ea;padding:20px}
#arrival h1{font:400 3.2rem BinjiangTitle,serif;letter-spacing:.14em;padding-left:.14em}
#arrival p{color:#f7dfc2;margin:16px 0 30px}
#arrival button,#arrival a{display:inline-block;padding:11px 22px;border-radius:28px;border:1px solid #eed1ce70;color:#fff6f6;font-size:.94rem}
#arrival a{color:#fcd5ae;border:none}
</style></head>
<body><div id="root"><main id="arrival"><div><h1>杭二拾光</h1>
<p role="status">正在连接投稿站…</p><button type="button" id="stay">直接离线打包</button><a href="${origin}/" rel="noreferrer">打开原站</a>
<noscript>请用开启了 JavaScript 的浏览器打开。</noscript>
</div></main></div><script>${js}</script>
<!-- HZ2-Binjiang contributors, CC BY 4.0. Map data: OpenFreeMap, OpenMapTiles, OpenStreetMap contributors, ODbL. GPL-3.0-or-later source at https://github.com/hsjv-Chai/hez-simulator/tree/main/contribute/site (pending review: https://github.com/hsjv-Chai/hez-simulator/tree/feature/campus-photo/contribute/site)
--><template id="licenses">${notice}</template></body></html>\n`;
await mkdir('dist',{recursive:true});
await writeFile('dist/index.html',app.replaceAll('\r\n','\n'));
console.log('dist/index.html',Buffer.byteLength(app),'bytes',Object.keys(assets).length,'embedded files');
