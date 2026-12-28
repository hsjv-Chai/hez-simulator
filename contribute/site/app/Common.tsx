'use client';

import { useEffect,useRef,useState,type ReactNode } from 'react';
import { ArrowUpRight, ClipboardCheck, ClipboardCopy, Info, QrCode, X, ShieldCheck } from 'lucide-react';
import { asset } from '../lib/asset';
import { GITHUB_UPLOAD, GATE, SITE, formatted, type Progress, STEPS, stages, readable } from '@/lib/intake';

export const report=(e:unknown)=>e instanceof Error?e.message:'暂时无法继续，请稍后重试。';
export async function api<T>(action:string,data?:unknown,signal?:AbortSignal):Promise<T> {
  const r=await fetch('/api/'+action,{
    method:data===undefined?'GET':'POST',cache:'no-store',
    headers:{'Content-Type':'application/json','X-Campus-Client':'web'},
    body:data===undefined?undefined:JSON.stringify(data),signal
  });
  let answer;
  try{answer=await r.json()}catch{throw new Error('没有收到服务器回执。请检查网络后重试。')}
  if(!r.ok)throw new Error((answer as {error?:string})?.error||'服务暂时不可用。');
  return answer as T;
}
export function send(photo:Blob,index:number,receipt:string,signal:AbortSignal,progress:(f:number)=>void) {
  return new Promise<void>((resolve,reject)=>{
    const x=new XMLHttpRequest();
    const err=(s:string)=>reject(new Error(s));
    x.open('POST','/api/photo');
    x.setRequestHeader('Content-Type','image/jpeg');
    x.setRequestHeader('X-Campus-Client','web');
    x.setRequestHeader('X-Campus-Receipt',receipt);
    x.setRequestHeader('X-Campus-Index',String(index));
    x.timeout=150000;
    x.upload.onprogress=e=>{if(e.lengthComputable)progress(e.loaded/e.total)};
    x.onerror=()=>err('网络中断，请恢复连接后继续。');
    x.ontimeout=()=>err('网络较慢，请稍后继续上传。');
    x.onabort=()=>err('上传已暂停。');
    x.onload=()=>{
      let r;
      try{r=JSON.parse(x.responseText)}catch{ /* network error page */ }
      if(x.status>=200&&x.status<300&&r?.received===index)resolve();
      else err(r?.error||'照片没有传完，请重试。');
    };
    const stop=()=>x.abort();
    if(signal.aborted){err('上传已暂停。');return}
    signal.addEventListener('abort',stop,{once:true});
    x.onloadend=()=>signal.removeEventListener('abort',stop);
    x.send(photo);
  });
}

export function PublicLink({primary=false}:{primary?:boolean}){
 return <a className={primary?'public-post button primary':'public-post'} href={GITHUB_UPLOAD}
   aria-label="GitHub 公开投稿，需登录" target="_blank" rel="noopener noreferrer">
   GitHub 公开投稿<ArrowUpRight aria-hidden="true"/>
 </a>
}
export function Header({back=false,offline=false}:{back?:boolean;offline?:boolean}) {
 const [qr,show]=useState(false);
 return <>
   <header className="mast"><div className="width mast-inner">
    <a className="identity" href={offline?GATE:'/'} target={offline?'_blank':undefined} rel="noreferrer" aria-label="杭二拾光首页">
     <img src={asset('/favicon.svg')} width="32" height="32" alt=""/><span>杭二拾光</span>
    </a>
    <nav>
     <button type="button" onClick={()=>show(true)} aria-label="扫码投稿"><QrCode aria-hidden="true"/><span>扫码</span></button>
     <a className="statusLink" href={offline?SITE+'/':back?'/':'/progress'} target={offline?'_blank':undefined} rel="noreferrer">{offline||back?'去投稿':'查进度'}</a>
    </nav>
   </div></header>
   {qr&&<Dialog title="扫码投稿" onClose={()=>show(false)}>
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
export function Footer({offline=false,backup,inside=false}:{offline?:boolean;backup?:()=>void;inside?:boolean}={}) {
 return <footer className={'width base'+(inside?' in-app':'')}>
   <span>杭二滨江 · 校园照片</span>
   <div><a href={offline?SITE+'/privacy':'/privacy'} target="_blank" rel="noreferrer">隐私</a>
    {backup&&<button type="button" onClick={backup}>备用</button>}
    <a href={offline?SITE+'/review':'/review'}>审核</a>
   </div>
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
export function Receipt({receipt,entry,filledGap=false}:{receipt:string;entry:Progress;filledGap?:boolean}) {
  const [local,save]=useState('');
  return <div className="done">
    <ShieldCheck className="success"/>
    <h2>已收到 {entry.count} 张照片</h2>
    <p className="thanks">{filledGap?'谢谢你帮我们补上校园地图的这一处空白。':'谢谢你和我们一起记录杭二。'}</p>

    <div className="slip"><b>私密回执码</b><code>{formatted(receipt)}</code>
      <p>可查进度或撤回。</p>
      <div className="flex"><Clipboard value={formatted(receipt)}/>
      <button className="button outline" type="button" onClick={()=>{
        try{const list=localCodes();if(!list.includes(receipt))list.unshift(receipt);localStorage.setItem('hz.receipts',JSON.stringify(list.slice(0,40)));save('已保存在此浏览器，可在“查进度”中找到。')}
        catch{save('浏览器未允许本地保存，请手动复制。')}
      }}>本机记住</button></div>{local&&<p role="status">{local}</p>}
    </div>
    <Steps entry={entry}/>
    <a className="button primary wide" href="/">再投一组</a>
  </div>
}
export function localCodes():string[] {
 try{
  const list=JSON.parse(localStorage.getItem('hz.receipts')||'[]');
  if(Array.isArray(list))return list.filter(s=>typeof s==='string'&&/^[A-HJ-NP-Z2-9]{24}$/.test(s)).slice(0,40);
 }catch{ /* no storage */ }
 return [];
}
