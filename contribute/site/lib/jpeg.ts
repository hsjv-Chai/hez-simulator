// Accept the single-frame, 8-bit JPEG subset produced by browser canvas.
// Embedded EXIF, text blocks, archives after EOI and extra payloads are not accepted.
export function validateJpeg(b:Uint8Array,w:number,h:number) {
  const end=b.length;
  if(b[0]!==0xff||b[1]!==0xd8||b[end-2]!==255||b[end-1]!==217)return false;
  const eq=(p:number,t:string)=>{for(let j=0;j<t.length;j++)if(b[p+j]!==t.charCodeAt(j))return false;return true};
  const n=(i:number)=>b[i]*256+b[i+1];
  let i=2,frame=false,scan=false,tables=0,segments=0;
  while(i<end && ++segments<2000) {
    if(b[i++]!==255)return false;
    while(b[i]===255)i++;
    const tag=b[i++];
    if(tag===217)return i===end&&frame&&scan&&tables>0;
    if(i+2>end)return false;
    const len=n(i);
    if(len<2||i+len>end-2)return false;
    if(tag===0xc0||tag===0xc1||tag===0xc2) {
      if(frame||scan||len<11||b[i+2]!==8||n(i+3)!==h||n(i+5)!==w||len!==8+3*b[i+7])return false;
      frame=true;
    }else if(tag===0xe0) {
      if(!eq(i+2,'JFIF\0')||len!==16)return false;
    }else if(tag===0xe2) {
      if(!eq(i+2,'ICC_PROFILE\0')||len<16)return false;
    }else if(tag===0xee) {
      if(!eq(i+2,'Adobe')||len!==14)return false;
    }else if(tag===0xdb){tables++}
    else if(tag===0xda){
      if(!frame||len<8||len!==6+2*b[i+2])return false;
      scan=true;i+=len;
      let used=0;
      while(i<end-1){
        const marker=b.indexOf(255,i);
        if(marker<0)return false;
        used+=marker-i;i=marker;
        if(b[i+1]===0||(b[i+1]>=0xd0&&b[i+1]<=0xd7)){i+=2;continue}
        break;
      }
      if(used===0)return false;
      continue;
    }else if(tag!==0xc4&&tag!==0xdd)return false;
    i+=len;
  }
  return false;
}
