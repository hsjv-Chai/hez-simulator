import { zipSync,unzipSync,strToU8,strFromU8 } from 'fflate';
import { MAX_BYTES,LIMIT,digest,type PhotoMeta,type Details } from '../lib/intake';
import {positionRecord} from '../lib/location';
import { submission } from '../lib/form';
import { validateJpeg } from '../lib/jpeg';

const legacy='HZ2-photo-draft-1',version='HZ2-photo-draft-2';
const filename = (i:number)=>'photo-'+(i+1)+'.jpg';
const invalid = '投稿包无法读取。请用本页保存的原始 ZIP，或重新选图。';

export async function makeDraft(pics:{blob:Blob}[],details:Details,manifest:PhotoMeta[],place:string) {
 const d=details;
 const rule=d.permit==='publish'?'允许审核后在项目网站、仓库和说明中展示，可裁切或标注。':'仅供项目内部参考，不公开照片。';
 const docs:Record<string,Uint8Array>={
   'draft.json':strToU8(JSON.stringify({version,details,manifest},null,2)),
   'README.txt':strToU8(['杭二滨江 · 照片投稿包','请回到投稿页，点“备用”导入此包并确认提交。',
    d.target?positionRecord(d):place,'拍摄时间　'+(d.taken||'不确定'),'镜头朝向　'+d.direction,'署名　'+(d.credit||'匿名'),
    '说明　'+d.note,rule,...(d.pin?['旧机位按 campus.svg 归一化，原点左上，x 向东，y 向南。']:[]),'照片顺序、校验值和授权选择记录在 draft.json。'].join('\r\n'))
 };
 for(const [i,p] of pics.entries()) docs[filename(i)]=new Uint8Array(await p.blob.arrayBuffer());
 const out=zipSync(docs,{level:0});
 return new File([out as BlobPart],'杭二投稿-'+new Date().toISOString().slice(0,10)+'.zip',{type:'application/zip'});
}
export function downloadDraft(file:File){
 const u=URL.createObjectURL(file);
 const a=document.createElement('a');a.href=u;a.download=file.name;
 document.body.appendChild(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(u),60000);
}

export async function readDraft(f:File) {
 try {
   if(f.size<100 || f.size>LIMIT*MAX_BYTES+50000)throw Error();
   const seen=new Set<string>();
   const files=unzipSync(new Uint8Array(await f.arrayBuffer()),{filter(e){
     const n=e.name;
     if(seen.has(n)||!(/^(draft\.json|README\.txt|photo-[1-9]\.jpg)$/.test(n)) ||
      e.compression!==0 || e.originalSize!==e.size || e.size>(n.endsWith('.jpg')?MAX_BYTES:20000))throw Error();
     seen.add(n);return true;
   }});
   const raw=JSON.parse(strFromU8(files['draft.json']));
   if(raw.version!==version&&raw.version!==legacy)throw Error();
   const {details,manifest}=submission.parse({details:raw.details,manifest:raw.manifest});
   if(seen.size!==manifest.length+2||new Set(manifest.map(m=>m.sha)).size!==manifest.length)throw Error();
   const pics=[];
   for(const [i,m] of manifest.entries()){
     const data=files[filename(i)];
     const blob=new Blob([data as BlobPart],{type:'image/jpeg'});
     if(data.length!==m.bytes||!validateJpeg(data,m.w,m.h)||await digest(await blob.arrayBuffer())!==m.sha)throw Error();
     pics.push({blob,width:m.w,height:m.h,videoSec:m.videoSec,sha:m.sha});
   }
   return {pics,details};
 }catch{throw new Error(invalid)}
}
