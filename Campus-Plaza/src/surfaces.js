import * as T from 'three'

// One shared set of world-space inputs for the plaza, the tree instances and
// the reflected camera. Linear-light calculations throughout, sRGB at output.
export const sun = new T.Vector3(-0.51467, 0.50598, 0.69217).normalize()
const sphere = `
const float PI = 3.14159265;
vec2 sphereUV(vec3 d) {
  return vec2(0.5 + atan(d.x,-d.z) / (2.0*PI), 0.5 + asin(clamp(d.y,-1.,1.))/PI);
}
`

const vertex = `
attribute vec3 color;
#ifndef GREENERY
  attribute float _surface;
#endif
uniform mat4 sunSpace;
varying vec3 world, N, base, shadowCoord;
varying float kind;
varying vec2 leafUV;
void main() {
  vec4 p = vec4(position,1.);
  vec3 n = normal;
  base = color;
  leafUV = uv;
  #ifdef USE_INSTANCING
    p = instanceMatrix * p;
    n = mat3(instanceMatrix) * n;
    #ifdef USE_INSTANCING_COLOR
      base *= instanceColor;
    #endif
  #endif
  #ifdef GREENERY
    kind = 9.;
  #else
    kind = _surface;
  #endif
  vec4 pos = modelMatrix*p;
  world = pos.xyz;
  N = normalize(mat3(modelMatrix)*n);
  shadowCoord = (sunSpace * pos).xyz*.5+.5;
  gl_Position = projectionMatrix * viewMatrix * pos;
}`

