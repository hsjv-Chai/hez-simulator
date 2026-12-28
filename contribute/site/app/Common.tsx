'use client';

import { useEffect,useRef,useState,type ReactNode } from 'react';
import { ClipboardCheck, ClipboardCopy, Ellipsis, Info, QrCode, X, ShieldCheck } from 'lucide-react';
import { asset,onPages,privacyURL,progressURL,uploadHome } from '../lib/asset';
import { GITHUB_UPLOAD, SITE, INBOX, PART_BYTES, isReceipt, isNewReceipt, formatted, type Progress, STEPS, stages, readable } from '@/lib/intake';

export const report=(e:unknown)=>e instanceof Error?e.message:'暂时无法继续，请稍后重试。';
const service=onPages?INBOX:'';
const retry='暂时连不上收件站，请保留本页，稍后重试。';
export async function api<T>(action:string,data?:unknown,signal?:AbortSignal):Promise<T> {
  let host=service;
  if(onPages&&(action==='status'||action==='withdraw'||action==='finish')){
    const code=(data as {receipt?:string})?.receipt;
    if(!code||!isReceipt(code))throw new Error('请检查回执码。');
    if(!isNewReceipt(code)){
      if(action==='finish')throw new Error('收件站返回的回执码有误。');
      host=SITE;
    }
  }
  const r=await fetch(host+'/api/'+action,{
    method:data===undefined?'GET':'POST',cache:'no-store',
    credentials:onPages?'omit':'same-origin',redirect:'error',referrerPolicy:'no-referrer',
    headers:{'Content-Type':'application/json','X-Campus-Client':'web'},
    body:data===undefined?undefined:JSON.stringify(data),signal
  }).catch(()=>{throw new Error(onPages&&host===SITE?'暂时连不上旧收件站，请保留原回执码，稍后重试。':retry)});
  let answer;
  try{answer=await r.json()}catch{throw new Error('没有收到服务器回执。请检查网络后重试。')}
  if(!r.ok)throw new Error((answer as {error?:string})?.error||'服务暂时不可用。');
  if(onPages&&action==='start'&&!isNewReceipt(answer?.receipt))throw new Error('收件站返回的回执码有误。');
  return answer as T;
}
export async function send(photo:Blob,index:number,receipt:string,signal:AbortSignal,progress:(f:number)=>void) {
  if(onPages&&!isNewReceipt(receipt))throw new Error('请检查回执码。');
  const size=onPages?PART_BYTES:photo.size;
  for(let offset=0,part=0;offset<photo.size;offset+=size,part++){
    const bit=photo.size>size?photo.slice(offset,offset+size,'image/jpeg'):photo;
    await sendPart(bit,index,receipt,signal,f=>progress((offset+bit.size*f)/photo.size),photo.size>size?part:undefined);
  }
}
function sendPart(photo:Blob,index:number,receipt:string,signal:AbortSignal,progress:(f:number)=>void,part?:number) {
  return new Promise<void>((resolve,reject)=>{
    const x=new XMLHttpRequest();
    const err=(s:string)=>reject(new Error(s));
    x.open('POST',service+'/api/photo');
    x.setRequestHeader('Content-Type','image/jpeg');
    x.setRequestHeader('X-Campus-Client','web');
    x.setRequestHeader('X-Campus-Receipt',receipt);
    x.setRequestHeader('X-Campus-Index',String(index));
    if(part!==undefined)x.setRequestHeader('X-Campus-Part',String(part));
    x.timeout=150000;
    x.upload.onprogress=e=>{if(e.lengthComputable)progress(e.loaded/e.total)};
    x.onerror=()=>err('网络中断，请恢复连接后继续。');
    x.ontimeout=()=>err('网络较慢，请稍后继续上传。');
    x.onabort=()=>err('上传已暂停。');
    x.onload=()=>{
      let r;
      try{r=JSON.parse(x.responseText)}catch{ /* network error page */ }
      if(x.status>=200&&x.status<300&&r?.received===index&&(part===undefined||r.part===part))resolve();
      else err(r?.error||'照片没有传完，请重试。');
    };
    const stop=()=>x.abort();
    if(signal.aborted){err('上传已暂停。');return}
    signal.addEventListener('abort',stop,{once:true});
    x.onloadend=()=>signal.removeEventListener('abort',stop);
    x.send(photo);
  });
}

