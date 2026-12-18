"""KiCad 3D renders for the scan controller video (issue 551), made from the routed board and cropped by board
coordinates, so every layout scene shows exactly the block it talks about.

kicad-cli renders a copy of ../kicad/scan-controller.kicad_pcb in $SCV_SCRATCH/kc, with the isolated DC-DC modules'
3D model from kicad/lib/3d/ beside it so ${KIPRJMOD} resolves (a stand-in box of the module's data-sheet size is
written only if that file is missing). Three views, on a transparent background:
- top.png: the top side, orthographic, about 22 px/mm. renders.json records where the board's outline lands in
  pixels, so slides.py can show any window of the board (in KiCad mm) and draw boxes at the parts' own coordinates
  from board.py.
- bottom.png: the bottom side (its copper pours show the isolation gaps).
- hero.png: the perspective view for the title, trimmed to the board.

Renders are cached by the hash of the board file and the module model; delete $SCV_SCRATCH/kc to redo them (about 5 min each on 4 busy cores).

    /tmp/venv312/bin/python renders.py
"""
from __future__ import annotations

import hashlib
import json
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import look as L  # noqa: E402

KC = L.SC / "kicad"
PCB = KC / "scan-controller.kicad_pcb"
OUT = L.SCR / "kc"
MODEL = "SIP-4_B05xxS-1WR3.wrl"
# a stand-in for the B05xxS-1WR3 SIP-4 module (11.6 x 6.0 x 10.2 mm body, data sheet), in VRML's 0.1 in units,
# as the KiCad session that placed the board drew it
STAND_IN = """#VRML V2.0 utf8
Transform { translation 0 0 2.1969 children [ Shape { appearance Appearance { material Material { diffuseColor 0.08 0.08 0.09 specularColor 0.2 0.2 0.2 shininess 0.3 } } geometry Box { size 2.3622 4.5669 4.0000 } } ] }
Transform { translation 0 0 4.2008 children [ Shape { appearance Appearance { material Material { diffuseColor 0.85 0.85 0.85 specularColor 0.2 0.2 0.2 shininess 0.3 } } geometry Box { size 1.5748 2.3622 0.0079 } } ] }
"""
VIEWS = {
    "top": dict(side="top", w=3840, h=2400, zoom="1.55"),
    "bottom": dict(side="bottom", w=3840, h=2400, zoom="1.55"),
    "hero": dict(side="top", w=2880, h=1800, zoom="0.95", rotate="-40,0,-28", perspective=True),
}


def model_text() -> str:
    src = KC / "lib" / "3d" / MODEL
    return src.read_text() if src.exists() else STAND_IN


def project() -> Path:
    """A copy of the board with its module model beside it, so ${KIPRJMOD}/lib/3d resolves."""
    OUT.mkdir(parents=True, exist_ok=True)
    pcb = OUT / PCB.name
    shutil.copy2(PCB, pcb)
    pro = PCB.with_suffix(".kicad_pro")
    if pro.exists():
        shutil.copy2(pro, OUT / pro.name)
    m = OUT / "lib" / "3d" / MODEL
    m.parent.mkdir(parents=True, exist_ok=True)
    m.write_text(model_text())
    return pcb


def render(name: str, pcb: Path, digest: str) -> Path:
    o = VIEWS[name]
    png = OUT / f"{name}.png"
    stamp = OUT / f"{name}.sha"
    if png.exists() and stamp.exists() and stamp.read_text() == digest:
        return png
    args = ["kicad-cli", "pcb", "render", "--side", o["side"], "--quality", "high", "--background", "transparent",
            "-w", str(o["w"]), "-h", str(o["h"]), "--zoom", o["zoom"], "-o", str(png)]
    if "rotate" in o:
        args += ["--rotate", o["rotate"]]
    if o.get("perspective"):
        args.append("--perspective")
    subprocess.run(["nice", "-n", "10", *args, str(pcb)], check=True, capture_output=True, timeout=1800)
    stamp.write_text(digest)
    print("  rendered", name, flush=True)
    return png


def board_rect(png: Path) -> tuple[float, float, float, float]:
    """The board outline's pixel box in a top or bottom render: the rows and columns that are mostly opaque (parts that
    overhang the edge, the DB-25 and the USB plug, cover only a few rows or columns, so they don't count)."""
    a = np.asarray(Image.open(png))[:, :, 3] > 200
    cols = a.mean(axis=0)
    rows = a.mean(axis=1)
    xs = np.where(cols > 0.5 * cols.max())[0]
    ys = np.where(rows > 0.5 * rows.max())[0]
    return float(xs[0]), float(ys[0]), float(xs[-1] + 1), float(ys[-1] + 1)


def trim(png: Path, out: Path, margin: int = 24) -> Path:
    im = Image.open(png)
    a = np.asarray(im)[:, :, 3] > 8
    ys, xs = np.where(a)
    box = (max(0, xs.min() - margin), max(0, ys.min() - margin), min(im.width, xs.max() + margin),
           min(im.height, ys.max() + margin))
    im.crop(box).save(out)
    return out


def main():
    digest = hashlib.sha1(PCB.read_bytes() + model_text().encode()).hexdigest()[:12]
    pcb = project()
    for name in VIEWS:
        render(name, pcb, digest)
    meta = {}
    for name in ("top", "bottom"):
        x0, y0, x1, y1 = board_rect(OUT / f"{name}.png")
        meta[name] = dict(png=str(OUT / f"{name}.png"), px=[x0, y0, x1, y1], board_sha=digest)
        print(f"  {name}: board at px {x0:.0f}-{x1:.0f} x {y0:.0f}-{y1:.0f}, "
              f"{(x1 - x0) / 166:.2f} x {(y1 - y0) / 100:.2f} px/mm", flush=True)
    trim(OUT / "hero.png", OUT / "hero_trim.png")
    (OUT / "renders.json").write_text(json.dumps(meta, indent=1))


if __name__ == "__main__":
    main()
