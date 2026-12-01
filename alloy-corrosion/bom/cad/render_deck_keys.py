"""Render the CubXL deck with the keyed corrosion parts on it, and the clip-in keys under them. Writes
deck-keys-3d.png: the deck as it will look, the same view with the parts see-through so the keys show,
and a close-up of the cup block and the tray, with the deck see-through too.

Ben asked on #264 (2026-12-01) to see how the parts look on the deck once the tip waste key is centred
and the tray (P06) and cup block (P08) have four keys each.

Geometry:
- The keyed parts are their exported STLs, in the deck frame they are drawn in (cad_build_parts.py and
  ../../copper/cad/cad_cu_cell.py). The well lids and an electrode cap sit on the tray, from the cell CAD.
- Each key is deck_keys.py's clip-in key, put into its pocket as deck_keys.placed_key() puts it.
- The deck plate is 10 mm thick, as the PandaDeck STEP says, with its pill slots on deck_keys.py's slot grid
  (the best estimate, X = 12.5 + 25 n, Y = 45 m), over the area the plan figure draws.
- Ben's own items are for context: his tip rack 1 is his Onshape export, at its taught place; the 9-vial
  holder is a box of its footprint and height from ../../copper/deck_cu.py. The stir modules are byu-vcl#348's
  under-deck ones, at ../../stirrers/deck_stir.py's places (since 2026-12-01): each is its collar (two bars and
  the ring, 37 x 44 mm, 17 mm tall) and its vial standing on the deck, and the frame and drive, 49 x 44 mm,
  under the deck.

    xvfb-run -a python render_deck_keys.py      # about 30 s; run deck_keys.py first

Needs CadQuery, pyvista, trimesh and matplotlib.
"""

from __future__ import annotations

import importlib.util
import json
import tempfile
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
AC = HERE.parents[1]

_spec = importlib.util.spec_from_file_location("deck_keys", HERE / "deck_keys.py")
dk = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(dk)

PART_STL = {"coupon_tray": AC / "copper" / "cad" / "coupon_tray.stl", "cup_block_3": HERE / "cup_block_3.stl",
            "tube_rack_2x8": HERE / "tube_rack_2x8.stl", "tip_waste_cup": HERE / "tip_waste_cup.stl",
            "tip_rack_2x15": HERE / "tip_rack_2x15.stl"}
LABEL = {"coupon_tray": "coupon tray P06: 4 keys", "cup_block_3": "cup block P08: 4 keys",
         "tube_rack_2x8": "tube rack P10: 2 keys", "tip_waste_cup": "tip waste P09: 1 key, centred",
         "tip_rack_2x15": "tip rack 2 P11: 2 keys"}
STATIONS_X, STATION_Y, FACE_Z, LID_TOP = (185.0, 210.0, 235.0, 260.0), 240.0, 22.0, 6.0
RACK1_AT = (276.582, 75.0)                      # Ben's rack 1, front-left-bottom corner (tip_rack_1.json)
STIR = [(75.0, y) for y in (22.5, 67.5, 112.5, 157.5)]   # ../../stirrers/deck_stir.py, under-deck modules A-D
COLLAR_BAR, COLLAR_BAR_DX, CUP_R, COLLAR_TOP = (12.0, 44.0, 3.0), 12.5, 16.7, 17.1
VIAL_R, VIAL_H = 13.75, 57.0                    # a 20 mL VOA vial, standing on the deck
FRAME, DRIVE_BELOW = (49.0, 44.0), 23.8         # under the deck's underside
HOLDER_RECT, HOLDER_TOP = (301.3, 18.3, 334.7, 315.7), 35.0
DECK = (-25.0, -22.0, 425.0, 294.0)             # the plate drawn: x0, y0, x1, y1

PART_C, KEY_C, DECK_C, BEN_C, LID_C, CAP_C = "#e9e7e1", "#eb6834", "#cfd8e3", "#2a78d6", "#d9a07c", "#f3f1ed"


