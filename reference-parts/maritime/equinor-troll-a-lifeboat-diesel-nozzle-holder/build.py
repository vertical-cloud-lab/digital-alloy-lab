"""Diesel nozzle holder (injector body) in IN718 for a Troll A lifeboat engine, printed as a replica of an obsolete
part and flown to the platform by a Camcopter S-100 drone (Equinor, August 2020). Grade D: no dimension or photo of
the part is published; this is a typical flange-mounted nozzle holder of a small marine diesel, every dimension
marked est. Issue 574. Run with the CadQuery env: python build.py"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Equinor completes world's first logistics operation with a drone to an offshore installation", "Equinor",
           "2020-08-28", "https://equinor.com/news/archive/20200828-drone-transport-troll", "copyrighted, cited only",
           "'a diesel nozzle holder - a critical component in the lifeboats on Troll A'; no longer manufactured; printed replica "
           "in Inconel 718; flown about 80 km by a Schiebel Camcopter S-100"),
    Source("S2", "Equinor brings critical 3D printed part to offshore location with a drone", "3Dnatives", "2020-09-08",
           "https://www.3dnatives.com/en/equinor-brings-critical-3d-printed-part-to-offshore-location-with-a-drone-080920204/",
           "copyrighted, cited only", "IN718 replica, metal AM; no part photo"),
]
d = {
    "L": Dim(100.0, "est.: overall length of a small marine diesel's nozzle holder body (cap nut and nozzle nut not drawn)", "+-20 mm"),
    "d_low": Dim(17.0, "est.: lower body diameter for a 17 mm nozzle-nut size, common on small diesels", "+-4 mm"),
    "L_low": Dim(45.0, "est.: lower body from the nozzle face to the shoulder", "+-10 mm"),
    "d_up": Dim(24.0, "est.: upper body around the spring chamber", "+-4 mm"),
    "fl_len": Dim(52.0, "est.: integral clamping flange, two bolts", "+-8 mm"),
    "fl_w": Dim(24.0, "est.", "+-4 mm"),
    "fl_t": Dim(10.0, "est.", "+-3 mm"),
    "fl_z": Dim(58.0, "est.: flange height above the nozzle face", "+-10 mm"),
    "bolt_c": Dim(38.0, "est.: flange bolt centers", "+-5 mm"),
    "bolt_d": Dim(8.5, "est.: clearance for M8", "+-1 mm"),
    "spring_d": Dim(11.0, "est.: spring chamber bore", "+-2 mm"),
    "spring_depth": Dim(58.0, "est.: spring chamber depth from the top", "+-10 mm"),
    "spindle_d": Dim(5.0, "est.: pressure spindle bore through the lower body", "+-1 mm"),
    "feed_d": Dim(2.0, "est.: drilled high-pressure feed passage", "+-0.5 mm"),
    "feed_off": Dim(5.5, "est.: feed passage offset from the axis", "+-1 mm"),
    "inlet_d": Dim(16.0, "est.: inlet boss for an M12 x 1.5 high-pressure pipe union", "+-3 mm"),
    "inlet_bore": Dim(10.4, "standard: M12 x 1.5 tap drill (thread not drawn)", "+-0.3 mm"),
    "leak_d": Dim(3.0, "est.: leak-off port", "+-1 mm"),
}
v = lambda k: float(d[k].value)
L, Ll = v("L"), v("L_low")
body = cq.Workplane("XY").circle(v("d_low") / 2).extrude(Ll)
body = body.union(cq.Workplane("XY").workplane(offset=Ll).circle(v("d_up") / 2).extrude(L - Ll))
fl = cq.Workplane("XY").workplane(offset=v("fl_z")).slot2D(v("fl_len"), v("fl_w")).extrude(v("fl_t"))
body = body.union(fl)
# inlet boss: inclined 60 deg from the axis, on +X, centered at z = 84
z_in, ang = 84.0, math.radians(60)
dirv = cq.Vector(math.sin(ang), 0, math.cos(ang))
boss = cq.Solid.makeCylinder(v("inlet_d") / 2, 22.0, cq.Vector(0, 0, z_in), dirv)
body = body.union(cq.Workplane("XY").add(boss))
# bores
cuts = [
    cq.Workplane("XY").workplane(offset=L - v("spring_depth")).circle(v("spring_d") / 2).extrude(v("spring_depth") + 1),
    cq.Workplane("XY").workplane(offset=-1).circle(v("spindle_d") / 2).extrude(L - v("spring_depth") + 2),
    cq.Workplane("XY").workplane(offset=-1).center(v("feed_off"), 0).circle(v("feed_d") / 2).extrude(z_in + 1 + 4),
    cq.Workplane("XY").workplane(offset=v("fl_z") - 1).pushPoints([(-v("bolt_c") / 2, 0), (v("bolt_c") / 2, 0)])
    .circle(v("bolt_d") / 2).extrude(v("fl_t") + 2),
    cq.Workplane("XY").add(cq.Solid.makeCylinder(v("inlet_bore") / 2, 14.0, cq.Vector(0, 0, z_in) + dirv * 8.5, dirv)),
    cq.Workplane("XY").add(cq.Solid.makeCylinder(v("feed_d") / 2, 12.0, cq.Vector(v("feed_off"), 0, z_in + 3), dirv)),
    cq.Workplane("XY").add(cq.Solid.makeCylinder(v("leak_d") / 2, 14.0, cq.Vector(0, 0, L - 8), cq.Vector(-1, 0, 0))),
]
SHAPE = body
for c in cuts:
    SHAPE = SHAPE.cut(c)

part = Part(
    slug="equinor-troll-a-lifeboat-diesel-nozzle-holder", sources=S, dims=d,
    name="Diesel nozzle holder (injector body) in IN718 for a Troll A lifeboat engine, delivered by drone (Equinor, 2020)",
    catalog_id="equinor-troll-a-lifeboat-diesel-nozzle-holder",
    material="IN718",
    process="metal AM (process not stated; likely LPBF), then finish-machined (est.)",
    grade="D",
    grade_reason="no dimension or photo of the part is published (S1, S2); this is a typical flange-mounted nozzle holder of a "
                 "small marine diesel, every dimension estimated.",
    plausible=["flange-mounted holder with an integral two-bolt flange (many small diesels use a separate clamp or a screw-in holder)",
               "M12 x 1.5 inlet boss at 60 deg, drilled feed passage, spring chamber and spindle bore, leak-off port",
               "cap nut, adjusting screw, spring, spindle, nozzle and nozzle nut (separate parts) not drawn"],
    pins_down=["a diesel nozzle holder from the lifeboat engines on Troll A, obsolete and hard to obtain, printed as a replica in "
               "IN718 and flown about 80 km by drone in August 2020 (S1)"],
    still_guessed=["every dimension and the mounting style", "which engine (the lifeboat engine maker is not named)"],
    min_wall=2.0, min_hole=2.0,
    section_axis="y", section_at=0.0, view=(1.0, -1.0, 0.6),
    role="Body of a fuel injector in the diesel engine of a lifeboat on the Troll A platform: it holds the injection nozzle, carries "
         "the high-pressure feed to it and houses the needle spring (S1).",
    method="Plain CadQuery: a stepped cylinder (17 mm lower body, 24 mm upper body), an integral slotted flange with two M8 "
           "clearance holes, and an inlet boss inclined 60 deg from the axis; then the spring chamber from the top, the spindle "
           "bore through the lower body, a 2 mm feed passage drilled from the nozzle face to the inlet, and a leak-off port. "
           "S1 and S2 publish no drawing, dimension or photo of the part, so the proportions are those of a common "
           "flange-mounted holder for a small diesel; every dimension is marked est.",
    section_suggestion="a full-size 11 mm slice across the lower body (17 mm across, with the 5 mm spindle bore and the 2 mm feed "
                       "passage) fits D40; the flange (52 x 24 x 10 mm) fits T3 whole",
    print_note="The holder is about 100 mm long, so it does not fit FT-1 whole (11-15 mm build height). Full-size pieces that fit: "
               "an 11 mm slice of the lower body on D40, which tests a 2 mm high-pressure passage 2 mm from a wall in IN718, and "
               "the flange on T3.",
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.02, angtol=0.15)
