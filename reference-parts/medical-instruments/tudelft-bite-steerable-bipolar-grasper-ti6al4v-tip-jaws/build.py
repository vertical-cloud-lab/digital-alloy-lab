"""Ti6Al4V tip jaws (active and return electrodes) of the TU Delft 3D-printed steerable bipolar grasper, from Sakes et al.
2018. Reconstruction for digital-alloy-lab issue 580 (medical instruments). The 5 mm tip width, the 90 deg / 1 mm
triangular grasping profile and the 180 deg opening are stated; the jaw outline (about 12 mm from axle to tip) is scaled
from the CAD renders of Fig. 3 against the 5 mm tip width. Run with the CadQuery env: python build.py
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Design of a novel three-dimensional-printed two degrees-of-freedom steerable electrosurgical grasper "
           "for minimally invasive surgery (J Med Devices 12(1):011007)", "Sakes A, Hovland K, Smit G, Geraedts J, "
           "Breedveld P (TU Delft)", "2018", "https://doi.org/10.1115/1.4038561", "copyrighted, cited only",
           "sec. 3.1 and Fig. 3: 5 mm square tip, two movable metal jaws on a polymer axle, 90 deg x 1 mm triangular "
           "grasping profile, 180 deg opening (90 deg each), jaws printed on a ReaLizer SLM 125 in Ti6Al4V, "
           "cable slot radius 2.5 mm, 0.45 mm electrode cables looped around each jaw"),
]
d = {
    "tip_width": Dim(5.0, "S1 sec. 3 (stated): tip and shaft are 5 mm square", "+-0.1 mm"),
    "hub_r": Dim(2.5, "S1 sec. 3.1 (stated): curved cable slots r = 2.5 mm, so the jaw hub is taken as r 2.5 mm "
                      "(fills the 5 mm tip height)", "+-0.3 mm"),
    "jaw_len": Dim(12.0, "S1 Fig. 3, scaled against the 5 mm tip width (axle to jaw tip, about 12 mm)", "+-1.5 mm"),
    "tooth_h": Dim(1.0, "S1 sec. 3.1 (stated): triangular grasping profile 1 mm high", "+-0.05 mm"),
    "tooth_angle": Dim(90.0, "S1 sec. 3.1 (stated): 90 deg top angle", "+-2 deg", unit="deg"),
    "hub_t": Dim(1.4, "est.: 5 mm tip = two 1.4 mm jaw hubs + 0.6 mm polymer insulating plate + two 0.8 mm outer "
                      "plates", "+-0.3 mm"),
    "blade_t": Dim(2.0, "est.: blade thickness across the tip, within the 2.5 mm half-width of the tip", "+-0.4 mm"),
    "axle_dia": Dim(1.5, "est.: polymer axle through the hub (not dimensioned in S1)", "+-0.3 mm"),
    "closed_gap": Dim(0.3, "est.: clearance between the closed jaw faces", "+-0.15 mm"),
    "slot_w": Dim(0.7, "S1 (stated): 0.45 mm cable in a slot; slot drawn 0.7 mm wide, est.", "+-0.2 mm"),
}
v = lambda k: float(d[k].value)
R, L, th, hz, bz = v("hub_r"), v("jaw_len"), v("tooth_h"), v("hub_t"), v("blade_t")
gap = v("closed_gap") / 2
cx = R
face = gap + th  # y of the blade body's inner face (teeth reach to y = gap)


def jaw_profile():
    """Jaw A in XY (blade on +y). Teeth: 90 deg triangles, pitch 2 x tooth_h."""
    pts = [(cx, R), (cx + 4.0, 2.3), (L - 0.6, 1.9), (L, 1.7)]  # outer edge from the hub to the tip
    pts.append((L, face))
    n = int((L - 3.5) / (2 * th))
    x = L - 0.2
    for i in range(n):  # teeth zigzag back toward the hub
        pts += [(x - th, gap), (x - 2 * th, face)]
        x -= 2 * th
    pts.append((cx + 1.0, face))
    pts.append((cx, face))
    return pts


def make_jaw(sign):
    prof = jaw_profile()
    blade = cq.Workplane("XY").polyline(prof).close().extrude(bz)
    hub = cq.Workplane("XY").center(cx, 0).circle(R).extrude(hz)
    jaw = blade.union(hub)
    jaw = jaw.cut(cq.Workplane("XY").center(cx, 0).circle(v("axle_dia") / 2).extrude(bz))
    # cable slot: a 0.7 mm groove around the hub rim, cut as an annulus 0.4 mm deep (representative of the loop)
    groove = (cq.Workplane("XY").workplane(offset=hz / 2 - v("slot_w") / 2).center(cx, 0)
              .circle(R).circle(R - 0.4).extrude(v("slot_w")))
    jaw = jaw.cut(groove)
    jaw = jaw.translate((0, 0, 0.3))  # layer sits z = 0.3 .. 2.3 (hub 0.3 .. 1.7)
    if sign < 0:  # return jaw: mirrored in y (closing face) and in z (own layer)
        jaw = jaw.mirror("XZ").mirror("XY")
    return jaw


shape = make_jaw(1).union(make_jaw(-1))
assert shape.val().isValid()

part = Part(
    slug="tudelft-bite-steerable-bipolar-grasper-ti6al4v-tip-jaws",
    name="Ti6Al4V tip jaws (active and return electrodes) of a 3D-printed 2-DOF steerable bipolar grasper (TU Delft)",
    catalog_id="tudelft-bite-steerable-bipolar-grasper-ti6al4v-tip-jaws", material="Ti-6Al-4V", process="SLM (LPBF)",
    grade="C",
    grade_reason="Stated in S1: the 5 mm tip width, the 90 deg / 1 mm triangular grasping profile, the r 2.5 mm cable "
                 "slot and the 180 deg opening. Scaled from the Fig. 3 renders against the 5 mm width: the jaw length "
                 "(about 12 mm) and the blade taper. Estimated: layer thicknesses, axle bore, cable groove depth and "
                 "the closed-jaw gap, because the renders carry no dimensions and the jaw is partly hidden by the "
                 "polymer parts. The jaws are drawn closed (0 deg).",
    sources=S, dims=d,
    plausible=["the split of the 5 mm tip into two 1.4 mm hub layers, a polymer plate and outer plates",
               "the blade thickness and its offset layer (each jaw in its own z layer)",
               "the 1.5 mm axle bore and a shallow cable groove (the real jaw has curved cable slots)",
               "the blade taper in plan"],
    pins_down=["the tip is 5 mm square, so the jaw pair is 5 mm across and about 12 mm long (S1)",
               "grasping faces carry 90 deg triangular teeth 1 mm high (S1)",
               "the jaws are metal Ti6Al4V, the rest of the tip is polymer (S1)"],
    still_guessed=["thicknesses along the axle", "the real cable-slot paths and cable anchor features",
                   "the build orientation and supports (not stated)", "tooth pitch along the jaw"],
    min_wall=0.4, min_hole=v("axle_dia"), section_axis="z", view=(1, -1.1, 0.9),
    role="The two movable electrodes at the tip of a steerable bipolar electrosurgical grasper: each jaw grips tissue "
         "and carries current, and the electrode cables looped around the jaws open and close them.",
    method="""
