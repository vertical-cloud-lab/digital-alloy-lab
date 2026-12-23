"""N1-debris-filter: the Westinghouse AM debris-filtering bottom nozzle (AMBN, Alloy 718, grade C) at the lower
end of a 17x17 PWR fuel assembly, on the lower core plate.

Anchor mesh: the nuclear-fission field thread's grade C reconstruction (PR 589, ``westinghouse-am-bottom-nozzle-
ambn-farley``: 214 x 214 x 70 mm, 17 x 17 cells at 12.6 mm, two filter layers, four legs). Around it, sized from
the public 17x17 lattice the field file cites (BEAVRS: rod pitch 12.598 mm, 9.50 mm rod OD, 12.04 mm guide-thimble
OD; AP1000 DCD Table 4.1-1: 8.426 in assembly width), grade B for those sizes: 264 fuel rods with their bottom end
plugs, 24 guide thimbles and the instrument tube, their thimble screws. Grade D: the bottom (protective) grid and
the first mixing grid, the lower core plate with four flow holes and two alignment pins per assembly, the
neighboring assemblies' nozzles (ghosted).
"""
import math

import lib
from lib import M

PART_ID = "N1-debris-filter"
TITLE = "Westinghouse AM debris-filtering bottom nozzle at the foot of a 17x17 PWR fuel assembly"
SYSTEM = ("lower end of a 17x17 PWR fuel assembly on the lower core plate: 264 rods, 24 guide thimbles and the "
          "instrument tube with thimble screws, bottom and first mixing grids, alignment pins, neighbors")
STL = (f"{lib.FIELD}/nuclear-fission/westinghouse-am-bottom-nozzle-ambn-farley/"
       "westinghouse-am-bottom-nozzle-ambn-farley.stl")
P = 0.012598           # rod pitch (BEAVRS)
ROD_R = 0.0095 / 2     # rod OD 9.50 mm (BEAVRS)
GT_R = 0.01204 / 2     # guide thimble OD (BEAVRS)
H_NOZ = 0.070          # nozzle height (field model)
W_ASM = 0.21402        # 8.426 in (AP1000 DCD Table 4.1-1)
SHOW_H = 0.62          # how much of the assembly is drawn above the nozzle (est.)
# standard 17x17 guide-thimble positions (row, col, 0-based), plus the center instrument tube
GT = [(2, 5), (2, 8), (2, 11), (3, 3), (3, 13), (5, 2), (5, 5), (5, 8), (5, 11), (5, 14), (8, 2), (8, 5), (8, 11),
      (8, 14), (11, 2), (11, 5), (11, 8), (11, 11), (11, 14), (13, 3), (13, 13), (14, 5), (14, 8), (14, 11)]
IT = (8, 8)


def xy(i, j):
    return ((j - 8) * P, (i - 8) * P)


