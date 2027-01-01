# 杭州二中滨江校区 · 三维模型与离线查看器

## 滨江校区 · 当前建模分支

当前版本 `BJ-GEO-1.2.0-r17-ib2` 合入了木廊、行政楼北梯和国际部室内。整校 60 个场景，室内组件 31 个。[从 v1.2.0 原件构建并复验](Campus-Interior/public/geometry/README.md#生成和复验)后，整校默认打开在场景 31 的第 156 帧，室内组件打开在场景 60 的第 1 帧。

| 去哪里看 | 场景与帧号 |
| --- | --- |
| [国际部室内](Campus-Interior/public/geometry/README.md#国际部室内) | 60 的 231、281 帧看图书馆北门和竹院。61 的 1、11、31 帧看玻璃廊、露天桥和球场。暗厅位置待核，独立放在 62。旧版 55–57 机位的帧号不变。 |
| [木廊与正行亭](Campus-Interior/public/geometry/README.md#木廊与正行亭) | 31 的 1151、1166 帧看行政楼北梯与柱间窗列，1241、1256 帧看草坪口与亭旁回望。55–59 收录 r17 的会议室、共享厅和梯间等局部场景。 |
| [国际部室外](Campus-Interior/public/geometry/README.md#国际部室外) | 场景 31 第 1681 帧看全景。1501 看前庭，1551 看竹院，1601 和 1741 对看球场固定拱架，1631 看北院门廊。共 29 个机位。 |
| [二中之巅](Campus-Interior/public/geometry/README.md#二中之巅实拍校正) | 场景 31 第 441 帧看钢梯，1401 看梁底门架，1411 看白管绕梁。独立对照见场景 43。 |
| [竺可桢长廊](Campus-Interior/public/geometry/README.md#湖廊近景试点) | 场景 31 第 1221 帧看汀步和垂柳，1231、1236 对看东端座椅与展板。 |
| [仲云楼与希文楼南廊](Campus-Interior/public/geometry/README.md#两栋教学楼的走廊) | 场景 25 第 41、51 帧分别看两栋楼的二层。第 61–111 帧看一、三、四层。两楼沿用各自开间，按实景统一了格栅、砖裙、花栏和水磨石地面。 |
| [行政楼和希文至钱宁连廊](Campus-Interior/public/geometry/README.md#行政楼与教学连廊) | 场景 45–48 分别看西南小院、圆窗梯间、花园玻璃顶和首层连廊。整校 31 已接入小院、圆窗梯间和连廊柱间。 |
| [鹤琴书院与第二公寓](Campus-Interior/public/geometry/README.md#鹤琴书院和第二公寓) | 场景 49 和 50 从第 1 帧看临窗石阶和北向梯口。楼层和走廊位置待核，两处暂时独立。 |

### 羽毛球馆与仲云楼

原游泳馆已改成羽毛球馆，六片场地排成两排。模型按实景还原了可移动的黄色网架、地胶边的排水格栅和窗间的旧水深牌。仲云楼一至四层的南廊也已通过东楼梯连通。

| 场边视角 · 场景 31 第 156 帧 | 全馆剖视 · 场景 32 第 51 帧 |
| :---: | :---: |
| ![羽毛球馆场边的球网、黄色网柱、排水格栅和屋顶风管](Campus-Interior/public/renders/badminton-courtside.png) | ![从上方看两排三列羽毛球场、窗墙和场边通道](Campus-Interior/public/renders/badminton-section.png) |

**查看新版请先生成副本。** 下载 [v1.2.0 整校包](https://github.com/hsjv-Chai/hez-simulator/releases/download/v1.2.0/Campus-Interior.zip)，把本分支的 [geometry 文件夹](Campus-Interior/public/geometry/) 放到解压后的两份 `.blend` 文件旁，用 Blender 5.3.1 [生成并验证副本](Campus-Interior/public/geometry/README.md#生成和复验)。直接打开原包会看到改造前的泳池。新版已移除历史泳池场景 34、36，其他场景编号不变。

- **看羽毛球馆**　打开 `campus.blend` 即到场边。第 157–160 帧依次看窗墙与横幅、网架、屋架与风管、全场布局。也可以[单独导出羽毛球馆](Campus-Interior/public/geometry/README.md#羽毛球馆原游泳馆)。
- **走一遍仲云楼东梯**　场景 31 第 211–321 帧，每隔 10 帧切换一次机位，从一楼走到四楼南廊。[逐层机位表](Campus-Interior/public/geometry/README.md#仲云楼东梯)也列出室内版的对应帧号。
- **只编辑室内**　打开 `rooms.blend`，从仲云楼样板教室开始。场景 32 第 51 帧可查看上图的羽毛球馆剖视。

## 室内外合模与校园十景 v1.2.0

**[下载整校与室内组件 · 348 MiB](https://github.com/hsjv-Chai/hez-simulator/releases/download/v1.2.0/Campus-Interior.zip)**　·　**[下载十景机位工程 · 237 MiB](https://github.com/hsjv-Chai/hez-simulator/releases/download/v1.2.0/Campus-Ten-Views.zip)**

直接查看 v1.2.0 时，用 Blender 5.3.1 打开解压后的 `Binjiang-Campus.blend`。从仲云楼教室出发，切换到场景 **31** 看室内外合模，**32** 看分区剖视，**23** 看校园题字。只想编辑室内时，可打开同包里的 `Interior-Rooms.blend`。

十景包内的 `Campus-Ten-Views.blend` 可单独使用。选一个场景，按 F12 渲染 4096 × 2304 的静帧。十景工程只保留原泳馆的外壳。下图是十个机位的试渲染。

[场景、参考资料与使用说明](Campus-Interior/public/README.md)　·　[查看机位图](Campus-Interior/public/renders/camera-map.jpg)　·　[下载校验值](Campus-Interior/public/DOWNLOADS.sha256)　·　[版本记录](https://github.com/hsjv-Chai/hez-simulator/releases/tag/v1.2.0)

![杭州二中滨江校区十景试渲染](Campus-Interior/public/renders/ten-views.jpg)

## 滨江校区模型 v1.1.0

**[下载 Blender 模型 · 263 MiB](https://github.com/hsjv-Chai/hez-simulator/releases/download/v1.1.0/Campus-Clock.zip)**　·　[场景与操作说明](Campus-Clock/public/README.md)　·　[八方向环绕预览](Campus-Clock/public/renders/orbit.png)

请解压到空目录，打开 `Binjiang-Campus.blend`。本版沿用 Campus-Panorama 的全校模型和全景补建内容，校正了楼梯间塔冠与四角砖墙的错位，细化了钟楼、弧形玻璃电梯和国际部门厅。场景 16 第 1–3 帧可对照原机位、正面和侧面。场景 22 可连续绕塔一周。

![同一机位看楼梯间，左为修正前，右为修正后](Campus-Clock/public/renders/joint-comparison.png)

## 初版模型与离线查看器 v1.0.0

**[下载离线查看器 · 396 MiB](https://github.com/hsjv-Chai/hez-simulator/releases/download/v1.0.0/Campus-Viewer.zip)**　·　[下载完整建模工程 · 633 MiB](https://github.com/hsjv-Chai/hez-simulator/releases/download/v1.0.0/Campus-3D.zip)

![从东南角看杭州二中滨江校区](Campus-3D/renders/hero.png)

### 离线看校园

解压 `Campus-Viewer.zip`，用 Safari、Chrome 或 Edge 打开文件夹中的 **打开校园.html**。复制到其他设备时请一并保留 `assets/` 文件夹。无需安装软件或启动本地服务器。

- **全景环视**　从南门、涌泉池、碎心湖等 10 个机位查看 8K 全景。拖动转头，滚轮或双指缩放，点地标切换机位。
- **三维沙盘**　旋转、平移、缩放校园模型，在校园全貌与 23 个地点之间切换。浏览器需要支持 WebGL 2。
- **高清原图**　查看 45 张全尺寸图片，包括鸟瞰图、地面视角和正射总图。可放大细节或保存原图。

[查看操作说明与快捷键](campus-viewer/使用说明.txt)

### 编辑模型

`Campus-3D.zip` 可以单独使用。解压后打开 `Campus-3D/`，按需要选择文件。

| 文件 | 用途 |
| --- | --- |
| `杭州二中·滨江校区.blend` | 在 Blender 5.3.1 中编辑建筑、植被、材质和相机 |
| `滨江校区.glb` 和 `reference/街区环境.glb` | 导入其他三维软件，分别加载校园和外围街区 |
| `校园模型.html` | 查看图集、正射图及 25 组航拍与模型对照 |
| `滨江校区·独立沙盘.html` | 单文件浏览模型、量距和回放拟合航线 |
| `滨江校区·正射导览.pdf` | 查看或打印 A3 横向导览图 |

### 源码与校验

仓库包含[建模脚本和重建数据](Campus-3D/source/README.md)以及[离线查看器源码](campus-viewer/README.md)。完整渲染、模型导出文件和打包成品在 [Releases](https://github.com/hsjv-Chai/hez-simulator/releases/tag/v1.0.0) 中提供。[建模工程说明](Campus-3D/README.md)里的成品链接对应解压后的文件。

如需验证工程，把 `Campus-3D.zip` 解压到空目录，在解压后的 `Campus-3D/` 内运行 `python3 source/verify.py`。如需构建查看器，请按[构建说明](campus-viewer/README.md)准备模型和渲染缓存。

v1.0.0 仅复原校园外观，尺度与机位根据航拍影像和公开资料估算。建模包包含航拍参考帧，两个压缩包均不含原始视频。地理数据 © [OpenStreetMap 贡献者](https://www.openstreetmap.org/copyright)，按 ODbL 1.0 提供。表面材质来自 [Poly Haven](https://polyhaven.com/license)，采用 CC0。详见[资料与许可](Campus-3D/资料说明.md)。
