"""STL files for the coupons in README.md and details.md (issue 445), ready to slice for the lab's H2D.

Each part sits on z = 0 in the orientation it should print in. Sizes are the coupon table's; the extras are noted.

    /tmp/venv312/bin/python desktop-lpbf/fast-track/printed/high-temp/coupons.py      # writes coupons/*.stl

  1 c1_cantilever_100x10x3.stl     cantilever strip, printed flat; clamp 20 mm, 50 g on the tip
  2 c2_tile_40x40x3_tc.stl         tile, printed lit face down; a 1.8 mm blind hole 2 mm deep from the back face takes
                                   a type K thermocouple bead, leaving a 1 mm skin under the lit face
  3 c3_bar_100x20x5_marks.stl      bar with two 0.4 mm V-grooves 80 mm apart across the top, for annealing shrinkage
    c3_cube_40.stl                 a 40 mm cube for shrinkage in z, as in Polymaker's PPS-GF20 TDS (which prints it at
                                   30 % infill; print it at 30 % so the numbers compare)
  4 c4_boss_m3_insert.stl          a 12 mm boss, 10 mm tall, on a 30 x 30 x 4 mm base: a 4.0 mm hole 7 mm deep for an
                                   M3 x 5.7 mm heat-set insert (check the insert maker's hole size before printing)
  5 c5_block_20x20x10.stl          block, 4.0 cm3: 5.0 g of PPS-CF at 1.26 g/cm3, 5.4 g of PPS-GF20 at 1.36, fully solid
  6 c6_strip_80x10x2_flat.stl      surface-resistance strip printed flat
    c6_strip_80x10x2_edge.stl      the same strip standing on its long edge (layers across its width)
  7 c7_tile_40x40x3_mount.stl      tile with two 3.4 mm holes 30 mm apart, to screw inside FT-0's box

Print settings come from the makers (details.md, sources/filaments-h2d.csv): Bambu PPS-CF on the left hotend only,
0.4 mm hardened nozzle, nozzle 310-340 C, bed 100-120 C, chamber 65 C, no AMS; Polymaker PPS-GF20 on a hardened
nozzle, 310-350 C, bed 80-90 C, fan off. Dry both first (Bambu: 110-120 C on the bed for 10-12 h).
"""
from __future__ import annotations

import pathlib

import cadquery as cq

OUT = pathlib.Path(__file__).resolve().parent / "coupons"


def box(x, y, z):
    return cq.Workplane("XY").box(x, y, z, centered=(True, True, False))


def cantilever():
    return box(100, 10, 3)


def tile_tc():
    # lit face on the bed (z = 0); the blind hole comes down from the back face (z = 3) to z = 1
    return box(40, 40, 3).faces(">Z").workplane().hole(1.8, 2.0)


def bar_marks():
    b = box(100, 20, 5)
    for x in (-40.0, 40.0):                       # 80 mm apart, 10 mm in from each end
        groove = (cq.Workplane("XZ").polyline([(x - 0.4, 5.0), (x + 0.4, 5.0), (x, 4.6)]).close()
                  .extrude(12, both=True))         # a V 0.8 mm wide, 0.4 mm deep, across the 20 mm width
        b = b.cut(groove)
    return b


def cube40():
    return box(40, 40, 40)


def boss_m3():
    base = box(30, 30, 4)
    boss = cq.Workplane("XY").workplane(offset=4).circle(6.0).extrude(10)
    part = base.union(boss)
    return part.faces(">Z").workplane().hole(4.0, 7.0)


def block():
    return box(20, 20, 10)


def strip_flat():
    return box(80, 10, 2)


def strip_edge():
    return box(80, 2, 10)


def tile_mount():
    return box(40, 40, 3).faces(">Z").workplane().pushPoints([(-15, 0), (15, 0)]).hole(3.4)


PARTS = {
    "c1_cantilever_100x10x3": cantilever,
    "c2_tile_40x40x3_tc": tile_tc,
    "c3_bar_100x20x5_marks": bar_marks,
    "c3_cube_40": cube40,
    "c4_boss_m3_insert": boss_m3,
    "c5_block_20x20x10": block,
    "c6_strip_80x10x2_flat": strip_flat,
    "c6_strip_80x10x2_edge": strip_edge,
    "c7_tile_40x40x3_mount": tile_mount,
}


def main():
    OUT.mkdir(exist_ok=True)
    for name, make in PARTS.items():
        shape = make()
        bb = shape.val().BoundingBox()
        assert abs(bb.zmin) < 1e-6, (name, bb.zmin)           # every part sits on the bed
        path = OUT / f"{name}.stl"
        cq.exporters.export(shape, str(path), tolerance=0.02, angularTolerance=0.1)
        print(f"{name:26s} {bb.xlen:6.1f} x {bb.ylen:5.1f} x {bb.zlen:5.1f} mm  {shape.val().Volume() / 1000:6.2f} cm3  "
              f"{path.stat().st_size / 1024:6.1f} kB")


if __name__ == "__main__":
    main()
