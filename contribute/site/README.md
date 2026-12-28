# 杭二拾光 · 投稿站源码

[扫码入口](https://loughshinny102.github.io/HZ2-Binjiang/contribute/)　·　[投稿说明](../)　·　[收件审核](https://hz2-binjiang-inbox.netlify.app/review/)

`hez-simulator` 和 `HZ2-Binjiang` 共用一个收件站、一份客户端和同一张二维码。这里只维护源码。日常调整不用另开收件站，**请勿提交照片、压缩包、回执码、账号信息、绑定配置或运行目录**。

## 构建免登录投稿页

从本目录运行，使用 Node.js 22.13 及以上和 npm。

```sh
npm ci --include=dev --include=optional
npm test
```

1. 检查客户端及收件端类型、36 个历史地点标识、56 个选区、7 个室内切片、16 个内嵌文件和内嵌脚本的完整性。本地打开 `dist/index.html` 可测试选图和选点，收件只向正式站点与指定的 Pages 来源开放。
2. 从 `dist/pages/` 同步 `index.html` 和它引用的两个 `picker/*.dat` 文件到 [HZ2-Binjiang/docs/contribute/](https://github.com/Loughshinny102/HZ2-Binjiang/tree/main/docs/contribute)，保持相对路径，核对三份文件的 SHA-256。保留许可和源码说明。两个仓库的 `contribute/qr.png` 与 `qr.svg` 指向同一固定地址。
3. [Pages 客户端](pages/start.tsx)和原站都直接显示「选择照片」。旧二维码、旧的选点和打包链接仍能打开这个界面。页面不会探测服务或自动跳转。查询和隐私说明分别用 `?progress=1` 和 `?privacy=1`。
4. 先部署支持逐张位置的收件站，确认 Pages 来源的预检与匿名提交正常，再更新 Pages。Pages 从同一目录按需读取三维资源，投稿请求只发往指定收件站。点击提交后建立一个批次，逐张传送处理过的 JPEG，核验完成只签发一份回执。中断后可在当前页续传。

首屏内嵌两张俯视图。点选后才读取室外模型，进入室内时读取七处场景共用的文件。静态请求不含照片、坐标或房间名。模型尚未载入时，可以直接确认地图点位。室内载入失败时，已选择的房间会填入可编辑的位置说明。

## 地点与投稿

- [选点](app/locator/)与[校区数据](geometry/)使用同一套世界坐标。选照片后点地图，精确位置可在三维表面再次点选。切换到室内后需要点具体物件或地面。地图上的任意点都能直接确认，具体位置选填。室内或未建模区域可补充门牌号、楼层或附近标志。
- 手机进入三维后，左下角摇杆移动，轻推慢走，松手停下。另一只手可同时拖动转头。两根手指都放在画面上可平移或缩放。停下后轻点画面选位置。俯视图保留单指平移和自由落针。
- 电脑拖动鼠标、按方向键或手机单指拖动时，摄像机原地转头。向右拖向右看，向上拖向上看。「朝北」只改朝向。「回到标记」可重新对准已选位置。W 沿当前视线向前，S 后退，A、D 左右平移，Q、E 调整高度。右键拖动或 Shift 加拖动平移，滚轮缩放，回车在中心落针。选择看台后通道时自动剖开上方楼板，右上角按钮可以恢复全貌。
- [摇杆输入](app/locator/joystick.ts)沿用 [HZ2-Binjiang 的步行摇杆](https://github.com/Loughshinny102/HZ2-Binjiang/blob/98828f1d25f9cb51816330c9222a699a583a938a/src/stroll.js#L175-L191)（HZ2-Binjiang contributors，2026，GPL-3.0-or-later）。保留 4 像素中心死区、圆形限幅与指针捕获，接到选点页的 [WASD 相机](app/locator/camera.ts)。推杆向前可沿视线靠近楼层和立面。摇杆与画布各自跟踪手指，联动期间的触摸不会改动图钉。
- [照片选择](app/PhotoLocations.tsx)按照片的稳定编号记录选择。可逐张标点、多选共用、全选、沿用上一张，也可单独更改。批量标记后自动切到待标照片。查看与遮挡保留原位置。
- [表单](app/Intake.tsx)在提交前要求每张照片均有位置。[校验](lib/form.ts)逐项校验 `manifest[i].location`，与该文件的摘要、尺寸保存在一起。新收件站要求每张都有位置。旧站保留整组位置的兼容逻辑，旧记录回退到 `details`。审核页按照片查看和导出，`intake.json` 的 `locations` 逐项列出文件名和位置。
- 位置的 `target` 保存 `frame=bj31`、类型、XYZ（米）、部件与可选室内标识。没有区域标签的点按 `grounds` 和 `map` 保存原坐标。纯平面点填写说明时可沿用 `manual` 与 `other`。有部件名或三维命中时，说明附在 `target.part` 的部件名之后，以 ` · ` 分隔，重开编辑时拆出，保留楼层、XYZ 和观察视角。地图和手填点 Z 为空，`virtualEye` 仅表示三维复看的虚拟观察点。旧 `details.pin` 仍按[底图说明](public/map-meta.json)解释。
- 新照片默认为近期，旧照可只填年份或留为年份不详。自愿公开的另一路径位于「更多」，打开 GitHub 表单时不携带私密照片或位置。
- [收件接口](inbox/handler.ts)只对指定 Pages 来源放行 `start`、`photo`、`finish`、`status` 和 `withdraw` 的 POST 与对应预检。匿名请求不带账户凭据，审核和取图仅限收件站同源，并在服务端校验权限。

## Netlify 收件站

[部署与维护说明](inbox/README.md)涵盖预览、发布、登录和协作。新照片保存在私有 Blobs。公开站点仅分发界面和校园模型，不把照片打包进静态网站或 Git。3 MiB 以上的文件会分段传输并在服务端核对整张摘要、尺寸和格式。审核前必须收齐整组照片。用回执可以查进度和删除，不能取图。

新旧回执同为 24 位，首位为数字 1 的新回执只发往 Netlify。旧站的码表没有数字 1，旧回执仅通过原站的查询和撤回接口处理。不要把失败的照片或回执自动重发给另一端。

## 旧站与历史回执

原有 [Sites 接口](app/api/%5Baction%5D/route.ts)、[表结构](db/schema.ts)及[迁移](drizzle/)保留，用来维护已有投稿。以下步骤仅用于本地复核旧站。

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

开发服务器仅限本机，使用模板的模拟身份。对外收件需要平台的可信身份网关和密文变量 `HZ_OWNER_EMAIL`，不要直接公开带有模拟登录的服务。若更改域名，须同步更新 [SITE 和 GATE](lib/intake.ts)、跨域来源、构建脚本的可连接地址、浏览器测试及相应文档。若共用入口改变，还要重新制作并逐一解码二维码。

## 复验清单

`npm test` 完成后，可选用 Playwright 和 Pillow 检查手机上的实际画面。两个测试都用本地构建结果和纯色测试卡，拦截所有 HTTP 请求，无需账号。选点测试还会验证旧的 `?locate=1` 链接仍以选图开始。先在独立 Python 环境中运行以下命令。

```sh
python -m pip install playwright Pillow
python -m playwright install webkit chromium
python scripts/check-picker-browser.py --browser webkit
python scripts/check-picker-browser.py --browser chromium
python scripts/check-picker-browser.py --browser webkit --pages
python scripts/check-picker-browser.py --browser chromium --pages
python scripts/check-delivery-browser.py --browser webkit
python scripts/check-delivery-browser.py --browser chromium
```

也可以用 `--browser edge` 调用已安装的 Edge。加 `--pages` 会检查实际发布版本的按需加载，确认七个室内场景只请求一次共用文件。脚本会检查七处室内切片、选点后切换横竖屏、看台后通道、空白点确认与室内说明增删，并复核摇杆松手停止、原地转向、返回标记、边缘图钉、选图前隐藏地图以及逐张与多选标记。Chromium 和 Edge 还会模拟两只手同时移动与转向，检查误落针和触摸取消。检查浏览器截图能发现一种仅验算坐标会漏掉的故障，即图钉仍在，模型却已消失。

[提交测试](scripts/check-delivery-browser.py)用内存模拟收件站。选 9 张卡片并全选标记，再单独更改第 3 张和第 5 张，给第 1 张和第 9 张共用一个留空说明的地图点。分别模拟室外模型迟迟未返回、室外模型下载失败和室内模型下载失败。第一次建立投稿时断网，重试后第 2 张上传时再断网。检查重试前后的位置与顺序、续传起点、唯一回执、查询和撤回。Chromium 还会比对上传内容与文件摘要。WebKit 的拦截接口可能省去图片正文，按每张不同的尺寸核对顺序。此测试不代表正式收件服务在线。

### 投稿和审核

- 用测试图验证一组多个位置、遮挡和视频选帧。测试提交前没有上传照片或位置，中断后续传仍只有一份回执，照片摘要与位置逐项对应。
- 在线提交后，用私密回执查询进度并撤回测试数据。匿名访问不能读照片。仅在隔离的测试库检查审核、下载、核对摘要与删除。
- 所有者在 [审核页](https://hz2-binjiang-inbox.netlify.app/review/) 管理审核员。协作者生成 48 小时内有效的协作码，私下核实身份再授权。[旧审核页](https://hez-binjiang-photo.scentedwatermelon4.chatgpt.site/review) 仍单独管理旧投稿。GitHub 协作权限不含照片访问权。

## 许可与来源

业务代码按 [GPL-3.0-or-later](LICENSE) 分发。[第三方依赖](THIRD-PARTY.md) 保留原有许可。

## 校园选点资料

室外原作署名 [HZ2-Binjiang contributors](https://github.com/Loughshinny102/HZ2-Binjiang)（[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)）。选点图与三维数据取自 [hez-simulator 整校工程 v1.2.0](https://github.com/hsjv-Chai/hez-simulator/tree/v1.2.0/Campus-Interior/public) 及[联合校正 r2](https://github.com/hsjv-Chai/hez-simulator/tree/3286376163dd06d42f11901ac93fb1a422b0bab2/Campus-Interior/public/geometry)，保留各自上游来源与许可。变更包括俯视投影、图层配色、地名标注、外壳减面、室内剖切、部件分组与坐标量化。

地图来源为 [OpenFreeMap](https://openfreemap.org/) · [© OpenMapTiles](https://openmaptiles.org/) · [© OpenStreetMap contributors](https://www.openstreetmap.org/copyright)（[ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/)）。投稿照片不包含在发布文件中。
