"""Audrey's measurement photos of 2026-12-29 and 2026-12-30, labeled: which taped number is which reading, and where
it goes on the measuring sheet.

    python robot/photo_key.py <folder>               # writes robot/out/img/photo_key_2026-12-29.jpg
    python robot/photo_key.py <folder> 2026-12-30    # writes robot/out/img/photo_key_2026-12-30.jpg

<folder> holds the five photos unzipped from atomizer_measurements.zip, posted on PR 647 on 2026-12-30
(https://github.com/user-attachments/files/36991565/atomizer_measurements.zip): 8176, 8177, 8178, 8180 and 8182.jpg.
The photos aren't committed; this figure, at a reduced size, is. photo_readings_2026-12-29.md says what each
reading means, how it turns into the numbers on her annotated sheet, and what it changes, with her answers of
2026-12-30 to what the photos left open. The labels below are printed, not drawn: the figure shows only the badges.

Item numbers are the current sheet's (measuring_sheet.pdf, catalog cup), with the Dec 24 sheet's (the one she
annotated, commit 4b624328) in brackets. Positions are pixels in each photo scaled to 1200 px across a portrait photo
(1600 across a landscape one).

The 2026-12-30 set came with her finished answers, posted on PR 647 on 2026-12-31 UTC: the photo of the hoses from
the right (20261230_171751.jpg, attached to the comment) and the 13 photos of the touchscreen's swing arm in
8207.zip (https://github.com/user-attachments/files/37033623/8207.zip). Six of them are in the figure, as F-L (no I);
photo_readings_2026-12-30.md reads all fourteen.
"""

import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from PIL import Image, ImageOps  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT_DIR = HERE / "out" / "img"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 11})

TAPE, MACHINE, ROOM = "#c0392b", "#1f5fa8", "#7d3c98"     # a taped reading; a part of the machine; the room

# letter: (photo, title, [(badge x, y, point x, y or None, color, what it is)]); the badges are A1, A2, ... in
# photo_readings_2026-12-29.md
PHOTOS = {
    "A": ("8176", "A · 8176: the couplings and Mark A", [
        (948, 452, None, TAPE, "166 mm: the axis to the near side of the hose loop's far leg"),
        (745, 598, None, TAPE, "65.97 mm: the axis to the coupling's closest edge"),
        (418, 690, None, TAPE, "70.145 mm: the axis to the hose's edge, a step toward the 65.97"),
        (300, 1150, (378, 1152), MACHINE, "Mark A, midway between the flange-edge marks"),
        (1090, 1040, (1050, 1000), MACHINE, "the hoses, down to near the floor and out to the right"),
        (1010, 1430, (1080, 1500), MACHINE, "the anti-static mat"),
    ]),
    "B": ("8177", "B · 8177: the coupling, close up", [
        (250, 560, (338, 652), TAPE, "63 mm: the KF face down to the coupling's bottom"),
        (900, 640, None, TAPE, "Ø33.64 mm: the coupling's body"),
        (420, 990, None, TAPE, "Ø20 mm: the fitting below it"),
        (1060, 1000, (980, 1075), TAPE, "Ø18 mm: the hose at its fitting"),
    ]),
    "C": ("8180", "C · 8180: a base rail, from above", [
        (640, 650, None, TAPE, "144 mm: the cabinet's front face to the rail's front end"),
        (1010, 250, None, MACHINE, "the blue cabinet's front face"),
        (470, 780, (640, 840), MACHINE, "a leveling foot at the rail's end"),
    ]),
    "D": ("8178", "D · 8178: the floor at Mark A, from the front", [
        (395, 300, None, TAPE, "670 mm inside to inside, between the feet"),
        (1330, 525, (1145, 527), MACHINE, "Mark A and the flange's front and back edges"),
        (840, 870, (930, 930), MACHINE, "bare concrete, with cracks"),
        (1380, 1075, (1460, 1135), MACHINE, "the mat's edge"),
    ]),
    "E": ("8182", "E · 8182: the ceiling above the atomizer", [
        (470, 210, None, ROOM, "steel-sheet ceiling panels, lights, a round vent"),
        (420, 800, (572, 880), ROOM, "two white pipes into the ceiling"),
        (760, 1010, (645, 960), ROOM, "a copper line into the cabinet's top"),
        (980, 800, (826, 880), ROOM, "steel electrical conduit"),
        (80, 1240, (180, 1352), ROOM, "outlets on the back wall"),
        (920, 1250, None, ROOM, "a screen on the cabinet's front"),
        (590, 1500, (700, 1402), ROOM, "the red switch"),
    ]),
}


