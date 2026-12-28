'use client';

import type {ReactNode} from 'react';
import {asset} from '../lib/asset';
import {Camera} from 'lucide-react';
import {DIRECTIONS,MODEL,SIM,RECENT,UNDATED_OLD,dayInChina,type Point,type Direction,type Target} from '@/lib/intake';
import {label,places} from '@/lib/location';
import {TargetMap} from './locator/Picker';
export {label,places};

// Archives from the previous drawing keep their own coordinate system.
// Never reinterpret a photographer's position as a point on a building.
function pointCss(p:Point){return {left:(p.x*100)+'%',top:(p.y*100)+'%'}}
export function CampusMap({place,pin}:{place:string;pin:Point|null}){
 const b=places.find(t=>t.id===place);
 return <div className="geo">
  <div className="map-scroll"><div className="map-surface">
    <img src={asset('/campus.svg')} alt="旧版校园导览，北向上方" width="1080" height="600" draggable={false}/>
    {b&&<span style={pointCss(b)} className="place-dot" aria-label={'原选地标 '+b.name}/>}
    {pin&&<span style={pointCss(pin)} title="拍摄人所站位置" className="camera-pin"><Camera/></span>}
  </div></div>
  <div className="map-key">
    {b&&<span><i className="key-target"/>{label(place)}</span>}
    {pin&&<span><i className="key-pin"/>旧机位</span>}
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
export function MapCredit(){
 return <details className="attribution"><summary>地图来源 · © OpenStreetMap 等</summary>校区地图按 <a href={SIM+'/tree/feature/campus-photo/contribute/site'} target="_blank" rel="noreferrer">hez-simulator</a> 与 <a href={MODEL} target="_blank" rel="noreferrer">HZ2-Binjiang</a> 联合模型重绘。© <a href="https://www.openstreetmap.org/copyright" target="_blank" rel="noreferrer">OpenStreetMap 贡献者</a>（ODbL 1.0） · <a href="https://openfreemap.org" target="_blank" rel="noreferrer">OpenFreeMap</a> · <a href="https://openmaptiles.org" target="_blank" rel="noreferrer">OpenMapTiles</a> · 室外原作 <a href="https://creativecommons.org/licenses/by/4.0/" target="_blank" rel="noreferrer">CC BY 4.0</a> · <a href={asset('/picker/plan.json')} download="plan.json">底图说明</a></details>
}
export type SceneFields={place:string;other:string;pin:Point|null;target?:Target;direction:Direction;taken:string;note:string};
export function Location({value:v,change,children}:{value:SceneFields;change:(patch:Partial<SceneFields>)=>void;children:ReactNode}){
 const time=/^\d{4}$/.test(v.taken)?v.taken+' 年':v.taken||'时间不详';
 return <div className="fields">
   <div>
     <TargetMap value={v} choose={p=>change(p)}/>
     <MapCredit/>
     {v.pin&&<details className="previous-pin">
       <summary>旧投稿包中的拍摄机位</summary>
       <CampusMap place={v.target?'':v.place} pin={v.pin}/>
       <button type="button" className="text" onClick={()=>change({pin:null})}>移除旧机位</button>
     </details>}
   </div>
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
