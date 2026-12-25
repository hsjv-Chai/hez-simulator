# 从校准数据重建模型

[工程使用说明](../README.md)　·　[影像和公开资料](../资料说明.md)

直接编辑 `.blend` 时无需运行任何脚本。本目录用于批量调整尺寸、重建一组窗、重新导出 GLB 或复查模型。脚本从已交付的相机、场地、植被和点云数据生成模型，不读取游戏运行时文件。

## 确认文件完整

在未修改的工程目录运行 `python3 source/verify.py` 可检查压缩包解开后的文件校验值、目录链接、图集、帧数和浏览器内嵌模型。它只使用 Python 3.10 及以上版本的标准库。修改模型后校验值会变化。若要只核对图集和内嵌模型是否匹配，可以使用 `--content-only`。校验脚本会读取成品随附的测试记录，不会启动 Blender 或浏览器。

## 在新目录生成一个副本

以下命令从包含 `校园模型.html` 的目录执行，以 macOS、CPython 3.12 和 Blender 5.3.1 为例。系统 Python 环境负责数值计算，Blender 使用自带的 Python。安装依赖需要联网或本地 wheel 缓存，模型生成可以离线进行。

```sh
python3.12 -m venv ../binjiang-env
../binjiang-env/bin/python -m pip install -r source/requirements.txt
../binjiang-env/bin/python source/rebuild.py --output ../binjiang-build --portable --check-contact
```

默认从 PATH 或 macOS 的 `/Applications/Blender.app` 查找 Blender，也可用 `--blender` 指定其可执行文件。重建校名铭牌时使用本机宋体和冬青黑体，其他环境可先把 `HZ_FONT` 环境变量设为一个支持简体中文的 TTF 或 TTC 文件。改用其他字体会改变字形。工程中已将铭牌转换为网格。

- 选择空目录作为 `--output`。命令复制代码和建模输入到新目录，输出原生工程及验证记录，不覆盖本目录的手改文件。这个命令只重建模型。图集、浏览页和 PDF 另行生成。
- `--portable` 一并构建两个 GLB、烘焙贴图、简化植被并计算局部遮光，再把校园 GLB 导回空场景检查。省略此参数只生成 Blender 工程。
- `--check-contact` 检查树、路灯、人物等与地面的接触情况，并记录选定建筑包围盒中影像点到最近表面的距离。包围盒中也可能有别的楼、树和噪点，分位数仅用于排查。
- `--render hero,1280,12 city,1280,12` 另外渲染两张预览。三个参数依次为相机键名、宽度和每像素采样数。校准机位例如 `gym,2304,32`，同机位点云加前缀 `scan-`。相机定义在 [studio.py](studio.py) 的 `cameras()`。
- `--keep-cache` 保留中间几何和贴图在输出目录的 `_cache` 中，方便后续调试。默认在完成后清理临时文件。缓存不影响编辑已经保存的工程。

## 文件对应关系

| 文件 | 作用 |
| --- | --- |
| [geo.py](geo.py)、[details.py](details.py)、[model.py](model.py) | 几何基本操作、常用构件、局部坐标和网格实例。工作坐标的单位换算统一在导出时进行。 |
| [entrance.py](entrance.py)、[teaching.py](teaching.py)、[north.py](north.py) | 门房与水景、行政与教学楼、广场、实验楼、图书馆和生活区 |
| [athletics.py](athletics.py)、[academy_grid.py](academy_grid.py)、[garden.py](garden.py)、[west.py](west.py) | 鹤琴书院及其开间、场馆与田径场、中心花园和音乐厅、西侧相邻地块 |
| [mapplan.py](mapplan.py)、[grounds.py](grounds.py)、[fixtures.py](fixtures.py) | 地面分区、铺装、道路、围墙和小品 |
| [planting.py](planting.py)、[nursery.py](nursery.py) | 树冠选址、树干、分枝、花丛和叶片 |
| [context.py](context.py)、[mobility.py](mobility.py) | 周边体块、道路、车辆和示意人物 |
| [palette.py](palette.py)、[studio.py](studio.py)、[flights.py](flights.py)、[late_light.py](late_light.py) | 节点材质、分层装配、照明、相机、飞行轨迹和原帧叠图 |
| [lowcanopy.py](lowcanopy.py)、[canopy_atlas.py](canopy_atlas.py)、[bake.py](bake.py)、[portable.py](portable.py)、[shade.py](shade.py) | GLB 植被简化、材质烘焙、标准 glTF 写出及局部遮光 |
| [measure.py](measure.py)、[diagnostic.py](diagnostic.py) | 投影、反投影、视线交会、接地检查及影像点残差 |
| [audit.py](audit.py)、[offline_check.py](offline_check.py)、[reimport.py](reimport.py) | 重开工程、隔离渲染和 GLB 导入检查 |
| [view/single.mjs](view/single.mjs)、[view/pocket.js](view/pocket.js) | 独立 HTML 打包、地点选择、指北针、点选量距和日光切换 |
| [view/catalog.mjs](view/catalog.mjs)、[view/exhibit.js](view/exhibit.js)、[view/orbit.js](view/orbit.js) | 地点和图集索引、离线页面交互、实时模型解码与相机控制 |

