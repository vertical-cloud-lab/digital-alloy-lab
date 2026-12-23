"""Draw the two figures for the 21 Dec 2026 measurement photos (issue #147).

fig_readings.png      what Gage Erickson's photos settle, against the numbers the October model used
fig_still_needed.png  the few measurements still needed before the housings are drawn, lettered on photos

Run from this folder:  python make_figures.py   (needs matplotlib, numpy, pillow)
Label positions are fractions of each photo's width and height, so they survive resizing.
"""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import FancyArrowPatch, Polygon, Rectangle
from PIL import Image

HERE = Path(__file__).resolve().parent
PH = HERE / "photos"

NEW = "#1a7f37"    # measured now
OLD = "#9a6700"    # what the October model had
ASK = "#cf222e"    # still needed
HELP = "#0969da"   # helpful, otherwise kept as an adjustable estimate


def photo(name, crop=(0, 0, 1, 1)):
    im = Image.open(PH / name).convert("RGB")
    w, h = im.size
    x0, y0, x1, y1 = crop
    return np.asarray(im.crop((round(x0 * w), round(y0 * h), round(x1 * w), round(y1 * h))))


def show(ax, img):
    ax.imshow(img)
    ax.set_xticks([])
    ax.set_yticks([])
    for s in ax.spines.values():
        s.set_color("#d0d7de")


def tag(ax, img, u, v, text, color, tu=None, tv=None, fs=11):
    """Letter or note at (tu, tv) with an arrow to (u, v); all as fractions of the shown image."""
    h, w = img.shape[:2]
    tu = u if tu is None else tu
    tv = v if tv is None else tv
    ax.annotate(text, xy=(u * w, v * h), xytext=(tu * w, tv * h), fontsize=fs, fontweight="bold",
                color="white", ha="center", va="center",
                bbox=dict(boxstyle="round,pad=0.3", fc=color, ec="white", lw=1.2),
                arrowprops=None if (tu == u and tv == v) else
                dict(arrowstyle="-|>", color=color, lw=2.2, shrinkA=2, shrinkB=2))


def caption(ax, measured, old=None):
    ax.set_title(measured, fontsize=12, fontweight="bold", color=NEW, loc="left", pad=4)
    if old:
        ax.text(0.0, -0.02, old, transform=ax.transAxes, fontsize=10.5, color=OLD, va="top")


# ---------------------------------------------------------------- figure 1: what the photos settle
TILES = [
    ("IMG_0809.jpg", (0.12, 0.0, 0.86, 1.0), "LED ring: 170 mm across", "October model: 162"),
    ("IMG_0810.jpg", (0.0, 0.18, 1.0, 0.72), "45 mm a side, so 168 flat to flat", "agrees with the 170 above"),
    ("IMG_0812.jpg", (0.0, 0.08, 1.0, 0.92), "Hole through the ring: 65 mm", "October model: 75"),
    ("IMG_0821.jpg", (0.0, 0.17, 1.0, 0.85), "Switch pod 85 x 30 mm, at 3 o'clock", "October model: 6 o'clock"),
    ("IMG_0813.jpg", (0.0, 0.0, 1.0, 1.0), "Front port nut: 148 mm", "October model: 95"),
    ("IMG_0814.jpg", (0.08, 0.0, 0.92, 1.0), "Front port clear glass: 99 mm", "October model: 63"),
    ("IMG_0818.jpg", (0.0, 0.27, 1.0, 0.75), "Door window nut: 78 mm", "October model: 65"),
    ("IMG_0816.jpg", (0.0, 0.14, 1.0, 0.70), "Door window clear opening: 37 mm", "October model: 45"),
]


def fig_readings():
    fig, axs = plt.subplots(2, 4, figsize=(17, 10.2), dpi=100)
    for ax, (name, crop, measured, old) in zip(axs.flat, TILES):
        show(ax, photo(name, crop))
        caption(ax, measured, f"{old}   ({name[:-4]})")
    fig.suptitle("Gage's photos, 21 Dec: what they settle", fontsize=19, fontweight="bold", x=0.01, ha="left", y=0.995)
    fig.text(0.01, 0.945,
             "Top row: AMAZEMET's LED ring on the front port.   Bottom row: the two windows' nuts and glass.\n"
             "Both windows are standard DIN 11851 (dairy-thread) sight glasses: the front port is size DN100 "
             "(nut 148 mm), the door window DN40 (nut 78 mm).",
             fontsize=12, va="top")
    fig.subplots_adjust(left=0.01, right=0.99, top=0.88, bottom=0.03, wspace=0.04, hspace=0.16)
    fig.savefig(HERE / "fig_readings.png")
    plt.close(fig)


