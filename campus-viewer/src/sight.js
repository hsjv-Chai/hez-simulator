import { gunzipSync } from 'three/addons/libs/fflate.module.js'

export function makeSight({minX,minZ,pitch,cols,rows,packed}){
  const bins=gunzipSync(Uint8Array.from(atob(packed),s=>s.charCodeAt(0)))
  function height(x,z){
    x=Math.round((x-minX)/pitch);z=Math.round((z-minZ)/pitch)
    return x<0||x>=cols||z<0||z>=rows?0:bins[z*cols+x]*.25
  }
  function visible(eye,target){
    const x=target[0],y=target[1],z=target[2]
    const dx=eye[0]-x,dy=eye[1]-y,dz=eye[2]-z
    const distance=Math.hypot(dx,dz)
    if(eye[1]>120||distance<8)return true
    if(eye[1]<9&&distance>127)return false
    const steps=Math.ceil(distance/.9)
    let blocked=0
    for(let i=3;i<steps-2;i++){
      const t=i/steps,level=y+t*dy
      if(level>54&&dy>0)break
      if(level+1<height(x+t*dx,z+t*dz)){
        if(++blocked>2)return false
      }else blocked=0
    }
    return true
  }
  return {height,visible}
}
