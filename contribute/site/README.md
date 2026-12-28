# 杭二拾光 · 投稿站源码

[扫码入口](https://loughshinny102.github.io/HZ2-Binjiang/contribute/)　·　[投稿说明](../)　·　[直接打包](https://loughshinny102.github.io/HZ2-Binjiang/contribute/?offline=1)　·　[原站收件](https://hez-binjiang-photo.scentedwatermelon4.chatgpt.site/)

`hez-simulator` 和 `HZ2-Binjiang` 共用一个收件站、一份客户端和同一张二维码。这里只维护源码。日常调整不用另开收件站，**请勿提交照片、压缩包、回执码、账号信息、绑定配置或运行目录**。

## 入口与离线包

从本目录运行，使用 Node.js 22.13 及以上和 npm。

```sh
npm ci --include=dev --include=optional
npm test
```

1. 检查客户端类型、36 个历史地点标识、56 个选区、7 个室内切片、16 个内嵌文件和两段脚本的完整性。生成的 `dist/index.html` 可直接在本机打开。
2. 将这一个文件原样同步到 [HZ2-Binjiang/docs/contribute/index.html](https://github.com/Loughshinny102/HZ2-Binjiang/tree/main/docs/contribute)，核对 SHA-256。保留许可和源码说明。两个仓库的 `contribute/qr.png` 与 `qr.svg` 指向同一固定地址。
3. 扫码后，第一段小脚本在内嵌模型加载前发起不携带凭据的 `GET /api/ready` 探测。服务可达时打开原站，超时或失败时直接显示校园地图，可重试原站、带选点到 GitHub 公开表单或在本机打包。加 `?offline=1` 或直接从文件打开可跳过探测。[公开选点页](https://loughshinny102.github.io/HZ2-Binjiang/contribute/?locate=1) 同样跳过探测。两个页面都可以先选点再转到本机打包，位置只在当前标签内传递。若同时有旧的楼名链接，以新落点为准。重新打开私密站可导入 ZIP。
4. ZIP 包内包含处理后的 JPEG、位置、时间、授权和摘要。请妥善保管。回到原站点“备用 → 导入投稿包”，检查后重新确认授权。在线回执才表示送达。

## 地点与投稿

- [选点](app/locator/)与[校区数据](geometry/)使用同一套世界坐标。选照片后点地图，精确位置可在三维表面再次点选。切换到室内后需要点具体物件或地面。未收录的地方点「手填位置」，空白区域必须补充文字。手填项的平面点是参考位置。
- 手机进入三维后，左下角摇杆移动，轻推慢走，松手停下。另一只手可同时拖动转头。两根手指都放在画面上可平移或缩放。停下后轻点画面选位置。俯视图保留单指平移和自由落针。
- 电脑拖动鼠标、按方向键或手机单指拖动时，摄像机原地转头。向右拖向右看，向上拖向上看。「朝北」只改朝向。「回到标记」可重新对准已选位置。W 沿当前视线向前，S 后退，A、D 左右平移，Q、E 调整高度。右键拖动或 Shift 加拖动平移，滚轮缩放，回车在中心落针。选择看台后通道时自动剖开上方楼板，右上角按钮可以恢复全貌。
- [摇杆输入](app/locator/joystick.ts)沿用 [HZ2-Binjiang 的步行摇杆](https://github.com/Loughshinny102/HZ2-Binjiang/blob/98828f1d25f9cb51816330c9222a699a583a938a/src/stroll.js#L175-L191)（HZ2-Binjiang contributors，2026，GPL-3.0-or-later）。保留 4 像素中心死区、圆形限幅与指针捕获，接到选点页的 [WASD 相机](app/locator/camera.ts)。推杆向前可沿视线靠近楼层和立面。摇杆与画布各自跟踪手指，联动期间的触摸不会改动图钉。
- [表单](app/Intake.tsx)和[校验](lib/form.ts)由在线和离线入口共用。`details.target` 在 v2 包中记录照片中的位置，含 `frame=bj31`、类型、模型 XYZ（米）、部件及可选室内标识。平面点与手填位置的 Z 为 null。`virtualEye` 是点选时的虚拟观察点，便于审核时从同侧复看。原 v1 的 `details.pin` 是旧底图上归一化的拍摄机位，沿用[原图说明](public/map-meta.json)，与新落点独立保存。
- [公开选点页](offline/start.tsx)不读取投稿文件。用户可复制地点或主动带入公开表单，使用[GitHub 表单字段 id](https://docs.github.com/en/communities/using-templates-to-encourage-useful-issues-and-pull-requests/syntax-for-githubs-form-schema) `place` 预填文字。表单仍支持直接输入，照片在 GitHub 内另行选择。
- `details.taken` 默认值为 `近期照片`，旧照可用 `旧照片` 表示年份不详，或只填四位年份。导入旧包时保留空值、年份、年月或完整日期。新选图不从 EXIF 填入具体日期。
- [接口](app/api/%5Baction%5D/route.ts) 校验批次、图像与权限。[表结构](db/schema.ts) 和 [迁移](drizzle/) 与接口一同维护。离线打包无需数据库或平台账号。

## 在独立的测试环境复核收件站

仅在需要验证服务端时执行。使用官方 Sites Vinext 空白工程，保留平台的身份网关、`app/chatgpt-auth.ts`、请求适配器和本项目独立配置。此仓库不包含第三方托管模板、生产项目标识、生产存储或密钥。

下例在本目录旁放置一套新的 `portal-test` 模板。预检不会写文件。应用脚本允许空 SQLite 迁移记录，拒绝已有迁移、被修改的同名文件和已安装的工程。已在 Sites 1.1.7 空模板上验证。其他版本请先对照模板差异。

```sh
node scripts/install-in-starter.mjs ../portal-test
node scripts/install-in-starter.mjs ../portal-test --apply
cd ../portal-test
```

在测试工程中将独立 D1 绑定为 `DB`，私有 R2 绑定为 `BUCKET`。对照模板说明设置绑定名。仅对空白**本机数据库**执行下方初始迁移。运行前确认没有连接生产数据。

```sh
npm install --include=dev --include=optional
npm run build
npx tsc --noEmit
node --import ./scripts/sites-env.mjs ./node_modules/wrangler/bin/wrangler.js d1 execute DB --local --config dist/server/wrangler.json --persist-to .wrangler/state --file drizzle/0000_grey_sugar_man.sql
npm run dev -- --hostname 127.0.0.1 --port 5417
```

开发服务器仅限本机，使用模板的模拟身份。对外收件需要平台的可信身份网关和密文变量 `HZ_OWNER_EMAIL`，不要直接公开带有模拟登录的服务。若更改域名，须同步更新 [SITE 和 GATE](lib/intake.ts)、就绪接口的跨域来源、离线页测试及相应文档。若共用入口改变，还要重新制作并逐一解码二维码。

## 复验清单

`npm test` 完成后，可选用 Playwright 和 Pillow 检查手机上的实际画面。测试只打开本地 `dist/index.html?locate=1`，会拦截网络请求，无需照片和账号。先在独立 Python 环境中运行以下命令。

```sh
python -m pip install playwright Pillow
python -m playwright install webkit chromium
python scripts/check-picker-browser.py --browser webkit
python scripts/check-picker-browser.py --browser chromium
```

也可以用 `--browser edge` 调用已安装的 Edge。脚本会检查七处室内切片、选点后切换横竖屏、看台后通道与手填位置，并复核摇杆松手停止、原地转向、返回标记、边缘图钉和本机预选。Chromium 和 Edge 还会模拟两只手同时移动与转向，检查误落针和触摸取消。检查浏览器截图能发现一种仅验算坐标会漏掉的故障，即图钉仍在，模型却已消失。

### 投稿和审核

- 用合成图检查多图、遮挡、地图与地点预选、视频选帧、打包后重新导入。逐张核对时间、朝向和授权。导入后须再次确认。
- 在线提交后，用私密回执查询进度并撤回测试数据。匿名访问不能读照片。仅在隔离的测试库检查审核、下载、核对摘要与删除。
- 所有者在 [审核页](https://hez-binjiang-photo.scentedwatermelon4.chatgpt.site/review) 管理审核员。协作者登录后申请 48 小时有效的协作码，私下核实身份再授权。GitHub 协作权限不含照片访问权。

## 许可与来源

业务代码按 [GPL-3.0-or-later](LICENSE) 分发。[第三方依赖](THIRD-PARTY.md) 保留原有许可。

## 校园选点资料

室外原作署名 [HZ2-Binjiang contributors](https://github.com/Loughshinny102/HZ2-Binjiang)（[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)）。选点图与三维数据取自 [hez-simulator 整校工程 v1.2.0](https://github.com/hsjv-Chai/hez-simulator/tree/v1.2.0/Campus-Interior/public) 及[联合校正 r2](https://github.com/hsjv-Chai/hez-simulator/tree/3286376163dd06d42f11901ac93fb1a422b0bab2/Campus-Interior/public/geometry)，保留各自上游来源与许可。变更包括俯视投影、图层配色、地名标注、外壳减面、室内剖切、部件分组与坐标量化。

地图来源为 [OpenFreeMap](https://openfreemap.org/) · [© OpenMapTiles](https://openmaptiles.org/) · [© OpenStreetMap contributors](https://www.openstreetmap.org/copyright)（[ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/)）。投稿照片不包含在发布文件中。
