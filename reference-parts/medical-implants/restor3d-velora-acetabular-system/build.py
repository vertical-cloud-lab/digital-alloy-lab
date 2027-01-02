"""restor3d Velora Acetabular System shell (additively manufactured Ti-6Al-4V per ASTM F2924, TIDAL Technology,
FDA 510(k) K252067, 2025-12-05).
Reconstruction for issue 579 (grade B): a 54 mm cup, one of the sizes in S1's stated 40-72 mm range (cups 52 mm and
up take 36 or 40 mm liners). The wall, the porous layer, the screw holes, the apical hole and the liner seat are
plausible: S1 gives no wall or porous-layer thickness. No lattice is solved, because S1 gives no pore size or porosity
for the TIDAL porous structure. Run with the CadQuery env: python build.py (or python ../_lib/runbuild.py .)
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
from refpart import Dim, Part  # noqa: E402
import medlib  # noqa: E402

SLUG = HERE.name
S = medlib.sources_from_catalog(SLUG, used_for={
    "S1": "cup sizes 40-72 mm and the liner table (36/40 mm liners for cups 52 mm and up), Ti-6Al-4V per ASTM F2924, "
          "additive manufacturing (TIDAL Technology), acetabular screws",
})
d = {
    "od": Dim(54.0, "S1 size table (stated range 40-72 mm); 54 mm taken as a mid size", "nominal"),
    "liner_id": Dim(36.0, "S1 liner table (stated: 36 or 40 mm liners for cups 52 mm and up); recorded, not modeled",
                    "exact"),
    "wall": Dim(3.5, "est.: overall wall (dense plus porous) of a modular shell holding a 36-40 mm liner; S1 gives "
                     "no wall or porous-layer thickness", "+-1"),
    "n_holes": Dim(3, "est.: S1 lists acetabular screws; hole count and layout are not published", "+-2",
                   unit="count"),
    "hole_d": Dim(6.9, "est.: clearance for 6.5 mm acetabular screws (screw size not in S1)", "+-0.5"),
    "hole_polar": Dim(35.0, "est.: holes in the dome about 35 deg from the pole", "+-10", unit="deg"),
    "hole_spread": Dim(40.0, "est.: azimuth step between holes", "+-10", unit="deg"),
    "apex_hole_d": Dim(6.0, "est.: threaded apical hole for the impactor, typical of the shell family", "+-1.5"),
    "rim_band": Dim(4.5, "est.: liner seat (taper and locking band) at the rim", "+-2"),
    "rim_taper": Dim(9.0, "est.: liner taper half-angle", "+-3", unit="deg"),
}
D = {k: float(v.value) for k, v in d.items()}
shell = medlib.acetabular_shell(D["od"], D["wall"], n_holes=int(D["n_holes"]), hole_d=D["hole_d"],
                                hole_polar_deg=D["hole_polar"], hole_az0_deg=90.0, hole_spread_deg=D["hole_spread"],
                                apex_hole_d=D["apex_hole_d"], rim_band=D["rim_band"], rim_taper_deg=D["rim_taper"],
                                n_scallops=0)
part = Part(
    slug=SLUG,
    name="restor3d Velora acetabular shell, 54 mm (AM Ti-6Al-4V, TIDAL Technology, K252067)",
    catalog_id=SLUG, material="Ti-6Al-4V", process="powder bed fusion (AM, TIDAL Technology; ASTM F2924 material, "
                                                    "laser or electron beam not named in S1)",
    grade="B",
    grade_reason="the 54 mm outer diameter is one of the stated cup sizes (S1, 40-72 mm), which fixes the envelope; "
                 "the wall, porous layer, holes and liner seat are plausible",
    sources=S, dims=d,
    plausible=["3.5 mm overall wall", "three dome screw holes and an apical hole", "liner taper band at the rim",
               "the porous outer layer is drawn solid; no pore or porosity values are public"],
    pins_down=["cup sizes 40-72 mm and the liner groups (S1)", "Ti-6Al-4V per ASTM F2924, additively manufactured (S1)"],
    still_guessed=["wall and porous-layer thickness", "hole count and positions", "liner locking geometry",
                   "the TIDAL porous structure (cell type, pore size, porosity)"],
    min_wall=2.5, min_hole=6.0, section_axis="y",
    method="Hemispherical shell from the 54 mm OD (a stated size, S1) and an estimated 3.5 mm wall, with radial screw "
           "holes, an apical hole and a conical liner seat at the rim (medlib.acetabular_shell).",
    print_note="The shell does not fit FT-1 at full size (54 mm). Print the polar cap as a full-size section: the dome "
               "inside a 35.7 mm circle and 14.9 mm tall, with the apical hole and the edges of the screw holes (D40).",
    section_suggestion="the polar cap inside a 35.7 mm circle, 14.9 mm tall, fits D40 at full size",
    role="The cementless acetabular component of a total hip: pressed into the reamed acetabulum and held by bone "
         "ingrowth into its porous surface and optional screws, it carries the polyethylene liner that the femoral "
         "head (Conformis Actera or Cordera stems) articulates in.",
    view=(1, -1, 0.9),
)
medlib.finish_implant(part, shell, HERE, lattice=None, field_meta=medlib.field_meta(SLUG))