# ---------------------------------------------------------------- figure 2: what is still needed
def front_side_sketch(ax):
    """Side view of the front port with the LED ring on it; only the 148 and 99 are measured."""
    ax.set_xlim(-48, 150)
    ax.set_ylim(-128, 140)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.add_patch(Rectangle((-48, -128), 36, 268, fc="#d8dee4", ec="#57606a"))
    ax.text(-30, -118, "chamber\nwall", ha="center", fontsize=9, color="#57606a")
    ax.add_patch(Rectangle((-12, 112), 110, 26, fc="#d8dee4", ec="#57606a", hatch="//"))
    ax.text(43, 125, "furnace foot, above", ha="center", va="center", fontsize=9, color="#24292f")
    # DIN 11851 DN100 nut and glass (measured), drawn under the ring
    ax.add_patch(Rectangle((-12, -74), 42, 148, fc="#eaeef2", ec="#57606a"))
    ax.add_patch(Rectangle((12, -50), 6, 100, fc="#a5d6ff", ec="#0969da"))
    # LED ring: 168-170 across flats and a 65 mm hole (measured); depth and the rest unknown
    x0, x1 = 6, 72
    ring = [(x0, 85), (x1 - 12, 85), (x1, 62), (x1, 32.5), (x1 - 8, 32.5), (x1 - 8, -32.5), (x1, -32.5),
            (x1, -62), (x1 - 12, -85), (x0, -85), (x0, -78), (x0 + 30, -78), (x0 + 30, 78), (x0, 78)]
    ax.add_patch(Polygon(ring, closed=True, fc="#6e7781", ec="#24292f", alpha=0.8))
    ax.add_patch(Rectangle((x0 + 10, -42.5), 50, 85, fill=False, ec="#24292f", ls="--", lw=1.2))

    def dim(xa, ya, xb, yb, label, color, lx, ly):
        ax.add_patch(FancyArrowPatch((xa, ya), (xb, yb), arrowstyle="<|-|>", mutation_scale=12, color=color, lw=2))
        ax.text(lx, ly, label, fontsize=12, fontweight="bold", color="white", ha="center", va="center",
                bbox=dict(boxstyle="round,pad=0.25", fc=color, ec="white"))

    dim(x0, -100, x1, -100, "A", ASK, (x0 + x1) / 2, -100)
    dim(15, 0, x1 - 8, 0, "B", HELP, 44, 0)
    dim(x0 + 10, 52, x0 + 60, 52, "C", ASK, x0 + 35, 52)
    dim(x1 - 20, 86, x1 - 20, 111, "D", ASK, x1 - 5, 98)
    ax.plot([x1 + 10, x1 + 10], [-70, 70], color="#57606a", lw=1, ls=":")
    ax.plot([x1 + 10 - 70 * np.tan(np.radians(15)), x1 + 10 + 70 * np.tan(np.radians(15))], [-70, 70],
            color=HELP, lw=2.2)
    ax.text(x1 + 24, -46, "E", fontsize=12, fontweight="bold", color="white",
            bbox=dict(boxstyle="round,pad=0.25", fc=HELP, ec="white"))
    ax.annotate("toward the\noperator", xy=(148, 28), xytext=(x1 + 24, 28), fontsize=9, color="#57606a",
                va="center", arrowprops=dict(arrowstyle="-|>", color="#57606a"))
    notes = [(x1 + 24, -76, "nut 148 and glass 99\n(measured; under\nthe ring)", NEW),
             (x1 + 24, 66, "LED ring\n(dashed: the pod,\nbehind it)", "#24292f")]
    for x, y, t, c in notes:
        ax.text(x, y, t, fontsize=9, color=c, va="top" if y < 0 else "bottom", fontweight="bold")
    ax.set_title("Front port, seen from the left side", fontsize=13, fontweight="bold", loc="left")


