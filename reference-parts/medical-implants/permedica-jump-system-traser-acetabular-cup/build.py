"""Permedica Orthopaedics JUMP System TRASER highly porous titanium acetabular cup (Ti-6Al-4V, selective laser melting:
the 1 mm lattice and the solid shell built in one step; EU market).
Reconstruction for issue 579 (grade D). The clinical paper (S1) describes the cup (hemispherical with a flattened
pole, three screw holes, a 1 mm irregular cancellous-bone-like lattice on the bone side, 1 mm oversize over the
reamer) and gives the lattice's pore size and porosity, but no cup sizes; a 54 mm cup is drawn as a typical size.
The lattice is represented by a stochastic (Voronoi) cell solved to S1's pore size and porosity.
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
    "S1": "SLM Ti-6Al-4V, lattice and shell in one step; hemispherical with a flattened pole; three screw holes; 1 mm lattice; pore about 500 um, porosity about 70 %; 1 mm oversize for press fit",
})
d = {
    "od": Dim(54.0, "est.: a typical mid-range cup; S1 gives no size range", "+-6"),
    "porous_layer": Dim(1.0, "S1 (stated: 1 mm lattice on the bone side)", "+-0.2"),
    "dense_wall": Dim(3.0, "est.: solid shell under the lattice", "+-1"),
    "pole_flat": Dim(1.2, "est.: depth of the polar flattening S1 describes", "+-0.6"),
    "n_holes": Dim(3, "S1 (stated: three screw holes)", "exact", unit="count"),
    "hole_d": Dim(6.9, "est.: clearance for 6.5 mm cancellous screws", "+-0.3"),
    "apex_hole_d": Dim(6.0, "est.: threaded apical hole for the impactor", "+-1.5"),
    "rim_band": Dim(4.5, "est.: liner seat band at the rim", "+-2"),
    "rim_taper": Dim(9.0, "est.: seat taper half-angle", "+-3", unit="deg"),
    "n_scallops": Dim(12, "est.: anti-rotation scallops for the liner", "+-4", unit="count"),
}
D = {k: float(v.value) for k, v in d.items()}
wall = D["dense_wall"] + D["porous_layer"]
R, Ri = D["od"] / 2.0, D["od"] / 2.0 - wall
shell = medlib.acetabular_shell(D["od"], wall, n_holes=0, apex_hole_d=D["apex_hole_d"], rim_band=D["rim_band"],
                                rim_taper_deg=D["rim_taper"], n_scallops=int(D["n_scallops"]))
shell = shell.cut(cq.Workplane("XY").box(2 * R, 2 * R, 10, centered=(True, True, False)).translate((0, 0, -R + D["pole_flat"] - 10)))
HOLES = [(30.0, 135.0 - 45.0), (30.0, 135.0 + 45.0), (55.0, 135.0)]
assert len(HOLES) == int(D["n_holes"])
us = [np.array([math.sin(math.radians(p)) * math.cos(math.radians(a)), math.sin(math.radians(p)) * math.sin(math.radians(a)),
                -math.cos(math.radians(p))]) for p, a in HOLES]
alpha = math.asin(D["hole_d"] / 2.0 / Ri)
GAP = min(Ri * (math.acos(float(np.clip(us[i] @ us[j], -1, 1))) - 2 * alpha) for i in range(3) for j in range(i + 1, 3))
assert GAP >= 1.5, GAP
for u in us:
    shell = shell.cut(medlib.wp(medlib.cyl_between(u * (Ri - 3), u * (R + 3), D["hole_d"] / 2)))

lat = medlib.Lattice(
    "voronoi",
    {"pore_um": (500, "S1 (stated, about 500 um)"), "porosity_pct": (70, "S1 (stated, about 70 %)"), "porous_layer_mm": (1.0, "S1")},
    "S1 describes an irregular, cancellous-bone-like lattice; a periodic Voronoi foam stands in for it",
    coupon={"shape": "cylinder", "dia": 8.0, "height": round(D["dense_wall"] + D["porous_layer"], 2), "base": D["dense_wall"]},
)
part = Part(
    slug=SLUG,
    name="Permedica JUMP System TRASER acetabular cup, 54 mm (SLM Ti-6Al-4V with a 1 mm lattice; estimated size)",
    catalog_id=SLUG, material="Ti-6Al-4V", process="LPBF (selective laser melting; lattice and shell in one build)", grade="D",
    grade_reason="S1 describes the shape (flattened pole, three holes) and the lattice but gives no cup sizes, so the 54 mm envelope is a typical size",
    sources=S, dims=d,
    plausible=["54 mm size", "3 mm solid shell under the 1 mm lattice", "a 1.2 mm polar flat",
               f"three cluster holes with {GAP:.1f} mm of metal between neighbors at the inner surface", "apical hole, liner seat band and 12 scallops"],
    pins_down=["flattened pole and three screw holes (S1)", "1 mm lattice, pore about 500 um, porosity about 70 % (S1)",
               "SLM Ti-6Al-4V, lattice and shell built in one step (S1)"],
    still_guessed=["the size range and this size", "solid-shell thickness", "hole positions", "the depth of the polar flat", "liner locking geometry"],
    min_wall=0.3, min_hole=0.5, section_axis="y",
    method="medlib.acetabular_shell with the 1 mm lattice (S1) on an estimated 3 mm solid shell, the pole flattened by a plane cut 1.2 mm up, three radial cluster holes (the build checks at least 1.5 mm of metal between neighbors at the inner surface), the apical hole, a tapered seat band and scallops. The lattice is drawn solid in the envelope; see the lattice section.",
    print_note="{fit} Worth printing at full size: the polar cap with the flat and the apical hole, laid rim side down, and the lattice coupon (the 1 mm Voronoi layer on a 3 mm solid disc, the cup wall at full scale).",
    section_suggestion="the polar cap inside a 35.8 mm circle (about 11 mm tall, with the flat and the apical hole) fits D40 at full size",
    role="The cementless acetabular component of a total hip: it is press-fit 1 mm oversize into the reamed acetabulum, held by bone ingrowth into its 1 mm lattice and up to three screws, and carries the polyethylene liner.",
    view=(1, -1, 0.9),
)
medlib.finish_implant(part, shell, HERE, lattice=lat, field_meta=medlib.field_meta(SLUG))
