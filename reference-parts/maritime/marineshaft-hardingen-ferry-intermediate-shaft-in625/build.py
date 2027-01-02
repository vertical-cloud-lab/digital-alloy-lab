"""Intermediate shaft of the ferry M/F Hardingen (built 1993), whose damaged surface areas MarineShaft rebuilt with two
layers of Inconel 625, 0.8 mm each, by laser cladding, after cold straightening, with magnetic particle tests before and
after straightening and a final polish in a lathe (case note, undated). Grade D: the source (S1) gives no size, so a
typical flanged intermediate shaft of a small ferry is drawn. Issue 574. Run with the CadQuery env: python build.py"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from marine_shapes import propeller_shaft  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Maintaining the Shaft Line", "Ship Technology (MarineShaft press release)", "undated",
           "https://ship-technology.com/contractors/bearings/marineshaft/pressreleases/maintaining-shaft-line",
           "copyrighted, cited only",
           "ferry M/F Hardingen (built 1993): 'Surface areas of the intermediate shaft were damaged and needed to be restored.'; machined "
           "to prepare for laser cladding; deflection found, shaft cold straightened; MPI before and after straightening; 'We applied 2 "
           "layers of the Inconel 625. Each layer is 0.8mm.'; final polishing of the clad transitions in a lathe; NDT after cladding; "
           "'MarineShaft have class-approval to weld on running shafts using our laser cladding welding equipment.'"),
]
d = {
    "n_layers": Dim(2, "S1 stated: two layers of Inconel 625", "stated", unit="count"),
    "layer_t": Dim(0.8, "S1 stated: each layer 0.8 mm", "+-0 (stated)"),
    "D": Dim(200.0, "est.: intermediate shaft of a small car ferry (not stated)", "+-40 %"),
    "L": Dim(4000.0, "est.", "+-50 %"),
    "flange_od": Dim(400.0, "est.: forged coupling flange, about 2 D", "+-25 %"),
    "flange_t": Dim(50.0, "est.: about 0.25 D", "+-30 %"),
}
v = lambda k: float(d[k].value)
fl = (v("flange_od"), v("flange_t"))
SHAPE = cq.Workplane("XY").add(propeller_shaft(v("D"), v("L"), fwd_flange=fl, aft_flange=fl).val())

part = Part(
    slug="marineshaft-hardingen-ferry-intermediate-shaft-in625", sources=S, dims=d,
    name="Intermediate shaft of the ferry M/F Hardingen, damaged surface areas rebuilt with two layers of Inconel 625 by laser cladding",
    catalog_id="marineshaft-hardingen-ferry-intermediate-shaft-in625",
    material="HSLA steel",
    process="Cold straightening, then powder laser cladding (DED) of Inconel 625, two layers of 0.8 mm; machined and polished",
    grade="D",
    grade_reason="S1 states the cladding (two 0.8 mm layers of Inconel 625) but no size of the shaft, so a typical flanged "
                 "intermediate shaft is drawn (a plausible shape).",
    plausible=["200 mm across and 4 m long, with forged flanges 400 mm across at both ends (none stated)",
               "flange bolt holes not drawn", "shaft steel drawn as HSLA steel (7.85 g/cm3); the grade is not stated"],
    pins_down=["the intermediate shaft of M/F Hardingen (built 1993) (S1)", "damaged surface areas rebuilt with two layers of Inconel 625, "
               "0.8 mm each, by laser cladding, after cold straightening (S1)", "MPI before and after straightening; NDT after cladding (S1)"],
    still_guessed=["every size of the shaft", "where the damaged areas were", "the class society (S1 names none)"],
    min_wall=50.0, min_hole=None,
    section_axis="y", section_at=0.0, view=(0.5, -1.0, 0.5),
    role="Intermediate shaft of a car ferry's shaft line, between the gearbox or engine and the propeller shaft (S1 names the part).",
    method="A plain flanged shaft of typical proportions; no size is stated. The two clad layers (1.6 mm of Inconel 625, S1) were "
           "machined and polished, so they lie inside the drawn surface and are not marked.",
    section_suggestion="the shaft is about 200 mm across; a full-size 11 mm radial slab through a clad area (two Inconel 625 layers over steel, about 100 x 20 x 11 mm) fits T3",
    print_note="Far above FT-1 at any scale. A full-size coupon of the clad area (two 0.8 mm Inconel 625 layers over steel, up to "
               "110 x 20 x 11 mm) fits T3; the part itself is a laser-cladding repair.",
    notes="The same note describes a cargo ship's fixed propeller with a new bronze blade tip cut from plate and welded on, and two "
          "new tail shafts made for an emergency response vessel; neither is additive, so they are not cataloged.",
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.3, angtol=0.3)
