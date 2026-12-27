import type { Metadata, Viewport } from 'next';
import './globals.css';
import './studio.css';
import {Footer} from './Common';

export const metadata: Metadata = {
  title: '杭二拾光 · 校园照片投稿',
  description: '为杭州二中滨江校区开源模型补充实景照片。点选地图，标明日期和拍摄方向，无需 GitHub 账号。',
  icons: {icon:'/favicon.svg'},
  referrer: 'no-referrer',
  robots:{index:false,follow:false}
};
export const viewport:Viewport={width:'device-width',initialScale:1,themeColor:'#f6f9ff'};
export default function RootLayout({children}:{children:React.ReactNode}){
 return <html lang="zh-CN"><body>{children}<Footer/></body></html>
}
