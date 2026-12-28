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
function local(point?:Marked){
 document.title='杭二拾光 · 本机打包';
 screen().render(<Intake offline startPoint={point}/>);
 window.scrollTo(0,0);
}
// A public issue form can accept prefilled text but cannot host the viewer.
// Nothing from a private upload or a ZIP is available on this separate page.
function publicLocation(point?:Marked){
 const t=point?.target;
 const code=point&&t?[describe(point),'BJ31',t.x.toFixed(3),t.y.toFixed(3),t.z?.toFixed(3),t.area].filter(Boolean).join(' '):'';
 const issue=new URL(GITHUB_UPLOAD);
 if(code)issue.searchParams.set('place',code);
 return {code,issue,t};
}
function PublicMap(){
 const [point,setPoint]=useState<Marked>();
 const {code,issue,t}=publicLocation(point);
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
     <div className="map-choices">
      <a className="private-route" href={SITE+'/'} rel="noopener noreferrer" target={point?'_blank':undefined}>免登录私密投稿</a>
      {point&&<button type="button" className="text" onClick={()=>local(point)}>带位置到本机打包</button>}
     </div>
    </section>
   </main>
   <Footer offline inside/>
 </div>
}
function Alternative(){
 const [point,setPoint]=useState<Marked>();
 const {issue,t}=publicLocation(point);
 return <div className="uploader gateway">
   <Header offline/>
   <main className="contribution">
    <section className="sheet submit-box">
     <div className="gate-head">
       <h1>校园照片投稿</h1>
       <a className="button outline" rel="noopener noreferrer" target={point?'_blank':undefined} href={toOnline.href}><RefreshCcw/>重试私密投稿</a>
     </div>
     <TargetMap value={point||{place:'',other:''}} choose={setPoint}/>
     <MapCredit/>
     <div className="gate-choices">
       {point?<a className="public-post button primary wide" href={issue.href} target="_blank" rel="noopener noreferrer">带位置到 GitHub 公开投稿</a>:<PublicLink primary/>}
       <p className="public-caption">登录 GitHub 后投稿，附件公开</p>
       <button type="button" className="text save-later" onClick={()=>local(point)}><Download/>先存到本机，稍后投稿</button>
       {t?.kind==='manual'&&<p className="public-caption">谢谢你帮我们补全地图。</p>}
     </div>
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
