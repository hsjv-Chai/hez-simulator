import { chromium, webkit } from 'playwright-core'
import { existsSync, readdirSync, mkdirSync } from 'node:fs'
import { homedir } from 'node:os'
import { fileURLToPath, pathToFileURL } from 'node:url'
import { resolve } from 'node:path'
export const root = fileURLToPath(new URL('../../', import.meta.url))
export const work=resolve(root,'.test/campus-viewer')
export const viewer=resolve(root,'滨江校区·离线查看器/打开校园.html')
export const original=resolve(root,'Campus-3D/滨江校区·独立沙盘.html')
export const out=resolve(work,'qa')
mkdirSync(out,{recursive:true})
const cache=homedir()+'/Library/Caches/ms-playwright/'
const chrome=[process.env.CHROMIUM,
  ...(existsSync(cache)?readdirSync(cache).filter(x=>x.startsWith('chromium_headless_shell-')).map(x=>cache+x+'/chrome-headless-shell-mac-arm64/chrome-headless-shell'):[]),
  chromium.executablePath(),'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome','/usr/bin/chromium'
].find(x=>x && existsSync(x))
const wk=[process.env.WEBKIT,...(existsSync(cache)?readdirSync(cache).filter(x=>x.startsWith('webkit-')).map(x=>cache+x+'/pw_run.sh'):[]),webkit.executablePath()].find(x=>x && existsSync(x))
export async function launch({width=1440,height=900,dpr=2,touch=false,engine=process.env.ENGINE || 'chromium',gl=true}={}){
 const browser=engine==='webkit'? await webkit.launch({headless:true,executablePath:wk}):await chromium.launch({headless:true,executablePath:chrome,args:[
  '--disable-background-networking','--no-first-run',...(gl?['--enable-webgl',...(process.platform==='darwin'?['--use-angle=metal']:[])]:['--disable-webgl'])
 ]})
 const page=await browser.newPage({viewport:{width,height},deviceScaleFactor:dpr,offline:true,hasTouch:touch,isMobile:touch})
 const network=[],errors=[],warnings=[]
 page.on('request',req=>{if(/^https?:/.test(req.url()))network.push(req.url())})
 page.on('pageerror',e=>{errors.push(e.message);console.error(e.message)})
 page.on('console',m=>{if(m.type()==='error')errors.push(m.text());if(m.type()==='warning')warnings.push(m.text().slice(0,200))})
 const open=async(file=viewer,hash='')=>page.goto(pathToFileURL(file).href+hash,{waitUntil:'domcontentloaded',timeout:40000})
 const shot=async(name,delay=170)=>{await page.waitForTimeout(delay);return page.screenshot({path:resolve(out,name+'.jpg'),quality:93,scale:'css',timeout:30000})}
 return {browser,page,errors,network,warnings,open,shot}
}
