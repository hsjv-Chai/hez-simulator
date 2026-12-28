import {build} from 'esbuild';
import {mkdir,copyFile,writeFile,readFile} from 'node:fs/promises';
import {fileURLToPath} from 'node:url';
import {dirname} from 'node:path';
process.chdir(fileURLToPath(new URL('..',import.meta.url)));
const root='dist/inbox', out=root+'/web';
const source=await readFile('lib/intake.ts','utf8');
const gate=/export const GATE = '(https:\/\/[^']+)'/.exec(source)[1];
await mkdir(out+'/review',{recursive:true});
await copyFile('THIRD-PARTY.md',out+'/THIRD-PARTY.txt');
await build({
  entryPoints:['inbox/portal.tsx'],outfile:out+'/review/main.js',
  platform:'browser',format:'iife',bundle:true,minify:true,
  define:{'process.env.NODE_ENV':'"production"'},charset:'utf8',legalComments:'inline',
  target:['chrome94','firefox100','safari15.4']
});
await build({
  entryPoints:['inbox/handler.ts'],outfile:root+'/functions/inbox.mjs',
  platform:'node',format:'esm',bundle:true,target:'node22',charset:'utf8'
});
const model=JSON.parse(await readFile('lib/coverage.json','utf8'));
for(const url of ['/favicon.svg','/campus.svg','/map-meta.json','/picker/overview.svg',
  '/picker/ground.svg','/picker/plan.json',model.exterior.url,...model.rooms.map(r=>r.file.url)]){
  if(!/^\/[a-z0-9\-\/]+\.(?:svg|json|dat)$/.test(url))throw Error('Bad resource name');
  await mkdir(dirname(out+url),{recursive:true});
  await copyFile('public'+url,out+url);
}
const top='<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="referrer" content="no-referrer"><meta name="robots" content="noindex,nofollow"><title>收件审核 · 杭二拾光</title><link rel="icon" href="/favicon.svg"><link rel="stylesheet" href="/review/main.css"></head><body>';
await writeFile(out+'/review/index.html',top+'<!-- Frontend licenses in /THIRD-PARTY.txt --><div id="root"></div><script src="/review/main.js"></script></body></html>\n');
await writeFile(out+'/index.html',top+'<main class="sheet narrow"><h1>杭二拾光</h1><p><a class="button primary wide" href="'+gate+'">去投稿</a></p><a href="/review/">收件审核</a></main></body></html>\n');
await writeFile(out+'/_headers',`/*
  X-Content-Type-Options: nosniff
  Referrer-Policy: no-referrer
  X-Frame-Options: DENY
  X-Robots-Tag: noindex, nofollow
  Permissions-Policy: geolocation=(), microphone=(), camera=()
  Content-Security-Policy: default-src 'none'; script-src 'self'; style-src 'self' 'unsafe-inline'; connect-src 'self' data:; img-src 'self' blob: data:; frame-ancestors 'none'; form-action 'none'; base-uri 'none'
/review/*
  Cache-Control: no-cache
`);
console.log('Review UI, campus assets and function built separately in '+root);
