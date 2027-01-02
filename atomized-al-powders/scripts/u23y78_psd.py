#!/usr/bin/env python3
"""Size and shape of lot u23y78 (4047 powder in a 6063 cup, Oct 2), the one Al lot that feedstock-mechanisms/
left out, with the same pipeline (PR 226's sem_psd.py, via feedstock-mechanisms/scripts/).

Its only SEM fields are the two annotated 1100 x 783 px exports posted to issue 157 (Oct 28, 5.00 kV, 3.2 nA,
150x, HFW 2.76 mm in both data bars), copied on PR 288's branch. That is 2.51 um per pixel, so particles
below about 25 um (10 px) are not counted and shape statistics start at about 50 um (20 px). The burned-in
size labels are inpainted (--mask-annotations), and the data bar (bottom 55 px) is cropped off.

    python u23y78_psd.py   # writes ../data/psd/u23y78/
"""

from __future__ import annotations

import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
REPO = ROOT.parent
sys.path.insert(0, str(REPO / "feedstock-mechanisms" / "scripts"))
import sem_psd  # noqa: E402  (PR 226's pipeline, unchanged)

SRC_REF = "9ae2c3486b67460fde43d0ec637b87d66ae1f26e"  # PR 288 head
SRC_DIR = "preliminary-data/sem-eds-atomized-powders/al-lots-issue-157/u23y78"
FIELDS = {"sem-annotated-1.png": "11:11:38 AM", "sem-annotated-2.png": "11:14:20 AM"}
HFW_UM, NX, BAR_TOP = 2760.0, 1100, 728


def read_field(path: Path) -> dict:
    img = np.asarray(Image.open(path).convert("L"), dtype=np.float32)
    ny, nx = img.shape
    px = HFW_UM / NX
    return {"field": path.stem, "file": path.name, "img": img, "nx": nx, "ny": ny, "px_um": px,
            "hfw_um": nx * px, "stage_x_um": 0.0, "stage_y_um": 0.0, "stage_r": 0.0, "stage_t": 0.0,
            "scan_rotation": 0.0, "hv_kV": 5.0, "current_nA": 3.2, "detector": "ETD SE",
            "dwell_us": float("nan"), "acquired": f"10/28/2026 {FIELDS[path.stem.split('_', 1)[1] + '.png']}"}


def main() -> int:
    sem_psd.read_field = read_field
    out = ROOT / "data" / "psd" / "u23y78"
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        for name in FIELDS:
            blob = subprocess.run(["git", "-C", str(REPO), "show", f"{SRC_REF}:{SRC_DIR}/{name}"],
                                  check=True, capture_output=True).stdout
            im = Image.open(__import__("io").BytesIO(blob)).convert("L")
            im.crop((0, 0, NX, BAR_TOP)).save(td / f"u23y78_{Path(name).stem}.tif")
        sem_psd.main([str(td), str(out), "--include", "*.tif", "--no-dedupe", "--mask-annotations",
                      "--max-px-um", "2.6", "--min-hfw-um", "1000", "--n-boot", "1000"])
    for name in ("gallery_largest.png", "overlay_example.png", "fields.png", "gallery_flagged.png"):
        (out / "figures" / name).unlink(missing_ok=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