const frag = `
varying vec3 world, N, base, shadowCoord;
varying float kind;
varying vec2 leafUV;
uniform sampler2D shadowTex, lightTex, brickTex, grainTex, probe, leaves;
uniform float texel, reflection, time, detailBias;
uniform vec3 sunDir;
${sphere}
float visibility(vec3 n) {
  vec3 p = shadowCoord;
  if(any(lessThan(p,vec3(0.))) || any(greaterThan(p,vec3(1.)))) return 1.;
  float bias = .00024 + .00055 * (1.-abs(dot(n,sunDir)));
  vec2 px = p.xy / texel - .5;
  vec2 f = fract(px);
  vec2 uv0 = (floor(px) + .5)*texel;
  float z = p.z - bias;
  float a = step(z,texture2D(shadowTex,uv0).x);
  float b = step(z,texture2D(shadowTex,uv0+vec2(texel,0)).x);
  float c = step(z,texture2D(shadowTex,uv0+vec2(0,texel)).x);
  float d = step(z,texture2D(shadowTex,uv0+vec2(texel,texel)).x);
  return mix(mix(a,b,f.x),mix(c,d,f.x),f.y);
}

void main() {
  if(reflection > 0. && world.y < reflection + .001) discard;
  vec3 n = normalize(N);
  vec3 albedo = base;
  vec3 eye = cameraPosition-world;
  float dist = length(eye);
  vec3 v = eye / dist;
  vec3 rgb;
  #ifdef GREENERY
    #ifdef SPRIG
      vec4 tile = texture2D(leaves,leafUV,detailBias);
      if(tile.a < .45) discard;
      albedo *= tile.rgb;
    #endif
    float light = dot(n,sunDir);
    float glow = smoothstep(-.48,1.,light);
    float scatter = pow(max(dot(-v,sunDir),0.),3.);
    float height = smoothstep(-.3,8.,world.y);
    rgb = albedo * (vec3(.16,.215,.235) + vec3(.72,.62,.474)*glow + .25*scatter)
            * mix(.68,1.05,height)*vec3(.82,.86,.84);
  #else
    n = faceforward(n, -v, n);
    int k = int(kind+.5);
    float sun = max(0.,dot(n,sunDir));
    vec3 amb = mix(vec3(.179,.147,.13),vec3(.344,.454,.637),n.y*.5+.5);
    vec3 radiance = amb + vec3(1.225,1.086,.878)*sun*visibility(n);
    vec2 coord = abs(n.y)>.7 ? world.xz : vec2(dot(world.xz,normalize(vec2(n.z,-n.x)+.0001)),world.y);
    if(k==1) {
      float b = texture2D(brickTex,coord/vec2(2.34,2.23),detailBias).r;
      albedo *= mix(.42,1.58,b)*vec3(1.18,.97,.92);
    } else if (k==3 || k==6) {
      float grain = texture2D(grainTex,coord/2.5,detailBias).r;
      albedo *= .77+.46*grain;
    } else if (k==7) {
      albedo *= .83+.33*texture2D(grainTex,coord*vec2(2.1,.39),detailBias).r;
    }
    #ifdef GROUND
      vec2 uv = (vec2(world.x,-world.z)-vec2(2.4,44.))/vec2(96.,64.)+.5;
      float edge = min(.5-abs(uv.x-.5),.5-abs(uv.y-.5));
      vec3 baked = texture2D(lightTex,uv,detailBias).rgb * vec3(2.05,2.06,1.97);
      radiance = mix(radiance,max(vec3(.11,.11,.14),pow(baked,vec3(2.0)))*vec3(1.02,1.,.99),smoothstep(.0,.025,edge));
    #endif
    rgb = radiance*albedo;
    if(k==2 || k==4) {
      vec3 r = reflect(-v,n);
      vec3 env = texture2D(probe,sphereUV(r), k==4 ? 1.25 : 1.7+detailBias).rgb;
      float fresnel = pow(1.-abs(dot(v,n)),4.);
      if(k==4) {
        float sparkle = pow(max(0.,dot(r,sunDir)),55.);
        rgb = env * vec3(.8,.86,.9) + .03*albedo + vec3(1.28,.99,.73)*sparkle;
      } else {
        rgb = mix(albedo*.63*max(.32,dot(n,sunDir)+.49), env*vec3(.55,.76,.89), .24+.48*fresnel);
      }
    }
    if(k==8) {
      float glint=.6+.4*sin(world.x*147.+world.z*32.+world.y*44.+time*5.);
      rgb=mix(rgb,vec3(.46,.66,.69)*glint,.44);
    }
  #endif
  float haze = smoothstep(48.,196.,dist);
  rgb = mix(rgb,vec3(.72,.809,.885),.32*haze);
  rgb = max(vec3(0.),rgb);
  gl_FragColor = vec4(rgb,1.);
  #include <colorspace_fragment>
}`

