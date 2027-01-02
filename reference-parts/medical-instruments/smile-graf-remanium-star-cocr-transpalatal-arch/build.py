"""Laser-melted Remanium Star CoCr transpalatal arch with palatal-only bonding pads on the upper first molars (Graf
2017, APOS Trends Orthod, figs. 12-16). Reconstruction for digital-alloy-lab issue 580 (medical instruments).
The paper states the layout (bonding sites on the molars "not completely circular, but only palatal", a connector
between the molars, de-bonding buttons, an optional springy section) and the process, but no sizes; wire and pad
sizes come from the same group's 2018 printed appliance and the arch from mean tooth sizes, so this is grade D.
Run with the CadQuery env: python build.py
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402
import dental  # noqa: E402
import ortho  # noqa: E402

S = [
    Source("S1", "Direct printed metal devices - the next level of computer-aided design and computer-aided manufacturing "
           "applications in the orthodontic care (APOS Trends Orthod 7(6):253-259)", "Graf S", "2017",
           "https://doi.org/10.4103/apos.apos_115_17", "CC BY-NC-SA 3.0 (cited only; no figure reproduced)",
           "Clinical application, trans palatal arch, figs. 12-16: the bonding site on the molars is designed 'not "
           "completely circular, but only palatal', allowing an immediate start of fixed treatment; part or all of "
           "the connector may be replaced by a springy (NiTi) wire, or the TPA laser sintered in Rematitan with a "
           "longer connector. Materials and methods: Trios 2 scan, 3Shape appliance designer, Concept Laser, "
           "Remanium Star CL (Co 60.5, Cr 28, W 9, Si 1.5 wt%; yield 635 MPa, UTS 1030 MPa, E 230 GPa, 8.6 g/cm3), "
           "cleaned of powder and polished, bonding sites sandblasted; 'no undercut below the equator of the tooth'; "
           "a thinner section on the molar band as an 'emergency exit' and small de-bonding spikes or buttons"),
    Source("S2", "CAD-CAM design and 3-dimensional printing of mini-implant retained orthodontic appliances (Am J Orthod "
           "Dentofacial Orthop 154(6):877-882)", "Graf S, Vasudavan S, Wilmes B", "2018",
           "https://doi.org/10.1016/j.ajodo.2018.07.013", "copyrighted, cited only",
           "same group and process: 1.2 mm connecting wires, 0.7 mm molar ring, 0.05 mm bonding space; used as the "
           "analog for the sizes S1 does not state"),
    Source("S3", "Wheeler's Dental Anatomy, Physiology and Occlusion, 10th ed. (tooth-measurement tables)", "Nelson SJ",
           "2015", "https://doi.org/10.1016/C2012-0-01325-2", "copyrighted, cited only",
           "mean maxillary crown sizes (MAX_TEETH in _lib/dental.py): first molar 10.0 mm mesiodistal, 11.0 mm "
           "buccolingual, 7.5 mm tall"),
]
d = {
    "wire_dia": Dim(1.2, "S2 Methods (stated for the same group's printed appliance): connecting wires 1.2 mm; S1 "
                         "gives no connector size", "+-0.3 mm"),
    "pad_t": Dim(0.7, "S2 Methods (stated for the same group's printed appliance): ring 0.7 mm thick; used for the "
                      "palatal pad", "+-0.2 mm"),
    "bond_gap": Dim(0.05, "S2 (stated for the same group's appliance): 0.05 mm bonding space", "+-0.02 mm"),
    "pad_h": Dim(4.0, "est.: pad height, occlusal to gingival, on the palatal surface above the height of contour "
                      "(S1: no undercut below the equator)", "+-1.0 mm"),
    "pad_z0": Dim(1.5, "est.: pad's occlusal edge 1.5 mm from the occlusal plane, clear of the palatal cusps' tips",
                  "+-0.7 mm"),
    "pad_keep": Dim(0.5, "S1 (stated): palatal only; drawn as the palatal half of a ring (mesiopalatal to "
                         "distopalatal line angle)", "+-0.1", unit="ratio"),
    "button_dia": Dim(1.2, "est.: S1 names de-bonding buttons, no size; a 1.2 mm dome on each pad", "+-0.5 mm"),
    "arch_w": Dim(60.0, "est.: mean maxillary arch across the tooth centers (S3 sizes on the same arch as the hyrax "
                        "reconstruction, unscaled for this permanent-dentition case)", "+-4 mm"),
    "arch_d": Dim(42.0, "est.: mean maxillary arch depth, incisors to the end of the arch", "+-3 mm"),
    "arch_p": Dim(2.6, "est.: arch-form exponent (rounder front than a parabola)", "+-0.3", unit="-"),
    "vault_z": Dim(15.0, "est.: palatal vault about 15 mm above the occlusal plane at the first molars", "+-2 mm"),
    "clearance": Dim(2.0, "est.: connector stands about 2 mm off the palatal mucosa, as a usual TPA", "+-1 mm"),
}
v = lambda k: float(d[k].value)

W, Dp, P = v("arch_w"), v("arch_d"), v("arch_p")
teeth, inward = ortho.make_arch(dental.MAX_TEETH, W, Dp, P)
g, t_pad, wd = v("bond_gap"), v("pad_t"), v("wire_dia")
z0, ph = v("pad_z0"), v("pad_h")
zm = z0 + ph / 2
z_top = v("vault_z") - v("clearance") - wd / 2
body = None
ends = {}
for s in (1, -1):
    x, y, a, md, bl, _ = teeth[(s, "first molar")]
    sg = ortho.inward_sign(x, y, a, inward)
    pad = ortho.pad_on_tooth(x, y, a, md, bl, g, t_pad, z0, ph, sg, keep=v("pad_keep"))
    body = pad if body is None else body.union(pad)
    # de-bonding button on the pad's palatal face, near its occlusal edge
    bp = inward(x, y, bl / 2 + g + t_pad - 0.15)
    btn = cq.Workplane("XY").add(cq.Solid.makeSphere(v("button_dia") / 2, cq.Vector(bp[0], bp[1], z0 + 1.0),
                                                     angleDegrees1=-90, angleDegrees2=90))
    body = body.union(btn)
    ends[s] = inward(x, y, bl / 2 + g + t_pad + wd / 2 - 0.35)
yc = 0.5 * (ends[1][1] + ends[-1][1])
# connector: from the middle of each pad's palatal face, up the palatal slope, across the vault (plain bar; S1
# describes no loop)
pts = []
for f, zf in ((1.0, zm), (0.78, zm + 0.45 * (z_top - zm)), (0.5, zm + 0.85 * (z_top - zm)), (0.2, z_top)):
    pts.append((ends[1][0] * f, yc + (ends[1][1] - yc) * f, zf))
path = pts + [(0.0, yc, z_top)] + [(-p[0], p[1], p[2]) for p in reversed(pts)]
path = ortho.smooth_path(path, n=4)
body = body.union(ortho.wire3d(path, wd))
shape = ortho.one_solid(body)

part = Part(
    slug="smile-graf-remanium-star-cocr-transpalatal-arch",
    name="Laser-melted Remanium Star CoCr transpalatal arch with palatal bonding pads (Graf 2017)",
    catalog_id="smile-graf-remanium-star-cocr-transpalatal-arch", material="CoCr", process="LPBF (laser melting)",
    grade="D",
    grade_reason="S1 states the layout (palatal-only bonding sites on the first molars, one connector between them, "
                 "de-bonding buttons) and the alloy and process, and shows the appliance in figs. 12-16, but gives no "
                 "size and no scale. The connector and pad sizes are the same group's 2018 values (S2), the arch is "
                 "a mean maxillary arch (S3 sizes) and the connector's course is estimated: D.",
    sources=S, dims=d,
    plausible=["the connector as a plain 1.2 mm bar about 2 mm off the vault (a usual TPA; no loop is drawn since "
               "S1 describes none)", "the pads as the palatal half of a 0.7 mm ring, 4 mm tall",
               "one 1.2 mm de-bonding button per pad", "the mean maxillary arch and a 15 mm vault height"],
    pins_down=["a one-piece printed TPA: palatal-only bonded pads on both upper first molars joined by one connector "
               "across the palate (S1)", "Remanium Star CL CoCr, laser melted on a Concept Laser machine, polished, "
               "bonding faces sandblasted (S1)"],
    still_guessed=["the patient's arch, molar size and palatal vault", "the connector's diameter and course",
                   "pad height and outline", "the button's size and place"],
    min_wall=t_pad, min_hole=None, section_axis="y", section_at=teeth[(1, "first molar")][1],
    view=(0.45, 1.0, 0.55),
    role="A transpalatal arch holds the two upper first molars together across the palate, as anchorage while the "
         "front teeth are moved (here canine retraction and alignment, incisor torque, then a bonded retainer). "
         "S1's printed version is bonded to the molars' palatal surfaces instead of using cemented bands, so fixed "
         "treatment can start at the same visit.",
    method="""
