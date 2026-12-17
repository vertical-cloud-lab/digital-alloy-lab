"""Jaw hub of the flexible coupling for the marine sanitation device (MSD) effluent pump of the tanker Polar Endeavour
(ConocoPhillips Polar Tankers, ABS, Sembcorp Marine; printed by 3D Metalforge), ABS-approved after six months in
service (2021). Grade D: ABS's photo shows the printed metal hub (three jaws, keyed bore, set-screw hole) and a
six-leg spider, but nothing of known size; the hub is drawn at the size of a common jaw coupling for a small pump.
Issue 574. Run with the CadQuery env: python build.py"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "ABS Approves 3D Printed Spare Parts After Successful Testing on an Oil Tanker", "ABS (American Bureau of Shipping)",
           "2021-11-24", "https://pressreleases.eagle.org/news/abs-approves-3d-printed-spare-parts-after-successful-testing-on-an-oil-tanker",
           "copyrighted, cited only", "flexible coupling for the MSD pump: metal coupling sleeves with a non-metallic spider; six months "
           "in service, crew inspection, remote ABS survey"),
    Source("S2", "3D printed marine parts validated after successful tests on board Endeavour oil tanker", "3D Printing Industry",
           "2021-11-28", "https://3dprintingindustry.com/news/3d-printed-marine-parts-validated-after-successful-tests-on-board-endeavour-oil-tanker-200328/",
           "copyrighted, cited only", "3D Metalforge and Sembcorp Marine; validated in good working condition"),
    Source("S3", "3D Printed Parts Installed on Oil Tanker", "MarineLink", "2021-02-16",
           "https://www.marinelink.com/news/3d-printed-parts-installed-on-oil-tanker-485345", "copyrighted, cited only",
           "ABS image, panel 'Full Flexible Coupling for Marine Sanitation Devices (MSDs) Effluent Pump': a black six-leg spider and "
           "the metal hub with three jaws, keyed bore and a set-screw hole (all proportions here)"),
    Source("S4", "Polar Tankers trials 3D-printed pump parts on tanker", "The Maritime Executive", "2021-02-16",
           "https://maritime-executive.com/article/polar-tankers-trials-3d-printed-pump-parts-on-tanker", "copyrighted, cited only",
           "'a full flexible coupling for an effluent pump'; the shop's print materials: stainless steel, maraging steel, bronze, Inconel"),
]
d = {
    "OD": Dim(64.0, "est.: about the size of a commercial jaw coupling for a few-kW pump motor; nothing in S3's photo has a known size", "+-30 %"),
    "bore": Dim(24.0, "S3 photo: bore about 0.36 of the hub diameter (120 px against 330 px)", "+-15 %"),
    "L_hub": Dim(30.0, "S3 photo: hub body about 0.45 of its diameter long below the jaws", "+-20 %"),
    "jaw_h": Dim(18.0, "S3 photo: jaws stand about 0.28 hub diameters", "+-20 %"),
    "jaw_ang": Dim(50.0, "S3 photo: three sector jaws, each a little under a sixth of the circle (room for the mating hub's jaws and six spider legs)", "+-8", unit="deg"),
    "jaw_ri": Dim(18.0, "S3 photo: jaws start about 0.55 of the radius out, past a ring around the bore", "+-3 mm"),
    "key_w": Dim(8.0, "standard: DIN 6885 key for a 24 mm shaft (8 x 7, hub groove 3.3 mm)", "+-1 mm"),
    "key_t": Dim(3.3, "standard: DIN 6885 hub groove depth", "+-0.5 mm"),
    "set_d": Dim(5.0, "S3 photo: radial set-screw hole through the keyway; drawn as an M6 tap drill", "+-1 mm"),
}
v = lambda k: float(d[k].value)
R, Lh, jh = v("OD") / 2, v("L_hub"), v("jaw_h")
hub = cq.Workplane("XY").circle(R).extrude(Lh)
# jaws stop 0.3 mm inside the rim: flush cylindrical faces make OCC's face merging fail on later cuts
ring = cq.Workplane("XY").workplane(offset=Lh - 0.5).circle(R - 0.3).circle(v("jaw_ri")).extrude(jh + 0.5)
for k in range(3):
    a0, a1 = math.radians(120.0 * k - v("jaw_ang") / 2), math.radians(120.0 * k + v("jaw_ang") / 2)
    big = 3 * R
    wedge = (cq.Workplane("XY").workplane(offset=Lh - 1)
             .polyline([(0, 0), (big * math.cos(a0), big * math.sin(a0)), (big * math.cos((a0 + a1) / 2) * 1.2, big * math.sin((a0 + a1) / 2) * 1.2),
                        (big * math.cos(a1), big * math.sin(a1))]).close().extrude(jh + 2))
    hub = hub.union(ring.intersect(wedge))
SHAPE = (hub.cut(cq.Workplane("XY").workplane(offset=-1).circle(v("bore") / 2).extrude(Lh + jh + 2))
         .cut(cq.Workplane("XY").workplane(offset=-1).center(v("bore") / 2, 0).rect(2 * v("key_t"), v("key_w")).extrude(Lh + 2))
         .cut(cq.Workplane("XY").add(cq.Solid.makeCylinder(v("set_d") / 2, R + 2, cq.Vector(0, 0, Lh / 2), cq.Vector(1, 0, 0)))))

part = Part(
    slug="abs-polar-endeavour-msd-pump-flexible-coupling", sources=S, dims=d,
    name="Printed jaw hub of the flexible coupling for the MSD effluent pump of the tanker Polar Endeavour (3D Metalforge, Sembcorp Marine, ABS)",
    catalog_id="abs-polar-endeavour-msd-pump-flexible-coupling",
    material="17-4PH",
    process="metal AM (process not stated; 3D Metalforge runs LPBF and DED), bore and keyway machined",
    grade="D",
    grade_reason="S3's photo fixes the hub's form and proportions (three sector jaws, keyed bore, set-screw hole), but nothing in it has "
                 "a known size; the 64 mm hub is the size of a common jaw coupling for a small pump.",
    plausible=["17-4PH as the alloy (not disclosed; S4 lists stainless steel, maraging steel, bronze and Inconel)",
               "hub diameter 64 mm (scales every length)", "DIN 6885 keyway for a 24 mm shaft, M6 set screw"],
    pins_down=["a jaw-type flexible coupling: metal hubs with three sector jaws, keyed bores and set screws, and a six-leg non-metallic "
               "spider (S1, S3 photo)", "ABS approval after six months in service on Polar Endeavour, 2021 (S1)"],
    still_guessed=["absolute size, bore and jaw dimensions", "alloy and process", "whether both hubs were printed"],
    min_wall=3.0, min_hole=5.0,
    section_axis="y", section_at=0.0, view=(1.0, -1.0, 1.0),
    role="One of the two metal hubs of the jaw coupling between the motor and the effluent pump of the tanker's marine sanitation device; "
         "the elastomer-type spider between the hubs takes misalignment and shock (S1).",
    method="Plain CadQuery: a cylindrical hub with three sector jaws (each 50 deg, from 0.55 of the radius to the rim) on one face, then a "
           "bore, a keyway and a radial set-screw hole through the keyway. Proportions are from S3's photo of the hub: diameter about "
           "330 px, bore about 120 px (0.36), hub body about 0.45 and jaws about 0.28 of the diameter. The photo has no known size, so "
           "the hub is drawn at 64 mm, the size of a common jaw coupling for a pump of a few kilowatts. The second hub (the same part, "
           "turned 60 deg) and the spider are not drawn.",
    section_suggestion="a full-size 11 mm slice through the jaws (64 mm across) fits T3; the whole hub at 0.3x fits D40",
    print_note="The hub is 64 mm across and 48 mm tall, too tall for FT-1 at full size. A full-size 11 mm slice through the jaws fits T3 "
               "and tests the jaw roots; printing the whole hub at about 0.3x on D40 shows the jaw and keyway form.",
    notes="S3's photo shows the spider printed too, in a black polymer; the row's metal-part count is not stated (S1).",
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.03, angtol=0.15)
