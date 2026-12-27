import {chatGPTSignInPath,chatGPTSignOutPath} from '../chatgpt-auth';
import {Header} from '../Common';
import Review from './Review';

export const dynamic='force-dynamic';
export const metadata={title:'收件审核 · 杭二滨江'};
export default function Page(){
 return <><Header back/><Review login={chatGPTSignInPath('/review')} logout={chatGPTSignOutPath('/')}/></>
}