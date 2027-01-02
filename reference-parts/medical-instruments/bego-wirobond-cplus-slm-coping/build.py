"""SLM CoCr cylindrical crown coping (BEGO Wirobond C+), from the profilometer fit study of Gholamrezaei et al. 2020.
Reconstruction for digital-alloy-lab issue 580 (medical instruments, dental and other devices). The brass die and the
coping are dimensioned in the paper's Methods, so the coping is drawn on that die.
Run with the CadQuery env: python build.py
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402
import dental  # noqa: E402

S = [
    Source("S1", "Fit of cobalt-chromium copings fabricated by the selective laser melting technology and casting "
           "method: a comparative evaluation using a profilometer (Dent Res J 17(3):200-207)",
           "Gholamrezaei K, Vafaee F, Fathi Afkari B, Firouz F, Seif M", "2020-05",
           "https://pmc.ncbi.nlm.nih.gov/articles/PMC7386369/", "CC BY-NC-SA 4.0 (cited only; no figure reproduced)",
           "Methods: brass die 8 mm across at the tip and 10 mm at the base, 10 mm axial wall, 6 deg taper, 0.5 mm "
           "round shoulder; coping walls and occlusal surface 0.5 mm; 30 um cement space starting 1 mm above the "
           "margin; Wirobond C+ (Co 63.9, Cr 24.7, W 5.4, Mo 5 wt%), 20 um layers. Fig. 1 die, Fig. 4 CAD coping"),
    Source("S2", "510(k) K123929, BEGOPAL+ (palladium-containing CoCr powder for selective laser melting); its "
           "predicate list names Wirobond C+ as 510(k)-exempt", "US FDA", "2013-03-14",
           "https://www.accessdata.fda.gov/scripts/cdrh/cfdocs/cfpmn/pmn.cfm?ID=K123929", "US-gov public domain",
           "regulatory route for SLM CoCr dental alloys (21 CFR 872.3710, product code EJH)"),
]
d = {
    "die_base_dia": Dim(10.0, "S1 Methods (stated): 10 mm at the base", "+-0.05 mm"),
    "die_tip_dia": Dim(8.0, "S1 Methods (stated): 8 mm at the tip", "+-0.05 mm"),
    "axial_wall": Dim(10.0, "S1 Methods (stated): 10 mm axial wall length (6 deg taper)", "+-0.1 mm"),
    "shoulder_w": Dim(0.5, "S1 Methods (stated): 0.5 mm round shoulder margin", "+-0.1 mm"),
    "tip_edge_r": Dim(0.5, "est.: a turned die's rounded occlusal edge (not stated)", "+-0.3 mm"),
    "wall": Dim(0.5, "S1 Methods (stated): coping walls and occlusal surface 0.5 mm", "+-0.02 mm"),
    "cement_gap": Dim(0.03, "S1 Methods (stated): 30 um cement space", "+-0.01 mm"),
    "gap_starts_above": Dim(1.0, "S1 Methods (stated): the cement space starts 1 mm above the margin", "+-0.1 mm"),
}
v = lambda k: float(d[k].value)
prof = dental.die_profile(v("die_base_dia"), v("die_tip_dia"), v("axial_wall"), margin="shoulder",
                          margin_w=v("shoulder_w"), top_round=v("tip_edge_r"), base_h=2.0)
coping, die = dental.revolved_coping(prof, v("wall"), v("cement_gap"), gap_starts_above=v("gap_starts_above"),
                                     r_margin=v("die_base_dia") / 2 + v("shoulder_w"))

part = Part(
    slug="bego-wirobond-cplus-slm-coping",
    name="SLM CoCr cylindrical crown coping (BEGO Wirobond C+; in-vitro fit study on a 6 deg brass die)",
    catalog_id="bego-wirobond-cplus-slm-coping", material="CoCr", process="SLM (LPBF)",
    grade="B",
    grade_reason="the die (10 and 8 mm diameters, 10 mm axial wall, 0.5 mm shoulder) and the coping (0.5 mm walls, "
                 "30 um cement space from 1 mm above the margin) are stated in S1's Methods. Estimated: only the "
                 "0.5 mm rounding of the die's occlusal edge.",
    sources=S, dims=d,
    plausible=["the rounded occlusal edge of the die (0.5 mm)",
               "the coping's margin ending flush with the shoulder's outer edge"],
    pins_down=["an 11 mm across, 10.5 mm tall CoCr thimble with 0.5 mm walls and a shoulder margin (S1)",
               "the zero-gap band 1 mm tall at the margin, then a 30 um cement space (S1)"],
    still_guessed=["the build orientation and supports (not stated)",
                   "S1 says the files went to BEGO but names an EOSINT M270 as the machine; which machine built "
                   "the copings is not settled"],
    min_wall=v("wall"), min_hole=None, section_axis="y", view=(1, -1.1, 0.9),
    role="A metal-ceramic crown coping printed in BEGO's Wirobond C+ CoCr, made in S1 to compare the marginal fit of "
         "laser-melted copings (67 um mean marginal gap) with cast ones (133 um). The same alloy and process make "
         "BEGO's commercial crown and bridge frameworks.",
    method="""
1. S1 dimensions the brass master die: 10 mm at the base, 8 mm at the tip, a 10 mm axial wall (6 deg taper) and a
   0.5 mm round shoulder. The die is drawn with a short root below the shoulder.
2. The coping's inside follows the die with no gap for the first 1 mm above the margin and a 30 um cement space
   above that; its outside is 0.5 mm further out (shapely buffers of the half-profile, revolved). It ends flush
   with the outer edge of the shoulder.
""",
    section_suggestion="the whole coping at full size: 11 mm across and 10.5 mm tall, on the D25 sleeve or D40 plate",
    print_note="""
About 11 mm across and 10.5 mm tall: it fits whole at full size on all three FT-1 beds (upright on the D25 sleeve
or D40 plate; within the T3 plate's 11 mm only lying on its side). Upright, the closed occlusal end is a 10 mm
flat roof over the cavity and needs supports inside, or print it tilted. The 0.5 mm walls are a fair test.
""",
)
if __name__ == "__main__":
    finish(part, coping, HERE, tol=0.01, angtol=0.1)
