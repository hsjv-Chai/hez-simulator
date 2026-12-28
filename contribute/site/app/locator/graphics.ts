// SPDX-License-Identifier: GPL-3.0-or-later
import type {Geometry} from './mesh';
import {near,type View} from './camera';
import type {Room} from '@/lib/location';

export type Painter={
  draw:(c:View,width:number,height:number,moving:boolean)=>void;
  drop:()=>void;
};
const shadowVertex=`
attribute vec3 pos;
uniform vec4 light;
varying float elevation;
void main(){
  vec2 uv=(pos.xy+pos.z*vec2(.64,.51)-light.xy)*light.zw;
  elevation=(pos.z+20.)/150.;
  gl_Position=vec4(uv*2.-1.,1.-2.*elevation,1.);
}`;
const shadowFragment=`
precision highp float;
varying float elevation;
void main(){
  vec2 c=fract(elevation*vec2(1.,255.));
  gl_FragColor=vec4(c.x-c.y/255.,c.y,0.,1.);
}`;
const vertex=`
attribute vec3 pos;
attribute vec3 tint;
varying vec3 color;
varying vec3 coord;
varying float fog;
uniform mat4 clip;
uniform vec4 light;
void main(){
 gl_Position=clip*vec4(pos,1.);
 color=tint;
 fog=smoothstep(85.,680.,gl_Position.w)*.38;
 coord=vec3((pos.xy+pos.z*vec2(.64,.51)-light.xy)*light.zw,(pos.z+20.)/150.);
}`;
const fragment=`
precision highp float;
varying vec3 color;
varying vec3 coord;
varying float fog;
uniform sampler2D sun;
uniform float stepSize;
uniform float bias;
void main(){
 float shade=0.;
 if(stepSize>0.){
   for(int i=-1;i<=1;i++){
    for(int j=-1;j<=1;j++){
     vec2 p=coord.xy+stepSize*vec2(float(i),float(j))*.88;
     float z=dot(texture2D(sun,p).rg,vec2(1.,1./255.));
     shade+=smoothstep(bias,bias*2.0,z-coord.z);
    }
   }
 }
 vec3 painted=color*(vec3(1.)-shade*vec3(.025,.021,.014));
 gl_FragColor=vec4(mix(painted,vec3(.89,.93,.95),fog),1.);
}`;
function link(g:WebGLRenderingContext,vert:string,frag:string){
 const prog=g.createProgram()!;
 for(const [type,text] of [[g.VERTEX_SHADER,vert],[g.FRAGMENT_SHADER,frag]] as const){
   const s=g.createShader(type)!;
   g.shaderSource(s,text);g.compileShader(s);
   if(!g.getShaderParameter(s,g.COMPILE_STATUS))throw Error(g.getShaderInfoLog(s)||'Shader');
   g.attachShader(prog,s);g.deleteShader(s);
 }
 g.bindAttribLocation(prog,0,'pos');g.bindAttribLocation(prog,1,'tint');g.linkProgram(prog);
 if(!g.getProgramParameter(prog,g.LINK_STATUS))throw Error('WebGL link');
 return prog;
}
function size(el:HTMLCanvasElement,w:number,h:number,ratio:number){
 const width=Math.max(1,Math.round(w*ratio)),height=Math.max(1,Math.round(h*ratio));
 if(el.width!==width||el.height!==height){el.width=width;el.height=height}
}
function gpu(canvas:HTMLCanvasElement,g:WebGLRenderingContext,mesh:Geometry,room?:Room):Painter{
 const count=mesh.xyz.length/3;
 const program=link(g,vertex,fragment),caster=link(g,shadowVertex,shadowFragment);
 const position=g.createBuffer(),tint=g.createBuffer();
 g.bindBuffer(g.ARRAY_BUFFER,position);g.bufferData(g.ARRAY_BUFFER,mesh.xyz,g.STATIC_DRAW);
 g.vertexAttribPointer(0,3,g.FLOAT,false,0,0);g.enableVertexAttribArray(0);
 g.bindBuffer(g.ARRAY_BUFFER,tint);g.bufferData(g.ARRAY_BUFFER,mesh.colors,g.STATIC_DRAW);
 g.vertexAttribPointer(1,3,g.UNSIGNED_BYTE,true,0,0);g.enableVertexAttribArray(1);
 g.disable(g.CULL_FACE);g.enable(g.DEPTH_TEST);g.depthFunc(g.LEQUAL);
 const res=Math.min(g.getParameter(g.MAX_TEXTURE_SIZE),g.getParameter(g.MAX_RENDERBUFFER_SIZE),room?1024:1536);
 const shadow=g.createTexture(),target=g.createFramebuffer(),depth=g.createRenderbuffer();
 g.activeTexture(g.TEXTURE0);g.bindTexture(g.TEXTURE_2D,shadow);
 g.texParameteri(g.TEXTURE_2D,g.TEXTURE_MIN_FILTER,g.NEAREST);
 g.texParameteri(g.TEXTURE_2D,g.TEXTURE_MAG_FILTER,g.NEAREST);
 g.texParameteri(g.TEXTURE_2D,g.TEXTURE_WRAP_S,g.CLAMP_TO_EDGE);
 g.texParameteri(g.TEXTURE_2D,g.TEXTURE_WRAP_T,g.CLAMP_TO_EDGE);
 g.texImage2D(g.TEXTURE_2D,0,g.RGBA,res,res,0,g.RGBA,g.UNSIGNED_BYTE,null);
 g.bindRenderbuffer(g.RENDERBUFFER,depth);
 g.renderbufferStorage(g.RENDERBUFFER,g.DEPTH_COMPONENT16,res,res);
 g.bindFramebuffer(g.FRAMEBUFFER,target);
 g.framebufferTexture2D(g.FRAMEBUFFER,g.COLOR_ATTACHMENT0,g.TEXTURE_2D,shadow,0);
 g.framebufferRenderbuffer(g.FRAMEBUFFER,g.DEPTH_ATTACHMENT,g.RENDERBUFFER,depth);
 const shadows=g.checkFramebufferStatus(g.FRAMEBUFFER)===g.FRAMEBUFFER_COMPLETE;
 let x0=Infinity,y0=Infinity,x1=-Infinity,y1=-Infinity;
 const p=mesh.xyz;
 for(let i=0;i<p.length;i+=3){
   const x=p[i]+p[i+2]*.64,y=p[i+1]+p[i+2]*.51;
   x0=Math.min(x0,x);y0=Math.min(y0,y);x1=Math.max(x1,x);y1=Math.max(y1,y);
 }
 const light=new Float32Array([x0-1,y0-1,1/(x1-x0+2),1/(y1-y0+2)]);
 if(shadows){
   g.useProgram(caster);g.viewport(0,0,res,res);
   g.uniform4fv(g.getUniformLocation(caster,'light'),light);
   g.clearColor(0,0,0,1);g.clear(g.COLOR_BUFFER_BIT|g.DEPTH_BUFFER_BIT);g.disable(g.DITHER);
   g.drawArrays(g.TRIANGLES,0,count);g.enable(g.DITHER);
 }
 g.bindFramebuffer(g.FRAMEBUFFER,null);g.deleteFramebuffer(target);g.deleteRenderbuffer(depth);g.deleteProgram(caster);
 g.useProgram(program);g.uniform4fv(g.getUniformLocation(program,'light'),light);
 g.uniform1f(g.getUniformLocation(program,'stepSize'),shadows?1/res:0);
 g.uniform1f(g.getUniformLocation(program,'bias'),(room?.span?Math.max(.018,room.span/res*.52):.145)/150);
 g.uniform1i(g.getUniformLocation(program,'sun'),0);
 const clip=g.getUniformLocation(program,'clip');
 g.clearColor(.897,.929,.946,1);
 canvas.dataset.renderer='webgl';
 return {
   draw(c,w,h){
     size(canvas,w,h,Math.min(window.devicePixelRatio||1,2,1750/Math.max(w,h)));
     g.viewport(0,0,canvas.width,canvas.height);
     g.clear(g.COLOR_BUFFER_BIT|g.DEPTH_BUFFER_BIT);g.uniformMatrix4fv(clip,false,c.clip);
     g.drawArrays(g.TRIANGLES,0,count);
   },
   drop(){
     g.deleteTexture(shadow);g.deleteBuffer(position);g.deleteBuffer(tint);g.deleteProgram(program);
     g.disableVertexAttribArray(0);g.disableVertexAttribArray(1);
     g.useProgram(null);g.bindBuffer(g.ARRAY_BUFFER,null);
     g.bindTexture(g.TEXTURE_2D,null);
   }
 };
}

