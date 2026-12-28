import {createRoot} from 'react-dom/client';
import Intake from '../app/Intake';
import Progress from '../app/progress/page';
import Privacy from '../app/privacy/page';
import {Footer} from '../app/Common';
import '../app/globals.css';
import '../app/studio.css';
import '../app/picker.css';

// The QR code, root and legacy links all start at the same file chooser.
// No network probe, intermediate map, login screen or automatic navigation.
const q=new URLSearchParams(location.search);
const page=q.get('progress')==='1'?<Progress/>:q.get('privacy')==='1'?<Privacy/>:null;
createRoot(document.getElementById('root')!).render(page?<>{page}<Footer/></>:<Intake/>);