## 离线页面和打印图

请在完整工程的工作副本里执行。修改模型后将两份 GLB 放回原来的相对位置，重新出图并保留同名 PNG。脚本会更新 `viewer/` 内的网页包和缩略图。单独放入其他导出器生成的 GLB 时，须相应修改 [orbit.js](view/orbit.js) 的读取器。两个成品 GLB 本身使用标准 glTF 2.0，可供通用软件读取。

```sh
npm install --prefix source/view
node source/view/build.mjs --mesh --strict
node source/view/single.mjs
node source/validate-glb.mjs source/view 滨江校区.glb validation/glTF.json
node source/validate-glb.mjs source/view reference/街区环境.glb validation/glTF-district.json
node source/view/print.mjs
node source/view/qa.mjs
node source/view/screens.mjs
node source/view/pocket-test.mjs
```

[single.mjs](view/single.mjs) 将模型、校准机位和三维控件嵌入独立的 HTML。运行 [pocket-test.mjs](view/pocket-test.mjs) 时，测试会把这个文件单独复制到临时目录再打开，核对跑道内缘直径、书院屋顶和地面的高差、四段机位、控件和离线状态。安装了 Playwright WebKit 的设备可给各项浏览测试加上环境变量 `ENGINE=webkit` 复测。

本机使用 Node.js、macOS 的 `sips`、Playwright Core 和已有的无头 Chromium。可用 `CHROMIUM` 指定浏览器二进制路径。浏览测试在临时配置和离线环境中运行，截图写入系统临时目录或 `CAMPUS_QA` 指定的目录。打印脚本会更新 PDF。图像目录需有 54 张同名成图，25 张原始参考帧在 `viewer/frames/` 下。图集缩略图与浏览器脚本由构建步骤生成，不要手改压缩后的脚本。

## 上游影像处理记录

以下是生成 `reference/` 时用的工具。重建模型无需运行这些步骤。原视频、完整帧序列、匹配数据库、城区 OSM 原始切片和中间稠密点集未打进分发包。要复现实拍处理，先备份已有 `reference/` 并在独立副本工作。除上述依赖，特征匹配用 pycolmap 4.2.1，立体匹配用 opencv-python-headless 5.1.0.95。

1. [01_frames.swift](01_frames.swift) 使用 AVFoundation 提取四段原始视频至工作目录的 `frames/`，宽 2304 像素，按实际解码毫秒命名。
2. [02_survey.py](02_survey.py) 接收工作目录，提取 SIFT 特征、匹配候选影像对并增量重建。生成 `work/survey.db` 与 `work/sparse/`。重新计算时应检查主组和 0134 组的模型编号，求解结果可能因特征匹配和线程调度不同而变化。
3. [03_align.py](03_align.py) 结合辅助点初步定向。[04_orient.py](04_orient.py) 调整地面并推定末段旋转姿态。附加 `save` 参数会写入工程的 `reference/metric*`。不同原始重建需重新检查各组旋转、平移和缩放常数。
4. [05_dense.py](05_dense.py) 从多帧立体匹配构建稠密点。[06_control.py](06_control.py) 使用跑道线与涌泉池控制点约束尺度和两组影像的拼接。[07_canopy.py](07_canopy.py) 提取低分辨率树冠高程。
5. [08_district.py](08_district.py) 从另备的 `work/district.osm` 裁出道路和楼群。范围见脚本开头。随附的 OSM 派生地理数据采用 [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/)，© [OpenStreetMap 贡献者](https://www.openstreetmap.org/copyright)。
6. [09_reference.py](09_reference.py) 生成供叠加查看的简化彩色点云。建模工程只需随附的校准结果和这份点云。
7. [10_sun.py](10_sun.py) 用场地影子求出斜阳方向，写入 `reference/daylight.json`。照明和机位复核由 [audit.py](audit.py) 执行。
8. [11_facade.py](11_facade.py) 接收 `frames/` 路径，逐帧校正书院南立面并测取窗列，写入 `reference/facade.json`。主要开间参数整理在 [academy_grid.py](academy_grid.py) 中。
9. [12_plaza.py](12_plaza.py) 同样接收 `frames/` 路径，拟合校前广场石材网格方向、间距和偏移。生成的 `reference/plaza.json` 供 [grounds.py](grounds.py) 排砖时直接读取。铺装先用广场局部单位，再经过两级尺度换算。

例如，已从视频生成 `../work/frames` 后，若只想复查立面和地砖，可用安装过 OpenCV 的环境在工程副本中运行下列两步。

```sh
../binjiang-env/bin/python source/11_facade.py ../work/frames
../binjiang-env/bin/python source/12_plaza.py ../work/frames
```
