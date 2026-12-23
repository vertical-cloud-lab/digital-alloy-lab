"""Corentec BENCOX Mirabo Z Cup Cortinium, 54 mm 3-hole (machined Ti-6Al-4V shell with a porous CP titanium coating
deposited by directed energy deposition; FDA 510(k) K210614, K223223).
Reconstruction for issue 579 (grade B). The 54 mm 3-hole cup is a stated catalog size (GUDID H1.A23.1054, S4), which
fixes the envelope. S1 calls the shell non-hemispherical without saying how; it is drawn as a hemisphere with a
flattened pole (est.). The wall, the coating thickness, the hole positions, the apical hole and the liner seat are
estimates. Only the outer porous coating is printed (DED); the shell under it is machined. The coating is drawn
solid: S3 gives a pore range but no porosity or strut size, so no lattice is solved.
Run with the CadQuery env: python build.py (or python ../_lib/runbuild.py <slug>)
"""
import math
import sys
from pathlib import Path

import cadquery as cq
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
from refpart import Dim, Part  # noqa: E402
import medlib  # noqa: E402

SLUG = HERE.name
S = medlib.sources_from_catalog(SLUG, used_for={
    "S1": "machined Ti-6Al-4V (F136) non-hemispherical shell with an AM pure titanium (F1580) porous coating; screw holes; XLPE liners",
    "S2": "thinner 50 mm shell added, same AM process (context)",
    "S3": "DED/DMT coating from the subsidiary; pore size 200-500 um (press)",
    "S4": "GUDID H1.A23.1054: BENCOX Mirabo Z cup Cortinium - 3hole, D54 (3-hole cups D44-D74)",
})
d = {
    "od": Dim(54.0, "S4 (stated: GUDID H1.A23.1054, 3-hole, D54)", "+-0.1"),
    "wall": Dim(4.5, "est.: overall wall including the coating", "+-1"),
    "coating": Dim(0.6, "est.: DED porous coating thickness (recorded only; drawn solid)", "+-0.3"),
    "pole_flat": Dim(1.0, "est.: depth of the polar flat; S1 says non-hemispherical but not how", "+-0.7"),
    "n_holes": Dim(3, "S4 (stated: 3-hole)", "exact", unit="count"),
    "hole_d": Dim(6.9, "est.: clearance for 6.5 mm bone screws", "+-0.3"),
    "apex_hole_d": Dim(6.0, "est.: threaded apical hole for the impactor", "+-1.5"),
    "rim_band": Dim(4.5, "est.: liner seat band at the rim", "+-2"),
    "rim_taper": Dim(9.0, "est.: seat taper half-angle", "+-3", unit="deg"),
    "n_scallops": Dim(10, "est.: anti-rotation scallops for the liner", "+-4", unit="count"),
}
D = {k: float(v.value) for k, v in d.items()}
R, Ri = D["od"] / 2.0, D["od"] / 2.0 - D["wall"]
shell = medlib.acetabular_shell(D["od"], D["wall"], n_holes=0, apex_hole_d=D["apex_hole_d"], rim_band=D["rim_band"],
                                rim_taper_deg=D["rim_taper"], n_scallops=int(D["n_scallops"]))
# flattened pole: remove the outer dome below z = -(R - pole_flat)
shell = shell.cut(cq.Workplane("XY").box(2 * R, 2 * R, 10, centered=(True, True, False)).translate((0, 0, -R + D["pole_flat"] - 10)))
# three holes in one cluster (est.): two 30 deg from the pole, one 55 deg from it between them
HOLES = [(30.0, 135.0 - 45.0), (30.0, 135.0 + 45.0), (55.0, 135.0)]
assert len(HOLES) == int(D["n_holes"])
us = [np.array([math.sin(math.radians(p)) * math.cos(math.radians(a)), math.sin(math.radians(p)) * math.sin(math.radians(a)),
                -math.cos(math.radians(p))]) for p, a in HOLES]
alpha = math.asin(D["hole_d"] / 2.0 / Ri)
GAP = min(Ri * (math.acos(float(np.clip(us[i] @ us[j], -1, 1))) - 2 * alpha) for i in range(3) for j in range(i + 1, 3))
assert GAP >= 1.5, GAP
for u in us:
    shell = shell.cut(medlib.wp(medlib.cyl_between(u * (Ri - 3), u * (R + 3), D["hole_d"] / 2)))

part = Part(
    slug=SLUG,
    name="Corentec BENCOX Mirabo Z Cup Cortinium, 54 mm 3-hole (machined Ti-6Al-4V shell, DED porous CP Ti coating)",
    catalog_id=SLUG, material="Ti-6Al-4V", process="machined Ti-6Al-4V shell; porous CP Ti coating by DED (laser metal deposition)", grade="B",
    grade_reason="the 54 mm outer diameter and the three holes are stated (S4), which fixes the envelope; the wall, coating, flattened pole, hole positions and liner seat are estimates",
    sources=S, dims=d,
    plausible=["4.5 mm wall with a 0.6 mm coating (drawn solid)", "a 1 mm polar flat standing in for the non-hemispherical shape",
               f"three cluster holes with {GAP:.1f} mm of metal between neighbors at the inner surface", "apical hole, liner seat band and 10 scallops"],
    pins_down=["54 mm outer diameter, three holes (S4)", "non-hemispherical shell (S1)", "machined Ti-6Al-4V shell with a DED CP Ti coating (S1, S3)",
               "coating pores 200-500 um (S3, press)"],
    still_guessed=["how the shell departs from a hemisphere", "wall and coating thickness", "hole positions", "liner locking geometry",
                   "coating porosity and strut size"],
    min_wall=1.5, min_hole=None, section_axis="y",
    method="medlib.acetabular_shell from the stated 54 mm OD and an estimated 4.5 mm wall, with the apical hole, a tapered seat band and scallops; the pole flattened by a plane cut 1 mm up; three radial cluster holes spaced so neighbors keep at least 1.5 mm of metal at the inner surface (the build checks it).",
    print_note="{fit} Only the outer coating is printed on the real cup (by DED onto a machined shell); a powder-bed print of the polar cap with the flat and the apical hole, laid rim side down, shows the shell's shape at full size.",
    section_suggestion="the polar cap inside a 35.8 mm circle (about 12 mm tall, with the flat and the apical hole) fits D40 at full size",
    role="The cementless acetabular component of a total hip: it is pressed into the reamed acetabulum, held by bone ingrowth into its DED-printed porous titanium coating and optional screws, and carries the crosslinked polyethylene liner.",
    view=(1, -1, 0.9),
)
medlib.finish_implant(part, shell, HERE, lattice=None, field_meta=medlib.field_meta(SLUG))
