# SPDX-License-Identifier: GPL-3.0-or-later
"""Verify geometry alignment, viewBox, byte budget and reference hashes."""
from hashlib import sha256
import json
from pathlib import Path
import re
import sys
from xml.etree import ElementTree as ET

root = Path(__file__).resolve().parent
source = json.loads((root / "selection.json").read_text(encoding="utf-8"))
hashes = {line.split()[1]: line.split()[0]
          for line in (root / "SHA256SUMS").read_text(encoding="utf-8").splitlines()}


def validate(filename, svg):
    element = ET.fromstring(svg)
    if element.get("viewBox") != "0 0 1100 500":
        raise ValueError(f"Unexpected viewBox in {filename}")
    for node in element.iter():
        if node.tag not in {f"{{http://www.w3.org/2000/svg}}{tag}" for tag in ("svg", "g", "path")}:
            raise ValueError(f"Unexpected element in {filename}")
    paths = [node.attrib["d"] for node in element.findall(".//{*}path")]
    pts = [(int(x), int(y)) for x, y in re.findall(r"(\d+) (\d+)", " ".join(paths))]
    width = (max(x for x, _ in pts) - min(x for x, _ in pts)) / 1100
    if not .82 <= width <= .90 or any(x > 1100 or y > 500 for x, y in pts):
        raise ValueError(f"Unexpected framing in {filename}")
    return paths


if __name__ == "__main__":
    directory = Path(sys.argv[1])
    mismatches = []
    for name in source:
        drawings = []
        size = 0
        for palette in ("light", "dark"):
            filename = f"{name}-{palette}.svg"
            data = (directory / filename).read_bytes()
            drawings.append(validate(filename, data))
            size += len(data)
            if sha256(data).hexdigest() != hashes[filename]:
                mismatches.append(filename)
        if size >= 150000 or drawings[0] != drawings[1]:
            raise ValueError(f"File size or projection mismatch at {name}")
        print(name, size, "bytes")
    if mismatches:
        raise SystemExit("Review changed SVGs: " + ", ".join(mismatches))
    print(f"Verified {2 * len(source)} matching SVGs.")
