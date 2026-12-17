"""3D-printed 2-DOF laparoscopic gripper designed for post-processing (TU Delft MSc thesis, Bruins 2021). Only the abstract
was read: instrument width limited to 5 mm, SLM printed, then centrifugal disc mass finishing. The wrist and jaw are drawn
from estimates: a 5 mm cylindrical housing with a clevis, a pitch knuckle and a jaw pair.
Reconstruction for digital-alloy-lab issue 580. Run with the CadQuery env: python build.py
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Designing for Post-Processing: A Case Study of a 3D Printed Surgical Instrument", "Bruins M, TU Delft MSc thesis",
           "2021-02-11", "https://resolver.tudelft.nl/uuid:7c2e5cc4-abf4-425e-98fa-f4ca5490529c", "copyrighted, cited only",
           "abstract only: laparoscopic instruments are limited to 5 mm width, bordering SLM limits; centrifugal disc finishing "
           "removed about 0.05 mm below the target width"),
]
d = {
    "width": Dim(5.0, "S1 abstract (stated): instrument width limited to 5 mm", "exact (limit)"),
    "finish_loss": Dim(0.05, "S1 abstract (stated): mass finishing took the surface about 0.05 mm below the target width", "+-0.02 mm"),
    "housing_len": Dim(10.0, "est.: distal housing with the yaw clevis", "+-3 mm"),
    "knuckle_len": Dim(8.0, "est.: pitch knuckle between housing and jaw base", "+-2 mm"),
    "jaw_len": Dim(10.0, "est.: jaw length from the pivot (compare 12 mm of the Delft bipolar grasper jaw)", "+-3 mm"),
    "jaw_t": Dim(1.4, "est.: jaw thickness", "+-0.3 mm"),
    "pin_d": Dim(1.0, "est.: pivot pin bore", "+-0.2 mm"),
    "cable_d": Dim(0.5, "est.: cable hole diameter", "+-0.1 mm"),
    "slot_w": Dim(3.4, "est.: clevis slot width for the next link", "+-0.3 mm"),
    "gap": Dim(0.2, "est.: print-in-place clearance", "+-0.05 mm"),
    "tooth": Dim(0.5, "est.: serration depth on the jaws", "+-0.2 mm"),
}
v = lambda k: float(d[k].value)
W = v("width") - v("finish_loss")  # as-finished width
R = W / 2
hl, kl, jl, jt, pin, g = v("housing_len"), v("knuckle_len"), v("jaw_len"), v("jaw_t"), v("pin_d") / 2, v("gap")
cr, sw = v("cable_d") / 2, v("slot_w")
CAB = [(1.6, 1.6), (-1.6, 1.6), (1.6, -1.6), (-1.6, -1.6)]
# housing: z 0..hl, round, with a distal clevis slot (yaw axis along x)
housing = cq.Workplane("XY").circle(R).extrude(hl)
housing = housing.cut(cq.Workplane("XY").box(2 * R + 1, sw, 4.0, centered=(True, True, False)).translate((0, 0, hl - 4.0)))
housing = housing.cut(cq.Workplane("YZ").circle(pin).extrude(R + 1, both=True).translate((0, 0, hl - 2.0)))
housing = housing.cut(cq.Workplane("XY").pushPoints(CAB).circle(cr).extrude(hl))
# knuckle: a block with tongue into the housing clevis (pin along x? use a 2 mm disc about the pin) and a clevis slot rotated 90 deg
z1 = hl + g
tongue = (cq.Workplane("YZ").center(0, hl - 2.0).circle(2.0 - g).extrude((sw - 2 * g) / 2, both=True))
knuckle = cq.Workplane("XY").workplane(offset=z1).circle(R).extrude(kl).union(tongue.translate((0, 0, 0)))
knuckle = knuckle.cut(cq.Workplane("YZ").circle(pin).extrude(R + 1, both=True).translate((0, 0, hl - 2.0)))
knuckle = knuckle.cut(cq.Workplane("XY").box(sw, 2 * R + 1, 4.0, centered=(True, True, False)).translate((0, 0, z1 + kl - 4.0)))
knuckle = knuckle.cut(cq.Workplane("XZ").circle(pin).extrude(R + 1, both=True).translate((0, 0, z1 + kl - 2.0)))
knuckle = knuckle.cut(cq.Workplane("XY").workplane(offset=z1).pushPoints(CAB).circle(cr).extrude(kl))
# jaws: two blades with a disc hub about the second pin (axis y), tongues in the knuckle slot, teeth on the closing faces
z2 = z1 + kl - 2.0  # pin height; the blades start here and reach jl beyond it
jaws = []
for s in (1, -1):
    blade = cq.Workplane("XY").box(jt, 3.2, jl, centered=(False, True, False)).translate((g / 2 if s > 0 else -g / 2 - jt, 0, z2))
    jw = blade
    n = int((jl - 3.0) / (2 * v("tooth")))
    for i in range(n):
        jw = jw.cut(cq.Workplane("XY").box(v("tooth"), 3.4, v("tooth"), centered=(False, True, False))
                    .translate(((g / 2) if s > 0 else (-g / 2 - v("tooth")), 0, z2 + 3.0 + 2 * i * v("tooth"))))
    jw = jw.cut(cq.Workplane("XZ").circle(pin).extrude(R + 1, both=True).translate((0, 0, z2)))
    jaws.append(jw)
shape = cq.Workplane("XY").add(cq.Compound.makeCompound([housing.val(), knuckle.val()] + [j.val() for j in jaws]))
for b in [housing, knuckle] + jaws:
    assert b.val().isValid()

part = Part(
    slug="tudelft-bite-printed-2dof-laparoscopic-gripper",
    name="SLM 2-DOF laparoscopic gripper wrist and jaws, 5 mm wide (TU Delft thesis on designing for post-processing)",
    catalog_id="tudelft-bite-printed-2dof-laparoscopic-gripper", material="316L", process="SLM (LPBF), then mass finishing",
    grade="D",
    grade_reason="Only the abstract was read: the 5 mm width limit, SLM printing, mass finishing that removed about 0.05 mm. The "
                 "housing, knuckle, jaw and pin sizes, the alloy and the joint form are estimates, so the geometry is a plausible 2-DOF "
                 "5 mm wrist-and-jaw, not the thesis' design.",
    sources=S, dims=d,
    plausible=["the joint layout (pitch and yaw clevis pins, two jaws on a third pin)", "all lengths and thicknesses", "316L",
               "cable holes and jaw serrations"],
    pins_down=["the instrument is 5 mm wide (4.95 mm after finishing), printed by SLM (S1)"],
    still_guessed=["everything except the 5 mm width", "the thesis' actual joint form and alloy"],
    min_wall=0.5, min_hole=v("cable_d"), section_axis="x", view=(1, -1.1, 0.7),
    role="The 5 mm tip of a laparoscopic instrument with two steering degrees of freedom and a gripper, printed in one go and then "
         "finished in a centrifugal disc machine to remove roughness without shrinking it below the 5 mm trocar limit.",
    method="""
1. S1's abstract gives the 5 mm width limit and the finishing loss of about 0.05 mm; the model is a 4.95 mm cylinder.
2. A 10 mm housing carries a clevis, a 8 mm knuckle carries a clevis turned 90 deg, and two 10 mm jaws on a third pin are drawn
   closed; all joints 1 mm pins with 0.2 mm clearance and four 0.5 mm cable holes (est.).
""",
    section_suggestion="the whole wrist and jaws at full size (about 5 x 5 x 26 mm) on the D25 sleeve (lying 15 mm) or the D40 plate",
    print_note="""
The assembly is about 5 mm across and about 26 mm long, so it fits D40 and T3 flat (and D25 as a 15 mm piece). The 0.2 mm joint
clearance and 0.5 mm cable holes are near FT-1's resolution, so print-in-place may fuse the joints; print the four bodies
separately if so. As a pair with the other Delft tip designs it tests whether FT-1 reaches the 5 mm instrument class.
""",
)
if __name__ == "__main__":
    finish(part, shape, HERE, tol=0.005, angtol=0.1)
