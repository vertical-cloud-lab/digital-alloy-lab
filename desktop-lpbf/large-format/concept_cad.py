"""Concept CAD for issue 441: the modular gantry bay and the rotary alternative.

    python desktop-lpbf/large-format/concept_cad.py          # builds both, writes out/cad/*.step and *.npz

Simple solids only (boxes, cylinders, prisms): enough to show the layout, the sizes and how the parts relate.
Every size is a concept estimate, chosen to match the timing model (machines.csv: 400 mm fields, 8 heads,
150 mm head bodies), the frame FEA (gantry_modal.py: a 2 m steel box bridge 250 x 350 mm, about 0.6 m above
the X carriages) and the powder study (powder_gas.py: 1.5 mm printed walls 15 mm off the part).

Coordinates (mm): X along the rails, Y along the bridge, Z up; Z = 0 is the floor and the current layer.
The renders are made by concept_render.py from the .npz meshes.
"""

import json
import math
from pathlib import Path

import cadquery as cq
import numpy as np

HERE = Path(__file__).resolve().parent
OUT = HERE / "out" / "cad"

COL = {  # name -> (rgb hex, opacity)
    "floor": ("#c9c6bf", 1.0), "pit": ("#a9a59c", 0.35), "plate": ("#8d949b", 1.0), "lift": ("#5e6670", 1.0),
    "rail_beam": ("#4f5b66", 1.0), "rail": ("#2b2f33", 1.0), "scale": ("#d9b44a", 1.0),
    "carriage": ("#3d6fa3", 1.0), "column": ("#3d6fa3", 1.0), "bridge": ("#3d6fa3", 1.0),
    "head": ("#e0e3e6", 1.0), "head_carriage": ("#2b2f33", 1.0), "lens": ("#222222", 1.0), "camera": ("#111111", 1.0),
    "shroud": ("#7fb8e6", 0.28), "manifold": ("#5a8fc0", 1.0),
    "hopper": ("#c48a3a", 1.0), "roller": ("#7a7f85", 1.0), "leveler": ("#7a7f85", 1.0),
    "profilometer": ("#2f8f5b", 1.0), "laser_line": ("#d62828", 1.0),
    "part": ("#3a3d41", 1.0), "wall": ("#b7bcc2", 1.0), "powder": ("#d8c9a3", 1.0),
    "fiducial": ("#f2f2f2", 1.0), "fiducial_dot": ("#111111", 1.0),
    "frame": ("#9aa3ab", 1.0), "panel": ("#cfe3f2", 0.10), "ghost": ("#3d6fa3", 0.18), "beam": ("#d62828", 0.16),
    "turntable": ("#5e6670", 1.0), "post": ("#3d6fa3", 1.0), "arm": ("#3d6fa3", 1.0),
}


def box(x0, x1, y0, y1, z0, z1):
    return cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))


def cyl_z(cx, cy, z0, z1, r):
    return cq.Workplane("XY").circle(r).extrude(z1 - z0).translate((cx, cy, z0))


def cyl_y(cx, cz, y0, y1, r):
    return cq.Workplane("XZ").circle(r).extrude(-(y1 - y0)).translate((cx, y0, cz))


def ring(cx, cy, z0, z1, r_in, r_out):
    return cq.Workplane("XY").circle(r_out).circle(r_in).extrude(z1 - z0).translate((cx, cy, z0))


