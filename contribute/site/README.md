# 杭二拾光 · 投稿站源码

[扫码入口](https://loughshinny102.github.io/HZ2-Binjiang/contribute/)　·　[投稿说明](../)　·　[直接打包](https://loughshinny102.github.io/HZ2-Binjiang/contribute/?offline=1)　·　[原站收件](https://hez-binjiang-photo.scentedwatermelon4.chatgpt.site/)

`hez-simulator` 和 `HZ2-Binjiang` 共用一个收件站、一份客户端和同一张二维码。这里只维护源码。日常调整不用另开收件站，**请勿提交照片、压缩包、回执码、账号信息、绑定配置或运行目录**。

## 入口与离线包

从本目录运行，使用 Node.js 22.13 及以上和 npm。

```sh
npm ci --include=dev --include=optional
npm test
```

1. 检查客户端类型、地点、地图文件、明暗线图、内嵌资源及脚本完整性。生成的 `dist/index.html` 可直接在本机打开。结果含 36 个地点，16 组明暗线图，37 个内嵌资源另加字体与图标。
2. 将这一个文件原样同步到 [HZ2-Binjiang/docs/contribute/index.html](https://github.com/Loughshinny102/HZ2-Binjiang/tree/main/docs/contribute)，核对 SHA-256。保留许可和源码说明。两个仓库的 `contribute/qr.png` 与 `qr.svg` 指向同一固定地址。
3. 线上入口只发起不携带凭据的 `GET /api/ready` 探测。服务可达时打开原站，超时或失败时在本机打包。加 `?offline=1` 或直接从文件打开可跳过探测。离线模式下不自动发图或转交成品。
4. ZIP 包内包含处理后的 JPEG、位置、时间、授权和摘要。请妥善保管。回到原站点“导入投稿包”，检查后重新确认授权。在线回执才表示送达。

## 建筑与页面

- [地点清单](lib/places.json) 与 [地图说明](public/map-meta.json) 记录底图来源和坐标。图内坐标从左上向右、向下归一化为 0 至 1。原室外工程近似换算为 X = 540x − 247，Y = 270 − 300y，单位为米。
- [结构图索引](lib/artwork.json) 包括地点、标注、补拍建议与依据。图纸和暮光两层使用同一投影，可拖动分界核对。西区前庭依旧标作备选，原泳馆只保留现有外壳。详见[复建与校验](structure-source/)。
- [投稿步骤](app/Intake.tsx) 由在线和离线入口共用。[视觉层](app/Art.tsx) 和 [样式](app/studio.css) 管理自动、暮光与图纸模式。暖灯回执仅在在线送达后显示。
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

- 用合成图检查多图、遮挡、地图与地点预选、视频选帧、打包后重新导入。逐张核对时间、朝向和授权。导入后须再次确认。
- 在线提交后，用私密回执查询进度并撤回测试数据。匿名访问不能读照片。仅在隔离的测试库检查审核、下载、核对摘要与删除。
- 所有者在 [审核页](https://hez-binjiang-photo.scentedwatermelon4.chatgpt.site/review) 管理审核员。协作者登录后申请 48 小时有效的协作码，私下核实身份再授权。GitHub 协作权限不含照片访问权。

## 许可与来源

业务代码按 [GPL-3.0-or-later](LICENSE) 分发。[第三方依赖](THIRD-PARTY.md) 保留原有许可。校门暮色图来自 [HZ2-Binjiang](https://github.com/Loughshinny102/HZ2-Binjiang) contributors 的已有作品 `visions-afterrain`，按 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) 使用。题字为 Ma Shan Zheng 字集子集 BinjiangTitle，见 [OFL](public/OFL-title.txt)。

底图改绘自 HZ2-Binjiang contributors · [OpenFreeMap](https://openfreemap.org/) · [OpenMapTiles](https://openmaptiles.org/) · © [OpenStreetMap 贡献者](https://www.openstreetmap.org/copyright)（[ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/)）。建筑线图遵循[原校园工程的权利范围](structure-source/README.md)。投稿者照片不随程序开源。
