# 校前广场 · 浏览器漫游测试版

![涌泉池旁的浏览器自由漫游实测画面](preview.jpg)

从涌泉池东南侧进入，在杭州二中滨江校区南门内侧、钟楼前、滴水壁和君复体育馆前的广场铺装上行走。可以看见邻近建筑和街景。校门以外、楼梯、室内、其他校区道路和水池均不开放。

## 运行

从仓库根目录执行以下命令。建议使用 Node.js 22.16 或更新版本，开发时使用 Node.js 24。依赖与广场资源独立，正常构建无需下载完整校园工程。

```sh
npm --prefix Campus-Plaza ci
npm --prefix Campus-Plaza start
```

打开 [本机预览](http://127.0.0.1:4174/)，用 Ctrl+C 停止。设置 `PORT` 可更换端口。浏览器需要启用硬件加速并支持 WebGL 2。入口通过 HTTP 读取独立资源，不能直接双击 HTML。

已拿到成品包的用户可按[使用说明](使用说明.txt)直接启动。Mac 上双击「打开校前广场.command」会启动本机临时端口并打开浏览器。修改源码后，请重新运行 `npm --prefix Campus-Plaza run build`。

## 试走一圈

1. 按住 W 向前走到池沿，拖动环视。试着点击水池另一侧的石板路，路线会绕开水池。再点一次画面或按 Esc 即可停下。
2. 按 2 到南门校训前，按住 Shift + W 尝试走出校门。到边界时会收到提示。按 M 打开地图，点广场外的区域也不会越界。
3. 点底部缩略图或按 1–5 选择涌泉池、南门校训、钟楼远眺、滴水壁、君复体育馆。点「8K 全景」后放大看题字。离开预设地点时，全景会切换到最近的机位。回到自由漫游会保留该机位与观察方向。
4. 桌面端用 WASD、方向键移动，Q/E 转向，滚轮缩放。触屏用左下角摇杆、单指拖动和双指缩放。Home 可复位，C 保存干净的 PNG，H 隐藏界面，P 查看帧率、绘制量和传输量。

## 资源与边界

- [导航](src/navigation.js)从原模型的广场铺装轮廓生成可走范围，扣除池沿、台阶、花台、树干和垃圾桶等障碍。视点高度固定在模型坐标 1.78 米。键盘、摇杆、地面点选、地图寻路和[机位](src/views.json)共用同一判定。链接参数不能指定外部坐标，页面没有飞行或全校切换入口。
- [实时场景](src/world.js)在浏览器 GPU 上绘制。首帧读取量化并经 Meshopt 压缩的广场主体，树木和灌木分批实例化。地面使用 Cycles 烘焙光照，水面用反射相机，雕塑用局部反射贴图。移动时控制像素量，停止后恢复较高分辨率。较远的建筑使用外立面、暗面和一条透明远景贴图，水景、题字和西侧细节分批加载。
- [水面倒影](src/reflections.js)按涌泉池和滴水壁的水位分别投影。原地转头时按当前视线重新采样缓存，离开缓存覆盖范围或发生位移时在同一帧重绘。反射只绘制可见水面所需的场景，保留卵石和主要水帘，省去细小水滴、花朵及远处题字。静止时水波以约 30 帧/秒更新，复用反射贴图。开启系统的减少动态效果后，水波静止，视角变化仍会更新倒影。
- [全景](src/panorama.js)使用同一模型在五个固定点渲染的 8192 × 4096 等距柱状图。先显示宽 1536 像素的预览，再按视野选择 8 × 4 张 WebP 图块，每边留 2 像素接缝余量。每个机位同时请求至多两张高清图块，转头后逐步释放视野外的纹理。全景与实时画面在树冠、反射和光影上会有差异。
- [打包脚本](tools/build.mjs)按清单复制素材并校验机位。成品包含周边可见外立面和街景，未打包全校查看器、完整校园模型、可游览室内或航拍参考帧。行走限制用于控制游览体验，浏览器仍能读取用于渲染的公开资源。

## 静态服务

`npm --prefix Campus-Plaza run build` 生成 `Campus-Plaza/dist/`。只需把该目录的内容作为一个独立静态站点或子目录提供。脚本、解码器、纹理与模型都从同一站点加载，浏览时无需连接外部 API。

[本地服务](tools/server.mjs)仅监听 127.0.0.1。它对入口 HTML 做缓存重验证，对有内容摘要的脚本和资源目录使用一年不可变缓存。支持 Brotli 的请求优先返回预压缩版本，响应包含 `Content-Encoding: br` 和 `Vary: Accept-Encoding`。普通静态托管可直接使用原文件。若要复现实测传输量，需开启预压缩响应，尤其是 GLB。发布新版时应先上传新资源，再更新入口，并暂时保留旧版资源供已打开的页面访问。

## 测试

```sh
npm --prefix Campus-Plaza test
npm --prefix Campus-Plaza run test:server
npm --prefix Campus-Plaza run test:browser
npm --prefix Campus-Plaza run test:webkit
npm --prefix Campus-Plaza run test:water
npm --prefix Campus-Plaza run test:perf
```

前两项覆盖机位间路径、随机移动、交付网格的障碍采样、植被、160 张高清图块、两处水面的投影和本机 HTTP 访问范围。其余测试使用 Playwright 浏览器。缺少浏览器时，在本目录执行 `npx playwright-core install chromium webkit`，也可通过 `CHROMIUM` 和 `WEBKIT` 指定可执行文件。浏览器测试用独立的本机临时端口，截图、性能报告与追踪文件写入仓库根目录的 `.test/plaza/qa/`。

### 水面同步测试

按 1 回到涌泉池，用 Q/E 快速左右转头再松开，观察白色卵石与倒影的接触处。接着用 A/D 横移，并滚轮缩放。按 4 切换到滴水壁后再次转头。开启系统的减少动态效果时也可以重复这组动作。

[逐帧测试](test/water.mjs)读取浏览器提交的相机和反射矩阵，比较水面采样方向与对应虚像的投影。表中记录每轮投影偏差超过 1 个主画面等效像素的帧数，计算时排除有意的波纹扰动。旧版为 `693f54f`。本轮在 Apple M5 上运行 Chromium，桌面视口 1440 × 900、像素比 2，手机模拟视口 390 × 844、像素比 3。

| 动作 | 桌面旧版 | 桌面新版 | 手机视口旧版 | 手机视口新版 |
| --- | ---: | ---: | ---: | ---: |
| 原地转头，108 帧 | 81 | 0 | 93 | 0 |
| 池边横移，84 帧 | 62 | 0 | 72 | 0 |
| 滴水壁转头，28 帧 | 20 | 0 | 24 | 0 |

新版 Chromium 与 WebKit 的转头、横移主画面均约 60 帧/秒。移动时两种视口的主画面仍分别为 1642 × 1026 和 515 × 1114。此处测量的是渲染提交时的投影同步和帧间隔，实际设备显示延迟需另测。

### 本机一次测试记录

测试环境为 Apple M5、macOS、Chromium 156.0.8078.4、Metal。Chromium 和 WebKit 都通过了桌面与触屏视口的操作检查。网络通过 Chromium 开发者协议模拟，所有视口共用这台 Mac 的硬件。下表为单轮观测，尚未通过公网或实体手机验证。

| 视口与网络 | 冷启动可操作 | 缓存复访 | 初次全景预览下载 | 首个视野高清图块下载完成 |
| --- | ---: | ---: | ---: | ---: |
| 1440 × 900，本机不限速 | 247 ms | 242 ms | 4 ms | 38 ms |
| 1440 × 900，20 Mbps，45 ms | 1296 ms | 279 ms | 100 ms | 372 ms |
| 390 × 844，20 Mbps，45 ms | 1278 ms | 265 ms | 103 ms | 379 ms |
| 390 × 844，5 Mbps，80 ms | 4301 ms | 313 ms | 296 ms | 1089 ms |

可操作时间取页面开始加载至首次三维绘制并启用输入的 `plaza-interactive` 标记。冷启动约传输 2.43 MB，包含约 1.03 MB 的主模型。桌面 20 Mbps 下，连续转向 3 秒的动画回调约 60 帧/秒，帧间隔第 95 百分位为 16.8 毫秒。全景两列均从选择涌泉池全景起算，计至网络响应结束，未计屏幕显示耗时。首次视野加预览共约 547 KB，使用 4 张高清图块。

## 可选的素材重建

日常开发使用分支内的 `assets/` 即可。以下只适用于本地持有第 31 场景合模、原始纹理和 Blender 5.3.1 的建模环境。原始合模与材质文件未随本分支提供。请从仓库根目录运行。中间缓存写入 `.test/plaza/`，脚本不会保存修改到源工程。

```sh
blender=/Applications/Blender.app/Contents/MacOS/Blender
blend='Campus-Interior/杭州二中·滨江校区.blend'
run_plaza_blender() {
  "$blender" -b --factory-startup --disable-autoexec -t 6 "$blend" --python-exit-code 1 -P "$@"
}
run_plaza_blender Campus-Plaza/tools/geometry.py
node Campus-Plaza/tools/pack.mjs
run_plaza_blender Campus-Plaza/tools/render.py -- --bake spring
run_plaza_blender Campus-Plaza/tools/render.py -- --probe --width 2048 --samples 18 spring
run_plaza_blender Campus-Plaza/tools/render.py -- --horizon --width 4096 --samples 16 spring
run_plaza_blender Campus-Plaza/tools/render.py -- --width 8192 --samples 32 spring axis west wall gym
/Applications/Blender.app/Contents/Resources/5.3/python/bin/python3.13 Campus-Plaza/tools/textures.py --env --probe --horizon --views
```

重建使用 `Campus-LeafCards/demo/trees.glb` 与 `Campus-Clock/textures/` 中的 `red_bricks_04_color.jpg` 和 `granite_tile_color.jpg`。详见[模型与素材说明](CREDITS.txt)。构建时会把 Three.js 和 Meshoptimizer 的许可附到 `dist/credits.txt`。
