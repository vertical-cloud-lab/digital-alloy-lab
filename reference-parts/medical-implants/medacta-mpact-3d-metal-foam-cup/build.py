"""Medacta Mpact 3D Metal Foam Cup, ø56 mm (additively manufactured Ti-6Al-4V per ASTM F2924, FDA 510(k) K253630,
2026-08-28).
Reconstruction for issue 579, grade B: the outer diameter is one of the 18 sizes stated in the 510(k) summary
(ø46-80 mm in 2 mm steps). The wall, screw holes and apical impactor hole are estimates; the cup takes a cemented
polyethylene cup, so it has no liner-locking taper.
Plausible: a hemispherical porous revision cup with two rings of screw holes, like its predicate revision shells.
Run with the CadQuery env: python ../_lib/runbuild.py <slug>
"""
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
from refpart import Dim, Part  # noqa: E402
import medlib  # noqa: E402

SLUG = HERE.name
S = medlib.sources_from_catalog(SLUG, used_for={
    "S1": "18 sizes ø46-80 mm in 2 mm steps, AM Ti-6Al-4V per ASTM F2924, cemented Apricot or Versacem cup inside, impactor/alignment feature shared with K202568",
    "S3": "the shared manufacturing process is DMLS",
})
d = {
    "od": Dim(56.0, "S1 (stated sizes ø46-80 mm in 2 mm steps; the mid size chosen)", "+-0.5"),
    "wall": Dim(5.0, "est.: room for a cement mantle inside and screw holes (not published)", "+-1.5"),
    "n_holes": Dim(9, "est.: two rings of screw holes, as on revision shells like the predicate (count not stated)", "+-4", unit="count"),
    "hole_d": Dim(6.9, "est.: clearance for 6.5 mm cancellous screws (Mpact screws are 6.5 mm)", "+-0.5"),
    "apex_hole_d": Dim(6.0, "est.: apical threaded hole for the impactor (S1 names an impactor/alignment feature)", "+-1"),
}
D = {k: float(v.value) for k, v in d.items()}

R, Ri = D["od"] / 2.0, D["od"] / 2.0 - D["wall"]
shape = medlib.acetabular_shell(D["od"], D["wall"], n_holes=0, apex_hole_d=D["apex_hole_d"], rim_band=0.0,
                                rim_taper_deg=0.0, n_scallops=0)
HOLES = [(30, 0), (30, 120), (30, 240)] + [(56, 30 + 60 * k) for k in range(6)]  # (polar deg from the pole, azimuth deg), est.
for pol, az in HOLES[: int(D["n_holes"])]:
    p, a = math.radians(pol), math.radians(az)
    u = np.array([math.sin(p) * math.cos(a), math.sin(p) * math.sin(a), -math.cos(p)])
    shape = shape.cut(medlib.wp(medlib.cyl_between(u * (Ri - 3), u * (R + 3), D["hole_d"] / 2)))

part = Part(
    slug=SLUG,
    name="Medacta Mpact 3D Metal Foam Cup, ø56 mm (AM Ti-6Al-4V, K253630)",
    catalog_id=SLUG, material="Ti-6Al-4V", process="LPBF (DMLS, per the shared K202568 process)", grade="B",
    grade_reason="the 56 mm OD is a stated size (S1); wall, holes and the apical hole are estimates",
    sources=S, dims=d,
    plausible=["nine screw holes in two rings (est.)", "an apical impactor hole", "a plain inner bowl for the cemented cup",
               "the porous 'foam' structure is drawn solid"],
    pins_down=["ø56 mm OD, one of 18 stated sizes (S1)", "AM Ti-6Al-4V per ASTM F2924 (S1)", "takes a cemented cup, not a locked liner (S1)"],
    still_guessed=["wall thickness", "hole count and positions", "the porous structure and its depth", "the impactor/alignment feature"],
    min_wall=1.0, min_hole=6.0, section_axis="y",
    method="Hemispherical shell from the stated 56 mm OD with an estimated 5 mm wall (medlib.acetabular_shell, no liner taper), an apical hole and nine radial screw holes in two rings.",
    print_note="{fit} A full-size polar cap with the inner ring of holes and the apical hole, laid rim side down, shows the dome and hole spacing; the foam structure is not published, so no lattice coupon is given.",
    section_suggestion="the polar cap inside a 35.8 mm circle, 15 mm tall, fits D40 at full size",
    role="A cementless porous acetabular cup for hips with bone loss: pressed into the reamed acetabulum (with screws, and with the F-Cage where needed) for bone ingrowth, with a polyethylene cup cemented inside it for the femoral head to articulate in.",
    view=(1, -1, 0.9),
)
medlib.finish_implant(part, shape, HERE, lattice=None, field_meta=medlib.field_meta(SLUG))
