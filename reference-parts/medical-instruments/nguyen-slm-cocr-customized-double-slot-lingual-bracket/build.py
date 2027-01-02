"""Customized double-slotted lingual bracket printed by SLM in CoCr (Nguyen and Nguyen 2023, Australas Orthod J,
case report): an upper central incisor bracket with a horizontal slot and a vertical (occlusally opening) slot, both
0.018 x 0.025 in, on a base taken from the tooth's own lingual surface. Reconstruction for digital-alloy-lab issue 580.
The slots, the alloy, the printer and the finishing are stated; the base and body are a typical lingual bracket on
a mean incisor, estimated, so grade D.
Run with the CadQuery env: python build.py
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Digital workflows for 3D-printed customised double-slotted lingual appliances: a case report (Australas "
           "Orthod J 39(2):100-112)", "Nguyen VA, Nguyen TA", "2023", "https://doi.org/10.2478/aoj-2023-0029",
           "CC BY 4.0 (cited only; no figure reproduced)",
           "a virtual double-slotted lingual bracket set from the software library placed on the setup; the base "
           "made by selecting the lingual tooth surface and extruding or offsetting it, the stock base removed and "
           "the body joined to it (Meshmixer); printed in a cobalt-chromium alloy by selective laser melting on an "
           "NCL-M1100 (Chamlion, Nanjing); sandblasted with 50 um aluminum oxide at 3 bar and polished; 0.018 x "
           "0.025 in double-slotted brackets; the two slots engage two archwires in two directions; build angle "
           "near 90 degrees and no supports on the bonding base (fig. 15)"),
    Source("S2", "Wheeler's Dental Anatomy, Physiology and Occlusion, 10th ed. (tooth-measurement tables)", "Nelson SJ",
           "2015", "https://doi.org/10.1016/C2012-0-01325-2", "copyrighted, cited only",
           "mean maxillary central incisor crown: 8.5 mm mesiodistal, 7.0 mm labiolingual, 10.5 mm tall"),
]
d = {
    "slot_h": Dim(0.457, "S1 (stated): 0.018 in slot", "exact (design)"),
    "slot_d": Dim(0.635, "S1 (stated): 0.025 in slot depth", "exact (design)"),
    "pad_w": Dim(6.0, "est.: base covers most of the incisor's lingual surface mesiodistally (8.5 mm crown, S2)",
                 "+-1 mm"),
    "pad_h": Dim(5.0, "est.: base height from the cingulum toward the incisal third", "+-1 mm"),
    "pad_t": Dim(0.4, "est.: base thickness offset from the tooth surface", "+-0.15 mm"),
    "pad_r": Dim(6.0, "est.: radius of the lingual surface's mesiodistal curvature the base follows", "+-2 mm"),
    "body_w": Dim(3.0, "est.: body width mesiodistally, a usual lingual bracket", "+-0.5 mm"),
    "body_h": Dim(3.2, "est.: body height (gingival to incisal)", "+-0.5 mm"),
    "body_y": Dim(2.4, "est.: body projection lingually from the base", "+-0.4 mm"),
    "vslot_y": Dim(0.9, "est.: vertical slot's inner wall 0.9 mm from the base", "+-0.3 mm"),
}
v = lambda k: float(d[k].value)

# local frame: x mesiodistal, y lingual (away from the tooth), z toward the incisal edge
R, pt = v("pad_r"), v("pad_t")
pad = (cq.Workplane("XY").circle(R + pt).circle(R).extrude(v("pad_h")).translate((0, -R, -v("pad_h") / 2))
       .intersect(cq.Workplane("XY").box(v("pad_w"), 4.0, v("pad_h"))))  # keep the arc near y = 0
pad = pad.edges("|Y").fillet(0.8)
y0 = pt - 0.08
bw, bh, by = v("body_w"), v("body_h"), v("body_y")
body = cq.Workplane("XY").box(bw, by, bh).translate((0, y0 + by / 2, 0))
body = body.edges("|X").fillet(0.3)
# ligature grooves under the tie wings (gingival and incisal), 0.4 mm deep, between the slots and the base
for s in (1, -1):
    body = body.cut(cq.Workplane("XY").box(bw + 1, 0.5, 0.4).translate((0, y0 + 0.45, s * (bh / 2 - 0.2))))
# horizontal slot: opens lingually, runs mesiodistally, centered in height
hs = cq.Workplane("XY").box(bw + 1, v("slot_d") + 0.5, v("slot_h")).translate(
    (0, y0 + by - v("slot_d") + (v("slot_d") + 0.5) / 2, 0))
# vertical slot: opens toward the incisal edge (+z), runs mesiodistally, nearer the base
vs = cq.Workplane("XY").box(bw + 1, v("slot_h"), v("slot_d") + 0.5).translate(
    (0, y0 + v("vslot_y") + v("slot_h") / 2, bh / 2 - v("slot_d") + (v("slot_d") + 0.5) / 2))
bracket = pad.union(body).cut(hs).cut(vs)
sols = bracket.solids().vals()
assert len(sols) == 1, len(sols)
shape = cq.Workplane("XY").add(sols[0])

part = Part(
    slug="nguyen-slm-cocr-customized-double-slot-lingual-bracket",
    name="Customized double-slotted lingual bracket, upper central incisor, SLM CoCr (Nguyen and Nguyen 2023)",
    catalog_id="nguyen-slm-cocr-customized-double-slot-lingual-bracket", material="CoCr", process="SLM (LPBF)",
    grade="D",
    grade_reason="S1 states the slots (two, 0.018 x 0.025 in), the alloy, the NCL-M1100 printer, the build angle "
                 "and the finishing, and shows the design (fig. 5) without a scale. The base is the patient's own "
                 "lingual surface and the body a library bracket, neither dimensioned: drawn as a typical lingual "
                 "bracket on a mean upper central incisor, so D (with stated slots).",
    sources=S, dims=d,
    plausible=["which tooth: an upper central incisor, drawn as the example", "the base as a 6 x 5 x 0.4 mm shell "
               "curved to a 6 mm radius", "the body (3.0 x 2.4 x 3.2 mm) and its ligature grooves",
               "where the two slots sit: horizontal at mid height opening lingually, vertical near the base opening "
               "incisally"],
    pins_down=["two slots, 0.018 x 0.025 in, one per direction (S1)", "SLM CoCr on an NCL-M1100, sandblasted with "
               "50 um alumina at 3 bar and polished (S1)", "printed near 90 degrees with no supports on the bonding "
               "base (S1 fig. 15)"],
    still_guessed=["the library bracket's real body and wing shape", "the base outline, which follows each tooth"],
    min_wall=pt, min_hole=v("slot_h"), section_axis="x", section_at=0.0, view=(1.0, 1.0, 0.6),
    role="One of a full set of lingual brackets bonded to the inner surfaces of the teeth, so the appliance is not "
         "seen. Each base is the tooth's own lingual surface, so it seats in one place and can be rebonded "
         "directly; the two slots take two archwires in two directions for first- and second-order control. S1 "
         "treated an adult case with a full printed set in about a year, with one bond failure.",
    method="""
