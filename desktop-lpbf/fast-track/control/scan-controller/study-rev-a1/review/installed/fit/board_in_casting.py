#!/usr/bin/env python3
"""Check A (and the numbers for E): the routed board in the real Hammond 1590D casting.

Inputs
- casting.json (casting_from_drawing.py): the cavity's contours measured from Hammond's drawing, and its draft;
- design/board_spec.json: the board's outline, notch and holes;
- kicad/out/scan-controller.step.zip: the routed board's STEP, for every part's solid (bounding boxes per part).

The cavity at height z is the "fillet_top" contour (z = 3.48, where the drafted walls and bosses start) grown by
(z - 3.48) x draft. The board sits where the enclosure model puts it: box_x = x - 83.0, box_y = -55.12 + (100 - y),
bottom at z = 10.5. Clearances are 2D distances at the lowest height of each solid (the cavity is narrowest there).

    python board_in_casting.py        # writes board_in_casting.json and board_in_casting.png

Scratch (the unzipped STEP) goes to $FIT_SCRATCH, default /tmp/fitwork/A.
"""
from __future__ import annotations

import json
import math
import os
import pathlib
import zipfile

import numpy as np
from shapely import affinity
from shapely.geometry import LineString, Point, Polygon, box

HERE = pathlib.Path(__file__).resolve().parent
SC = HERE.parents[3]                                    # control/scan-controller
SCRATCH = pathlib.Path(os.environ.get("FIT_SCRATCH", "/tmp/fitwork/A"))
Z_BOT, T = 10.5, 1.6
X0, Y0 = -83.0, -55.12                                  # box x of KiCad x = 0; box y of the connector edge (KiCad y = 100)
MODEL = dict(notch_to_front_middle_boss=0.73, board_to_corner_bosses=1.06, end_walls=6.77, back_middle_boss=5.18,
             under_lid_lip=27.4, source="enclosure/out/enclosure.json (cylindrical bosses r 4.945, straight outside)")


def k2b(x, y):
    return x + X0, Y0 + (100.0 - y)


def step_solids():
    """Every leaf shape of the board STEP: reference, bounding box in the STEP frame (x right, y = -KiCad y, z up from
    the board's bottom face)."""
    cache = SCRATCH / "board_solids.json"
    if cache.exists():
        return json.loads(cache.read_text())
    import cadquery as cq                                                   # noqa: PLC0415
    from OCP.IFSelect import IFSelect_RetDone                               # noqa: PLC0415
    from OCP.STEPCAFControl import STEPCAFControl_Reader                    # noqa: PLC0415
    from OCP.TCollection import TCollection_ExtendedString                  # noqa: PLC0415
    from OCP.TDataStd import TDataStd_Name                                  # noqa: PLC0415
    from OCP.TDF import TDF_Label, TDF_LabelSequence                        # noqa: PLC0415
    from OCP.TDocStd import TDocStd_Document                                # noqa: PLC0415
    from OCP.TopLoc import TopLoc_Location                                  # noqa: PLC0415
    from OCP.XCAFDoc import XCAFDoc_DocumentTool                            # noqa: PLC0415
    step = SCRATCH / "step" / "scan-controller.step"
    if not step.exists():
        step.parent.mkdir(parents=True, exist_ok=True)
        with zipfile.ZipFile(SC / "kicad" / "out" / "scan-controller.step.zip") as zf:
            zf.extract("scan-controller.step", step.parent)
    doc = TDocStd_Document(TCollection_ExtendedString("x"))
    rd = STEPCAFControl_Reader()
    rd.SetNameMode(True)
    assert rd.ReadFile(str(step)) == IFSelect_RetDone
    rd.Transfer(doc)
    st = XCAFDoc_DocumentTool.ShapeTool_s(doc.Main())

    def name(lab):
        n = TDataStd_Name()
        return n.Get().ToExtString() if lab.FindAttribute(TDataStd_Name.GetID_s(), n) else ""

    out = []

    def visit(lab, loc, path):
        if st.IsReference_s(lab):
            ref = TDF_Label()
            st.GetReferredShape_s(lab, ref)
            visit(ref, loc * st.GetLocation_s(lab), path + [name(lab)])
            return
        if st.IsAssembly_s(lab):
            seq = TDF_LabelSequence()
            st.GetComponents_s(lab, seq)
            for i in range(1, seq.Length() + 1):
                visit(seq.Value(i), loc, path + [name(lab)])
            return
        s = cq.Shape.cast(st.GetShape_s(lab).Moved(loc))
        try:
            bb = s.BoundingBox()
        except Exception:                                                   # noqa: BLE001  (an empty shape)
            return
        out.append(dict(path=[p for p in path if p], name=name(lab), nsolids=len(s.Solids()),
                        bbox=[bb.xmin, bb.ymin, bb.zmin, bb.xmax, bb.ymax, bb.zmax]))

    roots = TDF_LabelSequence()
    st.GetFreeShapes(roots)
    for i in range(1, roots.Length() + 1):
        visit(roots.Value(i), TopLoc_Location(), [])
    cache.parent.mkdir(parents=True, exist_ok=True)
    cache.write_text(json.dumps(out))
    return out


