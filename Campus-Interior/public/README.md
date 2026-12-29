# 杭州二中滨江校区 · 室内外合模与校园十景

## 查看改造后的羽毛球馆

解压 [v1.2.0 整校包](https://github.com/hsjv-Chai/hez-simulator/releases/download/v1.2.0/Campus-Interior.zip)，把本分支的 [geometry 文件夹](geometry/) 与两份原始 `.blend` 文件放在同一目录。用 Blender 5.3.1 按[构建说明](geometry/README.md#生成和复验)生成副本。要在整校模型中查看羽毛球馆，执行前两条命令即可。

| 生成的文件 | 打开位置 | 羽毛球馆机位 |
| --- | --- | --- |
| `campus.blend` · 整校 | 场景 31 第 156 帧 | [场边视角](renders/badminton-courtside.png)，第 157–160 帧可看窗墙、网架、风管与全场 |
| `rooms.blend` · 室内组件 | 场景 24 第 41 帧 | 切到场景 32 第 51 帧看[两排六片场地的剖视](renders/badminton-section.png)，整校版也有此机位 |
| `badminton.blend` · 独立馆 | 场景 31 第 156 帧 | 从整校副本[单独导出](geometry/README.md#羽毛球馆原游泳馆)，保留五个馆内机位和可隐藏的窗外近景 |

新版移除了历史泳池场景 34、36，其他场景编号不变。场地和网架按场边照片复原。照片中能辨认出 11 根网柱，远排最右侧未入镜的一根按相邻球场的规格补齐。水深牌和排水格栅在照片中仍可见。更多地点见[新版场景索引](geometry/README.md#在-blender-里查看)。

## v1.2.0 发行包

[下载整校和室内组件](https://github.com/hsjv-Chai/hez-simulator/releases/download/v1.2.0/Campus-Interior.zip)　·　[下载十景机位工程](https://github.com/hsjv-Chai/hez-simulator/releases/download/v1.2.0/Campus-Ten-Views.zip)　·　[版本记录](https://github.com/hsjv-Chai/hez-simulator/releases/tag/v1.2.0)

以下场景、预览和校验记录对应 v1.2.0 原包。将所需的压缩包解压到空目录。三个工程均可在 Blender 5.3.1 中独立打开，渲染所需贴图已内嵌。打开时可以禁用自动执行脚本。用右上角的场景菜单选地点，按小键盘 0 或选择「视图 → 相机 → 活动相机」回到取景画面。实体预览关闭了阴影，正式渲染保留光照、反射和投影。

| 工程 | 内容 | 打开后 |
| --- | --- | --- |
| 整校包 · `Binjiang-Campus.blend` | 34 个场景，含校园外观、周边、点云、题字、室内与剖视 | 从场景 24 的教室后排看讲台。切换到 **31** 查看室内外合模 |
| 整校包 · `Interior-Rooms.blend` | 10 个场景，只载入室内、陈设、灯具和相机 | 从场景 24 开始。适合单独编辑构件，窗外没有校园环境 |
| 十景包 · `Campus-Ten-Views.blend` | 5 个室外机位和 5 个室内机位。每个都有独立的相机和灯光 | 从跑道晨光开始。用 **F12** 渲染，在结果窗口选择「图像 → 另存为」 |

### 看校园和室内

表格中的帧号可以直接输入时间轴的当前帧栏。相机切换用于检查静态构图。场景 01 延续室外模型，场景 31 将室内与校园合在一起。场景 30 和 33 的活动布置只出现在各自场景。

| 场景 | 建议帧号 | 可检查的细节 |
| --- | --- | --- |
| 01–22　校园 | 16 的 1、2、3，22 的整段时间轴 | 延续全景补建、钟楼、玻璃电梯、楼梯间塔冠与国际部，可绕塔观察接缝 |
| 23　校园题字 | 1 到 261，每隔 10 帧 | 27 个机位，62 个铭牌、字形、徽记及底板等网格对象。字形已转网格 |
| 24　仲云楼教室 | 1、21 | 同规格教室只建一个样间，48 套桌椅为试排 |
| 25　仲云楼南廊 | 1、11、21 | 二层花廊、从前门看进教室、首层木格顶 |
| 26　鹤琴书院 | 1、21、51、101 | 门厅、报告厅、音乐实践室和讲座机位。后两间厅室的归属与位置待核实 |
| 27　学生食堂 | 1、11、21、91 | 窗边桌椅、明档、托盘和绿植隔板。未建后厨 |
| 28、30　君复体育馆 | 28 的 1、11、21，30 的 1 | 篮架、看台、场边及比赛布置 |
| 29、33　箴华音乐厅 | 29 的 1、21、61、91，33 的 1 | 扇形座席、侧过道、舞台和活动横幅 |
| 31　室内外合模 | 1 到 161，每隔 10 帧 | 全校、室内视角与楼外衔接。151 和 161 为旧泳馆 |
| 32　分区剖视 | 1、11、21、31、41、51 | 教室与南廊、书院、食堂、体育馆、音乐厅及旧泳馆 |
| 34　原游泳馆 | 1、11、21、31 | 仅供查看历史形态 |

[杭州网的报道](https://hznews.hangzhou.com.cn/kejiao/content/2024-04/17/content_8716607_0.htm)提到滨江校区的羽毛球馆。v1.2.0 原包的场景 31、32、34 仍显示改造前的泳池，十景工程仅保留外墙、屋面与屋架。查看现况请按[新版说明](#查看改造后的羽毛球馆)生成副本。

### 看十景

[打开机位图](renders/camera-map.jpg)查看相机位置、朝向和焦距。下图为试渲染拼图，时间段和灯光为构图设计。机位工程的输出设置为 Cycles、4096 × 2304、16 位 PNG。切换场景可单独调整相机，修改共享的建筑或材质会同时影响其他机位。

![跑道、南门、广场、南廊、教室、食堂、淳佑桥、体育馆、教学楼和音乐厅](renders/ten-views.jpg)

### 模型依据和精度

外观依据航拍与较新的校园视频拟合。[早期校园全景](https://720yun.com/t/dfvksyqms2y)用于补齐兼容的缺失视角，冲突处采用较新的实景。南门题字参考 [Huandy618 拍摄的校门照片](https://commons.wikimedia.org/wiki/File:Hangzhou_No._2_High_School_03.jpg)和航拍细节。室内参考包括都市快报的[校园问答](https://www.dskb.cn/articles/2026-04-22/yKsKyEGrtmP)与[食堂照片](https://www.dskb.cn/articles/2025-05-08/c9kvfX26p6y)。选中相关场景或构件，可查看「复原说明」「线索」「取舍」等自定义属性。

部分房间的位置、受遮挡的立面、家具排布、体育馆看台侧和音乐厅座席采用估计。点云空白处表示缺少可以配准的观测。模型未作现场测绘，尺寸、颜色和机位用于视觉复原。

地理数据 © [OpenStreetMap 贡献者](https://www.openstreetmap.org/copyright)。[校园周边](reference/osm-local.json)与[街区数据](reference/osm-district.json)依 [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/) 提供。贴图来自 [Poly Haven](https://polyhaven.com/license)，采用 CC0，[作者与来源](textures/credits.json)随包提供。航拍显示转换依据 DJI Mavic 3 D-Log 色表。其他素材的权利归各自权利人。

### 离线校验

[整校记录](validation/Binjiang-Campus.json)列出 1,416 个网格、5,299,556 个原始多边形、13 组点云、723 个材质和 262 个相机数据块。多边形按独立网格统计，未重复计入实例，也未展开修改器。[室内组件记录](validation/Interior-Rooms.json)与[十景记录](validation/Campus-Ten-Views.json)分别列出另两个工程的数据。

公开副本保留了相机、模型、材质和色彩设置，已移除实拍背景、航拍和录屏参考帧。包内没有原始影片、单独色表和 4K 成图。[导出脚本](source/public_export.py)用于从含实拍背景的编辑母版生成新副本。打开或渲染下载的模型无需运行它。

在解压后的模型目录运行 `python3 source/verify.py`，可验证清单和每个文件的 SHA-256。若还需核对网格和机位，可用 Blender 5.3.1 运行下面一行。按需将文件名换为同一目录中的其他工程。检查过程中不会保存模型。

```sh
blender -b --factory-startup --disable-autoexec Binjiang-Campus.blend --python-exit-code 1 -P source/inspect_model.py
```
