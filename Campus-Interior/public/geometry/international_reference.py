# SPDX-License-Identifier: GPL-3.0-or-later
"""Read the international wing reference views without switching frames or saving."""
import bpy


def scene(number):
    matches = [s for s in bpy.data.scenes if s.name.startswith(number + " ")]
    if len(matches) != 1:
        raise ValueError(f"需要整校工程，未找到唯一的场景 {number}")
    return matches[0]


def camera_at(sc, frame):
    if frame is None:
        camera = sc.camera
    else:
        cameras = [m.camera for m in sc.timeline_markers if m.frame == frame and m.camera]
        camera = cameras[0] if len(cameras) == 1 else None
    if camera is None or camera.type != "CAMERA" or sc.objects.get(camera.name) != camera:
        raise ValueError(f"{sc.name} 无法定位机位 {frame}")
    return camera.name


def inspect():
    original, court, aerial, campus, alternative = map(scene, ("01", "15", "17", "31", "35"))
    for sc, frame in ((court, 1), (aerial, 5), (aerial, 6), (alternative, None)):
        print(sc.name, frame if frame is not None else "活动相机", camera_at(sc, frame))

    # These are existing objects in the r16.2 file, not measurements of the building.
    shared = (court, aerial)
    revised = "HZ2_国际部" in campus
    for name in (
        "长方形花台 · 白色石压顶", "深门洞 · 双扇门及侧亮", "薄雨篷与门侧标板",
        "深红色门廊 · 瓦楞和起翘收头", "国际部 · 七道拱梁与檩条", "国际部 · 中吊索和两侧张弦杆",
    ):
        obj = original.objects.get(name)
        if obj is None or obj.type != "MESH" or any(sc.objects.get(name) != obj for sc in shared):
            raise ValueError(f"01、15、17 的原件不一致，需复核 {name}")
        retained = not revised or name.startswith("国际部 · ")
        if campus.objects.get(name) != (obj if retained else None):
            raise ValueError(f"场景 31 引用不符，需复核 {name}")
        print("01 / 15 / 17 / 31 共用" if retained else "01 / 15 / 17 留作对照", name)
    if revised:
        for frame in (1501, 1541, 1581, 1601, 1631, 1681, 1701, 1741, 1751, 1761, 1771):
            print(campus.name, frame, camera_at(campus, frame))

    # Check the actual scene links, including the case where the reviewer has
    # switched 35 back to the original courtyard with west.set_enabled().
    kit = bpy.data.collections.get("J2·西区大阶 · 可选构件")
    if kit is None or not kit.objects:
        raise ValueError("未找到西区大阶备选构件")
    enabled = alternative["显示南阶备选"]
    for obj in kit.objects:
        if any(obj.name in sc.objects for sc in (original, *shared, campus)):
            raise ValueError(f"其他场景中出现大阶备选构件 {obj.name}")
        if (obj.name in alternative.objects) != enabled:
            raise ValueError(f"场景 35 中的备选状态与构件不符 {obj.name}")
    print("场景 35", "显示大阶备选" if enabled else "显示原前庭")


if __name__ == "__main__":
    inspect()
