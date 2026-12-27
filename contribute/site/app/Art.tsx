'use client';

import {useState} from 'react';
import {BookOpen,Check,Layers3,MapPin,ScanLine,MoonStar,QrCode,SunMoon} from 'lucide-react';
import {Dialog} from './Common';
import {GATE,OFFLINE,REQUESTS,SITE,SIM,MODEL,GITHUB_UPLOAD} from '../lib/intake';
import {places} from './Geo';
import {asset} from '../lib/asset';
import artwork from '../lib/artwork.json';

export type Mode='auto'|'paper'|'dusk';
type Artwork={id:string;key:string;title:string;tip:string;x:number;y:number;detail:string;note:string};
const plates=artwork as Artwork[];
const names:Record<Mode,string>={auto:'自动',paper:'图纸',dusk:'暮光'};
const marks={auto:SunMoon,paper:Layers3,dusk:MoonStar};
function building(place:string){return plates.find(a=>a.key===place)}
export function Mark(){
 return <svg className="tower-mark" viewBox="0 0 38 38" fill="none" stroke="currentColor" strokeWidth="1.65" strokeLinecap="square" aria-hidden="true">
  <path d="M2 4h6M2 4v6m34-6h-6m6 0v6M2 34h6m-6 0v-6m34 6h-6m6 0v-6M5 26h7v-9h14v9h7M12 28V10L8 7l11 3 11-3-4 3v18M12 14h14M12 20h14M19 10v18"/>
  <path d="M15 30h8" stroke="#ffbd82" strokeWidth="2.4"/>
 </svg>
}
export function StudioNav({mode,change,offline,choose,locked}:{mode:Mode;change:(m:Mode)=>void;offline:boolean;choose:(p:string)=>void;locked:boolean}){
 const [panel,open]=useState('');
 const Icon=marks[mode];
 return <><header className="topbar">
  <div className="school"><Mark/><b>杭二滨江</b></div>
  <nav>
   <button type="button" title="切换风格" aria-label={'切换风格，当前'+names[mode]} onClick={()=>open('look')} className="style-toggle"><Icon/><span>{names[mode]}</span></button>
   <button type="button" aria-label="投稿指南" onClick={()=>open('help')}><BookOpen/><span>指南</span></button>
   <button type="button" className="qr-nav" aria-label="扫码投稿" onClick={()=>open('qr')}><QrCode/><span>扫码</span></button>
   {offline?<a className="statusLink" href={SITE+'/'} target="_blank" rel="noreferrer">去原站</a>:<a className="statusLink" href="/progress">查进度</a>}
  </nav>
 </header>
 {panel==='look'&&<Dialog title="画面风格" onClose={()=>open('')}>
  <div className="modeMenu">{(['auto','paper','dusk'] as Mode[]).map(m=>{
    const Symbol=marks[m];return <button key={m} type="button" aria-pressed={m===mode} onClick={()=>{change(m);open('')}}>
     <i className={'mode-sample '+m}><Symbol/></i><b>{names[m]}</b>{mode===m&&<Check/>}
    </button>
  })}</div><p className="modeFoot">自动模式会随投稿步骤切换画面。</p>
 </Dialog>}
 {panel==='qr'&&<Dialog title="扫码投稿" onClose={()=>open('')}><div className="qr">
   <img src={asset('/qr.svg')} alt="两个项目共用的校园投稿码" width="248" height="248"/><a href={GATE} target="_blank" rel="noreferrer">打开共用入口</a>
   <a href={asset('/qr.png')} download="杭二滨江校园照片投稿.png" className="button primary">保存二维码</a>
 </div></Dialog>}
 {panel==='help'&&<Dialog title="投稿指南" onClose={()=>open('')}><div className="guide">
   <h3>想拍哪里？</h3>
   <div className="shootList">{REQUESTS.map(r=><button key={r.place} type="button" disabled={locked} onClick={()=>{choose(r.place);open('')}}>
    <span><MapPin/>{r.title}</span><small>{r.short}</small></button>)}</div>
   <h3>每组同一地点，最多 9 张</h3>
   <p>优先拍齐屋顶、墙脚和转角。可选 JPG、PNG、WebP，单张最多 25 MB。HEIC 取决于浏览器，视频只取选中的画面。</p>
   <h3>只拍允许拍摄的空场</h3>
   <p>点照片可遮住人脸、车牌、姓名和黑板信息。请避开宿舍内部、个人物品和出入记录。本机清除定位等附带信息，副本长边至多 4096 像素。</p>
   <h3>在线与离线</h3><p>在线投稿拿到回执后可查进度、撤回。离线 ZIP 需要在原站导入提交，或私下交给建模同学。不要把 ZIP 发到公开页面。</p>
   <p><a href={SITE+'/privacy'} target="_blank" rel="noreferrer">隐私与授权</a>　<a href={OFFLINE} target="_blank" rel="noreferrer">离线打包</a>　<button className="text" type="button" onClick={()=>open('qr')}>投稿二维码</button></p>
   <details><summary>公开投稿与项目</summary><p>仅限可以公开的建筑外观照片。GitHub 需登录，附件可能在上传后立刻公开。请先去掉元数据和个人信息。</p>
    <p><a target="_blank" href={GITHUB_UPLOAD} rel="noreferrer">GitHub 公开投稿</a>　<a target="_blank" href={SIM} rel="noreferrer">联合仓库</a>　<a target="_blank" href={MODEL} rel="noreferrer">室外工程</a></p>
   </details>
  </div></Dialog>}
 </>
}

