"""Drawings of the BYU-built recoater's made parts: a DXF profile of each (for the mill's CAM or the ShopSabre), a STEP
of each in its own frame, and PNG sheets with the outlines, overall sizes and hole tables.

Each part is taken from byu_recoater.py with the carriage at the travel's center (hx = X0), moved to its own frame
(its lower-left corner at the origin, the view's plane as XY) and cut at the middle of its thickness for the DXF.
Tolerances and finishes are in ../README.md's drawing notes; these sheets give geometry only.

Run (CadQuery 2.8):  python drawings.py [sfu1204]  ->  drawings/*.dxf, drawings/*.step, ../out/drawings_*.png
"""
from __future__ import annotations

import math
import pathlib
import sys

import cadquery as cq
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import byu_recoater as B  # noqa: E402

OUT = HERE / "drawings"
PNG = HERE.parent / "out"
V = cq.Vector
INK, INK2 = "#1f1f1f", "#5c5c5c"


def to_view(shape, view):
    """Move a part so the chosen view's plane is XY, looking down -Z, with its bounding box's corner at the origin.
    view: 'top' (XY as is), 'front' (XZ seen from -y), 'side' (YZ seen from -x)."""
    s = shape
    if view == "front":                                  # seen from the bed (-y): x to the right, z up
        s = s.rotate(V(0, 0, 0), V(1, 0, 0), -90)
    elif view == "side":                                 # seen from +x: y to the right, z up
        s = s.rotate(V(0, 0, 0), V(0, 0, 1), -90).rotate(V(0, 0, 0), V(1, 0, 0), -90)
    bb = s.BoundingBox()
    return s.translate(V(-bb.xmin, -bb.ymin, -bb.zmin))


def section_at(s, z):
    """The part's section by the plane at height z (a compound of faces)."""
    vals = cq.Workplane("XY").add(s).section(z).vals()
    return cq.Compound.makeCompound(vals)


def mid_section(s, code):
    """The profile for the DXF: at mid-thickness, or for the motor plate through the plate itself (not its standoffs)."""
    bb = s.BoundingBox()
    if bb.zlen <= 0.2:
        return s
    if code in ("MK-48m", "MK-48"):                      # the plate, or the housing's cut face through its axis
        off = 3.0 if code == "MK-48m" else 0.05
        a, b = section_at(s, bb.zmin + off), section_at(s, bb.zmax - off)
        return a if sum(f.Area() for f in a.Faces()) > sum(f.Area() for f in b.Faces()) else b
    return section_at(s, (bb.zmin + bb.zmax) / 2)


def edges_xy(face_shape, n=40):
    segs = []
    for e in face_shape.Edges():
        try:
            pts = [e.positionAt(t / n) for t in range(n + 1)] if e.geomType() != "LINE" else [e.startPoint(), e.endPoint()]
        except Exception:
            continue
        segs.append(([p.x for p in pts], [p.y for p in pts]))
    return segs


def holes_of(face_shape):
    """Circular edges of the section: (x, y, diameter)."""
    out = []
    for e in face_shape.Edges():
        if e.geomType() == "CIRCLE":
            c = e.Center()
            r = e.radius()
            out.append((round(c.x, 2), round(c.y, 2), round(2 * r, 2)))
    return sorted(set(out))


def openings(face_shape):
    """Holes and slots in the section: its faces' inner loops (a slot counts once; holes_of() sees only circles)."""
    return sum(len(f.innerWires()) for f in face_shape.Faces())


PARTS = []   # (code, name, material, qty, view, shape builder, note)