def main():
    cast = json.loads((HERE / "casting.json").read_text())
    spec = json.loads((SC / "design" / "board_spec.json").read_text())["board"]
    draft = cast["draft_per_mm"]
    z_ft = cast["contours"]["fillet_top"]["z"]
    F = Polygon(cast["contours"]["fillet_top"]["xy"])
    FLOOR = Polygon(cast["contours"]["floor"]["xy"])
    RIM = Polygon(cast["contours"]["rim"]["xy"])
    H = cast["heights"]

    def cavity(z):
        return F.buffer(max(z - z_ft, 0.0) * draft, join_style=1, resolution=32)

    # ---- the substrate ------------------------------------------------------------------------------------------
    nx, ny = k2b(spec["notch"]["cx"], spec["notch"]["cy"])
    rect = box(X0, Y0, X0 + spec["w"], Y0 + spec["h"])
    board = rect.difference(Point(nx, ny).buffer(spec["notch"]["r"], resolution=128))
    ring = board.exterior
    samples = [ring.interpolate(d) for d in np.arange(0.0, ring.length, 0.05)]
    regions = {
        "notch_to_front_middle_boss": lambda p: abs(p.x) < 6.05 and p.y < Y0 + 6.5 and p.y > Y0 + 1e-6,
        "front_corners_to_corner_bosses": lambda p: abs(p.x) > 70 and p.y < -40,
        "front_edge_to_front_wall": lambda p: 7 < abs(p.x) < 70 and p.y < Y0 + 1e-6,
        "front_edge_beside_notch_to_boss_flanks": lambda p: 5.9 < abs(p.x) < 12 and p.y < Y0 + 1e-6,
        "sides_to_end_walls": lambda p: abs(p.x) > 82.9 and -40 <= p.y <= 30,
        "back_corners_to_corner_bosses": lambda p: abs(p.x) > 70 and p.y > 30,
        "back_edge_to_back_middle_boss": lambda p: abs(p.x) < 12 and p.y > 44,
    }
    sub = {}
    for zname, z in (("board_bottom_z10.5", Z_BOT), ("board_top_z12.1", Z_BOT + T)):
        C = cavity(z)
        row = dict(inside=bool(board.within(C)))
        for rn, test in regions.items():
            pts = [p for p in samples if test(p)]
            d = [(C.exterior.distance(p), p) for p in pts]
            m = min(d, key=lambda t: t[0])
            row[rn] = dict(mm=round(m[0], 3), at=[round(m[1].x, 2), round(m[1].y, 2)])
        sub[zname] = row
    # the same notch against the earlier model's cylinder, as a cross-check of the method (expected 0.73)
    cyl = 6.0 - math.hypot(nx, ny + 55.0) - (55.0 - 100.11 / 2)

    # ---- every part's solid -----------------------------------------------------------------------------------------
    parts, sub_bbox = [], None
    for s in step_solids():
        x0, y0, z0, x1, y1, z1 = s["bbox"]
        ref = s["path"][1] if len(s["path"]) > 1 else s["name"]
        if abs((x1 - x0) - spec["w"]) < 1.0 and abs((y1 - y0) - spec["h"]) < 1.5 and (z1 - z0) < 1.8:
            sub_bbox = s["bbox"]
            continue
        if (x1 - x0) > spec["w"] / 2 and (z1 - z0) < 1.8:
            continue                                                         # KiCad's copper
        parts.append(dict(ref=ref, model=s["name"], kb=[x0, -y1, x1, -y0], z=[z0, z1]))
    zs = sub_bbox[2] if sub_bbox else 0.0
    rows = []
    for p in parts:
        bx0, by1 = k2b(p["kb"][0], p["kb"][1])
        bx1, by0 = k2b(p["kb"][2], p["kb"][3])
        zb0, zb1 = Z_BOT + p["z"][0] - zs, Z_BOT + p["z"][1] - zs
        r = box(bx0, by0, bx1, by1)
        C = cavity(max(zb0, z_ft))
        inside = r.within(C)
        rows.append(dict(ref=p["ref"], model=p["model"], box_xy=[round(v, 2) for v in (bx0, by0, bx1, by1)],
                         z=[round(zb0, 2), round(zb1, 2)], inside_cavity=bool(inside),
                         clearance_mm=round(C.exterior.distance(r), 3) if inside else None,
                         outside_by_mm=None if inside else round(max(
                             Point(x, y).distance(C) for x, y in r.exterior.coords), 3)))
    inside_rows = sorted([r for r in rows if r["inside_cavity"]], key=lambda r: r["clearance_mm"])
    through = [r for r in rows if not r["inside_cavity"]]
    top = max(rows, key=lambda r: r["z"][1])
    low = min(rows, key=lambda r: r["z"][0])

    # ---- standoffs, floor screws, floor lettering ---------------------------------------------------------------
    hexr = 5.5 / math.sqrt(3)                                               # 5.5 AF hex: 3.18 to a corner
    stand = []
    for h in spec["holes"]:
        x, y = k2b(h["x"], h["y"])
        c = Point(x, y)
        under = [r for r in rows if r["z"][0] < Z_BOT - 0.05 and
                 box(*r["box_xy"]).distance(c) < hexr]
        # sliding the board back by up to 6.5 mm for insertion: what passes over this standoff's hex
        sweep = [r["ref"] for r in rows if r["z"][0] < Z_BOT - 0.05 and
                 box(r["box_xy"][0], r["box_xy"][1], r["box_xy"][2], r["box_xy"][3] + 6.5).distance(c) < hexr]
        stand.append(dict(ref=h["ref"], box_xy=[round(x, 2), round(y, 2)],
                          hex_corner_to_floor_fillet_mm=round(FLOOR.exterior.distance(c) - hexr, 2),
                          on_flat_floor=bool(c.buffer(hexr).within(FLOOR)),
                          parts_under_board_over_the_hex=[r["ref"] for r in under],
                          parts_passing_over_the_hex_when_the_board_slides_6p5_back=sorted(set(sweep))))
    lettering = box(-4.3, -10.7, 3.8, 11.3)                                 # cast "HAMMOND 1590D" on the floor (drawing)
    floor_screws = []
    for sx in (-60.0, 60.0):
        for sy in (-25.0, 25.0):
            head = Point(sx, sy).buffer(4.0)                                # M4 pan head: 8 dia x 3.1 high (ISO 7045)
            over = [r for r in rows if r["z"][0] < Z_BOT - 0.05 and box(*r["box_xy"]).intersects(head)]
            floor_screws.append(dict(box_xy=[sx, sy], head_top_z=2.5 + 3.1,
                                     lowest_part_over_it=min((r["z"][0] for r in over), default=None),
                                     parts=[r["ref"] for r in over],
                                     gap_mm=round(min((r["z"][0] for r in over), default=Z_BOT) - 5.6, 2),
                                     to_lettering_mm=round(head.distance(lettering), 1)))

    # ---- room to slide the board back for insertion (check E) --------------------------------------------------------
    def max_shift(z, lo=0.0, hi=12.0):
        C = cavity(z)
        for _ in range(40):
            mid = (lo + hi) / 2
            if affinity.translate(board, 0.0, mid).within(C):
                lo = mid
            else:
                hi = mid
        return lo

    slide = {f"z{z:g}": round(max_shift(z), 2) for z in (10.5, 12.1, 20.0, 30.0)}

    # ---- hardware on the front wall's inside face: how far is the flat wall from each axis? -----------------------
    def flat_margin(x, z, r):
        """Distance along the front wall from x to where the wall's inside face leaves its straight line (a boss or
        its blend), less the hardware's radius r."""
        C = cavity(z)
        yw = C.bounds[1]
        P = np.array(C.exterior.coords)
        off = P[(P[:, 1] > yw + 0.05) & (P[:, 1] < yw + 9.0)]
        return round(float(np.abs(off[:, 0] - x).min()) - r, 2)

    wall_hw = [
        dict(what="PE stud M5, 10 mm tooth washer inside", x=-78.0, z=40.0, r=5.0),
        dict(what="PE stud M5, flange nut 11.8 mm inside", x=-78.0, z=40.0, r=5.9),
        dict(what="hood screw 1, M3 tapped hole", x=7.3, z=41.0, r=1.25),
        dict(what="hood screw 1, M3 nut inside (6.35 across corners)", x=7.3, z=41.0, r=3.2),
        dict(what="hood screw 2, M3 nut inside", x=41.75, z=41.0, r=3.2),
        dict(what="hood screw 3, M3 nut inside", x=76.2, z=41.0, r=3.2),
        dict(what="DB-25 jack-post hole, left, 3.2 mm", x=-69.52, z=18.35, r=1.6),
        dict(what="DB-25 jack-post hole, right, 3.2 mm", x=-22.48, z=18.35, r=1.6),
        dict(what="J3 cutout's edge nearest the front-middle boss", x=6.7, z=10.8, r=0.0),
        dict(what="J1 cutout's edge nearest the corner boss", x=74.6, z=11.3, r=0.0),
    ]
    for w in wall_hw:
        w["flat_wall_margin_mm"] = flat_margin(w["x"], w["z"], w["r"])

    # ---- tolerance -------------------------------------------------------------------------------------------------
    crit = {k: v["mm"] for k, v in sub["board_bottom_z10.5"].items() if isinstance(v, dict)}
    tight = min(crit, key=crit.get)
    tol = {f"shift_{t}": round(crit[tight] - t, 2) for t in (0.2, 0.3, 0.4, 0.5, 0.75)}

    out = dict(
        casting=cast["source"],
        frame="box frame: origin at the box's outside bottom center, front (connector) wall at -y; KiCad x - 83.0, "
              "-55.12 + (100 - y); board bottom at z = 10.5",
        draft_per_mm=draft,
        earlier_model=MODEL,
        method_cross_check=dict(notch_against_the_earlier_cylinder_mm=round(cyl, 3)),
        substrate=sub,
        front_wall_inside_at_board_top_y=round(-cavity(Z_BOT + T).bounds[3], 3),
        parts_closest_to_the_casting=inside_rows[:12],
        parts_through_the_wall=through,
        tallest=dict(ref=top["ref"], top_z=top["z"][1], under_lid_lip_mm=round(H["lid_lip_bottom"] - top["z"][1], 2),
                     under_lid_inside_face_mm=round(H["lid_inside_face"] - top["z"][1], 2)),
        lowest=dict(ref=low["ref"], bottom_z=low["z"][0], above_floor_mm=round(low["z"][0] - 2.5, 2)),
        standoffs=stand, floor_screws=floor_screws,
        floor_lettering=dict(box_xy=list(lettering.bounds), note="cast 'HAMMOND 1590D' at the floor's center (drawing); "
                             "raised or recessed is not shown"),
        slide_back_room_mm=slide,
        front_wall_hardware=wall_hw,
        tolerance=dict(tightest=tight, nominal_mm=crit[tight], left_after=tol),
        n_parts=len(rows),
    )
    (HERE / "board_in_casting.json").write_text(json.dumps(out, indent=1) + "\n")

    # ---- figure -------------------------------------------------------------------------------------------------
    import matplotlib                                                       # noqa: PLC0415
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt                                         # noqa: PLC0415
    fig, axs = plt.subplots(1, 3, figsize=(17, 6.2), gridspec_kw=dict(width_ratios=[2.1, 1, 1]))
    C = cavity(Z_BOT)
    views = [(-96, 96, -64, 62, "Board in the 1590D at the board's bottom face, z = 10.5 (mm)"),
             (-11, 11, -60, -46, "front-middle boss and the R6 notch"),
             (-93, -76, -60, -44, "front-left corner boss")]
    for ax, (x0, x1, y0, y1, ttl) in zip(axs, views):
        ax.fill(*np.array(cast["contours"]["rim"]["xy"]).T, color="#eef2f7", lw=0)
        ax.plot(*RIM.exterior.xy, color="#9aa7b4", lw=0.8, label="cavity at the rim, z = 52.0")
        ax.plot(*C.exterior.xy, color="#c0392b", lw=1.4, label="cavity at z = 10.5 (real casting)")
        ax.plot(*F.exterior.xy, color="#c0392b", lw=0.6, ls=":", label="cavity at z = 3.48 (top of the floor fillet)")
        ax.fill(*board.exterior.xy, color="#2e7d32", alpha=0.35, lw=0)
        ax.plot(*board.exterior.xy, color="#1b5e20", lw=1.2, label="board outline")
        for sx, sy in cast["screws"]:
            ax.add_patch(plt.Circle((sx, sy), 55.0 - 100.11 / 2, fill=False, ls="--", lw=0.8, color="#555555"))
            ax.plot(sx, sy, "k+", ms=6)
        for s in stand:
            ax.add_patch(plt.Circle(s["box_xy"], hexr, fill=False, lw=0.8, color="#1f4e9c"))
        for r in rows:
            if r["ref"] in ("J1", "J2", "J3", "J4", "A1"):
                bx0, by0, bx1, by1 = r["box_xy"]
                ax.plot([bx0, bx1, bx1, bx0, bx0], [by0, by0, by1, by1, by0], color="#7f8c8d", lw=0.7)
                if x1 - x0 > 100:
                    ax.text((bx0 + bx1) / 2, (by0 + by1) / 2, r["ref"], fontsize=7, ha="center", va="center")
        ax.set_xlim(x0, x1)
        ax.set_ylim(y1, y0)
        ax.set_aspect("equal")
        ax.grid(True, lw=0.3)
        ax.set_title(ttl, fontsize=10)
    b = sub["board_bottom_z10.5"]
    axs[1].annotate("%.2f mm" % b["notch_to_front_middle_boss"]["mm"], b["notch_to_front_middle_boss"]["at"],
                    xytext=(2.0, -47.2), fontsize=9, arrowprops=dict(arrowstyle="->", lw=0.8))
    axs[2].annotate("%.2f mm" % b["front_corners_to_corner_bosses"]["mm"],
                    [-abs(b["front_corners_to_corner_bosses"]["at"][0]), b["front_corners_to_corner_bosses"]["at"][1]],
                    xytext=(-82.5, -47.5), fontsize=9, arrowprops=dict(arrowstyle="->", lw=0.8))
    axs[0].legend(fontsize=7, loc="center")
    axs[0].text(0, 57.5, "dashed circles: the earlier model's r 4.945 boss cylinders; blue circles: standoff hexes",
                fontsize=7, ha="center")
    fig.tight_layout()
    fig.savefig(HERE / "board_in_casting.png", dpi=110)
    print(json.dumps({k: v for k, v in out.items() if k not in ("parts_through_the_wall",)}, indent=1)[:6000])
    print("through the wall:", [(r["ref"], r["outside_by_mm"], r["z"]) for r in through])


if __name__ == "__main__":
    main()
