import {createRoot} from 'react-dom/client';
import Intake from '../app/Intake';
import {SITE} from '../lib/intake';
import places from '../lib/places.json';
import '../app/globals.css';
import '../app/studio.css';

const holder=document.getElementById('root')!;
const query=new URLSearchParams(location.search);
const fixed=location.protocol==='file:'||query.get('offline')==='1';
let chosen=false;
const controller=new AbortController();
const toOnline=new URL(SITE+'/');
const selected=query.get('place');
if(selected&&places.find(row=>row.id===selected))toOnline.searchParams.set('place',selected);

function local(){
 if(chosen)return;
 chosen=true;
 controller.abort();
 document.title='杭二拾光 · 本机打包';
 createRoot(holder).render(<Intake offline/>);
}
async function route(){
 if(fixed || !navigator.onLine){local();return}
 const timer=window.setTimeout(local,2900);
 try {
  // Only this non-personal, read-only health check can leave the standalone app.
  const r=await fetch(SITE+'/api/ready',{credentials:'omit',mode:'cors',referrerPolicy:'no-referrer',cache:'no-store',redirect:'error',signal:controller.signal});
  const flag=r.ok?await r.json():null;
  if(!chosen&&flag?.service==='hz2-photo'&&flag?.version===1){
    chosen=true;location.replace(toOnline.href);
  }else local();
 }catch{local()}finally{clearTimeout(timer)}
}
document.getElementById('stay')!.addEventListener('click',local);
void route();
