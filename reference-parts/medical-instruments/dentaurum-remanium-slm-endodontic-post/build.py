"""LPBF CoCrW endodontic post (remanium star CL on a Concept Laser Mlab cusing R) from the fracture-behavior study of
Sokolowski et al. 2024. Reconstruction for digital-alloy-lab issue 580. The study states only that the sample extended
5 mm from the test fixture and was loaded at 45 deg; the post is drawn as a typical tapered post with a short core
head, so this is a grade D model.
Run with the CadQuery env: python build.py
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Zirconium Oxide as a Novel Material for Post-Endodontically Treated Teeth: Comparative Fracture "
           "Behavior of 3D-Printed Cobalt-Chromium, Milled Zirconium Oxide, and Quartz Fiber Posts "
           "(Materials 17(22):5611)", "Sokolowski A, Warchomicka FG, Seebacher L, Remschmidt B, Rieder M, "
           "Kqiku-Biblekaj L, Sokolowski A", "2024", "https://doi.org/10.3390/ma17225611", "CC BY 4.0",
           "Methods: remanium star CL CoCrW powder, Concept Laser Mlab cusing R, 56 W, 500 mm/s, 30 um layers; "
           "posts project 5 mm from a custom metal fixture and are loaded at 45 deg to the post axis; n = 10; the "
           "CoCr posts bent instead of fracturing (323 N). Post length and diameter are not stated"),
    Source("S2", "Comparison of fracture resistance between cast, CAD/CAM milling, and direct metal laser sintering "
           "metal post systems (J Prosthodont Res 60(1):23-28)", "Bilgin MS, Erdem A, Dilber E, Ersoy I", "2016",
           "https://doi.org/10.1016/j.jpor.2015.08.001", "copyrighted, cited only",
           "typical custom DMLS premolar post: 8 mm long, about 1 mm at the tip (used as the class typical)"),
]
d = {
    "head_proj": Dim(5.0, "S1 Methods (stated): the sample extends 5 mm from the fixture; taken as the post's "
                          "coronal head standing above the fixture face", "+-0.3 mm"),
    "post_len": Dim(8.0, "est.: typical post length in a premolar root, as in S2 (8 mm); S1 gives none", "+-2 mm"),
    "post_tip_dia": Dim(1.0, "est.: tip width of a tapered post, as S2's 1 mm drill", "+-0.3 mm"),
    "post_top_dia": Dim(1.8, "est.: post width below the head, about 1.8 times the tip as in S2", "+-0.4 mm"),
    "head_dia": Dim(3.5, "est.: a round core stub of a fixture-mounted sample, wider than the post so the load "
                         "arm is stiff", "+-1 mm"),
    "collar_h": Dim(1.0, "est.: short flared transition between post and head", "+-0.5 mm"),
}
v = lambda k: float(d[k].value)
L, H = v("post_len"), v("head_proj")
r0, r1, rh = v("post_tip_dia") / 2, v("post_top_dia") / 2, v("head_dia") / 2
rt = r0
shaft = cq.Workplane("XY").add(cq.Solid.makeCone(r0, r1, L - rt - v("collar_h"), cq.Vector(0, 0, -(L - rt)),
                                                 cq.Vector(0, 0, 1)))
tip = cq.Workplane("XY").add(cq.Solid.makeSphere(rt * 1.001, angleDegrees1=-90, angleDegrees2=90)) \
    .translate((0, 0, -(L - rt)))
collar = cq.Workplane("XY").add(cq.Solid.makeCone(r1, rh, v("collar_h") + 0.05, cq.Vector(0, 0, -v("collar_h")),
                                                  cq.Vector(0, 0, 1)))
head = cq.Workplane("XY").circle(rh).extrude(H).faces(">Z").edges().chamfer(0.4)
shape = shaft.union(tip).union(collar).union(head)
shape = cq.Workplane("XY").add(shape.val())

part = Part(
    slug="dentaurum-remanium-slm-endodontic-post",
    name="LPBF CoCrW endodontic post and core stub (remanium star CL, Concept Laser Mlab cusing R; in-vitro "
         "fracture study)",
    catalog_id="dentaurum-remanium-slm-endodontic-post", material="CoCr", process="LPBF",
    grade="D",
    grade_reason="S1 states only the 5 mm projection from the fixture and the build parameters. The post length "
                 "(8 mm), tip and shaft widths, head width and flare are estimated from a typical custom post "
                 "(S2). Nothing else is measured.",
    sources=S, dims=d,
    plausible=["a round tapered post with a hemispherical tip", "a round head 5 mm tall standing in for the test "
               "core", "the flare between post and head"],
    pins_down=["the 5 mm projection above the fixture and the 45 deg load (S1)", "powder, machine and layer "
               "thickness (S1)"],
    still_guessed=["post length and diameter", "the cross-section (round or oval) and any serrations",
                   "build orientation"],
    min_wall=v("post_tip_dia"), min_hole=None, section_axis="y", view=(1, -1.2, 0.5),
    role="A printed CoCrW post for an endodontically treated tooth: the shaft is cemented in the root canal and "
         "the head carries the core and crown. S1 loaded ten of them at 45 deg; they bent at 323 N.",
    method="""
1. S1 says the printed posts stand 5 mm out of a custom fixture and gives no post size, so the head is a 5 mm
   cylinder on that stated projection.
2. The post below it is drawn as a typical custom post (S2's class: 8 mm long, 1 mm tip, 1.8 mm shaft) with a
   short flare into a 3.5 mm head (all est.).
""",
    section_suggestion="the whole post at full size, about 3.5 x 3.5 x 13 mm",
    print_note="""
At about 3.5 x 3.5 x 13 mm the whole post fits FT-1 at full size, upright on the D25 sleeve (head down, tip up, so
the 1 mm tip is built last and needs no support) or lying on the T3 plate with supports under the shaft. The 1 mm
tip is well above the 0.40 mm wall line. CoCr is the real alloy; 316L or 17-4PH are FT-1 stand-ins.
""",
)
if __name__ == "__main__":
    finish(part, shape, HERE, tol=0.01, angtol=0.1)