function Flight(){
 return <svg aria-hidden="true" className="flight" viewBox="0 0 400 130" fill="none">
  <defs><linearGradient id="pathGlow"><stop stopColor="#fff" stopOpacity="0"/><stop offset="1" stopColor="#ffe7ba"/></linearGradient></defs>
  <path d="M-26 62C49 108 106 125 198 96C321 58 202 46 229 84C245 108 313 73 336 45" stroke="url(#pathGlow)" strokeWidth="1.1" strokeLinecap="round" strokeDasharray="2.5 5.5"/>
  <g transform="translate(324 27) rotate(-13 18 13)" className="paperplane">
    <path d="M0 5L39 0L17 13Z" fill="#fffcf4"/>
    <path d="M17 13L18 24L39 0Z" fill="#f6bca1"/><path d="M20 15L18 24L26 19Z" fill="#80596a"/>
    <path d="M20 15L33 25L39 0Z" fill="#ffe3c1"/>
  </g></svg>;
}
function Inspector({plate:p,close}:{plate:Artwork;close:()=>void}){
 const [at,adjust]=useState(40);
 return <Dialog title={p.title} onClose={close}>
   <div className="inspection">
    <div className="split">
      <img src={asset('/structure/'+p.id+'-dark.svg')} alt={p.title+'，结构层'}/>
      <div className="underlay" style={{clipPath:'inset(0 '+(100-at)+'% 0 0)'}}>
        <img src={asset('/structure/'+p.id+'-light.svg')} alt={p.title+'，图纸层'}/>
      </div>
      <i style={{left:at+'%'}}/>
      <input type="range" aria-label="拖动比较图纸与结构" min="0" max="100" step="1" value={at} onChange={e=>adjust(Number(e.currentTarget.value))}/>
    </div>
    <div className="splitKey"><span>图纸</span><span>拖动对照</span><span>结构</span></div>
    <p><b>{p.detail}</b>　{p.note}</p>
   </div>
 </Dialog>;
}
export function Plate({name,done=false,light=false}:{name:string;done?:boolean;light?:boolean}){
 const [inspect,inspectNow]=useState(false);
 const a=building(name)||(!name?building('south-gate'):undefined);
 const point=places.find(p=>p.id===name);
 if(!a){
   return <div className={'plate atlasScope'+(done?' lit':'')+(light?' pale':'')}>
     <div className="structure-ax">
       <img src={asset('/campus.svg')} alt="滨江校区平面位置"/>
       {point&&<span className="beacon" aria-hidden="true" style={{left:point.x*100+'%',top:point.y*100+'%'}}/>}
     </div>
     <div className="legend"><i/>{point?.name||'滨江校区'}</div>
   </div>;
 }
 return <div className={'plate'+(done?' lit':'')+(light?' pale':'')} key={a.id} aria-label={a.title}>
   <div className="structure-ax">
    <img className="draft-dark" src={asset('/structure/'+a.id+'-dark.svg')} alt={a.title}/>
    <img className="draft-paper" src={asset('/structure/'+a.id+'-light.svg')} alt=""/>
    {name&&<span className="beacon" aria-hidden="true" style={{left:a.x*100+'%',top:a.y*100+'%'}}/>}
   </div>
   <div className="legend"><i/>{a.title}</div>
   <button type="button" className="inspect-trigger" title="拖动对照" aria-label={'对照'+a.title+'的图纸与结构'} onClick={()=>inspectNow(true)}><ScanLine/></button>
   {inspect&&<Inspector plate={a} close={()=>inspectNow(false)}/>}
  </div>
}
function Stars(){return <div aria-hidden="true" className="sparkle">{[...Array(33)].map((_,i)=>
 <i key={i} style={{left:(i*113+8)%101+'%',top:(i*i*13+3*i+9)%91+'%',animationDelay:-(i%7)*.91+'s'}} />)}</div>}
export function Art({step,mode,place,done,empty}:{step:number;mode:Mode;place:string;done:boolean;empty:boolean}){
 const isPaper=mode==='paper', schema=!done&&(step===1||isPaper);
 const info=building(place);
 return <section className={'art'+(schema?' blueprint':'')+(done?' thanks':'')+(!info?' unmarked':'')} aria-label="杭二滨江校园模型">
    <div className="art-bg"></div>
    {!schema&&<img className="evening" src={asset('/south-gate.webp')} width={1040} height={1456} alt="雨后的滨江校区南门，校名石、红砖楼与灯光倒映在地面" fetchPriority="high"/>}
    <div className="art-shade"></div>
    {(!schema||done)&&<Stars/>}
    {(schema||done)&&<div className="scalegrid" aria-hidden="true"/>}
    {!schema&&!done&&<div className="titleArt"><h1>杭二拾光</h1><div className="caption"><i/>校园建模 · 照片征集<i/></div><Flight/></div>}
    {(schema||done)&&<Plate name={place||(step===1?'campus':'')} light={isPaper} done={done}/>}
    {schema&&!done&&<div className="markTitle">{empty?'杭二拾光':step===1?'拍摄地点':'校园建模'}</div>}
    <div className="edge-fade"/>
 </section>
}
export function GalleryNotes({offline}:{offline:boolean}) {
 return <div className="endbar">
   <span>校园开源建模 · 非校方项目</span>
   <div><a target="_blank" rel="noreferrer" href={SITE+'/privacy'}>隐私</a>
   <a href={offline?SITE+'/progress':OFFLINE} rel="noreferrer" target="_blank">{offline?'查进度':'离线打包'}</a>
   <a href={offline?SITE+'/review':'/review'}>审核</a></div>
 </div>
}
