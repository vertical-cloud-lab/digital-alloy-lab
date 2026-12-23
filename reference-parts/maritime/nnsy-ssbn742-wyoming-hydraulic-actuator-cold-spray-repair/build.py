"""Hydraulic actuator of USS Wyoming (SSBN 742), the first shipboard component repaired by cold spray at Norfolk Naval Shipyard
(with Penn State ARL; reported 2019). This is an additive repair of an existing part, not a newly printed one. Grade D: no photo
or dimension is published, so this is a typical double-ended hydraulic cylinder (barrel with end caps, piston rod and a
clevis eye) with a cold-sprayed repair band on the rod. The system is not named; it is treated as non-nuclear (an estimate).
Issue 574. Run with the CadQuery env: python build.py"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Eye on Innovation: The coolest team brings cold spray to NNSY", "Norfolk Naval Shipyard via navy.mil", "2019-09-12",
           "https://www.navy.mil/Press-Office/News-Stories/display-news/Article/2239797/eye-on-innovation-the-coolest-team-brings-cold-spray-to-nnsy",
           "US-gov public domain",
           "hydraulic actuator for USS Wyoming repaired by cold spray with Penn State ARL; first shipboard component repaired this way at NNSY; replacement lead time over 10 months; NAVSEA-approved repair instruction; text only"),
]
d = {
    "barrel_od": Dim(140.0, "est.: barrel of a medium hydraulic cylinder", "+-40 mm"),
    "barrel_id": Dim(100.0, "est.: cylinder bore", "+-30 mm"),
    "barrel_len": Dim(380.0, "est.: barrel length", "+-120 mm"),
    "cap_t": Dim(45.0, "est.: end cap thickness", "+-15 mm"),
    "cap_od": Dim(170.0, "est.: end cap square-ish flange diameter", "+-40 mm"),
    "rod_d": Dim(60.0, "est.: piston rod", "+-20 mm"),
    "rod_out": Dim(260.0, "est.: rod extended length beyond the cap", "+-100 mm"),
    "eye_od": Dim(100.0, "est.: clevis eye outer diameter", "+-25 mm"),
    "eye_bore": Dim(40.0, "est.: pin bore", "+-12 mm"),
    "eye_w": Dim(50.0, "est.: eye width", "+-15 mm"),
    "port_d": Dim(20.0, "est.: service ports in the end caps", "+-6 mm"),
    "repair_len": Dim(90.0, "est.: worn or scored zone on the rod restored by cold spray (S1 does not say where)", "+-40 mm"),
    "repair_t": Dim(1.5, "est.: build-up before machining back", "+-1 mm"),
    "repair_at": Dim(100.0, "est.: repair zone start from the rod's cap end", "+-60 mm"),
}
v = lambda k: float(d[k].value)
# axis along Z; cap A at z=0..cap_t, barrel, cap B, rod out of cap B
Lb, ct = v("barrel_len"), v("cap_t")
cylx = cq.Workplane("XY").circle(v("barrel_od") / 2).circle(v("barrel_id") / 2).extrude(Lb).translate((0, 0, ct))
capA = cq.Workplane("XY").circle(v("cap_od") / 2).extrude(ct)
capB = cq.Workplane("XY").workplane(offset=ct + Lb).circle(v("cap_od") / 2).extrude(ct)
# tie features: the caps carry four through-bolt lugs
body = cylx.union(capA).union(capB)
tie = v("cap_od") / 2 - 12
for sx in (-1, 1):
    for sy in (-1, 1):
        body = body.union(cq.Workplane("XY").workplane(offset=ct).center(sx * tie * 0.7, sy * tie * 0.7).circle(7).extrude(Lb))
# rod: runs from inside the barrel through cap B, ends in a clevis eye
z_end = ct + Lb + ct
rod_top = z_end + v("rod_out")
rod = cq.Workplane("XY").workplane(offset=ct + Lb * 0.35).circle(v("rod_d") / 2).extrude(rod_top - (ct + Lb * 0.35))
piston = cq.Workplane("XY").workplane(offset=ct + Lb * 0.3).circle(v("barrel_id") / 2 - 1).extrude(35)
body = body.union(rod).union(piston)
eye = (cq.Workplane("XY").workplane(offset=rod_top).circle(v("eye_od") / 2).extrude(v("eye_od") * 0.9)
       .cut(cq.Workplane("XY").workplane(offset=rod_top + 20).rect(v("eye_w"), v("eye_od") + 2).extrude(v("eye_od"))))
eye = eye.cut(cq.Workplane("YZ").workplane(offset=-v("eye_od")).center(0, rod_top + v("eye_od") * 0.5).circle(v("eye_bore") / 2).extrude(2 * v("eye_od")))
body = body.union(eye)
# ports in the caps (side drillings reaching the bore)
for z in (ct / 2 + 8, ct + Lb + ct / 2 - 8):
    body = body.cut(cq.Workplane("XZ").workplane(offset=0).center(0, z).circle(v("port_d") / 2).extrude(-v("cap_od") / 2 - 1))
# cold-sprayed band on the rod (as sprayed, proud of the surface), on the exposed rod
ra = z_end + v("repair_at")
band = cq.Workplane("XY").workplane(offset=ra).circle(v("rod_d") / 2 + v("repair_t")).circle(v("rod_d") / 2 - 0.01).extrude(v("repair_len"))
body = body.union(band)
SHAPE = cq.Workplane("XY").add(body.val()).rotate((0, 0, 0), (0, 1, 0), 90)  # long axis along X, so the render frames it
part = Part(
    slug="nnsy-ssbn742-wyoming-hydraulic-actuator-cold-spray-repair", sources=S, dims=d,
    name="Hydraulic actuator of USS Wyoming (SSBN 742): typical cylinder with end caps, rod and clevis eye, and a cold-spray repair band on the rod (repair, not a new part)",
    catalog_id="nnsy-ssbn742-wyoming-hydraulic-actuator-cold-spray-repair",
    material="17-4PH",
    process="Cold spray additive repair of an existing actuator (S1)",
    grade="D",
    grade_reason="S1 says only that a hydraulic actuator was repaired by cold spray (replacement lead time over 10 months); no image, "
                 "dimension, alloy or repair location is published, so the actuator is a typical cylinder with a rod and clevis.",
    plausible=["a 140 mm barrel with a 100 mm bore, 380 mm long, with end caps and tie lugs", "a 60 mm rod with a clevis eye", "a 90 mm repair band with a 1.5 mm build-up on the rod (drawn proud; the real repair is machined flush)", "17-4PH as a stand-in (not stated)"],
    pins_down=["a hydraulic actuator of USS Wyoming (SSBN 742) was repaired by cold spray with Penn State ARL, the first shipboard component repaired this way at NNSY (S1)", "traditional repair failed and a replacement took over 10 months (S1)"],
    still_guessed=["every dimension and the actuator's form (cylinder vs. block)", "alloy", "where the damage and repair were", "which system it serves (non-nuclear, est.)"],
    min_wall=20.0, min_hole=20.0,
    section_axis="y", section_at=0.0, view=(0.35, -1, 0.45),
    role="Hydraulic actuator of an Ohio-class submarine (function not stated, treated as non-nuclear, est.); an existing part returned to service by cold spray (S1).",
    method="Nothing about the shape is published. A typical double-acting cylinder stands in, visibly different from the Seawolf block actuator: barrel, two end caps with ports, piston and rod, clevis eye, and a cold-sprayed band on the rod.",
    section_suggestion="the half section shows the piston and bore; a 39 mm ring-sector coupon of rod with the 1.5 mm layer is the useful FT-1 piece",
    print_note="170 x 170 x 800 mm: no. A cold spray repair is not an LPBF process; the useful FT-1 piece is a full-size ring-sector coupon of rod wall with the sprayed layer, or the clevis eye at 0.4x.",
    notes="An additive repair of an existing part. Non-nuclear status is an estimate (S1 does not name the system); if the actuator turns out to serve a reactor or propulsion plant, drop it.",
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.2, angtol=0.3)
