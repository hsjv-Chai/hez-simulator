// The last available fragment sampler on a 16-unit WebGL 2 implementation.
// Do not add a shadow pass, another copy of the glass atlas or a live mirror.
export const finishShader = `
uniform sampler2D finishMap;
uniform vec2 finishZone; // 1 tower, 2 campus, 3 interior, 4 local study; strength

// Each of eight tiles is periodic with an inset of 1/16 on all sides. Derive mips
// before wrapping UVs; retire the detail before the gutter becomes subpixel.
const vec2 sheetSize=vec2(2048.,1024.);
const vec2 inset=vec2(.21875,.4375);
vec2 sheetUV(vec2 tile, vec2 uv) {
  return (tile+.0625)*vec2(.25,.5)+inset*fract(uv);
}
vec3 micro(vec2 tile, vec2 uv) {
  vec2 dx=dFdx(uv), dy=dFdy(uv);
  float footprint=max(dot(dx,dx),dot(dy,dy));
  vec2 st=sheetUV(tile,uv);
  vec3 tex=textureGrad(finishMap,st,inset*dx,inset*dy).rgb;
  return (tex-.5)*7.5*(1.-smoothstep(.0008,.0036,footprint));
}
float insideBox(vec2 p, vec2 lo, vec2 hi) {
  vec2 edge=max(lo-p,p-hi);
  return 1.-smoothstep(0.,2.,max(edge.x,edge.y));
}

#ifdef TRUNK
void finishBark(vec3 p, float paint, float dist, inout vec3 n, inout float tone) {
  float weight=finishZone.y;
  // Keep the same local projections as the visible ridges, including limbs.
  vec3 grain=micro(vec2(3.,1.),p.zy)*barkWeight.x+
             micro(vec2(3.,1.),p.xy)*barkWeight.z;
  vec3 tangent=vec3(n.z,0.,-n.x);
  vec3 change=tangent*grain.x+vec3(0.,grain.y*.75,0.);
  n=normalize(n+weight*mix(.155,.075,paint)*change*(1.-smoothstep(5.,18.,dist)));
  tone*=1.-weight*(.045*grain.z+.13*(1.-smoothstep(.06,.46,bark.w)));
}
#else
flat varying float finishId;
${FINISH_IDS}
const vec3 along=vec3(.70710678,0.,-.70710678);
const vec3 windowDir=vec3(.70710678,0.,.70710678);
const vec3 seatU=vec3(.8,.11,-.59);
const vec3 seatV=vec3(.27,.84,.47);
const vec3 desk=vec3(-35.0663,12.573,-72.1731);

// Four non-repeating masks in the alpha channel, unrelated to tiled UVs.
// A sample outside its bounds must never clamp to an adjacent mask.
float deposit(vec2 p, vec2 origin, vec2 scale, vec2 offset, vec2 size) {
  vec2 uv=(p-origin)*scale;
  if(any(lessThan(uv,vec2(1.))) || any(greaterThanEqual(uv,size-1.))) return 0.;
  return clamp((1.-textureLod(finishMap,(offset+uv+.5)/sheetSize,0.).a)*(255./31.),0.,1.);
}

// The three adjacent window bays measured in the model's rotated lounge
// frame. Project the reflected ray onto the actual window plane. Rougher
// surfaces see a broad soft source; steel can resolve the crossbars.
vec3 loungeLight(vec3 ray, float rough) {
  vec3 p=world-desk;
  float cosine=dot(ray,windowDir);
  float path=(1.955-dot(p,windowDir))/max(.08,cosine);
  vec3 hit=p+ray*path;
  vec2 point=vec2(dot(hit,along),hit.y)-vec2(1.39,1.79);
  float blur=.055+min(2.6,abs(path))*rough*rough*2.7;
  vec2 halfSize=vec2(1.965,1.68);
  vec2 mask=1.-smoothstep(halfSize-blur,halfSize+blur,abs(point));
  float bars=min(abs(abs(point.x)-.655),abs(point.y-.2));
  float frame=mix(1.,smoothstep(.0,.05+blur,bars),.095/(.095+blur));
  float light=mask.x*mask.y*frame*smoothstep(.01,.45,cosine)*step(0.,path);
  float ceiling=smoothstep(-.3-rough,.28+rough,ray.y);
  vec3 room=mix(vec3(.118,.079,.053),vec3(.29,.28,.26),ceiling);
  return room + vec3(.81,.95,1.04)*light*(.66+.42*ceiling);
}

void finishSurface(int k, vec3 n, vec3 v, vec2 coord, float shadow, float dist, vec3 untextured, inout vec3 rgb) {
  int f=int(finishId+.5);
  bool brick=k==1;
  bool lawn=k==16 || f==TURF;
  bool stone=k==3 || k==6 || k==22 || f==PAVING;
  bool roof=k==7 || f==ROOF;
  bool soil=k==23;
  if(f==0 && !brick && !lawn && !stone && !roof && !soil) return;
  float weight=finishZone.y*(1.-smoothstep(15.,32.,dist));
  bool indoor=finishZone.x!=2.;
  bool room=finishZone.x==1. && abs(world.y-13.91)<1.7 &&
            insideBox(world.xz,vec2(-38.,-76.),vec2(-32.,-70.))>.5;
  bool wood=f==WALNUT || f==UPRIGHT || f==BENCH || f==TIMBER || f==PLANK;
  bool steel=f==BRUSHED, rail=f==ENAMEL, ceramic=f==GLAZED;
  bool leather=f==LEATHER, cloth=f==TEXTILE, bark=f==BARK;
  bool road=f==ASPHALT, rubber=f==RUBBER;
  bool top=abs(n.y)>.7;
  float nearDetail=1.-smoothstep(7.,23.,dist);
  // Leave the original veins, bed occlusion, colour markings, and roof
  // profile in place. Replace generic micro-noise only on tagged finishes.
  vec3 body=road || rubber || (stone && k!=22) || ceramic || f==TERRACOTTA || wood ?
            untextured : rgb;
  float dust=0.;
  vec2 p=vec2(world.x,-world.z);
  if(top && finishZone.x!=4.) {
    if(lawn && world.y<1.42)
      dust=deposit(p,vec2(-240.,0.),vec2(3.),vec2(0.),vec2(1536.,768.));
    if(room && ceramic && abs(world.y-12.573)<.025)
      dust=deposit(p,vec2(-39.,69.),vec2(32.),vec2(1536.,768.),vec2(256.));
    if(!indoor && stone) {
      if(abs(world.y-.88543)<.035)
        dust=deposit(p,vec2(-57.,106.),vec2(24.),vec2(1536.,0.),vec2(512.,768.));
      else if(abs(world.y-.38)<.18)
        dust=deposit(p,vec2(-135.,53.),vec2(12.,5.),vec2(0.,768.),vec2(512.,256.));
    }
  }
  // Project in metres, never in tile-local GLB coordinates. Use fixed axes
  // for curves so changing normals cannot rotate the pattern around a post.
  vec3 U=top ? vec3(1.,0.,0.) : normalize(vec3(n.z,0.,-n.x)+vec3(.00001));
  vec3 V=top ? vec3(0.,0.,1.) : vec3(0.,1.,0.);
  vec2 tile=vec2(0.,1.);
  vec2 uv=coord/(stone?1.55:.9);
  float wheelWear=0.;
  if(wood) {
    tile=vec2(1.,0.);
    if(f==WALNUT) {
      U=windowDir;
      V=top?along:vec3(0.,1.,0.);
    } else if(f==BENCH) {
      U=vec3(.999316,0.,-.03699);
      V=top?vec3(.03699,0.,.999316):vec3(0.,1.,0.);
    } else if(f==UPRIGHT && !top) {
      V=abs(n.x)>.7?vec3(0.,0.,1.):vec3(1.,0.,0.);
      U=vec3(0.,1.,0.);
    } else if(f==PLANK && top) {
      U=vec3(0.,0.,1.);
      V=vec3(1.,0.,0.);
    }
    uv=vec2(dot(world,U),dot(world,V))/vec2(1.34,.52);
  } else if(leather || cloth) {
    tile=vec2(0.);
    uv=room ? vec2(dot(world,seatU),dot(world,seatV))/.198 :
              (top?world.xz:vec2(world.x+world.z,world.y))/(cloth?.14:.23);
  } else if(ceramic) uv=coord/1.75;
  else if(brick) {
    tile=vec2(2.,0.);
    uv=coord/vec2(2.34,2.23);
  } else if(lawn || soil) {
    tile=vec2(2.,1.);
    uv=coord/(soil?.94:1.91);
  } else if(bark) {
    tile=vec2(3.,1.);
    uv=vec2(world.x+world.z,world.y)/1.27;
  } else if(road || rubber) {
    tile=vec2(3.,0.);
    uv=mat2(.69,.25,-.25,.69)*coord*(rubber?1.65:1.);
    // Only the teaching courtyard drive has this pair of wheel tracks.
    if(road && !indoor)
      wheelWear=.085*insideBox(p,vec2(-22.,108.),vec2(35.,112.))*
                  (1.-smoothstep(.05,.52,abs(abs(world.z+110.)-.86)));
  } else if(f==COLUMN || roof || f==TERRACOTTA) {
    tile=vec2(1.);
    if(!top) U=abs(n.x)>.7?vec3(0.,0.,1.):vec3(1.,0.,0.);
    uv=vec2(dot(world,U),dot(world,V))/(roof?1.35:.94);
  } else if(steel || rail) {
    tile=vec2(1.);
    uv=vec2(world.x+world.z,world.y*6.+world.x*.41);
  }

  vec3 detail=micro(tile,uv);
  float foot=indoor?0.:(1.-smoothstep(.0,.62,world.y-.2))*(1.-abs(n.y));
  float light=indoor?.34:shadow;
  // All matte surfaces share one normal/roughness fetch during movement.
  // Glossy fittings keep their reflected highlights as the viewer turns.
  if(detailBias==0. && !wood && !steel && !rail) {
    vec3 grain=detail*nearDetail;
    vec3 lit=body;
    if(room) {
      lit*=.896+.15*max(0.,dot(n,windowDir))+.052*n.y;
      lit*=1.-(leather?.054:.042)*grain.z;
      float rough=leather?.475-.067*max(0.,n.y):top?.27:.385;
      vec3 env=loungeLight(reflect(-v,n),rough+dust*.18);
      float grazing=pow(1.-clamp(dot(n,v),0.,1.),5.);
      lit+=env*(leather?.014+.13*grazing:top?.058+.57*grazing:.035+.25*grazing);
    } else {
      float shade=dot(sunDir,U)*grain.x+dot(sunDir,V)*grain.y;
      lit*=1.+shade*(brick?.185:lawn?.21:road?.125:.08)*(.24+.64*light);
      lit*=1.-(road?.175:lawn||stone?.12:rubber||cloth?.09:.056)*grain.z;
      if(road) lit*=1.13-wheelWear;
      if(lawn) lit*=vec3(1.14,1.12,.91)*mix(vec3(1.),vec3(1.13,.59,.48),dust);
      lit*=1.-.145*foot;
      lit+=vec3(.0048,.005,.0052)*(lawn?.18:.52+.48*light);
    }
    rgb=mix(rgb,lit*(1.-dust*(lawn?.44:room?.39:.32)),weight);
    return;
  }

  float rough=.72, slope=.085, grain=.085;
  vec3 tint=vec3(1.);
  if(wood) {
    rough=(f==BENCH?.58:f==PLANK?.455:.405)-.07*max(0.,n.y);
    slope=.032;
    grain=f==BENCH?.28:f==WALNUT?.235:.19;
    tint=f==BENCH || f==WALNUT ? vec3(1.31,1.17,.92) : vec3(1.075,1.025,.975);
  } else if(leather || cloth) {
    rough=cloth?.88:.475-.067*max(0.,n.y);
    slope=cloth?.071:.049;
    grain=cloth?.086:.054;
  } else if(steel || rail) {
    rough=(steel?.25:.46)-.07*max(0.,n.y);
    slope=steel?.023:.036;
    grain=.04;
  } else if(ceramic) {
    rough=top?.27:.385;
    slope=.018;
    grain=.042;
  } else if(brick || bark) {
    rough=.8;
    slope=.185;
    grain=bark?.107:.049;
  } else if(lawn || soil) {
    rough=.91;
    slope=.21;
    grain=.125;
  } else if(road || rubber) {
    rough=rubber?.79:.82-wheelWear;
    slope=rubber?.095:.125;
    grain=rubber?.102:.19;
    if(road) tint*=1.13-wheelWear;
  } else if(f==COLUMN || roof) {
    rough=.78;
    slope=.056;
    grain=.047;
  } else {
    rough=stone?.64:.75;
    slope=stone?.081:.063;
    grain=stone?.12:.065;
  }
  if(road) {
    vec3 turn=micro(tile,mat2(.84,-1.08,1.08,.84)*uv);
    detail.xy=mat2(.94,-.342,.342,.94)*detail.xy;
    turn.xy=mat2(.845,.535,-.535,.845)*turn.xy;
    detail=.68*detail+.58*turn;
  }
  detail*=nearDetail;
  if(!indoor && !steel && !rail) {
    vec2 large=mat2(.051,.056,-.056,.051)*(top?world.xz:vec2(world.x+world.z,world.y));
    float mottle=clamp((textureLod(finishMap,sheetUV(tile,large),3.7).b-.5)*21.,-1.8,1.8);
    tint*=1.-(lawn?.14:road?.09:.045)*mottle;
    tint*=1.-foot*clamp(.145+.07*mottle,.03,.27);
    if(lawn)tint*=vec3(1.14,1.12,.91)+vec3(.11,-.02,-.09)*mottle;
  }
  rough+=dust*.18;
  if(lawn) {
    dust=clamp(dust*(1.12+.16*detail.z),0.,1.);
    tint*=mix(vec3(1.),vec3(1.13,.59,.48),dust);
  }
  if(room && ceramic && top) {
    float aisle=dot(world-desk,windowDir);
    rough-=.041*(1.-smoothstep(.23,.88,abs(aisle+1.7)));
  }
  rough=clamp(rough+.065*detail.z,.17,.96);
  vec3 bend=(U*detail.x+V*detail.y)*slope;
  vec3 Nf=normalize(n+bend-n*dot(n,bend));
  vec3 l=room?normalize(vec3(.7,.56,.66)):sunDir;
  float ndl=max(dot(Nf,l),0.);
  float response=room ? .45 : mix(.24,.88,light);
  float diffuse=1.+(ndl-max(dot(n,l),0.))*response+.22*(Nf.y-n.y);
  vec3 lit=body*tint*max(.32,1.-grain*detail.z)*diffuse;
  if(room) lit*=.896+.15*max(0.,dot(n,windowDir))+.052*n.y;
  float facing=clamp(dot(Nf,v),0.,1.);
  float edge=1.-facing;
  float fresnel=edge*edge*edge*edge*edge;
  vec3 ray=reflect(-v,Nf);
  vec3 env;
  if(room)env=loungeLight(ray,rough);
  else {
    float sky=smoothstep(-.34-rough*.4,.26+rough*.4,ray.y);
    env=indoor ? mix(vec3(.093,.077,.061),vec3(.36,.38,.39),sky) :
      mix(vec3(.072,.062,.051),vec3(.37,.48,.62),sky)*(.45+.55*light);
  }
  float reflectance=steel?.675:leather?.029:wood?.024:ceramic?.052:rail?.042:.019;
  float coat=reflectance+(1.-reflectance)*fresnel*(1.-rough)*(1.-rough);
  float strength=1.-.83*rough;
  if(lawn || soil || cloth)strength*=.2;
  if(leather)strength*=.72;
  if(ceramic && top)strength*=1.45;
  if(steel) {
    float band=smoothstep(.0,.27,abs(ray.y+.15));
    env*=.45+.59*band;
    lit*=.19;
  }
  vec3 result=lit+env*(coat*strength);
  if(!room) {
    float nh=max(0.,dot(Nf,normalize(v+sunDir)));
    float a=rough*rough;
    float d=1.+nh*nh*(a*a-1.);
    float glint=min(2.4,a*a/(3.14159*d*d));
    result+=vec3(1.,.864,.698)*glint*ndl*light*reflectance*(lawn?.18:1.);
  }
  result*=1.-dust*(lawn?.44:room?.39:.32);
  rgb=mix(rgb,result,weight);
}
#endif
`