export function Header({back=false,media}:{back?:boolean;media?:ReactNode}) {
 const [menu,show]=useState<'more'|'qr'|null>(null);
 const identity=<><img src={asset('/favicon.svg')} width="32" height="32" alt=""/><span>杭二拾光</span></>;
 return <>
   <header className="mast"><div className="width mast-inner">
    {back?<a className="identity" href={uploadHome} aria-label="杭二拾光首页">{identity}</a>:<span className="identity">{identity}</span>}
    <nav>
     <a className="statusLink" href={back?uploadHome:progressURL} target={back?undefined:'_blank'} rel="noreferrer">{back?'去投稿':'查进度'}</a>
     <button type="button" onClick={()=>show('more')} aria-label="更多" aria-haspopup="dialog"><Ellipsis aria-hidden="true"/></button>
    </nav>
   </div></header>
   {menu==='more'&&<Dialog title="更多" onClose={()=>show(null)}>
     <div className="more-actions">
       {media&&<div onClick={e=>{if((e.target as Element).closest('button'))show(null)}}>{media}</div>}
       <button type="button" onClick={()=>show('qr')}><QrCode/>投稿二维码</button>
       <a href={GITHUB_UPLOAD} target="_blank" rel="noopener noreferrer">GitHub 公开投稿<span>需登录</span></a>
       <a href={service+'/review'} target="_blank" rel="noopener noreferrer">收件审核</a>
     </div>
   </Dialog>}
   {menu==='qr'&&<Dialog title="扫码投稿" onClose={()=>show(null)}>
     <div className="qr"><img src={asset('/qr.svg')} width="222" height="222" alt="杭二拾光投稿二维码"/>
      <a href={asset('/qr.png')} className="button primary" download="杭二拾光-投稿码.png">保存二维码</a>
     </div>
   </Dialog>}
 </>
}
export function Dialog({title,onClose,children}:{title:string;onClose:()=>void;children:ReactNode}){
  const ref=useRef<HTMLDialogElement>(null);
  useEffect(()=>{
    const el=ref.current;el?.showModal();
    return ()=>el?.close();
  },[]);
  return <dialog className="modal" ref={ref} aria-label={title} onCancel={ev=>{ev.preventDefault();onClose()}} onClick={ev=>{if(ev.target===ev.currentTarget)onClose()}}>
    <div className="modal-box">
      <div className="modal-bar"><h2>{title}</h2><button type="button" aria-label="关闭" className="icon" onClick={onClose}><X/></button></div>
      {children}
    </div>
  </dialog>
}
export function Footer({inside=false}:{inside?:boolean}={}) {
 return <footer className={'width base'+(inside?' in-app':'')}>
   <span>杭二滨江 · 校园照片</span>
   <div><a href={privacyURL} target="_blank" rel="noreferrer">隐私与授权</a></div>
 </footer>;
}

export function Alert({text}:{text:string}){
  return text?<div className="notice error" role="alert"><Info/>{text}</div>:null
}
export function Clipboard({value,label='复制回执码'}:{value:string;label?:string}){
  const [copied,setCopied]=useState(0);
  return <button type="button" className="button outline" onClick={async()=>{
    try{await navigator.clipboard.writeText(value);setCopied(1)}
    catch{setCopied(2)}
  }}>{copied===1?<ClipboardCheck/>:<ClipboardCopy/>}{copied===1?'已复制':copied===2?'请长按上方文字复制':label}</button>
}
export function Steps({entry}:{entry:Progress}){
 const receiving=String(entry.stage)==='receiving';
 if(receiving)return <p>这组照片尚未提交完整，请回到原页面继续上传或撤回。</p>;
 const declined=entry.stage==='declined';
 const active=stages.indexOf(entry.stage);
 const steps=declined?(['pending','declined'] as const):stages.slice(0,4);
 return <>
  <p className="muted">{readable(entry.created)} 提交，共 {entry.count} 张</p>
  <ol className="track">{steps.map((s,i)=><li key={s} className={active>=i?'past':''} aria-current={entry.stage===s?'step':undefined}>{STEPS[s]}</li>)}</ol>
  <p className="small">最近更新于 {readable(entry.updated)}（北京时间）</p>
 </>
}
export function PhotoThanks(){
  return <p className="thanks">感谢你的照片！让我们一起构建记忆中的二中吧！</p>
}
export function Receipt({receipt,entry}:{receipt:string;entry:Progress}) {
  const [local,save]=useState('');
  return <div className="done">
    <ShieldCheck className="success"/>
    <h2>已收到 {entry.count} 张照片</h2>
    <PhotoThanks/>

    <div className="slip"><b>私密回执码</b><code>{formatted(receipt)}</code>
      <p>可查进度或撤回。</p>
      <div className="flex"><Clipboard value={formatted(receipt)}/>
      <button className="button outline" type="button" onClick={()=>{
        try{const list=localCodes();if(!list.includes(receipt))list.unshift(receipt);localStorage.setItem('hz.receipts',JSON.stringify(list.slice(0,40)));save('已保存在此浏览器，可在“查进度”中找到。')}
        catch{save('浏览器未允许本地保存，请手动复制。')}
      }}>本机记住</button></div>{local&&<p role="status">{local}</p>}
    </div>
    <Steps entry={entry}/>
    <a className="button primary wide" href={uploadHome}>再投一组</a>
  </div>
}
export function localCodes():string[] {
 try{
  const list=JSON.parse(localStorage.getItem('hz.receipts')||'[]');
  if(Array.isArray(list))return list.filter(s=>typeof s==='string'&&isReceipt(s)).slice(0,40);
 }catch{ /* no storage */ }
 return [];
}
