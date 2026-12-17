"""SI-BONE iFuse-3D sacroiliac joint fusion implant (additively manufactured Ti-6Al-4V ELI, FDA 510(k) K162733).
Reconstruction for issue 579 (grade B): the 7.0 mm, 45 mm implant from the stated inscribed-core diameter, length and
porous-layer thickness (S2); the equilateral triangle, tip taper, cannula and fenestration layout are plausible.
The porous layer is represented by a dodecahedral unit cell solved to S2's porosity and pore size.
Run with the CadQuery env: python build.py (or python ../_lib/runbuild.py .)
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
from refpart import Dim, Part  # noqa: E402
import medlib  # noqa: E402

SLUG = HERE.name
S = medlib.sources_from_catalog(SLUG, used_for={
    "S1": "additively manufactured Ti-6Al-4V ELI (ASTM F136/F3001); clearance",
    "S2": "7.0 mm inscribed core, 45 mm length, 0.75 mm porous layer, 60 % porosity, 300 um pores",
})
d = {
    "core_d": Dim(7.0, "S2 (stated inscribed core diameter)", "exact"),
    "side": Dim(7.0 * math.sqrt(3), "derived: equilateral triangle around the 7.0 mm inscribed circle (S2); the "
                                    "triangle is assumed equilateral", "+-1"),
    "length": Dim(45.0, "S2 (stated)", "exact"),
    "porous_layer": Dim(0.75, "S2 (stated)", "exact"),
    "cannula_d": Dim(2.5, "est.: the implant is placed over a guide pin; cannula sized for it", "+-0.5"),
    "tip_len": Dim(8.0, "est.: tapered leading end", "+-3"),
    "windows_per_face": Dim(3, "est.: fenestrations through each flat face (S5 shows a fenestrated implant)", "+-1",
                            unit="count"),
    "window_len": Dim(7.0, "est.", "+-2"),
}
D = {k: float(v.value) for k, v in d.items()}
rod = medlib.triangle_rod(D["side"], D["length"], cannula_d=D["cannula_d"], tip_len=D["tip_len"],
                          windows=int(D["windows_per_face"]), window_len=D["window_len"])
lat = medlib.Lattice(
    "dodecahedron",
    {"pore_um": (300, "S2 (stated)"), "porosity_pct": (60, "S2 (stated)"), "porous_layer_mm": (0.75, "S2 (stated)")},
    "est.: S2 does not name the cell; a rhombic dodecahedron cell is common in powder-bed titanium implants",
    coupon={"shape": "cylinder", "dia": 8.0, "height": 2.75, "base": 2.0},
)
part = Part(
    slug=SLUG, name="SI-BONE iFuse-3D sacroiliac joint fusion implant, 7.0 x 45 mm (AM Ti-6Al-4V ELI, K162733)",
    catalog_id=SLUG, material="Ti-6Al-4V ELI", process="powder bed fusion (AM; process not named in S1)", grade="B",
    grade_reason="the core diameter, length and porous-layer thickness are stated (S2); the triangle's exact profile, "
                 "tip, cannula and fenestrations are plausible",
    sources=S, dims=d,
    plausible=["equilateral triangle with 0.97 mm corner radius", "tip taper", "2.5 mm cannula",
               "three fenestrations per face", "the porous layer is drawn solid in the envelope"],
    pins_down=["7.0 mm inscribed core and 45 mm length (S2)", "0.75 mm porous layer at 60 % porosity, 300 um pores (S2)"],
    still_guessed=["fenestration count and size", "cannula diameter"],
    min_wall=0.3, min_hole=0.3, section_axis="x",
    method="Triangular rod around the stated 7.0 mm inscribed core, 45 mm long, with a three-plane tip taper, a "
           "central cannula and windows through each face.",
    print_note="Fits FT-1's T3 plate at full size lying on a face (12.1 mm triangle, 10.5 mm tall). Print the whole "
               "implant and the lattice coupon (0.75 mm porous layer on a 2 mm dense disc).",
    role="Placed across the sacroiliac joint through the ilium into the sacrum (usually three implants), it stabilizes "
         "the joint while bone grows into its porous surface and fenestrations to fuse it.",
    view=(1, -1.2, 0.8),
)
medlib.finish_implant(part, rod, HERE, lattice=lat, field_meta=medlib.field_meta(SLUG))
