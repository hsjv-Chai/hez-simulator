import * as T from 'three'

// Runtime-only index lists. The shared vertex buffers and source files remain untouched.
// Long edges and silhouettes survive. Small faces return at rest and in close views.
function motionIndex(geo,spray) {
  const index=geo.index.array
  if(!spray&&index.length<720)return null
  const pos=geo.attributes.position.array
  const kept=new index.constructor(index.length)
  let out=0
  if(spray) {
    // Clusters in the existing portable model use a solid 12-triangle centre and
    // 15 folded (trees) or 8 to 10 flat (shrubs) card groups around it.
    const group=({2880:72,256:32,168:28,270:30})[index.length/3]
    if(!group)return null
    const per=group===72?4:2
    for(let t=0;t<index.length;t+=3){
      const face=(t/3)%group
      if(face>=12&&(Math.floor((face-12)/per)%3)!==0)continue
      kept[out++]=index[t];kept[out++]=index[t+1];kept[out++]=index[t+2]
    }
  }else{
    for(let t=0;t<index.length;t+=3){
      const a=3*index[t],b=3*index[t+1],c=3*index[t+2]
      const ux=pos[b]-pos[a],uy=pos[b+1]-pos[a+1],uz=pos[b+2]-pos[a+2]
      const vx=pos[c]-pos[a],vy=pos[c+1]-pos[a+1],vz=pos[c+2]-pos[a+2]
      const xx=uy*vz-uz*vy,yy=uz*vx-ux*vz,zz=ux*vy-uy*vx
      if(xx*xx+yy*yy+zz*zz<.00042 && ux*ux+uy*uy+uz*uz<.53 && vx*vx+vy*vy+vz*vz<.53)continue
      kept[out++]=index[t];kept[out++]=index[t+1];kept[out++]=index[t+2]
    }
    if(!out||out>index.length*.86)return null
  }
  const g=new T.BufferGeometry()
  for(const [key,val]of Object.entries(geo.attributes))g.setAttribute(key,val)
  g.setIndex(new T.BufferAttribute(kept.slice(0,out),1))
  g.boundingSphere=geo.boundingSphere
  g.boundingBox=geo.boundingBox
  return g
}
export function prepareBatches(groups){
  const result=[]
  for(const group of groups)for(const object of group.children){
    if(!object.isMesh)continue
    const original=object.geometry
    if(!original.boundingSphere)original.computeBoundingSphere()
    const reduced=motionIndex(original,object.material.alphaTest>0)
    const dynamic=object.isInstancedMesh&&object.count>=3
    if(!dynamic&&!reduced)continue
    let transforms,spheres
    if(dynamic){
      transforms=object.instanceMatrix.array.slice()
      object.instanceMatrix.setUsage(T.DynamicDrawUsage)
      const mat=new T.Matrix4()
      spheres=Array.from({length:object.count},(_,i)=>original.boundingSphere.clone().applyMatrix4(mat.fromArray(transforms,i*16)))
    }
    result.push({object,original,reduced,transforms,spheres,all:true})
  }
  return result
}
const frustum=new T.Frustum(),combo=new T.Matrix4()
export function updateBatches(list,camera,fullPass,quick){
  frustum.setFromProjectionMatrix(combo.multiplyMatrices(camera.projectionMatrix,camera.matrixWorldInverse))
  for(const entry of list){
    const {object,original,reduced,transforms,spheres}=entry
    if(!object.parent.visible)continue
    if(reduced)object.geometry=quick?reduced:original
    if(!spheres)continue
    const m=object.instanceMatrix
    if(fullPass){
      if(!entry.all){m.array.set(transforms);m.needsUpdate=true;object.count=spheres.length;entry.all=true}
      continue
    }
    let n=0
    for(let i=0;i<spheres.length;i++){
      if(!frustum.intersectsSphere(spheres[i]))continue
      if(n!==i||!entry.all)m.array.set(transforms.subarray(i*16,i*16+16),n*16)
      n++
    }
    if(n!==spheres.length||!entry.all)m.needsUpdate=true
    entry.all=n===spheres.length
    object.count=n
  }
}
