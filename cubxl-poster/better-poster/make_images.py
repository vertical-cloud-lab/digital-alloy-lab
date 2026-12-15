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
- The four step tiles of the top-right panel (11 Dec 2026, Sterling's request for real pictures):
  the lab's pycalphad phase fractions for C95800 NAB, redrawn without text; the lab's atomizer
  melting a charge; a laser cladding (blown-powder DED) head at work (Firstcomer, CC BY-SA 4.0);
  Cu-Ni 90/10 coupons in a tank of natural seawater (Sarfraz et al. 2024, Fig. 2c, CC BY 4.0).
- The DED close-up in the top-left zoom circle: a coaxial powder nozzle depositing metal
  (Lucie Prokesova / Lasertherm, CC BY-SA 4.0).
- The simulated LPR plot of the bottom-right panel: two made-up alloys, labeled as simulated.
SOURCES.md has the links; fetch_sources() downloads the third-party pictures into images/src/.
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


# Third-party and lab pictures for the step tiles and the DED zoom, kept out of git in images/src/.
# name -> (where it comes from, how to get it)
SOURCES = {
    "firstcomer-laser-cladding.jpg": "https://upload.wikimedia.org/wikipedia/commons/3/35/"
        "%D0%9B%D0%B0%D0%B7%D0%B5%D1%80%D0%BD%D0%B0%D1%8F_%D0%BD%D0%B0%D0%BF%D0%BB%D0%B0%D0%B2%D0%BA%D0%B0_"
        "%D0%B7%D0%B0%D0%BF%D0%BE%D1%80%D0%BD%D0%BE%D0%B9_%D0%B0%D1%80%D0%BC%D0%B0%D1%82%D1%83%D1%80%D1%8B.jpg",
    "prokesova-laser-cladding.png": "https://upload.wikimedia.org/wikipedia/commons/2/2b/"
        "Uk%C3%A1zka_laserov%C3%A9ho_nava%C5%99ov%C3%A1n%C3%AD_v_praxi.png",
    "sarfraz2024-fig2.png": "https://mdpi-res.com/materials/materials-17-03940/article_deploy/html/images/"
        "materials-17-03940-g002.png",
    # the lab's own, from the ONR YIP branch (claude/onr-yip-fy27 @ d1ca727)
    "al-melting-rods.png": "git:d1ca727f:figures/al-melting-rods.png",
    "nab_phase_fractions.csv": "git:d1ca727f:near-term-submissions/onr-yip/pycalphad-cu/nab_phase_fractions.csv",
}


def fetch_sources() -> None:
    import urllib.request

    SRC.mkdir(parents=True, exist_ok=True)
    for name, where in SOURCES.items():
        out = SRC / name
        if out.exists():
            continue
        if where.startswith("git:"):
            _, commit, path = where.split(":", 2)
            out.write_bytes(subprocess.run(["git", "show", f"{commit}:{path}"], check=True,
                                           capture_output=True, cwd=HERE).stdout)
        else:
            req = urllib.request.Request(where, headers={"User-Agent": "cubxl-poster/1.0 (research poster)"})
            out.write_bytes(urllib.request.urlopen(req, timeout=60).read())
        print(f"  fetched {name}")


def poster_fonts():
    """Register PosterSans (Lato) with matplotlib, so the plots use the poster's font."""
    import tempfile

    from fontTools.ttLib import TTFont
    from matplotlib import font_manager

    tmp = Path(tempfile.mkdtemp())
    for weight in ("Regular", "Bold", "Black", "Italic"):
        f = TTFont(HERE / "fonts" / f"PosterSans-{weight}.woff2")
        f.flavor = None
        f.save(tmp / f"PosterSans-{weight}.ttf")
        font_manager.fontManager.addfont(str(tmp / f"PosterSans-{weight}.ttf"))


STEP_ASPECT = 6.125 / 3.2   # the step tiles in poster.html (2 x 2 in the top-right card)


def predict_tile() -> Image.Image:
    """The lab's pycalphad equilibrium phase fractions for C95800 NAB, 1150 to 600 C, as stacked
    areas with no text: what a quick calculation hands over (the numbers can't be read at tile
    size, so none are drawn; SOURCES.md links the data)."""
    import csv

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import numpy as np

    rows = list(csv.reader(open(SRC / "nab_phase_fractions.csv")))
    head, data = rows[0], np.array([[float(x) for x in r] for r in rows[1:]])
    order = np.argsort(data[:, 0])
    t, f = data[order, 0], data[order, 1:]
    colors = {"liquid": "#c9d3dc", "alpha (fcc)": "#1d5f9e", "beta (Cu-rich bcc)": "#b4581f",
              "kappa Fe-rich bcc": "#2e8b57", "kappa NiAl (B2)": "#a0469c"}
    names = head[1:]
    fig, ax = plt.subplots(figsize=(6.125, 3.2), dpi=250)
    ax.stackplot(t, f.T, colors=[colors.get(n, "#888") for n in names], edgecolor="white", linewidth=1.2)
    ax.set_xlim(t.min(), t.max())
    ax.set_ylim(0, 1.0)
    ax.axis("off")
    fig.subplots_adjust(left=0, right=1, top=1, bottom=0)
    buf = io.BytesIO()
    fig.savefig(buf, format="png", facecolor="white")
    plt.close(fig)
    return Image.open(io.BytesIO(buf.getvalue()))


def step_tiles() -> None:
    """The four pictures of the top-right card, cropped to the tiles' aspect."""
    save_jpg(predict_tile(), IMAGES / "step-1-predict.jpg", 1400)
    rods = Image.open(SRC / "al-melting-rods.png")              # 1334 x 1125, the glowing crucible
    save_jpg(fit(rods, (60 / 1334, 330 / 1125, 1230 / 1334, 1.0), STEP_ASPECT), IMAGES / "step-2-powder.jpg", 1200)
    ded = Image.open(SRC / "firstcomer-laser-cladding.jpg")     # 800 x 533; the nozzle, the sparks, the part
    save_jpg(fit(ded, (40 / 800, 30 / 533, 760 / 800, 406 / 533), STEP_ASPECT), IMAGES / "step-3-print.jpg", 800)   # above the watermark
    soak = Image.open(SRC / "sarfraz2024-fig2.png")             # 2969 x 1219; panel (c) is x 1982-2957
    save_jpg(fit(soak, (1982 / 2969, 110 / 1219, 2957 / 2969, 1.0), STEP_ASPECT), IMAGES / "step-4-soak.jpg", 1000)   # the green coupon


def ded_zoom() -> None:
    """A square around the nozzle tip and the melt pool; the poster rounds it into the zoom circle."""
    im = Image.open(SRC / "prokesova-laser-cladding.png").convert("RGB")   # 1280 x 720, photo in x 100-1180
    cx, cy, half = 640, 420, 300
    save_jpg(im.crop((cx - half, cy - half, cx + half, cy + half)), IMAGES / "ded-zoom.jpg", 600)


def lpr_sim_plot() -> None:
    """Simulated LPR sweeps for two made-up copper alloys on one 4 mm spot: the one that corrodes
    ten times faster passes ten times the current for the same nudge. Stern-Geary with B = 26 mV;
    corrosion rate from Faraday's law for copper (0.0116 mm a year per uA/cm2)."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import numpy as np

    poster_fonts()
    area = np.pi * 0.2 ** 2                  # cm2, a 4 mm spot
    b = 26.0                                  # mV, Stern-Geary constant
    rng = np.random.default_rng(306)
    v = np.linspace(-10, 10, 9)               # mV, nine points like the real C1 sweep
    alloys = [  # name, corrosion current density uA/cm2, color, marker
        ("fast", 15.0, "#b4581f", "s"),
        ("slow", 1.5, "#1d5f9e", "o"),
    ]
    plt.rcParams.update({"font.family": "PosterSans", "font.size": 40, "axes.linewidth": 3,
                         "xtick.major.width": 3, "ytick.major.width": 3, "xtick.major.size": 12,
                         "ytick.major.size": 12, "svg.fonttype": "none"})
    ink, grey = "#1a1a1a", "#5f5f5f"
    # 8.2 x 6.5 in in the 48 x 36 in layout; type at 40 pt there (22 pt on the HIYER page)
    fig, ax = plt.subplots(figsize=(8.2, 6.5), dpi=300)
    for name, icorr, color, marker in alloys:
        rp = b / (icorr * area)               # mV / uA = kOhm, for this spot
        i = v / rp                            # uA
        noise = rng.normal(0, 0.012, v.size)
        rate = icorr * 0.0116
        print(f"  simulated {name}: i_corr {icorr} uA/cm2, Rp {rp:.0f} kOhm on the spot, {rate:.3f} mm a year")
        ax.plot([-10.6, 10.6], [-10.6 / rp, 10.6 / rp], color=color, lw=5, zorder=1, solid_capstyle="round")
        ax.plot(v, i + noise, marker, ms=17, mfc="white", mec=color, mew=4, zorder=2)
    ax.axhline(0, color="#9a9a9a", lw=2, zorder=0)
    ax.axvline(0, color="#9a9a9a", lw=2, zorder=0)
    ax.set_xlim(-11.2, 11.2)
    ax.set_ylim(-0.92, 1.12)
    ax.set_xticks([-10, 0, 10])
    ax.set_xticklabels(["−10", "0", "+10"])
    ax.set_yticks([-0.5, 0, 0.5])
    ax.set_yticklabels(["−0.5", "0", "0.5"])
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.set_xlabel("Voltage nudge (mV)", color=ink, labelpad=6)
    ax.text(-11.0, 1.12, "Current (µA)", ha="left", va="top", color=ink)
    ax.text(11.2, 1.12, "Simulated", ha="right", va="top", color=grey, style="italic")
    # direct labels: the line's marker, then the text in ink (the color stays on the marks);
    # a white box hides the axis line behind the words
    box = dict(boxstyle="square,pad=0.08", fc="white", ec="none")
    ax.plot([-10.2], [0.74], "s", ms=17, mfc="white", mec="#b4581f", mew=4, zorder=3)
    ax.text(-9.3, 0.74, "Corrodes fast", ha="left", va="center", color=ink, weight="bold", bbox=box, zorder=3)
    ax.text(-9.3, 0.52, "≈ 0.2 mm a year", ha="left", va="center", color=ink, bbox=box, zorder=3)
    ax.plot([-3.5], [-0.5], "o", ms=17, mfc="white", mec="#1d5f9e", mew=4, zorder=3)
    ax.text(-2.6, -0.5, "Resists seawater", ha="left", va="center", color=ink, weight="bold", bbox=box, zorder=3)
    ax.text(-2.6, -0.72, "≈ 0.02 mm a year", ha="left", va="center", color=ink, bbox=box, zorder=3)
    fig.subplots_adjust(left=0.175, right=0.975, top=0.985, bottom=0.245)
    out = FIGURES / "lpr-simulated.png"
    fig.savefig(out, transparent=True)
    plt.close(fig)
    print(f"  {out.relative_to(HERE)}")


def main() -> None:
    import sys

    FIGURES.mkdir(exist_ok=True)
    only_new = "--steps" in sys.argv      # just the 11 Dec pictures (the older sources may be absent)
    if not only_new:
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
    fetch_sources()
    step_tiles()
    ded_zoom()
    lpr_sim_plot()


if __name__ == "__main__":
    main()
