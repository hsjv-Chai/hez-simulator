import {z} from 'zod';
import places from './places.json';
import {validLocation} from './location';
import { DIRECTIONS, LIMIT, MAX_BYTES, POLICY, stages, tidy, validTaken, type Stage, type Place } from './intake';
export const types={
  id:z.string().regex(/^[A-HJ-NP-Z2-9]{12}$/),
  code:z.string().max(45).transform(tidy).pipe(z.string().regex(/^[A-HJ-NP-Z2-9]{24}$/)),
  grant:z.string().max(32).transform(tidy).pipe(z.string().regex(/^[A-HJ-NP-Z2-9]{12}$/)),
  slot:z.number().int().min(0).max(LIMIT-1),
  stage:z.enum(stages as [Stage,...Stage[]])
};
const coord=z.number().min(0).max(1);
export const clean=(n:number)=>z.string().trim().max(n).refine(s=>!/[\x00-\x08\x0b\x0c\x0e-\x1f\x7f\u202a-\u202e\u2066-\u2069]/.test(s));
const virtualAxis=z.number().finite().min(-1800).max(1800);
const target=z.object({
  frame:z.literal('bj31'),kind:z.enum(['map','model','room','manual']),
  x:z.number().finite().min(-249).max(291), y:z.number().finite().min(-19).max(281),
  z:z.number().finite().min(-20).max(120).nullable(),part:clean(60),
  area:z.string().regex(/^[a-z][a-z0-9-]{1,46}$/).optional(),
  virtualEye:z.tuple([virtualAxis,virtualAxis,virtualAxis]).optional()
}).strict();
const place=z.string().max(48).refine(s=>s==='other'||s==='grounds'||(places as Place[]).some(v=>v.id===s));
const location=z.object({place,other:clean(50),target}).strict().refine(validLocation);
const photo=z.object({
  bytes:z.number().int().min(200).max(MAX_BYTES),
  w:z.number().int().min(1).max(4096),h:z.number().int().min(1).max(4096),
  sha:z.string().regex(/^[a-f0-9]{64}$/),videoSec:z.number().finite().min(0).max(86400).optional(),
  location:location.optional()
}).strict();
const form=(policy:string)=>z.object({
  place,
  other:clean(50),target:target.optional(),pin:z.object({x:coord,y:coord}).strict().nullable(),
  direction:z.enum(DIRECTIONS),taken:z.string().max(10).refine(validTaken),note:clean(480),
  credit:clean(22),permit:z.enum(['model','publish']),attest:z.literal(true),policy:z.literal(policy)
}).strict().refine(validLocation);
export const submissionFor=(policy:string)=>z.object({details:form(policy),manifest:z.array(photo).min(1).max(LIMIT)}).strict()
 .refine(({manifest})=>manifest.every(p=>!!p.location)||manifest.every(p=>!p.location))
 .transform(({details,manifest})=>{
   const first=manifest[0].location;
   return {details:first?{...details,...first,pin:null}:details,manifest};
 });
export const submission=submissionFor(POLICY);
