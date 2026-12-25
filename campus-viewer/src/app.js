import {makeSight} from './sight.js'
import {icon} from './icons.js'
import {createPano} from './pano.js'
import {createPrint} from './prints.js'
import {createModel} from './model.js'
import {reduceMotion} from './gestures.js'
const {places,panoramas,prints}=CAMPUS
const sight=makeSight(CAMPUS.roofs)
const $=id=>document.getElementById(id)
const all=sel=>Array.from(document.querySelectorAll(sel))
const modes=['pano','model','print']
const lists={pano:panoramas,model:places,print:prints}
const names={pano:'全部全景',model:'全部地点',print:'全部原图'}
const browsers={},instances={}
const pressed=id=>$(id).getAttribute('aria-pressed')==='true'
const setPressed=(id,v)=>$(id).setAttribute('aria-pressed',String(v))
const toggle=id=>{const v=!pressed(id);setPressed(id,v);return v}
const two=n=>String(n).padStart(2,'0')
const get=(m,id)=>lists[m].find(x=>x.id===id)
const text=(id,t)=>{$(id).textContent=t}
const display=(id,show)=>{$(id).hidden=!show}
const modeButtons=all('nav button')
const mobile=()=>innerWidth<680||innerHeight<515
let mode=null,current=null,selection=0,activation=0,active=null,quality='motion',loadingTimer,toastTimer,cleanTimer
let lastView=null,labels=[],wasSpinning=false
let recentPlace=null,lastPano=null
for(const el of all('[data-icon]'))el.innerHTML=icon(el.dataset.icon)
function notice(msg){
  text('toast',msg)
  display('toast',true)
  clearTimeout(toastTimer)
  toastTimer=setTimeout(()=>display('toast',false),3300)
}
function moreLabels(){
  const a=current
  if(mode==='print')return
  const size=mode==='pano'?(a.width===8192?'8K 全景':'全景预览'):({
    native:'原版枝叶',motion:'实时预览',preparing:'加载原版枝叶',standard:'高清沙盘',lite:'轻量植被'
  })[quality]
  const s=(a.zone==='全校'?'':a.zone+'  ·  ')+size
  if($('category').textContent!==s)text('category',s)
}
function setSpin(spin){
  if(wasSpinning===spin)return
  wasSpinning=spin;setPressed('rotate',spin)
  $('rotate').innerHTML=icon(spin?'pause':'spin')
  const title=spin?'暂停旋转':'自动旋转'
  $('rotate').title=title+'（空格）'
  $('rotate').setAttribute('aria-label',title)
}
function nearestPano(place){
  const special={all:'garden',gym:'stage',wall:'stage',office:'stage',zy:'class',library:'bell',lab:'hall',res1:'garden',res2:'garden',dining:'garden',bridge:'hall',arch:'garden',swim:'onfield',east:'onfield',academy:'onfield'}
  if(special[place])return special[place]
  return panoramas.find(p=>p.place===place)?.id||'garden'
}
function destination(next){
  if(!current||next===mode)return current?.id
  const place=mode==='model'?current.id:current.place
  if(next==='pano'){
    if(get('pano',current.id)&&mode==='print')return current.id
    if(mode==='print'&&lastPano&&get('pano',lastPano).place===place)return lastPano
    return nearestPano(place)
  }
  if(next==='model'){
    if(recentPlace&&get('model',recentPlace)?.thumb===current.id)return recentPlace
    return place
  }
  return mode==='pano'?current.id:current.thumb
}
function linkButton(){
  const m=mode==='print'?(get('pano',current.id)?'pano':'model'):'print'
  const label=mode==='print'?(m==='pano'?'同机位环视':'沙盘定位'):mode==='model'?'查看关联原图':'同机位原图'
  $('related').dataset.dest=m
  $('related').innerHTML=icon(m==='pano'?'pano':m==='model'?'box':'image')+'<span>'+label+'</span>'
  $('related').title=label
  $('related').setAttribute('aria-label',label)
}
function thumb(item,isGrid=false){
  const el=document.createElement('button')
  el.className='thumb';el.dataset.key=item.id
  el.title=item.name;el.setAttribute('aria-label',item.name)
  const img=new Image()
  img.src='assets/thumbs/'+item.thumb+'.jpg'
  img.alt='';img.draggable=false
  const label=document.createElement('span')
  label.textContent=item.name.replace(' · 达夫图书馆','')
  el.append(img,label)
  el.onclick=()=>{if(isGrid)$('library').close();go(mode,item.id)}
  if(item===current)el.setAttribute('aria-current','true')
  return el
}
function centerThumb(instant=false){
  const strip=$('strip'),btn=strip.children[selection]
  if(!btn||!strip.clientWidth)return
  const left=btn.offsetLeft-strip.offsetLeft+(btn.offsetWidth-strip.clientWidth)/2
  strip.scrollTo({left,behavior:instant||reduceMotion()?'instant':'smooth'})
}
function caption(changed){
  const n=lists[mode].length
  document.body.dataset.mode=mode
  modes.forEach(m=>display(m,m===mode))
  modeButtons.forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.mode===mode)))
  for(const el of ['north','rotate','labels'])display(el,mode!=='print')
  for(const el of ['download','pixel'])display(el,mode==='print')
  display('layerBar',mode==='model')
  selection=lists[mode].indexOf(current)
  text('index',two(selection+1)+' / '+two(n))
  text('name',current.name)
  $('browse').querySelector('span').textContent=names[mode]
  if(mode==='print'){
    text('category',current.width+' × '+current.height)
    $('download').href='assets/prints/'+current.id+'.png'
  }else{
    moreLabels()
    text('hint',mode==='pano'?(mobile()?'拖动环视 · 双指缩放':'拖动环视　·　滚轮缩放'):(mobile()?'拖动旋转 · 双指平移或缩放':'拖动旋转　·　右键平移　·　双击定位'))
  }
  linkButton()
  if(changed){
    $('strip').replaceChildren(...lists[mode].map(a=>thumb(a)))
    $('strip').scrollLeft=0
  }else{
    for(const btn of $('strip').children)btn.setAttribute('aria-current',String(btn.dataset.key===current.id))
  }
  centerThumb(changed)
  setSpin(false)
  document.title=current.name+' · 杭州二中滨江校区'
}
function makeLabels(){
  $('markers').replaceChildren();labels=[]
  if(mode==='print')return
  const targets=mode==='pano'?current.links:['spring','library','track','lake','academy','hall','gym','gate','res1','bridge','arch','east','zy','bell','lab','swim','court','splash','res2','dining','xw','office','wall']
  for(const id of targets){
    const item=get(mode,id)
    if(!item||item===current)continue
    const site=mode==='model'?item:get('model',item.place)
    // Eye-level labels point to the corresponding place, raised above the ground.
    const position=site.id==='all'?[0,42,-128]:site.pos.slice()
    if(mode==='model'||site.id!=='all')position[1]=Math.max(position[1]+1.5,sight.height(position[0],position[2])+.8)
    if(mode==='pano'&&current.id!=='garden'&&current.id!=='hall'&&site.id!=='all')position[1]=Math.max(position[1],3)
    const el=document.createElement('button')
    el.className='marker'
    el.dataset.key=id
    el.title='前往'+item.name
    const title=document.createElement('span')
    title.textContent=item.name.split(' · ')[0]
    title.insertAdjacentHTML('beforeend',icon('right'))
    el.append(title,document.createElement('b'))
    el.hidden=true;el.onclick=()=>go(mode,id)
    $('markers').append(el)
    labels.push({position,el,n:title.textContent.length})
  }
}
function placeLabels(){
  if(!lastView||!lastView.project||!pressed('labels')||mode==='print'||document.body.classList.contains('clean')){
    $('markers').hidden=true;return
  }
  $('markers').hidden=false
  const used=[]
  const w=innerWidth,h=innerHeight,small=mobile()
  const rh=h<510?42:50
  const bottom=$('info').getBoundingClientRect().top
  const top=document.querySelector('nav').getBoundingClientRect().bottom+12
  for(const {position,el,n} of labels){
    const p=lastView.project(position)
    const origin=mode==='pano'?current.pos:lastView.eye
    if(!p||used.length>=(small?3:mode==='model'?6:5)){el.hidden=true;continue}
    const [x,y]=p
    const a=(n*(small?11:13)+(small?42:50))*.5
    if(x<a+8||x>w-a-10||y<top+rh||y>bottom-13||
       (x>w-94-a&&y<h*.67&&y>h*.26)||
       (mode==='model'&&x<280&&y<top+95)||
       (origin&&!sight.visible(origin,position))||
       used.some(([u,v,b])=>Math.abs(x-u)<a+b+12&&Math.abs(y-v)<rh+10)){
      el.hidden=true;continue
    }
    el.hidden=false
    el.style.transform='translate('+Math.round(x)+'px,'+Math.round(y+8)+'px) translate(-50%,-100%)'
    used.push([x,y,a])
  }
}
function onView(view){
  lastView=view
  if(mode==='print'){
    setPressed('pixel',view.oneToOne)
    $('pixel').title=view.oneToOne?'适应窗口':'按图像像素显示'
  }else{
    $('needle').style.transform='rotate('+(-view.yaw)+'deg)'
    setSpin(Boolean(view.spinning))
    placeLabels()
  }
  $('reset').title='视角复位（0） · '+Math.round(view.zoom*100)+'%'
}
function onQuality(q){
  quality=q
  if(mode==='model')moreLabels()
}
function fail(message){
  clearTimeout(loadingTimer)
  display('loading',false);display('error',true)
  display('fallback',mode!=='print')
  text('errorText',message)
}
async function controller(m){
  if(instances[m])return instances[m]
  if(!browsers[m]){
    browsers[m]=Promise.resolve().then(()=>{
      const draw=v=>{if(mode===m)onView(v)}
      const error=t=>{if(mode===m)fail(t)}
      if(m==='pano')return createPano($('pano'),draw,error)
      if(m==='print')return createPrint($('print'),draw)
      return createModel($('model'),{onView:draw,onQuality,onSelect:id=>go('model',id),fail:error,notice},CAMPUS)
    }).then(obj=>(instances[m]=obj)).catch(e=>{delete browsers[m];throw e})
  }
  return browsers[m]
}
async function go(next,id){
  if(!modes.includes(next))next='pano'
  const item=get(next,id)||lists[next][0]
  const mine=++activation
  const changed=mode!==next
  if(changed){
    active?.hide()
    active=null
  }
  setOptions(false)
  clearTimeout(loadingTimer)
  display('error',false)
  display('loading',false)
  lastView=null
  mode=next;current=item
  if(mode==='model')recentPlace=current.id
  if(mode==='pano')lastPano=current.id
  caption(changed)
  makeLabels()
  try{history.replaceState(null,'','#'+mode+'/'+current.id)}catch{}
  loadingTimer=setTimeout(()=>{
    if(mine!==activation)return
    text('loadText',mode==='model'?'正在装配校园':mode==='pano'?'正在打开全景':'正在打开原图')
    display('loading',true)
  },180)
  try{
    const obj=await controller(mode)
    if(mine!==activation)return
    active=obj
    await obj.show(item)
    if(mine!==activation)return
    clearTimeout(loadingTimer)
    display('loading',false)
    document.body.dataset.view=mode+'/'+item.id
    placeLabels()
  }catch(err){
    if(mine!==activation)return
    if(mode!=='print'&&(!$('model').querySelector('canvas')&&!$('pano').querySelector('canvas'))&&/webgl|context/i.test(err.message)){
      const photo=current.thumb
      await go('print',photo)
      notice('此浏览器未启用 WebGL 2，已打开高清原图。')
    }else fail('请将「打开校园.html」和 assets 文件夹放在一起。也可直接浏览 assets/prints 中的 PNG。')
  }
}
function hashGo(){
  const [m,id]=location.hash.slice(1).split('/')
  go(m||'pano',id)
}
function step(delta){
  const l=lists[mode]
  go(mode,l[(selection+delta+l.length)%l.length].id)
}
function filter(){
  const query=$('search').value.trim().replaceAll(' ','').toLowerCase()
  const results=lists[mode].filter(i=>{
    const other=mode==='model'?i:get('model',i.place)
    return [i.name,i.zone,other.name,i.zone==='全校'?'全景':''].join('').replaceAll(' ','').toLowerCase().includes(query)
  })
  text('matches',results.length+' / '+lists[mode].length)
  $('grid').replaceChildren(...results.map(item=>thumb(item,true)))
  $('grid').scrollTop=0
  if(!results.length){
    const p=document.createElement('p')
    p.textContent='没有找到这个地点，试试楼名或区域名。'
    $('grid').append(p)
  }
}
function openDialog(id){
  active?.pause?.()
  setOptions(false)
  if(id==='library'){
    text('libName',names[mode])
    $('search').value='';filter()
  }
  $(id).showModal()
  if(id==='library'){
    if(!mobile())$('search').focus()
    document.querySelector('#grid [aria-current=true]')?.scrollIntoView({block:'nearest'})
  }
}
for(const d of all('dialog')){
  d.querySelector('[data-close]').onclick=()=>d.close()
  d.addEventListener('click',e=>{
    if(e.target!==d)return
    const r=d.getBoundingClientRect()
    if(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom)d.close()
  })
}
function setOptions(open){
  $('layers').setAttribute('aria-expanded',String(open))
  display('options',open)
}
function reveal(){
  if(!$('restore').hidden){
    $('restore').classList.remove('quiet')
    clearTimeout(cleanTimer)
    cleanTimer=setTimeout(()=>$('restore').classList.add('quiet'),2000)
  }
}
function clean(value=!document.body.classList.contains('clean')){
  document.body.classList.toggle('clean',value)
  display('restore',value)
  if(value){
    setOptions(false)
    if(document.activeElement instanceof HTMLElement)document.activeElement.blur()
    reveal()
  }else {
    centerThumb(true)
    placeLabels()
  }
  active?.resize?.()
}
async function fullscreen(){
  try{
    if(document.fullscreenElement)await document.exitFullscreen()
    else if(document.documentElement.requestFullscreen)await document.documentElement.requestFullscreen()
    else clean()
  }catch{clean()}
}
document.addEventListener('fullscreenchange',()=>{
  const fs=document.fullscreenElement
  $('fullscreen').innerHTML=icon(fs?'exit':'full')
  $('fullscreen').title=fs?'退出全屏（F）':'全屏（F）'
  $('fullscreen').setAttribute('aria-label',fs?'退出全屏':'全屏')
})
for(const b of modeButtons)b.onclick=()=>{
  if(b.dataset.mode===mode)return
  go(b.dataset.mode,destination(b.dataset.mode))
}
$('related').onclick=()=>{
  const dest=$('related').dataset.dest
  go(dest,destination(dest))
}
$('browse').onclick=()=>openDialog('library')
$('guide').onclick=()=>openDialog('help')
$('search').oninput=filter
$('search').onkeydown=e=>{
  if(e.key==='Enter'&&!e.isComposing){
    e.preventDefault()
    e.stopPropagation()
    $('grid').querySelector('button')?.click()
  }
}
$('prev').onclick=()=>step(-1)
$('next').onclick=()=>step(1)
$('fullscreen').onclick=fullscreen
$('restore').onclick=()=>clean(false)
$('clean').onclick=()=>clean(true)
$('plus').onclick=()=>active?.zoom(1.34)
$('minus').onclick=()=>active?.zoom(1/1.34)
$('reset').onclick=()=>active?.reset()
$('pixel').onclick=()=>pressed('pixel')?active?.reset():active?.pixels?.()
$('rotate').onclick=()=>active?.spin?.()
$('labels').onclick=()=>{toggle('labels');placeLabels()}
$('north').onclick=()=>active?.north?.()
$('aerial').onclick=()=>active?.top?.()
$('home').onclick=()=>go('model','all')
$('retry').onclick=()=>location.reload()
$('fallback').onclick=()=>go('print',current.thumb)
$('layers').onclick=()=>setOptions($('options').hidden)
document.addEventListener('pointerdown',e=>{
  if(!e.target.closest('#layerBar'))setOptions(false)
  reveal()
})
document.addEventListener('pointermove',reveal,{passive:true})
for(const id of ['trees','late','quality','city'])$(id).onclick=async()=>{
  const engine=instances.model
  if(!engine)return
  const val=toggle(id)
  try{
    if(id==='trees')$('quality').disabled=!val
    await engine[id](val)
  }catch{
    setPressed(id,!val);notice('该图层未能载入，请检查 assets 文件夹。')
  }
}
$('strip').addEventListener('wheel',e=>{
  const rail=$('strip')
  if(Math.abs(e.deltaX)>=Math.abs(e.deltaY)||rail.scrollWidth===rail.clientWidth)return
  e.preventDefault();rail.scrollLeft+=e.deltaY*(e.deltaMode===1?16:1)
},{passive:false})
window.addEventListener('keydown',e=>{
  if(e.ctrlKey||e.metaKey||e.altKey||e.isComposing||document.querySelector('dialog[open]'))return
  if(e.target?.matches('input,textarea,select'))return
  if((e.key===' '||e.key==='Enter')&&e.target?.matches('button,a')&&e.target.matches(':focus-visible'))return
  const key=e.key.toLowerCase()
  if(key==='escape'){setOptions(false);clean(false);active?.pause?.();return}
  if(e.repeat&&!['+','=','-','_'].includes(key))return
  if(key==='arrowright')step(1)
  else if(key==='arrowleft')step(-1)
  else if(key==='0')active?.reset()
  else if(key==='home')go('model','all')
  else if(key==='+'||key==='=')active?.zoom(1.23)
  else if(key==='-'||key==='_')active?.zoom(1/1.23)
  else if(key==='h')clean()
  else if(key==='l'&&mode!=='print')$('labels').click()
  else if(key==='g')openDialog('library')
  else if(key==='?'||key==='/')openDialog('help')
  else if(key==='f')fullscreen()
  else if(key===' '&&mode!=='print')active?.spin?.()
  else if(['1','2','3'].includes(key))modeButtons[Number(key)-1].click()
  else return
  e.preventDefault()
})
window.addEventListener('hashchange',hashGo)
window.addEventListener('resize',()=>{
  if(current){centerThumb(true);placeLabels();active?.resize?.()}
})
document.addEventListener('visibilitychange',()=>{if(document.hidden)active?.pause?.()})
hashGo()
