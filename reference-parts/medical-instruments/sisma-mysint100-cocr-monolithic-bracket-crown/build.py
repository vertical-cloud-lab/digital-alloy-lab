"""Monolithic SLM CoCr coping with an integrated orthodontic bracket (premolar) and buccal tube (molar), printed on a
Sisma Mysint100 from BEGO Mediloy S-Co, from Misir et al. 2026 (Materials). Drawn on the study's two standardized
dies. Reconstruction for digital-alloy-lab issue 580. Run with the CadQuery env: python build.py
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402
import dental  # noqa: E402

S = [
    Source("S1", "Mechanical Performance of a Monolithic 3D-Printed Orthodontic Bracket-Crown System: An In-Vitro "
           "Study (Materials 19(8):1584)", "Misir SE, Gorgulu S, Ayyildiz S, Duran GS, Topsakal KG", "2026",
           "https://doi.org/10.3390/ma19081584", "CC BY 4.0 (cited only; no figure reproduced)",
           "Methods: standardized dies with 6 deg convergence and a 1 mm chamfer finish line, molar 6.33 x 8.015 x "
           "10.15 mm and premolar 5 x 7.2 x 9.2 mm; Co-Cr copings with integrated brackets or tubes by SLM on a "
           "Sisma Mysint100, Mediloy S-Co, 30 um layers, 125 W, built at 45 deg; comparison stainless brackets and "
           "tubes 0.022 in slot, Roth. Coping thickness, cement space and the integrated attachment's size are not "
           "stated"),
]
d = {
    "pm_md": Dim(5.0, "S1 Methods (stated): premolar die 5 mm (taken as mesiodistal, at the finish line)", "+-0.05 mm"),
    "pm_bl": Dim(7.2, "S1 Methods (stated): premolar die 7.2 mm (buccolingual)", "+-0.05 mm"),
    "pm_h": Dim(9.2, "S1 Methods (stated): premolar die height 9.2 mm", "+-0.05 mm"),
    "m_md": Dim(6.33, "S1 Methods (stated): molar die 6.33 mm (mesiodistal)", "+-0.05 mm"),
    "m_bl": Dim(8.015, "S1 Methods (stated): molar die 8.015 mm (buccolingual)", "+-0.05 mm"),
    "m_h": Dim(10.15, "S1 Methods (stated): molar die height 10.15 mm", "+-0.05 mm"),
    "conv_half": Dim(3.0, "S1 Methods (stated): 6 deg total convergence, 3 deg per wall", "+-0.5 deg", unit="deg"),
    "chamfer": Dim(1.0, "S1 Methods (stated): 1 mm chamfer finish line (not drawn: the coping ends at the margin "
                        "plane)", "+-0.1 mm"),
    "wall": Dim(0.5, "est.: usual minimum metal-ceramic coping thickness (not stated in S1)", "+-0.2 mm"),
    "gap": Dim(0.05, "est.: usual cement space (not stated in S1)", "+-0.03 mm"),
    "slot_h": Dim(0.559, "S1 Methods (stated): 0.022 in slot of the comparison attachments (0.559 mm), assumed "
                         "for the integrated ones", "+-0.03 mm"),
    "slot_depth": Dim(1.4, "est.: slot depth of a 0.022 in bracket", "+-0.3 mm"),
    "bkt_w": Dim(3.0, "est.: bracket mesiodistal width (typical premolar bracket)", "+-0.4 mm"),
    "bkt_h": Dim(3.0, "est.: bracket occlusogingival height", "+-0.4 mm"),
    "bkt_out": Dim(2.4, "est.: bracket height off the crown surface (base to slot face)", "+-0.4 mm"),
    "tube_l": Dim(4.0, "est.: buccal tube length (mesiodistal)", "+-0.5 mm"),
    "tube_hole_h": Dim(0.559, "S1 (stated): 0.022 in slot tube, rectangular hole 0.559 mm tall", "+-0.03 mm"),
    "tube_hole_w": Dim(0.711, "est.: 0.028 in, the usual width of a rectangular tube hole", "+-0.03 mm"),
    "tube_w": Dim(2.8, "est.: tube outer size (width, height)", "+-0.4 mm"),
    "top_round": Dim(1.5, "est.: rounded occlusal line angle of the die (not stated); 1.5 mm keeps the coping's "
                         "dome one piece", "+-0.7 mm"),
    "att_z": Dim(4.6, "est.: attachment centered at about half the die height", "+-1.5 mm"),
}
v = lambda k: float(d[k].value)


def one_solid(body):
    sols = body.solids().vals()
    assert len(sols) == 1, f"{len(sols)} separate solids"
    return cq.Workplane("XY").add(sols[0])


t = math.tan(math.radians(v("conv_half")))
g, wl = v("gap"), v("wall")


def cop(md, bl, h):
    return dental.coping(md, bl, h, wl, taper_deg=v("conv_half"), top_round=v("top_round"), cement_gap=g)


def outer_half_bl(bl, z):
    return (bl - 2 * z * t) / 2 + g + wl


zc = v("att_z")
# premolar: coping plus a bracket on the buccal (+y) face
pm = cop(v("pm_md"), v("pm_bl"), v("pm_h"))
yb = outer_half_bl(v("pm_bl"), zc) - 0.3
bk = (cq.Workplane("XY").box(v("bkt_w"), v("bkt_out") + 0.3, v("bkt_h"), centered=(True, False, True))
      .translate((0, yb, zc)))
slot = (cq.Workplane("XY").box(v("bkt_w") + 1, v("slot_depth"), v("slot_h"), centered=(True, False, True))
        .translate((0, yb + v("bkt_out") + 0.3 - v("slot_depth"), zc)))
pm = pm.union(bk.cut(slot)).translate((-8.0, 0, 0))
# molar: coping plus a rectangular buccal tube
mo = cop(v("m_md"), v("m_bl"), v("m_h"))
yt = outer_half_bl(v("m_bl"), zc) - 0.3
tube = (cq.Workplane("XY").box(v("tube_l"), v("tube_w") + 0.3, v("tube_w"), centered=(True, False, True))
        .translate((0, yt, zc)))
hole = (cq.Workplane("XY").box(v("tube_l") + 1, v("tube_hole_w"), v("tube_hole_h"), centered=(True, False, True))
        .translate((0, yt + 0.3 + v("tube_w") / 2 - v("tube_hole_w") / 2, zc)))
mo = mo.union(tube.cut(hole)).translate((8.0, 0, 0))
shape = cq.Workplane("XY").add(cq.Compound.makeCompound([one_solid(pm).val(), one_solid(mo).val()]))

part = Part(
    slug="sisma-mysint100-cocr-monolithic-bracket-crown",
    name="Monolithic SLM CoCr coping with integrated bracket (premolar) and buccal tube (molar), Sisma Mysint100 "
         "(Misir et al. 2026; two standardized dies)",
    catalog_id="sisma-mysint100-cocr-monolithic-bracket-crown", material="CoCr", process="SLM (LPBF)",
    grade="B",
    grade_reason="the two dies (molar 6.33 x 8.015 x 10.15 mm, premolar 5 x 7.2 x 9.2 mm, 6 deg convergence, 1 mm "
                 "chamfer) and the 0.022 in slot are stated in S1; the copings follow the dies. Estimated: the coping "
                 "thickness (0.5 mm), cement space (0.05 mm), the bracket and tube outlines and sizes, their height on "
                 "the crown, and the shape of the dies' sections (taken as ellipses).",
    sources=S, dims=d,
    plausible=["dies as elliptical frustums (S1 gives only three dimensions per die)",
               "a plain rectangular bracket body with a 0.559 mm slot, and a rectangular tube with a 0.559 x 0.711 mm "
               "hole, in place of the real attachment outlines (tie wings, hook, base curvature)",
               "the 1 mm chamfer not drawn (the coping ends at the margin plane)"],
    pins_down=["the two die sizes and 6 deg convergence that the copings sit on, and a 0.022 in slot (S1)",
               "the build: Mysint100, Mediloy S-Co, 30 um layers, 45 deg orientation (S1)"],
    still_guessed=["coping thickness and cement space", "bracket/tube dimensions and position", "the die cross-section "
                   "shape"],
    min_wall=min(wl, v("slot_h")), min_hole=min(v("slot_h"), v("tube_hole_h")), section_axis="x", section_at=-8.0,
    view=(1.0, -1.2, 0.9),
    role="A metal-ceramic crown substructure with the orthodontic attachment printed in one piece, so the tooth can be "
         "crowned and moved without bonding a separate bracket onto porcelain. S1 tested the shear strength of the "
         "monolithic bracket-crown against brackets bonded to porcelain and to enamel.",
    method="""
