// Draw the nearer water surface at rest, using the planar pass in src/water.ts
// with the actual elevations of the portable model and a projective clip plane.
import * as T from 'three'
import { clamp } from './gestures.js'

export class ReflectedWater {
  private target: T.WebGLRenderTarget
  private mirror = new T.PerspectiveCamera()
  private view = new T.Matrix4()
  private visible = new T.Frustum()
  private clip = new T.Plane()
  private normal = new T.Vector3(0, 1, 0)
  private direction = new T.Vector3()

  private pools = [
    {
      center: new T.Vector3(2.43,.424,-47.06),
      box: new T.Box3(new T.Vector3(-5.3, .37, -54.8), new T.Vector3(10.2,.43,-39.3)),
    },
    {
      center: new T.Vector3(-67.6, .09472, -107.4),
      box: new T.Box3(new T.Vector3(-78.2,.09,-118.4), new T.Vector3(-57,.1,-96.2)),
    },
  ]
  private uniforms = {
    mirrorVP: { value: new T.Matrix4() },
    poolMirror: { value: null as T.Texture | null },
    poolReflect: { value: 0 },
    waveTime: { value: 0 },
    poolHeight: { value: 0.75 },
  }
  constructor(
    private material: T.MeshStandardMaterial,
  ) {
    const side = 896
    this.target = new T.WebGLRenderTarget(side, 608, { depthBuffer: true, stencilBuffer: false })
    this.uniforms.poolMirror.value = this.target.texture
    material.onBeforeCompile = (shader) => {
      Object.assign(shader.uniforms, this.uniforms)
      shader.vertexShader =
        'varying vec3 waterPoint;\n' +
        shader.vertexShader.replace(
          '#include <project_vertex>',
          `
       #include <project_vertex>
       vec4 waterVertex=vec4(transformed,1.);
       #ifdef USE_INSTANCING
         waterVertex=instanceMatrix*waterVertex;
       #endif
       waterPoint=(modelMatrix*waterVertex).xyz;
     `,
        )
      shader.fragmentShader =
        `
       uniform mat4 mirrorVP;
       uniform sampler2D poolMirror;
       uniform float poolReflect;
       uniform float poolHeight;
       uniform float waveTime;
       varying vec3 waterPoint;
     ` +
        shader.fragmentShader.replace(
          '#include <opaque_fragment>',
          `
       vec2 pos=waterPoint.xz;
       float fine=sin(dot(pos,vec2(4.2,11.9))+waveTime*1.7);
       float swell=sin(dot(pos,vec2(1.7,-2.8))+waveTime*.84+fine*.38);
       float thin=sin(dot(pos,vec2(-8.7,6.8))-waveTime*2.+swell*.41);
       float swell2=sin(dot(pos,vec2(-3.7,-1.7))+waveTime*1.24+thin*.48);
       float wave=swell+swell2+fine*.7+thin*.6;
       float glint=pow(max(0.,wave*.303),5.);
       vec3 eyeDir=normalize(cameraPosition-waterPoint);
       float grazing=pow(1.-clamp(eyeDir.y,0.,1.),2.);
       if(poolReflect>.001 && abs(waterPoint.y-poolHeight)<.016) {
         vec4 samplePos=mirrorVP*vec4(waterPoint,1.);
         vec2 uv=.5+.5*samplePos.xy/max(samplePos.w,.00001);
         vec2 distortion=vec2(swell+.64*thin, swell2+.8*fine);
         uv+=distortion*clamp(.027/samplePos.w,.00055,.0045);
         vec3 refl=texture2D(poolMirror,clamp(uv,vec2(.001),vec2(.999))).rgb;
         float edge=min(min(uv.x,uv.y),min(1.-uv.x,1.-uv.y));
         float weight=poolReflect*smoothstep(.0,.025,edge)*(.28+.42*grazing);
         outgoingLight=mix(outgoingLight,refl*vec3(.81,.93,.92),weight);
       }
       outgoingLight*=1.+wave*.026;
       outgoingLight+=glint*(outgoingLight+.035)*.17;
       #include <opaque_fragment>
     `,
        )
    }
  }
  prepare(renderer: T.WebGLRenderer, scene: T.Scene, camera: T.PerspectiveCamera, high: boolean, prepareMirror: (camera:T.PerspectiveCamera)=>void) {
    const u = this.uniforms
    u.waveTime.value = 0
    u.poolReflect.value = 0
    if (!high) return
    camera.updateMatrixWorld()
    if (camera.position.y > 76) return
    this.visible.setFromProjectionMatrix(
      this.view.multiplyMatrices(camera.projectionMatrix, camera.matrixWorldInverse),
    )
    let near = 78
    let height = -1
    for (const { center, box } of this.pools) {
      const d = camera.position.distanceTo(center)
      if (d < near && camera.position.y > center.y + 0.12 && this.visible.intersectsBox(box)) {
        near = d
        height = center.y
      }
    }
    if (height < 0) return
    // Reflect the eye, forward and vertical axes across the selected water plane.
    // Projective coordinates keep the reflection aligned under pitch, pan and zoom.
    const m = this.mirror
    m.position.copy(camera.position)
    m.position.y = 2 * height - m.position.y
    m.up.set(0, 1, 0).applyQuaternion(camera.quaternion)
    m.up.x *= -1
    m.up.z *= -1
    const look = camera.getWorldDirection(this.direction)
    look.y *= -1
    m.lookAt(look.add(m.position))
    m.updateMatrixWorld()
    m.projectionMatrix.copy(camera.projectionMatrix)
    // Move the near plane to the surface. This keeps the model base and dry
    // ground from obscuring the buildings, foliage and rock in the mirror.
    const plane = this.clip.set(this.normal, -height - 0.015).applyMatrix4(m.matrixWorldInverse)
    const { x, y, z } = plane.normal,
      d = plane.constant
    const p = m.projectionMatrix.elements
    const denominator =
      (x * (Math.sign(x) + p[8])) / p[0] + (y * (Math.sign(y) + p[9])) / p[5] - z + (d * (1 + p[10])) / p[14]
    if (denominator < 0.0001) return
    const k = 2 / denominator
    p[2] = x * k
    p[6] = y * k
    p[10] = z * k + 1
    p[14] = d * k
    m.projectionMatrixInverse.copy(m.projectionMatrix).invert()
    u.mirrorVP.value.multiplyMatrices(m.projectionMatrix, m.matrixWorldInverse)
    u.poolHeight.value = height
    const saved=renderer.getRenderTarget()
    const needShadow=renderer.shadowMap.needsUpdate
    const sky=scene.background
    try {
      this.material.visible=false
      scene.background=new T.Color(0xb3c9da)
      renderer.setRenderTarget(this.target)
      renderer.shadowMap.needsUpdate=false
      prepareMirror(m)
      renderer.render(scene,m)
      u.poolReflect.value=clamp((78-near)/19,0,1)
    } finally {
      this.material.visible=true
      scene.background=sky
      renderer.setRenderTarget(saved)
      renderer.shadowMap.needsUpdate=needShadow
    }
  }
}
