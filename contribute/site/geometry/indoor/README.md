# 校园照片选点 · 室内剖切数据

`indoor.json` 供投稿站按需打包。它记录照片中所见物件在联合模型中的位置。坐标为场景 31 的原生世界坐标，单位米，Z 轴向上，保留三位小数。网站只需要打包后的各区几何与边界。无需上传 Blender 工程、中间网格、相机、照片或贴图。

## 收录范围

| 场景 | 选区 | 标识 | 主要部件 | 三角面 |
|---|---|---|---|---:|
| 24 | 仲云楼二层样板间 | `zhongyun-class2` | 前后门、讲台、推拉绿板、课桌椅、薄荷绿储物柜和柜式空调 | 7,636 |
| 25 | 仲云楼二层南廊 | `zhongyun-south2` | 红砖柱、原栏杆与花槽、教室外立面 | 4,174 |
| 25 | 仲云楼一层南廊 | `zhongyun-south1` | 廊柱、石材嵌带、展板与门窗 | 2,230 |
| 26 | 鹤琴书院一层门厅 | `heqin-lobby` | 四根石柱、玻璃入口、两对木门、四张木条座椅 | 2,778 |
| 27 | 食堂一层餐厅 | `canteen-dining` | 方柱、餐桌和连凳、种植槽、取餐窗口及回收台 | 11,580 |
| 28 | 君复体育馆场地层 | `gym-court` | 篮排球场线、篮球架、篮网、场边长椅、悬挑看台和阶梯 | 14,748 |
| 29 | 箴华音乐厅观众层 | `music-auditorium` | 弧形梯席、座椅、前排窄桌、舞台、侧幕、屏幕和侧墙窄窗 | 19,808 |

五处建筑，七个选区，314 个部件与颜色组合，62,954 个三角面。原始 JSON 为 3,998,712 字节，整体 gzip 约 468 KiB。站点另按区量化打包。

## 依据与精度

- 来源为 [hez-simulator v1.2.0](https://github.com/hsjv-Chai/hez-simulator/releases/tag/v1.2.0) 整校工程及 [滨江联合校正](https://github.com/hsjv-Chai/hez-simulator/pull/2) 的现况 31。校正模型文件 SHA-256 为 `4a91a3c4f488d6a945fa32f9a34366cbf13755e013b353fe10fe35973e3dec4c`。复建后 Blender 内部标识可能改变，因此还校验所用网格、材质槽和世界矩阵的内容签名。
- 提取时核对场景 24 与 25 共用同一批网格。其他区域只取室内场景与 31 共享的可见对象，另采用 31 已纠正的体育馆东西门接地与边带。对象实际使用清单见 [sources.json](sources.json)，共 1,400 个去重对象。原始工程和其他材料的来源与授权见[上游说明](https://github.com/hsjv-Chai/hez-simulator/tree/v1.2.0/Campus-Interior/public)。
- 已移去屋盖、天花、上部横梁和大部分悬吊件，墙体按空间截短。模型保留对象方向、位置及楼层高差。门扇与曲线踏步沿用原网格投影，板件和座椅以局部尺寸简化，细杆用双面薄片，植株用原叶片外包形状。球场拼板合并成较宽的色带，部分线条提高数毫米以避开同面闪烁。
- 选区来自真实模型的地板轮廓。音乐厅将 22 块原梯席和台前地面合并，闭合厘米以内的接缝。檐口、向外伸出的柱和窗台不会扩大可选楼层范围。一层、二层南廊在平面相叠，教室与南廊交界处共享少量墙厚，平面落点可对应多个楼层和空间。
- 样板间的 48 套课桌椅、39 扇储物柜门、食堂 133 组长桌、体育馆 280 席、音乐厅 740 席均为工程内的实例数量。现实家具布置、座位总数和局部尺寸仍需实测。坐标小数位仅反映数据存储精度。
- 只保留一间有依据的教室。未复制相邻房间，未纳入书院内部定位不确定的报告厅和琴房、食堂后厨、历史泳池及演出方案。超出选区可用自由落针与补充说明。

## 复现

使用 Blender 5.3.1 和外部 Python。验证环境为 Python 3.13.13、NumPy 2.4.6、SciPy 1.18.0、Shapely 2.1.2。先按联合校正工程的 `geometry/README.md` 生成并核验整校副本。进入本目录，指定该副本与投稿站地点表的路径。下例将生成的整校副本放在上一级目录。

```powershell
$blender = (Get-Command blender).Source
$campus = Resolve-Path -LiteralPath '../campus.blend'
$places = Resolve-Path -LiteralPath '../../lib/places.json'

& $blender --background --factory-startup --disable-autoexec --offline-mode $campus --python-exit-code 1 --python sample.py
if ($LASTEXITCODE -ne 0) { throw '网格读取失败' }
python -B -X utf8 build.py
if ($LASTEXITCODE -ne 0) { throw '选区提取失败' }
python -B -X utf8 check.py --places $places
if ($LASTEXITCODE -ne 0) { throw '选点验证失败' }
```

1. [sample.py](sample.py) 只读现况工程，提取可复用的局部网格、变换和材质名称。生成 `geometry.npz` 与 `geometry.json` 两份中间文件。
2. [room_data.py](room_data.py) 按相连网格拆分部件。[limits.py](limits.py) 提供地面范围。[room_parts.py](room_parts.py) 与 [picker.py](picker.py) 按房间提取并着色。[build.py](build.py) 检查源数据，去除在站点精度下退化或重叠的三角面，生成 `indoor.json` 和 `sources.json`。
3. [check.py](check.py) 可直接对 `indoor.json` 和地点表做复核。它检查坐标范围、地面边界、部件名、三角面、16 位打包范围和点选，写出 [audit.json](audit.json)。可以单独运行 `python -B -X utf8 limits.py` 查看初始覆盖边界。
4. 若联合工程有更新，先对照变动处的对象、网格分块编号和坐标，再更新对应映射和 `build.py` 中的几何签名。脚本在检测到源几何变化后会停下并列出新签名。

## 验证结果

`indoor.json` 的 SHA-256 为 `e53cb471e592aac6ecb675e39cee62cf7301117d888be89ca3b0d498b5d7088a`。原始几何和站点的 XY 2 毫米、Z 1 毫米量化几何各执行 24 个垂直射线测试，48 次命中均符合预期，两种精度下均无退化或重复三角面。各选区三角面俯投影覆盖地板范围的比例均达到 99.998% 以上。此指标用于检查模型孔洞，不代表现场测量精度。

| 选区 | 部件 | 世界坐标 [x, y, z] |
|---|---|---|
| 仲云楼二层 | 学生课桌 | [1.548, 87.534, 5.317] |
| 仲云楼二层 | 储物柜 | [-3.095, 86.543, 5.683] |
| 仲云楼二层 | 红砖柱 | [6.033, 81.168, 6.402] |
| 仲云楼一层 | 一层南廊地面 | [1.806, 81.509, 1.104] |
| 鹤琴书院 | 木条座椅 | [143.442, 215.587, 1.324] |
| 食堂 | 餐桌 | [-105.439, 202.618, 1.352] |
| 君复体育馆 | 看台座椅 | [73.899, 34.532, 7.126] |
| 箴华音乐厅 | 舞台 | [-118.110, 138.088, 1.698] |
