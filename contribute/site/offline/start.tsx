import {useState} from 'react';
import {createRoot} from 'react-dom/client';
import Intake from '../app/Intake';
import {TargetMap} from '../app/locator/Picker';
import {MapCredit} from '../app/Geo';
import {describe,type Marked} from '../lib/location';
import {Header,Footer,PublicLink,Clipboard} from '../app/Common';
import {SITE,GITHUB_UPLOAD} from '../lib/intake';
import places from '../lib/places.json';
import {Download,RefreshCcw} from 'lucide-react';
import '../app/globals.css';
import '../app/studio.css';
import '../app/picker.css';
import './gate.css';

const holder=document.getElementById('root')!;
const query=new URLSearchParams(location.search);
const toOnline=new URL(SITE+'/');
const selected=query.get('place');
if(selected&&places.find(row=>row.id===selected))toOnline.searchParams.set('place',selected);
let root:ReturnType<typeof createRoot>|undefined;
function screen(){return root??=createRoot(holder)}
function local(){
 document.title='杭二拾光 · 本机打包';
 screen().render(<Intake offline/>);
}
// A public issue form can accept prefilled text but cannot host the viewer.
// Nothing from a private upload or a ZIP is available on this separate page.
function PublicMap(){
 const [point,setPoint]=useState<Marked>();
 const t=point?.target;
 const code=point&&t?[describe(point),'BJ31',t.x.toFixed(3),t.y.toFixed(3),t.z?.toFixed(3),t.area].filter(Boolean).join(' '):'';
 const issue=new URL(GITHUB_UPLOAD);
 if(code)issue.searchParams.set('place',code);
 return <div className="uploader location-tool">
   <Header offline/>
   <main className="contribution">
    <section className="sheet submit-box">
     <h1>校园地图选点</h1>
     <TargetMap value={point||{place:'',other:''}} choose={setPoint}/>
     <MapCredit/>
     {code?<div className="location-result">
       <p>{code}</p>
       <div>
        <Clipboard key={code} value={code} label="复制位置"/>
        <a className="button primary" target="_blank" rel="noopener noreferrer" href={issue.href}>带入 GitHub 公开投稿</a>
       </div>
       <p className="muted">{t?.kind==='manual'?'谢谢你帮我们补全地图。':'谢谢你一起记录杭二。'}到 GitHub 后再添加照片。</p>
     </div>:<p className="muted">选好后可复制位置，或带入 GitHub 公开投稿。</p>}
     <a className="private-route" href={SITE+'/'} rel="noreferrer">免登录私密投稿</a>
    </section>
   </main>
   <Footer offline inside/>
 </div>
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
void window.campusArrival.then(route=>{
 if(route==='offline')local();
 if(route==='locate'){
   document.title='杭二拾光 · 校园地图选点';
   screen().render(<PublicMap/>);
 }
 if(route==='alternative'){
   document.title='杭二拾光 · 校园照片投稿';
   screen().render(<Alternative/>);
 }
});
