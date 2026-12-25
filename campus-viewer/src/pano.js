import { gestures,clamp,rad,reduceMotion } from './gestures.js'
import { readLocal } from './assets.js'
const vertex=`#version 300 es
out vec2 plane;
void main(){
  vec2 p=vec2(float((gl_VertexID<<1)&2),float(gl_VertexID&2));
  plane=p*2.-1.;
  gl_Position=vec4(plane,0.,1.);
}`
const fragment=`#version 300 es
precision highp float;
in vec2 plane;
uniform sampler2D pano;
uniform vec2 halfView;
uniform mat3 axes;
out vec4 outColor;
void main(){
  vec3 ray=normalize(axes*vec3(plane*halfView,1.));
  vec2 uv=vec2(.5+atan(ray.x,-ray.z)*.15915494309189535,.5-asin(clamp(ray.y,-1.,1.))*.31830988618379067);
  // Wrap around the rear meridian without accidentally using the coarsest mip.
  vec2 dx=dFdx(uv), dy=dFdy(uv);
  dx.x-=round(dx.x);dy.x-=round(dy.x);
  outColor=textureGrad(pano,uv,dx,dy);
}`
function compile(gl,type,source){
  const code=gl.createShader(type)
  gl.shaderSource(code,source);gl.compileShader(code)
  if(!gl.getShaderParameter(code,gl.COMPILE_STATUS))throw Error(gl.getShaderInfoLog(code))
  return code
}
async function bitmap(encoded,maxSize) {
  let bytes
  if(Uint8Array.fromBase64)bytes=Uint8Array.fromBase64(encoded)
  else {
    const raw=atob(encoded);bytes=new Uint8Array(raw.length)
    for(let i=0;i<bytes.length;i++) bytes[i]=raw.charCodeAt(i)
  }
  const blob=new Blob([bytes],{type:'image/jpeg'})
  const image=await createImageBitmap(blob,{colorSpaceConversion:'none'})
  if(image.width<=maxSize)return image
  image.close()
  return createImageBitmap(blob,{resizeWidth:maxSize,resizeHeight:maxSize/2,resizeQuality:'high'})
}
export function createPano(host,update,fail){
  const canvas=document.createElement('canvas')
  canvas.setAttribute('aria-label','拖动环视，滚轮缩放')
  const gl=canvas.getContext('webgl2',{alpha:false,depth:false,antialias:false,stencil:false,preserveDrawingBuffer:false})
  if(!gl)throw Error('此浏览器未启用 WebGL 2')
  host.replaceChildren(canvas)
  const program=gl.createProgram()
  gl.attachShader(program,compile(gl,gl.VERTEX_SHADER,vertex))
  gl.attachShader(program,compile(gl,gl.FRAGMENT_SHADER,fragment))
  gl.linkProgram(program)
  if(!gl.getProgramParameter(program,gl.LINK_STATUS))throw Error(gl.getProgramInfoLog(program))
  gl.useProgram(program)
  const fovLoc=gl.getUniformLocation(program,'halfView'),axesLoc=gl.getUniformLocation(program,'axes')
  const maxSize=gl.getParameter(gl.MAX_TEXTURE_SIZE)
  const texture=gl.createTexture()
  gl.bindTexture(gl.TEXTURE_2D,texture)
  gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_S,gl.REPEAT)
  gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE)
  gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR_MIPMAP_LINEAR)
  gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,gl.LINEAR)
  gl.pixelStorei(gl.UNPACK_COLORSPACE_CONVERSION_WEBGL,gl.NONE)
  let width=0,height=0,yaw=0,pitch=0,hf=94,xFov=1,yFov=1,active=false,current=null,shown=null,token=0
  let frame=0,last=0,velocityX=0,velocityY=0,lastMove=0,spinning=false,inertia=false
  const axes=new Float32Array(9)
  const pending=new Map()
  const refresh=()=>{if(active&&!frame&&shown===current)frame=requestAnimationFrame(draw)}
  function stop(){
    inertia=false;velocityX=velocityY=0;lastMove=0;spinning=false
  }
  function resize(){
    if(!active)return
    width=Math.max(1,host.clientWidth);height=Math.max(1,host.clientHeight)
    const dpr=Math.min(devicePixelRatio||1,2.15,Math.sqrt(6100000/(width*height)))
    const w=Math.round(width*dpr),h=Math.round(height*dpr)
    if(canvas.width!==w||canvas.height!==h){
      canvas.width=w;canvas.height=h;gl.viewport(0,0,w,h)
    }
    refresh()
  }
  function draw(time){
    frame=0
    if(!active||shown!==current)return
    const dt=Math.min(38,time-last||16.7)
    last=time
    if(inertia){
      const decay=Math.exp(-dt/124)
      yaw+=velocityX*dt;pitch+=velocityY*dt
      velocityX*=decay;velocityY*=decay
      if(Math.abs(velocityX)+Math.abs(velocityY)<.0008)inertia=false
    }
    if(spinning)yaw+=.0045*dt
    pitch=clamp(pitch,-88.9,88.9)
    yaw=(yaw+540)%360-180
    const s=Math.sin(yaw*rad),c=Math.cos(yaw*rad),u=Math.sin(pitch*rad),v=Math.cos(pitch*rad)
    const aspect=width/height
    xFov=Math.tan(hf*rad/2)*Math.min(1,aspect/1.24)
    yFov=xFov/aspect
    axes.set([c,0,s,-u*s,v,u*c,v*s,u,-v*c])
    gl.uniformMatrix3fv(axesLoc,false,axes)
    gl.uniform2f(fovLoc,xFov,yFov)
    gl.drawArrays(gl.TRIANGLES,0,3)
    update({yaw,zoom:Math.tan(current.fov*rad*.5)/Math.tan(hf*rad*.5),spinning,project})
    if(inertia||spinning)refresh()
  }
  function project(point){
    let x=point[0]-current.pos[0],y=point[1]-current.pos[1],z=point[2]-current.pos[2]
    const den=x*axes[6]+y*axes[7]+z*axes[8]
    if(den<=.1)return null
    return [width*.5*(1+(x*axes[0]+z*axes[2])/(den*xFov)), height*.5*(1-(x*axes[3]+y*axes[4]+z*axes[5])/(den*yFov))]
  }
  function reset(){
    if(!current)return
    stop()
    yaw=current.yaw;pitch=current.pitch;hf=current.fov
    refresh()
  }
  function zoom(multiplier){
    stop()
    hf=clamp(2*Math.atan(Math.tan(.5*hf*rad)/multiplier)/rad,26,118)
    refresh()
  }
  gestures(canvas,{
    stop(){stop();refresh()},
    drag(dx,dy,x,y,t){
      const du= -Math.atan(2*dx*xFov/width)/rad/Math.max(.65,Math.cos(pitch*rad))
      const dv= Math.atan(2*dy*yFov/height)/rad
      yaw+=du;pitch=clamp(pitch+dv,-88.9,88.9)
      const dt=clamp(t-lastMove,7,34)
      velocityX=.4*velocityX+.6*du/dt
      velocityY=.4*velocityY+.6*dv/dt
      lastMove=t;refresh()
    },
    release(){
      if(!reduceMotion()&&performance.now()-lastMove<52){
        velocityX=clamp(velocityX,-.18,.18);velocityY=clamp(velocityY,-.1,.1)
        inertia=true;refresh()
      }
    },
    zoom,
    double(){if(hf<current.fov*.82)reset();else zoom(1.75)}
  })
  const observer=new ResizeObserver(resize)
  observer.observe(host)
  canvas.addEventListener('webglcontextlost',e=>{e.preventDefault();hide();fail('全景显示已暂停。请刷新页面，或切换到高清原图。')})
  function hide(){
    active=false;token++;stop()
    if(frame)cancelAnimationFrame(frame)
    frame=0
  }
  async function show(item){
    const mine=++token
    const resume=!active&&shown===item&&current===item
    active=true
    current=item
    if(!resume)reset()
    resize();refresh()
    if(shown!==item){
      if(!pending.has(item.id)){
        const k=item.id
        pending.set(k,readLocal('pano/'+k,'CAMPUS_PANO_'+k).finally(()=>pending.delete(k)))
      }
      const base=await pending.get(item.id)
      if(mine!==token)return
      const img=await bitmap(base,maxSize)
      if(mine!==token){img.close();return}
      gl.bindTexture(gl.TEXTURE_2D,texture)
      gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,gl.RGBA,gl.UNSIGNED_BYTE,img)
      gl.generateMipmap(gl.TEXTURE_2D)
      canvas.dataset.source=img.width+'x'+img.height
      canvas.dataset.view=item.id
      img.close()
      if(gl.getError()!==gl.NO_ERROR)throw Error('全景纹理加载失败')
      shown=item
    }
    refresh()
    await new Promise(requestAnimationFrame)
  }
  return {show,hide,resize,zoom,reset,north(){stop();yaw=0;refresh()},spin(){spinning=!spinning;inertia=false;last=performance.now();refresh()},pause(){stop();refresh()}}
}
