'use client';

import { useState,type ReactNode } from 'react';
import {asset} from '../lib/asset';
import {Camera,MapPin,ZoomIn,ZoomOut} from 'lucide-react';
import placesJson from '@/lib/places.json';
import {DIRECTIONS,MODEL,RECENT,UNDATED_OLD,dayInChina,type Point,type Place,type Direction} from '@/lib/intake';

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
function PhotoTime({value,set}:{value:string;set:(v:string)=>void}){
 const year=Number(dayInChina().slice(0,4));
 return <select id="taken" value={value} onChange={e=>set(e.target.value)}>
   <option value={RECENT}>{RECENT}</option>
   <option value={UNDATED_OLD}>旧照片，年份不详</option>
   {!value&&<option value="">时间不详</option>}
   {/^\d{4}-/.test(value)&&<option value={value}>{value}</option>}
   <optgroup label="旧照年份">
    {Array.from({length:year-1899},(_,i)=><option value={year-i} key={year-i}>{year-i} 年</option>)}
   </optgroup>
 </select>
}
export type SceneFields={place:string;other:string;pin:Point|null;direction:Direction;taken:string;note:string};
export function Location({value:v,change,children}:{value:SceneFields;change:(patch:Partial<SceneFields>)=>void;children:ReactNode}){
 const [mapOpen,toggleMap]=useState(false);
 const setPlace=(s:string)=>change({place:s,other:s==='other'?v.other:''});
 const time=/^\d{4}$/.test(v.taken)?v.taken+' 年':v.taken||'时间不详';
 return <div className="fields">
   <section>
     <div className="place-heading">
       <label htmlFor="place" className="field-label">拍摄地点</label>
       <button type="button" className="text" aria-expanded={mapOpen} aria-controls="campus-map" onClick={()=>toggleMap(!mapOpen)}>
         <MapPin/>{mapOpen?'收起地图':v.pin?'已标机位':'地图选点'}
       </button>
     </div>
     <select id="place" value={v.place} required onChange={e=>setPlace(e.target.value)}>
       <option value="">选择校园地点</option>
       {groups.map(g=><optgroup key={g} label={g}>{places.filter(p=>p.group===g).map(p=><option value={p.id} key={p.id}>{label(p.id)}</option>)}</optgroup>)}
       <option value="other">其他地点</option>
     </select>
     {v.place==='other'&&<input id="other-place" required aria-label="补充地点" placeholder="例如，图书馆旁的连廊" value={v.other} maxLength={50} onChange={e=>change({other:e.target.value})}/>}
     <div id="campus-map" hidden={!mapOpen}>
       {mapOpen&&<CampusMap place={v.place} pin={v.pin} pick={setPlace} point={pin=>change({pin})}/>}
     </div>
   </section>
   <details className="extras">
     <summary>补充信息<span>{time}</span></summary>
     <div className="optional-fields">
       <section>
         <label className="field-label" htmlFor="taken">拍摄时间<span>旧照可选年份</span></label>
         <PhotoTime value={v.taken} set={taken=>change({taken})}/>
       </section>
       <section>
         <label className="field-label" htmlFor="direction">拍摄方向</label>
         <select id="direction" value={v.direction} onChange={e=>change({direction:e.target.value as Direction})}>
           {DIRECTIONS.map(d=><option value={d} key={d}>{d}</option>)}
         </select>
       </section>
       <section>
         <label className="field-label" htmlFor="note">说明</label>
         <textarea id="note" placeholder="想补充的内容" rows={2} maxLength={480} value={v.note} onChange={e=>change({note:e.target.value})}/>
       </section>
       {children}
     </div>
   </details>
 </div>
}
