import { buildSync } from 'esbuild'
import {roofs} from './roofs.mjs'
import { mkdirSync,readFileSync,writeFileSync,copyFileSync,existsSync,statSync } from 'node:fs'
import { dirname,resolve } from 'node:path'
import { fileURLToPath } from 'node:url'
import { gunzipSync } from 'node:zlib'
import { strict as assert } from 'node:assert'

const here=dirname(fileURLToPath(import.meta.url))
const root=resolve(here,'..')
const original=resolve(root,'Campus-3D')
const work=resolve(root,'.test/campus-viewer')
const out=resolve(root,'滨江校区·离线查看器')
const source=(file)=>readFileSync(resolve(here,'src',file),'utf8')
const preview=process.argv.includes('--preview')
const fast=process.argv.includes('--code-only')
const db=JSON.parse(readFileSync(resolve(original,'viewer/catalog.js'),'utf8').split('window.SURVEY=')[1])
const cams=JSON.parse(readFileSync(resolve(work,'render/cameras.json')))
for(const dir of ['assets/pano','assets/prints','assets/thumbs','assets/licenses'])
  mkdirSync(resolve(out,dir),{recursive:true})
const extra={gate:'entry',spring:'stage',wall:'curtain',office:'arcade',zy:'main',xw:'class',library:'square',bell:'bell',lab:'dorm',splash:'drop',lake:'lake',hall:'hall',gym:'gym',court:'court',track:'sport',east:'eastend',swim:'pool',academy:'tower',res1:'dorm2',res2:'north',dining:'north',bridge:'western',arch:'arch',all:'hero'}
const places=db.places.map((row,i)=>({
  id:row[0],name:i?row[1]:'校园全貌',zone:db.sectors[row[2]],thumb:extra[row[0]],raw:row.slice(0,9),note:row.at(-1),
  pos:[row[3]*db.scale,row[5]*db.scale,-row[4]*db.scale]
}))
const lookup=Object.fromEntries(places.map(x=>[x.id,x]))
function copy(file,dest){
  if(fast)return
  const src=resolve(original,file),to=resolve(out,'assets',dest)
  if(!existsSync(to)||statSync(to).size!==statSync(src).size||statSync(to).mtimeMs<statSync(src).mtimeMs)copyFileSync(src,to)
}
const shots=[...db.album.filter(([id])=>!id.startsWith('scan-')),['plan','正射总图','all','全校'],...db.matches]
const prints=shots.map(([id,name,place,z])=>{
 const img=readFileSync(resolve(original,'renders',id+'.png'))
 const width=img.readUInt32BE(16),height=img.readUInt32BE(20)
 assert(width>=2304&&height>=1215&&cams[id])
 copy('renders/'+id+'.png','prints/'+id+'.png')
 copy('viewer/thumbs/'+id+'.jpg','thumbs/'+id+'.jpg')
 return {id,name,zone:z||lookup[place].zone,place,thumb:id,width,height}
})
assert.equal(prints.length,45)
const keys=[
  // Camera name, title, map destination, initial yaw / pitch / horizontal FOV, available links
  ['garden','校园鸟瞰','all',27,-35,106,['lake','onfield','stage','court','bell','entry','hall','class','drop']],
  ['entry','南门外','gate',-20,1,79,['stage']],
  ['stage','涌泉池','spring',-58,3,82,['entry','garden']],
  ['class','林荫走廊','xw',-66,11,88,['bell','court']],
  ['bell','赤子广场','bell',-76,5,89,['class','court']],
  ['drop','水滴雕塑','splash',-59,-10,90,['lake','hall']],
  ['lake','碎心湖','lake',24,-6,89,['drop','hall']],
  ['hall','箴华音乐厅','hall',-41,-20,90,['lake','drop','garden','class']],
  ['court','风雨球场','court',24,5,95,['onfield','bell']],
  ['onfield','田径场','track',-16,6,86,['court','garden']]
]
// Keep only codec headers and compressed image data in the local texture. Blender
// writes session-specific comments (including a machine path) before the JPEG scan.
function panoJPEG(file){
  const raw=readFileSync(file)
  assert.equal(raw.readUInt16BE(0),0xffd8)
  assert.equal(raw.readUInt16BE(raw.length-2),0xffd9)
  let p=2,width=0,height=0
  const blocks=[raw.subarray(0,2)]
  while(p<raw.length-4){
    const tag=raw.readUInt16BE(p)
    if(tag===0xffda)break
    if(tag===0xffc0||tag===0xffc2){
      width=raw.readUInt16BE(p+7);height=raw.readUInt16BE(p+5)
    }
    const n=raw.readUInt16BE(p+2)+2
    assert(n>=4&&p+n<raw.length)
    if(tag!==0xfffe)blocks.push(raw.subarray(p,p+n))
    p+=n
  }
  blocks.push(raw.subarray(p))
  assert.equal(width,height*2)
  return {width,buf:Buffer.concat(blocks)}
}
const panoramas=keys.map(([id,name,place,yaw,pitch,fov,links])=>{
 const file=resolve(work,'render',id+'.jpg')
 const has=existsSync(file)&&statSync(file).size>512000
 if(!preview&&!has)throw Error('尚未生成 '+id)
 const actual=has?file:resolve(work,'check',id+'.jpg')
 const {width,buf}=panoJPEG(actual)
 assert(preview||width===8192)
 const dest=resolve(out,'assets/pano/'+id+'.js')
 if(!fast||!existsSync(dest))writeFileSync(dest,'window.CAMPUS_PANO_'+id+'="'+buf.toString('base64')+'";\n')
 return {id,name,place,zone:lookup[place].zone,thumb:id,yaw,pitch,fov,pos:cams[id].pos,links,width}
})
const data={places,prints,panoramas,scale:db.scale,daylight:db.daylight,roofs:roofs(readFileSync(resolve(original,'滨江校区.glb')))}
if(!fast){
  for(const [file,glb] of [['mesh','滨江校区.glb'],['district','reference/街区环境.glb']]){
    const js='viewer/'+file+'.js'
    const packed=readFileSync(resolve(original,js),'utf8').split('"')[1]
    assert(gunzipSync(Buffer.from(packed,'base64')).equals(readFileSync(resolve(original,glb))))
    copy(js,file+'.js')
  }
  const gz=readFileSync(resolve(work,'render/native.gz'))
  writeFileSync(resolve(out,'assets/native.js'),'window.CAMPUS_NATIVE="'+gz.toString('base64')+'";\n')
  for(const k of ['Three.LICENSE.txt','fflate.LICENSE.txt'])copy('viewer/'+k,'licenses/'+k)
  for(const k of ['osm-local.json','osm-district.json'])copy('reference/'+k,'licenses/'+k)
  copy('textures/credits.json','licenses/credits.json')
}
const bundle=buildSync({entryPoints:[resolve(here,'src/app.js')],bundle:true,format:'iife',target:'es2020',charset:'utf8',minify:true,legalComments:'eof',write:false})
const text=bundle.outputFiles[0].text
const html=source('index.html').replace('/*CSS*/',()=>source('style.css')).replace('/*CODE*/',()=>
  ('const CAMPUS='+JSON.stringify(data)+';\n'+text).replaceAll(/<\/script/gi,'<\\/script'))
writeFileSync(resolve(out,'打开校园.html'),html)
copyFileSync(resolve(here,'使用说明.txt'),resolve(out,'使用说明.txt'))
console.log('Built',places.length,'locations,',prints.length,'lossless PNGs,',panoramas.filter(x=>x.width===8192).length,'high resolution panoramas')
