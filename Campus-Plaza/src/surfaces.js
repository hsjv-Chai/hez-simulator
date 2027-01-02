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
  #ifdef FINISHES
    // Untagged meshes supply only X. WebGL fills the missing Y with zero.
    attribute vec2 _surface;
    flat varying float finishId;
  #else
    attribute float _surface;
  #endif
#endif
uniform mat4 sunSpace;
varying vec3 world, N, base, shadowCoord;
varying float kind;
varying vec2 leafUV;
#if defined(CROWN) || defined(SHOOT)
  attribute vec4 petiole;
  uniform vec3 sunDir;
  uniform float reflection;
  uniform vec3 leafEye;
  uniform vec2 leafRange;
#endif
#ifdef TRUNK
  varying vec4 bark;
  varying vec3 barkWeight;
#endif
void main() {
  vec4 p = vec4(position,1.);
  vec3 n = normal;
  base = color;
  leafUV = uv;
  #ifdef TRUNK
    // Project along the three local axes, including the tops of exposed
    // roots. Shared rims keep the grain continuous through the paint line.
    bark = vec4(position,position.y);
    if(uv.y>0.) {
      // The build straightens lateral branches into a vertical bark
      // projection. See tools/branches.mjs for the packed coordinates.
      vec2 code = floor(uv*65535.+.5);
      bark.xz = (vec2(mod(code.x,256.),floor(code.x/256.))-127.5)/240.;
      bark.y = floor(code.y/16.)/256.;
      float w = mod(code.y,16.)/15.;
      barkWeight = vec3(w,0.,1.-w);
    } else {
      vec3 axes = normal*normal;
      barkWeight = axes*axes/dot(axes,axes);
    }
    #ifdef USE_INSTANCING
      bark.xyz *= length(instanceMatrix[1].xyz);
      bark.xyz += instanceMatrix[3].xzx * vec3(.39,.57,.83);
    #endif
  #endif
  #ifdef USE_INSTANCING
    #if defined(CROWN) || defined(SHOOT)
      // Stretch the branches to their source bounds, but keep the blades
      // in proportion even on long willow whips and shallow shrubs.
      vec3 spans=vec3(length(instanceMatrix[0].xyz),length(instanceMatrix[1].xyz),length(instanceMatrix[2].xyz));
      #ifdef CROWN
        float distanceToPlant=distance(leafEye,(modelMatrix*vec4(0.,5.5,0.,1.)).xyz);
        float size=clamp(dot(spans.xy,vec2(.5)),.75,1.8);
        size*=clamp(inversesqrt(length(modelMatrix[1].xyz)),.77,1.19);
      #else
        float distanceToPlant=2.*distance(leafEye,instanceMatrix[3].xyz);
        float size=clamp(dot(spans,vec3(.35,.3,.35)),.29,2.48);
      #endif
      // Transfer area to every third blade at each step. Removed blades
      // shrink to their petioles before switching the shared index buffer.
      vec2 blend=smoothstep(.72*leafRange,leafRange,vec2(distanceToPlant));
      if(reflection>0.)blend.x=1.;
      float area=mix(1.,2.65*step(.5,petiole.w),blend.x);
      area=mix(area,6.7*step(1.5,petiole.w),blend.y);
      p.xyz=petiole.xyz+(p.xyz-petiole.xyz)*(size*sqrt(area))/spans;
      n/=spans;
    #endif
    p = instanceMatrix * p;
    #ifdef HERB
      // The plants vary independently in height. Correct their normals
      // for the vertical stretch before rotating into the bed.
      vec3 sx=instanceMatrix[0].xyz, sy=instanceMatrix[1].xyz;
      n.y*=dot(sx,sx)/dot(sy,sy);
    #endif
    n = mat3(instanceMatrix) * n;
    #ifdef CROWN
      // garden() encodes the original per-tree colour variation in its X scale.
      float seed=(length(modelMatrix[0].xyz)/length(modelMatrix[1].xyz)-1.)/.11;
      base*=(.95+.114*seed)*vec3(1.,1.-.059*seed,1.-.117*seed);
      vec3 radial=p.xyz-vec3(0.,6.1,0.);
      n=normalize(radial)+.69*normalize(n);
      base*=mix(.65,1.08,smoothstep(1.3,4.4,length(radial)));
    #endif
    #ifdef SHOOT
      vec3 radial=p.xyz-instanceMatrix[3].xyz;
      n=normalize(radial)+.51*normalize(n);
      base*=1.14+.52*radial.y/spans.y;
    #endif
    #ifdef USE_INSTANCING_COLOR
      base *= instanceColor;
    #endif
  #endif
  #ifdef GREENERY
    kind = 9.;
  #elif defined(FINISHES)
    kind = _surface.x;
    finishId = _surface.y;
  #else
    kind = _surface;
  #endif
  vec4 pos = modelMatrix*p;
  world = pos.xyz;
  N = normalize(mat3(modelMatrix)*n);
  #if defined(CROWN) || defined(SHOOT)
    // Evaluate canopy light at the fold and tips. Interpolation keeps the
    // leaf faces distinct without relighting every overlapping fragment.
    float glow=smoothstep(-.48,1.,dot(N,sunDir));
    float rim=max(0.,dot(normalize(world-cameraPosition),sunDir));
    float height=smoothstep(-.3,8.,world.y);
    base*=(vec3(.16,.215,.235)+vec3(.72,.62,.474)*glow+.25*rim*rim*rim)
             *mix(.68,1.05,height)*vec3(.82,.86,.84);
  #endif
  shadowCoord = (sunSpace * pos).xyz*.5+.5;
  gl_Position = projectionMatrix * viewMatrix * pos;
}`

const frag = (finishShader) => `
varying vec3 world, N, base, shadowCoord;
varying float kind;
varying vec2 leafUV;
uniform sampler2D shadowTex, lightTex, brickTex, grainTex, probe, leaves;
uniform float texel, reflection, time, detailBias;
uniform vec3 sunDir;
#ifdef CAMPUS
uniform sampler2D campusLight, contact, silver, leafRelief;
uniform vec4 contactRect;
uniform float hasCampusLight, interior;
  #ifdef TRUNK
    varying vec4 bark;
    varying vec3 barkWeight;
    uniform sampler2D barkTex;
    uniform bool hasBark;
  #endif
  #ifndef GREENERY
    uniform sampler2D grassTex, bedShade, campusSky;
    uniform sampler2D glassGrid, glassViews;
    uniform sampler2D glassNearA, glassNearB;
    uniform vec4 glassLayout, glassBlocks;
    uniform vec4 bedRect;
    uniform bool hasGrass;
    // Ignore the seams in the source's 5x5 granite grid. The coping
    // and wall already have their own recessed joints in the mesh.
    float granite(vec2 p, vec2 tile) {
      vec2 mirrored=abs(2.*fract(p*.5)-1.);
      vec2 uv=tile*.2+.012+mirrored*.176;
      return texture2D(grainTex,uv,detailBias).r-.5;
    }
  #endif
  // Recover the signed detail encoded by campus/tools/nature.py.
  float relief(float level) { return (level-.5)*(255./28.); }
