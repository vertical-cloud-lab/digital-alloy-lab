"""Corin Trinity PLUS acetabular shell (titanium alloy powder per ASTM F3001, additively manufactured porous outer
structure, FDA 510(k) K172551, 2018-06-15).
Reconstruction for issue 579 (grade B): the 48 mm shell (taper size 2) whose size is stated in its GUDID record (S2).
The wall, the porous layer, the screw holes, the apical hole and the liner seat are plausible: no wall, pore or strut
numbers are published. S1 says the outer porous structure is additively manufactured but does not name the powder
process or say whether the whole shell is printed. The maker describes the porous layer as a randomized,
trabecular-bone-like structure, but gives no pore size or porosity, so no lattice is solved.
Run with the CadQuery env: python build.py (or python ../_lib/runbuild.py .)
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
from refpart import Dim, Part  # noqa: E402
import medlib  # noqa: E402

SLUG = HERE.name
S = medlib.sources_from_catalog(SLUG, used_for={
    "S1": "additively manufactured porous outer structure, titanium alloy powder per ASTM F3001, polyethylene and "
          "dual-mobility liners, titanium screws",
    "S2": "a 48 mm shell, taper size 2 (the modeled size)",
})
d = {
    "od": Dim(48.0, "S2 GUDID record (stated: 48 mm shell, taper size 2); the catalog row lists 46-71 mm from the "
                    "maker's listing (secondary)", "nominal"),
    "wall": Dim(3.5, "est.: overall wall (dense plus porous) of a press-fit modular shell; not published", "+-1"),
    "n_holes": Dim(3, "est.: S1 lists titanium screws; the hole layout is not published", "+-2", unit="count"),
    "hole_d": Dim(6.9, "est.: clearance for 6.5 mm acetabular screws", "+-0.5"),
    "hole_polar": Dim(35.0, "est.: dome holes about 35 deg from the pole", "+-10", unit="deg"),
    "hole_spread": Dim(40.0, "est.: azimuth step between holes", "+-10", unit="deg"),
    "apex_hole_d": Dim(6.0, "est.: threaded apical hole for the impactor", "+-1.5"),
    "rim_band": Dim(4.0, "est.: liner taper seat at the rim (taper size 2 per S2; taper geometry not published)",
                    "+-2"),
    "rim_taper": Dim(9.0, "est.: liner taper half-angle", "+-3", unit="deg"),
}
D = {k: float(v.value) for k, v in d.items()}
shell = medlib.acetabular_shell(D["od"], D["wall"], n_holes=int(D["n_holes"]), hole_d=D["hole_d"],
                                hole_polar_deg=D["hole_polar"], hole_az0_deg=120.0, hole_spread_deg=D["hole_spread"],
                                apex_hole_d=D["apex_hole_d"], rim_band=D["rim_band"], rim_taper_deg=D["rim_taper"],
                                n_scallops=0)
part = Part(
    slug=SLUG,
    name="Corin Trinity PLUS acetabular shell, 48 mm (AM porous titanium alloy, K172551)",
    catalog_id=SLUG, material="Ti-6Al-4V ELI",
    process="powder bed fusion (S1: additively manufactured porous outer structure, ASTM F3001 powder; laser or "
            "electron beam not named)",
    grade="B",
    grade_reason="the 48 mm outer diameter is a stated size (S2 GUDID), which fixes the hemispherical envelope; the "
                 "wall, porous layer, holes and liner seat are plausible",
    sources=S, dims=d,
    plausible=["3.5 mm overall wall", "three dome screw holes and an apical hole", "liner taper band at the rim",
               "the porous outer layer is drawn solid; no pore or porosity values are public"],
    pins_down=["48 mm shell, taper size 2 (S2)", "titanium alloy per ASTM F3001 with an AM porous outer structure (S1)"],
    still_guessed=["wall and porous-layer thickness", "whether the dense shell is printed with the porous layer",
                   "hole layout", "taper and locking geometry",
                   "the randomized porous structure (no pore, strut or porosity numbers published)"],
    min_wall=2.5, min_hole=6.0, section_axis="y",
    method="Hemispherical shell from the 48 mm OD (stated, S2) and an estimated 3.5 mm wall, with radial screw holes, "
           "an apical hole and a conical liner seat at the rim (medlib.acetabular_shell).",
    print_note="The shell does not fit FT-1 at full size (48 mm). Print the polar cap as a full-size section: the dome "
               "inside a 35.7 mm circle and 14.9 mm tall, with the apical hole and the edges of the screw holes (D40).",
    section_suggestion="the polar cap inside a 35.7 mm circle, 14.9 mm tall, fits D40 at full size",
    role="The cementless acetabular component of a total hip: pressed into the reamed acetabulum and held by bone "
         "ingrowth into its porous outer layer and optional screws, it carries a polyethylene or CoCr dual-mobility "
         "liner that the femoral head (Corin 12/14 stems) articulates in.",
    view=(1, -1, 0.9),
)
medlib.finish_implant(part, shell, HERE, lattice=None, field_meta=medlib.field_meta(SLUG))
