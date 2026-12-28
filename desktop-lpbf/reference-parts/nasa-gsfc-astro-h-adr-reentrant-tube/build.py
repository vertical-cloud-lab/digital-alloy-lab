"""ASTRO-H (Hitomi) adiabatic demagnetization refrigerator (ADR): DMLS Ti-6Al-4V reentrant tube for a cryogenic
gas-gap thermal switch, NASA Goddard (flight spare). Reconstruction for issue 430: three concentric thin tubes
folded into one reentrant conduction path, proportions from NASA's photo and CT (grade D: no reliable absolute
scale). Every number is a Dim with its source; run with the CadQuery env: python build.py
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Nondestructive Evaluation of Additive Manufacturing State-of-the-Discipline Report",
           "NASA (Waller, Parker, Hodges, Burke, Walker); images courtesy of GSFC", "2014-11",
           "https://ntrs.nasa.gov/citations/20140016447", "US government work, NTRS PUBLIC_USE_PERMITTED",
           "p. 8: Ti-6Al-4V reentrant tube for a cryogenic thermal switch in the ASTRO-H ADR, a flight spare, an order "
           "of magnitude cheaper and two weeks vs three months; Fig. 5 photo (end view held in a hand); Fig. 15 CT "
           "(indexing seam; half-section showing three concentric walls); Fig. 20 penetrant indications"),
    Source("S2", "Heat Switches Providing Low-Activation Power and Quick-Switching Time for Use in Cryogenic "
                 "Multi-Stage Refrigerators", "NASA GSFC (Kimball, Shirron)", "2011-06",
           "https://ntrs.nasa.gov/citations/20180001194", "US government work, NTRS GOV_PUBLIC_USE_PERMITTED",
           "the gas-gap switch's charcoal getter is thermally stood off from the rest of the getter assembly by a thin "
           "reentrant titanium tube, so a fraction of a milliwatt activates the switch"),
]
d = {
    "outer_od": Dim(40.0, "est.: S1 Fig. 5, the tube held between thumb and index finger is wider than a fingertip "
                          "and below about 70 mm (the fingertip and nail, cut by the frame, bound the scale)", "+-15 mm",
                    note="sets every other size through the ratios below"),
    "length_ratio": Dim(3.15, "S1 Fig. 15 right, CT half section 526 px long by 167 px wide", "+-0.15", unit="x OD"),
    "middle_od_ratio": Dim(190 / 230, "S1 Fig. 5, middle ring 190 px vs outer 230 px", "+-0.02", unit="x OD"),
    "inner_od_ratio": Dim(154 / 230, "S1 Fig. 5, inner ring 154 px vs outer 230 px", "+-0.02", unit="x OD"),
    "wall": Dim(1.0, "S1 Fig. 15 right, walls about 3 % of the OD in the CT; the end-face rings in Fig. 5 read "
                     "2-5 % (est.)", "+-0.4 mm"),
    "bridge_thk": Dim(2.0, "plausible end joint that folds the path (S1 Fig. 15 shows joined ends, not their size)", "unknown"),
    "bridge_recess": Dim(3.0, "plausible: joints recessed so both gaps look open at the end face, as in S1 Fig. 5",
                         "unknown"),
    "foot_od_ratio": Dim(1.15, "S1 Fig. 15 right, walls flare into a foot at one end (est. size)", "+-0.05", unit="x OD"),
    "foot_thk": Dim(2.0, "est.", "+-1 mm"),
    "inner_overhang": Dim(3.0, "S1 Fig. 15 right, the inner wall's tabs stand above the outer walls", "+-1.5 mm"),
}
OD = d["outer_od"].value
L = d["length_ratio"].value * OD
t = d["wall"].value
r_o, r_m, r_i = OD / 2, d["middle_od_ratio"].value * OD / 2, d["inner_od_ratio"].value * OD / 2
bt, rec = d["bridge_thk"].value, d["bridge_recess"].value
FO, FT = d["foot_od_ratio"].value * OD, d["foot_thk"].value
oh = d["inner_overhang"].value


def tube(ro, ri, z0, z1):
    return cq.Workplane("XY").workplane(offset=z0).circle(ro).circle(ri).extrude(z1 - z0)


outer = tube(r_o, r_o - t, 0, L)
middle = tube(r_m, r_m - t, 0, L)
inner = tube(r_i, r_i - t, 0, L + oh)
foot = tube(FO / 2, r_o - t, 0, FT)
bridge_top = tube(r_o - t + 0.01, r_m - 0.01, L - rec - bt, L - rec)     # middle -> outer, top end
bridge_bot = tube(r_m - t + 0.01, r_i - 0.01, rec, rec + bt)             # inner -> middle, bottom end
part_shape = outer.union(middle).union(inner).union(foot).union(bridge_top).union(bridge_bot)

gap_om = (r_o - t) - r_m
gap_mi = (r_m - t) - r_i
part = Part(
    slug="nasa-gsfc-astro-h-adr-reentrant-tube",
    name="ASTRO-H ADR thermal-switch reentrant tube, DMLS Ti-6Al-4V (NASA GSFC, flight spare)",
    catalog_id="nasa-gsfc-astro-h-adr-reentrant-tube",
    material="Ti-6Al-4V",
    process="LPBF (DMLS, outside vendor)",
    grade="D",
    grade_reason="proportions (three concentric walls, ring ratios, length 3.15 x OD) are read from NASA's photo and CT "
                 "(S1 Figs. 5 and 15), but no dimension is published and the only scale is a hand, which bounds the OD "
                 "to roughly 25-70 mm; a 40 mm OD is drawn.",
    sources=S,
    dims=d,
    plausible=["the end joints: the middle tube joined to the outer at one end and to the inner at the other, each "
               "recessed 3 mm (the topology a reentrant tube needs; S1 shows joined ends but not their form)",
               "the foot flange size", "a uniform 1.0 mm wall on all three tubes"],
    pins_down=["topology: three concentric Ti-6Al-4V tubes printed as one part, giving a folded (reentrant) "
               "conduction path in a short length (S1 Figs. 5, 15; S2 explains why: thermal stand-off)",
               "ring ratios at the end face: middle/outer 0.83, inner/outer 0.67, inner bore about 0.62 x OD (S1 Fig. 5)",
               "length about 3.15 x the OD (S1 Fig. 15)", "a printing seam along the inner wall (indexing seam, "
               "S1 Figs. 15 and 20)"],
    still_guessed=["absolute size (OD 25-70 mm; 40 mm drawn)", "wall thickness (1.0 mm +-0.4)",
                   "whether this is the getter's stand-off tube (S2) or another reentrant member of the switch"],
    min_wall=t,
    min_hole=round(min(gap_om, gap_mi), 2),
    section_axis="y",
    view=(1.0, -0.9, 0.5),
    role="Part of a gas-gap heat switch in the adiabatic demagnetization refrigerator of the Soft X-ray Spectrometer on "
         "ASTRO-H (Hitomi, launched 2016): the switch opens and closes the thermal link between ADR stages, and a "
         "thin reentrant titanium tube stands the switch's getter off from its heat sink so it activates on very "
         "little power (S2). GSFC's printed Ti-6Al-4V version is a flight spare, made for a tenth of the cost of the "
         "machined and welded part in two weeks instead of three months (S1).",
    method="""