def register():
    hx = B.X0
    fixed = {p.name: p for p in B.fixed_parts()}
    mov = {p.name: p for p in B.moving_parts(hx, "t3")}
    mov40 = {p.name: p for p in B.moving_parts(hx, "d40")}

    def pick(d, prefix):
        for k, p in d.items():
            if k.startswith(prefix):
                return p.shape
        raise KeyError(prefix)

    PARTS[:] = [
        ("MK-40", "Base plate", "6061-T651, 1/4 in.", 1, "top", pick(fixed, "Base plate"),
         "M5 counterbored to the deck (new tapped holes in MK-01); M4 up into the rail plate"),
        ("MK-41", "Rail plate", "416 stainless, 10 mm", 1, "front", pick(fixed, "Rail plate"),
         "two 1 mm rail shoulders on the back face, ground or fly-cut flat to 0.01 mm; M3 x 8 deep for the rails"),
        ("MK-42a", "End plate, left", "6061-T651, 10 mm", 1, "side", pick(fixed, "End plate, left"),
         "screw clearance; M4 from the rail plate; FKM bumper bonded-free (pressed into a pocket)"),
        ("MK-42b", "End plate, right", "6061-T651, 10 mm", 1, "side", pick(fixed, "End plate, right"),
         f"bore for the floating {B.BRG['name']}-2Z bearing, H7, with a circlip groove"),
        ("MK-43", "Carriage: plate and top flange", "6061-T651 block, 35 x 60 x 70", 1, "front", pick(mov, "Carriage:"),
         "M3 to the blocks (8), M4 to the nut block (4); the top flange carries the pin grooves and magnet pockets"),
        ("MK-43t", "Carriage top flange (top view)", "(as MK-43)", 0, "top",
         pick(mov, "Carriage:").intersect(B.box(-200, 200, -200, 400, B.MOUNT_Z[0] - 0.01, B.MOUNT_Z[1] + 0.01)),
         "three pairs of Ø4 pin grooves (half depth, radial, 120° apart on R11); two Ø16.5 magnet pockets 3.5 deep, M4 through"),
        ("MK-44", "Nut block", "6061-T651", 1, "side", pick(mov, "Nut block"),
         f"bore for the {B.SCREW_OPTION.upper()} nut, H7; 4 tapped holes on the flange's circle; M4 from the carriage"),
        ("MK-44b", "Sensor holder bar", "304, 8 x 10 bar", 1, "front", pick(fixed, "Sensor holder bar"),
         "two M8 x 1 tapped holes along y, each with a slit and an M3 clamp screw; M4 into each end plate"),
        ("MK-46", "Arm, T3 (foot, riser, arm, gusset)", "6061-T651 block, 40 x 80 x 75", 1, "side", pick(mov, "Arm, T3"),
         "three Ø6 ball seats (press fit) and two striker pockets under the foot; hopper screws at the front as MK-28"),
        ("MK-47", "Arm, Ø40 (foot and arm)", "6061-T651, 8 mm", 1, "top", pick(mov40, "Arm, Ø40"),
         "as MK-46's foot; hopper screws at the front as MK-08"),
        ("MK-48", "Wall seal housing (section through the axis)", "303 round bar, Ø3 in.", 1, "front",
         pick(fixed, "Wall seal housing").intersect(B.box(-400, 400, B.SCREW_Y - 0.01, 400, -400, 400)),
         "lathe: bores for 2 x 6000-2Z and 2 x 10x22x7 FKM seals; M36 x 1.5 thread; face O-ring groove for 2-030"),
        ("MK-48m", "Motor plate", "6061-T651, 6 mm", 1, "side", pick(fixed, "Motor plate"),
         "NEMA 17 pilot and M3 slots (belt tension); 4 standoffs M4 to the housing's flange"),
        ("MK-49a", "Top cover, front half", "304, 0.8 mm (0.032 in.)", 1, "top", pick(fixed, "Top cover, front"),
         "flat strip; held by M3 into the rail plate's top"),
        ("MK-49b", "Top cover, back half and back wall", "304, 0.8 mm", 1, "side", pick(fixed, "Top cover, back"),
         "one 90° bend; PTFE lip clamped under its front edge"),
    ]


