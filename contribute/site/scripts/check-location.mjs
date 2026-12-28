// Execute the same projection, mesh decoding, ray casting and schema as the app.
import {build} from 'esbuild';
import {createRequire} from 'node:module';
import {mkdtemp,rmdir,unlink} from 'node:fs/promises';
import {join} from 'node:path';
import {tmpdir} from 'node:os';
const dir=await mkdtemp(join(tmpdir(),'campus-test-'));
const file=join(dir,'location.cjs');
try{
 await build({entryPoints:['scripts/location.test.ts'],platform:'node',bundle:true,format:'cjs',outfile:file});
 const {check}=createRequire(import.meta.url)(file);
 await check();
}finally{
 await unlink(file).catch(e=>{if(e.code!=='ENOENT')throw e});
 await rmdir(dir);
}
