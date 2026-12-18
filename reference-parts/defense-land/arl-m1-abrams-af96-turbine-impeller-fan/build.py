"""M1 Abrams engine-compartment impeller ("propeller") fan, printed in AF96 steel by laser powder bed fusion at the
Army Research Laboratory (2019). Reconstruction for issue 575: the fan has never been shown or dimensioned in public
sources, so it is drawn as a generic unshrouded axial fan impeller of a size an LPBF machine of the time could
build. Every number is an estimate (grade D). Run with the CadQuery env: python build.py
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "3D steel printing at forefront of modernization, readiness", "Army News Service (army.mil)",
           "2020-03-31", "https://www.army.mil/article/234017", "US-gov public domain",
           "'The ARL team successfully printed a replacement propeller fan for the battle tank'; sand 'gets sucked in "
           "and grinds down the blades'; spare parts can take more than a year; its photo of a table of ARL-printed "
           "metal parts (DoD photo, Feb 10, 2020; api.army.mil image 1baf61b4) shows, out of focus behind a bracket, "
           "two bladed rotors: a dark one with broad swept blades and a lighter one with about ten blades. Neither "
           "is identified as the fan; they support an axial form but give no dimensions"),
    Source("S2", "Researchers 3-D print ultra-strong steel parts from powder",
           "US Army CCDC Army Research Laboratory (army.mil)", "2019-03-12", "https://www.army.mil/article/217861",
           "US-gov public domain",
           "AF96 powder printed by laser powder bed fusion; 'We've printed some impeller fans for the M1 Abrams ... "
           "turbine engine and we can deliver that part - they can use it, and it works. But it's not a qualified "
           "part'; photos of a researcher with a sample part (not the fan)"),
    Source("S3", "U.S. Army Develop Ultra-Strong 3-D Printed Steel Parts to Revolutionize Battlefield Logistics",
           "DSIAC (DTIC)", "2019-03-26",
           "https://dsiac.dtic.mil/articles/u-s-army-develop-ultra-strong-3-d-printed-steel-parts-to-revolutionize-battlefield-logistics",
           "US-gov public domain",
           "the fans 'cool the fan motor in the tank engine' and 'allow air to flow evenly, controlling the "
           "temperature of the vehicle'; no photo"),
]
d = {
    "tip_d": Dim(200.0, "est.: an engine-compartment cooling fan small enough for a 250 mm LPBF build plate (the "
                        "common size in 2019); nothing published", "+-50 %"),
    "hub_d": Dim(70.0, "est.: hub-to-tip ratio 0.35, typical of a low-pressure axial fan", "+-30 %"),
    "hub_len": Dim(40.0, "est.: hub length to carry the root chord", "+-30 %"),
    "blades": Dim(9, "est.: a common blade count for a small axial cooling fan", "+-3", unit="count"),
    "root_chord": Dim(46.0, "est.: about 2 root pitches' worth of solidity at the hub", "+-30 %"),
    "tip_chord": Dim(40.0, "est.: slight taper to the tip", "+-30 %"),
    "root_t": Dim(5.0, "est.: root thickness, thickened against sand erosion and bending", "+-40 %"),
    "tip_t": Dim(2.5, "est.: tip thickness", "+-40 %"),
    "root_angle": Dim(50.0, "est.: blade angle from the plane of rotation at the root", "+-10 deg", unit="deg"),
    "tip_angle": Dim(28.0, "est.: blade angle at the tip (the twist keeps the flow even along the span)", "+-10 deg",
                     unit="deg"),
    "bore": Dim(25.0, "est.: motor shaft bore", "+-30 %"),
    "key_w": Dim(8.0, "est.: keyway width for a 25 mm shaft", "+-2 mm"),
}
v = lambda k: float(d[k].value)
R, rh, Lh, n = v("tip_d") / 2, v("hub_d") / 2, v("hub_len"), int(v("blades"))

# fan axis along z; one blade along +x, its chord in the y-z plane, staggered from the plane of rotation (y)
hub = cq.Workplane("XY").circle(rh).extrude(Lh / 2, both=True)
blade = (cq.Workplane("YZ").workplane(offset=rh - 3).transformed(rotate=(0, 0, v("root_angle")))
         .rect(v("root_chord"), v("root_t"))
         .workplane(offset=R - rh + 3).transformed(rotate=(0, 0, v("tip_angle") - v("root_angle")))
         .rect(v("tip_chord"), v("tip_t")).loft(ruled=True))
body = hub
for i in range(n):
    body = body.union(blade.rotate((0, 0, 0), (0, 0, 1), 360.0 * i / n))
body = body.intersect(cq.Workplane("XY").circle(R).extrude(Lh, both=True))  # trim the tip corners round
bore = cq.Workplane("XY").circle(v("bore") / 2).extrude(Lh, both=True)
key = cq.Workplane("XY").center(v("bore") / 2, 0).rect(6.0, v("key_w")).extrude(Lh, both=True)
body = body.cut(bore).cut(key)
try:
    body = body.faces(">Z").edges("not %LINE").chamfer(1.0)
except Exception:
    pass

part = Part(
    slug="arl-m1-abrams-af96-turbine-impeller-fan",
    name="M1 Abrams engine cooling impeller (propeller) fan, LPBF printed in AF96 steel by ARL",
    catalog_id="arl-m1-abrams-af96-turbine-impeller-fan", material="AF-96",
    process="LPBF",
    grade="D",
    grade_reason="no identified photo, drawing or dimension of the fan is public; S1's photo of ARL-printed parts "
                 "shows two unidentified, out-of-focus bladed rotors in the background, which fit an axial form. It is "
                 "drawn as a generic unshrouded axial fan impeller (9 twisted flat-plate blades on a keyed hub, 200 mm "
                 "across) of a size a 2019 LPBF machine could build. The material, AF96 steel by LPBF, is stated (S2, "
                 "S3).",
    sources=S, dims=d,
    plausible=["the axial (propeller) form: S1 says 'propeller fan', S2 and S3 'impeller fans', and S1's photo has "
               "two axial-looking rotors in the background (unidentified); a centrifugal impeller is still possible",
               "blade count, twist, flat-plate sections, the keyed bore",
               "every dimension"],
    pins_down=["AF96 steel powder printed by laser powder bed fusion at ARL, Aberdeen Proving Ground (S2, S3)",
               "the job: cooling air in the Abrams engine compartment, where ingested sand grinds the blades down "
               "(S1, S3)", "delivered and 'it works', but not a qualified part (S2)"],
    still_guessed=["axial or centrifugal", "the whole geometry and size", "which motor or engine accessory it fits"],
    min_wall=v("tip_t"), min_hole=v("bore"), section_axis="y", view=(1.0, -1.2, 1.1),
    role="Cooling-air fan in the M1 Abrams engine compartment (the sources say it cools 'the fan motor in the tank "
         "engine' and keeps the air flow, and so the vehicle's temperature, even). Desert sand drawn through it "
         "grinds the blades down and can leave the tank unable to run, and spares can take more than a year, so ARL "
         "printed replacements in its AF96 steel; usable, but not qualified (S1-S3).",
    method="""
1. The sources give the function, the alloy (AF96) and the process (LPBF), and no geometry.
2. A generic unshrouded axial impeller is drawn: a 70 mm keyed hub, 40 mm long, and nine flat-plate blades lofted
   from a 46 x 5 mm root section at 50 deg to the plane of rotation to a 40 x 2.5 mm tip at 28 deg, trimmed to a
   200 mm tip circle (small enough for a 250 mm LPBF plate).
3. Thick roots and tips are a nod to the sand erosion the sources describe.
""",
    section_suggestion="the hub with blade roots: a 47 mm wide, 11 mm thick slice across the hub, full size on T3",
    print_note="""
At about 200 x 200 x 40 mm the impeller needs about 0.24x to fit FT-1 whole (the T3 plate's 47 mm width). The
useful full-size piece is a hub slice with two or three blade roots, 11 mm tall, on the T3 plate; or a single blade
laid flat. Blade overhangs need supports in any orientation but hub-down.
""",
)
if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(body.val()), HERE, tol=0.05, angtol=0.2)
