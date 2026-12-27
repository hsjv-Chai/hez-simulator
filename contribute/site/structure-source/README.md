# 滨江校区投稿站 · 结构线图

16 处建筑或局部，每处两张 1100 × 500 透明 SVG。明暗版共用投影和路径，暖色表示希望补拍的位置。线图用于辨认地点与核对模型，未做现场测绘。

## 几何依据

[校园工程 v1.2.0](https://github.com/hsjv-Chai/hez-simulator/releases/download/v1.2.0/Campus-Interior.zip) 经 [联合校正 BJ-GEO-1.2.0-r1](https://github.com/hsjv-Chai/hez-simulator/tree/ca75aeab847859c10ebdc164e4afb51f674fb04c/Campus-Interior/public/geometry) 生成整校副本。[构件清单](selection.json) 逐图列出地点 ID、场景及对象名。门口图的文件名为 `gate`，投稿地点 ID 为 `south-gate`。

- 14 组取场景 01。原泳馆只画现有外壳，省略旧池区和已撤临时棚。公寓名称沿用合作版，西为第一、东为第二。
- 仲云楼取场景 24 二层样板间，剖去近墙和顶板，桌椅排列仍待复核。
- **西区前庭取场景 35 的大阶备选。** 两侧边界与平台接法尚未证实，展示时保留「备选」字样。

按网格边界、转角和材质槽求线，逐段扣去遮挡区间。细缝按手机显示宽度抽稀。风雨篮球场的膜面和弧梁取自原网格，分叉撑用校正脚本的轴线表示。局部色块取构件的简化轮廓。

## 从整校工程重建

1. 解压 v1.2.0，将上方固定版本的 `geometry` 目录放到 `Binjiang-Campus.blend` 同级，按其 README 用 Blender 5.3.1 构建并复验 `campus.blend`。这里只需要整校副本。
2. 在本目录运行下列命令。将 `campus.blend` 替换为已复验副本的路径，用新目录存放中间文件和成图。第一行只读选定构件并导出到本地。其余命令用独立 Python 3.13 环境运行。

```sh
blender --background --factory-startup --disable-autoexec --offline-mode --threads 2 campus.blend --python-exit-code 1 --python export_mesh.py -- mesh
python -m pip install -r requirements.txt
python build_svg.py mesh diagrams
python check.py diagrams
```

`check.py` 校验每对线图的路径、画面宽度、文件大小及 [SHA-256](SHA256SUMS)。跨平台浮点运算可能影响取整，哈希变化时需核对差异。导出的 `mesh/*.npz` 只供本机重建，勿提交。

## 许可和署名

本目录新增 Python 程序采用 [GPL-3.0-or-later](LICENSE)。校正脚本的许可和字体说明见其 [README](https://github.com/hsjv-Chai/hez-simulator/blob/ca75aeab847859c10ebdc164e4afb51f674fb04c/Campus-Interior/public/geometry/README.md)。衍生线图保留原校园工程的来源及权利限制，程序许可不涵盖第三方模型与素材。

[原工程说明](https://github.com/hsjv-Chai/hez-simulator/tree/v1.2.0/Campus-Interior/public) 载明地理数据 © [OpenStreetMap 贡献者](https://www.openstreetmap.org/copyright)，相关数据库遵循 ODbL 1.0。[Poly Haven](https://polyhaven.com/license) 贴图为 CC0。其他素材权利归各自权利人。本目录不分发工程、地图数据库、贴图、实拍照片或私有几何缓存。
