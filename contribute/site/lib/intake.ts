export const SITE = 'https://hez-binjiang-photo.scentedwatermelon4.chatgpt.site';
export const INBOX = 'https://hz2-binjiang-inbox.netlify.app';
export const PART_BYTES = 3 * 1024 * 1024;
// Legacy receipts never contained a digit 1. Preserve the 6 × 4 display.
export const isNewReceipt=(s:string)=>/^1[A-HJ-NP-Z2-9]{23}$/.test(s);
export const isReceipt=(s:string)=>isNewReceipt(s)||/^[A-HJ-NP-Z2-9]{24}$/.test(s);
export const GATE = 'https://loughshinny102.github.io/HZ2-Binjiang/contribute/';
export const SIM = 'https://github.com/hsjv-Chai/hez-simulator';
export const MODEL = 'https://github.com/Loughshinny102/HZ2-Binjiang';
export const GITHUB_UPLOAD = MODEL + '/issues/new?template=campus-photo.yml';
export const LIMIT = 9;
export const MAX_BYTES = 8 * 1024 * 1024;
export const POLICY = '2026-12-a';
export const INBOX_POLICY = '2026-12-b';
export const STEPS = {
  pending: '已投稿', checking: '待复核', accepted: '已采纳', modeled: '已完成', declined: '未采用'
} as const;
export const stages = Object.keys(STEPS) as Stage[];
export type Stage = keyof typeof STEPS;
export const DIRECTIONS = ['北','东北','东','东南','南','西南','西','西北','不确定'] as const;
export type Direction = typeof DIRECTIONS[number];
export type Point = {x:number;y:number};
export type Place = Point & {id:string;name:string;group:string;aliases?:string[]};
// The picture digest and its location travel in the same manifest entry.
// Submissions from the original client only have a batch-level location.
export type PhotoLocation={place:string;other:string;target:Target};
export type PhotoMeta = {w:number;h:number;bytes:number;sha:string;videoSec?:number;location?:PhotoLocation};
// pin is a photographer's position on the legacy drawing. target is the
// photographed subject, in the joint Blender model's east/north/up metres.
export type Target = {
  frame:'bj31'; kind:'map'|'model'|'room'|'manual';
  x:number; y:number; z:number|null; part:string; area?:string;
  // Optional virtual viewer origin to recover the visible side of the surface.
  // This is in the model frame and never read from image or device metadata.
  virtualEye?:[number,number,number];
};
export type Details = {
  place:string; other:string; pin: Point|null; target?:Target; direction:Direction; taken:string;
  note:string; credit:string; permit:'model'|'publish'; attest:true; policy:string
};
export type Track = {stage:Stage;at:number};
export type Progress = {id:string;count:number;stage:Stage;created:number;updated:number;timeline:Track[]};
export type Batch = Progress & {details:Details;manifest:PhotoMeta[]};
export type Team = {label:string;code:string;created:number};
export type Reviewer = {role:'owner'|'reviewer'|'invited'|'visitor'|'signedout';code?:string};

export function dayInChina(time=Date.now()) {
  return new Date(time+8*3600*1000).toISOString().slice(0,10);
}
// Leave the empty value and original calendar precision intact for older ZIPs.
export const RECENT = '近期照片';
export const UNDATED_OLD = '旧照片';
export function validTaken(day:string) {
  if(day===''||day===RECENT||day===UNDATED_OLD) return true;
  if(!/^\d{4}(-\d{2}){0,2}$/.test(day))return false;
  const full=day+(day.length===4?'-01-01':day.length===7?'-01':'');
  const t=new Date(full+'T00:00:00Z');
  return Number.isFinite(t.getTime()) && t.toISOString().slice(0,10)===full &&
    full>='1900-01-01' && full<=dayInChina();
}
export function readable(time:number) {
  return new Date(time+8*3600*1000).toISOString().slice(0,16).replace('T',' ');
}
export function seconds(t:number) {
  return Math.floor(t/60)+'′ '+(t%60).toFixed(1).padStart(4,'0')+'″';
}
export function tidy(v:string) {return v.toUpperCase().replace(/[\s-]/g,'')}
export function formatted(v:string){return tidy(v).match(/.{1,4}/g)?.join('-') || ''}
export function bytes(n:number) {
  return n<1048576?Math.max(1,Math.round(n/1024))+' KB':(n/1048576).toFixed(1)+' MB';
}
export async function digest(data:ArrayBuffer) {
  const h=await crypto.subtle.digest('SHA-256',data);
  return Array.from(new Uint8Array(h),x=>x.toString(16).padStart(2,'0')).join('');
}