def deck_plate():
    import cadquery as cq
    x0, y0, x1, y1 = DECK
    plate = cq.Workplane("XY").box(x1 - x0, y1 - y0, dk.DECK_T, centered=False).translate((x0, y0, -dk.DECK_T))
    cut = None
    for i in range(-1, 17):
        for j in range(0, 7):
            x, y = dk.GRID_X0 + i * dk.PITCH_X, dk.GRID_Y0 + j * dk.PITCH_Y
            s = cq.Workplane("XY").center(x, y).slot2D(dk.SLOT_L, dk.SLOT_W, angle=90).extrude(dk.DECK_T + 2).translate((0, 0, -dk.DECK_T - 1))
            cut = s if cut is None else cut.union(s)
    return plate.cut(cut).val()


def to_pv(shape, work, name, tol=0.05):
    import cadquery as cq
    import pyvista as pv
    f = work / f"{name}.stl"
    cq.exporters.export(cq.Workplane().add(shape), str(f), tolerance=tol, angularTolerance=0.2)
    return pv.read(str(f))


def build(work):
    import pyvista as pv
    import cadquery as cq
    meshes = {"deck": to_pv(deck_plate(), work, "deck", 0.1), "parts": {}, "keys": [], "ben": [], "cell": []}
    for name, f in PART_STL.items():
        meshes["parts"][name] = pv.read(str(f))
    for name, pts in dk.POCKETS.items():
        for x, y, corner, z0 in pts:
            meshes["keys"].append(to_pv(dk.placed_key(dk.KEY_PRESS, x, y, corner, z0), work, f"key_{name}_{x}_{y}", 0.03))
    lid = pv.read(str(HERE / "well_lid_v2_006.stl"))
    cap = pv.read(str(AC / "copper" / "cad" / "electrode_cap.stl"))
    for sx in STATIONS_X:
        meshes["cell"].append((lid.translate((sx, STATION_Y, FACE_Z), inplace=False), LID_C))
    meshes["cell"].append((cap.translate((STATIONS_X[0], STATION_Y, FACE_Z + LID_TOP), inplace=False), CAP_C))
    rack1 = pv.read(str(HERE / "tip_rack_1_20ul.stl")).translate((*RACK1_AT, 0.0), inplace=False)
    meshes["ben"].append(rack1)
    for x, y in STIR:
        bw, bl, bt = COLLAR_BAR
        for sx in (-1, 1):
            cx = x + sx * COLLAR_BAR_DX
            meshes["ben"].append(pv.Box((cx - bw / 2, cx + bw / 2, y - bl / 2, y + bl / 2, 0, bt)))
        meshes["ben"].append(pv.Cylinder(center=(x, y, COLLAR_TOP / 2), direction=(0, 0, 1), radius=CUP_R,
                                         height=COLLAR_TOP, resolution=48))
        meshes["ben"].append(pv.Cylinder(center=(x, y, VIAL_H / 2), direction=(0, 0, 1), radius=VIAL_R,
                                         height=VIAL_H, resolution=48))
        fw, fl = FRAME
        meshes["ben"].append(pv.Box((x - fw / 2, x + fw / 2, y - fl / 2, y + fl / 2,
                                     -dk.DECK_T - DRIVE_BELOW, -dk.DECK_T)))
    x0, y0, x1, y1 = HOLDER_RECT
    meshes["ben"].append(pv.Box((x0, x1, y0, y1, 0, HOLDER_TOP)))
    return meshes


CAMERAS = {  # position, focal point, up
    "above": [(200.0, -235.0, 470.0), (200.0, 150.0, 0.0), (0.0, 0.0, 1.0)],
    "close": [(10.0, 40.0, 290.0), (145.0, 250.0, -5.0), (0.0, 0.0, 1.0)],
}


