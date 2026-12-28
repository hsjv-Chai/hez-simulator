'use client';

import {useEffect,useLayoutEffect,useRef,useState} from 'react';
import {ChevronRight,Expand,LocateFixed,MapPin,Minus,Plus,RotateCcw,X} from 'lucide-react';
import {asset} from '@/lib/asset';
import {Dialog} from '../Common';
import {coverage,describe,displayRoom,inRoom,label,planMark,planXY,positionRecord,roomById,validLocation,worldXY,writtenMark,
  type Marked,type Placement,type Room} from '@/lib/location';
import {loadGeometry,openStands} from './mesh';
import {attachModel,attachPlan,pinTurn,type Handle} from './stage';

const overview='/picker/overview.svg';
const ground='/picker/ground.svg';
const cutPlace=(p?:Marked)=>p?.target.part==='看台后南北通道';
type WorldProps={
  flat:boolean;room?:Room;cut:boolean;chosen?:Marked;inspect:boolean;
  select:(p:Marked)=>void;failed:()=>void;
};
function World(props:WorldProps){
 const {flat,room,cut,chosen,inspect}=props;
 const canvas=useRef<HTMLCanvasElement>(null),plan=useRef<HTMLDivElement>(null),img=useRef<HTMLImageElement>(null);
 const pin=useRef<HTMLSpanElement>(null),arrow=useRef<SVGSVGElement>(null);
 const pad=useRef<HTMLDivElement>(null);
 const handle=useRef<Handle|undefined>(undefined);
 const [software,setSoftware]=useState(false);
 const [busy,loading]=useState(!flat);
 const [miss,showMiss]=useState(false);
 const latest=useRef(props);
 useLayoutEffect(()=>{latest.current=props},[props]);
 useLayoutEffect(()=>{handle.current?.mark(chosen)},[chosen]);
 useEffect(()=>{
   let gone=false,timer=0;
   const choose=(point:Marked)=>{
     showMiss(false);
     if(!latest.current.inspect)latest.current.select(point);
   };
   const missed=()=>{
     if(latest.current.inspect)return;
     showMiss(true);window.clearTimeout(timer);
     timer=window.setTimeout(()=>showMiss(false),2200);
   };
   const el=canvas.current;
   const lost=(event:Event)=>{
     event.preventDefault();
     if(!gone)setSoftware(true);
   };
   if(flat){
     handle.current=attachPlan(plan.current!,img.current!,pin.current!,latest.current.chosen,choose);
     plan.current?.focus({preventScroll:true});
   }else if(el){
     loading(true);el.addEventListener('webglcontextlost',lost);
     loadGeometry(room?.file||coverage.exterior).then(data=>{
       if(gone)return;
       try{
         const model=cut&&!room?openStands(data):data;
         handle.current=attachModel(el,pin.current!,arrow.current!,pad.current!,model,room,latest.current.chosen,choose,software,missed);
         loading(false);el.focus({preventScroll:true});
       }catch{
         if(!software)setSoftware(true);
         else latest.current.failed();
       }
     }).catch(()=>{if(!gone)latest.current.failed()});
   }
   return ()=>{
     gone=true;window.clearTimeout(timer);
     el?.removeEventListener('webglcontextlost',lost);
     handle.current?.close();handle.current=undefined;
   };
 },[flat,room,cut,software]);
 return <div className={'pick-world'+(flat?' flat':'')+(inspect?' inspect':'')}>
   {flat?<div className="flat-map" ref={plan} tabIndex={0} role="application" aria-label="校园俯视图，滚轮缩放，拖动平移，按回车选择中心">
     <div className="plan-layer">
       <img ref={img} src={asset(ground)} draggable={false} alt="滨江校区俯视图，北向上"
         onError={e=>{const el=e.currentTarget;if(!el.dataset.backup){el.dataset.backup='true';el.src=asset(overview)}}}/>
       {coverage.labels.map(({place,text,x,y})=>{
         const {u,v}=planXY(x,y);
         return <span key={place} style={{left:(100*u)+'%',top:(100*v)+'%',writingMode:/^(stand|canopy|pool)$/.test(place)?'vertical-rl':'horizontal-tb'}}>{text}</span>
       })}
     </div>
     <span className="plan-north" aria-hidden="true">北</span>
   </div>:<canvas key={String(software)} ref={canvas} className="campus-model" role="application" tabIndex={0}
      aria-label="校园三维模型。拖动转头，摇杆或 WASD 移动，方向键转向，回车选择中心"/>}
   {!flat&&<div className="loc-joystick" ref={pad} role="group" aria-label="拖动摇杆移动，松手停下" hidden={busy}>
     <svg viewBox="0 0 100 100" aria-hidden="true"><path d="m45 12 5-5 5 5M45 88l5 5 5-5M12 45l-5 5 5 5M88 45l5 5-5 5"/></svg>
     <b aria-hidden="true"/>
   </div>}
   <span ref={pin} className="pin-target" aria-label={chosen?describe(chosen):undefined} hidden><i/></span>
   {!inspect&&<span className="key-aim" aria-hidden="true"/>}
   {busy&&<div className="loc-loading" role="status"><i/>正在载入{room?'室内':'校园'}</div>}
   {miss&&<div className="loc-message" role="status">请点在{room?'室内地面或物件':'地面或建筑'}上</div>}
   {!flat&&<button type="button" className="north tool" title="朝北" aria-label="朝北" onClick={()=>handle.current?.command('north')}>
     <svg ref={arrow} viewBox="0 0 30 30" width="28" height="28" aria-hidden="true">
       <path fill="#da6047" d="M15 1L21 16 15 13 9 16Z"/>
       <path fill="#617691" d="M9 16L15 13 21 16 15 28Z"/>
     </svg>
   </button>}
   <div className="loc-zoom">
     <button type="button" className="tool" aria-label="放大" title="放大" onClick={()=>handle.current?.command('in')}><Plus/></button>
     <button type="button" className="tool" aria-label="缩小" title="缩小" onClick={()=>handle.current?.command('out')}><Minus/></button>
     <button type="button" className="tool" aria-label={flat?'查看全校':'回到标记'} title={flat?'查看全校':'回到标记'} onClick={()=>handle.current?.command('home')}>{flat?<RotateCcw/>:<LocateFixed/>}</button>
   </div>
 </div>
}
type Reference={number:number;url:string};
type EditorProps={seed?:Marked;startFlat?:boolean;inspect?:boolean;photos?:Reference[];save?:(p:Marked)=>void;close:()=>void};
export function LocationEditor({seed,startFlat=false,inspect=false,photos,save,close}:EditorProps){
 const [reference,viewPhoto]=useState<number|null>(null);
 const dialog=useRef<HTMLDialogElement>(null);
 const input=useRef<HTMLInputElement>(null);
 const [mark,set]=useState<Marked|undefined>(seed);
 const [flat,setFlat]=useState(startFlat||!seed||(inspect&&seed.target.kind==='manual'));
 const firstTap=useRef(!inspect&&(startFlat||!seed));
 const [roomId,level]=useState(seed?.target.area);
 const [cut,slice]=useState(cutPlace(seed));
 const [fallback,error]=useState(false);
 const [writing,write]=useState(false);
 const [text,note]=useState(seed?.other||'');
 const room=roomById(roomId);
 const file=room?.file||coverage.exterior;
 const [readyFile,ready]=useState('');
 // A weak connection must not hold the selected point behind a 3D loading screen.
 const waiting=!flat&&readyFile!==file.url&&asset(file.url).startsWith('./picker/');
 useEffect(()=>{
   if(!waiting)return;
   let active=true;
   loadGeometry(file).then(()=>{if(active)ready(file.url)},()=>{if(active)failed()});
   return ()=>{active=false};
 },[waiting,file]);
 const place=mark?.place;
 const spaces=coverage.rooms.filter(r=>r.place===place);
 const manual=writing||(!room&&mark?.target.kind==='manual');
 const pending=!!room&&room.id!==mark?.target.area&&!flat&&!manual;
 const candidate=mark&&manual?writtenMark(mark,text.trim()):mark;
 const canSave=!!candidate&&validLocation(candidate)&&!pending;
 const stand=!room&&(cut||place==='stand'||place==='canopy');
 const active=flat?mark:room&&room.id!==mark?.target.area?undefined:mark;
 useEffect(()=>{
   const el=dialog.current!;el.showModal();
   return ()=>el.close();
 },[]);
 function select(p:Marked){
   if(inspect)return;
   // A fresh surface tap always takes precedence over a provisional note.
   // Retain the text in this dialog in case the contributor switches back.
   if(p.place!==place)note('');
   write(false);
   if(flat||waiting){
     if(waiting)setFlat(true);
     level(undefined);slice(cutPlace(p));
     if(!waiting&&!fallback&&firstTap.current)setFlat(false);
     firstTap.current=false;
   }
   if(!flat&&!room&&cutPlace(p))slice(true);
   set(p);
 }
 function space(r?:Room){
   write(false);level(r?.id);setFlat(false);error(false);
   if(!r&&mark?.target.area&&!inspect){
     const {x,y}=mark.target;
     const base=planMark(x,y);
     set({...base,place:mark.place,target:{...base.target,kind:'map'}});
   }
 }
 function toManual(){
   if(!mark)return;
   if(waiting)setFlat(true);
   if(room&&pending)note(displayRoom(room));
   write(true);
   requestAnimationFrame(()=>input.current?.focus());
 }
 function failed(){
   // Keep a deliberately chosen floor as an editable description if its mesh fails.
   if(room&&pending&&!inspect){
     write(true);note(displayRoom(room));
   }
   error(true);setFlat(true);
 }
 const kind=room?displayRoom(room):'室外';
 const across=mark&&room&&!inRoom(room,mark.target.x,mark.target.y);
 return <dialog className="loc-dialog" ref={dialog} aria-label={inspect?'查看照片位置':'选择照片里的位置'}
   onCancel={e=>{if(e.target===e.currentTarget){e.preventDefault();close()}}}>
   <div className="loc-shell">
    <header className="loc-header">
     {photos?.length?<button type="button" className="loc-reference" onClick={()=>viewPhoto(0)} aria-label="对照照片">
       <img src={photos[0].url} alt=""/><span>{photos.length>1?photos.length+' 张':'第 '+photos[0].number+' 张'}</span>
     </button>:<h2>{inspect?'照片位置':'选择位置'}</h2>}
     <div className="loc-switch">
       <button type="button" aria-pressed={flat} onClick={()=>setFlat(true)}>俯视图</button>
       <button type="button" aria-pressed={!flat} disabled={!mark} onClick={()=>{firstTap.current=false;error(false);setFlat(false)}}>三维</button>
     </div>
     <button type="button" className="icon" aria-label="关闭选点" onClick={close}><X/></button>
    </header>
    <div className="loc-stage">
      <World key={(flat||waiting?'plan':room?.id||'campus')+String(cut)} inspect={inspect} flat={flat||waiting} room={room} cut={cut} chosen={waiting?mark:active} select={select} failed={failed}/>
      {waiting&&<div className="loc-message" role="status">{room?'正在载入室内':'三维载入中，可直接确认位置'}</div>}
      {stand&&!flat&&!waiting&&<button type="button" className="roof-control" aria-pressed={cut} onClick={()=>slice(!cut)}>{cut?'恢复全貌':'剖开看台'}</button>}
    </div>
    <div className="loc-panel">
      {fallback?<div className="loc-warning" role="status">{room&&manual?'室内模型暂时无法载入，可补充位置后确认。':'模型暂时无法载入，可直接在俯视图选点。'}</div>:
       <div className="loc-help">
         <span className="loc-keys">{!flat&&!waiting&&!inspect&&!pending&&!manual&&'点选细节 · '}{flat||waiting?'拖动平移 · 滚轮缩放':'WASD 移动 · 拖动转头 · 滚轮缩放'}</span>
         <span className="loc-touch">{flat||waiting?'双指缩放 · 拖动平移':'摇杆移动 · 拖动转头 · 双指缩放'}</span>
       </div>}
      {!flat&&!!spaces.length&&!inspect&&!writing&&<div className="loc-levels" role="group" aria-label="室外与室内空间">
        <button type="button" aria-pressed={!room} onClick={()=>space()}>室外</button>
        {spaces.map(r=><button key={r.id} type="button" aria-pressed={room?.id===r.id} onClick={()=>space(r)}>{displayRoom(r)}</button>)}
      </div>}
      <div className="loc-label">
        <span><MapPin/>{pending?label(place!)+' · '+kind:!candidate?'点一下照片里的位置':manual&&!inspect?
         (candidate.place==='other'?'补充位置':label(candidate.place)+' · 补充位置'):describe(candidate)}</span>
        {!inspect&&mark&&(!manual?<button type="button" className="text" onClick={toManual}>手填位置</button>:
         mark.target.kind!=='manual'&&<button type="button" className="text" onClick={()=>write(false)}>取消手填</button>)}
      </div>
      {pending&&!waiting&&<p className="loc-instruction">{across?'已切到这个空间，请点选照片里的位置。':'点一下室内的具体位置。'}</p>}
      {inspect&&candidate?<p className="loc-readout">{positionRecord(candidate).split('　').slice(1).join('　')}</p>:null}
      {!inspect&&manual&&<div className="loc-writing">
        <label htmlFor="other-place">请补充具体位置，谢谢你帮我们补全地图。</label>
        <input id="other-place" type="text" maxLength={50} ref={input} autoComplete="off" value={text}
          placeholder="如 仲云楼三楼东侧走廊" onChange={e=>note(e.target.value)}
          onKeyDown={e=>{if(e.key==='Enter'&&!e.nativeEvent.isComposing&&canSave&&candidate){e.preventDefault();save?.(candidate)}}}/>
      </div>}
      {inspect?<button type="button" className="button outline wide" onClick={close}>关闭</button>:
       <button className="button primary wide choose-target" type="button" disabled={!canSave}
         onClick={()=>{if(candidate&&canSave)save?.(candidate)}}>{photos&&photos.length>1?'为 '+photos.length+' 张确认位置':'确认位置'}</button>}
    </div>
   </div>
   {reference!==null&&photos?.[reference]&&<Dialog title={'第 '+photos[reference].number+' 张照片'} onClose={()=>viewPhoto(null)}>
    <div className="loc-lightbox">
     <img src={photos[reference].url} alt="对照照片"/>
     <div>
      {photos.length>1&&<button type="button" className="text" disabled={!reference} onClick={()=>viewPhoto(reference-1)}>上一张</button>}
      <button type="button" className="button outline" onClick={()=>viewPhoto(null)}>返回选点</button>
      {photos.length>1&&<button type="button" className="text" disabled={reference===photos.length-1} onClick={()=>viewPhoto(reference+1)}>下一张</button>}
     </div>
    </div>
   </Dialog>}
 </dialog>
}