# the Dec 30 set: the hoses from the right (F) and the touchscreen's arm (G-L); badges F1, F2, ... in
# photo_readings_2026-12-30.md
PHOTOS_1230 = {
    "F": ("20261230_171751", "F · the hoses, from the right", [
        (844, 1018, (640, 1025), MACHINE, "the coupling's hose, straight down in the plane through the axis"),
        (160, 931, (381, 1105), MACHINE, "the loop's far leg, nearest the camera, back up out of the picture"),
        (1105, 887, (1036, 1084), MACHINE, "a second hose, back to a barbed fitting on the blue cabinet"),
        (873, 1382, (688, 1292), MACHINE, "Mark A, between the flange-edge tapes"),
        (844, 1527, (652, 1399), MACHINE, "the right rail's front end, in line with Mark A"),
        (160, 553, (356, 655), MACHINE, "the handles under the chamber"),
    ]),
    "G": ("8222", "G · 8222: the arm, from behind", [
        (335, 655, None, MACHINE, "the touchscreen, seen from behind"),
        (640, 844, (640, 1004), MACHINE, "the first link: two parallel bars, wall plate to elbow"),
        (364, 1251, (407, 1018), MACHINE, "the second link: elbow to the screen's head"),
        (1004, 815, (807, 931), MACHINE, "the wall plate, bolted to the blue cabinet"),
        (902, 1251, (692, 1149), MACHINE, "the red rotary switch on its yellow plate"),
        (436, 1455, (596, 1309), MACHINE, "the chamber's round right end"),
    ]),
    "H": ("8214", "H · 8214: heights, on a tape", [
        (815, 1542, (618, 1484), TAPE, "the tape's lower end, taped at the bottom (the floor, or the base rail?)"),
        (262, 684, (487, 705), TAPE, "the red rotary switch: about 39-42 in on the tape"),
        (262, 175, (487, 109), TAPE, "the wall plate's top: 52.3 in (1.33 m) on the tape"),
        (175, 1018, (364, 873), MACHINE, "the chamber's round right end"),
    ]),
    "J": ("8212", "J · 8212: the first link", [
        (480, 436, (218, 596), TAPE, "about 200 mm (7.8 in) from the wall plate's pivot to the elbow's"),
        (815, 364, (1018, 596), MACHINE, "the wall plate's pivots, at the tape's hook"),
    ]),
    "K": ("8211", "K · 8211: the second link", [
        (756, 553, (953, 684), TAPE, "about 142 mm (5.6 in) from the screen head's pivot to the elbow's"),
        (233, 480, (160, 684), MACHINE, "the screen head's pivot, at the tape's hook"),
    ]),
    "L": ("8216", "L · 8216: the screen, from behind", [
        (945, 1047, (771, 1265), TAPE, "about 222 mm (8.8 in) from the screen's top edge to the head's tilt pivot"),
        (364, 1455, (611, 1535), TAPE, "the screen's bottom edge, about 300 mm below its top"),
    ]),
}

SETS = {
    "2026-12-29": dict(photos=PHOTOS, size=(15.0, 15.6), rows=(2.667, 3.0),
                       slots=lambda gs: {"A": gs[0, 0:2], "B": gs[0, 2:4], "C": gs[0, 4:6], "D": gs[1, 0:4],
                                         "E": gs[1, 4:6]},
                       title="Measurement photos, 2026-12-29: what each taped number is (key in "
                             "photo_readings_2026-12-29.md)",
                       foot="Red: a taped reading. Blue: the machine. Purple: the room. "
                            "Drawn by atomizer-collection-cup/robot/photo_key.py from the photos posted on PR 647."),
    "2026-12-30": dict(photos=PHOTOS_1230, size=(15.0, 14.5), rows=(1.0, 1.0),
                       slots=lambda gs: {"F": gs[0, 0:2], "G": gs[0, 2:4], "H": gs[0, 4:6], "J": gs[1, 0:2],
                                         "K": gs[1, 2:4], "L": gs[1, 4:6]},
                       title="Photos of Dec 30: the hoses from the right, and the touchscreen's swing arm",
                       foot="Red: a taped reading (approximate, read off the photo). Blue: the machine. Key: "
                            "photo_readings_2026-12-30.md. Drawn by robot/photo_key.py from the photos on PR 647."),
}


def load(folder, name):
    im = ImageOps.exif_transpose(Image.open(Path(folder) / f"{name}.jpg")).convert("RGB")
    w = 1200 if im.height > im.width else 1600
    return im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)


def badge(ax, x, y, label, color, point=None):
    if point is not None:
        ax.annotate("", xy=point, xytext=(x, y), arrowprops=dict(arrowstyle="-|>", color=color, lw=3.0,
                                                                  mutation_scale=22, shrinkA=20, shrinkB=0))
    ax.text(x, y, label, ha="center", va="center", fontsize=17, fontweight="bold", color="white", zorder=10,
            bbox=dict(boxstyle="round,pad=0.25", fc=color, ec="white", lw=2.0))


def main(folder, which="2026-12-29"):
    # a 6-column grid. Dec 29: three portraits on top (2 columns each); the landscape (4) and a portrait (2) below.
    # Dec 30: three portraits in each row
    st = SETS[which]
    fig = plt.figure(figsize=st["size"], dpi=100)
    gs = fig.add_gridspec(2, 6, height_ratios=list(st["rows"]), hspace=0.07, wspace=0.04, left=0.006, right=0.994,
                          top=0.935 if which == "2026-12-29" else 0.925, bottom=0.03 if which == "2026-12-29" else 0.03)
    fig.suptitle(st["title"], fontsize=17, fontweight="bold", y=0.983)
    slots = st["slots"](gs)
    for letter, (name, title, notes) in st["photos"].items():
        ax = fig.add_subplot(slots[letter])
        ax.imshow(load(folder, name))
        ax.set_xticks([]), ax.set_yticks([])
        ax.set_title(title, fontsize=14.5, fontweight="bold", loc="left", pad=5)
        for i, (bx, by, pt, color, text) in enumerate(notes, 1):
            badge(ax, bx, by, f"{letter}{i}", color, pt)
            print(f"{letter}{i}: {text}")
    fig.text(0.006, 0.008, st["foot"], fontsize=12, color="0.3")
    out = OUT_DIR / f"photo_key_{which}.jpg"
    out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out, dpi=100, pil_kwargs={"quality": 84, "optimize": True})
    print("wrote", out)


if __name__ == "__main__":
    if len(sys.argv) not in (2, 3) or (len(sys.argv) == 3 and sys.argv[2] not in SETS):
        sys.exit(__doc__)
    main(*sys.argv[1:])
