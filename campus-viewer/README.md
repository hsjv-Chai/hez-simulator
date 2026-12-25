# 滨江校区离线查看器的构建与验证

直接浏览请打开项目根目录下的 `滨江校区·离线查看器/打开校园.html`。整包复制时保留同级的 `assets`。使用方法见 [使用说明](使用说明.txt)。浏览无需启动 Blender、Node 或本地服务器。

## 成品包含什么

- 10 个原工程机位的 8192 × 4096 等距柱状全景。浏览器按需加载当前机位，拖动时只改变观察方向。机位之间通过地标和缩略图跳转。
- 24 个三维视角，包括校园全貌。校园和街区数据解压后与 `Campus-3D` 中的两份 GLB 逐字节一致。拖动时只在内存里调整三角面绘制列表和分辨率。静止时可见的校园树木、绿篱和花丛换回原几何。36 组网格共对应 1,892 个实例，顶点位置保留单精度，法线和颜色量化为 8 位。网页使用自己的材质、阴影和水面反射。
- 原有 19 张展示渲染、25 张航拍机位渲染及 1 张正射总图。全部 PNG 和缩略图直接复制。全景、原图及浏览器实时灯光的表现会有差异。压缩包不含 Blender 工程或原始航拍帧。

## 日常构建

第一次构建时，先将[完整建模工程](https://github.com/hsjv-Chai/hez-simulator/releases/download/v1.0.0/Campus-3D.zip)解压到项目根目录，确保存在 `Campus-3D/滨江校区.glb` 和 `Campus-3D/viewer/catalog.js`。在项目根目录运行 `npm ci --prefix campus-viewer` 安装查看器的独立依赖。

全景和植被缓存存放在 `.test/campus-viewer/render`，首次构建需先按下方「缓存缺失时重新生成」准备。已有缓存时可直接在项目根目录执行以下命令。

```sh
node campus-viewer/build.mjs
python3 campus-viewer/pack.py
python3 campus-viewer/tests/verify.py --archive
python3 Campus-3D/source/verify.py
```

只更新页面代码时可用 `node campus-viewer/build.mjs --code-only`，之后重新打包。脚本只读取 `Campus-3D`。输出文件夹和 ZIP 均位于其外部。

## 离线测试

测试使用 Playwright Core 和本机的 Chromium、WebKit，浏览器临时上下文处于离线状态。可通过环境变量 `CHROMIUM` 和 `WEBKIT` 指定已有的测试浏览器。测试结果保存在 `.test/campus-viewer/qa`。

```sh
node campus-viewer/tests/suite.mjs
python3 campus-viewer/tests/portable.py
```

第一项依次检查全部机位、拖动与缩放、原图与沙盘之间的方向恢复、图层、目录、视口布局、禁用 WebGL 时的原图回退和拖动性能。性能测试只计入提交过 WebGL 绘制命令的动画帧，另测停稳后的空闲绘制次数。第二项将 ZIP 解压到路径含中文、空格和井号的独立临时目录，离线验收后自动清理。

## 缓存缺失时重新生成

以下操作供这台支持 Metal 的 Mac 重建缓存使用。完整的 Cycles 渲染耗时较长。两个 Blender 脚本仅接受指定位置的隔离副本，且均不会保存工程。复制前确认工作目录中的 `readonly.blend` 尚不存在。

```sh
(
  set -eu
  work=".test/campus-viewer"
  source_blend="Campus-3D/杭州二中·滨江校区.blend"
  duplicate="$work/work/readonly.blend"
  blender="/Applications/Blender.app/Contents/MacOS/Blender"
  mkdir -p "$work/work" "$work/render" "$work/check"
  test ! -e "$duplicate" && test ! -L "$duplicate" || exit 1
  cp -n "$source_blend" "$duplicate"
  chmod u-w "$duplicate"
  "$blender" -b --factory-startup --disable-autoexec -noaudio "$duplicate" --python-exit-code 1 --python campus-viewer/foliage.py
  "$blender" -b --factory-startup --disable-autoexec -noaudio "$duplicate" --python-exit-code 1 --python campus-viewer/panorama.py -- full garden stage bell lake onfield court entry drop hall class
)
```

渲染完成后执行日常构建与验证。查看器运行时只会读取成品文件夹内的资源。
