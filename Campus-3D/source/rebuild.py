"""Rebuild into a new directory from the delivered survey, without the original movies."""
import argparse
from contextlib import nullcontext
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

BASE = Path(__file__).resolve().parent.parent
BLEND = "杭州二中·滨江校区.blend"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True, help="A new or empty output folder")
    parser.add_argument("--blender", default=os.environ.get("BLENDER") or shutil.which("blender") or
                        "/Applications/Blender.app/Contents/MacOS/Blender")
    parser.add_argument("--threads", type=int, default=6)
    parser.add_argument("--portable", action="store_true", help="Build and read back GLB as well")
    parser.add_argument("--check-contact", action="store_true", help="Extra ray and scan checks")
    parser.add_argument("--keep-cache", action="store_true", help="Keep transient geometry for iteration")
    parser.add_argument("--render", nargs="+", help="Optional renders e.g. hero,1280,12 city,1280,12")
    args = parser.parse_args()
    dest = args.output.expanduser().resolve()
    blender = shutil.which(args.blender) or str(Path(args.blender).expanduser().resolve())
    if not Path(blender).is_file():
        parser.error("Use --blender to specify the Blender executable.")
    if args.threads < 1:
        parser.error("--threads must be positive")
    if dest.exists() and (not dest.is_dir() or any(dest.iterdir())):
        parser.error("Choose a new or empty output directory to keep existing work safe.")
    for folder in ["source", "reference", "textures", "viewer/frames"]:
        if dest.is_relative_to(BASE / folder):
            parser.error("Choose a location outside the input data folders.")
    dest.mkdir(parents=True, exist_ok=True)
    for folder in ["source", "reference", "textures", "viewer/frames"]:
        shutil.copytree(BASE / folder, dest / folder,
                        ignore=shutil.ignore_patterns("__pycache__", "node_modules", "*.pyc", "*.glb", ".DS_Store"))
    for folder in ["renders", "validation"]:
        (dest / folder).mkdir()
    for doc in ["README.md","资料说明.md"]:
        if (BASE / doc).is_file():
            shutil.copyfile(BASE / doc, dest / doc)
    pyenv = dict(os.environ, PYTHONDONTWRITEBYTECODE="1", PYTHONHASHSEED="0")
    blenv = {k: v for k, v in pyenv.items() if k not in ("PYTHONPATH", "PYTHONHOME", "VIRTUAL_ENV")}
    if blenv.get("HZ_FONT"):
        blenv["HZ_FONT"] = str(Path(blenv["HZ_FONT"]).expanduser().resolve())
    common = [blender, "-b", "--factory-startup", "--disable-autoexec", "-t", str(args.threads),
              "--python-exit-code", "1"]

    def run(command, env):
        print("▶", " ".join(str(w) for w in command), flush=True)
        subprocess.run(command, cwd=dest, check=True, env=env)

    ctx = nullcontext(dest / "_cache") if args.keep_cache else TemporaryDirectory(prefix="binjiang-model-")
    with ctx as cache:
        work = Path(cache)
        (work / "logs").mkdir(parents=True)
        run([sys.executable, "source/model.py", work], pyenv)
        actions = ["--check", "save"]
        if args.portable:
            run([sys.executable, "source/lowcanopy.py", work], pyenv)
            run([*common, "-P", "source/bake.py", "--", work], blenv)
            actions.extend(["portable", "district"])
        if args.check_contact:
            actions.append("diagnose")
        if args.render:
            actions.extend(["final", "render", *args.render])
        run([*common, "-P", "source/studio.py", "--", work, *actions], blenv)
        if args.check_contact:
            for name in ["alignment.json", "ground.json"]:
                shutil.copyfile(work / "logs" / name, dest / "validation" / name)
    run([*common, BLEND, "-P", "source/audit.py"], blenv)
    if args.portable:
        for fn, rays in [("滨江校区.glb", 32), ("reference/街区环境.glb", 16)]:
            target = dest / fn
            shaded = target.with_suffix(".shaded.glb")
            run([*common, "-P", "source/shade.py", "--", fn, shaded, str(rays)], blenv)
            shaded.replace(target)
        run([*common, "-P", "source/reimport.py"], blenv)
    audit = json.loads((dest / "validation/blender.json").read_text(encoding="utf-8"))
    print(f"Verified {len(audit['scenes'])} scenes in {dest / BLEND}")


if __name__ == "__main__":
    main()
