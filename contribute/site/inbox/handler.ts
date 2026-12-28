import {getStore} from '@netlify/blobs';
import {INBOX} from '../lib/intake';
import {check,input,json,pagesOrigin,problem,protection,type DB} from './shared';
import {addImage,receiptAction,start} from './receive';
import {identity,login,logout} from './identity';
import {review,view} from './review';

const anonymous=new Set(['start','photo','finish','status','withdraw']);
function cors(response:Response){
  response.headers.set('Access-Control-Allow-Origin',pagesOrigin);
  response.headers.set('Cross-Origin-Resource-Policy','cross-origin');
  response.headers.set('Vary','Origin');
  return response;
}
async function handle(db:DB,req:Request,ip:string,action:string,fromPages:boolean){
  const origin=req.headers.get('origin'),host=new URL(req.url).origin;
  if(req.method==='OPTIONS'){
    check(fromPages&&req.headers.get('access-control-request-method')==='POST',403);
    return new Response(null,{status:204,headers:{...protection,
      'Access-Control-Allow-Methods':'POST',
      'Access-Control-Allow-Headers':'Content-Type, X-Campus-Client, X-Campus-Receipt, X-Campus-Index, X-Campus-Part',
      'Access-Control-Max-Age':'600'}});
  }
  if(req.method==='GET'&&action==='ready'){
    await db.getMetadata('health');
    return json({service:'hz2-photo',version:2});
  }
  const same=(!origin||origin===host)&&!['cross-site','same-site'].includes(req.headers.get('sec-fetch-site')||'');
  if(req.method==='GET'&&action==='view'){
    check(same,403);
    return view(db,req);
  }
  check(req.headers.get('x-campus-client')==='web',403,'请在投稿页面完成操作。');
  if(req.method==='GET'&&action==='me'){
    check(same,403);
    return json((await identity(db,req)).info);
  }
  check(req.method==='POST',405);
  check(fromPages||(same&&origin===host),403,'请在投稿页面完成操作。');
  if(action==='photo')return addImage(db,req);
  const body=await input(req,action==='start'?24576:4096);
  if(action==='start')return start(db,ip,body);
  if(anonymous.has(action))return receiptAction(db,action,body);
  if(action==='login')return login(db,ip,body);
  if(action==='logout')return logout(db,req);
  return review(db,req,ip,action,body);
}
export async function run(db:DB,req:Request,ip:string){
  const path=new URL(req.url).pathname;
  const action=/^\/api\/([a-z]+)$/.exec(path)?.[1]??'';
  const guest=anonymous.has(action)&&req.headers.get('origin')===pagesOrigin;
  let response:Response;
  try{
    check(action,404);
    response=await handle(db,req,ip,action,guest);
  }catch(error){response=problem(error)}
  return guest?cors(response):response;
}
export function storeFor(host:string,deploy:string){
  const primary=new URL(INBOX).hostname;
  if(host===primary)return 'hz2-campus-v1';
  if(/^[a-z0-9]{20,40}$/.test(deploy)&&host===deploy+'--'+primary)return 'hz2-qa-'+deploy;
  return null;
}
export default async function handler(req:Request,context:{ip:string;deploy:{id:string}}){
  const name=storeFor(new URL(req.url).hostname,context.deploy.id);
  if(!name)return json({error:'请从校园投稿页进入。'},404);
  try{
    return await run(getStore({name,consistency:'strong'}),req,context.ip||'shared');
  }catch(e){return problem(e)}
}
export const config={path:'/api/*'};
