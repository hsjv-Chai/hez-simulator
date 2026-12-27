'use client';

import { useEffect,useRef,useState,type ChangeEvent } from 'react';
import { Camera, Check, ImagePlus, MapPin, Plus, ShieldCheck, TriangleAlert, Video, X, FolderOpen,Share2,Download,PackageCheck,WifiOff } from 'lucide-react';
import { LIMIT, POLICY, SITE, bytes, digest, formatted, seconds, validTaken, type Progress, type PhotoMeta, type Details } from '@/lib/intake';
import { api, Alert, Clipboard, Dialog, Receipt, report, send } from './Common';
import { Location, label, places, type SceneFields } from './Geo';
import { preparePhoto,type PreparedPhoto } from './media';
import MaskEditor from './MaskEditor';
import VideoFrames from './VideoFrames';
import {Art,StudioNav,GalleryNotes,type Mode} from './Art';
import {makeDraft,downloadDraft,readDraft} from './draft';

const accept='image/jpeg,image/png,image/webp,image/heic,image/heif,.heic,.heif';
type Pic=PreparedPhoto & {url:string;sha:string;videoSec?:number;covered?:boolean};
type Session={receipt:string;id:string;sent:number};
const headings=['选照片','标地点','确认'];
const initial:SceneFields={place:'',other:'',pin:null,taken:'',direction:'不确定',note:''};
export default function Intake({offline=false}:{offline?:boolean}) {
 const [mode,setMode]=useState<Mode>('auto');
 const [archive,offer]=useState<File|null>(null);
 const [canShare,shareEnabled]=useState(false);
 useEffect(()=>{try{
   const choice=localStorage.getItem('hz.look');if(choice==='paper'||choice==='dusk')setMode(choice);
 }catch{}},[]);
 function chooseMode(next:Mode){
   setMode(next);try{localStorage.setItem('hz.look',next)}catch{}
 }
 const [pics,setPics]=useState<Pic[]>([]);
 const [step,setStep]=useState(0);
 const [busy,work]=useState('');
 const [errors,error]=useState('');
 const [saved,tell]=useState('');
 const drafts=useRef<HTMLInputElement>(null);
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
 const grid=useRef<HTMLDivElement>(null),card=useRef<HTMLElement>(null),problem=useRef<HTMLDivElement>(null);
 const temp=useRef(new Set<string>()),list=useRef<Pic[]>([]),inFlight=useRef(false),reading=useRef(false),controller=useRef<AbortController|null>(null);
 const locked=!!busy||!!upload||sending;
 const dated=[...new Set(pics.map(x=>x.shotDate||'').filter(x=>x&&validTaken(x)))];
 const hint=dated.length===1?'照片记录的日期为 '+dated[0]+'，请核对后再提交。':dated.length>1?'日期不同的照片请分组提交。':'';
 useEffect(()=>{
   const urls=temp.current;
   const p=new URLSearchParams(location.search).get('place');
   if(places.find(k=>k.id===p))update(t=>({...t,place:p!}));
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
 function advance(s:number){
   setStep(s);error('');
   requestAnimationFrame(()=>{window.scrollTo({top:0});card.current?.focus({preventScroll:true})});
 }
 function updatePics(items:Pic[]){
   const old=list.current,keep=new Set(items.map(x=>x.url));
   old.forEach(x=>{if(!keep.has(x.url)){URL.revokeObjectURL(x.url);temp.current.delete(x.url)}});
   list.current=items;setPics(items);attestTo(false);tell("");
   const shot=items.find(x=>x.shotDate && validTaken(x.shotDate))?.shotDate||'';
   if(!old.length&&shot)update(t=>({...t,taken:t.taken||shot}));
   if(old.length&&old.every(a=>!keep.has(a.url))&&!items.length)update(t=>({...t,taken:''}));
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
   if(!attest||!pics.length||busy||sending)return;
   work('正在打包');error('');
   try{
     const {manifest,details}=compile();
     const file=await makeDraft(pics,details,manifest,label(scene.place,scene.other));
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
     const {place,other,pin,direction,taken,note}=d;
     updatePics(media.map(pic=>{
       const url=URL.createObjectURL(pic.blob);temp.current.add(url);return {...pic,url};
     }));
     update({place,other,pin,direction,taken,note});permission(d.permit);setCredit(d.credit);attestTo(false);
   }catch(e){error(report(e))}
   finally{work('');reading.current=false}
 }
 async function sendBatch(){
   if(offline||!attest||inFlight.current||!pics.length||busy)return;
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
 function next(){
   if(!step&&!pics.length){error('请先选一张可以用于建模的照片。');return}
   if(step===1){
     if(!scene.place||(scene.place==='other'&&!scene.other.trim())){error('请先标明照片里的地点。');return}
     if(!validTaken(scene.taken)){error('请核对拍摄日期。');return}
   }
   if(step<2)advance(step+1);
 }
 const total=pics.reduce((n,p)=>n+p.blob.size,0);
 const canAdd=pics.length<LIMIT&&!busy;
 const empty=step===0&&!pics.length&&!complete;
 const tone=mode==='paper'?'sheetlight':step===1&&mode==='auto'?'spectral':'evenfall';
 return <div className={'studio '+tone+(empty?' empty-home':'')+(complete?' delivered':'')+' stage-'+step+(offline?' offline':'')}>
  <StudioNav mode={mode} change={chooseMode} offline={offline} locked={locked||!!complete} choose={p=>{
    update(t=>({...t,place:p,other:''}));attestTo(false);if(step===2)advance(1);
  }}/>
  <main className="exhibit">
   <Art step={step} mode={mode} place={scene.place} done={!!complete} empty={empty}/>
   <article className="sheet submit-box" tabIndex={-1} ref={card}>
    {offline&&<div className="offlineFlag"><WifiOff/>离线打包 <span>仅存本机</span></div>}
    {complete&&upload?<Receipt receipt={upload.receipt} entry={complete}/>:<>
    {empty?<div className="pickTitle"><h2>{offline?'照片打包':'校园照片投稿'}</h2></div>:<ol className="journey" aria-label="投稿步骤">
      {headings.map((h,i)=><li key={h} className={i===step?'now':i<step?'finished':''} aria-current={i===step?'step':undefined}>
        <button type="button" disabled={i>=step||locked} onClick={()=>advance(i)}>{i<step?<Check/>:<i/>}{i===2?(offline?'打包':'确认'):h}</button>
      </li>)}
    </ol>}
    {step===0&&<>
      <div className="picker">
       <input type="file" id="photos" hidden aria-label="照片文件" accept={accept} multiple ref={files} onChange={selectFiles}/>
       <input type="file" id="camera" hidden aria-label="用相机拍照" accept="image/*" capture="environment" ref={camera} onChange={selectFiles}/>
       <input type="file" id="film" hidden aria-label="从本机视频选帧" accept="video/mp4,video/quicktime,video/webm,video/x-m4v,.mp4,.mov,.m4v,.webm" ref={clip} onChange={e=>{
         const f=e.target.files?.[0];e.target.value='';if(f)openVideo(f);
       }}/>
       {pics.length===0?
        <button type="button" disabled={!canAdd} onDragOver={e=>{e.preventDefault();dragging(true)}} onDragLeave={()=>dragging(false)}
          onDrop={e=>{e.preventDefault();dragging(false);void load(Array.from(e.dataTransfer.files))}}
          className={'drop'+(drag?' dragging':'')} onClick={()=>files.current?.click()}>
          <ImagePlus/><b>{busy||(drag?'松开以添加':'选择照片')}</b>
        </button>:<>
        <div className="sectionTitle gallery-title"><h3>已选 {pics.length} / 9 张</h3><span>{busy||bytes(total)}</span></div>
        <div ref={grid} className="gallery">{pics.map((p,i)=><div key={p.url} className="photo">
          <button type="button" className="image" disabled={!!busy} onClick={()=>edit(p)} aria-label={'查看或遮挡第 '+(i+1)+' 张'}>
           <img src={p.url} alt={'第 '+(i+1)+' 张'}/><span>{p.covered?'已遮挡':p.videoSec!==undefined?seconds(p.videoSec):'查看 / 遮挡'}</span>
          </button>
          <button type="button" className="remove" aria-label={'移除第 '+(i+1)+' 张'} disabled={!!busy} onClick={()=>{updatePics(pics.filter(t=>t!==p));error('')}}><X/></button>
         </div>)}
         {canAdd&&<button type="button" className="more" onClick={()=>files.current?.click()}><Plus/>添加照片</button>}
        </div>
        <p className="small">点照片遮挡人脸、姓名、车牌。</p>
        </>}
       {pics.length<LIMIT&&<div className="alternates">
         <button type="button" disabled={!canAdd} className="button outline" onClick={()=>camera.current?.click()}><Camera/>拍照</button>
         <button type="button" disabled={!canAdd} className="button outline" onClick={()=>clip.current?.click()}><Video/>视频选帧</button>
       </div>}
       {!!scene.place&&<p className="prefill"><MapPin/>{label(scene.place,scene.other)}<button type="button" className="text" onClick={()=>update(t=>({...t,place:'',other:''}))}>清除预选</button></p>}
       {dated.length>1&&<div className="notice warn"><TriangleAlert/>这些照片记录了不同日期，请按时间分组。</div>}
       {empty&&<p className="safety"><ShieldCheck/>{offline?'本机处理':'免登录'} · 默认仅供建模 · 每组最多 9 张</p>}
      </div>
    </>}
    {step===1&&<Location value={scene} change={p=>update(t=>({...t,...p}))} dateSource={hint}/>}
    {step===2&&<section className="confirm">
      <div className="preview-row">{pics.map((x,i)=><button type="button" key={x.url} title="检查或遮挡" disabled={locked} onClick={()=>edit(x)}>
      <img src={x.url} alt={'已选照片 '+(i+1)}/></button>)}</div>
      <div className="summary">
       <h3>{label(scene.place,scene.other)}</h3>
       <p>{pics.length} 张 · {bytes(total)} · {scene.taken||'拍摄时间未定'} · {scene.direction==='不确定'?'朝向未定':'朝'+scene.direction}{scene.pin?' · 已标机位':''}</p>
       {scene.note&&<p>{scene.note}</p>}
      </div>
      <fieldset disabled={locked}>
       <legend className="field-label">照片用途</legend>
       <label className="option">
        <input type="radio" name="permit" value="model" checked={permit==='model'} onChange={()=>{permission('model');attestTo(false)}}/>
        <span><b>仅供建模参考</b><small>照片不公开，建模结果可开源。</small></span>
       </label>
       <label className="option"><input type="radio" name="permit" value="publish" checked={permit==='publish'} onChange={()=>{permission('publish');attestTo(false)}}/>
        <span><b>也允许项目公开引用</b><small>审核后可在两项目的仓库、网站和说明中裁切或标注展示。</small></span>
       </label>
       <label className="field-label" htmlFor="credit">署名<span>选填，留空即匿名</span></label>
       <input type="text" autoComplete="off" id="credit" placeholder="昵称，不填真名或电话" maxLength={22} value={credit} onChange={e=>setCredit(e.target.value)}/>
       <label className="consent"><input type="checkbox" checked={attest} onChange={e=>attestTo(e.target.checked)}/>
        <span>我有权分享这些照片，已检查并遮住个人信息，同意按以上选择处理这组投稿。<a href={offline?SITE+'/privacy':'/privacy'} target="_blank" rel="noreferrer">隐私与授权</a></span>
       </label>
      </fieldset>
      {sending&&<div className="transfer" role="status"><progress max="100" value={percent}/><span>{percent>=98?'正在核验收件':upload?'上传中 '+percent+'%':'正在建立投稿'}</span>
       <button type="button" className="text" onClick={()=>controller.current?.abort()}>暂停</button></div>}
      {upload&&!sending&&!complete&&<div className="slip"><b>尚未确认收件</b><p>请保留此页继续上传。刷新会丢失本机选图，你仍可凭下方回执码查询或撤回。</p>
       <code>{formatted(upload.receipt)}</code><Clipboard value={formatted(upload.receipt)}/></div>}
    </section>}
    <div ref={problem}><Alert text={errors}/></div>
    {!empty&&<div className="actions">
      {step>0&&(!upload?<button type="button" className="button outline" disabled={locked} onClick={()=>advance(step-1)}>上一步</button>:
       !sending&&<button type="button" className="button outline" onClick={()=>requestCancel(true)}>放弃本次上传</button>)}
      {step<2?<button type="button" disabled={!!busy||(!step&&!pics.length)} className="button primary" onClick={next}>{step?'下一步，确认':'下一步，标地点'}</button>:
       offline?<button type="button" className="button primary" onClick={save} disabled={!attest||!!busy}>{busy||'生成投稿包'}</button>:
       <button type="button" className="button primary" onClick={sendBatch} disabled={!attest||sending||!!busy}>{sending?'正在提交':upload?'继续上传':'提交 '+pics.length+' 张照片'}</button>}
    </div>}
    {empty&&<div className="draft-tools">
     <input type="file" id="draft" ref={drafts} accept=".zip,application/zip" hidden onChange={e=>{const f=e.target.files?.[0];e.target.value='';if(f)void restore(f)}}/>
     <button className="text" type="button" disabled={locked} onClick={()=>drafts.current?.click()}><FolderOpen/> 导入投稿包</button>
    </div>}
    {step===2&&!sending&&!offline&&<div className="draft-tools">
     <button className="text" type="button" disabled={!attest||!!busy} onClick={save}><Download/> {busy||'保存离线包'}</button>
    </div>}
    </>}
   </article>
   {archive&&<Dialog title="投稿包已生成" onClose={()=>{offer(null);tell('')}}><div className="guide packed">
     <PackageCheck/><h3>{pics.length} 张照片 · {bytes(archive.size)}</h3><p>尚未发送。请在原站导入 ZIP 后提交，或私下交给建模同学。</p>
     <button type="button" className="button primary wide" onClick={()=>{downloadDraft(archive);tell('请检查下载记录。ZIP 含照片和机位，请妥善保管。')}}><Download/>保存 ZIP</button>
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
  <GalleryNotes offline={offline}/>
 </div>
}
