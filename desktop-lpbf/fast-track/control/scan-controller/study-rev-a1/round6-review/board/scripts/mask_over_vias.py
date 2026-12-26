"""Are the vias covered by solder mask in the zip's own mask Gerbers? (this review's own check)

    python3 -I mask_over_vias.py ZIP_DIR DUMP.json

Draws each mask Gerber over the whole board with gerbv (openings white) and samples it at every via.
"""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image

Image.MAX_IMAGE_PIXELS = None
zdir, dump = Path(sys.argv[1]), sys.argv[2]
d = json.load(open(dump))
nets = {int(k): v for k, v in d["nets"].items()}
DPI = 1000
W, H = 166.0, 100.0
for side, pat in (("top", "*-F_Mask.gts"), ("bottom", "*-B_Mask.gbs")):
    g = next(zdir.glob(pat))
    out = Path(tempfile.mkdtemp()) / "m.png"
    # the Gerber's y runs from -100 (bottom edge) to 0 (top edge)
    subprocess.run(["gerbv", "-x", "png", "-D", str(DPI), "-o", str(out), "--border=0", "-b", "#000000", "-f", "#ffffff",
                    f"--origin={0 / 25.4:.5f}x{-H / 25.4:.5f}", f"--window_inch={W / 25.4:.5f}x{H / 25.4:.5f}", str(g)], check=True, capture_output=True)
    im = Image.open(out).convert("L")
    sx, sy = im.width / W, im.height / H
    px = im.load()

    def open_at(x, y, r):
        """share of sample points within radius r of (x, y) that are mask opening"""
        n = hit = 0
        k = max(1, int(r * sx))
        for dx in range(-k, k + 1):
            for dy in range(-k, k + 1):
                if dx * dx + dy * dy <= k * k:
                    X, Y = int(x * sx) + dx, int(y * sy) + dy
                    if 0 <= X < im.width and 0 <= Y < im.height:
                        n += 1
                        hit += px[X, Y] > 128
        return hit / max(n, 1)
    # calibration: a mounting hole pad (6.4 mm, open both sides) must read open, a bare spot must read covered
    print(f"{side}: image {im.width} x {im.height}; calibration: mounting hole at (5, 5) open {open_at(5, 5, 1.0):.2f}, spot at (2, 50) open {open_at(2, 50, 0.3):.2f}")
    open_vias = []
    for v in d["vias"]:
        share = open_at(v["x"], v["y"], v["drill"] / 2)
        if share > 0.05:
            open_vias.append((v["x"], v["y"], nets[v["net"]], round(share, 2)))
    print(f"   vias whose hole lies in a mask opening on the {side}: {len(open_vias)} of {len(d['vias'])}: {open_vias}")
