"""Personalized upper second-premolar bracket printed by SLM in CoCr on a FastForm DeskFab X1 (Nguyen et al. 2026,
Sci Rep): the in-vitro study of slot fidelity and friction that printed 36 of them from one design and compared
them with 36 cast brackets. Reconstruction for digital-alloy-lab issue 580 (medical instruments).
The slot (0.48 mm high, 0.66 mm deep, 2.00 mm long), the machine, the laser settings, the build orientation and the
supports are stated; the pad outline and the body's blocks are scaled from the paper's fig. 1A (the design, facial
view) against the 2.00 mm slot length, so grade C; only the in-out depths are estimated.
Run with the CadQuery env: python build.py
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Slot fidelity and ligation-dependent tribology in personalized brackets made by casting versus "
           "selective laser melting: an in vitro study (Sci Rep 16:4780)",
           "Nguyen VA, Tran MN, Pham NTM, Ha TBN, Hoang V, Vuong TQT", "2026",
           "https://doi.org/10.1038/s41598-025-34810-w", "CC BY 4.0 (text read through PMC12873377; fig. 1 and 2 "
           "measured from the publisher's image files, not reproduced)",
           "Methods: a second-premolar personalized bracket designed from a premolar crown in the Autolign library; "
           "nominal slot height 480 um (0.0189 in), depth 660 um (0.0260 in), mesiodistal slot length 2.00 mm; 72 "
           "brackets from one design. SLM: cobalt-chromium powder on a DeskFab X1 (FastForm 3D Technology), single "
           "300 W CW fiber laser, 60 um spot, 950 mm/s, 50 um hatch, 50 um layers; built at 90 degrees with the "
           "lateral surface down and 0.4 mm support struts on it; stress-relief heat treatment; supports removed "
           "and the lateral surface deburred; 72 h rotary tumbling. Results: SLM slot height 421.47 +- 32.03 um "
           "against 480 um nominal (cast 480.88 +- 73.90 um); slot-wall angle error larger on the supported side. "
           "Fig. 1A (the casting-pattern design, facial view): the pad outline, the two wings either side of the "
           "slot, the D-shaped end of one wing and a lower ledge beside the other, measured at 78 px/mm"),
]
# Fig. 1A of S1 (CC BY; the casting-pattern design, facial view, the slot running up the page) measured in its own
# pixels, scaled so the bracket body is the stated 2.00 mm slot length tall (160 px, so 78 px/mm). Check: the slot
# opening then reads 35 px = 0.45 mm against the stated 0.48 mm.
PX = 78.0
# pad outline traced from fig. 1A (image px: x across the page, y down the page), clockwise from the top
PAD_PX = [(417, 2), (469, 2), (503, 8), (542, 20), (576, 38), (598, 56), (613, 74), (621, 92), (626, 110), (629, 134),
          (629, 164), (628, 194), (626, 218), (621, 242), (613, 260), (601, 284), (587, 302), (568, 320), (539, 338),
          (508, 350), (470, 362), (452, 376), (425, 388), (395, 392), (360, 389), (328, 380), (305, 368), (292, 356),
          (283, 344), (275, 326), (268, 308), (264, 290), (263, 260), (263, 230), (264, 200), (266, 158), (268, 128),
          (271, 110), (275, 92), (281, 74), (288, 62), (296, 50), (307, 38), (322, 26), (350, 14), (371, 8)]
SLOT_PX = (415.5, 170.0)  # slot center in fig. 1A: the model origin
d = {
    "slot_h": Dim(0.48, "S1 Methods (stated): nominal slot height 480 um (0.0189 in); fig. 1A at 78 px/mm reads "
                        "0.45 mm", "exact (design); as printed 0.421 +- 0.032 mm (S1 Results)"),
    "slot_d": Dim(0.66, "S1 Methods (stated): nominal slot depth 660 um (0.0260 in)", "exact (design)"),
    "slot_l": Dim(2.00, "S1 Methods (stated): mesiodistal slot length 2.00 mm; fig. 1A shows the slot running the "
                        "body's full width, so the body is 2.00 mm mesiodistally (the scale for the rest)",
                  "exact (design)"),
    "pad_md": Dim(5.0, "S1 fig. 1A, scaled from the slot length: the pad outline spans 390 px mesiodistally (traced, "
                       "a rounded outline from the premolar crown it was designed on)", "+-0.4 mm"),
    "pad_og": Dim(4.7, "S1 fig. 1A, scaled: 366 px occlusogingivally", "+-0.4 mm"),
    "pad_t": Dim(0.4, "est.: pad thickness of a personalized printed base (a side view is not shown)", "+-0.15 mm"),
    "pad_r": Dim(9.0, "est.: radius of the premolar's buccal convexity the pad follows (mesiodistal)", "+-3 mm"),
    "wing_a": Dim(0.96, "S1 fig. 1A, scaled: the wing on the step side of the slot, 75 px", "+-0.15 mm"),
    "wing_b": Dim(1.48, "S1 fig. 1A, scaled: the wing on the other side of the slot, 117 px, its outer corners "
                        "rounded (a D-shaped end)", "+-0.15 mm"),
    "wing_b_r": Dim(0.55, "S1 fig. 1A, scaled: the D end's corner radius, about 43 px", "+-0.15 mm"),
    "step_w": Dim(0.64, "S1 fig. 1A, scaled: a lower ledge beside the first wing, 50 px", "+-0.15 mm"),
    "step_y": Dim(1.0, "est.: the ledge's projection from the pad (it reads lower than the wings in fig. 1A's shading; "
                       "no side view is shown)", "+-0.3 mm"),
    "body_y": Dim(1.9, "est.: wing projection from the pad's outer face to the labial face (in-out; no side view)",
                  "+-0.4 mm"),
}
v = lambda k: float(d[k].value)

# local frame: x mesiodistal (fig. 1A's page vertical, up = +x), y out of the tooth (buccal), z occlusogingival
# (fig. 1A's page horizontal, right = +z; which side is occlusal is not stated); the pad's outer face is near y = 0
R, pt = v("pad_r"), v("pad_t")
outline = [((x - SLOT_PX[0]) / PX, -(y - SLOT_PX[1]) / PX) for x, y in PAD_PX]  # (z, x) in mm
pts = [(xx, zz) for zz, xx in outline]  # Workplane("XZ") local coords are (x, z)
prism = cq.Workplane("XZ").polyline(pts).close().extrude(3.0, both=True)
shell = (cq.Workplane("XY").circle(R + pt).circle(R).extrude(8.0).translate((0, -R, -4.0)))
pad = shell.intersect(prism)
y0 = pt - 0.08  # body starts just inside the pad's outer face
by, sh, L = v("body_y"), v("slot_h"), v("slot_l")
za0 = -sh / 2 - v("wing_a")  # first wing from za0 to -sh/2
zs0 = za0 - v("step_w")  # ledge from zs0 to za0
zb1 = sh / 2 + v("wing_b")  # second wing from sh/2 to zb1


def block(z0, z1, h):
    return cq.Workplane("XY").box(L, h, z1 - z0).translate((0, y0 + h / 2, (z0 + z1) / 2))


ledge = block(zs0, za0 + 0.05, v("step_y"))
wing_a = block(za0, -sh / 2 + 0.05, by)
# the D-shaped wing: its outline in the x-z plane (2.00 x 1.48 mm, the outer two corners rounded), extruded in y
rb = v("wing_b_r")
wb = (cq.Workplane("XZ").center(0, (sh / 2 - 0.05 + zb1) / 2).rect(L, zb1 - sh / 2 + 0.05).extrude(-by)
      .translate((0, y0, 0)))
wb = wb.edges("|Y").edges(">Z").fillet(rb)
core = block(-sh / 2 - 0.01, sh / 2 + 0.01, by - v("slot_d"))  # the slot floor
body = ledge.union(wing_a).union(wb).union(core)
slot = cq.Workplane("XY").box(L + 1.0, v("slot_d") + 0.5, sh).translate(
    (0, y0 + by - v("slot_d") + (v("slot_d") + 0.5) / 2, 0))
bracket = pad.union(body).cut(slot)
sols = bracket.solids().vals()
assert len(sols) == 1, len(sols)
shape = cq.Workplane("XY").add(sols[0])

part = Part(
    slug="fastform-deskfab-x1-slm-cocr-personalized-bracket-invitro",
    name="Personalized second-premolar bracket printed by SLM in CoCr (FastForm DeskFab X1; in-vitro slot study)",
    catalog_id="fastform-deskfab-x1-slm-cocr-personalized-bracket-invitro", material="CoCr",
    process="SLM (LPBF)", grade="C",
    grade_reason="The slot, the part that matters, is stated in S1's Methods (0.48 mm high, 0.66 mm deep, 2.00 mm "
                 "long), as are the machine, the laser settings, the build orientation and the supports. The pad "
                 "outline and the bracket body's blocks are scaled from S1's fig. 1A (the design seen from the "
                 "facial side) against the 2.00 mm slot length; the slot opening then reads 0.45 mm against the "
                 "stated 0.48 mm. Only the in-out depths (pad thickness, wing and ledge projection) are estimates, "
                 "since no side view is shown: grade C.",
    sources=S, dims=d,
    plausible=["the pad's 0.4 mm thickness and its 9 mm mesiodistal curvature (the real base copies the "
               "premolar's surface)", "the wings' 1.9 mm projection from the pad and the ledge's 1.0 mm",
               "no tie-wing undercuts are drawn: the facial view cannot show them"],
    pins_down=["the slot: 0.48 x 0.66 mm, 2.00 mm long (S1), printed 0.421 +- 0.032 mm high (S1 Results)",
               "the pad outline, 5.0 x 4.7 mm, traced from fig. 1A; the body 3.6 mm across: a 0.64 mm ledge, a "
               "0.96 mm wing, the slot and a 1.48 mm wing with a D-shaped end (fig. 1A, scaled)",
               "the build: DeskFab X1, 300 W, 60 um spot, 950 mm/s, 50 um layers, at 90 degrees with the lateral "
               "surface down on 0.4 mm struts (S1)"],
    still_guessed=["every in-out depth (no side view)", "the premolar's buccal contour under the pad",
                   "which side is occlusal"],
    min_wall=pt, min_hole=v("slot_h"), section_axis="x", section_at=0.0, view=(0.55, 1.0, 0.6),
    role="A labial orthodontic bracket bonded to an upper second premolar: the archwire sits in its slot and the "
         "slot's height and wall parallelism set how much torque the wire can express. S1 printed 36 from one "
         "personalized design to test whether laser melting can hold a 0.48 mm slot as well as casting.",
    method="""
