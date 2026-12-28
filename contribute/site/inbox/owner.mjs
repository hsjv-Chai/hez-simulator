// Run only from a trusted local CLI installation. Never included in web assets.
// The 10-minute single-use code stays on this machine. Only its digest is stored.
import {createHash,randomBytes} from 'node:crypto';
import {spawnSync} from 'node:child_process';
import {resolve} from 'node:path';
import {existsSync} from 'node:fs';

const target=process.argv[2]||'hz2-campus-v1';
if(!/^(hz2-campus-v1|hz2-qa-[a-z0-9]{24})$/.test(target)||!/^[\da-f-]{36}$/.test(process.env.NETLIFY_SITE_ID||'')){
  throw Error('Set NETLIFY_SITE_ID to the inbox project ID.');
}
const alphabet='ABCDEFGHJKLMNPQRSTUVWXYZ23456789';
const code=Array.from(randomBytes(20),v=>alphabet[v&31]).join('');
const proof=createHash('sha256').update(code).digest('hex');
const cli=resolve('node_modules/netlify-cli/bin/run.js');
if(!existsSync(cli))throw Error('Run from a trusted local installation of netlify-cli.');
const result=spawnSync(process.execPath,[cli,'blobs:set',target,'owner/once',(Date.now()+600000)+'.'+proof,'--force'],{
  windowsHide:true,timeout:180000,env:{...process.env,CI:'1',NETLIFY_CLI_TELEMETRY_DISABLED:'1'}
});
if(result.status!==0)throw Error('Cannot set one-time code. Check Netlify CLI login and site permissions.');
console.log(code);
