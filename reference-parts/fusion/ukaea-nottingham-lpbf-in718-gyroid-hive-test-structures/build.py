"""UKAEA HIVE / University of Nottingham LPBF Inconel 718 heat-sink test structures with a gyroid lattice (E-029-03).

Four single-piece IN718 test structures, printed on a Renishaw AM 250 at the University of Nottingham, pressure tested
to 10 bar by UKAEA and run in HIVE (induction heating in vacuum, water cooled) with hydraulic and thermal tests:
E-029-01 (10 mm circular channel), -02 (10 x 60 x 10 mm gyroid, 1 x 6 x 1 cells), -03 (25 x 60 x 15 mm gyroid,
2.5 x 6 x 1.5 cells) and -04 (as -03 with the volume fraction graded 0.15 to 0.28). All gyroids are sheet ("matrix")
gyroids with a 0.215 volume fraction (S1). This model is E-029-03.
Grade B: the body, tile, pipe, transition, lattice and thermocouple dimensions are from S1's engineering drawings
(figs. 7.9-7.10) and text; the gyroid is a stair-stepped stand-in (_lib/tpms.py) and its phase is not known.
Run with the CadQuery env: python build.py
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
import refpart  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402
from tpms import gyroid_level_for_fraction, gyroid_sheet_layers  # noqa: E402

S = [
    Source("S1", "Thermofluid optimisation of additive manufacturing high heat flux components for fusion (PhD thesis), "
           "ch. 7 Lattices in fusion conditions", "University of Nottingham, with UKAEA", "2024",
           "https://repository.nottingham.ac.uk/handle/123456789/56410", "CC BY 4.0 (cited only)",
           "sec. 7.3.1: four structures E-029-01 to -04, overall 30 x 130 x 25 mm; body 30 x 70 x 20 mm with a 5 mm tall, "
           "30 mm diameter tile on top; pipes 30 mm long, 10 mm ID, 12.7 mm OD; lattices 10 x 60 x 10 mm (1 x 6 x 1 "
           "cells) and 25 x 60 x 15 mm (2.5 x 6 x 1.5 cells), gyroid matrix, volume fraction 0.215 (-04 graded 0.15 to "
           "0.28); four 2 mm thermocouple holes; figs. 7.9-7.10 engineering drawings (body 50 mm long between 10 mm "
           "tapered transitions; lattice walls 2.5 mm at the sides, 3 mm on top, 2 mm below; holes 15 mm deep, 5 and "
           "7.5 mm from the edges, in 3 mm sleeves); sec. 7.3.2: Renishaw AM 250, IN718, Renishaw parameters, solution "
           "anneal 1050 C for 6 h, EDM off the plate, pipes milled; sec. 7.4-7.6: 10 bar pressure test by UKAEA, HIVE "
           "hydraulic and induction-heating tests, water at 293 K, IR camera"),
    Source("S2", "Thermal-hydraulic CFD of TPMS lattice heat sinks for fusion high heat flux components (UKAEA "
           "preprint UKAEA-CCFE-PR(23)156; Appl. Therm. Eng. 236, 121572)", "University of Nottingham, UKAEA", "2024",
           "https://doi.org/10.1016/j.applthermaleng.2023.121572", "copyrighted, cited only",
           "the CFD study behind the lattice choice (gyroid matrix among the TPMS lattices examined)"),
]
d = {
    "body_w": Dim(30.0, "S1 fig. 7.9: body 30 mm wide", "+-0"),
    "body_l": Dim(50.0, "S1 fig. 7.9 top view: body 50 mm long between the transitions (S1 text gives 70 mm for the "
                        "body with its transitions)", "+-0"),
    "body_h": Dim(20.0, "S1 fig. 7.9: body 20 mm tall", "+-0"),
    "tile_d": Dim(30.0, "S1 sec. 7.3.1: 30 mm diameter circular tile on top", "+-0"),
    "tile_h": Dim(5.0, "S1 sec. 7.3.1 and fig. 7.9: tile 5 mm tall", "+-0"),
    "tr_len": Dim(10.0, "S1 fig. 7.10 top view: tapered transition from the body face to the pipe, about 10 mm long "
                        "(scaled from the drawing; 50 + 2 x (10 + 30) = 130 mm overall, as S1 states)", "+-1"),
    "pipe_l": Dim(30.0, "S1 sec. 7.3.1 and fig. 7.10: pipes 30 mm long", "+-0"),
    "pipe_id": Dim(10.0, "S1: pipe inner diameter 10 mm", "+-0"),
    "pipe_od": Dim(12.7, "S1: pipe outer diameter 12.7 mm", "+-0"),
    "lat_w": Dim(25.0, "S1 sec. 7.3.1: E-029-03 lattice 25 mm wide", "+-0"),
    "lat_h": Dim(15.0, "S1 sec. 7.3.1: E-029-03 lattice 15 mm tall", "+-0"),
    "lat_l": Dim(50.0, "S1 sec. 7.3.1 gives a 60 mm lattice, which runs into the transitions; modeled over the 50 mm "
                       "body only", "+10"),
    "wall_top": Dim(3.0, "S1 fig. 7.9b: 3 mm between the lattice and the tile", "+-0"),
    "wall_bot": Dim(2.0, "S1 fig. 7.9b: 2 mm below the lattice", "+-0"),
    "cell": Dim(10.0, "S1: 2.5 x 6 x 1.5 cells in 25 x 60 x 15 mm, so 10 mm cubic cells", "+-0"),
    "vf": Dim(0.215, "S1: gyroid matrix (sheet) volume fraction 0.215 (wall about 0.7 mm)", "+-0", unit="fraction"),
    "tc_d": Dim(2.0, "S1 sec. 7.3.1 and fig. 7.9: four 2 mm thermocouple holes", "+-0"),
    "tc_sleeve_d": Dim(3.0, "S1 fig. 7.9b: 3 mm sleeves around the holes where they pass into the lattice", "+-0.5"),
    "tc_depth": Dim(15.0, "S1 fig. 7.9: holes 15 mm deep from the bottom", "+-0"),
    "tc_x": Dim(7.5, "S1 fig. 7.9b: holes 7.5 mm from the long edges", "+-0"),
    "tc_y": Dim(5.0, "S1 fig. 7.9b: holes 5 mm from the short edges", "+-0"),
    "layer": Dim(0.5, "modeling step of the stair-stepped gyroid stand-in (not a property of the part)", "+-0"),
}
v = {k: x.value for k, x in d.items()}
BW, BL, BH = v["body_w"], v["body_l"], v["body_h"]
LW, LH, LL = v["lat_w"], v["lat_h"], v["lat_l"]
z_lat0 = v["wall_bot"]
z_lat1 = z_lat0 + LH
z_pipe = z_lat0 + LH / 2  # pipe axis at the lattice's mid-height
rp, ro = v["pipe_id"] / 2, v["pipe_od"] / 2
TL, PL = v["tr_len"], v["pipe_l"]

# body with the lattice cavity (open toward the transitions), tile on top
body = cq.Workplane("XY").box(BW, BL, BH, centered=(True, True, False))
body = body.cut(cq.Workplane("XY").box(LW, BL + 2, LH, centered=(True, True, False)).translate((0, 0, z_lat0)))
body = body.union(cq.Workplane("XY").workplane(offset=BH).circle(v["tile_d"] / 2).extrude(v["tile_h"]))


def end(sign):
    """Tapered transition (outer 30 x 20 rectangle to the 12.7 mm pipe; inner lattice rectangle to the 10 mm bore)
    and the straight pipe, at the +y (sign 1) or -y (sign -1) end."""
    y0 = sign * BL / 2
    wp = cq.Workplane("XZ")  # normal is -Y, so offsets go toward -y
    outer = (wp.workplane(offset=-y0).center(0, BH / 2).rect(BW, BH)
             .workplane(offset=-sign * TL).center(0, z_pipe - BH / 2).circle(ro).loft(combine=True))
    inner = (cq.Workplane("XZ").workplane(offset=-y0).center(0, z_pipe).rect(LW, LH)
             .workplane(offset=-sign * TL).circle(rp).loft(combine=True))
    y1 = y0 + sign * TL
    pipe = (cq.Workplane("XZ").workplane(offset=-(y1 if sign < 0 else y1 + PL)).center(0, z_pipe)
            .circle(ro).circle(rp).extrude(PL))
    return outer.cut(inner).union(pipe)


body = body.union(end(1)).union(end(-1))
# thermocouple holes from the bottom, in sleeves where they pass into the lattice
holes = [(sx * (BW / 2 - v["tc_x"]), sy * (BL / 2 - v["tc_y"])) for sx in (-1, 1) for sy in (-1, 1)]
rs = v["tc_sleeve_d"] / 2
for hx, hy in holes:
    sleeve = cq.Workplane("XY").workplane(offset=z_lat0).center(hx, hy).circle(rs).extrude(v["tc_depth"] + 0.5 - z_lat0)
    body = body.union(sleeve)
    body = body.cut(cq.Workplane("XY").center(hx, hy).circle(v["tc_d"] / 2).extrude(v["tc_depth"]))

cellsz = (v["cell"],) * 3
level = gyroid_level_for_fraction(v["vf"], cellsz)
keep = [(hx, hy, rs, z_lat0, v["tc_depth"] + 0.5) for hx, hy in holes]
gy = gyroid_sheet_layers((-LW / 2, LW / 2), (-LL / 2, LL / 2), (z_lat0, z_lat1), cellsz, level, dz=v["layer"],
                         res=0.1, spline=True, step=1.0, keepout=keep)
shape = cq.Workplane("XY").add(cq.Compound.makeCompound(list(body.vals()) + list(gy.Solids())))

# half section on the x = 0 plane, built directly (a boolean on the layered compound is too heavy): drop the +x half
half = cq.Workplane("XY").box(100, 300, 100).translate((50, 0, 0))
low_body = body.cut(half)
low_gy = gyroid_sheet_layers((-LW / 2, 0.0), (-LL / 2, LL / 2), (z_lat0, z_lat1), cellsz, level, dz=v["layer"],
                             res=0.1, spline=True, step=1.0, keepout=keep)
cut_shape = cq.Workplane("XY").add(cq.Compound.makeCompound(list(low_body.vals()) + list(low_gy.Solids())))
refpart._section = lambda _shape, _axis, _at=None: (cut_shape, (0, 0.0))

part = Part(
    slug="ukaea-nottingham-lpbf-in718-gyroid-hive-test-structures",
    name="UKAEA HIVE / University of Nottingham LPBF Inconel 718 heat-sink test structure with a gyroid lattice "
         "(E-029-03; 130 x 30 x 25 mm, pressure and HIVE tested)",
    catalog_id="ukaea-nottingham-lpbf-in718-gyroid-hive-test-structures", material="IN718", process="LPBF",
    grade="B",
    grade_reason="body, tile, transitions, pipes, lattice envelope, walls and thermocouple holes are from S1's "
                 "engineering drawings and text; the gyroid is a stair-stepped stand-in with an unknown phase, drawn over "
                 "the 50 mm body instead of S1's 60 mm.",
    sources=S, dims=d,
    plausible=["the gyroid's phase and its exact sheet surface (FLatt Pack's is smooth)", "the lattice stops at the "
               "body ends (S1's 60 mm lattice runs 5 mm into each transition)", "sleeve tops closed 0.5 mm above "
               "the holes"],
    pins_down=["overall 30 x 130 x 25 mm; body 30 x 70 x 20 mm including the transitions; 5 mm x 30 mm tile on top "
               "(S1)", "pipes 30 mm long, 10 mm ID, 12.7 mm OD (S1)",
               "E-029-03 gyroid matrix 25 x 60 x 15 mm, 2.5 x 6 x 1.5 cells, volume fraction 0.215 (S1)",
               "single piece in IN718 on a Renishaw AM 250; 10 bar pressure test; HIVE hydraulic and thermal tests "
               "(S1)"],
    still_guessed=["transition length (scaled from the drawing)", "sleeve wall thickness"],
    min_wall=0.7, min_hole=2.0, section_axis="x", section_at=0.0,
    method="IN718 body 30 x 50 x 20 mm with a 25 x 15 mm lattice cavity (2.5 mm side walls, 3 mm roof, 2 mm floor) "
           "and a 30 mm x 5 mm round tile on top; 10 mm tapered transitions lofted from the 30 x 20 mm face and the 25 "
           "x 15 mm cavity to the 12.7 / 10 mm pipes, which are 30 mm long. Sheet gyroid with 10 mm cubic cells at "
           "volume fraction 0.215 (wall about 0.7 mm) fills the cavity in 0.5 mm layers (`_lib/tpms.py`), leaving room "
           "for the four 3 mm thermocouple sleeves (2 mm holes, 15 mm deep from the bottom).",
    print_note="Does not fit FT-1 whole (130 mm long, 25 mm tall). A full-size 30 x 50 x 11 mm piece of the body is cut "
               "(print/): the 3 mm roof under the tile line and the top 8 mm of the gyroid with the side walls, open "
               "at both ends and at the bottom. Print it roof-down: 0.7 mm gyroid sheets in 10 mm cells, with the roof "
               "as the base. FT-1 prints AlSi10Mg and 316L, not IN718, so it tests the geometry only. The piece's mesh is not "
               "watertight where the sleeves meet the lattice; let the slicer repair it.",
    section_suggestion="a 30 x 50 x 11 mm piece: the roof and the top 8 mm of the gyroid, with the side walls",
    role="Single-piece printed heat-sink test articles for divertor-style high heat flux cooling: a gyroid lattice in "
         "place of a plain channel, tested in UKAEA's HIVE facility.",
    view=(1, -1, 0.8),
)
finish(part, shape, HERE, angtol=0.5)