def sheet(rows, fname, title):
    n = len(rows)
    cols = 2
    nrow = math.ceil(n / cols)
    fig, axs = plt.subplots(nrow, cols, figsize=(13, 4.3 * nrow), dpi=130)
    axs = axs.ravel() if n > 1 else [axs]
    for ax, (code, name, mat, qty, view, shape, note) in zip(axs, rows):
        s = to_view(shape, view)
        bb = s.BoundingBox()
        sec = mid_section(s, code)
        for xs, ys in edges_xy(section_at(s, bb.zmax - 0.05) if bb.zlen > 0.2 else s):
            ax.plot(xs, ys, color="#bbbbbb", lw=0.6)
        for xs, ys in edges_xy(sec):
            ax.plot(xs, ys, color=INK, lw=0.9)
        ax.set_aspect("equal")
        ax.set_xlim(-8, bb.xlen + 8)
        ax.set_ylim(-14, bb.ylen + 6)
        ax.axis("off")
        ax.annotate("", (0, -6), (bb.xlen, -6), arrowprops=dict(arrowstyle="<->", color=INK2, lw=0.6))
        ax.text(bb.xlen / 2, -11, f"{bb.xlen:.1f}", ha="center", fontsize=7, color=INK2)
        ax.annotate("", (-4, 0), (-4, bb.ylen), arrowprops=dict(arrowstyle="<->", color=INK2, lw=0.6))
        ax.text(-6, bb.ylen / 2, f"{bb.ylen:.1f}", ha="right", va="center", fontsize=7, color=INK2, rotation=90)
        hl = holes_of(sec)
        htxt = ""
        if hl:
            by_d = {}
            for x, y, d in hl:
                by_d.setdefault(d, []).append((x, y))
            htxt = "; ".join(f"Ø{d:g} x{len(v)}" for d, v in sorted(by_d.items()))
        ax.set_title(f"{code}  {name}  ({mat}{', qty ' + str(qty) if qty else ''})\n"
                     f"{view} view; thickness {bb.zlen:.2f} mm. Holes: {htxt or 'none in this section'}\n{note}",
                     fontsize=7, color=INK, loc="left")
    for ax in axs[n:]:
        ax.axis("off")
    fig.suptitle(title, fontsize=10, color=INK, x=0.01, ha="left")
    fig.tight_layout()
    fig.savefig(PNG / fname, facecolor="white")
    plt.close(fig)


def export():
    OUT.mkdir(exist_ok=True)
    rows = []
    for code, name, mat, qty, view, shape, note in PARTS:
        s = to_view(shape, view)
        bb = s.BoundingBox()
        slug = code.lower()
        if qty:
            cq.exporters.export(s, str(OUT / f"{slug}.step"))
        try:
            sec = mid_section(s, code)
            cq.exporters.export(cq.Workplane("XY").add(sec), str(OUT / f"{slug}_{view}.dxf"))
        except Exception as e:  # noqa: BLE001
            print("dxf failed", code, e)
        rows.append((code, name, mat, qty, view, f"{bb.xlen:.1f} x {bb.ylen:.1f} x {bb.zlen:.2f}",
                     openings(mid_section(s, code))))
    L = ["# Made parts: drawing index", "",
         f"Written by `drawings.py` ({B.SCREW_OPTION.upper()} layout). Sizes are the part's bounding box in its own view "
         "frame (mm). DXF: the profile at mid-thickness. STEP: the part in that frame.", "",
         "| code | part | material | qty | view | size (mm) | holes and slots in the profile |", "|---|---|---|---:|---|---|---:|"]
    for r in rows:
        L.append("| " + " | ".join(str(v) for v in r) + " |")
    (OUT / "README.md").write_text("\n".join(L) + "\n")


if __name__ == "__main__":
    if len(sys.argv) > 1:
        B.use_screw(sys.argv[1])
    register()
    export()
    half = len(PARTS) // 2
    sheet(PARTS[:half], "drawings_1.png", "BYU-built recoater: made parts, sheet 1 (frame, carriage, nut block)")
    sheet(PARTS[half:], "drawings_2.png", "BYU-built recoater: made parts, sheet 2 (sensors, arms, wall seal, covers)")
    print("wrote", OUT, PNG / "drawings_1.png", PNG / "drawings_2.png")
