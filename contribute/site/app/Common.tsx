'use client';

import { useEffect,useRef,useState,type ReactNode } from 'react';
import { BookOpen, ClipboardCheck, ClipboardCopy, ExternalLink, Info, QrCode, X, ShieldCheck } from 'lucide-react';
import { GITHUB_UPLOAD, MODEL, SIM, OFFLINE, formatted, type Progress, STEPS, stages, readable } from '@/lib/intake';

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

export function Header({back=false}:{back?:boolean}) {
  const [active,setActive]=useState('');
  return <>
    <header className="mast"><div className="width mast-inner">
      <a href="/" className="identity" aria-label="杭二滨江，照片投稿首页">
        <img src="/favicon.svg" width="40" height="40" alt=""/>
        <span>杭二滨江</span><span className="brand-detail">开源建模计划</span>
      </a>
      <nav>
        <button className="share" type="button" onClick={()=>setActive('qr')}><QrCode/>扫码投稿</button>
        <button type="button" onClick={()=>setActive('help')}><BookOpen/>投稿指南</button>
        <a href={back?'/':'/progress'} className="statusLink">{back?'去投稿':'查进度'}</a>
      </nav>
    </div></header>
    {active==='qr'&&<Dialog onClose={()=>setActive('')} title="手机扫码投稿">
      <div className="qr"><img src="/qr.svg" width="230" height="230" alt="杭二滨江投稿码"/><p>用手机相机或微信扫一扫，直接选取照片。无需注册。</p>
      <a href="/qr.png" download="杭二滨江校园照片投稿.png" className="button primary">保存二维码</a></div>
    </Dialog>}
    {active==='help'&&<Dialog onClose={()=>setActive('')} title="怎样拍更有用">
      <div className="guide">
        <h3>同一个位置，一正一斜</h3><p>横屏用 1× 镜头。正面照拍齐建筑两端、墙脚和檐口，斜照带出转角、邻楼和柱子。尽量让两张图里都能找到同一扇门或窗。</p>
        <h3>时间与地点分组</h3><p>同一天、同一区域放一组，最多 9 张。方向指镜头朝向，地图标记指拍摄人所站的位置。不确定的可以留空。修缮前的旧照也有价值，请尽量写明年月。</p>
        <h3>保护自己和同学</h3><p>只使用有权分享的照片，遵守所在区域的拍摄规定。尽量拍空场，不拍宿舍内部、出入记录或监控细节。选图后点照片遮住人脸、姓名、学号、车牌等信息，特别留意黑板和公告栏。</p>
        <h3>照片会怎样处理</h3><p>在本机转成 JPEG 副本，最长边不超过 4096 像素。视频只截取你选中的画面。不会上传原文件名、相机定位、视频或声音。照片上的可见信息需要你手动检查。</p>
        <p>提交后由项目审核员查看副本，默认仅用于建模。记下回执码，可以查进度或撤回投稿。<a href="/privacy" target="_blank" rel="noreferrer">了解数据和授权范围</a>。</p>
        <h3>网络不稳时</h3><p>确认授权后，可先保存 ZIP 投稿包。在本页选“导入投稿包”可恢复内容并重新确认。若原站打不开，也可以用<a href={OFFLINE} target="_blank" rel="noreferrer">离线打包页</a>。保存文件没有提交，只有收到回执才算在线送达。</p>
        <h3>如果你想直接公开照片</h3><p>可以登录 GitHub，通过<a href={GITHUB_UPLOAD} target="_blank" rel="noreferrer">公开投稿表单</a>提交脱敏的建筑外观图。附件上传后即可公开访问，请先处理好隐私。</p>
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
export function Footer() {
  return <footer className="width base">
    <span>杭二滨江 · 民间开源建模项目</span>
    <div><a href="/privacy" target="_blank" rel="noreferrer">隐私与授权</a><a href={OFFLINE} rel="noreferrer" target="_blank">离线打包</a><a href="/review">审核入口</a>
      <a href={SIM} rel="noreferrer" target="_blank">联合仓库 <ExternalLink/></a>
      <a href={MODEL} rel="noreferrer" target="_blank">室外工程 <ExternalLink/></a></div>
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
export function Receipt({receipt,entry}:{receipt:string;entry:Progress}) {
  const [local,save]=useState('');
  return <div className="done">
    <ShieldCheck className="success"/>
    <h2>已收到 {entry.count} 张照片</h2>

    <div className="slip"><b>私密回执码</b><code>{formatted(receipt)}</code>
      <p>凭码查进度或撤回，请勿公开。</p>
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