1. S1 states the 5 mm square tip, the 90 deg x 1 mm triangular grasping profile, the 2.5 mm cable-slot radius and the
   180 deg total opening. The jaw hub is a 2.5 mm radius disc about the axle (it fills the 5 mm tip height).
2. The blade outline (about 12 mm from axle to tip, tapering toward the tip) is scaled from the Fig. 3 renders against
   the 5 mm tip width. The grasping face carries 1 mm high 90 deg teeth (2 mm pitch, one tooth per 2 mm).
3. The return jaw is the active jaw mirrored in y and z, so the two close with a 0.3 mm gap, each in its own layer
   with the polymer insulating plate (not modeled) between the hubs.
""",
    section_suggestion="the whole jaw pair at full size (about 12 x 5 x 4.6 mm), or four pairs on the D25 sleeve",
    print_note="""
Each jaw is about 12 x 5 x 2.3 mm, so a pair, or a whole plate of them, fits FT-1 at full size (D25 sleeve circle
20.8 mm holds one pair; the T3 plate holds many). The 1 mm teeth and the 0.4 mm-deep cable groove are near FT-1's 0.40 mm
limit, and the 1.5 mm axle bore is above its 0.8 mm hole line, so this tests tooth resolution on a real titanium
electrode. Print the blade standing on its back (teeth up) or flat; Ti-6Al-4V is the real alloy, 316L is the FT-1 stand-in.
""",
)
if __name__ == "__main__":
    finish(part, shape, HERE, tol=0.01, angtol=0.1)
