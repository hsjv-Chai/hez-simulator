'use client';

import { useEffect,useRef,useState,type ChangeEvent } from 'react';
import { Camera, ImagePlus, MapPin, Plus, ShieldCheck, Video, X, FolderOpen,Share2,Download,PackageCheck,WifiOff } from 'lucide-react';
import { LIMIT, POLICY, SITE, OFFLINE, RECENT, bytes, digest, formatted, seconds, validTaken, type Progress, type PhotoMeta, type Details } from '@/lib/intake';
import { api, Alert, Clipboard, Dialog, Receipt, report, send, Header, Footer, PublicLink } from './Common';
import { Location, places, type SceneFields } from './Geo';
import { describe, validLocation, type Marked } from '@/lib/location';
import { preparePhoto,type PreparedPhoto } from './media';
import MaskEditor from './MaskEditor';
import VideoFrames from './VideoFrames';
import {makeDraft,downloadDraft,readDraft} from './draft';

const accept='image/jpeg,image/png,image/webp,image/heic,image/heif,.heic,.heif';
type Pic=PreparedPhoto & {url:string;sha:string;videoSec?:number;covered?:boolean};
type Session={receipt:string;id:string;sent:number};
const initial:SceneFields={place:'',other:'',pin:null,taken:RECENT,direction:'不确定',note:''};
export default function Intake({offline=false,startPoint}:{offline?:boolean;startPoint?:Marked}) {
 const [backup,showBackup]=useState(false);
 const [archive,offer]=useState<File|null>(null);
 const [canShare,shareEnabled]=useState(false);
 const [pics,setPics]=useState<Pic[]>([]);
 const [busy,work]=useState('');
 const [errors,error]=useState('');
 const [saved,tell]=useState('');
 const drafts=useRef<HTMLInputElement>(null);
 const [drag,dragging]=useState(false);
 const [video,openVideo]=useState<File|null>(null);
 const [editing,edit]=useState<Pic|null>(null);
 const [scene,update]=useState<SceneFields>(()=>
   offline&&startPoint&&validLocation(startPoint)?{...initial,...startPoint}:initial);
 const [credit,setCredit]=useState('');
 const [permit,permission]=useState<Details['permit']>('model');
 const [attest,attestTo]=useState(false);
 const [confirmCancel,requestCancel]=useState(false);
 const [upload,setUpload]=useState<Session|null>(null);
 const [sending,markSending]=useState(false);
 const [percent,setPercent]=useState(0);
 const [complete,finish]=useState<Progress|null>(null);
 const [filledGap,rememberGap]=useState(false);
 const files=useRef<HTMLInputElement>(null),camera=useRef<HTMLInputElement>(null),clip=useRef<HTMLInputElement>(null);
 const problem=useRef<HTMLDivElement>(null);
 const temp=useRef(new Set<string>()),list=useRef<Pic[]>([]),inFlight=useRef(false),reading=useRef(false),controller=useRef<AbortController|null>(null);
 const locked=!!busy||!!upload||sending;
 const canAdd=pics.length<LIMIT&&!locked;
 const empty=!pics.length&&!complete;
 const hasPlace=validLocation(scene);
 const ready=attest&&hasPlace&&validTaken(scene.taken)&&pics.length>0&&!busy&&!sending;
 useEffect(()=>{
   const urls=temp.current;
   const p=new URLSearchParams(location.search).get('place');
   if(places.find(k=>k.id===p))update(t=>t.target?t:{...t,place:p!});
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
   list.current=items;setPics(items);attestTo(false);tell("");
   if(!items.length){
     const p=new URLSearchParams(location.search).get('place');
     update({...initial,place:places.some(k=>k.id===p)?p!:''});
     permission('model');setCredit('');
   }
 }
 async function add(image:PreparedPhoto,videoSec?:number,replace?:Pic){
   const sha=await digest(await image.blob.arrayBuffer());
   if(list.current.some(x=>x!==replace&&x.sha===sha))throw new Error('这张图已在本组中。');
   if(!replace&&list.current.length>=LIMIT)throw new Error('本组已满。');
   const url=URL.createObjectURL(image.blob);temp.current.add(url);
   const next={...image,url,sha,videoSec,covered:!!replace};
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
 function compile(){
   const manifest:PhotoMeta[]=pics.map(x=>({w:x.width,h:x.height,bytes:x.blob.size,sha:x.sha,videoSec:x.videoSec}));
   const details:Details={...scene,credit,permit,attest:true,policy:POLICY};
   return {manifest,details};
 }
 async function save(){
   if(!ready)return;
   work('正在打包');error('');
   try{
     const {manifest,details}=compile();
     const file=await makeDraft(pics,details,manifest,describe(scene));
     let ok=false;try{ok=!!navigator.canShare?.({files:[file]})}catch{}
     shareEnabled(ok);offer(file);
   }catch{error('浏览器未能保存，请保留本页重试。')}
   finally{work('')}
 }
 async function share(){
   if(!archive)return;
   try{await navigator.share({files:[archive]})}
   catch(e){if((e as Error)?.name!=='AbortError')tell('请先保存，再私下发送 ZIP。')}
 }
 async function restore(file:File) {
   if(locked||reading.current||pics.length)return;
   work('正在核对投稿包');reading.current=true;error('');tell('');
   try {
     const {pics:media,details:d}=await readDraft(file);
     const {place,other,pin,target,direction,taken,note}=d;
     updatePics(media.map(pic=>{
       const url=URL.createObjectURL(pic.blob);temp.current.add(url);return {...pic,url};
     }));
     update({place,other,pin,target,direction,taken,note});permission(d.permit);setCredit(d.credit);attestTo(false);
   }catch(e){error(report(e))}
   finally{work('');reading.current=false}
 }
 async function sendBatch(){
   if(offline||!ready||inFlight.current)return;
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
     rememberGap(scene.target?.kind==='manual');setPercent(100);finish(done);updatePics([]);
     requestAnimationFrame(()=>window.scrollTo({top:0}));
   }catch(e){error(signal.aborted?'上传已暂停，保留本页可继续。':report(e))}
   finally{inFlight.current=false;markSending(false);controller.current=null}
 }
 const extraMedia=<>
   <button type="button" disabled={!canAdd} className="button outline" onClick={()=>camera.current?.click()}><Camera/>拍照</button>
   <button type="button" disabled={!canAdd} className="button outline" onClick={()=>clip.current?.click()}><Video/>视频选帧</button>
 </>;
 return <div className={'uploader'+(empty?' start':'')+(complete?' delivered':'')+(offline?' offline':'')}>
  <Header offline={offline}/>
  <main className="contribution">
   <article className="sheet submit-box">
    {offline&&<div className="offlineFlag"><WifiOff/>离线打包 <span>仅存本机</span></div>}
    {complete&&upload?<Receipt receipt={upload.receipt} entry={complete} filledGap={filledGap}/>:<>
    {empty&&<div className="pickTitle"><h1>{offline?'保存照片包':'校园照片投稿'}</h1><p>杭州二中 · 滨江校区</p></div>}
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
          <ImagePlus aria-hidden="true"/><b>{busy||(drag?'松开以添加':'选择照片')}</b><span>每组最多 9 张</span>
        </button>:<>
        <div className="sectionTitle gallery-title">
          <h1>已选 {pics.length} 张照片</h1>
          {busy?<span role="status">{busy}</span>:canAdd?<div className="add-media">{extraMedia}</div>:null}
        </div>
        <div className="gallery">{pics.map((p,i)=><div key={p.url} className="photo">
          <button type="button" className="image" disabled={locked} onClick={()=>edit(p)} aria-label={'查看或遮挡第 '+(i+1)+' 张'}>
           <img src={p.url} alt={'第 '+(i+1)+' 张'}/><span>{p.covered?'已遮挡':p.videoSec!==undefined?seconds(p.videoSec):'查看 / 遮挡'}</span>
          </button>
          <button type="button" className="remove" aria-label={'移除第 '+(i+1)+' 张'} disabled={locked} onClick={()=>{updatePics(pics.filter(t=>t!==p));error('')}}><X/></button>
         </div>)}
         {canAdd&&<button type="button" className="more" onClick={()=>files.current?.click()}><Plus/>添加照片</button>}
        </div>
        </>}
       {empty&&<div className="alternates">{extraMedia}</div>}
       {empty&&!!scene.place&&<p className="prefill"><MapPin/><span>{describe(scene)}</span><button type="button" className="text" onClick={()=>update(t=>({...t,place:'',other:'',target:undefined}))}>清除预选</button></p>}
       {empty&&<p className="safety"><ShieldCheck/>{offline?'在本机打包':'私密投稿 · 无需登录'}</p>}
      </div>
    {!empty&&<section className="confirm">
      <fieldset disabled={locked} inert={locked}>
        <Location value={scene} change={patch=>update(t=>({...t,...patch}))}>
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
        </Location>
        <div className="agree">
          <label className="consent"><input id="attest" type="checkbox" checked={attest} onChange={e=>attestTo(e.target.checked)}/>
            <span>{permit==='publish'?'我允许公开引用这些照片':'我同意照片仅供内部参考'}</span>
          </label>
          <a href={offline?SITE+'/privacy':'/privacy'} target="_blank" rel="noreferrer">隐私与授权</a>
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
      {offline?<button type="button" className="button primary" onClick={save} disabled={!ready}>{busy||'生成投稿包'}</button>:
       <button type="button" className="button primary" onClick={sendBatch} disabled={!ready}>{sending?'正在提交':upload?'继续上传':'提交照片'}</button>}
    </div>}
    {empty&&<div className="draft-tools">
     {!offline&&<PublicLink/>}
     <input type="file" id="draft" ref={drafts} accept=".zip,application/zip" hidden onChange={e=>{const f=e.target.files?.[0];e.target.value='';if(f)void restore(f)}}/>
     {offline&&<button className="text" type="button" disabled={locked} onClick={()=>drafts.current?.click()}><FolderOpen/> 导入投稿包</button>}
    </div>}
    {!empty&&!sending&&!offline&&<div className="draft-tools">
     <button className="text" type="button" disabled={!ready} onClick={save}><Download/> 保存离线包</button>
    </div>}
    </>}
   </article>
   {backup&&empty&&<Dialog title="备用投稿" onClose={()=>showBackup(false)}>
     <div className="guide backup-options">
      <button className="button primary wide" type="button" disabled={locked} onClick={()=>{showBackup(false);drafts.current?.click()}}><FolderOpen/>导入投稿包</button>
      <a className="button outline wide" href={OFFLINE} target="_blank" rel="noopener noreferrer"><Download/>离线打包</a>
      <p>先保存 ZIP，回来导入再提交。</p>
     </div>
   </Dialog>}
   {archive&&<Dialog title="投稿包已生成" onClose={()=>{offer(null);tell('')}}><div className="guide packed">
     <PackageCheck/><h3>{pics.length} 张照片 · {bytes(archive.size)}</h3><p>尚未发送。稍后去原站导入提交。</p>
     <button type="button" className="button primary wide" onClick={()=>{downloadDraft(archive);tell('可在下载记录里找到投稿包。')}}><Download/>保存 ZIP</button>
     {canShare&&<button type="button" className="button outline wide" onClick={share}><Share2/>私下分享</button>}
     {saved&&<p role="status">{saved}</p>}
     <a href={SITE+'/'} target="_blank" rel="noreferrer">去在线投稿页</a>
   </div></Dialog>}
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
  <Footer inside offline={offline} backup={!offline&&empty?()=>showBackup(true):undefined}/>
 </div>
}
