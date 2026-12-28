# 滨江校区俯视选点图

`overview.svg` 显示地名、北箭头和 50 米比例尺。`ground.svg` 取同一组图层，去掉文字、指北和比例尺。两图可原位切换。`meta.json` 记录 18 个标签锚点、坐标范围、来源和图件 SHA-256。

## 坐标

采用联合校正版室外场景 01 的 Blender 世界坐标，米制，X 向东、Y 向北、Z 向上。与场景 31 共用平面坐标。图幅西界 −249、东界 291、南界 −19、北界 281。SVG 视口为 `0 0 1080 600`。

```text
u = 2 × (x + 249)        v = 2 × (281 - y)
x = u / 2 - 249          y = 281 - v / 2
```

将触点换算到实际显示的图像矩形，扣除留白、平移和缩放，再应用以上逆变换。标签只供导览，用户落点保留精确坐标。校外只绘背景。

## 从联合模型重建

以 [BJ-GEO-1.2.0-r2 指定版本](https://github.com/hsjv-Chai/hez-simulator/tree/3286376163dd06d42f11901ac93fb1a422b0bab2/Campus-Interior/public/geometry) 的说明为准。先用 [v1.2.0 原件](https://github.com/hsjv-Chai/hez-simulator/releases/tag/v1.2.0) 和该版本的 `geometry/build.py` 生成并核验整校 `campus.blend`。已有同版联合校正工程可直接用。历史泳池场景、室内组件、原始照片和网络瓦片均不参与制图。

把四个 Python 脚本置于同一可写目录，在该目录运行。下例的 `../campus.blend` 可改为工程实际路径。已验证 Blender 5.3.1、Python 3.13、NumPy 2.4.6、Shapely 2.1.2。

```sh
python -m pip install numpy==2.4.6 shapely==2.1.2
blender --background --factory-startup --disable-autoexec --offline-mode --threads 2 ../campus.blend --python-exit-code 1 --python extract.py
python -B project.py
python -B draw.py
```

`extract.py` 只读场景网格和世界变换，输出本地中间文件 `plan-index.json` 和 `plan.npz`。`project.py` 按物件、材质和高度提取屋面、道路、水体及场地，输出 `plan-geometry.json`。它会检查用到的 131 个物件序号、名称及材质槽，若工程升级需先核对选择器。`draw.py` 生成两份 SVG 和元数据。改色或调整地名只需重跑最后一步。中间文件及截图无需发布。

## 检查

```sh
python -m pip install playwright==1.60.0
python -m playwright install chromium
python -B check.py --screenshots
```

有 Microsoft Edge 可省去 Chromium 安装并加 `--edge`。加 `--zones path/to/zones.json` 可按优先级核对每个锚点的实际命中地点。该文件可用外景提取器导出的区域数组，或含 `zones` 数组的选点数据。使用含中文字体的环境核对真实字宽。检查页只读取本地 SVG，生成 `checks.json`。可选截图覆盖 320、350、390、1080 像素宽度。

- 两份图层正文完全一致。18 个标签按区域最高优先级全部命中，公寓西一东二，原游泳馆仅表示原建筑。
- 看台后通道采用物件 3336 的铺地投影，单独绘于屋檐之上。自南口 y≈67.38 延伸到北口 y≈170.86，北段向东偏移约 1 米。取 10 个东西向截面，模型宽约 3.20 米，SVG 边缘与投影截面最大差 0.026 米。
- SVG 的边界、通道、看台顶、风雨球场顶和跑道外轮廓与投影的离散 Hausdorff 距离分别为 0.028、0.027、0.030、0.195、0.028 米。这些数值衡量制图简化误差，校园实地尺寸仍受源模型精度限制。
- 场线根据场地网格提取中线。屋顶色、短投影、场线宽度和 461 处树冠作导览符号化处理。跨屋面遮挡的通道以可步行地面为准。

## 来源与署名

联合模型来自 [hez-simulator](https://github.com/hsjv-Chai/hez-simulator/tree/v1.2.0/Campus-Interior/public) 及 [联合校正工作](https://github.com/hsjv-Chai/hez-simulator/pull/2)。外景原作署名 [HZ2-Binjiang contributors](https://github.com/Loughshinny102/HZ2-Binjiang)，适用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。本图依联合模型重新投影和绘制，调整了图层、颜色、阴影、场地线和地名。

地图来源沿用上游署名 [OpenFreeMap](https://openfreemap.org/) · [© OpenMapTiles](https://openmaptiles.org/) · [© OpenStreetMap contributors](https://www.openstreetmap.org/copyright)，地图数据库遵循 [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/)。网页展示时保留署名和许可链接。本目录 Python 增量代码采用 [GPL-3.0-or-later](https://www.gnu.org/licenses/gpl-3.0.html)，源工程和其他材料依各自上游说明使用。
