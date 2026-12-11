#!/usr/bin/env python3
"""Make the poster's pictures from their sources (SOURCES.md says where each one comes from).

    python make_images.py        # writes images/*.jpg and figures/lpr-10k.png

- The four CubXL frames are crops of the text-free 2560 x 1440 keyframes of the copper-spot
  animation (alloy-corrosion/copper/keyframes/frames/ on the corrosion build branch, commit
  77e5022). They are read with `git show`, so the 2.3 MB of PNGs don't have to be copied here.
- The E-stop picture is Jarrett's 11 Sep 2026 photo of the CubXL (byu-vcl#200), and the cap
  picture is the thumbnail of the lab's "Final Cap Pouring" video (youtube.com/watch?v=OxRVhRIHlFQ).
  Both are read from images/src/, which is kept out of git (see .gitignore).
- The LPR plot is the real C1 check of the borrowed EZstat-Pro on a 10 kOhm resistor, 26 Oct 2026
  (byu-vcl potentiostat/ezstat-pro/results/20261026_c1-10k/, copied to data/).
"""
from __future__ import annotations

import io
import subprocess
from pathlib import Path

from PIL import Image, ImageOps

HERE = Path(__file__).resolve().parent
IMAGES = HERE / "images"
SRC = IMAGES / "src"
FIGURES = HERE / "figures"
FRAMES_COMMIT = "77e5022"   # claude/corrosion-build-20261116, 10 Dec 2026
FRAMES_DIR = "alloy-corrosion/copper/keyframes/frames"

# name -> (frame, crop box as fractions of the 2560 x 1440 frame: left, top, right, bottom)
FRAMES = {
    "spot-1-fill": ("02-seawater-fill.png", (0.20, 0.03, 0.73, 0.62)),
    "spot-2-cap": ("03-electrode-cap.png", (0.27, 0.00, 0.98, 0.83)),
    "spot-3-sample": ("06-icp-sample.png", (0.13, 0.15, 0.75, 0.86)),
    "spot-4-photo": ("07-spot-imaged.png", (0.30, 0.02, 0.92, 0.73)),
}
TILE_ASPECT = 1.5   # width / height of the tiles in poster.html


def frame(name: str) -> Image.Image:
    local = SRC / name
    if local.exists():
        return Image.open(local)
    data = subprocess.run(["git", "show", f"{FRAMES_COMMIT}:{FRAMES_DIR}/{name}"], check=True,
                          capture_output=True, cwd=HERE).stdout
    return Image.open(io.BytesIO(data))


def fit(im: Image.Image, box, aspect: float) -> Image.Image:
    """Crop to the box, then trim the box's long side so the crop has the tile's aspect."""
    w, h = im.size
    l, t, r, b = box[0] * w, box[1] * h, box[2] * w, box[3] * h
    cw, ch = r - l, b - t
    if cw / ch > aspect:                     # too wide: trim both sides
        nw = ch * aspect
        l += (cw - nw) / 2
        r = l + nw
    else:                                    # too tall: trim the bottom
        b = t + cw / aspect
    return im.crop((round(l), round(t), round(r), round(b)))


def save_jpg(im: Image.Image, path: Path, width: int) -> None:
    im = im.convert("RGB")
    im = im.resize((width, round(width * im.height / im.width)), Image.LANCZOS)
    im.save(path, quality=88, optimize=True, progressive=True)
    print(f"  {path.relative_to(HERE)}: {im.width} x {im.height}")


def lpr_plot() -> None:
    """The C1 LPR sweep on the 10 kOhm resistor: nine points and the fitted line, poster-sized."""
    import csv
    import tempfile

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import numpy as np
    from fontTools.ttLib import TTFont
    from matplotlib import font_manager

    tmp = Path(tempfile.mkdtemp())
    for weight in ("Regular", "Bold"):
        f = TTFont(HERE / "fonts" / f"PosterSans-{weight}.woff2")
        f.flavor = None
        f.save(tmp / f"PosterSans-{weight}.ttf")
        font_manager.fontManager.addfont(str(tmp / f"PosterSans-{weight}.ttf"))
    rows = list(csv.reader(open(HERE / "data" / "20261026-C1-lpr.csv")))[1:]
    v = np.array([float(r[3]) for r in rows]) * 1e3      # mV
    i = np.array([float(r[4]) for r in rows]) * 1e6      # uA
    slope, icpt = np.polyfit(v, i, 1)                    # uA per mV
    r_kohm = 1 / slope                                   # mV / uA = kOhm
    print(f"  C1 LPR fit: {r_kohm:.3f} kOhm over {len(v)} points")

    # 4.4 x 3.0 in in the poster's 48 x 36 in layout; type at 40 pt there (22 pt on the HIYER page)
    plt.rcParams.update({"font.family": "PosterSans", "font.size": 40, "axes.linewidth": 3,
                         "xtick.major.width": 3, "ytick.major.width": 3, "xtick.major.size": 12,
                         "ytick.major.size": 12, "svg.fonttype": "none"})
    fig, ax = plt.subplots(figsize=(4.4, 3.0), dpi=300)
    xs = np.linspace(-10, 10, 2)
    ax.plot(xs, slope * xs + icpt, color="#b4581f", lw=5, zorder=1)
    ax.plot(v, i, "o", ms=13, mfc="#ffffff", mec="#111111", mew=3.5, zorder=2)
    ax.set_xticks([-10, 0, 10])
    ax.set_yticks([-1, 0, 1])
    ax.set_xlim(-11.5, 11.5)
    ax.set_ylim(-1.35, 1.35)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.text(-11, 1.3, "µA", ha="left", va="top")
    ax.text(11.5, -1.0, "mV", ha="right", va="bottom")
    fig.subplots_adjust(left=0.27, right=0.97, top=0.97, bottom=0.25)
    out = FIGURES / "lpr-10k.png"
    fig.savefig(out, transparent=True)
    plt.close(fig)
    print(f"  {out.relative_to(HERE)}")


def main() -> None:
    FIGURES.mkdir(exist_ok=True)
    for name, (src, box) in FRAMES.items():
        save_jpg(fit(frame(src), box, TILE_ASPECT), IMAGES / f"{name}.jpg", 1500)
    # Jarrett's photo: the CubXL with its E-stop box in front (641 x 481, so it stays small)
    estop = ImageOps.exif_transpose(Image.open(SRC / "jarrett-cubxl-2026-09-11.png"))
    save_jpg(fit(estop, (0.0, 0.08, 1.0, 1.0), 4.4 / 3.0), IMAGES / "jarrett-estop.jpg", 641)
    # the video's thumbnail: Jarrett pouring the silicone (PDMS) for the vial caps' seals
    cap = Image.open(SRC / "yt-OxRVhRIHlFQ-final-cap-pouring.jpg")
    save_jpg(fit(cap, (0.22, 0.0, 0.92, 1.0), 4.4 / 3.0), IMAGES / "jarrett-cap-pour.jpg", 1000)
    for h in sorted((IMAGES / "heads").glob("*.jpg")):
        im = Image.open(h)
        if im.width > 460:
            save_jpg(im, h, 460)
    lpr_plot()


if __name__ == "__main__":
    main()
