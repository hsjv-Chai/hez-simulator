# 杭州二中滨江校区 · 钟楼与国际部

[下载 Blender 模型](https://github.com/hsjv-Chai/hez-simulator/releases/download/v1.1.0/Campus-Clock.zip)　·　[版本说明](https://github.com/hsjv-Chai/hez-simulator/releases/tag/v1.1.0)　·　[八个方向看楼梯间](renders/orbit.png)

将 **Campus-Clock.zip** 解压到一个新目录，在 Blender 中打开 **Binjiang-Campus.blend**。文件内嵌了表面材质和渲染所需的色彩转换数据。使用 Blender 5.3.1 关闭自动执行，已单独重开并试渲染八个机位。打开模型无需安装插件或运行脚本。

## 与 Campus-Panorama 的关系

本版从 Campus-Panorama 的全校模型继续细化，保留了碎心湖、拱桥、竺可桢长廊等 17 组全景补建内容、场景 09 的 22 个全景机位以及多视角匹配点。新增细节主要集中在钟楼、电梯间、玻璃楼梯间和国际部。可独立使用，无需另装上一版。

仓库中的 `Campus-Clock/public/` 对应发布包内的说明、预览与校验工具。编辑母版单独存放，公开副本移除了相机叠图。若正在使用同名本地工程，请将发布包解压至另一目录。

## 楼梯间上下对齐

下图在同一机位和裁切范围内对比两个模型。左图的塔冠向左偏，前缘也向后退。右图把四根砖角柱接在下层砖墙上，保留伸出墙面的银灰色挑檐和偏心折板顶。

![原机位下的两版模型，左为修正前，右为修正后](renders/joint-comparison.png)

[四角平面图](renders/joint-plan.png)　·　[正面和侧面](renders/joint-views.png)　·　[接缝检查记录](validation/seam-views.json)

### 在 Blender 中查看

打开后从窗口顶部选择场景。按数字键盘 `0` 切换到活动相机，也可以使用「视图 → 摄像机 → 活动摄像机」。左右方向键切换帧，空格播放，`F12` 渲染。建议先另存副本再编辑。

| 场景 | 观察内容 |
| --- | --- |
| 16　检查对齐 | 第 1 帧对应上图右侧，第 2、3 帧分别看正面和侧前方。 |
| 22　绕塔一周 | 第 1、91、181、271 帧依次正对前、右、后、左四面。全程 360 帧，30 帧/秒，约 12 秒。 |
| 13、14、18、21 | 池边、仰视塔冠、校门和楼梯间背窗。注意相邻瓦顶挡住高窗的位置。 |
| 11、12、19、20 | 钟面、弧面电梯、转角玻璃、轿厢弧顶。场景 11 用第 49、76 帧对照轿厢状态，低位高度为示意。 |
| 15、17 | 国际部前庭、赭色门厅和屋顶拱架。场景 17 第 5、6 帧可从上方查看支座和拉杆。 |
| 01、02 | 校园沙盘与街区环境，打开后默认进入场景 01。 |
| 04、05、06、09、10 | 航线、航拍机位、运动场、园区巡览和校园近景。 |
| 03、07、08 | 航拍点、多视角匹配点和早期补点参考。场景 08 含推定数据。 |

移动整座玻璃楼梯间时选中 **◎ 方塔玻璃楼梯间**，塔冠、砖柱、折返梯和绕塔相机会一起移动。弧形电梯位于 **◎ 圆弧玻璃电梯间** 下。19 个实体场景共用建筑网格。

01–09 保留航拍灰片观感，10–22 的渲染默认经过标准显示转换。合成器中选中「DJI · 标准 / 鲜艳」后，按 `M` 可旁路，勾选「鲜艳版」可切换显示。点云保留自身颜色。

![从正面出发，每隔 45 度观察塔冠和墙体](renders/orbit.png)

## 工程范围与校验

v1.1.0 提供可编辑的 Blender 模型。仓库中的预览和核验工具与发布包对应，大文件位于 [Releases](https://github.com/hsjv-Chai/hez-simulator/releases/tag/v1.1.0)。公开副本保留相机与动画，未附航拍或录屏原图、相机背景叠图、原始影片、独立色表和实拍对照册。上一版的独立查看器保留在 [v1.0.0](https://github.com/hsjv-Chai/hez-simulator/releases/tag/v1.0.0)。

解压后可在 `Campus-Clock` 目录运行 `python3 source/verify.py` 核验文件。需要复查三维数据时，可用 Blender 5.3.1 的后台模式读取保存后的网格、点云、材质和相机。这一步仅检查，不会保存工程。

```sh
blender -b --factory-startup --disable-autoexec --python-exit-code 1 Binjiang-Campus.blend -P source/inspect_model.py
```

[公开副本记录](validation/model.json)包括 994 个网格、13 组点云、366 个材质、156 个相机数据块和 11 组场景状态。[离线出图记录](validation/offline-test.json)列出单独重开时验证的机位。[接缝检查工具](source/check_seam_views.py)在副本中运行时会更新对应的检查记录。[导出工具](source/public_export.py)用于从含参考图的编辑母版生成公开文件，无需对发布包再次运行。

## 来源与边界

建筑外观依据多段航拍与校园视频拟合，遮挡区域采用可见轮廓估计。[早期全景](https://720yun.com/t/dfvksyqms2y)用于补充缺失视角，冲突处优先参考较新影像。点位、尺寸和机位没有经过现场测量。接缝记录只说明模型内部的连接情况。校外体块供环境参照，模型不适用于测绘、施工和实际飞行规划。

地理数据 © [OpenStreetMap 贡献者](https://www.openstreetmap.org/copyright)，经整理的[校园周边](reference/osm-local.json)及[街区数据](reference/osm-district.json)按 [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/) 提供。表面贴图来自 [Poly Haven](https://polyhaven.com/license)，采用 CC0，[各材质作者及出处](textures/credits.json)随包提供。显示转换依据 DJI Mavic 3 D-Log 色表。其他参考素材的权利归各自权利人。
