'use client';

import { useState } from 'react';
import {asset} from '../lib/asset';
import artwork from '../lib/artwork.json';
import {Camera,MapPin,ZoomIn,ZoomOut} from 'lucide-react';
import placesJson from '@/lib/places.json';
import {DIRECTIONS,REQUESTS,MODEL,dayInChina,type Point,type Place,type Direction} from '@/lib/intake';

export const places=placesJson as Place[];
export function label(id:string,other=''){
  if(id==='other')return other||'其他位置';
  if(id==='pool')return '原游泳馆';
  return places.find(p=>p.id===id)?.name||'未指定';
}
function pointCss(p:Point){return {left:(p.x*100)+'%',top:(p.y*100)+'%'}}
const groups=Array.from(new Set(places.map(x=>x.group)));
export function CampusMap({place,pin,pick,point}:{place:string;pin:Point|null;pick?:(s:string)=>void;point?:(p:Point|null)=>void}){
 const [photo,mode]=useState(false);
 const [zoom,resize]=useState(false);
 const b=places.find(t=>t.id===place);
 function select(p:Point){
   if(photo){point?.(p);return}
   const nearest=places.map(k=>({k,d:Math.hypot(1.8*(p.x-k.x),p.y-k.y)})).sort((a,b)=>a.d-b.d)[0];
   if(nearest)pick?.(nearest.k.id);
 }
 return <div className="geo">
  {pick&&<div className="map-tools"><div>
    <button type="button" aria-pressed={!photo} onClick={()=>mode(false)}><MapPin/>点选地标</button>
    <button type="button" aria-pressed={photo} onClick={()=>mode(true)}><Camera/>标拍摄位置</button>
  </div><button className="icon" type="button" title={zoom?'还原地图':'放大地图'} aria-label={zoom?'还原地图':'放大地图'} onClick={()=>resize(!zoom)}>{zoom?<ZoomOut/>:<ZoomIn/>}</button></div>}
  <div className="map-scroll"><div className={'map-surface'+(zoom?' zoomed':'')+(pick?' enabled':'')}
    onClick={e=>{
      const box=e.currentTarget.getBoundingClientRect();
      const clamp=(d:number)=>Math.min(1,Math.max(0,Number(d.toFixed(5))));
      if(pick) select({x:clamp((e.clientX-box.left)/box.width),y:clamp((e.clientY-box.top)/box.height)});
    }}>
    <img src={asset('/campus.svg')} alt="杭州二中滨江校区平面导览，北向上方" width="1080" height="600" draggable={false}/>
    {b&&<span style={pointCss(b)} title={b.name} className="place-dot" aria-label={'拍摄主体 '+b.name}/>}
    {pin&&<span style={pointCss(pin)} title="拍摄人所站位置" className="camera-pin"><Camera/></span>}
  </div></div>
  <div className="map-key">
    <span><i className="key-target"/>{label(place)}</span>
    {pin?<span><i className="key-pin"/>拍摄位置 {point&&<button type="button" className="text" onClick={()=>point(null)}>清除</button>}</span>:<span className="small">{photo?'点图标出站位，可选':'北向上方'}</span>}
  </div>
  <details className="attribution"><summary>地图来源 · <a href="https://www.openstreetmap.org/copyright" target="_blank" rel="noreferrer">© OpenStreetMap</a> 等</summary>底图改绘自 <a target="_blank" rel="noreferrer" href={MODEL}>HZ2-Binjiang contributors</a>（<a href="https://creativecommons.org/licenses/by/4.0/" target="_blank" rel="noreferrer">CC BY 4.0</a>） · <a href="https://openfreemap.org" rel="noreferrer" target="_blank">OpenFreeMap</a> · © <a href="https://openmaptiles.org/" rel="noreferrer" target="_blank">OpenMapTiles</a> · © <a href="https://www.openstreetmap.org/copyright" rel="noreferrer" target="_blank">OpenStreetMap contributors</a>（ODbL 1.0）。<a href={asset('/map-meta.json')} download="map-meta.json" rel="noreferrer" target="_blank">底图说明</a> · 西区按旧貌示意。</details>
 </div>
}
function Calendar({value,set}:{value:string;set:(day:string)=>void}){
 const [y,m,d]=value.split('-'),today=dayInChina(),maxY=Number(today.slice(0,4));
 const [ty,tm,td]=today.split('-');
 const opt=(n:number,s=1,inc=1)=>Array.from({length:n},(_,i)=>String(s+i*inc).padStart(2,'0')).map(k=><option key={k}>{k}</option>);
 return <div className="calendar">
   <select aria-label="拍摄年份" value={y||''} onChange={e=>set(e.target.value)}><option value="">不确定</option>{opt(maxY-1899,maxY,-1)}</select><span>年</span>
   <select aria-label="月份" value={m||''} disabled={!y} onChange={e=>set(y+(e.target.value?'-'+e.target.value:''))}><option value="">—</option>{opt(ty===y?+tm:12)}</select><span>月</span>
   <select aria-label="日期" value={d||''} disabled={!m} onChange={e=>set(y+'-'+m+(e.target.value?'-'+e.target.value:''))}><option value="">—</option>{opt(y===ty&&m===tm?+td:y&&m?new Date(+y,+m,0).getDate():0)}</select><span>日</span>
   <button type="button" className="text" onClick={()=>set(today)}>今天</button>
 </div>
}
export type SceneFields={place:string;other:string;pin:Point|null;direction:Direction;taken:string;note:string};
export function Location({value:v,change,dateSource}:{value:SceneFields;change:(patch:Partial<SceneFields>)=>void;dateSource:string}){
 const req=artwork.find(x=>x.key===v.place)||REQUESTS.find(x=>x.place===v.place);
 const setPlace=(s:string)=>change({place:s,other:s==='other'?v.other:''});
 return <div className="fields">
   <section>
     <label htmlFor="place" className="field-label">地点<span>必填</span></label>
     <select id="place" value={v.place} required onChange={e=>setPlace(e.target.value)}>
       <option value="">选择地点或点按地图</option>
       {groups.map(g=><optgroup key={g} label={g}>{places.filter(p=>p.group===g).map(p=><option value={p.id} key={p.id}>{label(p.id)}</option>)}</optgroup>)}
       <option value="other">其他位置，自己填写</option>
     </select>
     {v.place==='other'&&<input aria-label="补充地点" placeholder="例如，面向图书馆的连廊" value={v.other} maxLength={50} onChange={e=>change({other:e.target.value})}/>}
     <CampusMap place={v.place} pin={v.pin} pick={setPlace} point={pin=>change({pin})}/>
     {req&&<p className="tip">{req.tip}</p>}
   </section>
   <section>
     <h3 className="field-label">镜头朝向</h3>
     <div className="choices" role="group" aria-label="拍摄朝向">{DIRECTIONS.map(d=><button type="button" key={d} aria-pressed={d===v.direction} onClick={()=>change({direction:d})}>{d}</button>)}</div>
   </section>
   <section>
     <h3 className="field-label">拍摄时间<span>记得年份或月份也可以</span></h3>
     <Calendar value={v.taken} set={taken=>change({taken})}/>
     {dateSource&&<p className="small">{dateSource}</p>}
   </section>
   <section>
    <label className="field-label" htmlFor="note">补充说明<span>选填</span></label>
    <textarea id="note" placeholder="例如，跑道边新装的雨棚。" rows={3} maxLength={480} value={v.note} onChange={e=>change({note:e.target.value})}/>
   </section>
 </div>
}