export function makeSurfaces(textures) {
  const uniforms = {
    sunSpace: { value: new T.Matrix4() },
    shadowTex: { value: null },
    texel: { value: 0 },
    sunDir: { value: sun },
    lightTex: { value: textures.light },
    brickTex: { value: textures.brick },
    grainTex: { value: textures.grain },
    // Keep wave displacement independent of the selected masonry maps.
    waveTex: { value: textures.grain },
    detailBias: { value: 0 },
    leaves: { value: textures.leaves },
    probe: { value: textures.probe },
    reflection: { value: 0 },
    time: { value: 0 },
    poolMirror: { value: null },
    wallMirror: { value: null },
    poolMatrix: { value: new T.Matrix4() },
    wallMatrix: { value: new T.Matrix4() },
  }
  const solid = (defines) =>
    new T.ShaderMaterial({
      vertexShader: vertex,
      fragmentShader: frag,
      side: T.DoubleSide,
      uniforms,
      defines,
    })
  const sky = new T.ShaderMaterial({
    uniforms: { canvasSky: { value: textures.sky }, horizon: { value: null }, hasHorizon: { value: false } },
    depthWrite: false,
    depthTest: false,
    vertexShader: `varying vec2 ndc;
      void main(){ndc = position.xy;gl_Position = vec4(position.xy,1.,1.);}`,
    fragmentShader: `varying vec2 ndc;
      uniform sampler2D canvasSky, horizon;
      uniform bool hasHorizon;
      uniform mat4 inverseProjection, cameraWorld;
      ${sphere}
      void main(){
        vec3 d = normalize(mat3(cameraWorld) * (inverseProjection*vec4(ndc,1.,1.)).xyz);
        vec3 rgb = texture2D(canvasSky,sphereUV(d)).rgb;
        if(hasHorizon && d.y < .72) {
          // Ray intersection with a distant sphere provides approximate
          // parallax as the eye moves. The southern street is real geometry.
          vec3 p = cameraWorld[3].xyz - vec3(2.4,1.78,-44.);
          float b = dot(p,d);
          vec3 q = normalize(p + (sqrt(b*b + 13225. - dot(p,p))-b)*d);
          vec2 uv = sphereUV(q);
          uv.y = (uv.y - .46875) / .1875;
          vec4 band = texture2D(horizon,uv);
          float mask = (1.-smoothstep(.91,1.,uv.y))*smoothstep(0.,.07,uv.y);
          mask *= 1.-smoothstep(.22,.65,q.z);
          vec3 distant = mix(band.rgb,vec3(.72,.809,.885),.115);
          rgb = mix(rgb,distant,band.a*mask);
        }
        gl_FragColor = vec4(rgb,1.);
        #include <colorspace_fragment>
      }`,
  })
  sky.uniforms.inverseProjection = { value: new T.Matrix4() }
  sky.uniforms.cameraWorld = { value: new T.Matrix4() }
  const water = new T.ShaderMaterial({
    side: T.DoubleSide,
    uniforms,
    vertexShader: vertex,
    fragmentShader: `
    uniform sampler2D poolMirror, wallMirror, waveTex, probe;
    uniform mat4 poolMatrix, wallMatrix;
    uniform float time;
    varying vec3 world;
    ${sphere}
    void main(){
      vec3 v=normalize(cameraPosition-world);
      vec2 xz=world.xz;
      vec2 a=xz*vec2(.16,.38)+vec2(time*.014,time*.033);
      float n=texture2D(waveTex,a).r-.5;
      float m=texture2D(waveTex,a.yx*.64-vec2(time*.011,time*.024)).r-.5;
      float radius=length(xz-vec2(3.48,-46.92));
      float wave=sin(radius*21.-time*3.9)*exp(-radius*.45);
      vec2 ripple = vec2(.006*m+.008*n,.026*n+.008*m+.009*wave);
      float fresnel = pow(clamp(1.-v.y,0.,1.),4.);
      vec3 r = reflect(-v,normalize(vec3(ripple.x,1.,ripple.y)));
      vec3 env = texture2D(probe,sphereUV(r),1.1).rgb;
      // The reflected ray originates at the mirrored eye. Project the
      // direction through the matrix that actually produced this texture.
      // With a flat normal this is exactly the projection of the water point.
      bool pool=world.y>.33;
      vec4 clip = (pool ? poolMatrix : wallMatrix) * vec4(r,0.);
      vec2 uvR = .5 + .5*clip.xy/max(clip.w,.0001);
      vec2 edge = min(uvR,1.-uvR);
      float valid = smoothstep(.0,.03,min(edge.x,edge.y))*step(.0001,clip.w);
      vec3 sampleColor = pool ? texture2D(poolMirror,uvR).rgb : texture2D(wallMirror,uvR).rgb;
      vec3 reflected = mix(env,sampleColor,valid);
      vec3 wet = mix(vec3(.055,.099,.101),mix(reflected,env,.14),.16+.59*fresnel);
      wet += (.024*n+.015*wave) * vec3(.92,1.,1.);
      gl_FragColor=vec4(wet,1.);
      #include <colorspace_fragment>
    }`,
  })
  return {
    static: solid({}),
    floor: solid({ GROUND: 1 }),
    branch: solid({ GREENERY: 1 }),
    leaf: solid({ GREENERY: 1, SPRIG: 1 }),
    sky,
    water,
    uniforms,
  }
}
