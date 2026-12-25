// Run one GPU test at a time. All pages use temporary, offline contexts.
import {spawnSync} from 'node:child_process'
import {fileURLToPath} from 'node:url'
const tests=[
 ['chromium','check','--full'],
 ['webkit','check','--full'],
 ['chromium','fallback'],
 ['chromium','layout'],
 ['webkit','layout'],
 ['chromium','movement'],
]
let failures=0
for(const [engine,name,...args] of tests){
  const id=engine+'-'+name
  if(process.argv.length>2&&!process.argv.slice(2).includes(id))continue
  console.log(id)
  const path=fileURLToPath(new URL(name+'.mjs',import.meta.url))
  const result=spawnSync(process.execPath,[path,...args],{
    env:{...process.env,ENGINE:engine},stdio:'inherit',timeout:155000,
  })
  if(result.status!==0){failures++;console.error(id,result.error?.message||result.status)}
}
process.exitCode=failures?1:0
