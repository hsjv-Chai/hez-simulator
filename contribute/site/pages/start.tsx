import {createRoot} from 'react-dom/client';
import {gunzipSync,strFromU8} from 'fflate';
import Intake from '../app/Intake';
import Progress from '../app/progress/page';
import Privacy from '../app/privacy/page';
import {Footer} from '../app/Common';
import '../app/globals.css';
import '../app/studio.css';
import '../app/picker.css';

// Unpack the two maps without an additional network request. They share most paths.
const assets=(globalThis as {__hzAssets?:Record<string,string>}).__hzAssets;
if(assets?.['/picker/plans.gz']){
 const bytes=Uint8Array.from(atob(assets['/picker/plans.gz']),c=>c.charCodeAt(0));
 const [overview,before,from,length,after]=JSON.parse(strFromU8(gunzipSync(bytes))) as [string,string,number,number,string];
 const data=(svg:string)=>'data:image/svg+xml;charset=utf-8,'+encodeURIComponent(svg);
 assets['/picker/overview.svg']=data(overview);
 assets['/picker/ground.svg']=data(before+overview.slice(from,from+length)+after);
 delete assets['/picker/plans.gz'];
}

// The QR code, root and legacy links all start at the same file chooser.
// No network probe, intermediate map, login screen or automatic navigation.
const q=new URLSearchParams(location.search);
const page=q.get('progress')==='1'?<Progress/>:q.get('privacy')==='1'?<Privacy/>:null;
createRoot(document.getElementById('root')!).render(page?<>{page}<Footer/></>:<Intake/>);
