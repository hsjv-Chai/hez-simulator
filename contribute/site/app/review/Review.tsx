'use client';

import {useEffect,useState} from 'react';
import {Camera,Check,Download,FileDown,Inbox,LockKeyhole,MapPin,RefreshCw,Users} from 'lucide-react';
import {api,Alert,Clipboard,Dialog,report} from '../Common';
import {GATE,SITE,bytes,formatted,readable,seconds,stages,STEPS,digest,type Stage,type Batch,type Team,type Reviewer} from '@/lib/intake';
import {CampusMap} from '../Geo';
import {describe,positionRecord} from '@/lib/location';
import {LocationEditor} from '../locator/Picker';

function url(id:string,i:number){return '/api/view?id='+id+'&slot='+i}
function positionOf(entry:Batch,i:number){
 return entry.manifest[i]?.location??entry.details;
}
function summary(entry:Batch){
 const sites=new Set(entry.manifest.map((_,i)=>{
  const a=positionOf(entry,i),t=a.target;
  return JSON.stringify([a.place,a.other,t?.area,t?.part,t?.x,t?.y,t?.z]);
 }));
 return sites.size>1?sites.size+' 处位置':describe(positionOf(entry,0));
}
async function downloadBatch(entry:Batch){
 const {zipSync,strToU8}=await import('fflate');
 const content:Record<string,Uint8Array>={};
 const data=entry.details;
 const placeLabel=summary(entry);
 const files=[];
 for(const [i,meta] of entry.manifest.entries()){
   const name=entry.id+'-'+(i+1)+'.jpg';
   const r=await fetch(url(entry.id,i),{cache:'no-store'});
   if(!r.ok)throw new Error('读取失败，可能已经撤回。');
   const buf=await r.arrayBuffer();
   if(buf.byteLength!==meta.bytes||await digest(buf)!==meta.sha)throw new Error('图片与原收件记录不一致，未打包。');
   content[name]=new Uint8Array(buf);files.push(name);
 }
 const rule=data.permit==='publish'?'可在两个项目中公开引用、裁切、遮挡或标注，版权归原权利人。':'仅供团队内部参考，请勿公开。';
 const locations=files.map((file,i)=>{
   const {place,other,target}=positionOf(entry,i);
   return {file,place,other,target,label:describe({place,other,target})};
 });
 content['intake.json']=strToU8(JSON.stringify({...entry,files,locations,placeLabel,rule,coordinates:{target:'One location per file, bj31, joint scene 31 in metres. X east, Y north, Z up. Null Z is a planar point. virtualEye is a model viewer origin only.',pin:'Legacy photographer only, campus.svg [0,1], origin top left, x east and y south.'}},null,2));
 content['README.txt']=strToU8([placeLabel,...locations.map(p=>p.file+'　'+(positionRecord(p)||p.label)),rule,'署名：'+(data.credit||'匿名'),'拍摄时间：'+(data.taken||'未知'),'镜头朝向：'+data.direction,'说明：'+data.note,
   '授权记录和文件摘要见 intake.json。未经另行核实，请勿转发、更改归属或公开。'].join('\r\n'));
 const zip=zipSync(content,{level:0});
 const blob=new Blob([zip as BlobPart],{type:'application/zip'});
 const a=document.createElement('a');
 a.href=URL.createObjectURL(blob);a.download='HZ2-'+entry.id+'.zip';
 document.body.appendChild(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(a.href),15000);
}