export function TargetMap({value,choose,photos}:{value:Placement;choose:(p:Marked)=>void;photos?:Reference[]}){
 const [dialog,open]=useState<{seed?:Marked;flat?:boolean}|null>(null);
 const selected=value.target?{...value,target:value.target}:undefined;
 const marker=selected&&planXY(selected.target.x,selected.target.y);
 return <section className="subject-pick">
   <div className="place-heading">
     <h2 className="field-label" id="subject-title">{photos?.length?(photos.length===1?'第 '+photos[0].number+' 张的位置':'选中 '+photos.length+' 张的位置'):'照片里的位置'}</h2>
     <button type="button" className="text" onClick={()=>open({seed:selected,flat:true})}><Expand/>放大地图</button>
   </div>
   <button type="button" className="subject-map" aria-label="在校园俯视图上选择照片里的位置"
     onClick={e=>{
       if(!e.detail){open({seed:selected,flat:true});return}
       const box=e.currentTarget.getBoundingClientRect();
       const {x,y}=worldXY((e.clientX-box.left)/box.width,(e.clientY-box.top)/box.height);
       open({seed:planMark(x,y)});
     }}>
     <img alt="杭州二中滨江校区，北向上方" draggable={false} src={asset(overview)} width="1080" height="600"/>
     {marker&&<span className="pin-target small-pin" style={{left:marker.u*100+'%',top:marker.v*100+'%',transform:'scale(.78) rotate('+pinTurn(marker.u,marker.v)+'deg)'}}><i/></span>}
   </button>
   {value.place?<button type="button" className="picked-info" onClick={()=>open({seed:selected})}>
     <MapPin/><span>{describe(value)}</span><ChevronRight/>
   </button>:<p className="pick-hint">点地图，标出照片里的位置。</p>}
   {dialog&&<LocationEditor seed={dialog.seed} photos={photos} startFlat={dialog.flat} close={()=>open(null)}
       save={p=>{choose(p);open(null)}}/>}
 </section>
}
