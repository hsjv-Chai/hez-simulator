import type { Metadata, Viewport } from 'next';
import './globals.css';
import './studio.css';
import './picker.css';
import {Footer} from './Common';

export const metadata: Metadata = {
  title: '杭二拾光 · 校园照片投稿',
  description: '杭州二中滨江校区照片投稿。可免登录私密提交，也可通过 GitHub 公开投稿。',
  icons: {icon:'/favicon.svg'},
  referrer: 'no-referrer',
  robots:{index:false,follow:false}
};
export const viewport:Viewport={width:'device-width',initialScale:1,themeColor:'#ffffff'};
export default function RootLayout({children}:{children:React.ReactNode}){
 return <html lang="zh-CN"><body>{children}<Footer/></body></html>
}
