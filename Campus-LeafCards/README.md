# 滨江校区乔木优化副本

本目录提供复建和校验脚本。Git 分支还在 `demo/` 下附带独立沙盘 `campus.html`、树木对照页 `compare.html` 和五种乔木模板 `trees.glb`。两个 HTML 可单独离线打开。复建时不需要这些演示文件，输出目录与原版平级，命名为「滨江校区·叶簇优化版」。

## 输入和运行环境

将本目录放在原版 v1.0.0 工程旁，保留下列目录结构。只用到本地工程和已发布的离线素材，无需原视频或外部贴图。

```text
工作目录/
  Campus-3D/
    杭州二中·滨江校区.blend
    滨江校区.glb
    reference/街区环境.glb
    SHA256SUMS.txt
    source/、viewer/ 及原版网页等
  campus-viewer/
    src/、tests/ 等
  滨江校区·离线查看器/
    打开校园.html、使用说明.txt、assets/
  Campus-LeafCards/
    build.py、build.mjs 等
```

本次使用 Blender 5.3.1 自带的 Python 和 NumPy、系统 Python 3.14、Node 24、npm，以及 Playwright 的 Chromium 和 WebKit。外部 Python 需要 3.11 或以上。Blender 优先读取环境变量 BLENDER，其次搜索 PATH 和 macOS 默认应用路径。NPM 依赖已锁定，浏览器测试需要对应的 Playwright 浏览器二进制文件。

从工作目录依次执行以下命令。

```sh
npm ci --prefix Campus-LeafCards --ignore-scripts
python3 Campus-LeafCards/build.py
node Campus-LeafCards/tests/suite.mjs
python3 Campus-LeafCards/build.py --package
python3 Campus-LeafCards/build.py --verify
```

若缺少测试用浏览器，可在安装依赖后运行 `Campus-LeafCards/node_modules/.bin/playwright-core install chromium webkit`。运行时只访问本地文件。网页入口由脚本构建，直接使用 file 协议即可打开。

第一次构建先核对原版三大输入的 SHA-256，再把它们复制到 `.test/leaf-cards/input/` 并设为只读。原版、旧查看器源码、旧离线版和两份原版发布包如存在，会在 `.test/leaf-cards/original.json` 记录逐文件校验值。Blender 为独立副本创建新的网格，保存到工作区后再移入输出目录。输出路径拒绝链接。

默认构建不覆盖已有成品。重新生成前请另存对副本的编辑，之后在构建命令中加 `--rebuild`。浏览器测试会更新输出目录下的对照页和验证记录。替换已有优化版压缩包时使用 `--package --rebuild`。要迁移到全新版本的原工程，请在新的空工作目录复建，避免混用两次输入记录。

## 构建过程

- `source_mesh.py` 从原模型的多边形和材质分离叶片、枝条圆环及其轴线。`bake.py` 选择四组枝梢，保留原叶片朝向和折线，在临时场景补充叶缘、脉线及针叶，输出正交烘焙图集。细分只发生在烘焙场景。
- `grove.py` 生成五套低面数枝干和叶簇。面片之间采用交叉角和弯曲偏移，每个叶簇顶点的法线是其坐标减去树冠球心后的单位向量。这与同心光滑球面上最近点的外法线方向一致。
- `optimize.py` 依据原树种、位置分组和树高分配模板。随机流以对象名称为种子，改变冠幅、朝向和色调。原树高与根部位置保持不变。Blender 使用自定义拆分法线、物体颜色和阈值为 0.5 的遮罩。日景补光只影响可见表面与反射，系数在材质节点内可以调整。
- `glb.py` 直接复用原 GLB 中非乔木的索引、顶点、遮蔽颜色、材质及图片数据。每个树木模板有两个图元，依次是枝干和叶簇。`portable.py` 从完成的校园 GLB 提取完全相同的五个网格及图集，输出可独立导入的模板文件。
- `build.mjs` 读取原版界面和机位表，生成两个独立入口。`web/assets.js` 为每种模板批量实例化，叶簇用 `setColorAt` 写入逐株色差。双面片使用朝向树冠外部的法线，避免反面翻黑。`web/motion.js` 按相同索引裁剪矩阵和颜色，反射与主画面分别处理。阴影更新时保留视野外的投影物体。
- `pack.mjs` 和 `web/stream.js` 只用于网页封装。顶点属性按字节列分组、差分后用 gzip 压缩，外围街区共用校园中内容完全相同的贴图。标准 GLB 自带全部资源，不依赖此解码器。重建后的数据与文件逐字节比对。
- 两个网页入口保留航线、选点、比例和图层功能。南门自由观察镜头的方位、距离和仰角调整到街树前方的中轴视角。原生 Blender 相机及航拍拟合数据没有调整。

## 验证范围

`tests/native_compare.py` 独立打开两份隔离文件，比较树位、树高、非乔木网格、场景对象表、图像与相机。另一次独立打开只允许读取打包图片，并用 Cycles 渲染四处参考视图。三个 GLB 都经过 Khronos Validator 和 Blender 导入回读。`tests/verify.py` 独立校验每类数据，包括几何、球化法线、硬裁剪、图集、网页解码和源文件校验值。

`tests/suite.mjs` 在 Chromium、WebKit 中验证离线浏览、屏幕布局、图层、量距、航线与同机位对照。它还会以关闭视锥裁剪的临时版本复核 11 个画面。测试结果写入优化副本的「验证」目录。主画面绘制量与模型三角面总数采用不同统计范围，详见交付目录的使用说明。

若只调整界面，可在已完整构建的工作目录执行 `node Campus-LeafCards/build.mjs --code-only`。这一步会检查缓存与 GLB 的一致性。修改几何、图集或封装方式后应完整复建。修改对照页可在已经生成比较截图后运行 `node Campus-LeafCards/build.mjs --preview`。

「使用说明.md」是交付目录的说明模板。运行打包命令后其中的链接指向同一目录内的成品。影像使用范围、原始地图和材质信息沿用原工程的资料说明与查看器许可文件。

## 独立重建对照

若另有一份在空目录中重新生成的结果，可执行 `python3 Campus-LeafCards/tests/reproduce.py "/路径/滨江校区·叶簇优化版"`。它核对三份 GLB 的场景与网格、PNG 像素数据与色彩配置、两个网页及其嵌入的模型、统计与导入报告。Blender 会在 PNG 中记录日期和渲染耗时，独立重建对照只排除这些计时字段。对已交付文件执行 `--verify` 时仍按完整文件的 SHA-256 校验。
