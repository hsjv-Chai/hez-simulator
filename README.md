# 杭州二中滨江校区 · 三维模型与离线查看器

## 全校漫游 · 浏览器测试版

[运行与性能记录](Campus-Plaza/campus/README.md)　·　[全校俯瞰](Campus-Plaza/campus/preview.jpg)

从涌泉池出发，沿路走到碎心湖、教学区、田径场和生活区，或在导览图中选择 22 个室外和 9 个室内机位。支持自适应高清、实时倒影、俯瞰落地和分块 8K 全景。首次在仓库根目录运行 `npm --prefix Campus-Plaza ci`，再运行 `npm --prefix Campus-Plaza run campus`，打开[全校漫游](http://127.0.0.1:4175/)。按 M 选择地点，V 俯瞰，G 对比画质。

## 校前广场 · 浏览器漫游测试版

[预览和测试说明](Campus-Plaza/README.md)　·　[查看实际画面](Campus-Plaza/preview.jpg)

在南门内侧与滴水壁之间自由行走，点击铺装可自动绕开涌泉池。五个广场机位可以切换到 8K 全景。用 Node.js 22.16 或更高版本在仓库根目录运行 `npm --prefix Campus-Plaza ci` 和 `npm --prefix Campus-Plaza start`，再打开 [本机预览](http://127.0.0.1:4174/)。此版本使用独立的广场资源，启动时无需下载完整建模工程。

## 叶簇优化版

**[独立沙盘 · 28.77 MiB](Campus-LeafCards/demo/campus.html)**　·　[六处同机位对照 · 12.25 MiB](Campus-LeafCards/demo/compare.html)　·　[五种乔木 GLB · 1.36 MiB](Campus-LeafCards/demo/trees.glb)

在 GitHub 上点开文件后选择 **Download raw file**。两个 HTML 均可单独下载，用支持 WebGL 2 的浏览器离线打开。对照页可拖动分界线比较树冠，也可切换到「五种树形」查看线框和光照。

这个分支保留原树位与树高，用五种模板替换校内 545 株乔木，外围 1,899 株街树共用行道树模板。校内乔木从原网页模型的 1,839,732 个三角面降到 851,166 个，减少 53.7%。

如需生成 Blender 副本和完整离线查看器，请将下方两个 v1.0.0 压缩包解压到工作目录，按[叶簇优化版构建与验证说明](Campus-LeafCards/README.md)操作。优化结果写入独立的 `滨江校区·叶簇优化版/` 目录。

## 原版 v1.0.0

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