function Exit({url,reload}:{url:string;reload:()=>void}){
 const [error,set]=useState('');
 if(url)return <a href={url} target="_top" className="text">退出</a>;
 return <><button type="button" className="text" onClick={()=>api('logout',{}).then(reload).catch(e=>set(report(e)))}>退出</button><Alert text={error}/></>;
}
function Gate({info,login,logout,reload}:{info:Reviewer;login:string;logout:string;reload:()=>void}){
 const [problem,show]=useState('');
 const [wait,pending]=useState(false);
 const [code,type]=useState('');
 async function apply(){
   pending(true);
   try{await api('join',{});reload()}catch(e){show(report(e))}finally{pending(false)}
 }
 return <main className="sheet narrow">
  <LockKeyhole className="feature"/><h1>投稿收件箱</h1>
  {!login&&info.role==='signedout'?<>
   <form onSubmit={async e=>{
     e.preventDefault();if(wait)return;
     pending(true);show('');
     try{await api('login',{code});type('');reload()}catch(err){show(report(err))}finally{pending(false)}
   }}>
    <label>管理员登录码<input type="password" value={code} onChange={e=>type(e.target.value)}
      placeholder="输入一次性登录码" required maxLength={50} autoComplete="one-time-code" spellCheck={false}/></label>
    <button type="submit" className="button primary wide" disabled={wait||!code.trim()}>进入收件箱</button>
   </form>
   <button className="text" type="button" disabled={wait} onClick={apply}>协作者申请审核权限</button>
   <Alert text={problem}/>
  </>:info.role==='signedout'?<>
   <p>审核员请用 ChatGPT 登录。</p>
   <a href={login} target="_top" className="button primary wide">使用 ChatGPT 登录</a>
  </>:<>
   <p>申请审核权限，请将协作码私下交给项目所有者。</p>
   {info.code&&<div className="slip"><b>协作码 · 生成后 48 小时内有效</b><code>{formatted(info.code)}</code><Clipboard value={formatted(info.code)} label="复制协作码"/></div>}
   <div className="flex">
    <button type="button" className="button primary" onClick={apply} disabled={wait}>{info.code?'检查或更新协作码':'生成协作码'}</button>
    <button type="button" className="button outline" onClick={reload}>刷新权限</button>
    <Exit url={logout} reload={reload}/>
   </div><Alert text={problem}/>
  </>}
  <p className="small"><a href={login?'/':GATE}>去投稿</a>　<a href={login?'/progress':GATE+'?progress=1'}>查进度</a>
   {!login&&<>　<a href={SITE+'/review'} rel="noreferrer">旧收件箱</a></>}</p>
 </main>
}

