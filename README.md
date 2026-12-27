# 杭州二中滨江校区 · 三维模型与离线查看器

<a href="https://loughshinny102.github.io/HZ2-Binjiang/contribute/"><img src="contribute/qr.png" align="right" width="112" alt="扫码投稿校园照片"></a>

## [校园照片 · 免账号投稿](https://loughshinny102.github.io/HZ2-Binjiang/contribute/)

手机扫码或点击标题投稿，无需 GitHub 账号。按地点分组，每组最多 9 张。浏览器会移除元数据，上传长边不超过 4096 像素的照片副本。视频只提交选中的画面。默认仅供建模团队核对。

[直接去原站](https://hez-binjiang-photo.scentedwatermelon4.chatgpt.site/) · [查询或撤回](https://hez-binjiang-photo.scentedwatermelon4.chatgpt.site/progress) · [离线打包](https://loughshinny102.github.io/HZ2-Binjiang/contribute/?offline=1) · [使用说明](contribute/README.md)

网络不通时可先保存 ZIP，稍后在原站导入再提交。**收到私密回执才算在线送达。**

**[GitHub 投稿 · 公开照片专用](https://github.com/hsjv-Chai/hez-simulator/issues/new?template=campus-photo.yml)**　附件会公开。请只上传有权公开的建筑外观照，去掉定位信息，避开可识别的人物、车牌和室内隐私。

<br clear="right">

## 室内外合模与校园十景 v1.2.0

**[下载整校与室内组件 · 348 MiB](https://github.com/hsjv-Chai/hez-simulator/releases/download/v1.2.0/Campus-Interior.zip)**　·　**[下载十景机位工程 · 237 MiB](https://github.com/hsjv-Chai/hez-simulator/releases/download/v1.2.0/Campus-Ten-Views.zip)**

整校包解压后，用 Blender 5.3.1 打开 `Binjiang-Campus.blend`。从仲云楼教室出发，切换到场景 **31** 看室内外合模，**32** 看分区剖视，**23** 看校园题字。只想编辑室内时，可打开同包里的 `Interior-Rooms.blend`。

十景包内的 `Campus-Ten-Views.blend` 可单独使用。选一个场景，按 F12 渲染 4096 × 2304 的静帧。下图是十个机位的试渲染。原泳馆已改作羽毛球场，整校和室内组件中的泳池为历史场景，十景只保留该场馆的外壳。

[场景、参考资料与使用说明](Campus-Interior/public/README.md)　·　[查看机位图](Campus-Interior/public/renders/camera-map.jpg)　·　[下载校验值](Campus-Interior/public/DOWNLOADS.sha256)　·　[版本记录](https://github.com/hsjv-Chai/hez-simulator/releases/tag/v1.2.0)

![杭州二中滨江校区十景试渲染](Campus-Interior/public/renders/ten-views.jpg)

## 滨江校区模型 v1.1.0

**[下载 Blender 模型 · 263 MiB](https://github.com/hsjv-Chai/hez-simulator/releases/download/v1.1.0/Campus-Clock.zip)**　·　[场景与操作说明](Campus-Clock/public/README.md)　·　[八方向环绕预览](Campus-Clock/public/renders/orbit.png)

请解压到空目录，打开 `Binjiang-Campus.blend`。本版沿用 Campus-Panorama 的全校模型和全景补建内容，校正了楼梯间塔冠与四角砖墙的错位，细化了钟楼、弧形玻璃电梯和国际部门厅。场景 16 第 1–3 帧可对照原机位、正面和侧面。场景 22 可连续绕塔一周。

![同一机位看楼梯间，左为修正前，右为修正后](Campus-Clock/public/renders/joint-comparison.png)

## 初版模型与离线查看器 v1.0.0

**[下载离线查看器 · 396 MiB](https://github.com/hsjv-Chai/hez-simulator/releases/download/v1.0.0/Campus-Viewer.zip)**　·　[下载完整建模工程 · 633 MiB](https://github.com/hsjv-Chai/hez-simulator/releases/download/v1.0.0/Campus-3D.zip)

![从东南角看杭州二中滨江校区](Campus-3D/renders/hero.png)

## 离线看校园

解压 `Campus-Viewer.zip`，用 Safari、Chrome 或 Edge 打开文件夹中的 **打开校园.html**。复制到其他设备时请一并保留 `assets/` 文件夹。无需安装软件或启动本地服务器。

- **全景环视**　从南门、涌泉池、碎心湖等 10 个机位查看 8K 全景。拖动转头，滚轮或双指缩放，点地标切换机位。
- **三维沙盘**　旋转、平移、缩放校园模型，在校园全貌与 23 个地点之间切换。浏览器需要支持 WebGL 2。
- **高清原图**　查看 45 张全尺寸图片，包括鸟瞰图、地面视角和正射总图。可放大细节或保存原图。

[查看操作说明与快捷键](campus-viewer/使用说明.txt)

## 编辑模型

`Campus-3D.zip` 可以单独使用。解压后打开 `Campus-3D/`，按需要选择文件。

| 文件 | 用途 |
| --- | --- |
| `杭州二中·滨江校区.blend` | 在 Blender 5.3.1 中编辑建筑、植被、材质和相机 |
| `滨江校区.glb` 和 `reference/街区环境.glb` | 导入其他三维软件，分别加载校园和外围街区 |
| `校园模型.html` | 查看图集、正射图及 25 组航拍与模型对照 |
| `滨江校区·独立沙盘.html` | 单文件浏览模型、量距和回放拟合航线 |
| `滨江校区·正射导览.pdf` | 查看或打印 A3 横向导览图 |

## 源码与校验

仓库包含[建模脚本和重建数据](Campus-3D/source/README.md)以及[离线查看器源码](campus-viewer/README.md)。完整渲染、模型导出文件和打包成品在 [Releases](https://github.com/hsjv-Chai/hez-simulator/releases/tag/v1.0.0) 中提供。[建模工程说明](Campus-3D/README.md)里的成品链接对应解压后的文件。

如需验证工程，把 `Campus-3D.zip` 解压到空目录，在解压后的 `Campus-3D/` 内运行 `python3 source/verify.py`。如需构建查看器，请按[构建说明](campus-viewer/README.md)准备模型和渲染缓存。

校园外观根据航拍影像和公开资料拟合。模型未复原室内，尺度与机位为近似值。建模包包含航拍参考帧，两个压缩包均不含原始视频。地理数据 © [OpenStreetMap 贡献者](https://www.openstreetmap.org/copyright)，按 ODbL 1.0 提供。表面材质来自 [Poly Haven](https://polyhaven.com/license)，采用 CC0。详见[资料与许可](Campus-3D/资料说明.md)。
