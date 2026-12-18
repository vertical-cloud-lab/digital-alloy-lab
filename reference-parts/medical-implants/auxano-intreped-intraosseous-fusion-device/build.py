"""Auxano Medical INTREPED Intraosseous Fusion Device, 9 x 15 mm (Ti-6Al-4V to ASTM F136 and F3001, FDA 510(k) K231649).
Reconstruction for issue 579 (grade B): diameter and length are stated (S1, GUDID 01-10915 in S2); the hollow core, fenestrations
and interrupted thread are described in S1 and sized here by estimate. Ring teeth stand in for the helical thread.
Run with the CadQuery env: python build.py (or python ../_lib/runbuild.py .)
"""
import math
import sys
from pathlib import Path

import cadquery as cq

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
from refpart import Dim, Part  # noqa: E402
import medlib  # noqa: E402

SLUG = HERE.name
S = medlib.sources_from_catalog(SLUG, used_for={"S1": "510(k) summary: hollow, fenestrated, interrupted thread, diameters and lengths, F136 and F3001",
                                                "S2": "GUDID record 01-10915, INTREPED 09x15 implant"})
d = {
    "D": Dim(9.0, "S1, S2 (stated): 9 mm diameter (09x15 implant)", "0"),
    "L": Dim(15.0, "S1, S2 (stated): 15 mm length (09x15 implant)", "0"),
    "thread_depth": Dim(0.9, "est.: thread depth", "+-0.3"),
    "pitch": Dim(2.0, "est.: thread pitch", "+-0.5"),
    "bore": Dim(4.8, "est.: hollow core for bone graft", "+-1"),
    "n_flutes": Dim(3, "est.: axial cuts that interrupt the thread", "+-1", unit="count"),
    "flute_w": Dim(1.6, "est.: width of each thread interruption", "+-0.5"),
    "fen_w": Dim(2.0, "est.: fenestration width", "+-0.5"),
    "fen_len": Dim(6.0, "est.: fenestration length along the axis", "+-2"),
    "n_fen": Dim(4, "est.: fenestrations around the wall", "+-2", unit="count"),
    "lead_chamfer": Dim(1.5, "est.: lead-in taper at the leading end", "+-0.5"),
}
D = {k: float(v.value) for k, v in d.items()}
R, L, p = D["D"] / 2, D["L"], D["pitch"]
r = R - D["thread_depth"]
rb = D["bore"] / 2
c = D["lead_chamfer"]
pts = [(rb, 0), (r - 0.4, 0), (r, c)]
z = c
while z + p < L - 1.0:
    pts += [(r, z + 0.2 * p), (R, z + 0.4 * p), (R, z + 0.6 * p), (r, z + 0.8 * p)]
    z += p
pts += [(r, L - 0.4), (rb + 0.4, L), (rb, L)]
body = cq.Workplane("XZ").polyline(pts).close().revolve(360, (0, 0, 0), (0, 1, 0))
for i in range(int(D["n_flutes"])):  # flat cuts through the teeth: the interrupted thread
    a = 360.0 * i / D["n_flutes"]
    cut = cq.Workplane("XY").box(D["flute_w"], 2 * (R - r) + 0.4, L + 2).translate((0, r + (R - r) / 2 + 0.2 + 0.4, L / 2))
    body = body.cut(cut.rotate((0, 0, 0), (0, 0, 1), a))
for i in range(int(D["n_fen"])):  # radial slots through the wall into the core
    a = 360.0 * i / D["n_fen"] + 45.0
    slot = (cq.Workplane("XZ").slot2D(D["fen_len"], D["fen_w"], angle=90).extrude(R + 1)
            .translate((0, 0, L / 2)).rotate((0, 0, 0), (0, 0, 1), a))
    body = body.cut(slot)
for a in (0.0, 180.0):  # drive notches in the trailing end
    body = body.cut(cq.Workplane("XY").box(1.4, R, 1.6).translate((0, rb + R / 2 - 0.6, L - 0.8)).rotate((0, 0, 0), (0, 0, 1), a + 60))
shape = body

part = Part(
    slug=SLUG, name="Auxano INTREPED Intraosseous Fusion Device, 9 x 15 mm (hollow, fenestrated, Ti-6Al-4V F3001)",
    catalog_id=SLUG, material="Ti-6Al-4V", process="additive manufacturing (ASTM F3001; process not named)", grade="B",
    grade_reason="the diameter and length are stated for this size; the thread, core and window sizes are estimates",
    sources=S, dims=d,
    plausible=["ring teeth for the helical thread, cut by three flats to interrupt it", "four slot windows into the hollow core",
               "two drive notches at the trailing end"],
    pins_down=["9 mm diameter, 15 mm length (S1, S2)", "hollow, fenestrated, interrupted external thread (S1)",
               "Ti-6Al-4V to ASTM F136 and F3001 (S1)"],
    still_guessed=["thread pitch, depth and form", "core diameter", "number, size and shape of the windows", "drive feature",
                   "which sizes are printed (S1 lists F136 and F3001)"],
    min_wall=1.0, min_hole=1.0, section_axis="x",
    method="A sawtooth profile around a hollow core revolved about the axis (ring teeth stand in for the helical thread), then three "
           "flats cut through the teeth, four slot windows through the wall and two drive notches in the trailing end.",
    print_note="{fit} Print it standing on its leading end; the thread teeth and window edges are near the smallest feature FT-1 resolves, so check them under a loupe.",
    section_suggestion="Half section along the axis through two windows.",
    role="A short hollow threaded titanium dowel screwed across a foot or ankle joint or fracture; bone graft packed inside grows out through the windows to fuse the bones.",
    view=(1, -1.3, 0.9),
)
medlib.finish_implant(part, shape, HERE, lattice=None, field_meta=medlib.field_meta(SLUG))
