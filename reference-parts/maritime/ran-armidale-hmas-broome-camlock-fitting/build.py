"""50 mm (2 inch) Type C camlock hose fitting (female cam-and-groove coupler with a hose shank), cold spray printed in 6061
aluminum by SPEE3D for the Royal Australian Navy's Armidale-class patrol boat HMAS Broome (2021); mass 660 g. Grade D: the
fitting is a standard part (cam-and-groove coupling to the MIL-C-27487 / EN 14420-7 form) of the stated size, drawn to
that form; the photos give no scale. Issue 574. Run with the CadQuery env: python build.py"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Camlock fitting (RAN Armidale-class patrol boat)", "SPEE3D", "2021", "https://www.spee3d.com/case_study/camlock-fitting/",
           "copyrighted, cited only", "50 mm Type C camlock, 6061 aluminum, cold spray, 660 g, installed on a pump of the patrol boat; photos of the part held, on hoses and installed"),
]
d = {
    "nominal": Dim(50.0, "S1: 50 mm Type C camlock (hose and bore size, 2 inch)", "stated"),
    "body_od": Dim(85.0, "est.: standard 2 inch cam-and-groove female coupler outside diameter about 85 mm", "+-8 mm"),
    "body_len": Dim(52.0, "est.: coupler body length", "+-8 mm"),
    "mouth_id": Dim(63.0, "est.: socket that takes the 2 inch male adapter's nose (about 60 mm)", "+-5 mm"),
    "mouth_depth": Dim(32.0, "est.: socket depth to the gasket seat", "+-5 mm"),
    "shank_od": Dim(53.0, "est.: hose shank OD for a 2 inch hose, about 53 mm over the barbs", "+-4 mm"),
    "shank_id": Dim(46.0, "est.: through bore of the shank, a little under 50 mm", "+-4 mm"),
    "shank_len": Dim(62.0, "est.: hose shank length with three barbs", "+-10 mm"),
    "n_barbs": Dim(3, "est.: barbs on the shank", "+-1", unit="count"),
    "arm_len": Dim(62.0, "est.: cam arm length when folded along the body", "+-8 mm"),
    "arm_w": Dim(11.0, "est.: cam arm width", "+-3 mm"),
    "arm_t": Dim(7.0, "est.: cam arm thickness", "+-2 mm"),
}
v = lambda k: float(d[k].value)
Ro, Lb = v("body_od") / 2, v("body_len")
# coupler body along +X from x=0 (open mouth) to Lb; shank continues to Lb + shank_len
body = cq.Workplane("YZ").circle(Ro).extrude(Lb)
# shank with barbs
r_s = v("shank_od") / 2
shank = cq.Workplane("YZ").workplane(offset=Lb - 1).circle(r_s - 2).extrude(v("shank_len") + 1)
nb = int(d["n_barbs"].value)
for i in range(nb):
    x = Lb + 14 + i * (v("shank_len") - 22) / max(nb - 1, 1)
    bar = (cq.Workplane("XY").polyline([(x - 6, r_s - 2), (x + 3, r_s + 1.5), (x + 3.5, r_s - 2)]).close()
           .revolve(360, (0, 0, 0), (1, 0, 0)))
    shank = shank.union(bar)
body = body.union(shank)
# socket (mouth), gasket groove and through bore
body = body.cut(cq.Workplane("YZ").workplane(offset=-1).circle(v("mouth_id") / 2).extrude(v("mouth_depth") + 1))
body = body.cut(cq.Workplane("YZ").workplane(offset=-1).circle(v("shank_id") / 2).extrude(Lb + v("shank_len") + 2))
body = body.cut(cq.Workplane("YZ").workplane(offset=v("mouth_depth") - 6).circle(v("mouth_id") / 2 + 2.5).circle(v("mouth_id") / 2 - 1).extrude(6))
# two opposite lever ears with pins, and the folded cam arms; lugs on the body sides (z = +- Ro)
ex = Lb - 14
for sz in (-1, 1):
    ear = cq.Workplane("XY").add(cq.Solid.makeBox(24, 22, 9, cq.Vector(ex - 12, -11, sz * (Ro - 3) if sz > 0 else -(Ro - 3) - 9 + 0)))
    body = body.union(ear)
    # arm: a flat bar lying along the shank-side of the body, pivoting at the ear, with a hooked cam head
    zc = sz * (Ro + 6)
    arm = cq.Workplane("XY").add(cq.Solid.makeBox(v("arm_len"), v("arm_w"), v("arm_t"), cq.Vector(ex - 14, -v("arm_w") / 2, zc - v("arm_t") / 2)))
    head = cq.Workplane("XZ").workplane(offset=-v("arm_w") / 2).center(ex - 14, zc).circle(9).extrude(v("arm_w"))
    arm = arm.union(head).cut(cq.Workplane("XZ").workplane(offset=-v("arm_w")).center(ex - 14, zc).circle(3.2).extrude(2 * v("arm_w")))
    body = body.union(arm)
SHAPE = cq.Workplane("XY").add(body.val())

part = Part(
    slug="ran-armidale-hmas-broome-camlock-fitting", sources=S, dims=d,
    name="50 mm Type C camlock hose fitting (RAN Armidale-class patrol boat), cold spray 6061 aluminum (SPEE3D)",
    catalog_id="ran-armidale-hmas-broome-camlock-fitting",
    material="Al 6061",
    process="Cold spray (SPEE3D supersonic deposition) of 6061 aluminum, machined to the thread-free cam-and-groove form",
    grade="D",
    grade_reason="S1 states the type (Type C camlock), the nominal size (50 mm), the alloy and the mass (660 g); the shape follows the standard "
                 "cam-and-groove coupler with a barbed hose shank, but no dimension is read from the photos.",
    plausible=["body, socket and shank diameters and lengths, read from the standard 2 inch coupler form", "three barbs on the shank",
               "cam arms drawn folded as simple bars with a pin hole", "gasket groove in the socket"],
    pins_down=["a 50 mm Type C camlock: a female cam-and-groove coupler with a hose shank (S1)", "6061 aluminum, cold spray, 660 g (S1)",
               "installed on a pump of an Armidale-class patrol boat (S1)"],
    still_guessed=["every dimension (the mass tells the volume: about 244 cm3 at 2.70 g/cm3)", "arm shape", "the exact barb form"],
    min_wall=3.5, min_hole=3.2,
    section_axis="y", section_at=0.0, view=(1.0, -1.0, 0.8),
    role="Quick-connect coupling on a hose to a pump aboard a patrol boat; the cam arms lock the male adapter in the socket against a gasket (S1).",
    method="Plain CadQuery: an 85 mm cylindrical coupler body with a 63 mm socket and gasket groove, a 53 mm hose shank with three barbs, "
           "and two lever ears at the body's sides carrying the cam arms drawn folded along the shank. Dimensions follow the standard 2 inch "
           "Type C coupler; the mass check (S1: 660 g) is compared in the notes.",
    section_suggestion="a full-size 11 mm slice through the socket and shank (about 110 x 85 mm) is cut to T3 size: the 62 mm hose shank with barbs fits T3 at full size on its side",
    print_note="About 115 x 110 x 90 mm: just over T3 in width and over its 11 mm height. The whole fitting fits D40 at about 0.18x. "
               "A cold-spray part is dense metal with machined faces; LPBF would replace the machined barbs and groove.",
    notes="The model weighs about 535 g in 6061 against the stated 660 g (about 19 % low), so the real fitting is somewhat heavier than drawn (thicker walls or a longer body); sizes are not tuned to the mass.",
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.05, angtol=0.2)
