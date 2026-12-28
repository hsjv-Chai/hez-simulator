# 滨江校区选点数据

[先看选点页](https://loughshinny102.github.io/HZ2-Binjiang/contribute/?locate=1) · [数据清单](../lib/coverage.json) · [交互实现](../app/locator/) · [射线测试](../scripts/location.test.ts)

日常修改投稿界面无需安装 Blender。版本库已包含 `public/picker/` 内的地图、8 个压缩网格和 `lib/coverage.json`。前端直接使用这些文件。需要更新校园几何时才重新提取。

## 数据来源

用 [hez-simulator v1.2.0](https://github.com/hsjv-Chai/hez-simulator/releases/tag/v1.2.0) 的整校工程和 [联合校正 r2](https://github.com/hsjv-Chai/hez-simulator/tree/3286376163dd06d42f11901ac93fb1a422b0bab2/Campus-Interior/public/geometry) 复建。室外取场景 01 的连续外壳，室内使用场景 31 与分区共用的网格。进入室内后只显示该切片。地图、室外和室内共用世界坐标，单位米。X 向东，Y 向北，Z 向上。

这套数据供找位置使用。校内实际变化以新照片为准。公寓暂按西一东二。旗台依现有三维工程置于田径场东侧，旧表的“南门旗台”别名仅保留给历史记录。美食广场缺少可靠边界。原游泳馆只显示外壳。都可手填具体位置。没有把其他楼层推测成样板间的副本。

## 从零复建

1. 按上面固定版本的联合校正说明，用 Blender 5.3.1 构建并校验整校副本 `campus.blend`，把它放在本目录，或在下面改为绝对路径。全程在本机运行，无需启动渲染。
2. 在单独的 Python 3.13 环境安装依赖。以下命令从 `contribute/site/geometry` 开始。建议在干净的工作树运行，最后一步会更新选点资源。

```sh
python -m pip install -r outdoor/requirements.txt scipy==1.18.0
blender --background --factory-startup --disable-autoexec --offline-mode --threads 2 campus.blend --python-exit-code 1 --python outdoor/extract.py
python -B outdoor/build.py
python -B outdoor/validate.py
blender --background --factory-startup --disable-autoexec --offline-mode --threads 2 campus.blend --python-exit-code 1 --python indoor/sample.py
python -B indoor/build.py
python -B indoor/check.py
blender --background --factory-startup --disable-autoexec --offline-mode --threads 2 campus.blend --python-exit-code 1 --python plan/extract.py
python -B plan/project.py
python -B plan/draw.py
python -B pack_picker.py outdoor/outdoor.json indoor/indoor.json ..
cd ..
npm ci --include=dev --include=optional
npm test
```

3. 在 [底图检查](plan/) 中用 `--zones ../outdoor/zones.json` 复核中文标签和通道。以 [室外检查](outdoor/)、[室内检查](indoor/) 和 `npm test` 的投影、命中、完整性报告为准。复建会生成新的 Blender 内部标识，因此整文件摘要可能改变。脚本分别核对实际使用的网格与对象。若几何签名变化，先检查构件和图层，再更新映射。不要直接忽略错误。
4. 提交替换后的地图、元数据、清单和清单指向的 8 个网格。删除本次替换后不再引用的旧网格。中间网格、工程、照片、原始视频和本地审核数据均不发布。

## 格式与误差

- 区域多边形只负责给落点命名。顶视图的归一化坐标为 `u=(x+249)/540`、`v=(281-y)/300`。用户点击的位置不会替换为标签锚点。
- 网格是 gzip 压缩的二进制文件。解压后先读一个小端 uint32 表示 JSON 头的字节数。头内有版本、原点、各轴步长和部件分组。其余是小端 int16 三角形坐标，按 `world = origin + value * unit` 解码。分组记录地点、部件、颜色、坐标分量数和装饰标记。
- 室外平面步长 1 厘米，室内 2 毫米，高度 1 毫米。这是数字量化步长，现场精度取决于源模型。装饰树木不挡选点射线。剖开看台时，同一套裁切后的三角形同时参与显示与命中。
- 室外模型 134,350 个三角形。室内有 7 个独立切片，共 62,954 个三角形。当前 8 个网格合计 1,063,566 字节。压缩程序版本不同可能改变文件名，使用同一次生成的清单和文件。

[程序许可](../LICENSE) · [上游说明](https://github.com/hsjv-Chai/hez-simulator/tree/v1.2.0/Campus-Interior/public) · [地图署名与许可](plan/#来源与署名)
