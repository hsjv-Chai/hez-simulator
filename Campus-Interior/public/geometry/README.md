# 杭州二中滨江校区 · 室外轮廓和室内接缝

版本 `BJ-GEO-1.2.0-r5`。这组 Blender 脚本从 [v1.2.0 原件](https://github.com/hsjv-Chai/hez-simulator/releases/download/v1.2.0/Campus-Interior.zip) 构建两份可编辑的本地副本。沿用原工程的米制坐标和室内分区，按近期实景和几何检查结果调整局部。无需网络素材，不运行工程内嵌脚本，不生成渲染图。

## 生成和复验

使用 Blender **5.3.1**。解压整校包，进入其中的 `Campus-Interior` 目录，把本目录 `geometry` 与原件 `Binjiang-Campus.blend`、`Interior-Rooms.blend` 放在同一级。在该工作目录运行以下命令。若 Blender 未加入 PATH，可将命令名换成可执行文件的实际路径。每一行都是独立命令。

```sh
blender --background --factory-startup --disable-autoexec --offline-mode --threads 2 --python-exit-code 1 --python geometry/build.py -- Binjiang-Campus.blend campus.blend
blender --background --factory-startup --disable-autoexec --offline-mode --threads 2 --python-exit-code 1 --python geometry/verify.py -- Binjiang-Campus.blend campus.blend
blender --background --factory-startup --disable-autoexec --offline-mode --threads 2 --python-exit-code 1 --python geometry/build.py -- Interior-Rooms.blend rooms.blend
blender --background --factory-startup --disable-autoexec --offline-mode --threads 2 --python-exit-code 1 --python geometry/verify.py -- Interior-Rooms.blend rooms.blend
```

只做室内时执行后两行。各副本旁会写出同名的 `.geometry.json`，里面有输入输出校验值、场景、构件名和关键尺寸。复验程序会读取它，打开成品测试并输出 `VERIFIED`。重复构建请另取新文件名。请在副本上另存编辑稿，手工保存会改变文件校验值。单独打开模型不需要附加组件。

| 输入文件 | SHA-256 |
|---|---|
| Campus-Interior.zip | `5b61d5a8095e75619146ddd4aa96a7f5c241b94d907ee89b63a6ffdd92424add` |
| Binjiang-Campus.blend | `a7974abab171c3f9790fe474a519457fd141276f5bb7f507c707c082de58a909` |
| Interior-Rooms.blend | `71a5b54a61e6f411fb618be6cbf199f644b9c6f77719a0e911f29a30a4a7a677` |

`build.py` 按两份未修改的 blend 原件校验输入，拒绝复写现有输出。工程中有 Blender 生成的内部标识，重新生成副本时请用同次输出的记录复验。可跨文件比对 `classroom_sha256`，它覆盖样板间核心构件的名称、世界变换、网格和材质槽。

## 在 Blender 里查看

整校版有 40 个场景，室内版有 12 个。用场景选择器切换分区。时间轴跳到表中帧号后，按小键盘 0 进入活动相机。浏览和编辑用实体模式即可。

| 场景 | 主要内容 |
|---|---|
| 01 和 31 | 独立沙盘和整校合模。整校打开在 31。136 帧看音乐厅台口，151 看原泳馆外侧，156 进入运动场地，171 和 181 看仲云楼教室 |
| 24 和 25 | 仲云楼二层样板间、两层南廊。室内版打开在 24 的 41 帧。41 看后墙，51 看讲台，61 看门窗。24 的 71 和 81、31 的 191 和 201 分别看末跨与窗角 |
| 26 和 27 | 鹤琴书院、学生食堂。整校版同步书院窗外构件，室内版不附校园环境 |
| 28 至 30 和 33 | 君复体育馆球场、箴华音乐厅和两处活动方案。29 的 101 帧看舞台，31 中体育馆另作门槛接地 |
| 32 和 34 | 六处剖面与历史泳池。32 的泳池部分仍为旧状 |
| 35 | 西区前庭大阶备选，限整校。保留 01 和 31 中的前庭方案 |
| 36 | 可回看历史泳池的合模，限整校。其余区域与当前版本共用部分构件 |
| 37 | 仲云楼原教室陈设对照。整校、室内均保留 |
| 38 | 音乐厅上部的航拍拟合备选，限整校。只比较屋盖和高窗，不带座席与低处墙脚 |
| 39 | 仲云楼南 209 独立实景核对。1、11、21、31 帧分别看后墙、讲台、帘和教具。两份工程均有 |
| 40 | 「含英咀华」题石、木屋展墙的局部样件，仅整校版。1 和 11 帧切换。二者没有相邻关系 |

## 目前能走到哪里

场景 31 接入仲云楼教室和南廊、书院、食堂、体育馆主场及音乐厅，另补原泳馆现况。活动变体、剖视图和备用机位不重复计入房间。各处分区的连通程度不同。

- 仲云楼首层和二层南廊各自连续，二层原教室前后门都有开口。24 和 25 共用这些构件。首层从东端雨篷下的两段并排短阶进入。楼梯和上下层衔接待补，二层相邻四间只做了立面。
- 原样板间继续留在 31。39 独立保留南 209 的另一种陈设，局部坐标只供对照。等门牌、相邻开间和楼梯转角可以连续对位，再考虑接入 31。
- 书院门厅和另两处厅室的细节程度不同，后两处仍需核对房间归属。食堂侧重用餐区与取餐台。图书馆、公寓及其他教学楼尚无完整的逐层内景。
- 以上结论针对可编辑的 Blender 工程。网页漫游和投稿页选点模型各自使用导出资产，另行更新。

## 赤子钟与图书馆低翼

- 在场景 01 选「15　广场上 · 赤子之钟」相机，或在 31 搜索 `J5·赤钟·` 和 `J5·达夫·低翼`。两处都与原件的现况场景共享，34、36、37 保留各自原有参照。室内组件没有这组外景。
- 对照校方[正面全景](http://www.hz2hs.cn/uploadotherall/hz2hs/categoryphoto/id122857177710506762166/38248055240394122.jpg)、[钟钮近照](http://www.hz2hs.cn/uploadotherall/hz2hs/categoryphoto/id122857177710506762166/39376774936045472.jpg)、[侧面](http://www.hz2hs.cn/uploadotherall/hz2hs/categoryphoto/id122857177710506762166/21693947340408835.jpg)与另外两侧的近期实景，修正[两根直柱、三级圆础、梁箍和吊挂](bell_survey.py)，另补四根链柱、分段花带、地章和钟腔。原柱距约 2.29 米，按两组正面比例暂取架高 3.28 米，钟口离台面约 1.11 米。铭题采用霞鹜文楷 TC 轮廓近似，见 [字形说明](bell_letters.py)。刻名、钟钮细雕与季节花色未逐一复刻。
- 图书馆圆角楼梯间旁低翼，东面由整排大窗改为一组小高窗，南面改为双扇，浅色檐带绕角。东窗位置按照片估算，凹入处的竖窗和被遮挡的低处暂留原状。

## 仲云楼末跨和两座东窗

- [涌泉广场](http://www.hz2hs.cn/uploadotherall/hz2hs/categoryphoto/id122857177710506762166/82960543893976082.jpg)右端可见带牌砖墙，石脚连续。[校园春色](http://www.hz2hs.cn/uploadotherall/hz2hs/categoryphoto/id122857177710506762166/21692903422953055.jpg)右侧可见波边雨篷。另用廊下正面实景核准两组四格窗、两侧门洞、中柱和并列台阶。新台阶按模型高差暂各六级。较新的带日期照片没有完整拍到墙脚，若再有改造请补一张侧向全景。
- 航拍视角可同时见到仲云、希文两楼的十字圆窗、三条绕角浅线与四条宽带。转角实景补充了石窗台、低栏与两格窄面。宽带约在层间，最高一带上方仍有完整的窗。凸窗暂按约 4.04 米宽、1.88 米深、正面四格，希文楼的细部参照仲云楼，不推定两楼入口相同。
- [东端校正](east_bays.py)只复原窗前一段平台。未确定楼梯首跑方向、转折与出廊处。场景 36 和 37 留有旧版对照。室内版补了局部背墙，未复制整座教学楼。
- 场景 31 两段并排石阶各查 90 个踏面和支承点，合计查 150 条开口射线。西阶抽查 3,645 个点至 2.10 米高度。保留西侧树干位置，调整低枝是为了模型通行。尺寸和结果只描述模型。

## 本轮实景校正

| 区域 | 依据与采用的结构 | 仍要核对 |
|---|---|---|
| 原游泳馆 | 依据现况照片中的地胶、白线、移动器材和拱下管线。31 内做可进入的场地，试排六片场线、五套黄柱网和远端一组蓝架高网 | 远端窗数、球网常态、分区和侧门。未见的近排西端球网留空 |
| 箴华音乐厅 | 两个观众席视点交叠，补主屏、两翼侧屏、三道弧形前帘、灯杆、浅木台口，钢琴、讲台和返听独立编辑 | 侧屏折向、翼口深度和活动陈设。屏面不含会议内容 |
| 仲云楼 | 39 依据教室正反向照片单独试排三组双列共 34 席、39 扇后柜、四台吊扇。首层西阶保留约 33.8 毫米底托，抬高模型中伸到踏面上方的低枝，东阶依实景重做 | 教室座位和柜列采用估计，短阶按模型内铺装高程接地 |
| 看台旁球场 | 两个棚下视角互证。补六片场地的分色、缓冲带、中圈和训练格。十二个篮板位置沿用，立架改法兰底座，两台练习架单独可移 | 固定与移动的分布、两端围网和北端走向 |
| 南门和校前区 | 正斜视共同约束校名石、侧板、两对弧顶门扇、门房和人行入口。广场上下两段各四级，补池沿细流与碑池种植 | 主石估宽 7.68 米。广场上段沿用原总高，每级约 222 毫米，需侧向全景或实测 |
| 碎心湖与庭院 | 东南端五个题名牌、墙窗、弧廊红幅。补分层水生植物、竹丛、折线木道和雕塑。结合校方反向照片，把《立人》的独立弧座放在两脚前方 | 木道折点、雕塑朝向、草地灯位和植物季相。题石和展墙等远景定位后再放回校园 |

[校方相册中的《立人》](http://www.hz2hs.cn/uploadotherall/hz2hs/categoryphoto/id122857177710506762166/82958122439398673.jpg)与[另一侧近景](http://www.hz2hs.cn/uploadotherall/hz2hs/categoryphoto/id122857177710506762166/39377057205729703.jpg)可对照斜石、五枚凸饰和弧座。竹院参考[《青春律动》](http://www.hz2hs.cn/uploadotherall/hz2hs/categoryphoto/id122857177710506762166/21693868381985579.jpg)。

## 改动和限制

- 西看台采用三段十级坐阶，保留偏置大屏。风雨球场采用十二跨膜顶和十三榀弧梁。北端近照、屋面航拍能支持轮廓。远端坐阶细节、后廊、棚下球架和收边有推定。复核过顶棚与墙头、灯槽、落水管、栏杆和后廊踏步的连接。篮板与支架之间补了 24 个连接座。
- 场景 01 和 31 共用 [球场侧南北小路](stand_walk.py)。在大纲中搜索 `球场侧南北通道`，可沿围网走到北端花池旁的洞口。撤去原来的封板，收进看台首层墙、台基和横通道近侧立杆，保留上层、围网、棚柱和三处横向开口。
- 原游泳馆的现况外壳与旧内景分离。南立面旧图中的标牌在多帧实景中无法确认，现况先留空。按新近场内照片补地坪与运动设备，历史设施仍独立。君复体育馆调整屋盖折坡及接地处，保持内部桁架。
- 校正书院跑道立面和屋面支承、学生公寓、达夫图书馆、桥和广场等局部。公寓沿用西一东二。低处遮挡、设备和绿植以相邻构件和现场照片估算。
- 音乐厅修正屋面坡向，保留前高、谷低、后部回升的折线。面园七组高窗和室内窗框一同抬高 1.35 米。29 和 33 的吊顶、帷幕、灯具及放射墙随屋面调整，保留舞台与座席。31 沿用便于对接内景的旧墙基线。38 按多视角拟合的上部轮廓另存，低处端墙被树木遮住，暂不替换墙基。
- 仲云楼样板间有 39 扇独立柜门、双轨推拉绿板及门窗和课桌细节。柜门绕 Z 轴旋转，限位 0° 到 90°。两块绿板沿 Y 轴滑动，粉笔避开行程。按三个后墙角度校正柜体进深和前后位置，柜式空调朝室内斜转约 34°。保留八排六列的示意布置。桌椅数量、吊扇位置和部分家具尺度待丈量。
- 原始 84 个门构件的 162 个拉手已补上下固定件。改作旧版对照的门保留其固定件。仅处理原工程中可以定位握杆和门扇的部分。
- 模型用于视觉复原。坐标和净空是模型计算值。未测绘部位应在有可靠实景后调整。

## 协作

交接与消息读取见 [HANDOFF.md](HANDOFF.md)。新增部分在 [hall_current.py](hall_current.py)、[stage_details.py](stage_details.py)、[south209.py](south209.py)、[south_steps.py](south_steps.py)、[gate_survey.py](gate_survey.py)、[covered_court.py](covered_court.py)、[lake_details.py](lake_details.py)、[lake_flora.py](lake_flora.py)、[statue_survey.py](statue_survey.py)、[courtyard_studies.py](courtyard_studies.py)、[garden_studies.py](garden_studies.py) 和 [location_studies.py](location_studies.py)。每个模块的 `verify` 检查保存重开后的构件、位置或场景链接。模型中的数值是可复查的几何参数。

入口在 [build.py](build.py) 和 [compose.py](compose.py)。室外更新顺序由 `OUTSIDE` 控制，合模切换在 [outdoor.py](outdoor.py)。音乐厅由 [auditorium.py](auditorium.py) 和 [hall_survey.py](hall_survey.py) 分别处理现况与备选。室内由 [southwalk.py](southwalk.py)、[canteen.py](canteen.py)、[classroom.py](classroom.py) 和 [sections.py](sections.py) 处理。共用数据块会影响多个场景，修改前请检查链接，避免把备选或历史构件带入现况。

[verify.py](verify.py) 检查保存后场景、相机、历史池隔离、球门落地与体育馆净空、看台接缝、篮板支架、门把手、音乐厅顶下净空与高窗透光、样板间与外墙碰撞、柜门及绿板限位。涉及教室或音乐厅的改动请分别构建两份，比较 `classroom_sha256` 和 `auditorium.mesh_sha256`。程序还把每扇柜门从 0° 转到 90°，每隔 1° 测试柜体、机身和相邻关闭的柜门。它同时检查静置的桌椅、移动书架、柜体、空调和地台是否相互穿插。提交时说明实景所见、推定范围和验证结果。无需提交照片、原视频或含个人信息的参考资料。

本目录 Python 源码采用 [GPL-3.0-or-later](LICENSE)。后墙八字浮雕的 [motto.json](motto.json) 来自 [Ma Shan Zheng](https://github.com/googlefonts/mashanzheng)，保留 [SIL OFL 1.1](OFL.txt) 及署名。[extract_motto.py](extract_motto.py) 是从已核验字体生成轮廓的可选工具，常规构建使用现有轮廓。[garden_letters.py](garden_letters.py) 只包含局部题字的几何轮廓，参考 Ma Shan Zheng（Copyright 2018 The Ma Shan Zheng Project Authors）与 [Noto Sans SC](https://github.com/google/fonts/tree/d50d12f162efc7bde4ce60f64b03949c56c9f317/ofl/notosanssc)（Copyright 2014-2021 Adobe, with Reserved Font Name 'Source'），均按 [SIL OFL 1.1](OFL.txt) 使用。原始校园工程、地图、纹理和其他材料沿用[上游说明](https://github.com/hsjv-Chai/hez-simulator/tree/v1.2.0/Campus-Interior/public)中的来源和权利范围。上述脚本许可只适用于本目录增量代码。

## 看台背侧通行复核

| 依据 | 能确定的部分 |
| --- | --- |
| 现场反馈 | 篮球场与看台间南北贯通，可供四五人并排。 |
| 北端两张地面照片、球场侧两张近照 | 洞口、花池、路面、围网及棚柱的相对关系。 |
| 两段航拍 | 屋盖与两端街道的位置。棚顶遮住的路段由相邻墙线推定。 |

以约 3.20 米作横向铺面宽度，北段平移约 1 米接原洞口。墙线、坡度、铺装和立杆落点均属估计。模型内南北跨度 103.48 米，包含接坡，不能作为实测数据。

`verify.py` 重新打开保存的模型后，用 [通道检查](passage_clearance.py) 将三角面逐段裁入随坡度和转弯变化的净空范围。场景 01、31 均检查 2.40 米高度、五条纵向采样线和三处横通道的接地。验收时每场景检查 4,583 个路面点。后续若有带尺度的通道横截面或南端平视照，可据此细调。
