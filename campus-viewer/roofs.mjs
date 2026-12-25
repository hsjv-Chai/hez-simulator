import {Matrix4,Vector3,Quaternion} from 'three'
import {gzipSync} from 'node:zlib'

// Rasterize roof heights once at packaging time. A few hundred integer lookups can
// reject pins hidden by a building, without stalling a moving camera for raycasts.
export function roofs(glb){
 const pitch=.65,minX=-250,minZ=-253,cols=830,rows=400
 const bins=new Uint8Array(rows*cols)
 const length=glb.readUInt32LE(12)
 const data=JSON.parse(glb.toString('utf8',20,20+length))
 const arrays=data.accessors.map(a=>{
   const offset=glb.byteOffset+length+28+data.bufferViews[a.bufferView].byteOffset+(a.byteOffset||0)
   const Type={5125:Uint32Array,5123:Uint16Array,5126:Float32Array,5121:Uint8Array}[a.componentType]
   return new Type(glb.buffer,offset,a.count*({SCALAR:1,VEC2:2,VEC3:3,VEC4:4}[a.type]))
 })
 const a=new Vector3(),b=new Vector3(),c=new Vector3()
 function roof(i,parent){
   const node=data.nodes[i]
   const group=node.extras?.zone
   if(group&&/^(08 |09 小品|11 |13 )/.test(group))return
   const world=new Matrix4().compose(new Vector3(...(node.translation||[0,0,0])),new Quaternion(...(node.rotation||[0,0,0,1])),new Vector3(...(node.scale||[1,1,1]))).premultiply(parent)
   node.children?.forEach(k=>roof(k,world))
   if(node.mesh==null)return
   for(const part of data.meshes[node.mesh].primitives){
     const pos=arrays[part.attributes.POSITION],indices=arrays[part.indices]
     for(let i=0;i<indices.length;i+=3){
       a.fromArray(pos,indices[i]*3).applyMatrix4(world)
       b.fromArray(pos,indices[i+1]*3).applyMatrix4(world)
       c.fromArray(pos,indices[i+2]*3).applyMatrix4(world)
       if(Math.max(a.y,b.y,c.y)<3.25)continue
       const ux=b.x-a.x,uz=b.z-a.z,vx=c.x-a.x,vz=c.z-a.z
       const det=ux*vz-uz*vx
       if(Math.abs(det)<.09)continue
       const x0=Math.max(0,Math.ceil((Math.min(a.x,b.x,c.x)-minX)/pitch)),x1=Math.min(cols-1,Math.floor((Math.max(a.x,b.x,c.x)-minX)/pitch))
       const z0=Math.max(0,Math.ceil((Math.min(a.z,b.z,c.z)-minZ)/pitch)),z1=Math.min(rows-1,Math.floor((Math.max(a.z,b.z,c.z)-minZ)/pitch))
       for(let z=z0;z<=z1;z++)for(let x=x0;x<=x1;x++){
         const dx=minX+x*pitch-a.x,dz=minZ+z*pitch-a.z
         const w1=(dx*vz-dz*vx)/det,w2=(ux*dz-uz*dx)/det
         if(w1<0||w2<0||w1+w2>1)continue
         const h=Math.round(4*(a.y+w1*(b.y-a.y)+w2*(c.y-a.y)))
         bins[z*cols+x]=Math.max(bins[z*cols+x],Math.min(255,h))
       }
     }
   }
 }
 for(const k of data.scenes[0].nodes)roof(k,new Matrix4())
 return {minX,minZ,cols,rows,pitch,packed:gzipSync(bins,{level:8}).toString('base64')}
}
