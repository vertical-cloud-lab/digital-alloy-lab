"""MicroPort Orthopedics Prime and DYNASTY Additive Manufacturing (AM) Shells: the Prime AM Quad shell, 56 mm (shell
and BIOFOAM porous coating printed together from Ti-6Al-4V powder; FDA 510(k) K202705).
Reconstruction for issue 579 (grade B). The 56 mm Quad shell is a stated catalog size (GUDID P3SAQD56, S2), which
fixes the hemispherical envelope. The wall, the porous layer, the hole layout (four holes, read from the name
"Quad"), the apical hole and the liner seat are estimates; the porous coating is drawn solid because no pore size or
porosity is published.
Run with the CadQuery env: python build.py (or python ../_lib/runbuild.py <slug>)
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
    "S1": "shell and porous coating both printed from Ti-6Al-4V powder; Prime AM Solid 46-68 mm and Quad 42-68 mm, DYNASTY AM 46-76 mm",
    "S2": "GUDID P3SAQD56: PRIME AM QUAD SHELL 56 MM GROUP D (the size modeled; also 46, 54 and 68 mm records)",
})
d = {
    "od": Dim(56.0, "S2 (stated: GUDID P3SAQD56, 56 mm), inside S1's 42-68 mm Quad range", "+-0.1"),
    "wall": Dim(5.0, "est.: overall wall including the porous coating", "+-1"),
    "porous_layer": Dim(1.0, "est.: printed BIOFOAM coating depth (recorded only; drawn solid)", "+-0.5"),
    "n_holes": Dim(4, "est.: four screw holes, read from the configuration name Quad (S1, S2)", "+-1", unit="count"),
    "hole_polar": Dim(35.0, "est.: holes 35 deg from the pole", "+-10", unit="deg"),
    "hole_d": Dim(6.9, "est.: clearance for 6.5 mm bone screws", "+-0.3"),
    "apex_hole_d": Dim(6.0, "est.: threaded apical hole for the impactor", "+-1.5"),
    "rim_band": Dim(4.5, "est.: liner seat band at the rim", "+-2"),
    "rim_taper": Dim(9.0, "est.: seat taper half-angle", "+-3", unit="deg"),
    "n_scallops": Dim(12, "est.: anti-rotation scallops for the liner", "+-4", unit="count"),
}
D = {k: float(v.value) for k, v in d.items()}
R, Ri = D["od"] / 2.0, D["od"] / 2.0 - D["wall"]
# four holes, one in each quadrant of the dome (est.)
HOLES = [(D["hole_polar"], 45.0 + 90.0 * k) for k in range(int(D["n_holes"]))]
us = [np.array([math.sin(math.radians(p)) * math.cos(math.radians(a)), math.sin(math.radians(p)) * math.sin(math.radians(a)),
                -math.cos(math.radians(p))]) for p, a in HOLES]
alpha = math.asin(D["hole_d"] / 2.0 / Ri)
GAP = min(Ri * (math.acos(float(np.clip(us[i] @ us[j], -1, 1))) - 2 * alpha) for i in range(len(us)) for j in range(i + 1, len(us)))
assert GAP >= 1.5, GAP
shell = medlib.acetabular_shell(D["od"], D["wall"], n_holes=int(D["n_holes"]), hole_d=D["hole_d"], hole_polar_deg=D["hole_polar"],
                                hole_az0_deg=180.0, hole_spread_deg=90.0, apex_hole_d=D["apex_hole_d"], rim_band=D["rim_band"],
                                rim_taper_deg=D["rim_taper"], n_scallops=int(D["n_scallops"]))
part = Part(
    slug=SLUG,
    name="MicroPort Prime AM Quad acetabular shell, 56 mm (printed Ti-6Al-4V shell and BIOFOAM coating)",
    catalog_id=SLUG, material="Ti-6Al-4V", process="additive manufacturing from Ti-6Al-4V powder (process not named), shell and porous coating together", grade="B",
    grade_reason="the 56 mm outer diameter is a stated catalog size (S2), which fixes the hemispherical envelope; the wall, coating, holes and liner seat are estimates",
    sources=S, dims=d,
    plausible=["5 mm wall with a 1 mm porous coating (drawn solid)", f"four holes 35 deg from the pole, one per quadrant, {GAP:.1f} mm of metal between neighbors at the inner surface",
               "apical hole", "liner seat band and 12 scallops"],
    pins_down=["56 mm outer diameter (S2)", "Quad configuration, 42-68 mm (S1)", "shell and coating printed together from Ti-6Al-4V (S1)"],
    still_guessed=["wall and coating thickness", "the hole count and layout behind the name Quad", "liner locking geometry", "coating pore size and porosity"],
    min_wall=1.5, min_hole=None, section_axis="y",
    method="medlib.acetabular_shell from the stated 56 mm OD and an estimated 5 mm wall, with four radial holes, the apical hole, a tapered seat band and scallops; the build checks that neighboring holes keep at least 1.5 mm of metal at the inner surface.",
    print_note="{fit} Worth printing at full size: the polar cap with the apical hole and the four screw holes, cut flat and laid rim side down.",
    section_suggestion="the polar cap inside a 35.8 mm circle (about 14 mm tall, with the apical hole and the four screw holes) fits D40 at full size",
    role="The cementless acetabular component of a total hip: it is pressed into the reamed acetabulum, held by bone ingrowth into its printed porous coating and optional screws, and carries the polyethylene or dual-mobility liner.",
    view=(1, -1, 0.9),
)
medlib.finish_implant(part, shell, HERE, lattice=None, field_meta=medlib.field_meta(SLUG))
