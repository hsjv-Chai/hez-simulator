import {Header} from '../Common';
import {onPages,progressURL,uploadHome} from '@/lib/asset';
import {MODEL,GITHUB_UPLOAD} from '@/lib/intake';
export const metadata={title:'隐私与授权 · 杭二拾光'};

export default function Privacy(){
 return <><Header back/><main className="sheet narrow policy">
  <h1>隐私与授权</h1>
  <p>杭二拾光是同学们共同维护的校园照片征集页。私密投稿无需登录，署名可留空。</p>
  <h2>照片用途</h2>
  <p>默认仅供两个开源校园项目内部参考。照片不会公开，项目成果可以公开。</p>
  <p>选择“允许公开引用”后，两个项目可在审核后免费裁切、标注并展示照片。照片版权仍归原权利人。</p>
  <h2>公开投稿</h2>
  <p><a href={GITHUB_UPLOAD} rel="noopener noreferrer" target="_blank">GitHub 公开投稿</a>需登录，账号和附件公开。请先去掉定位并遮挡个人信息。</p>
  <h2>查进度或撤回</h2>
  <p>私密投稿凭回执码<a href={progressURL}>查询或撤回</a>。撤回会删除在线副本，无法自动收回已下载的文件和已公开的引用。</p>
  <details><summary>上传与保存细节</summary>
   <p>仅提交你有权分享的照片。选图后可遮挡人脸、姓名和车牌。提交前浏览器会去除 EXIF 和 GPS，将图片转为长边至多 4096 像素的 JPEG。视频只提交选中的静帧和时间点。</p>
   <p>新投稿默认记为近期照片，旧照可选填年份。选点标记的是照片里的位置，包含校园模型坐标、所选楼层或物件，以及复看用的虚拟视角。照片、逐张标记的地点、拍摄时间、方向、备注和授权仅供项目所有者及其批准的审核员查看。{onPages?'新投稿保存在 Netlify，旧回执仍由原站 ChatGPT Sites 处理。':'本站使用 ChatGPT Sites 和 Cloudflare 存储。'}数据可能在境外处理。服务用轮换的网络标识摘要限流，不读取手机定位。</p>
   <p>选图、遮挡和标注在当前设备上完成。点击提交后，每张照片和对应位置一起交给私密收件站。已提交的照片保存至撤回或项目清理，未上传完的记录满 24 小时后在下轮收件或审核时清理。</p>
   <p>回执仅存摘要，无法找回原码。持码者可撤回，无法查看照片。移除公开引用可通过<a href={MODEL+'/issues'}>项目问题区</a>提供公开链接。</p>
  </details>
  <a className="button primary" href={uploadHome}>返回投稿页</a>
 </main></>
}