1. S1 gives the layout: bonding sites only on the palatal surfaces of the first molars and one connector between
   them; no sizes. Teeth are mean maxillary crowns (S3) on a 60 x 42 mm arch with exponent 2.6.
2. Each pad is the palatal half of a 0.7 mm ring (S2's ring thickness) with S2's 0.05 mm bonding space, 4 mm tall,
   starting 1.5 mm from the occlusal plane, so it stays above the height of contour (S1: no undercut below the
   equator). A 1.2 mm button on each pad stands for S1's de-bonding buttons.
3. The 1.2 mm connector (S2's wire) leaves the middle of each pad, climbs the palatal slope and crosses the vault
   about 2 mm below a 15 mm-high palate (a smooth spline through five points per side).
""",
    section_suggestion="one pad with the first 15 mm of connector at full size (about 12 x 15 x 8 mm), on the D40 "
                       "plate",
    print_note="""
The whole arch is about 45 mm across the molars, 12 mm front to back and 12 mm tall, so it does not fit FT-1's beds at
full size (T3 is 11 mm tall; D40 is 36 mm across). A pad with the start of the connector fits the D40 plate at full
size, and the whole appliance fits T3 lying on its side at about 0.8 scale. The 0.7 mm pad and 1.2 mm bar are above
FT-1's thresholds; the bar's span across the vault is a long overhang and needs supports, as S1's appliances had.
CoCr is the real alloy; 316L or 17-4PH are FT-1's stand-ins.
""",
)
if __name__ == "__main__":
    finish(part, shape, HERE, tol=0.02, angtol=0.15)
