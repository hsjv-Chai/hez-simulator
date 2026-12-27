import {z} from 'zod';
import places from './places.json';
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
const photo=z.object({
  bytes:z.number().int().min(200).max(MAX_BYTES),
  w:z.number().int().min(1).max(4096),h:z.number().int().min(1).max(4096),
  sha:z.string().regex(/^[a-f0-9]{64}$/),videoSec:z.number().finite().min(0).max(86400).optional()
}).strict();
const form=z.object({
  place:z.string().max(48).refine(s=>s==='other'||(places as Place[]).some(v=>v.id===s)),
  other:clean(50),pin:z.object({x:coord,y:coord}).strict().nullable(),
  direction:z.enum(DIRECTIONS),taken:z.string().max(10).refine(validTaken),note:clean(480),
  credit:clean(22),permit:z.enum(['model','publish']),attest:z.literal(true),policy:z.literal(POLICY)
}).strict().refine(x=>x.place==='other'?!!x.other:!x.other);
export const submission=z.object({details:form,manifest:z.array(photo).min(1).max(LIMIT)}).strict();