1. S1 states the slot: 0.48 mm high, 0.66 mm deep and 2.00 mm long (mesiodistal), from one library design.
2. Fig. 1A of S1 shows the design from the facial side with the slot running up the page through the body's full
   width. The body is therefore 2.00 mm tall in the figure (160 px), which sets the scale at 78 px/mm; the slot
   opening then measures 35 px, 0.45 mm, against the stated 0.48 mm.
3. The pad outline is traced from the figure (5.0 mm mesiodistally, 4.7 mm occlusogingivally, a rounded outline
   from the premolar crown it was designed on), drawn as a 0.4 mm shell curved to a 9 mm radius (both estimated).
4. Across the body, from the figure: a 0.64 mm ledge, a 0.96 mm wing, the 0.48 mm slot and a 1.48 mm wing whose outer
   corners are rounded to 0.55 mm; 3.6 mm in all. The wings stand 1.9 mm off the pad and the ledge 1.0 mm
   (estimates: the figure has no side view), and the slot is cut 0.66 mm deep from the wings' labial face.
""",
    section_suggestion="the whole bracket (5.0 x 2.7 x 4.7 mm) at full size",
    print_note="""
The bracket is 5.0 x 2.7 x 4.7 mm and fits any FT-1 bed many times over: a plate of brackets is a direct
repeat of S1's test. The 0.48 mm slot is under FT-1's 0.80 mm "hard to clear" line for channels, which is exactly what
S1 measured (its SLM slots came out 0.42 mm high, 12 % undersize, with worse wall angles on the supported side), so
printing it at 90 degrees with the lateral surface down, as S1 did, and measuring the slot is a sharp FT-1 test.
CoCr is the real alloy; 316L or 17-4PH are FT-1's stand-ins.
""",
)
if __name__ == "__main__":
    finish(part, shape, HERE, tol=0.005, angtol=0.1)
