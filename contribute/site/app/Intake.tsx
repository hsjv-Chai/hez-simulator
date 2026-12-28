'use client';

import { useEffect,useRef,useState,type ChangeEvent } from 'react';
import { Camera, ImagePlus, ShieldCheck, Video } from 'lucide-react';
import { LIMIT, POLICY, INBOX_POLICY, RECENT, digest, formatted, validTaken, type Progress, type PhotoMeta, type Details } from '@/lib/intake';
import { api, Alert, Clipboard, Dialog, Receipt, report, send, Header, Footer } from './Common';
import { ExtraFields, type SceneFields } from './Geo';
import { validLocation, type Marked } from '@/lib/location';
import { preparePhoto,type PreparedPhoto } from './media';
import MaskEditor from './MaskEditor';
import VideoFrames from './VideoFrames';
import PhotoLocations,{type Subject} from './PhotoLocations';
import {onPages, privacyURL} from '@/lib/asset';

const accept='image/jpeg,image/png,image/webp,image/heic,image/heif,.heic,.heif';
type Pic=PreparedPhoto & Subject & {sha:string};
type Session={receipt:string;id:string;sent:number};
const initial:SceneFields={taken:RECENT,direction:'不确定',note:''};
export default function Intake() {
 const serial=useRef(0);
 const [pics,setPics]=useState<Pic[]>([]);
 const [busy,work]=useState('');
 const [errors,error]=useState('');
 const [drag,dragging]=useState(false);
 const [video,openVideo]=useState<File|null>(null);
 const [editing,edit]=useState<Pic|null>(null);
 const [scene,update]=useState<SceneFields>(initial);
 const [credit,setCredit]=useState('');
 const [permit,permission]=useState<Details['permit']>('model');
 const [attest,attestTo]=useState(false);
 const [confirmCancel,requestCancel]=useState(false);
 const [upload,setUpload]=useState<Session|null>(null);
 const [sending,markSending]=useState(false);
 const [percent,setPercent]=useState(0);
 const [complete,finish]=useState<Progress|null>(null);
 const files=useRef<HTMLInputElement>(null),camera=useRef<HTMLInputElement>(null),clip=useRef<HTMLInputElement>(null);
 const problem=useRef<HTMLDivElement>(null);
 const temp=useRef(new Set<string>()),list=useRef<Pic[]>([]),inFlight=useRef(false),reading=useRef(false),controller=useRef<AbortController|null>(null);
 const locked=!!busy||!!upload||sending;
 const canAdd=pics.length<LIMIT&&!locked;
 const empty=!pics.length&&!complete;
 const missing=pics.filter(p=>!p.location||!validLocation(p.location)).length;
 const hasPlace=!missing;
 const ready=attest&&hasPlace&&validTaken(scene.taken)&&pics.length>0&&!busy&&!sending;
 useEffect(()=>{
   const urls=temp.current;
   return ()=>{urls.forEach(x=>URL.revokeObjectURL(x));urls.clear()};
 },[]);
 useEffect(()=>{
   const warn=(e:BeforeUnloadEvent)=>{e.preventDefault();e.returnValue=''};
   if(!complete&&(pics.length||sending))window.addEventListener('beforeunload',warn);
   return ()=>window.removeEventListener('beforeunload',warn);
 },[pics.length,complete,sending]);
 useEffect(()=>{
   if(errors)requestAnimationFrame(()=>problem.current?.scrollIntoView({block:'nearest'}));
 },[errors]);
 function updatePics(items:Pic[]){
   const old=list.current,keep=new Set(items.map(x=>x.url));
   old.forEach(x=>{if(!keep.has(x.url)){URL.revokeObjectURL(x.url);temp.current.delete(x.url)}});
   list.current=items;setPics(items);attestTo(false);
   if(!items.length){
     update(initial);
     permission('model');setCredit('');
   }
 }
 async function add(image:PreparedPhoto,videoSec?:number,replace?:Pic){
   const sha=await digest(await image.blob.arrayBuffer());
   if(list.current.some(x=>x!==replace&&x.sha===sha))throw new Error('这张图已在本组中。');
   if(!replace&&list.current.length>=LIMIT)throw new Error('本组已满。');
   const url=URL.createObjectURL(image.blob);temp.current.add(url);
   const next={...image,id:replace?.id??++serial.current,location:replace?.location,url,sha,videoSec,covered:!!replace};
   updatePics(replace?list.current.map(x=>x===replace?next:x):[...list.current,next]);
 }
 async function load(selected:File[]){
   if(!selected.length||reading.current||locked)return;
   const max=LIMIT-list.current.length;
   const failures:string[]=[];
   if(selected.length>max)failures.push('每组最多 9 张，超出的部分请分组提交。');
   reading.current=true;error('');
   try{
    for(const [i,file] of selected.slice(0,max).entries()){
      work('正在本机处理 '+(i+1)+' / '+Math.min(max,selected.length));
      try{await add(await preparePhoto(file))}catch(e){failures.push('第 '+(i+1)+' 张，'+report(e))}
    }
   }finally{reading.current=false;work('');error(failures.join(' '))}
 }
 function selectFiles(e:ChangeEvent<HTMLInputElement>){
   const all=Array.from(e.target.files||[]);e.target.value='';void load(all);
 }
 async function discard(){
   if(inFlight.current||!upload)return;
   markSending(true);error('');
   try{
    await api('withdraw',{receipt:upload.receipt});setUpload(null);setPercent(0);requestCancel(false);
    attestTo(false);
   }catch(e){error(report(e));requestCancel(false)}
   finally{markSending(false)}
 }
 function locate(ids:number[],location:Marked){
   if(locked||!ids.length||!validLocation(location))return;
   const next=list.current.map(p=>ids.includes(p.id)?{...p,location}:p);
   list.current=next;setPics(next);error('');
 }
 function compile(){
   const manifest:PhotoMeta[]=pics.map(x=>({w:x.width,h:x.height,bytes:x.blob.size,sha:x.sha,videoSec:x.videoSec,location:x.location}));
   const first=pics[0]?.location;
   if(!first||missing)throw new Error('请为每张照片标记位置。');
   const details:Details={...scene,...first,pin:null,credit,permit,attest:true,policy:onPages?INBOX_POLICY:POLICY};
   return {manifest,details};
 }
 async function sendBatch(){
   if(!ready||inFlight.current)return;
   const sessionAbort=new AbortController();controller.current=sessionAbort;
   const signal=sessionAbort.signal;
   inFlight.current=true;markSending(true);error('');
   try{
     const {manifest,details}=compile();
     let s=upload;
     if(!s){
       const r=await api<{id:string;receipt:string}>('start',{manifest,details},signal);
       s={...r,sent:0};setUpload(s);
     }
     const count=pics.length;
     for(let i=s.sent;i<count;i++){
       await send(pics[i].blob,i,s.receipt,signal,p=>setPercent(Math.floor((i+p)*98/count)));
       s={...s,sent:i+1};setUpload(s);
     }
     const done=await api<Progress>('finish',{receipt:s.receipt},signal);
     setPercent(100);finish(done);updatePics([]);
     requestAnimationFrame(()=>window.scrollTo({top:0}));
   }catch(e){error(signal.aborted?'上传已暂停，保留本页可继续。':report(e))}
   finally{inFlight.current=false;markSending(false);controller.current=null}
 }
 const extraMedia=<>
   <button type="button" disabled={!canAdd} className="button outline" onClick={()=>camera.current?.click()}><Camera/>拍照</button>
   <button type="button" disabled={!canAdd} className="button outline" onClick={()=>clip.current?.click()}><Video/>视频选帧</button>
 </>;
 return <div className={'uploader'+(empty?' start':'')+(complete?' delivered':'')}>
  <Header media={canAdd&&!complete?extraMedia:undefined}/>
  <main className="contribution">
   <article className="sheet submit-box">
    {complete&&upload?<Receipt receipt={upload.receipt} entry={complete}/>:<>
    {empty&&<div className="pickTitle"><h1>校园照片投稿</h1><p>杭州二中 · 滨江校区</p></div>}
      <div className="picker">
       <input type="file" id="photos" hidden aria-label="照片文件" accept={accept} multiple ref={files} onChange={selectFiles}/>
       <input type="file" id="camera" hidden aria-label="用相机拍照" accept="image/*" capture="environment" ref={camera} onChange={selectFiles}/>
       <input type="file" id="film" hidden aria-label="从本机视频选帧" accept="video/mp4,video/quicktime,video/webm,video/x-m4v,.mp4,.mov,.m4v,.webm" ref={clip} onChange={e=>{
         const f=e.target.files?.[0];e.target.value='';if(f&&!locked)openVideo(f);
       }}/>
       {pics.length===0?
        <button type="button" disabled={!canAdd} onDragOver={e=>{e.preventDefault();dragging(true)}} onDragLeave={()=>dragging(false)}
          onDrop={e=>{e.preventDefault();dragging(false);void load(Array.from(e.dataTransfer.files))}}
          className={'drop'+(drag?' dragging':'')} onClick={()=>files.current?.click()}>
          <ImagePlus aria-hidden="true"/><b>{busy||(drag?'松开以添加':'选择照片')}</b><span>一次最多 9 张</span>
        </button>:<PhotoLocations pics={pics} busy={busy} locked={locked} canAdd={canAdd}
          add={()=>files.current?.click()} edit={p=>edit(p)} locate={locate}
          remove={p=>{updatePics(pics.filter(t=>t.id!==p.id));error('')}}/>}
       {empty&&<p className="safety"><ShieldCheck/>免登录 · 私密投稿</p>}
      </div>
    {!empty&&<section className="confirm">
      <fieldset disabled={locked} inert={locked}>
        <ExtraFields value={scene} change={patch=>update(t=>({...t,...patch}))}>
          <section>
            <label className="field-label" htmlFor="credit">署名</label>
            <input type="text" autoComplete="off" id="credit" placeholder="留空即匿名" maxLength={22} value={credit} onChange={e=>setCredit(e.target.value)}/>
          </section>
          <section>
            <label className="field-label" htmlFor="permit">照片用途</label>
            <select id="permit" value={permit} onChange={e=>{permission(e.target.value==='publish'?'publish':'model');attestTo(false)}}>
              <option value="model">仅供内部参考</option>
              <option value="publish">允许公开引用</option>
            </select>
          </section>
        </ExtraFields>
        <div className="agree">
          <label className="consent"><input id="attest" type="checkbox" checked={attest} onChange={e=>attestTo(e.target.checked)}/>
            <span>{permit==='publish'?'我允许公开引用这些照片':'我同意照片仅供内部参考'}</span>
          </label>
          <a href={privacyURL} target="_blank" rel="noreferrer">隐私与授权</a>
        </div>
      </fieldset>
      {sending&&<div className="transfer" role="status"><progress max="100" value={percent}/><span>{percent>=98?'正在核验收件':upload?'上传中 '+percent+'%':'正在建立投稿'}</span>
       <button type="button" className="text" onClick={()=>controller.current?.abort()}>暂停</button></div>}
      {upload&&!sending&&!complete&&<div className="slip"><b>尚未确认收件</b><p>请保留本页，点击“继续上传”。</p>
       <code>{formatted(upload.receipt)}</code><Clipboard value={formatted(upload.receipt)}/></div>}
    </section>}
    <div ref={problem}><Alert text={errors}/></div>
    {!empty&&<div className="actions">
      {upload&&!sending&&<button type="button" className="button outline" onClick={()=>requestCancel(true)}>放弃本次上传</button>}
      <button type="button" className="button primary" onClick={sendBatch} disabled={!ready}>
       {sending?'正在提交':upload?'继续上传':missing?'还需标记 '+missing+' 张':'提交照片'}
      </button>
    </div>}
    </>}
   </article>
   {editing&&<MaskEditor photo={editing} onCancel={()=>edit(null)} onApply={next=>{
     const p=editing;edit(null);work('正在应用遮挡');error('');
     void add(next,p.videoSec,p).catch(e=>error(report(e))).finally(()=>work(''));
   }}/>}
   {video&&<VideoFrames file={video} remaining={LIMIT-pics.length} onClose={()=>openVideo(null)}
     onPick={(p,t)=>{work('正在本机截取画面');error('');void add(p,t).catch(e=>error(report(e))).finally(()=>work(''))}}/>}
   {confirmCancel&&<Dialog title="放弃这次上传？" onClose={()=>requestCancel(false)}>
    <div className="guide"><p>会删除本组已传到服务器的副本。本页选图保留，可以重新编辑后再提交。</p>
    <div className="flex"><button type="button" className="button outline" onClick={()=>requestCancel(false)}>返回</button>
    <button type="button" className="button danger" disabled={sending} onClick={discard}>删除上传副本</button></div></div>
   </Dialog>}
  </main>
  {(empty||complete)&&<Footer inside/>}
 </div>
}
