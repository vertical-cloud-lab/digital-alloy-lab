"""Equinor printed diesel nozzle part for a lifeboat on the Troll A platform, redesigned and printed in Inconel 718 because
the original is no longer made, and flown 80 km from Mongstad to Troll A by a Camcopter S-100 drone on 28 August 2020.
Reconstruction for issue 578 (grade D): S1 gives the part's name ("diesel nozzle"), the alloy and the story, with no
dimensions; S2 (read) calls it a diesel nozzle holder that was 3D scanned, redesigned and printed. The model is a plausible injector nozzle holder of a small
marine diesel: a body with a clamp flange, a nozzle-nut spigot, a side fuel inlet, an offset fuel passage, a spring
chamber and a leak-off port. Run through the build wrapper only.
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Drone delivers replacement component to North Sea Troll platform", "Offshore Magazine", "2020-08-28",
           "https://www.offshore-mag.com/regional-reports/north-sea-europe/article/14182548/drone-delivers-replacement-component-to-north-sea-troll-platform",
           "copyrighted, cited only",
           "a diesel nozzle for a lifeboat on Troll A, no longer made and hard to get, redesigned, modeled in 3D and printed in Inconel 718; "
           "flown 80 km from Mongstad by a Camcopter S-100 (Nordic Unmanned) in about an hour"),
    Source("S2", "Equinor 3D prints obsolete parts to be delivered offshore by drone", "3DPrint.com", "2020",
           "https://3dprint.com/272565/equinor-3d-prints-obsolete-parts-to-be-delivered-offshore-drone/", "copyrighted, cited only",
           "read: the part flown out was a diesel nozzle holder, an obsolete part that was 3D scanned, redesigned and printed in "
           "Inconel 718; no dimension or photo of the part"),
]
d = {
    "body_d": Dim(21.0, "est.: nozzle holder body of a small marine diesel", "+-5"),
    "body_len": Dim(50.0, "est.", "+-15"),
    "spigot_d": Dim(17.0, "est.: nozzle-nut thread envelope (M17 x 1 class)", "+-3"),
    "spigot_len": Dim(20.0, "est.", "+-6"),
    "top_d": Dim(16.0, "est.", "+-4"),
    "top_len": Dim(15.0, "est.", "+-5"),
    "flange_l": Dim(46.0, "est.: two-bolt clamp flange", "+-10"),
    "flange_w": Dim(22.0, "est.", "+-5"),
    "flange_t": Dim(8.0, "est.", "+-3"),
    "clamp_hole": Dim(9.0, "est.: M8 clearance", "+-2"),
    "inlet_d": Dim(6.0, "est.: fuel inlet bore in the side boss", "+-2"),
    "fuel_d": Dim(2.5, "est.: drilled-equivalent fuel passage", "+-0.8"),
    "spring_d": Dim(8.0, "est.: spring chamber", "+-2"),
    "leak_d": Dim(3.0, "est.: leak-off port", "+-1"),
}
v = {k: float(x.value) for k, x in d.items()}
z1 = v["spigot_len"]
z2 = z1 + v["body_len"]
z3 = z2 + v["top_len"]
body = cq.Workplane("XY").circle(v["spigot_d"] / 2).extrude(z1)
body = body.union(cq.Workplane("XY").workplane(offset=z1).circle(v["body_d"] / 2).extrude(v["body_len"]))
body = body.union(cq.Workplane("XY").workplane(offset=z2).circle(v["top_d"] / 2).extrude(v["top_len"]))
# clamp flange with two bolt holes
zf = z1 + 22
body = body.union(cq.Workplane("XY").box(v["flange_l"], v["flange_w"], v["flange_t"]).translate((0, 0, zf + v["flange_t"] / 2)))
for s in (-1, 1):
    body = body.cut(cq.Workplane().add(cq.Solid.makeCylinder(v["clamp_hole"] / 2, v["flange_t"] + 2, cq.Vector(s * (v["flange_l"] / 2 - 7), 0, zf - 1))))
# side fuel inlet boss (toward +y) near the top of the body
zi = z2 - 8
body = body.union(cq.Workplane().add(cq.Solid.makeCylinder(7.0, v["body_d"] / 2 + 10, cq.Vector(0, 0, zi), cq.Vector(0, 1, 0))))
# internal passages, cut one at a time
yf = 6.0
cuts = [
    cq.Solid.makeCylinder(v["inlet_d"] / 2, 12.0, cq.Vector(0, v["body_d"] / 2 + 10.5, zi), cq.Vector(0, -1, 0)),       # inlet bore
    cq.Solid.makeCylinder(v["fuel_d"] / 2, v["body_d"] / 2 + 1.0 - yf + 1.5, cq.Vector(0, v["body_d"] / 2 - 0.5, zi), cq.Vector(0, -1, 0)),  # cross-drill
    cq.Solid.makeCylinder(v["fuel_d"] / 2, zi + 1.0 + 1.0, cq.Vector(0, yf, -1.0)),                                    # down to the nozzle face
    cq.Solid.makeCylinder(v["spring_d"] / 2, z3 - (z1 + 5) - 2.0, cq.Vector(0, -0.5, z1 + 5)),                         # spring chamber
    cq.Solid.makeCylinder(v["leak_d"] / 2, 4.0, cq.Vector(0, -0.5, z3 - 3.0)),                                         # leak-off
    cq.Solid.makeCylinder(1.0, 4.0, cq.Vector(0, -5.0, -1.0)),                                                          # locating pin hole
]
for c in cuts:
    body = body.cut(cq.Workplane().add(c))

part = Part(
    slug="equinor-troll-a-in718-lifeboat-diesel-nozzle",
    name="Equinor printed Inconel 718 diesel nozzle (holder) for a Troll A lifeboat engine, delivered by drone (2020)",
    catalog_id="equinor-troll-a-in718-lifeboat-diesel-nozzle",
    material="IN718",
    process="Metal AM (process not named; LPBF, est.)",
    grade="D",
    grade_reason="S1 gives the part's name, alloy and story with no dimension or drawing; S2 calls it a diesel nozzle holder, scanned and redesigned before printing. The "
                 "holder's body, flange, ports and passages are a plausible small marine-diesel injector nozzle holder.",
    sources=S,
    dims=d,
    plausible=["21 mm body with a 17 mm nozzle-nut spigot, 85 mm overall", "46 x 22 mm two-bolt clamp flange", "side inlet boss with a 6 mm "
               "bore, a 2.5 mm offset fuel passage to the nozzle face, an 8 mm spring chamber and a 3 mm leak-off"],
    pins_down=["a diesel nozzle (holder) for a lifeboat engine on Troll A, no longer made, redesigned and printed in Inconel 718 (S1, S2)",
               "flown 80 km from Mongstad to Troll A by drone on 28 August 2020 (S1)"],
    still_guessed=["which engine and which part exactly", "every dimension", "the internal passages"],
    min_wall=0.75,
    min_hole=v["fuel_d"],
    section_axis="x",
    section_at=0.0,
    view=(1.0, -1.2, 0.6),
    role="Fuel-injection part of a lifeboat's diesel engine on an offshore platform: the original is out of production, so Equinor "
         "re-modeled and printed it in Inconel 718 and flew it out by drone (S1).",
    method="""
1. S1 names the part and alloy and tells the delivery; S2's summary calls it a nozzle holder. No dimension is public.
2. The model is a small marine-diesel injector nozzle holder: a 21 mm body on a 17 mm nozzle-nut spigot with a 16 mm top, a two-bolt clamp flange, a side inlet boss, a 2.5 mm fuel passage offset 6 mm from the axis down to the nozzle face, an 8 mm spring chamber and a leak-off port.
""",
    section_suggestion="a full-size 11 mm slab through the fuel passage and spring chamber on T3; or the whole holder at about 0.4x on D40",
    print_note="""
The holder is about 46 x 31 x 85 mm. A full-size 11 mm slab through the offset fuel passage and the spring chamber fits T3 and
tests a 2.5 mm passage running 70 mm along a part with 0.75 mm between it and the chamber. FT-1 has no nickel alloy yet; in 316L
or AlSi10Mg the piece is a geometry test only.
""",
)

if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(body.val()), HERE, tol=0.02, angtol=0.15)