1. S1 states two dies: molar 6.33 x 8.015 x 10.15 mm and premolar 5 x 7.2 x 9.2 mm, 6 deg convergence, 1 mm chamfer.
2. Each die is an elliptical frustum (base widths as stated, 3 deg per wall); the coping is a 0.5 mm shell over it with
   a 0.05 mm cement space (both estimated).
3. The premolar gets a 3 x 3 mm bracket body 2.4 mm proud of the crown with a 0.559 mm slot (0.022 in); the molar a
   rectangular buccal tube 4 mm long with a 0.559 x 0.711 mm hole. Both are drawn at half the die height.
""",
    section_suggestion="the premolar coping with its bracket, about 6 x 10 x 9 mm, at full size on the D25 sleeve",
    print_note="""
Each coping is about 7 x 10 x 10 mm and fits any FT-1 plate at full size; the pair fits T3 and D40 side by side.
Print occlusal end up (open margin down) or at 45 deg as S1's builds were. The 0.5 mm wall is above FT-1's 0.40 mm
near-limit line; the 0.559 mm slot is above its 0.4 mm hole limit but too fine to print true to size, which is a good
test of how a real bracket slot would come out. CoCr is the real alloy; 316L or 17-4PH are FT-1 stand-ins.
""",
)
if __name__ == "__main__":
    finish(part, shape, HERE, tol=0.01, angtol=0.1)
