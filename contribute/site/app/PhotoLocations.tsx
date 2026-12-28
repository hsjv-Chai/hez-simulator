'use client';

import {useEffect,useRef,useState} from 'react';
import {Check,Eye,MapPin,Plus,Trash2} from 'lucide-react';
import {describe,label,type Marked} from '@/lib/location';
import {seconds} from '@/lib/intake';
import {TargetMap} from './locator/Picker';
import {MapCredit} from './Geo';

export type Subject={id:number;url:string;location?:Marked;covered?:boolean;videoSec?:number};
type Props<T extends Subject>={
  pics:T[];busy:string;canAdd:boolean;locked:boolean;
  add:()=>void;edit:(p:T)=>void;remove:(p:T)=>void;
  locate:(ids:number[],mark:Marked)=>void;
};
function badge(p:Subject){
 if(!p.location)return '待标记';
 return label(p.location.place,p.location.other);
}

export default function PhotoLocations<T extends Subject>({pics,busy,canAdd,locked,add,edit,remove,locate}:Props<T>){
 const [focus,focusOn]=useState<number>();
 const [selection,select]=useState<number[]|null>(null);
 const rail=useRef<HTMLDivElement>(null);
 const previousCount=useRef(pics.length);
 const active=pics.find(p=>p.id===focus)||pics.find(p=>!p.location)||pics[0];
 const index=pics.indexOf(active);
 const multiple=selection!==null;
 const group=multiple?pics.filter(p=>selection.includes(p.id)):[active];
 const howMany=group.length;
 const selected=group.map(p=>p.id);
 const photos=group.map(p=>({number:pics.indexOf(p)+1,url:p.url}));
 const first=group[0]?.location;
 const common=first&&group.every(p=>p.location===first)?first:undefined;
 const count=pics.filter(p=>p.location).length;
 const previous=pics[index-1]?.location;

 // Keep the active thumbnail visible, without scrolling the whole page.
 useEffect(()=>{
   const strip=rail.current;
   const tile=strip?.querySelector<HTMLElement>('[data-current=true]');
   if(!strip||!tile||multiple)return;
   const start=tile.offsetLeft-3,end=tile.offsetLeft+tile.offsetWidth+3;
   if(start<strip.scrollLeft)strip.scrollLeft=start;
   else if(end>strip.scrollLeft+strip.clientWidth)strip.scrollLeft=end-strip.clientWidth;
 },[active.id,multiple,index]);
 useEffect(()=>{
   if(pics.length>previousCount.current){
     select(null);
     if(active.location)focusOn(pics.find(p=>!p.location)?.id);
   }
   previousCount.current=pics.length;
 },[pics,active]);

 function apply(mark:Marked){
   if(locked||!howMany)return;
   locate(selected,mark);
   const pending=(p:T)=>!selected.includes(p.id)&&!p.location;
   const next=multiple?pics.find(pending):pics.slice(index+1).find(pending)||pics.find(pending);
   select(null);focusOn(next?.id??group[0].id);
 }
 function choose(p:T){
   if(!multiple){focusOn(p.id);return}
   select(selection.includes(p.id)?selection.filter(id=>id!==p.id):[...selection,p.id]);
 }
 return <div className="subjects">
  <div className="sectionTitle gallery-title">
   <h1 aria-live="polite">{busy||('已标记 '+count+' / '+pics.length)}</h1>
   <div className="add-media">
    {pics.length>1&&<button type="button" className="text" disabled={locked} aria-pressed={multiple}
      onClick={()=>select(multiple?null:[active.id])}>{multiple?'取消多选':'多选'}</button>}
    {multiple?<button type="button" className="text" disabled={locked}
       onClick={()=>select(howMany===pics.length?[]:pics.map(p=>p.id))}>{howMany===pics.length?'清空选择':'全选'}</button>:
     canAdd&&<button type="button" onClick={add} className="text" aria-label="添加照片"><Plus/>添加</button>}
   </div>
  </div>
  <div className="gallery photo-rail" ref={rail} data-overflow={pics.length>4} role="group" aria-label="选择要标记的照片">
   {pics.map((p,i)=>{
     const picked=selected.includes(p.id);
     return <div key={p.id} className="photo" data-current={picked}>
      <button type="button" className="image" aria-pressed={picked} disabled={locked} onClick={()=>choose(p)}
        aria-label={'第 '+(i+1)+' 张，'+(p.location?describe(p.location):'待标记')}>
       <img src={p.url} alt="" draggable="false"/>
       <b className="photo-index">{i+1}</b>
       {multiple&&<b className="photo-check">{picked&&<Check/>}</b>}
       <span>{p.location&&<MapPin/>}<i>{badge(p)}</i></span>
      </button>
     </div>
   })}
  </div>
  <div className="photo-tools">
   {multiple?<p aria-live="polite">{howMany?'选中的 '+howMany+' 张将共用一个位置':'请选择要一起标记的照片'}</p>:<>
    <button type="button" className="text" disabled={locked} onClick={()=>edit(active)} aria-label={'查看或遮挡第 '+(index+1)+' 张'}>
     <Eye/>{active.covered?'已遮挡 · 查看':'查看 / 遮挡'}
    </button>
    {previous&&!active.location&&<button type="button" className="text repeat-location" onClick={()=>apply(previous)} disabled={locked}>同上一张</button>}
    {active.videoSec!==undefined&&!previous&&<span>{seconds(active.videoSec)}</span>}
    <button className="text remove" type="button" disabled={locked} onClick={()=>remove(active)} aria-label={'移除第 '+(index+1)+' 张'}><Trash2/>移除</button>
   </>}
  </div>
  {howMany>0&&<fieldset inert={locked} disabled={locked}>
   <TargetMap key={selected.join('-')} photos={photos} value={common||{place:'',other:''}} choose={apply}/>
   <MapCredit/>
  </fieldset>}
 </div>
}
