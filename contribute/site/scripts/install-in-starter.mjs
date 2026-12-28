// Apply authored files to an empty Sites Vinext starter, keeping its identity,
// adapter, dependencies and runtime registration local to the target.
import {readFile,writeFile,lstat,mkdir,copyFile,readdir,access,realpath} from 'node:fs/promises';
import {createHash} from 'node:crypto';
import {resolve,join,dirname,relative,isAbsolute,sep} from 'node:path';
import {fileURLToPath} from 'node:url';
const from=await realpath(fileURLToPath(new URL('../',import.meta.url)));
const pathArg=process.argv[2];
if(!pathArg||pathArg.startsWith('--')||process.argv.slice(3).some(a=>a!=='--apply')){
 throw Error('Usage: node scripts/install-in-starter.mjs <new-starter> [--apply]');
}
const target=await realpath(resolve(pathArg));
function inside(parent,child){
 const rel=relative(parent,child);
 return rel===''||(!isAbsolute(rel)&&rel!=='..'&&!rel.startsWith('..'+sep));
}
if(inside(from,target)||inside(target,from))throw Error('Choose a separate, freshly initialized Sites Vinext directory.');
const inspect=async f=>{
 for(let path=join(target,f);path!==target;path=dirname(path)){
  const st=await lstat(path).catch(e=>{if(e.code!=='ENOENT')throw e;return null});
  if(st?.isSymbolicLink())throw Error('Symlink in target path: '+f);
 }
};
for(const file of ['.openai/hosting.json','app/chatgpt-auth.ts','vite.config.ts','package.json']){
 await inspect(file);
 await access(join(target,file));
}
const pkg=JSON.parse(await readFile(join(target,'package.json'),'utf8'));
const src=JSON.parse(await readFile(join(from,'package.json'),'utf8'));
if(!pkg.dependencies?.vinext&&!pkg.devDependencies?.vinext)throw Error('Vinext starter required.');
// Only unedited collisions with the tested 1.1.7 starter are eligible for replacement.
const defaults={
 'cloudflare-env.d.ts':'8b0eca84aa3364cc7ccc43cc3af6beb88dd34ebd410de08690bf094ce39fbcb0',
 'app/globals.css':'8546d9b115f0addd582f7ceaaa6b1c069310bcc77c43ee7b8acfe0020be3afd7',
 'app/layout.tsx':'fb20da0ae67bb49128afe28c32dba4ff1588e70d6c913a64ef8a0b95f94d63da',
 'app/page.tsx':'c2293d77b0cff0d149cc153eae96eb6f807f0967b12a177b387f8d9b695f6d7f',
 'db/schema.ts':'13ddacbf0be50e054d450a6c642b7fdc1aa943fd6b99084711e07e58b600390d',
 'public/favicon.svg':'e6d2e59b7b5bbb0342e0fb496dfc262decbfe4426bbb7b047aec8d467d1dc6f7',
};
const allowed=async dir=>{
 const list=[];
 for(const entry of await readdir(join(from,dir),{withFileTypes:true})){
  const path=dir+'/'+entry.name;
  if(entry.name.startsWith('.')||entry.isSymbolicLink())continue;
  if(entry.isDirectory())list.push(...await allowed(path));
  else if(entry.isFile()&&/\.(tsx?|css|json|sql|svg|dat|png|woff2|webp|txt)$/.test(path)&&entry.name!=='chatgpt-auth.ts')list.push(path);
 }
 return list;
};
const files=['cloudflare-env.d.ts',...(await Promise.all(['app','lib','public','db','drizzle'].map(allowed))).flat()];
const migrationFiles=await readdir(join(target,'drizzle'),{recursive:true}).catch(e=>{if(e.code!=='ENOENT')throw e;return []});
if(migrationFiles.some(f=>/\.sql$|_snapshot\.json$/i.test(f)))throw Error('Existing migrations. Use a fresh starter.');
for(const file of files){
 await inspect(file);
 const text=await readFile(join(target,file),'utf8').catch(e=>{if(e.code!=='ENOENT')throw e;return null});
 if(text===null)continue;
 if(file==='drizzle/meta/_journal.json'){
  const db=JSON.parse(text);
  if(db.dialect==='sqlite'&&Array.isArray(db.entries)&&db.entries.length===0)continue;
  throw Error('Existing migration history. Use a fresh starter.');
 }
 const sha=createHash('sha256').update(text.replaceAll('\r\n','\n')).digest('hex');
 if(defaults[file]!==sha)throw Error('Existing or changed file: '+file+'. Inspect differences before installing manually.');
}
if(!process.argv.includes('--apply')){console.log('Preview only:',files.length,'source files. Use --apply on a fresh starter.');process.exit(0)}
for(const f of files){
 const dest=join(target,f);
 await mkdir(dirname(dest),{recursive:true});
 await copyFile(join(from,f),dest);
}
pkg.dependencies??={};
for(const dep of ['fflate','lucide-react','zod'])pkg.dependencies[dep]=src.dependencies[dep];
await writeFile(join(target,'package.json'),JSON.stringify(pkg,null,2)+'\n');
console.log('Installed',files.length,'source files. Bind DB and BUCKET, set HZ_OWNER_EMAIL, then update the starter lockfile.');