def build():
    a = lib.Asm(PART_ID, TITLE)
    c = a.comp("core_plate", "Lower core plate, flow holes and alignment pins", role="context",
               explode=(0, 0, -0.10), order=0, grade="D")
    plate = lib.box("lcp", (0.75, 0.75, 0.05), M("ss316"), loc=(0, 0, -0.025), parent=c.root)
    for k, (x, y) in enumerate(((-0.05, -0.05), (0.05, -0.05), (-0.05, 0.05), (0.05, 0.05))):
        h = lib.cyl(f"lcp_hole{k}", 0.034, 0.08, None, loc=(x, y, -0.06), parent=c.root, seg=32)
        h.hide_render = True
        h.hide_viewport = True
        h["is_cutter"] = 1
        md = plate.modifiers.new(f"hole{k}", "BOOLEAN")
        md.operation = "DIFFERENCE"
        md.object = h
        md.solver = "EXACT"
    for k, (x, y) in enumerate(((-0.089, 0.089), (0.089, -0.089))):
        lib.cyl(f"pin{k}", 0.0062, 0.022, M("ss316"), loc=(x, y, 0.0), parent=c.root, seg=24)
        lib.cyl(f"pin_tip{k}", 0.0062, 0.008, M("ss316"), r2=0.003, loc=(x, y, 0.022), parent=c.root, seg=24)

    c = a.comp("neighbors", "Neighboring assemblies' nozzles (ghosted)", role="context", explode=(0, 0, 0),
               order=1, grade="D")
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            if dx == dy == 0 or (dx < 0 and dy < 0) or (dx == 0 and dy < 0) or (dx < 0 and dy == 0):
                continue
            pitch = W_ASM + 0.001
            lib.box(f"nb{dx}{dy}", (W_ASM, W_ASM, H_NOZ), M("in718"), loc=(dx * pitch, dy * pitch, H_NOZ / 2),
                    parent=c.root)

    rod = lib.lathe("rod_src", [(0, 0.0), (0.0025, 0.0), (ROD_R, 0.012), (ROD_R, SHOW_H), (0, SHOW_H)], M("zirc"),
                    seg=16, smooth_angle=40)
    thimble = lib.lathe("gt_src", [(0, 0.0), (GT_R, 0.0), (GT_R, SHOW_H + 0.02), (0, SHOW_H + 0.02)], M("zirc"),
                        seg=20, smooth_angle=40)
    screw = lib.lathe("ts_src", [(0, -0.002), (0.0065, -0.002), (0.0065, 0.004), (0.0035, 0.006), (0.0035, 0.02),
                                 (0, 0.02)], M("ss316"), seg=16)
    for o in (rod, thimble, screw):
        o.hide_render = True
        o.hide_viewport = True
        o["is_cutter"] = 1
    z_rod = H_NOZ + 0.012      # est.: rod bottoms a little above the nozzle (gap for growth)

    c = a.comp("thimbles", "24 guide thimbles and the instrument tube", role="occluder", explode=(0, 0, 0.30),
               order=2, grade="B", note="12.04 mm OD (BEAVRS)")
    for (i, j) in GT + [IT]:
        x, y = xy(i, j)
        lib.instance(thimble, f"gt{i}_{j}", loc=(x, y, H_NOZ - 0.004), parent=c.root)

    c = a.comp("screws", "Thimble screws", role="context", explode=(0, 0, -0.06), order=3, grade="D")
    for (i, j) in GT:
        x, y = xy(i, j)
        lib.instance(screw, f"ts{i}_{j}", loc=(x, y, 0.012), parent=c.root)

    c = a.comp("rods", "264 fuel rods (lower ends, bottom end plugs)", role="occluder", explode=(0, 0, 0.55),
               order=4, grade="B", note="pitch 12.598 mm, OD 9.50 mm (BEAVRS)")
    skip = set(GT) | {IT}
    for i in range(17):
        for j in range(17):
            if (i, j) in skip:
                continue
            x, y = xy(i, j)
            lib.instance(rod, f"rod{i}_{j}", loc=(x, y, z_rod), parent=c.root)

    c = a.comp("grids", "Bottom (protective) grid and first mixing grid", role="occluder", explode=(0, 0, 0.42),
               order=5, grade="D")
    for name, z0, hgt in (("p_grid", H_NOZ + 0.030, 0.035), ("mix_grid", H_NOZ + 0.40, 0.040)):
        for k in range(18):
            off = (k - 8.5) * P
            lib.box(f"{name}_x{k}", (17 * P, 0.0005, hgt), M("in718"), loc=(0, off, z0 + hgt / 2), parent=c.root)
            lib.box(f"{name}_y{k}", (0.0005, 17 * P, hgt), M("in718"), loc=(off, 0, z0 + hgt / 2), parent=c.root)

    c = a.comp("nozzle", "Printed Alloy 718 debris-filtering bottom nozzle (anchor)", role="anchor",
               explode=(0, 0, 0.16), order=6, grade="C", note="field thread's grade C reconstruction (PR 589)")
    lib.import_stl(STL, "ambn", M("in718"), parent=c.root, smooth_angle=30)
    return a


SHOTS = {
    "exploded": dict(az=-60, el=18, fill=0.92, lens=45, ghost=["neighbors"], anchor_az=-55, anchor_el=35),
    "assembly": dict(az0=-70, az1=-40, el0=22, el1=26, lens0=40, lens1=60, end_fill=0.75, end_az=-48, end_el=24,
                     always_ghost=["neighbors"], ghost_final=["rods", "thimbles", "grids"], end_orbit=10),
}
