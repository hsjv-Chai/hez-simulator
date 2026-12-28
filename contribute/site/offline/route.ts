// The scanner can leave before the embedded ZIP builder and meshes arrive.
// This entry is intentionally tiny and runs before the second signed script.
import {SITE} from '../lib/intake';
declare const PLACE_IDS:string[];
type Route='locate'|'offline'|'alternative'|'leaving';
declare global {interface Window {campusArrival:Promise<Route>}}
async function arrive():Promise<Route>{
 const query=new URLSearchParams(location.search);
 const holder=document.querySelector('#arrival [role=status]')!;
 const stay=document.getElementById('stay')!;
 const link=document.querySelector<HTMLAnchorElement>('#arrival a')!;
 const locate=query.get('locate')==='1';
 if(locate||location.protocol==='file:'||query.get('offline')==='1'||!navigator.onLine){
   stay.hidden=link.hidden=true;
   holder.textContent=locate?'正在打开校园地图…':'正在打开本机打包…';
   return locate?'locate':'offline';
 }
 const target=new URL(SITE+'/');
 const place=query.get('place');
 if(place&&PLACE_IDS.includes(place))target.searchParams.set('place',place);
 link.href=target.href;
 const cancel=new AbortController();
 const stop=()=>{
   holder.textContent='正在打开其他投稿方式…';
   cancel.abort();
 };
 stay.addEventListener('click',stop,{once:true});
 const timer=window.setTimeout(stop,2900);
 try{
   const r=await fetch(SITE+'/api/ready',{
     credentials:'omit',mode:'cors',referrerPolicy:'no-referrer',
     cache:'no-store',redirect:'error',signal:cancel.signal
   });
   const flag=r.ok?await r.json():null;
   if(!cancel.signal.aborted&&flag?.service==='hz2-photo'&&flag?.version===1){
     location.replace(target.href);
     return 'leaving';
   }
 }catch{
   // Network failure still leaves a complete standalone file.
 }finally{clearTimeout(timer);stay.removeEventListener('click',stop)}
 holder.textContent='正在打开其他投稿方式…';
 return 'alternative';
}
window.campusArrival=arrive();