1. S1 states the slots (0.018 x 0.025 in, two per bracket) and how the base is made (an offset of the tooth's lingual
   surface joined to a library body), with no sizes for the base or body.
2. The base is a 0.4 mm shell, 6 x 5 mm, curved to a 6 mm radius, on a mean upper central incisor (S2: 8.5 mm wide).
3. The body is 3.0 x 2.4 x 3.2 mm with 0.4 mm ligature grooves; a horizontal slot (0.457 mm high, 0.635 mm deep)
   opens lingually at mid height, and a vertical one (0.457 mm wide, 0.635 mm deep) opens toward the incisal edge,
   0.9 mm from the base.
""",
    section_suggestion="the whole bracket at full size (about 6 x 3 x 5 mm)",
    print_note="""
The bracket is about 6 x 2.8 x 5 mm and fits any FT-1 bed many times over. Its two 0.457 mm slots are under FT-1's
0.80 mm line for channels that are hard to clear of powder, so they test how small an open slot FT-1 can hold. S1
printed near 90 degrees with no supports on the base, which keeps the bonding surface accurate. CoCr is the real
alloy; 316L or 17-4PH are FT-1's stand-ins.
""",
)
if __name__ == "__main__":
    finish(part, shape, HERE, tol=0.005, angtol=0.1)