ASKS_TEXT = [
    (ASK, "Needed first", True),
    (ASK, "A   LED ring depth, front face to back edge", False),
    (ASK, "C   Switch pod depth, and its setback from\n      the ring's front face", False),
    (ASK, "D   Room above the ring, up to the furnace foot", False),
    (ASK, "M   Does a magnet stick beside the door window?\n      (most stainless steel won't)", False),
    (ASK, "H   Arm's magnetic base: where it goes, does a\n      magnet stick there, height off the floor", False),
    (HELP, "Helpful; otherwise adjustable estimates", True),
    (HELP, "B   Ruler through the ring's hole to the glass", False),
    (HELP, "E   Tilt: phone level flat on the ring's face", False),
    (HELP, "F   How far the door window's nut sticks out", False),
    (HELP, "G   Nut down to the stack's flange; door open:\n      its gap to the blue cabinet", False),
    (HELP, "J, K   Lid window: opening W x H, slope, height", False),
]


def fig_still_needed():
    fig = plt.figure(figsize=(17, 11.2), dpi=100)
    gs = fig.add_gridspec(2, 3, left=0.01, right=0.99, top=0.9, bottom=0.02, wspace=0.05, hspace=0.12)

    front_side_sketch(fig.add_subplot(gs[0, 0]))

    ax = fig.add_subplot(gs[0, 1])
    img = photo("IMG_0821.jpg", (0.0, 0.0, 1.0, 0.86))
    show(ax, img)
    ax.set_title("Front port, face on (IMG_0821)", fontsize=13, fontweight="bold", loc="left")
    tag(ax, img, 0.47, 0.585, "B", HELP, 0.47, 0.585)
    tag(ax, img, 0.47, 0.245, "D", ASK, 0.30, 0.10)
    tag(ax, img, 0.88, 0.56, "C", ASK, 0.88, 0.40)
    tag(ax, img, 0.30, 0.82, "E: phone here", HELP, 0.30, 0.95, fs=10)

    ax = fig.add_subplot(gs[0, 2])
    img = photo("IMG_0820.jpg", (0.0, 0.0, 1.0, 0.86))
    show(ax, img)
    ax.set_title("Door window (IMG_0820): your back viewport?", fontsize=13, fontweight="bold", loc="left")
    tag(ax, img, 0.10, 0.20, "M: magnet here?", ASK, 0.24, 0.06, fs=10)
    tag(ax, img, 0.86, 0.38, "F", HELP, 0.95, 0.22)
    tag(ax, img, 0.48, 0.725, "G", HELP, 0.20, 0.80)

    ax = fig.add_subplot(gs[1, 0])
    img = photo("frame_2wMgeI-E7zw_1000.jpg", (0.05, 0.05, 0.8, 1.0))
    show(ax, img)
    ax.set_title("Top arm: where does its base go?", fontsize=13, fontweight="bold", loc="left")
    tag(ax, img, 0.66, 0.255, "H: base here?", ASK, 0.80, 0.10, fs=10)

    ax = fig.add_subplot(gs[1, 1])
    img = photo("frame_DWH1CEygsTI_2540.jpg", (0.15, 0.0, 0.85, 1.0))
    show(ax, img)
    ax.set_title("Lid window, lid closed", fontsize=13, fontweight="bold", loc="left")
    tag(ax, img, 0.40, 0.27, "J", HELP, 0.14, 0.08)
    tag(ax, img, 0.42, 0.43, "K: phone here", HELP, 0.62, 0.64, fs=10)

    ax = fig.add_subplot(gs[1, 2])
    ax.axis("off")
    y = 0.99
    for color, line, header in ASKS_TEXT:
        if header and y < 0.9:
            y -= 0.02
        ax.text(0.02, y, line, transform=ax.transAxes, fontsize=12.5 if header else 11, va="top",
                color=color, fontweight="bold" if header else "normal", family="DejaVu Sans")
        y -= 0.07 if header else 0.052 * (1 + line.count("\n")) + 0.01

    fig.suptitle("Still needed before the housings are drawn", fontsize=19, fontweight="bold", x=0.01, ha="left", y=0.995)
    fig.text(0.01, 0.948, "Red: needed first.   Blue: helpful, otherwise an adjustable estimate.   "
             "A photo with the tape or phone level in frame is as good as a number.", fontsize=12, va="top")
    fig.savefig(HERE / "fig_still_needed.png")
    plt.close(fig)


if __name__ == "__main__":
    fig_readings()
    fig_still_needed()
    print("wrote", HERE / "fig_readings.png", HERE / "fig_still_needed.png")