def shot(meshes, path, view, xray=False):
    import pyvista as pv
    pl = pv.Plotter(off_screen=True, window_size=(1600, 1100))
    pl.set_background("#fcfcfb")
    pl.enable_anti_aliasing("ssaa")
    deck_op = 0.45 if view == "close" else 1.0
    pl.add_mesh(meshes["deck"], color=DECK_C, opacity=deck_op, smooth_shading=False, specular=0.2)
    part_op = 0.28 if xray else 1.0
    for name, m in meshes["parts"].items():
        pl.add_mesh(m, color=PART_C, opacity=part_op, smooth_shading=False, specular=0.3)
    for m, c in meshes["cell"]:
        pl.add_mesh(m, color=c, opacity=0.35 if xray else 1.0, smooth_shading=True, specular=0.3)
    for m in meshes["ben"]:
        pl.add_mesh(m, color=BEN_C, opacity=0.12 if xray else 0.25, smooth_shading=False)
    for m in meshes["keys"]:
        pl.add_mesh(m, color=KEY_C, smooth_shading=True, specular=0.4)
    pl.camera_position = CAMERAS[view]
    if view == "above":
        pts, labels = [], []
        for name, m in meshes["parts"].items():
            b = m.bounds
            dx = -105.0 if name == "tip_waste_cup" else 0.0   # keep the label inside the frame
            pts.append(((b[0] + b[1]) / 2 + dx, (b[2] + b[3]) / 2, b[5] + 4))
            labels.append(LABEL[name])
        pts.append((STIR[1][0], STIR[1][1], VIAL_H + 4))
        labels.append("stir modules A-D (drive under the deck)")
        pl.add_point_labels(np.array(pts), labels, font_size=26, point_size=1, shape_opacity=0.8, always_visible=True,
                            text_color="#0b0b0b", shape_color="white", show_points=False)
    pl.camera.view_angle = 40.0 if view == "close" else 30.0
    pl.screenshot(str(path))
    pl.close()


def main():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    work = Path(tempfile.mkdtemp(prefix="deckkeys3d-"))
    meshes = build(work)
    shots = {}
    for key, view, xray in (("deck", "above", False), ("xray", "above", True), ("close", "close", True)):
        shots[key] = work / f"{key}.png"
        shot(meshes, shots[key], view, xray)
    n = sum(len(v) for v in dk.POCKETS.values())
    fig = plt.figure(figsize=(16, 11.6), dpi=100)
    fig.patch.set_facecolor("#fcfcfb")
    gs = fig.add_gridspec(2, 2, height_ratios=(1.0, 1.0), left=0.01, right=0.99, top=0.93, bottom=0.03, hspace=0.08, wspace=0.02)
    titles = {"deck": "A  On the deck: the printed parts (grey), Ben's items (blue, for context)",
              "xray": f"B  The same, parts see-through: the {n} clip-in keys (orange) in their slots",
              "close": "C  Close up, deck see-through too: 4 keys under the cup block and the tray"}
    for (key, title), cell in zip(titles.items(), (gs[0, :], gs[1, 0], gs[1, 1])):
        ax = fig.add_subplot(cell)
        img = plt.imread(shots[key])
        if key == "deck":
            h, w = img.shape[:2]
            img = img[int(0.03 * h):int(0.97 * h), :]
        ax.imshow(img)
        ax.set_axis_off()
        ax.set_title(title, loc="left", fontsize=12, fontweight="bold", color="#0b0b0b")
    fig.suptitle("CubXL deck, 2026-12-01: tray and cup block with 4 keys each, tip waste centred on its key, "
                 "and the under-deck stir modules", x=0.01, ha="left",
                 fontsize=15, fontweight="bold", color="#0b0b0b")
    fig.text(0.01, 0.005, "Rendered from the parts' STLs in the deck frame. Slots at X = 12.5 + 25n, Y = 45m (a best estimate); "
             "deck 10 mm thick, as the PandaDeck STEP says.\nStir modules (byu-vcl#348's, with the drive under the deck) and "
             "the 9-vial holder are simple solids of their sizes. Nothing printed yet.", fontsize=9, color="#52514e")
    fig.savefig(HERE / "deck-keys-3d.png", facecolor=fig.get_facecolor())
    plt.close(fig)
    print(json.dumps({"keys": n, "out": "deck-keys-3d.png"}))


if __name__ == "__main__":
    main()
