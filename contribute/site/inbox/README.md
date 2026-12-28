# 杭二拾光收件端

[统一投稿页](https://loughshinny102.github.io/HZ2-Binjiang/contribute/) · [收件审核](https://hz2-binjiang-inbox.netlify.app/review/) · [历史收件箱](https://hez-binjiang-photo.scentedwatermelon4.chatgpt.site/review)

## 访问范围

- Pages 只负责显示界面、去除图片元数据和标位置。点提交时向新收件端发起一组投稿。每张图片最多 8 MiB，每组最多 9 张。分段上传按 3 MiB 切分，每张合并后检查 SHA-256、JPEG 结构和尺寸。完成后重复确认仍返回同一回执。
- 24 位回执只存摘要。持码人能看进度或撤回整组，无法查看照片。新码首位为数字 1。旧码保持原路径处理。
- 审核只走收件端同源请求，独立于 GitHub。私有照片保存在站点的 Netlify Blobs，接口检查有效身份，响应不缓存。原图、回执码和登录码都不进仓库。
- 每张照片沿用对应地点、授权和摘要。未上传完的记录满 24 小时后，在下一轮收件或读取审核列表时分批清理。已收齐的投稿保留到撤回或管理员移除。已经下载的副本需另行处理。

## 管理员登录

在受信任的本机使用已登录的 Netlify CLI。把环境变量 `NETLIFY_SITE_ID` 指向自己的收件项目，在安装 Netlify CLI 的目录运行 `node <源码目录>/inbox/owner.mjs`。脚本要求当前目录下有 `node_modules/netlify-cli/bin/run.js`，本次验证使用 27.33.0。命令只将一次性口令的摘要及失效时间写入这个项目的私有存储。

在同一台设备的[审核页](https://hz2-binjiang-inbox.netlify.app/review/)输入命令输出的 20 位登录码。有效期 10 分钟，只能使用一次。登录后会替换原管理员会话，有效期 30 天，点「退出」会立即注销。不要在聊天或 Issue 中粘贴登录码。

协作者打开审核页，选择「协作者申请审核权限」，私下把 12 位协作码交给所有者。所有者在「管理审核员」中核对身份后授权。申请有效期 48 小时，授权仅对申请时的浏览器有效，从申请日起最长 30 天。换设备、退出或到期后需重新申请。审核员可以取图、打包和更新进度，移除投稿和授予权限仅限所有者。

## 测试与部署

运行前确认目标是自己的独立项目。换域名时同步更新 `lib/intake.ts` 的站点地址、构建检查与来源测试，避免把副本的投稿发到原站。仅开放新项目的访客访问。不要改团队默认设置或其他项目。

```sh
npm ci --include=dev --include=optional
npm test
python scripts/check-delivery-browser.py --browser edge
python scripts/check-delivery-browser.py --browser webkit
```

在源码目录执行。浏览器测试需要 Playwright 和 Pillow。单元测试在内存里运行，浏览器测试拦截所有请求，均不写入线上收件箱。构建输出彼此独立。

| 文件 | 用途 |
| --- | --- |
| `dist/pages/` | 将 `index.html` 及其引用的两份 `picker/*.dat` 原样复制到 HZ2-Binjiang 的 `docs/contribute/` |
| `dist/inbox/web/` | Netlify 公开网页，仅含审核界面、资源和开源许可 |
| `dist/inbox/functions/` | Netlify 服务端，禁止放在公开静态资源目录 |

使用 Netlify CLI 进入 `dist/inbox` 目录。先检查 `NETLIFY_SITE_ID`，再用 `netlify deploy --no-build --dir web --functions functions --json` 生成草稿。草稿使用独立的 `hz2-qa-<部署编号>` 存储，正式域名使用 `hz2-campus-v1`。以预览地址直连验证预检、测试卡上传、审核下载、进度与撤回。可在预览时将对应的草稿存储名作为 `owner.mjs` 的唯一参数。

通过后才在相同命令加 `--prod` 发布。每次成功发布会消耗团队共享额度，日常改投稿页无需重发后端。先直连验证正式服务，再更新 Pages。GitHub Pages 保持原网址和二维码。发布后用不同位置的两张纯色卡复核，下载比对地点与图片摘要，撤回并确认审核列表中已移除。调试日志只输出路径、状态和时间，避免记录 Cookie、回执、图片和授权明细。

[Netlify 计费规则](https://docs.netlify.com/manage/billing/billing-for-credit-based-plans/how-credits-work/) · [函数限制](https://docs.netlify.com/build/functions/overview/) · [存储说明](https://docs.netlify.com/build/data-and-storage/netlify-blobs/) · [服务端依赖许可](https://github.com/netlify/primitives/tree/main/packages/blobs)
