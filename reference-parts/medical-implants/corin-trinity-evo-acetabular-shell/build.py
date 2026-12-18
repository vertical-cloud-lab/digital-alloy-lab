"""Corin Trinity EVO acetabular shell (titanium alloy, additively manufactured porous outer structure, optional
electrochemically deposited calcium phosphate coating; FDA 510(k) K242744, 2025-06-05).
Reconstruction for issue 579 (grade B): the 54 mm shell, whose outer diameter GUDID states (S3, CO76.3253.000.00:
Trinity EVO Cup 54 mm, taper size 4, uncoated); S1 says the size range is identical to the predicate Trinity PLUS,
whose 48 mm size is in S2. The wall, porous layer, holes and liner seat are plausible. The alloy grade is not
stated in S1; Ti-6Al-4V is assumed (the predicate uses ASTM F3001 powder). The porous layer is described as
randomized and trabecular-bone-like, with no pore or porosity numbers, so no lattice is solved.
Run with the CadQuery env: python build.py (or python ../_lib/runbuild.py .)
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
from refpart import Dim, Part  # noqa: E402
import medlib  # noqa: E402
import refpart  # noqa: E402

SLUG = HERE.name
S = medlib.sources_from_catalog(SLUG, used_for={
    "S1": "additively manufactured porous outer structure, optional calcium phosphate coating, size range identical "
          "to the predicate Trinity PLUS, liners and screws",
    "S2": "the predicate Trinity PLUS has a 48 mm shell (taper size 2); not used for the modeled size",
}, extra=(refpart.Source("S3", "GUDID record CO76.3253.000.00: Trinity EVO Cup Ø54mm Taper Size 4 uncoated",
                         "US FDA (GUDID, via openFDA)", "2026-12",
                         "https://api.fda.gov/device/udi.json?search=version_or_model_number:%22CO76.3253.000.00%22",
                         "US-gov public record", "the 54 mm outer diameter of the modeled shell"),))
d = {
    "od": Dim(54.0, "S3 GUDID CO76.3253.000.00 (stated: Trinity EVO Cup 54 mm, taper size 4)", "exact"),
    "wall": Dim(3.5, "est.: overall wall (dense plus porous) of a press-fit modular shell; not published", "+-1"),
    "n_holes": Dim(3, "est.: S1 lists screws; the hole layout is not published", "+-2", unit="count"),
    "hole_d": Dim(6.9, "est.: clearance for 6.5 mm acetabular screws", "+-0.5"),
    "hole_polar": Dim(38.0, "est.: dome holes about 38 deg from the pole", "+-10", unit="deg"),
    "hole_spread": Dim(35.0, "est.: azimuth step between holes", "+-10", unit="deg"),
    "apex_hole_d": Dim(6.0, "est.: threaded apical hole for the impactor", "+-1.5"),
    "rim_band": Dim(4.5, "est.: liner taper seat at the rim", "+-2"),
    "rim_taper": Dim(9.0, "est.: liner taper half-angle", "+-3", unit="deg"),
    "n_scallops": Dim(6, "est.: anti-rotation scallops for the liner", "+-4", unit="count"),
}
D = {k: float(v.value) for k, v in d.items()}
shell = medlib.acetabular_shell(D["od"], D["wall"], n_holes=int(D["n_holes"]), hole_d=D["hole_d"],
                                hole_polar_deg=D["hole_polar"], hole_az0_deg=120.0, hole_spread_deg=D["hole_spread"],
                                apex_hole_d=D["apex_hole_d"], rim_band=D["rim_band"], rim_taper_deg=D["rim_taper"],
                                n_scallops=int(D["n_scallops"]), scallop_w=3.0, scallop_d=0.8)
part = Part(
    slug=SLUG,
    name="Corin Trinity EVO acetabular shell, 54 mm, taper size 4 (AM porous titanium alloy, K242744)",
    catalog_id=SLUG, material="Ti-6Al-4V",
    process="powder bed fusion (S1: additively manufactured porous outer structure; process and alloy grade not "
            "named)",
    grade="B",
    grade_reason="the 54 mm outer diameter of the modeled shell is stated in its GUDID record (S3); wall, holes and "
                 "liner seat are plausible",
    sources=S, dims=d,
    plausible=["3.5 mm overall wall", "three dome screw holes and an apical hole",
               "liner taper band and six anti-rotation scallops", "the porous outer layer is drawn solid"],
    pins_down=["hemispherical press-fit shell with an AM porous outer structure (S1)",
               "size range identical to the Trinity PLUS predicate (S1)", "54 mm OD, taper size 4 (S3)"],
    still_guessed=["alloy grade (assumed Ti-6Al-4V)", "wall and porous-layer thickness",
                   "hole layout", "liner locking geometry", "the randomized porous structure (no numbers published)"],
    min_wall=2.0, min_hole=6.0, section_axis="y",
    method="Hemispherical shell, 54 mm OD (S3) with an estimated 3.5 mm wall, radial screw holes, an apical hole, "
           "a conical liner seat and anti-rotation scallops at the rim (medlib.acetabular_shell).",
    print_note="The shell does not fit FT-1 at full size (54 mm). Print the polar cap as a full-size section: the dome "
               "inside a 35.7 mm circle and 14.9 mm tall, with the apical hole and the edges of the screw holes (D40).",
    section_suggestion="the polar cap inside a 35.7 mm circle, 14.9 mm tall, fits D40 at full size",
    role="The cementless acetabular component of a total hip: pressed into the reamed acetabulum and held by bone "
         "ingrowth into its porous (optionally calcium phosphate coated) outer layer and optional screws, it carries "
         "a polyethylene or CoCr dual-mobility liner for the femoral head.",
    view=(1, -1, 0.9),
)
medlib.finish_implant(part, shell, HERE, lattice=None, field_meta=medlib.field_meta(SLUG))
