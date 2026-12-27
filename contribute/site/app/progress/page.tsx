'use client';
import {useState,useEffect} from 'react';
import { Search, Trash2 } from 'lucide-react';
import {Header, Alert, api, Dialog, localCodes, report, Steps} from '../Common';
import {type Progress, formatted, tidy} from '@/lib/intake';

export default function Page(){
 const [value,write]=useState('');
 const [entries,setEntries]=useState<string[]>([]);
 const [problem,show]=useState('');
 const [busy,lock]=useState(false);
 const [removed,deleted]=useState(false);
 const [check,confirm]=useState(false);
 const [record,set]=useState<Progress|null>(null);
 useEffect(()=>{setEntries(localCodes())},[]);
 function forget(v:string){
   const list=entries.filter(k=>k!==v);setEntries(list);
   try{localStorage.setItem('hz.receipts',JSON.stringify(list))}catch{}
 }
 async function find(receipt:string){
   if(busy)return;
   const code=tidy(receipt);
   set(null);deleted(false);show('');write(formatted(code));
   if(!/^[A-HJ-NP-Z2-9]{24}$/.test(code)){show('请填写完整的 24 位回执码，连字符可以省略。');return}
   lock(true);
   try{set(await api<Progress>('status',{receipt:code}))}
   catch(e){show(report(e))}finally{lock(false)}
 }
 async function withdraw(){
   if(busy||!record)return;
   lock(true);show('');
   try{
    await api('withdraw',{receipt:tidy(value)});
    forget(tidy(value));set(null);deleted(true);write('');
   }catch(e){show(report(e))}finally{confirm(false);lock(false)}
 }
 return <><Header back/><main className="narrow sheet lookup">
  <div className="postmark"><img src="/structure/gate-light.svg" alt="南门结构线图"/></div><h1>投稿进度</h1>
  <p className="muted">凭回执查询或撤回。这里不展示照片。</p>
  <form onSubmit={e=>{e.preventDefault();void find(value)}}>
   <label className="field-label offscreen" htmlFor="receipt">回执码</label>
   <input id="receipt" required type="text" placeholder="填写或粘贴 24 位回执码" value={value} disabled={busy} maxLength={45} autoCapitalize="characters" autoComplete="off" spellCheck={false}
     onChange={e=>{write(e.target.value);set(null);show('');deleted(false)}}/>
   <button type="submit" className="button primary wide" disabled={busy}><Search/>查询</button>
  </form>
  <Alert text={problem}/>
  {removed&&<div className="notice" role="status">已撤回。服务器上的这组投稿和照片副本已删除。</div>}
  {record&&<div className="results" aria-live="polite">
    <Steps entry={record}/>
    <button type="button" className="text destructive" disabled={busy} onClick={()=>confirm(true)}>撤回这组投稿</button>
  </div>}
  {entries.length>0&&<section className="local">
    <h2>此浏览器记住的回执</h2>
    {entries.map(r=><div key={r}>
     <button type="button" className="text" disabled={busy} onClick={()=>find(r)}>查询尾号 {r.slice(-6)}</button>
     <button type="button" className="icon" aria-label={'清除本地尾号 '+r.slice(-6)+' 的回执'} disabled={busy} onClick={()=>forget(r)}><Trash2/></button>
    </div>)}
    <p className="small">移除本机回执不会撤回投稿。请先在其他地方保存好回执码。</p>
  </section>}
  {check&&<Dialog title="撤回这组投稿？" onClose={()=>confirm(false)}><div className="guide">
   <p>将删除投稿记录及线上 {record?.count} 张图片副本，之后无法恢复。已分享的公开副本、已完成的模型修改或已下载的文件无法自动收回。</p>
   <div className="flex"><button type="button" className="button outline" onClick={()=>confirm(false)}>返回</button><button type="button" className="button danger" disabled={busy} onClick={withdraw}>确认撤回</button></div>
  </div></Dialog>}
 </main></>
}