function Members({close}:{close:()=>void}){
 const [team,set]=useState<Team[]>([]);
 const [code,input]=useState(''),[name,rename]=useState('');
 const [problem,show]=useState(''),[working,wait]=useState(false);
 const [remove,select]=useState<Team|null>(null);
 const [confirm,grant]=useState(false);
 const load=()=>api<Team[]>('team',{}).then(set).catch(e=>show(report(e)));
 useEffect(()=>{void load()},[]);
 async function save(revoke?:Team){
  wait(true);show('');
  try{
    if(revoke)await api('revoke',{code:revoke.code});
    else {await api('grant',{code,label:name});input('');rename('');grant(false)}
    select(null);await load();
  }catch(e){show(report(e))}
  finally{wait(false)}
 }
 return <Dialog title="管理审核员" onClose={close}><div className="guide roster">
  <p>请让协作者在自己的浏览器生成协作码，私下交给你。先核实对方身份。授权后，对方能查看、下载所有投稿并更新进度，不能增删审核员或删除投稿。</p>
  <label>审核员代称<input value={name} maxLength={22} placeholder="只供管理时辨认" onChange={e=>rename(e.target.value)}/></label>
  <label>对方的协作码<input value={code} maxLength={26} placeholder="12 位协作码" onChange={e=>input(e.target.value)}/></label>
  <label className="consent"><input type="checkbox" checked={confirm} onChange={e=>grant(e.target.checked)}/>已核实身份，同意此人查看当前及后续投稿</label>
  <button type="button" className="button primary" disabled={working||!code.trim()||!name.trim()||!confirm} onClick={()=>save()}>授权审核</button>
  <Alert text={problem}/>
  <h3>其他审核员 · {team.length} 人</h3>
  {team.map(a=><div className="member" key={a.code}><b>{a.label}</b>{remove===a?
   <div className="flex"><button type="button" className="text" onClick={()=>select(null)}>取消</button><button type="button" className="text destructive" disabled={working} onClick={()=>save(a)}>确认撤销</button></div>:
    <button type="button" className="text" onClick={()=>select(a)}>撤销权限</button>}</div>)}
 </div></Dialog>
}
function Record({entry:r,owner,change,onDelete}:{entry:Batch;owner:boolean;change:(r:Batch)=>void;onDelete:()=>void}){
 const [active,preview]=useState(-1);
 const [progress,step]=useState<Stage>(r.stage);
 // Refresh the select without remounting the private, no-store photo grid.
 useEffect(()=>step(r.stage),[r.stage,r.updated]);
 const [working,wait]=useState(false);
 const [problem,show]=useState(''),[confirm,confirmDrop]=useState(false);
 const [map,reveal]=useState(false);
 const [inspect,showLocation]=useState<number|null>(null);
 const pin=inspect===null?undefined:positionOf(r,inspect);
 const d=r.details;
 async function run(fn:()=>Promise<void>){
   wait(true);show('');
   try{await fn()}catch(e){show(report(e))}
   finally{wait(false)}
 }
 return <article className="record">
  <div className="record-head"><div><span className="small">{r.id} · {readable(r.created)}</span><h2>{summary(r)}</h2></div><b className={'badge '+d.permit}>{d.permit==='model'?'仅供参考':'可审核引用'}</b></div>
  <p>{d.taken||'时间未知'} · 镜头{d.direction==='不确定'?'方向未知':'朝'+d.direction} · {d.credit||'匿名'} · {r.count} 张</p>
  {d.note&&<p className="annot">{d.note}</p>}
  <div className="record-grid">{r.manifest.map((f,i)=><div key={f.sha}>
   <button type="button" onClick={()=>preview(i)}>
   <img src={url(r.id,i)} loading="lazy" alt={'查看第 '+(i+1)+' 张'}/><span>{f.w} × {f.h}{f.videoSec!==undefined?' · '+seconds(f.videoSec):''}</span>
   </button>
   {f.location&&<button type="button" className="text image-place" aria-label={'查看第 '+(i+1)+' 张位置'} onClick={()=>showLocation(i)}><MapPin/>{describe(f.location)}</button>}
  </div>)}</div>
  <div className="flex record-nav">
   {d.target&&!r.manifest[0]?.location&&<button type="button" className="text" onClick={()=>showLocation(0)}><MapPin/>查看照片位置</button>}
   {(!d.target||d.pin)&&<button type="button" className="text" onClick={()=>reveal(!map)}>{d.pin?<Camera/>:<MapPin/>}{map?'收起定位':d.pin?'查看旧机位':'查看原地标'}</button>}
   <button type="button" disabled={working} className="text" onClick={()=>run(()=>downloadBatch(r))}><FileDown/>下载整组及授权记录</button>
   {owner&&<button type="button" className="text destructive" disabled={working} onClick={()=>confirmDrop(true)}>移除</button>}
  </div>
  {map&&<CampusMap place={d.target?'':d.place} pin={d.pin}/>}
  {inspect!==null&&pin?.target&&<LocationEditor seed={{place:pin.place,other:pin.other,target:pin.target}} inspect
    photos={[{number:inspect+1,url:url(r.id,inspect)}]} close={()=>showLocation(null)}/>}
  <div className="record-status">
    <span>当前 · {STEPS[r.stage]}</span>
    <select aria-label="切换审核进度" value={progress} onChange={ev=>step(ev.target.value as Stage)}>{stages.map(s=><option value={s} key={s}>{STEPS[s]}</option>)}</select>
    <button type="button" className="button primary" disabled={progress===r.stage||working} onClick={()=>run(async()=>{
      change(await api<Batch>('advance',{id:r.id,stage:progress,updated:r.updated}));
    })}><Check/>保存进度</button>
  </div>
  <Alert text={problem}/>
  {active>=0&&<Dialog title={describe(positionOf(r,active))+' · '+(active+1)+' / '+r.count} onClose={()=>preview(-1)}>
    <div className="picture"><img src={url(r.id,active)} alt="投稿照片"/>
    {positionOf(r,active).target&&<button type="button" className="text" onClick={()=>showLocation(active)}><MapPin/>查看照片位置</button>}
    <div className="flex">
      <button className="text" disabled={active===0} onClick={()=>preview(active-1)}>前一张</button>
      <a className="text" target="_blank" rel="noreferrer" href={url(r.id,active)}>查看大图</a>
      <a className="text" href={url(r.id,active)+'&save=1'} download><Download/>{bytes(r.manifest[active].bytes)}</a>
      <button className="text" disabled={active===r.count-1} onClick={()=>preview(active+1)}>后一张</button>
    </div></div></Dialog>}
  {confirm&&<Dialog title="移除整组投稿？" onClose={()=>confirmDrop(false)}><div className="guide">
    <p>线上照片、回执和授权记录会一起删除。普通未采纳的稿件也可以只标为“未采用”。</p>
    <div className="flex"><button type="button" className="button outline" onClick={()=>confirmDrop(false)}>取消</button>
    <button type="button" className="button danger" disabled={working} onClick={()=>run(async()=>{
      confirmDrop(false);await api('erase',{id:r.id});onDelete()
    })}>确认删除</button></div>
  </div></Dialog>}
 </article>
}
type PageData={items:Batch[];next:number|string|null};
export default function Review({login,logout}:{login:string;logout:string}){
 const [info,who]=useState<Reviewer|null>(null);
 const [team,manage]=useState(false);
 const [data,set]=useState<PageData>({items:[],next:null});
 const [problem,show]=useState(''),[waiting,wait]=useState(false);
 const [filter,choose]=useState<Stage|''>('');
 const canReview=info?.role==='owner'||info?.role==='reviewer';
 async function load(stage:Stage|''='',before?:number|string){
   wait(true);show('');
   try{
    const next=await api<PageData>('list',{stage:stage||undefined,before});
    set(prior=>before?{items:[...prior.items,...next.items],next:next.next}:next);
    choose(stage);
   }catch(e){show(report(e))}
   finally{wait(false)}
 }
 function reload(){
   show('');who(null);set({items:[],next:null});
   api<Reviewer>('me').then(r=>{
     who(r);
     if(r.role==='owner'||r.role==='reviewer')void load();
   }).catch(e=>show(report(e)))
 }
 useEffect(()=>{
   reload();
   function back(e:PageTransitionEvent){if(e.persisted)reload()}
   window.addEventListener('pageshow',back);
   return ()=>window.removeEventListener('pageshow',back);
 },[]);
 if(!info)return <main className="sheet narrow">{problem?<><Alert text={problem}/><button className="text" onClick={reload}>重试</button></>:<p role="status">正在核对权限…</p>}</main>;
 if(!canReview)return <Gate info={info} login={login} logout={logout} reload={reload}/>;
 return <main className="width review">
   <div className="sectionTitle">
     <h1>收件审核</h1>
     <div className="flex">
       {!login&&<a className="text" href={SITE+'/review'} rel="noreferrer">旧收件箱</a>}
       {info.role==='owner'&&<button type="button" className="text" onClick={()=>manage(true)}><Users/>管理审核员</button>}
       <Exit url={logout} reload={reload}/>
     </div>
   </div>
   <p className="muted">这里的图片默认不公开。更新进度只改变回执，不会发布图片。可公开引用的照片仍须先人工检查。</p>
   <div className="filter-bar">
    <select aria-label="按进度筛选" disabled={waiting} value={filter} onChange={ev=>load(ev.target.value as Stage|'')}>
     <option value="">全部进度</option>{stages.map(s=><option key={s} value={s}>{STEPS[s]}</option>)}
    </select>
    <button type="button" className="button outline" onClick={()=>load(filter)} disabled={waiting}><RefreshCw/>刷新</button>
   </div>
   <Alert text={problem}/>
   {data.items.map(r=><Record key={r.id} entry={r} owner={info.role==='owner'}
    change={n=>set(o=>({...o,items:o.items.flatMap(p=>p.id!==r.id?[p]:!filter||n.stage===filter?[n]:[])}))}
    onDelete={()=>set(o=>({...o,items:o.items.filter(p=>p.id!==r.id)}))}/>)}
   {waiting?<p role="status">正在读取…</p>:data.next!==null?<button type="button" className="button outline" onClick={()=>load(filter,data.next!)}>加载更早投稿</button>:
    data.items.length===0&&!problem?<div className="empty"><Inbox/>暂无符合条件的投稿</div>:null}
   {team&&<Members close={()=>manage(false)}/>}
 </main>
}
