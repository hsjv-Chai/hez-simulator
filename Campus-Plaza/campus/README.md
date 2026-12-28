# 杭州二中滨江校区 · 全校漫游

![浏览器内的全校俯瞰画面](preview.jpg)

打开[本机漫游](http://127.0.0.1:4175/)后，按 **V** 俯瞰全校，点击校园空地落地。按 **M** 可以从地图或列表选择室外和室内地点。按 **G** 在同一视角切换标准与自适应高清。

## 启动

已解压的成品包只需 Node.js 和浏览器，详见[使用说明](使用说明.txt)。从源码启动时，使用 Node.js 22.16 或更新版本，在仓库根目录执行下面两条命令。首次安装后只需运行第二条。

```sh
npm --prefix Campus-Plaza ci
npm --prefix Campus-Plaza run campus
```

本机服务只监听 `127.0.0.1`。默认用 4175，可用环境变量 `PORT` 另选端口。双击 Mac 启动脚本会选择空闲端口并打开浏览器。原来的[广场版](../README.md)仍可通过 `npm --prefix Campus-Plaza start` 在 4174 运行。两个版本共用代码与部分资源，各自有独立的网页输出目录。

若需重新打包，可在具备 Playwright Chromium 和 Python 3 的机器上运行 `npm --prefix Campus-Plaza run package:campus`。脚本先完成发布构建和资源检查，再用浏览器截取树干、草坪、教学楼、淳佑桥、涌泉池、跑道、教室和全校俯瞰八组同机位画面。每一组都会在切回高清后校验截图是否与首次一致。离线对比页写入 `.test/campus/qa/同机位画质对比.html`，测试包写入 `.test/campus/滨江校区·全校漫游测试版.zip`，打包后会逐个核对文件内容。

## 试走路线

| 想看什么 | 操作 |
| --- | --- |
| 水面跟随 | 从[涌泉池](http://127.0.0.1:4175/)横移，再试[碎心湖](http://127.0.0.1:4175/?view=lake)和[淳佑桥](http://127.0.0.1:4175/?view=bridge)。用 Q、E 转身，A、D 横移。 |
| 跨区步行 | 按 M，勾选「步行前往」，选淳佑桥、达夫图书馆或白色拱架。Esc 停止。取消勾选可直接到达。 |
| 俯瞰 | 按 V 或点[全校俯瞰](http://127.0.0.1:4175/?mode=air)，拖动环绕，滚轮或双指缩放。再次按 V 返回先前的漫游位置。 |
| 室内 | 按 5 进[教室](http://127.0.0.1:4175/?view=classroom)，用「全部地点 → 室内」去书院、食堂、体育馆和音乐厅。点「回到室外」离开。 |
| 画质对照 | 在[碎心湖](http://127.0.0.1:4175/?view=lake)边靠近树木，停下后按 G 对比树皮和草坪。也可在田径场或涌泉池对比跑道、红砖、铺装和窗框。用 `?hd=0` 或 `?hd=1` 可指定初始画质。 |
| 原模型细节 | 点「8K 全景」，或直接看[教室全景](http://127.0.0.1:4175/?view=classroom&mode=panorama)。全景固定在机位，可转动、缩放，点「漫游」从该机位继续走。 |

WASD、方向键和触屏摇杆可行走，按住 Shift 加速。点击地面可自动绕行。1 到 5 分别对应涌泉池、淳佑桥、赤子广场、田径场和仲云楼教室。Home 复位，P 查看渲染尺寸和传输量，H 隐藏界面，C 保存无界面的 PNG 画面。

## 覆盖范围

- 第 31 场景提供校园建筑、地形、室内和植被位置。共 22 个室外机位，其中 21 个可从广场连续走到。西北小球场四周有围栏，请通过导览直接进入。校外街区作为背景。
- 9 个室内机位分属 5 个场馆。游泳馆只保留室外建筑，室内不开放。沿模型实际地面、走廊和台阶移动，进出场馆与切换楼层通过机位跳转。仅开放已建模的场地，未补造其余房间。书院报告厅和音乐实践室为推定布局。
- 以碰撞网格中可站立的单元估算，室外约 75,135 平方米，室内各区域合计约 2,843 平方米。这是虚拟漫游面积，不能用于实际导航或场地测量。
- 实时模型使用简化几何和分级植被。全景由原工程离线渲染，光照、树冠和反射可与实时画面略有差别。机位落在椅背、栏杆等障碍物边缘时，自由漫游会从最近的可站位置开始。

## 实现

1. **首屏**加载校内建筑轮廓、地面、水体、涌泉池景石、运动场标线和碰撞数据。渲染首帧后才补充周边细节、场馆和高清纹理。浏览器端使用 Three.js 与 WebGL 2，无需远程渲染。
2. **分区**使用 129 个量化 Meshopt GLB 文件，另复用广场的喷泉水花文件。按距离、朝向和可见性调度。桌面最多并发 2 个室外分块请求，触屏为 1 个。额外的室外细节缓存预算分别按 132 万和 75 万个三角面估算。常驻主体、实例重复绘制和室内资源另计。
3. **可见性**将密集区域细分到同一文件内的多个网格。座椅、餐桌和植物共用几何，按视锥和距离减少绘制。打包时将五种乔木的主干沿连续曲线连接，接缝两侧的顶点与法线重合，保留石灰涂白的分色。远处树木使用从同一树种生成的三方向贴片。报告厅和音乐厅跳过被实墙挡住的室外分块，保留门窗外可见的部分。原模型的窗帘保留褶皱并双面绘制，随场馆一同加载。
4. **自适应高清**共用广场版的帧时间控制。行走时优先保持帧率，稳定后才提高移动分辨率，停下后提高画面尺寸和纹理采样精度。高清砖石、地面光照与雕塑环境图按需加载。桌面俯瞰静止时提高采样率，竖屏默认沿校园长边取景。
5. **水面**分别按涌泉池、滴水壁和碎心湖的水位计算反射。平移时在主画面前更新可见倒影。原地转向时仅在上一张反射图覆盖当前可见范围的情况下复用，并使用生成它的投影矩阵。静止时水波限速，系统开启减少动态效果时停用自动波动。
6. **寻路**室外网格步长为 17.5 厘米，室内为 6.6 厘米。使用真实支撑高度、身体净空和障碍物约束。21 个连通机位之间预先计算转弯点，出发前逐段核对碰撞网格。自选目的地无法直达时，在 Worker 中用加权 A* 寻路。超过 24 米的室外路径先按 70 厘米间隔搜索节点，每段仍逐格检查障碍物、斜向拐角和高差。遇到窄路导致搜索失败时自动以原步长重算。
7. **8K 全景**每处以 8192 × 4096 图像为母版，先显示 1536 × 768 预览，再请求当前视野内的 1024 × 1024 有效图块，每边带 2 像素保护区。每个机位独立计算资源版本号。直接打开全景时延后加载模型和碰撞数据。切换地点会取消上一处待下载的图片，新预览解码成功后才替换原画面。
8. **内存与切换**按顶点属性的数据类型拆分缓冲区，避免重复上传位置、颜色和法线。只用红色通道的纹理采用单通道存储。切换场馆立即取消未完成的旧模型请求，同一建筑内复用模型。桌面保留当前场馆和最近一座场馆，触屏只保留当前场馆。临时切到俯瞰时保留返回所需的数据。
9. **树皮和草地**沿五种乔木的局部坐标投射香樟树皮。阔叶树侧枝复用顶点原有的纹理坐标，树皮纹路随枝条转弯。纹理跨过涂白线时减弱，树根朝上的面也有独立投射方向。草地沿地表用两种比例和角度采样，保留场地条带和阴影。连续大草坪的三角形共用一组位置量化参数，避免对角线漏光。树皮在 8 至 26 米、草地在 9 至 38 米之间逐渐淡出。贴图缺失时沿用基础材质。
10. **树形**在[生成树木模板](../tools/branches.mjs)时保留原来的叶簇和树位。宽冠树的四根主枝沿主干错开，行道树、庭院树和柳树各有三根主枝。分叉处与主干共用顶点，细枝从较粗的枝条上分出，柳枝向下垂。针叶树保留原有枝形。广场版与全校版共用生成流程，浏览器直接复用模板。
11. **图书馆树池**按原模型的外框和树位[生成石沿、池壁与土面](tools/planters.py)。土面低于石沿 3.8 厘米。石材和泥土复用已有纹理，保留石块自身的接缝。[地被](src/groundcover.js)由 939 丛弯曲叶片组成，每座树池共用一次实例化绘制，按距离独立切换三档细节。加载时根据草丛、树根和边缘的位置生成一张单通道阴影图，不增加下载请求。

## 性能记录

2026 年 12 月 28 日在 Apple M5 上用本机服务和 Playwright 运行。使用硬件加速，浏览器回调目标为 60 Hz。触屏项是在同一台 Mac 上模拟的 390 × 844 竖屏、3 倍像素密度。实际手机的芯片、发热和可用内存会影响表现。

### 下载和显示

- 进入涌泉池所需的 HTML、应用脚本、主体、基础纹理、植被和碰撞数据共 2,349,602 字节，按 Brotli 与 WebP 计算。其中主体为 1,074,736 字节。进入后才请求周边模型、缩略图和额外材质，完整离线包包含所有机位和不同编码的文件。
- 按 536 棵近景乔木全部显示完整模型计算，树木三角面总数从 889,932 降到 860,567，其中叶簇的 473,248 个三角面保持不变。实际绘制量取决于视野和距离。外围 906 棵行道树使用贴片，另计。
- 树皮和草地的两张 WebP 共 398,764 字节。仅在室外漫游选用高清且视角停稳后请求。标准档和浏览器声明的省流量模式跳过下载。两张纹理都使用单通道，含各级缩小纹理共约 2.1 MiB。
- 同一视角切换画质时，桌面 1440 × 900、2 倍像素密度下，静止画布从 2498 × 1561 提升到 2683 × 1677，增加 15.4% 的像素。切回原画质后核对截图、镜头和位置。

下表记录 Chromium 从开始导航到可以操作的时间。每行先新建浏览器上下文，再刷新一次同一页面。传输量按首次可操作时已完成的请求计算，含浏览器估算的响应头。全景此时可以转动，8K 图块仍在按视野加载。

| 入口 | 带宽和延迟 | 首次传输 | 首次打开 | 刷新 |
| --- | --- | ---: | ---: | ---: |
| 涌泉池，桌面 | 本机不限速 | 2.35 MB | 0.21 秒 | 0.21 秒 |
| 涌泉池，桌面 | 20 Mbps，45 毫秒 | 2.35 MB | 1.26 秒 | 0.23 秒 |
| 涌泉池，模拟触屏 | 20 Mbps，45 毫秒 | 2.35 MB | 1.26 秒 | 0.24 秒 |
| 涌泉池，模拟触屏 | 5 Mbps，80 毫秒 | 2.35 MB | 4.21 秒 | 0.30 秒 |
| 碎心湖全景，模拟触屏 | 5 Mbps，80 毫秒 | 0.40 MB | 1.00 秒 | 0.16 秒 |

在 5 Mbps、80 毫秒延迟下，每隔 240 毫秒依次点选食堂、报告厅、音乐厅和教室。前三个场馆的过期模型请求均被取消。最后一次点击到进入教室的三次耗时为 584、610 和 587 毫秒。连续切换书院的三个机位只请求了一次场馆模型。

### 运动画质对照

在达夫图书馆外选取 6 个机位，对比树池调整前后的高清档。Chromium 桌面和模拟触屏各做往返横移与转向，每个机位约 3.2 秒。两版各组平均约 60 FPS，最长帧间隔 16.8 毫秒，移动时画布宽度分别稳定在 1757 和 538 像素。另在 Chromium 的 24 个机位和 WebKit 的 10 个机位切换到标准档再切回高清，逐一核对镜头和截图。

给树皮和草地加贴图后，用 Chromium 对比了改动前后的高清档。分别在淳佑桥旁、红砖楼前、西侧草坪和运动场做往返横移与转向，每个机位约 3.2 秒。两版在桌面与模拟触屏的各组均约 60 FPS，最长帧间隔 16.8 毫秒。新版采集的 1,529 帧中，树皮和草地贴图始终启用。下表保留加贴图前的全校十个机位基准。

在 Chromium 中依次到涌泉池、滴水壁、碎心湖、淳佑桥、田径场、教室、食堂、体育馆、音乐厅和全校俯瞰。每个场景等周边资源加载后，分别横移和转向 3.1 秒。仅统计提交了 WebGL 绘制的动画帧。每行汇总 20 次动作，帧率范围取各次动作的平均值，帧间隔列取各次测量的最大值。桌面视口为 1440 × 900、像素比 1.5。

| 视口 | 档位 | 动作结束时的绘制尺寸 | 平均 FPS 范围 | 帧间隔 95 分位 | 最长帧间隔 |
| --- | --- | ---: | ---: | ---: | ---: |
| 桌面 | 标准 | 1642 × 1026 | 59.7–60.0 | 16.8 毫秒 | 33.3 毫秒 |
| 桌面 | 高清 | 1757 × 1098 | 60.0 | 16.8 毫秒 | 16.8 毫秒 |
| 模拟触屏 | 标准 | 515 × 1114 | 59.7–60.0 | 16.8 毫秒 | 33.4 毫秒 |
| 模拟触屏 | 高清 | 538 × 1165 | 59.7–60.0 | 16.8 毫秒 | 33.4 毫秒 |

在 WebKit 中也对上述十处做了短时复核，每处使用高清档连续转向约 1.2 秒。桌面和模拟触屏的各组帧间隔 95 分位分别不超过 19 毫秒和 18 毫秒，最长帧间隔分别为 23 毫秒和 35 毫秒。

### 行走与水面

在 Chromium 的模拟网络下，按 20 Mbps 和 45 毫秒延迟实走两段。两种视口均使用自适应高清。已到达两个指定位置并核对视点高度，沿途无模型加载失败。下表按行走时浏览器的动画帧回调计时。缓存峰值只统计额外室外分块中的三角面。

| 视口 | 路段 | 用时 | 平均 FPS | 最长帧间隔 | 模型响应数 | 缓存峰值 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| 桌面 | 涌泉池 → 淳佑桥 | 52.6 秒 | 60.0 | 16.8 毫秒 | 50 | 1,318,840 |
| 桌面 | 淳佑桥 → 箴华音乐厅外 | 16.2 秒 | 60.0 | 16.8 毫秒 | 9 | 1,316,561 |
| 模拟触屏 | 涌泉池 → 淳佑桥 | 52.6 秒 | 60.0 | 16.8 毫秒 | 61 | 749,991 |
| 模拟触屏 | 淳佑桥 → 箴华音乐厅外 | 16.2 秒 | 60.0 | 16.8 毫秒 | 33 | 748,987 |

- 限速到 5 Mbps、80 毫秒延迟，并将 Chromium 的 CPU 降速倍率设为 4。在涌泉池、田径场、淳佑桥和教室用两根手指分别操作摇杆和视角，仍能同时移动、转头。松手和取消触摸后均能停住。此项使用同一台 Mac 的 GPU。
- 用实际移动逻辑验证了全部 420 条有方向的室外机位路线，累计约 79.3 公里。另外 500 组随机室外起终点共约 119.9 公里，均能走到目标。后者在 Node.js 中的寻路计算中位数为 2.8 毫秒，95 分位为 17.8 毫秒，不计浏览器启动 Worker 和传输数据的时间。
- 在 Chromium、WebKit 的桌面和触屏视口分别检查三处水面。576 帧平移、432 帧转向通过同步检查。共比对 6,103 个反射投影样本，记录的最大误差为 0.0001 像素。计算时去除了水波扰动，静止后无重复反射抓取。
- 在触屏视口循环切换 10 个机位并旋转全景，连续测试三圈。两种浏览器的 WebGL 缓冲区采样峰值均约 45.17 MiB。每圈回到涌泉池并关闭全景后，缓冲区占用均为 27.97 MiB，纹理数量保持在 25 张。缓冲区统计不含帧缓冲、纹理字节和浏览器自身开销。

## 静态服务

使用 `npm --prefix Campus-Plaza run build:campus` 生成 `Campus-Plaza/campus/dist/`。完整保留目录结构，可部署到独立域名或子路径。只发布该目录的内容。网页使用相对路径，应用脚本、Worker、模型、图片与贴图均来自同一站点。

- 入口 `index.html` 使用 `Cache-Control: no-cache`。带内容哈希的脚本与目录可缓存一年并标为 `immutable`。发布时先上传新资源，再更新入口，旧版本可保留一段时间以支持已打开的页面。
- 为 JS、JSON、GLB 和 HTML 协商 Brotli 或 gzip，分别使用随包提供的 `.br`、`.gz` 文件和对应的 `Content-Encoding`。保留原文件的 MIME 类型，并返回 `Vary: Accept-Encoding`。WebP 直接发送。
- GLB 使用 `model/gltf-binary`，Worker 使用 JavaScript 类型。使用内容安全策略时，需允许本站资源、内嵌样式、图片的 `data:` 和 `blob:` URL、解码器的 Blob Worker 与 WebAssembly。
- [本机服务](../tools/server.mjs)会自动协商压缩，只开放访客资源。直接用 `file://` 打开网页会导致资源和 Worker 加载失败。

## 验证

```sh
npm --prefix Campus-Plaza run test:campus
npm --prefix Campus-Plaza run test:campus:server
npm --prefix Campus-Plaza run test:campus:browser
npm --prefix Campus-Plaza run test:campus:webkit
npm --prefix Campus-Plaza run test:campus:water
npm --prefix Campus-Plaza run test:campus:quality
npm --prefix Campus-Plaza run test:campus:recovery
npm --prefix Campus-Plaza run test:campus:memory
npm --prefix Campus-Plaza run test:campus:perf
npm --prefix Campus-Plaza run test:campus:walk
node Campus-Plaza/campus/test/frames.mjs --standard
node Campus-Plaza/campus/test/frames.mjs --standard --phone
node Campus-Plaza/campus/test/frames.mjs --webkit --quick
node Campus-Plaza/campus/test/frames.mjs --webkit --quick --phone
node Campus-Plaza/campus/test/touch.mjs
node Campus-Plaza/campus/test/routing.mjs
```

浏览器测试使用本机可用的 Playwright Chromium 和 WebKit，必要时用 `CHROMIUM`、`WEBKIT` 指定可执行文件。画面巡检可运行 `node Campus-Plaza/campus/test/survey.mjs`，再运行 `node Campus-Plaza/campus/test/overview.mjs`。记录写入 `.test/campus/qa/`。

跨区测试在 20 Mbps、45 毫秒模拟网络下，从涌泉池步行至淳佑桥，再走到箴华音乐厅外。自选路线可运行 `node Campus-Plaza/campus/test/journey.mjs --limited spring classyard track college`。测试会实际点击导览中的地点，检查每一段是否走到目的地，并记录沿途帧间隔、加载请求与缓存峰值。

## 仅重建模型资源时需要

单独重建树皮和草地时，用 Blender 自带的 Python 运行 `Campus-Plaza/campus/tools/nature.py` 即可。脚本读取 `Campus-3D/textures` 里的 `japanese_camphor_bark`、`leafy_grass` 和 `grass_ground` 的底色与法线，生成两张 WebP。原始图像随仓库保存。

检出分支即可直接构建网页。重建下列原始数据需要本地完整的 `Campus-Interior/杭州二中·滨江校区.blend`、Blender 5.3.1、C++17 编译器和[广场资源重建](../README.md#可选的素材重建)生成的无损图像缓存。所有命令从仓库根目录执行，工作文件写入 `.test/campus/`，原始工程不会被回存。

```sh
blender=/Applications/Blender.app/Contents/MacOS/Blender
python=/Applications/Blender.app/Contents/Resources/5.3/python/bin/python3.13
folder=Campus-Plaza/campus/tools
run_campus_blender() {
  "$blender" -b --factory-startup --disable-autoexec -t 6 \
    'Campus-Interior/杭州二中·滨江校区.blend' --python-exit-code 1 -P "$@"
}
run_campus_blender "$folder/extract.py"
clang++ -std=c++17 -O3 -dynamiclib "$folder/raster.cpp" "$folder/visibility.cpp" -o .test/campus/raster.dylib
"$python" "$folder/walk.py"
node "$folder/routes.mjs"
"$python" "$folder/plan.py"
"$python" "$folder/panels.py"
"$python" "$folder/geometry.py"
"$python" "$folder/contact.py"
"$python" "$folder/initial.py"
"$python" "$folder/nature.py"
node "$folder/pack.mjs"
run_campus_blender "$folder/render.py" -- --bake --width 8192 lake
run_campus_blender "$folder/render.py" -- --width 2048 --samples 8 silver
run_campus_blender "$folder/render.py" -- --width 8192 --samples 32 \
  classroom gallery foyer lecture studio dining court grandstand hall
run_campus_blender "$folder/render.py" -- --width 8192 --samples 24 \
  lake bridge drop chizi library classyard track basket college poolhouse \
  residence refectory concert aiqing international arches practice
"$python" "$folder/tiles.py"
npm --prefix Campus-Plaza run build:campus
```

在原图尚未全部就绪时，`node Campus-Plaza/campus/tools/build.mjs --draft` 可供本地检查实时画面。发布构建会校验机位、碰撞网格和所有图块。详见[模型与素材说明](CREDITS.txt)。
