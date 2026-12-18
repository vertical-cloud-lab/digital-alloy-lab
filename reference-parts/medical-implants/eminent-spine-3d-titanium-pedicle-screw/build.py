"""Eminent Spine 3D Titanium polyaxial pedicle screw, 6.5 x 45 mm (Ti6Al4V ELI per ASTM F3001; FDA 510(k) K241663).
Reconstruction for issue 579, grade B: 6.5 mm and 45 mm are among the stated screw sizes (S1), which says cannulated
polyaxial screws. Thread form, head and cannula are plausible.
Run with the CadQuery env: python build.py (or python ../_lib/runbuild.py <slug>)
"""
import sys
from pathlib import Path

import cadquery as cq

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
from refpart import Dim, Part  # noqa: E402
import medlib  # noqa: E402

SLUG = HERE.name
S = medlib.sources_from_catalog(SLUG)
d = {
    "d": Dim(6.5, "S1 (stated sizes 6.0-8.0 mm; 6.5 chosen)", "exact"),
    "L": Dim(45, "S1 (stated 40-60 mm in 5 mm steps; 45 chosen)", "exact"),
    "pitch": Dim(2.6, "est.: thread pitch", "+-0.5"),
    "tip": Dim(5.0, "est.: tapered tip length", "+-2"),
    "cannula": Dim(2.4, "est.: guidewire cannula", "+-0.4"),
    "fen_n": Dim(0, "est.: cross fenestrations near the tip", "+-2", unit="count"),
    "fen_d": Dim(1.8, "est.", "+-0.4"),
    "head_d": Dim(8.0, "est.: spherical head that seats in the polyaxial tulip", "+-1"),
    "neck_d": Dim(4.5, "est.", "+-0.5"),
    "drive_af": Dim(3.5, "est.: hex drive across flats", "+-0.5"),
}
D = {k: float(v.value) for k, v in d.items()}
shaft = medlib.threaded_si_screw(D["d"], D["L"], pitch=D["pitch"], tip_len=D["tip"], cannula_d=0.0, drive_af=0.0,
                                 fen_d=D["fen_d"], fen_count=int(D["fen_n"]))
z0 = D["L"] - 1.0
neck = cq.Workplane("XY").circle(D["neck_d"] / 2).extrude(2.5).translate((0, 0, z0))
head = cq.Workplane("XY").sphere(D["head_d"] / 2).translate((0, 0, z0 + 1.5 + D["head_d"] / 2))
head = head.intersect(cq.Workplane("XY").box(30, 30, D["head_d"] - 1.2, centered=(True, True, False)).translate((0, 0, z0 + 1.5)))
body = shaft.union(neck).union(head)
top = z0 + 1.5 + D["head_d"] - 1.2
body = body.cut(cq.Workplane("XY").polygon(6, D["drive_af"] / 0.8660254).extrude(4.0).translate((0, 0, top - 4.0)))
body = body.cut(cq.Workplane("XY").circle(D["cannula"] / 2).extrude(top + 2).translate((0, 0, -1)))
part = Part(
    slug=SLUG, name="Eminent Spine 3D Titanium pedicle screw, 6.5 x 45 mm (Ti-6Al-4V ELI per ASTM F3001)",
    catalog_id=SLUG, material="Ti-6Al-4V ELI (ASTM F3001)", process="powder bed fusion (screw to ASTM F3001)", grade="B",
    grade_reason="the diameter and length are stated size options (S1); thread, head and cannula are estimates",
    sources=S, dims=d,
    plausible=["ring teeth stand in for the helical thread", "tapered tip", "spherical head with a flat top and hex drive",
               "cannula", "the tulip, set screw and rod are machined and not modeled"],
    pins_down=["6.5 mm diameter and 45 mm length are offered sizes; screws are cannulated and polyaxial (S1)", "screw of Ti6Al4V ELI per ASTM F3001 (S1)"],
    still_guessed=["thread pitch and form", "head size and drive", "whether the thread is porous"],
    min_wall=0.8, min_hole=1.8, section_axis="y",
    method="`medlib.threaded_si_screw` (ring-tooth thread, tip, optional fenestrations) with a neck and a spherical head added, a hex drive cut into the head and a cannula through the whole screw.",
    print_note="{fit} Print it lying on its side; the thread teeth, the cannula and the head are the features to check.",
    role="Driven through the pedicle into the vertebral body; its head sits in a polyaxial tulip that clamps a rod, so a set of screws and rods holds the vertebrae still while a fusion heals.",
    view=(1, -1.2, 0.6),
)
medlib.finish_implant(part, body, HERE, lattice=None, field_meta=medlib.field_meta(SLUG))
