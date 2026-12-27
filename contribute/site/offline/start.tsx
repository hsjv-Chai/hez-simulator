import {createRoot} from 'react-dom/client';
import Intake from '../app/Intake';
import {Header,Footer,PublicLink} from '../app/Common';
import {SITE} from '../lib/intake';
import places from '../lib/places.json';
import {Download,RefreshCcw} from 'lucide-react';
import '../app/globals.css';
import '../app/studio.css';
import './gate.css';

const holder=document.getElementById('root')!;
const query=new URLSearchParams(location.search);
const fixed=location.protocol==='file:'||query.get('offline')==='1';
const toOnline=new URL(SITE+'/');
const selected=query.get('place');
if(selected&&places.find(row=>row.id===selected))toOnline.searchParams.set('place',selected);
const controller=new AbortController();
let root:ReturnType<typeof createRoot>|undefined;
let chosen=false;
function screen(){return root??=createRoot(holder)}
function local(){
 chosen=true;
 controller.abort();
 document.title='杭二拾光 · 本机打包';
 screen().render(<Intake offline/>);
}
function Alternative(){
 return <div className="uploader start gateway">
   <Header offline/>
   <main className="contribution">
    <section className="sheet submit-box">
     <div className="pickTitle"><h1>校园照片投稿</h1><p>杭州二中 · 滨江校区</p></div>
     <a className="button outline wide" rel="noopener noreferrer" href={toOnline.href}><RefreshCcw/>重试私密投稿</a>
     <PublicLink primary/>
     <p className="public-caption">登录 GitHub 后投稿，附件公开</p>
     <button type="button" className="text save-later" onClick={local}><Download/>先存到本机，稍后投稿</button>
    </section>
   </main>
   <Footer offline inside/>
 </div>
}
function choose(){
 if(chosen)return;
 chosen=true;
 controller.abort();
 document.title='杭二拾光 · 校园照片投稿';
 screen().render(<Alternative/>);
}
async function route(){
 if(fixed||!navigator.onLine){local();return}
 const timer=window.setTimeout(choose,2900);
 try {
  // The gateway never forwards a file. Only a successful health check can auto-navigate.
  const r=await fetch(SITE+'/api/ready',{credentials:'omit',mode:'cors',referrerPolicy:'no-referrer',cache:'no-store',redirect:'error',signal:controller.signal});
  const flag=r.ok?await r.json():null;
  if(!chosen&&flag?.service==='hz2-photo'&&flag?.version===1){
    chosen=true;location.replace(toOnline.href);
  }else choose();
 }catch{choose()}finally{clearTimeout(timer)}
}
document.getElementById('stay')!.addEventListener('click',choose);
void route();