// A depth-buffered software rasterizer keeps selection usable in browsers
// without WebGL. The same triangles, projection and pick rays are used.
function cpu(canvas:HTMLCanvasElement,mesh:Geometry):Painter{
 const g=canvas.getContext('2d',{alpha:false})!;
 if(!g)throw Error('canvas');
 const {xyz:p,colors}=mesh;
 let pixels:ImageData,depth:Float32Array,rgba:Uint32Array;
 canvas.dataset.renderer='canvas';
 // Clip triangles crossing the near plane. Dropping the whole triangle
 // makes long floors and paths disappear when walking close to them.
 const x=[0,0,0,0],y=[0,0,0,0],z=[0,0,0,0];
 const hx=[0,0,0],hy=[0,0,0],hw=[0,0,0];
 return {
   draw(c,w,h,moving){
     const cap=moving?380:1100;
     size(canvas,w,h,Math.min(moving?1:1.6,window.devicePixelRatio||1,cap/Math.max(w,h)));
     const W=canvas.width,H=canvas.height,m=c.clip;
     if(!pixels||pixels.width!==W||pixels.height!==H){
       pixels=g.createImageData(W,H);depth=new Float32Array(W*H);rgba=new Uint32Array(pixels.data.buffer);
     }
     const emit=(n:number,a:number,b:number,d:number)=>{
       x[n]=(.5+a*.5/d)*W;y[n]=(.5-b*.5/d)*H;z[n]=1/d;
     };
     depth.fill(0);rgba.fill(0xfff1ede5);
     for(let k=0;k<p.length;k+=9){
       let behind=0,flags=15;
       for(let j=0;j<3;j++){
         const at=k+j*3,X=p[at],Y=p[at+1],Z=p[at+2];
         const d=hw[j]=m[3]*X+m[7]*Y+m[11]*Z+m[15];
         const a=hx[j]=m[0]*X+m[4]*Y+m[8]*Z+m[12],b=hy[j]=m[1]*X+m[5]*Y+m[9]*Z+m[13];
         if(d<near)behind++;
         flags&=(a< -d?1:0)|(a>d?2:0)|(b< -d?4:0)|(b>d?8:0);
       }
       if(behind===3||flags)continue;
       let n=0;
       if(!behind){
         for(let j=0;j<3;j++)emit(n++,hx[j],hy[j],hw[j]);
       }else for(let a=2,b=0;b<3;a=b++){
         if((hw[a]<near)!==(hw[b]<near)){
           const t=(near-hw[a])/(hw[b]-hw[a]);
           emit(n++,hx[a]+(hx[b]-hx[a])*t,hy[a]+(hy[b]-hy[a])*t,near);
         }
         if(hw[b]>=near)emit(n++,hx[b],hy[b],hw[b]);
       }
       for(let edge=2;edge<n;edge++){
         const x0=x[0],x1=x[edge-1],x2=x[edge],y0=y[0],y1=y[edge-1],y2=y[edge];
         const det=(y1-y2)*(x0-x2)+(x2-x1)*(y0-y2);
         if(Math.abs(det)<.013)continue;
         const left=Math.max(0,Math.floor(Math.min(x0,x1,x2))),right=Math.min(W-1,Math.ceil(Math.max(x0,x1,x2)));
         const top=Math.max(0,Math.floor(Math.min(y0,y1,y2))),bottom=Math.min(H-1,Math.ceil(Math.max(y0,y1,y2)));
         const ax=(y1-y2)/det,ay=(x2-x1)/det,bx=(y2-y0)/det,by=(x0-x2)/det;
         const color=(0xff<<24)|(colors[k+2]<<16)|(colors[k+1]<<8)|colors[k];
         for(let j=top;j<=bottom;j++){
           let a=ax*(left+.5-x2)+ay*(j+.5-y2),b=bx*(left+.5-x2)+by*(j+.5-y2);
           for(let i=left,idx=j*W+left;i<=right;i++,idx++,a+=ax,b+=bx){
             if(a< -1e-6||b< -1e-6||a+b>1.000001)continue;
             const d=z[edge]+(z[0]-z[edge])*a+(z[edge-1]-z[edge])*b;
             if(d>depth[idx]){depth[idx]=d;rgba[idx]=color}
           }
         }
       }
     }
     g.putImageData(pixels,0,0);
   },
   drop(){canvas.width=1;canvas.height=1}
 };
}
// Reuse a single drawing surface across floor switches. WebKit can discard
// a composited WebGL layer after a dialog relayout even though readPixels
// still returns the right scene. Copy each completed frame synchronously
// into the visible bitmap. Its dimensions and its lifetime are independent.
type Surface={target:HTMLCanvasElement;gl:WebGLRenderingContext};
let spare:Surface|undefined;
function acquire():Surface|undefined{
 const previous=spare;spare=undefined;
 if(previous&&!previous.gl.isContextLost())return previous;
 const target=document.createElement('canvas');
 const gl=target.getContext('webgl',{alpha:false,antialias:true,powerPreference:'low-power'});
 return gl?{target,gl}:undefined;
}
export function renderer(canvas:HTMLCanvasElement,mesh:Geometry,room?:Room,software=false):Painter{
 const surface=software?undefined:acquire();
 if(!surface)return cpu(canvas,mesh);
 const {target,gl}=surface;
 const display=canvas.getContext('2d',{alpha:false});
 if(!display)throw Error('frame buffer');
 const scene=gpu(target,gl,mesh,room);
 const lost=(e:Event)=>{
   e.preventDefault();
   canvas.dispatchEvent(new Event('webglcontextlost',{cancelable:true}));
 };
 target.addEventListener('webglcontextlost',lost);
 canvas.dataset.renderer='webgl';
 return {
   draw(c,w,h,moving){
     scene.draw(c,w,h,moving);
     size(canvas,target.width,target.height,1);
     display.drawImage(target,0,0);
   },
   drop(){
     target.removeEventListener('webglcontextlost',lost);
     scene.drop();
     canvas.width=canvas.height=1;
     target.width=target.height=1;
     if(!gl.isContextLost())spare=surface;
   }
 };
}
