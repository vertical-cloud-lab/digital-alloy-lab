"""Page-width version of the Xiaochun Li group background slide, for Figure 1 of the pitch A white paper.

Public copy for DAL (Dec 15, 2026): ``figs/`` holds captioned placeholders in place of the journal
panels, so this builds the placeholder version of the figure.

The slide itself (``figs/li-group-ultrasonic-dispersion-background.png``, from
``funding/aro-jacob-marx/jacob-marx-aro/feedstock-challenges/li-group-slide/``) is 1920 x 1080 with its explanations as on-slide text,
which comes out at about 6 pt when the slide is shrunk to the 7 inch text width of a white paper. This
script keeps the slide's panels (the same crops from the two papers) and its open question, drops the
on-slide paragraphs (the caption in the white paper carries the numbers), and sets the labels at 7 pt or
more.

Output: ``figs/li-group-figure.png`` (7.0 x 1.9 in at 300 dpi). Run with
``python make_li_figure.py``; needs matplotlib.
"""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.image as mpimg  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402

HERE = Path(__file__).parent
FIGS = HERE / "figs"
OUT = FIGS / "li-group-figure.png"

ORANGE = "#c4501f"
INK = "#1f2933"
MUTED = "#52606d"
LINE = "#c5ccd3"
NAVY = "#002e5d"  # BYU navy

W, H = 7.0, 1.9  # inches
IMG_H = 1.18  # image height, inches
IMG_Y = 0.24  # bottom of the images, inches
GAP = 0.12

# (file, panel label, heading, source line)
PANELS = [
    ("yang2007-fig1-setup.png", "a", "Probe in an Al melt", "Yang & Li 2007"),
    ("yang2007-fig2b-sem-2wt-sic.png", "b", "A356 + 2 wt% 30 nm SiC", "Yang & Li 2007"),
    ("chen2015-fig1b-sem-14vol-sic.png", "c", "Mg–Zn + 14 vol% SiC (400 nm bar)", "Chen et al. 2015"),
    ("chen2015-fig1c-potential.png", "d", "Pair potential in the melt", "Chen et al. 2015"),
]


def main():
    plt.rcParams.update({"font.family": "Liberation Sans"})
    fig = plt.figure(figsize=(W, H), dpi=300)
    imgs = [mpimg.imread(FIGS / name) for name, *_ in PANELS]
    widths = [IMG_H * im.shape[1] / im.shape[0] for im in imgs]
    scale = min(1.0, (W - GAP * (len(imgs) + 1)) / sum(widths))
    widths = [w * scale for w in widths]
    h = IMG_H * scale
    x = (W - sum(widths) - GAP * (len(imgs) - 1)) / 2
    for im, w, (_, label, heading, source) in zip(imgs, widths, PANELS):
        ax = fig.add_axes([x / W, IMG_Y / H, w / W, h / H])
        ax.imshow(im)
        ax.set_xticks([])
        ax.set_yticks([])
        for s in ax.spines.values():
            s.set_color(LINE)
            s.set_linewidth(0.6)
        top = (IMG_Y + h + 0.05) / H
        fig.text(x / W, top, f"({label}) {heading}", fontsize=7.5, color=NAVY, fontweight="bold", va="bottom")
        fig.text(x / W, (IMG_Y - 0.05) / H, source, fontsize=7, color=MUTED, style="italic", va="top")
        x += w + GAP
    fig.text(
        0.5,
        0.985,
        "Cavitation keeps nanoparticles dispersed in a slowly cooled casting. Does a droplet that freezes in "
        "milliseconds keep them inside?",
        fontsize=8,
        color=ORANGE,
        fontweight="bold",
        ha="center",
        va="top",
    )
    fig.savefig(OUT, dpi=300)
    print("wrote", OUT)


if __name__ == "__main__":
    main()