def sector_ring(r_in, r_out, a0, a1, z0, z1):
    """Annular sector from angle a0 to a1 (degrees), built from a polygon."""
    n = max(8, int(abs(a1 - a0) / 3))
    outer = [(r_out * math.cos(math.radians(a0 + (a1 - a0) * i / n)), r_out * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]
    inner = [(r_in * math.cos(math.radians(a1 - (a1 - a0) * i / n)), r_in * math.sin(math.radians(a1 - (a1 - a0) * i / n))) for i in range(n + 1)]
    return cq.Workplane("XY").polyline(outer + inner).close().extrude(z1 - z0).translate((0, 0, z0))


def hopper(xc, y0, y1, z0, z1, top_w, bot_w):
    pts = [(xc - bot_w / 2, z0), (xc + bot_w / 2, z0), (xc + top_w / 2, z1), (xc - top_w / 2, z1)]
    return cq.Workplane("XZ").polyline(pts).close().extrude(-(y1 - y0)).translate((0, y0, 0))


class Model:
    def __init__(self, name):
        self.name, self.parts = name, []

    def add(self, label, kind, wp):
        self.parts.append((label, kind, wp))

    def export(self):
        OUT.mkdir(parents=True, exist_ok=True)
        asm = cq.Assembly(name=self.name)
        meshes, meta = {}, []
        for i, (label, kind, wp) in enumerate(self.parts):
            col, op = COL[kind]
            rgb = tuple(int(col[k:k + 2], 16) / 255 for k in (1, 3, 5))
            asm.add(wp, name=f"{i:03d}_{label}", color=cq.Color(*rgb, op))
            v, f = [], []
            for s in wp.vals():
                vs, fs = s.tessellate(0.8, 0.3)
                off = len(v)
                v += [(p.x, p.y, p.z) for p in vs]
                f += [(a + off, b + off, c + off) for a, b, c in fs]
            meshes[f"v{i}"] = np.asarray(v, np.float32)
            meshes[f"f{i}"] = np.asarray(f, np.int32)
            meta.append({"i": i, "label": label, "kind": kind, "color": col, "opacity": op})
        asm.save(str(OUT / f"{self.name}.step"))
        np.savez_compressed(OUT / f"{self.name}.npz", **meshes)
        json.dump(meta, open(OUT / f"{self.name}_parts.json", "w"), indent=0)
        print(f"{self.name}: {len(self.parts)} parts")


# ------------------------------------------------------------------------------------------ gantry bay
def gantry_bay():
    m = Model("gantry_bay")
    n_mod, L = 3, 1000.0          # bed modules along X, each 1.0 m x 2.0 m
    W = 2000.0
    drop = 300.0                  # modules 0 and 1 lowered by the build so far
    pit_d = 1500.0
    # floor slab with the pit opening, pit floor and walls
    slab = box(-1200, n_mod * L + 2500, -1700, 1700, -pit_d - 100, 0).cut(
        box(-20, n_mod * L + 20, -W / 2 - 40, W / 2 + 40, -pit_d, 10))
    m.add("floor and pit (concrete)", "floor", slab)
    # bed modules: plate on a platform, on four screw jacks; modules 0-1 ganged and lowered
    for i in range(n_mod):
        x0, x1 = i * L + 5, (i + 1) * L - 5
        dz = drop if i < 2 else 0.0
        m.add(f"build plate {i + 1}", "plate", box(x0, x1, -W / 2, W / 2, -dz - 60, -dz))
        m.add(f"module platform {i + 1}", "lift", box(x0 + 40, x1 - 40, -W / 2 + 40, W / 2 - 40, -dz - 200, -dz - 60))
        for sx in (x0 + 150, x1 - 150):
            for sy in (-W / 2 + 200, W / 2 - 200):
                m.add(f"screw jack {i + 1}", "lift", cyl_z(sx, sy, -pit_d, -dz - 200, 45))
    # the part: a 1.6 m ring (30 mm wall, flanged foot) in printed containment walls with powder between
    cx, cy, R = 1000.0, 0.0, 800.0
    m.add("ring part", "part", ring(cx, cy, -drop, 0, R - 30, R))
    m.add("ring flange", "part", ring(cx, cy, -drop, -drop + 14, R - 30, R + 45))
    m.add("printed wall, outer", "wall", ring(cx, cy, -drop, 0, R + 60, R + 61.5))
    m.add("printed wall, inner", "wall", ring(cx, cy, -drop, 0, R - 30 - 16.5, R - 30 - 15))
    m.add("powder, outer", "powder", ring(cx, cy, -drop, -1.0, R, R + 60))
    m.add("powder, inner", "powder", ring(cx, cy, -drop, -1.0, R - 30 - 15, R - 30))
    # rail beams (1 m modules), guide rails and linear scales
    for side in (-1, 1):
        yb = side * 1250.0
        for k in range(-1, n_mod + 1):
            m.add("rail beam module", "rail_beam", box(k * L + 2, (k + 1) * L - 2, yb - 100, yb + 100, 0, 200))
        m.add("X guide rail", "rail", box(-L, (n_mod + 1) * L, yb - 18, yb + 18, 200, 230))
        m.add("X linear scale", "scale", box(-L, (n_mod + 1) * L, yb - side * 60 - 6, yb - side * 60 + 6, 200, 203))
    # fiducial rails on the pit rim: targets every 250 mm
    for side in (-1, 1):
        for k in range(int(n_mod * L / 250) + 1):
            x = k * 250.0
            m.add("fiducial target", "fiducial", cyl_z(x, side * (W / 2 + 90), 0, 4, 14))
            m.add("fiducial dot", "fiducial_dot", cyl_z(x, side * (W / 2 + 90), 4, 4.6, 4))
    # the portal at mid-pass
    xg = 1350.0
    for side in (-1, 1):
        yb = side * 1250.0
        m.add("X carriage", "carriage", box(xg - 200, xg + 200, yb - 130, yb + 130, 230, 320))
        m.add("column", "column", box(xg - 125, xg + 125, yb - 125, yb + 125, 320, 750))
    m.add("bridge (steel box 250 x 350)", "bridge", box(xg - 125, xg + 125, -1375, 1375, 750, 1100))
    m.add("head guide rail", "rail", box(xg - 145, xg - 125, -1150, 1150, 1000, 1030))
    xh = xg - 290.0  # head optical axis (in front of the bridge)
    for k in range(8):
        y = -875.0 + 250.0 * k
        m.add("head carriage", "head_carriage", box(xg - 175, xg - 145, y - 95, y + 95, 830, 1080))
        m.add("galvo head", "head", box(xh - 110, xg - 175, y - 75, y + 75, 600, 860))
        m.add("scan lens and window", "lens", cyl_z(xh, y, 540, 600, 55))
        m.add("fiducial camera", "camera", cyl_z(xh - 95, y + 50, 560, 600, 14))
    yk = -875.0 + 250.0 * 5
    field = (cq.Workplane("XY").workplane(offset=1.0).rect(400, 400).workplane(offset=539.0).rect(20, 20)
             .loft(combine=True).translate((xh, yk, 0)))
    m.add("scan field of one head (400 mm)", "beam", field)
    # traveling gas shroud (one long hood under the heads), inlet and outlet manifolds
    fx0, fx1 = xh - 200, xh + 200
    hood = box(fx0 - 40, fx1 + 40, -1080, 1080, 25, 130).cut(box(fx0 - 30, fx1 + 30, -1070, 1070, 20, 120))
    m.add("traveling gas shroud", "shroud", hood)
    m.add("argon inlet manifold", "manifold", cyl_y(fx0 - 70, 75, -1080, 1080, 32))
    m.add("argon outlet manifold", "manifold", cyl_y(fx1 + 75, 80, -1080, 1080, 42))
    # ahead of the fields (the gantry moves +X): profilometer, leveler, doser
    xp, xl, xd = xg + 175, xg + 250, xg + 340
    m.add("profilometer bar", "profilometer", box(xp - 30, xp + 30, -1100, 1100, 300, 360))
    for k in range(6):
        y = -900.0 + 360.0 * k
        m.add("line profilometer", "profilometer", box(xp - 30, xp + 30, y - 45, y + 45, 160, 300))
    m.add("profilometer laser line", "laser_line", box(xp + 40, xp + 44, -1050, 1050, 0.2, 1.2))
    m.add("leveling roller", "roller", cyl_y(xl, 25, -1060, 1060, 25))
    m.add("leveler arms", "leveler", box(xl - 15, xl + 15, -1110, -1060, 25, 330).union(box(xl - 15, xl + 15, 1060, 1110, 25, 330)))
    m.add("slot doser hopper", "hopper", hopper(xd, -1060, 1060, 140, 420, 170, 50))
    m.add("fluted feed roller", "roller", cyl_y(xd, 115, -1060, 1060, 24))
    m.add("tool bar", "bridge", box(xg + 125, xd + 90, -1150, 1150, 420, 470))
    # light enclosure: tube frame and thin panels
    ex0, ex1, ey, ez = -1100.0, n_mod * L + 1100, 1600.0, 1500.0
    t = 40.0
    for x in (ex0, ex1 - t):
        for y in (-ey, ey - t):
            m.add("enclosure post", "frame", box(x, x + t, y, y + t, 0, ez))
    for y in (-ey, ey - t):
        m.add("enclosure top rail", "frame", box(ex0, ex1, y, y + t, ez - t, ez))
    for x in (ex0, ex1 - t):
        m.add("enclosure top rail", "frame", box(x, x + t, -ey, ey, ez - t, ez))
    m.add("enclosure panel", "panel", box(ex0, ex1, ey - 6, ey, 0, ez))
    m.add("enclosure panel", "panel", box(ex0, ex1, -ey, -ey + 6, 0, ez))
    m.add("enclosure roof", "panel", box(ex0, ex1, -ey, ey, ez, ez + 6))
    # the next module, ghosted, to show the bay extends by bolting on rail beams and a bed module
    m.add("next bed module (ghost)", "ghost", box(n_mod * L + 1300, n_mod * L + 2300, -W / 2, W / 2, -60, 0))
    for side in (-1, 1):
        m.add("next rail module (ghost)", "ghost", box(n_mod * L + 1300, n_mod * L + 2300, side * 1250 - 100, side * 1250 + 100, 0, 200))
    m.export()
    return {"bed_mm": [n_mod * L, W], "bridge_span_mm": 2750, "heads": 8, "field_mm": 400, "head_pitch_mm": 250,
            "bridge_above_carriage_mm": 600, "working_distance_mm": 540, "enclosure_mm": [ex1 - ex0, 2 * ey, ez]}


# ------------------------------------------------------------------------------------------ rotary
def rotary():
    m = Model("rotary_bed")
    r_in, r_out = 500.0, 1200.0
    drop = 300.0
    pit_d = 1500.0
    slab = box(-1900, 1900, -1900, 1900, -pit_d - 100, 0).cut(cyl_z(0, 0, -pit_d, 10, r_out + 60))
    m.add("floor and pit (concrete)", "floor", slab)
    m.add("annular build plate", "plate", ring(0, 0, -drop - 60, -drop, r_in, r_out))
    m.add("turntable (slewing ring)", "turntable", ring(0, 0, -drop - 180, -drop - 60, r_in + 100, r_out - 100))
    for a in range(0, 360, 60):
        x, y = 850 * math.cos(math.radians(a)), 850 * math.sin(math.radians(a))
        m.add("helical lift", "lift", cyl_z(x, y, -pit_d, -drop - 180, 50))
    m.add("inner wall", "wall", ring(0, 0, -drop, 0, r_in - 6, r_in))
    m.add("outer wall", "wall", ring(0, 0, -drop, 0, r_out, r_out + 6))
    R = 1000.0
    m.add("ring part", "part", ring(0, 0, -drop, 0, R - 50, R))
    m.add("powder", "powder", ring(0, 0, -drop, -1.0, r_in, R - 50))
    m.add("powder", "powder", ring(0, 0, -drop, -1.0, R, r_out))
    # central post and four arms carrying two fixed heads each
    m.add("central post", "post", cyl_z(0, 0, -pit_d, 1150, 160))
    heads_r = (700.0, 1000.0)
    for a in (0, 90, 180, 270):
        arm = box(0, r_out + 150, -100, 100, 950, 1150).rotate((0, 0, 0), (0, 0, 1), a)
        m.add("arm", "arm", arm)
        for r in heads_r:
            hb = box(r - 110, r + 110, -75, 75, 600, 950).rotate((0, 0, 0), (0, 0, 1), a)
            m.add("fixed galvo head", "head", hb)
            x, y = r * math.cos(math.radians(a)), r * math.sin(math.radians(a))
            m.add("scan lens and window", "lens", cyl_z(x, y, 540, 600, 55))
        hood = (box(r_in + 20, r_out - 20, -260, 260, 25, 130).cut(box(r_in + 30, r_out - 30, -250, 250, 20, 120))
                .rotate((0, 0, 0), (0, 0, 1), a))
        m.add("gas shroud", "shroud", hood)
    # doser + leveler station at 225 deg, profilometer at 245 deg; the bed turns +theta, so a point passes the doser,
    # the profilometer, then the heads at 270, 0, 90 and 180 deg
    for a, kind in ((225, "doser"), (245, "profilometer")):
        if kind == "doser":
            hop = (cq.Workplane("YZ").polyline([(-25, 140), (25, 140), (85, 420), (-85, 420)]).close()
                   .extrude(r_out - r_in - 40).translate((r_in + 20, 0, 0)).rotate((0, 0, 0), (0, 0, 1), a))
            m.add("slot doser hopper", "hopper", hop)
            rol = cq.Workplane("YZ").circle(25).extrude(r_out - r_in - 40).translate((r_in + 20, -90, 25)).rotate((0, 0, 0), (0, 0, 1), a)
            m.add("leveling roller (conical)", "roller", rol)
            bar = box(0, r_out + 150, -60, 60, 420, 480).rotate((0, 0, 0), (0, 0, 1), a)
            m.add("station arm", "arm", bar)
        else:
            m.add("profilometer bar", "profilometer", box(r_in, r_out, -30, 30, 160, 360).rotate((0, 0, 0), (0, 0, 1), a))
            m.add("profilometer laser line", "laser_line", box(r_in + 20, r_out - 20, -2, 2, 0.2, 1.2).rotate((0, 0, 0), (0, 0, 1), a - 1.5))
            m.add("station arm", "arm", box(0, r_out + 150, -50, 50, 360, 420).rotate((0, 0, 0), (0, 0, 1), a))
    # fiducials on the turntable rim
    for k in range(24):
        a = math.radians(k * 15)
        m.add("fiducial target", "fiducial", cyl_z((r_out + 35) * math.cos(a), (r_out + 35) * math.sin(a), 0, 4, 14))
    m.export()
    return {"annulus_mm": [2 * r_in, 2 * r_out], "heads": 8, "field_mm": 400}


if __name__ == "__main__":
    info = {"gantry_bay": gantry_bay(), "rotary_bed": rotary()}
    json.dump(info, open(OUT / "concept_cad.json", "w"), indent=1)
    print(json.dumps(info))