#endif
${sphere}
#if defined(CAMPUS) && !defined(GREENERY)
// No landmark belongs in a window before its local radiance is ready.
vec3 skyReflection(vec3 r) {
  vec2 uv=sphereUV(r);
  vec3 sky=textureLod(campusSky,vec2(uv.x,max(.505,uv.y)),2.).rgb;
  return mix(vec3(.12,.14,.125),sky,smoothstep(-.16,.14,r.y));
}
// The camera chooses the reflected ray. The window's fixed world position
// and its outward normal choose the courtyard on this side of the wall.
vec3 localView(vec4 site,vec3 ray,float level) {
  vec3 offset=world-site.xyz;
  // Slide the sample along the reflected ray to an approximate local
  // enclosure. A bounded correction avoids flipping very distant views.
  float range=max(32.,length(offset)*1.6);
  vec3 d=normalize(ray+offset/range);
  vec2 tile=vec2(mod(site.w,glassLayout.x),floor(site.w/glassLayout.x));
  vec2 uv=sphereUV(d);
  // Inverse of the horizon-weighted projection in tools/glass-bake.js.
  float t=2.*uv.y-1.;
  uv.y=.5+.5*t/mix(glassLayout.w,1.,abs(t));
  uv=glassLayout.z+(1.-2.*glassLayout.z)*uv;
  // The longitude seam is padded. Explicit mips prevent atlas neighbours
  // or a derivative across that seam from leaking into a window.
  vec3 baseView=textureLod(glassViews,(tile+uv)/glassLayout.xy,clamp(level,0.,1.)).rgb;
  float group=floor(site.w/glassBlocks.z);
  if(reflection>0. || (group!=glassBlocks.x && group!=glassBlocks.y))return baseView;
  vec2 strip=vec2(uv.x,(mod(site.w,glassBlocks.z)+uv.y)/glassBlocks.z);
  float mip=clamp(level+log2(glassBlocks.w),0.,2.75);
  vec3 detail=group==glassBlocks.x?textureLod(glassNearA,strip,mip).rgb:
                                   textureLod(glassNearB,strip,mip).rgb;
  float fade=smoothstep(16.,34.,distance(cameraPosition.xz,site.xz));
  return mix(detail,baseView,fade);
}
vec3 glazing(vec3 ray,vec3 normal,float dist) {
  if(glassLayout.x==0. || dist>150.)return skyReflection(ray);
  vec2 site=(world.xz+normal.xz*8.)*vec2(1.,-1.);
  vec2 extent=vec2(textureSize(glassGrid,0)-1);
  vec2 point=clamp((site/vec2(512.,256.)+vec2(.5,0.))*extent,vec2(0.),extent-.001);
  ivec2 cell=ivec2(point);
  vec2 f=fract(point);
  // Split the cell along its diagonal, using the same weights from
  // either triangle. Most panes have one common capture on all corners.
  ivec2 stepTo=f.x>f.y ? ivec2(1,0) : ivec2(0,1);
  vec4 a=texelFetch(glassGrid,cell,0);
  vec4 b=texelFetch(glassGrid,cell+stepTo,0);
  vec4 c=texelFetch(glassGrid,cell+ivec2(1),0);
  float level=log2(max(.25,dist*.028))+.25+detailBias;
  vec3 first=localView(a,ray,level);
  vec3 second=b.w==a.w ? first : localView(b,ray,level);
  vec3 third=c.w==a.w ? first : c.w==b.w ? second : localView(c,ray,level);
  vec3 env=first*(1.-max(f.x,f.y))+second*abs(f.x-f.y)+third*min(f.x,f.y);
  return mix(env,skyReflection(ray),smoothstep(85.,150.,dist));
}
#endif
#ifdef FINISHES
${finishShader}
#endif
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
    #ifdef CAMPUS
      // Shared crowns extend through the walls of the classroom and
      // rehearsal room. Clip just these interior volumes, leaving the
      // leaves visible through the windows and the indoor plants intact.
      if(world.x>-3.65 && world.x<6.42 && world.z>-91.5 && world.z< -83.
         && world.y>4.5 && world.y<8.4)discard;
      if(world.x>163.56 && world.x<175.91 && world.z> -220.30 && world.z< -210.55
         && world.y>.84 && world.y<6.57)discard;
    #endif
    #ifdef SPRIG
      vec4 tile = texture2D(leaves,leafUV,detailBias);
      if(tile.a < .45) discard;
      albedo *= tile.rgb;
    #endif
    #if defined(CROWN) || defined(SHOOT)
      if(leafUV.y>-.5){
        float x=abs(leafUV.x), y=leafUV.y;
        float w=4.*y*(1.-y);
        if (x>w*(1.13-.32*y)) discard;
        albedo*=texture2D(leafRelief,vec2(.5+.5*leafUV.x,y),detailBias).r*(255./156.);
      }
    #endif
    #ifdef HERB
      // Fade out the midrib and the curled edges before they become subpixel.
      float across=2.*abs(leafUV.x-.5);
      float rib=1.-smoothstep(.01,.115,across);
      float rim=smoothstep(.65,1.,across);
      float fine=1.-smoothstep(.05,.42,fwidth(across));
      float stripes=texture2D(grainTex,leafUV*vec2(.043,.081)+.031,detailBias).r-.5;
      albedo*=1.+(.53*rib+.23*rim-.17*across+stripes*.86)*fine;
    #endif
    #ifdef TRUNK
      if(hasBark && dist<26.) {
        vec3 p=bark.xyz/1.27;
        vec3 grain=vec3(texture2D(barkTex,p.zy,detailBias).r,
                        texture2D(barkTex,p.xz,detailBias).r,
                        texture2D(barkTex,p.xy,detailBias).r);
        float ridges=relief(dot(barkWeight,grain));
        // The thin coat of lime leaves the relief visible but mutes the grain.
        float paint=step(.45,base.r);
        float tone=mix(1.27+.38*ridges,1.+.15*ridges,paint);
        #ifdef FINISHES
          if(finishZone.x>0. && reflection==0.) finishBark(p,paint,dist,n,tone);
        #endif
        tone*=.56+.44*smoothstep(-.035,.32,bark.w+.024*ridges);
        albedo*=mix(max(.25,tone),1.,smoothstep(8.,26.,dist));
      }
    #endif
    #if defined(CROWN) || defined(SHOOT)
      rgb = albedo;
    #else
      float light = dot(n,sunDir);
      float glow = smoothstep(-.48,1.,light);
      float scatter = pow(max(dot(-v,sunDir),0.),3.);
      float height = smoothstep(-.3,8.,world.y);
      rgb = albedo * (vec3(.16,.215,.235) + vec3(.72,.62,.474)*glow + .25*scatter)
              * mix(.68,1.05,height)*vec3(.82,.86,.84);
    #endif
  #else
    n = faceforward(n, -v, n);
    int k = int(kind+.5);
    #ifdef CAMPUS
      bool pavement=k>=32;
      if(pavement)k-=32;
    #endif
    float sun = max(0.,dot(n,sunDir));
    vec3 amb = mix(vec3(.179,.147,.13),vec3(.344,.454,.637),n.y*.5+.5);
    float visibleSun = visibility(n);
    vec3 radiance = amb + vec3(1.225,1.086,.878)*sun*visibleSun;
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
    #ifdef CAMPUS
      if(pavement) {
        vec2 p=vec2(world.x,-world.z);
        vec2 uv=(p-vec2(2.4,44.))/vec2(96.,64.)+.5;
        float edge=min(.5-abs(uv.x-.5),.5-abs(uv.y-.5));
        float blend=smoothstep(.0,.025,edge);
        vec3 bake=mix(texture2D(campusLight,(p-vec2(18.,130.))/vec2(544.,272.)+.5,detailBias).rgb,
                      texture2D(lightTex,uv,detailBias).rgb,blend)*vec3(2.05,2.06,1.97);
        radiance=mix(radiance,max(vec3(.13,.13,.15),bake*bake),max(blend,hasCampusLight));
      }
      if(k==13){
        vec2 board=coord*vec2(.48,4.);
        float timber=texture2D(grainTex,board,detailBias).r;
        albedo*=.83+timber*.34;
      }
      if(k==15 || k==17) albedo*=.81+texture2D(grainTex,coord/3.3,detailBias).r*.38;
      if(k==22) {
        // Dressed stone in the library courtyard. Use the existing granite
        // map in both modes, with a finer grain over the larger mineral veins.
        float flecks = granite(mat2(5.8,1.79,-1.79,5.8)*coord,vec2(1.,1.));
        float veins = granite(mat2(1.85,-.67,.67,1.85)*coord,vec2(2.,4.));
        albedo*=max(.38,1.+1.08*flecks+.55*veins);
      }
      if(k==23) {
        vec2 p=world.xz;
        float grit = granite(mat2(7.7,2.67,-2.67,7.7)*p,vec2(3.,1.));
        float earth = granite(mat2(2.41,3.43,-3.43,2.41)*p,vec2(4.,4.));
        if (hasGrass) earth = texture2D(grassTex,p/1.18,detailBias).r-.5;
        float shade = texture2D(bedShade,(p-bedRect.xy)*bedRect.zw).r;
        albedo*=max(.23,1.+2.1*grit+2.32*earth)*shade;
      }
      if(k==16) {
        albedo*=vec3(.84,1.08,.9);
        if(hasGrass) {
          if(dist<38.) {
            // Ground-aligned across tiles, vertical on the sides of raised beds.
            vec2 p=coord/1.91;
            float blades=relief(texture2D(grassTex,p,detailBias).r);
            float patches=relief(texture2D(grassTex,mat2(.41,.46,-.46,.41)*p,detailBias).r);
            vec3 grain=vec3(.224,.195,.16)*blades+vec3(.19,.14,.127)*patches;
            albedo*=mix(max(vec3(.3),vec3(.89,1.02,1.)+grain),vec3(1.),smoothstep(9.,38.,dist));
          }
        } else {
          albedo*=.69+.62*texture2D(grainTex,coord*.6,detailBias).r;
        }
      }
      if(k==7 && abs(n.y)>.66) {
        float groove=dot(world.xz,normalize(vec2(n.z,-n.x)+.00001))*34.;
        albedo*=1.+.21*cos(groove)*(1.-smoothstep(.45,3.,fwidth(groove)));
      }
      if(k==11) {
        albedo*=vec3(.24,.31,.35);
        k=2;
      }
      if(k==12)radiance=vec3(1.65,1.58,1.49);
      else if(interior>0. && k>=10 && k<=15) {
        vec3 soft=vec3(.75,.725,.68)*(.8+.21*n.y+.10*n.x);
        radiance=mix(radiance,soft,.89)+vec3(.22,.19,.16)*sun*visibleSun;
        if(contactRect.z>0. && n.y>.55) {
          vec2 xy=(vec2(world.x,-world.z)-contactRect.xy)/contactRect.zw;
          if(all(greaterThan(xy,vec2(0.)))&&all(lessThan(xy,vec2(1.)))) {
            vec2 floorData=texture2D(contact,xy).rg;
            float h=floorData.r*24.;
            float occlusion=floorData.g;
            float weight=1.-smoothstep(.075,.29,abs(world.y-h));
            radiance*=mix(1.,max(.29,occlusion*occlusion*1.11),weight*.84);
          }
        }
      }
    #endif
    rgb = radiance*albedo;
    #ifdef FINISHES
      if(finishZone.x>0. && reflection==0. && dist<32.)
        finishSurface(k,n,v,coord,visibleSun,dist,radiance*base,rgb);
    #endif
    if(k==2 || k==4 || k==18) {
      vec3 r = reflect(-v,n);
      #ifdef CAMPUS
        // Derivatives across the longitude seam otherwise pick the
        // coarsest mip, leaving a dotted stripe on polished sculpture.
        vec2 uv=sphereUV(r);
        vec2 dx=dFdx(uv),dy=dFdy(uv);
        dx.x-=round(dx.x);
        dy.x-=round(dy.x);
        float spread=exp2(k==18?.88:1.25);
        vec3 env=k==2?glazing(r,n,dist):
                 k==18?textureGrad(silver,uv,dx*spread,dy*spread).rgb:
                       textureGrad(probe,uv,dx*spread,dy*spread).rgb;
      #else
        vec3 env=texture2D(probe,sphereUV(r),k==4?1.25:1.7+detailBias).rgb;
      #endif
      float fresnel = pow(1.-abs(dot(v,n)),4.);
      if(k!=2) {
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
  #ifdef CAMPUS
    haze=smoothstep(56.,330.,dist)*mix(1.45,.13,smoothstep(18.,125.,cameraPosition.y));
  #endif
  rgb = mix(rgb,vec3(.72,.809,.885),.32*haze);
  #ifdef CAMPUS
    if(cameraPosition.y>50.) {
      vec2 edge=max(abs(world.xz-vec2(15.,-130.))-vec2(241.,111.),vec2(0.));
      rgb=mix(rgb,vec3(.77,.831,.835),smoothstep(0.,100.,length(edge)));
    }
  #endif
  rgb = max(vec3(0.),rgb);
  gl_FragColor = vec4(rgb,1.);
  #include <colorspace_fragment>
}`

export function makeSurfaces(textures, campus = false, finishShader = '') {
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
    ...(campus && {
      finishMap: { value: null },
      finishZone: { value: new T.Vector2() },
      silver: { value: textures.probe },
      campusSky: { value: textures.sky },
      glassGrid: { value: null },
      glassViews: { value: null },
      glassLayout: { value: new T.Vector4(0, 0, 0, 0) },
      glassNearA: { value: null },
      glassNearB: { value: null },
      glassBlocks: { value: new T.Vector4(-1, -1, 1, 1) },
      leafRelief: { value: null },
      leafEye: { value: new T.Vector3(0, -999, 0) },
      leafRange: { value: new T.Vector2() },
      barkTex: { value: null },
      grassTex: { value: null },
      bedShade: { value: null },
      bedRect: { value: new T.Vector4() },
      hasBark: { value: false },
      hasGrass: { value: false },
      campusLight: { value: null },
      hasCampusLight: { value: 0 },
      interior: { value: 0 },
      contact: { value: null },
      contactRect: { value: new T.Vector4(0, 0, 0, 0) },
    }),
  }
  const fragmentShader = frag('')
  const finished = finishShader && frag(finishShader)
  const solid = (defines) =>
    new T.ShaderMaterial({
      vertexShader: vertex,
      fragmentShader: defines.FINISHES ? finished : fragmentShader,
      side: T.DoubleSide,
      uniforms,
      defines: campus ? { CAMPUS: 1, ...defines } : defines,
    })
  const sky = new T.ShaderMaterial({
    defines: campus ? { CAMPUS: 1 } : {},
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
        #ifdef CAMPUS
          if(cameraWorld[3].y>50.)rgb=mix(vec3(.77,.831,.835),rgb,smoothstep(.0,.35,d.y));
        #endif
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
      #ifdef LAKE
        wet=mix(vec3(.028,.088,.063),reflected,.27+.62*fresnel)+.017*n;
      #endif
      gl_FragColor=vec4(wet,1.);
      #include <colorspace_fragment>
    }`,
  })
  return {
    static: solid(finished ? { FINISHES: 1 } : {}),
    floor: solid({ GROUND: 1 }),
    branch: solid({ GREENERY: 1 }),
    ...(campus && {
      trunk: solid({ GREENERY: 1, TRUNK: 1, ...(finished && { FINISHES: 1 }) }),
      crown: solid({ GREENERY: 1, CROWN: 1 }),
      shoot: solid({ GREENERY: 1, SHOOT: 1 }),
      herb: solid({ GREENERY: 1, HERB: 1 }),
    }),
    leaf: solid({ GREENERY: 1, SPRIG: 1 }),
    sky,
    water,
    uniforms,
  }
}
