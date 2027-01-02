# 杭州二中滨江校区 · 三维模型与离线查看器

## 全校漫游 · 浏览器测试版

[运行与性能记录](Campus-Plaza/campus/README.md)　·　[全校俯瞰](Campus-Plaza/campus/preview.jpg)

漫游已接入 `BJ-GEO-1.2.0-r17-ib2`。从[林间木廊](http://127.0.0.1:4175/?view=woodwalk&hd=1)沿石径走到[正行亭](http://127.0.0.1:4175/?view=pavilion&hd=1)，或到[国际部二层玻璃连廊](http://127.0.0.1:4175/?view=ibglass&hd=1)穿行于 B、C 两区。从[方塔四层休息区](http://127.0.0.1:4175/?view=lounge&hd=1)可经石梯和钢梯走到[二中之巅](http://127.0.0.1:4175/?frame=471)。

首次在仓库根目录运行 `npm --prefix Campus-Plaza ci`，再运行 `npm --prefix Campus-Plaza run campus`，打开[全校漫游](http://127.0.0.1:4175/?hd=1)。按 **M** 选择 42 个室外地点、28 个室内地点和 18 组[独立局部模型](http://127.0.0.1:4175/?study=redgate)。按 **V** 俯瞰，按 **G** 切换标准和自适应高清，高清档按 **B** 原地对比原版和增强材质。点问号还可选湖廊、方塔、木廊和国际部的 127 个步行机位。原游泳馆仅保留建筑外观。

## 校前广场 · 浏览器漫游测试版

[预览和测试说明](Campus-Plaza/README.md)　·　[查看实际画面](Campus-Plaza/preview.jpg)

在南门内侧与滴水壁之间自由行走，点击铺装可自动绕开涌泉池。五个广场机位可以切换到 8K 全景。用 Node.js 22.16 或更高版本在仓库根目录运行 `npm --prefix Campus-Plaza ci` 和 `npm --prefix Campus-Plaza start`，再打开 [本机预览](http://127.0.0.1:4174/)。此版本使用独立的广场资源，启动时无需下载完整建模工程。

## 叶簇优化版

**[独立沙盘 · 28.77 MiB](Campus-LeafCards/demo/campus.html)**　·　[六处同机位对照 · 12.25 MiB](Campus-LeafCards/demo/compare.html)　·　[五种乔木 GLB · 1.36 MiB](Campus-LeafCards/demo/trees.glb)

在 GitHub 上点开文件后选择 **Download raw file**。两个 HTML 均可单独下载，用支持 WebGL 2 的浏览器离线打开。对照页可拖动分界线比较树冠，也可切换到「五种树形」查看线框和光照。

这个分支保留原树位与树高，用五种模板替换校内 545 株乔木，外围 1,899 株街树共用行道树模板。校内乔木从原网页模型的 1,839,732 个三角面降到 851,166 个，减少 53.7%。

如需生成 Blender 副本和完整离线查看器，请将下方两个 v1.0.0 压缩包解压到工作目录，按[叶簇优化版构建与验证说明](Campus-LeafCards/README.md)操作。优化结果写入独立的 `滨江校区·叶簇优化版/` 目录。

## 滨江校区 · 当前建模分支

`BJ-GEO-1.2.0-r16` 包含整校 52 个场景和室内组件 23 个场景。整校场景 31 已更新[二中之巅](Campus-Interior/public/geometry/README.md#二中之巅实拍校正)，保留[竺可桢长廊、湖岸园路和音乐厅外阶](Campus-Interior/public/geometry/README.md#湖廊近景试点)，在第 1201–1236 帧可看八个近景。生活区的独立参考场景与校园实景坐标分开保留。

| 去哪里看 | 场景与帧号 |
| --- | --- |
| [二中之巅](Campus-Interior/public/geometry/README.md#二中之巅实拍校正) | 整校场景 31 第 421–491、1301–1411 帧看休息区、石梯、钢梯和塔顶，每隔 10 帧一个机位。独立场景 43 第 1–191 帧对应同一组视角。 |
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