1. S1 Fig. 5 (end view, 309 px image): outer ring 230 px across, middle 190 px, inner 154 px, inner bore 144 px;
   the dark gaps between the rings are open at the end face.
2. S1 Fig. 15 (right, CT half section): three walls on each side, the part 526 px long by 167 px wide (3.15 x
   the OD), walls about 3 % of the OD, a flared foot at one end and the inner tube's tabs standing proud at the
   other.
3. Absolute scale is the weak point: in Fig. 5 the tube is wider than the fingertip holding it and the cut-off
   fingertip and nail bound the OD below about 70 mm. A 40 mm OD is drawn (+-15 mm).
4. The reentrant topology needs the middle tube joined to the outer at one end and to the inner at the other;
   those joints are drawn 3 mm in from each end so both gaps look open at the end face, as in Fig. 5.
""",
    section_suggestion="the bottom 11 mm of the tube (foot, three walls and the inner bridge; 46 mm OD) on the T3 plate",
    print_note="""
At about 46 x 46 x 129 mm it does not fit FT-1 whole (too tall for every bed; too long for the T3 plate lying
down). The bottom 11 mm (the foot, the three 1 mm walls with 2-2.5 mm gaps and the recessed inner-to-middle
joint) fits the T3 plate at full size and tests exactly what made the part hard: thin concentric walls and narrow
annular gaps that must be cleared of powder. Ti-6Al-4V is not an FT-1 alloy yet; 316L stands in.
""",
    images=[("ref-ntrs-20140016447-fig5.jpg", "S1", "US government work, public use permitted (NTRS); photo courtesy of GSFC",
             "S1 Fig. 5, the printed reentrant tube seen end-on, held in a hand"),
            ("ref-ntrs-20140016447-fig15.jpg", "S1", "US government work, public use permitted (NTRS); images courtesy of GSFC",
             "S1 Fig. 15, CT of the indexing seam (left) and a half section showing the three walls (right)")],
)

if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(part_shape.val()), HERE, tol=0.02, angtol=0.15)
