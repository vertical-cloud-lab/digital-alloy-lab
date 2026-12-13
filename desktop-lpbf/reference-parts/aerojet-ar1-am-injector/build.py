"""Aerojet Rocketdyne AR1 additively manufactured main-injector element (single-element hot-fire article, SLM,
tested above 2,000 psi in 2015). Reconstruction for issue 430: grade D, a plausible oxidizer-rich-gas / kerosene
swirl-coaxial element and its test body sized from AR1-class flows; no drawings are public.
Run with the CadQuery env: python build.py
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402


S = [
    Source("S1", "Additive manufacturing of rocket engine components: AR1 injector (review, as cited in the catalog "
           "row)", "(Edison answer)", "2023", "", "copyrighted, cited only",
           "70 % cost reduction; about one year to four months; hot fire at NASA Glenn"),
    Source("S2", "Aerojet Rocketdyne hot-fire tests additive manufactured components for the AR1 engine to maintain "
           "2019 delivery", "Space Foundation (Aerojet Rocketdyne release)", "2015-03-16",
           "https://www.spacefoundation.org/2015/03/16/aerojet-rocketdyne-hot-fire-tests-additive-manufactured-components-for-the-ar1-engine-to-maintain-2019-delivery/",
           "copyrighted, cited only", "single-element main-injector hot-fire tests of several element designs and "
           "fabrication methods, selective laser melting, above 2,000 psi, at Sacramento"),
    Source("S3", "NASA, industry test additively manufactured rocket engine injector", "NASA", "2013-07",
           "https://www.nasa.gov/news-release/nasa-industry-test-additively-manufactured-rocket-engine-injector",
           "US-gov public domain (text)", "Glenn firings for Aerojet Rocketdyne of a LOX/gaseous-hydrogen SLM "
           "injector assembly (not AR1 hardware); more than a year conventionally against under four months, 70 % "
           "lower cost"),
]
d = {
    "engine_thrust": Dim(500000, "catalog row / S2: AR1 is a 500,000 lbf-class LOX/kerosene ORSC booster engine",
                         "class", unit="lbf"),
    "engine_flow": Dim(730.0, "est.: 2.22 MN / (311 s x 9.81) at an assumed sea-level Isp of 311 s", "+-10 %",
                       unit="kg/s"),
    "elements": Dim(450, "est.: main-injector element count of a 500 klbf ORSC engine (RD-180 class, per chamber)",
                    "300-600", unit="count"),
    "gas_bore": Dim(12.0, "est.: about 1.2 kg/s of oxygen-rich gas per element at about 110 kg/m3 and 100 m/s",
                    "+-3"),
    "post_wall": Dim(1.5, "est.", "+-0.5"),
    "fuel_gap": Dim(1.0, "est.: kerosene swirl annulus around the post tip", "+-0.4"),
    "swirl_holes": Dim(4, "est.: tangential kerosene inlets", "+-2", unit="count"),
    "swirl_hole_d": Dim(1.6, "est.", "+-0.5"),
    "recess": Dim(4.0, "est.: post recess behind the face", "+-2"),
    "body_od": Dim(60.0, "est.: single-element test body", "+-15"),
    "body_len": Dim(70.0, "est.", "+-20"),
    "manifold_id": Dim(20.0, "est.: kerosene manifold round the post", "+-5"),
    "manifold_od": Dim(40.0, "est.", "+-8"),
    "manifold_h": Dim(10.0, "est.", "+-4"),
    "fuel_port_bore": Dim(6.0, "est.: radial kerosene inlet", "+-2"),
    "flange_od": Dim(90.0, "est.: bolted to the test chamber", "+-15"),
    "flange_t": Dim(10.0, "est.", "+-3"),
    "flange_bolts": Dim(6, "est.", "+-2", unit="count"),
    "bolt_hole": Dim(6.6, "est.: M6 clearance", "+-1"),
}
B = d["gas_bore"].value
r_post_o = B / 2 + d["post_wall"].value
r_ann_o = r_post_o + d["fuel_gap"].value
Lb, Do = d["body_len"].value, d["body_od"].value
tf = d["flange_t"].value
# body: z = 0 at the injector face, the gas inlet at z = Lb
body = cq.Workplane("XY").circle(Do / 2).extrude(Lb)
body = body.union(cq.Workplane("XY").circle(d["flange_od"].value / 2).extrude(tf))
boss = cq.Solid.makeCylinder(8.0, Do / 2 + 12.0, cq.Vector(0, 0, 0.55 * Lb), cq.Vector(1, 0, 0))
body = body.union(cq.Workplane("XY").add(boss))
tools = []
# gas post bore through the body (the post is the body material left round it)
tools.append(cq.Solid.makeCylinder(B / 2, Lb + 2, cq.Vector(0, 0, -1)))
# post recess and the kerosene annulus at the face: annulus from the face to the swirl plane
zs = 14.0  # swirl plane above the face (est.)
ann = cq.Solid.makeCylinder(r_ann_o, zs, cq.Vector(0, 0, -1)).cut(cq.Solid.makeCylinder(r_post_o, zs + 2,
                                                                                    cq.Vector(0, 0, d["recess"].value - 1)))
tools.append(ann)
# kerosene manifold ring, fed by the radial port
zm = 0.55 * Lb
tools.append(cq.Solid.makeCylinder(d["manifold_od"].value / 2, d["manifold_h"].value,
                                   cq.Vector(0, 0, zm - d["manifold_h"].value / 2))
             .cut(cq.Solid.makeCylinder(d["manifold_id"].value / 2, d["manifold_h"].value + 2,
                                        cq.Vector(0, 0, zm - d["manifold_h"].value / 2 - 1))))
tools.append(cq.Solid.makeCylinder(d["fuel_port_bore"].value / 2, Do / 2 + 14.0,
                                   cq.Vector(d["manifold_od"].value / 2 - 2.0, 0, zm), cq.Vector(1, 0, 0)))
# feed passages from the manifold down to the swirl plane, then tangential holes into the annulus
n = int(d["swirl_holes"].value)
rf = (d["manifold_id"].value / 2 + d["manifold_od"].value / 2) / 2
for k in range(n):
    a = math.radians(45 + k * 360.0 / n)
    cx, cy = rf * math.cos(a), rf * math.sin(a)
    tools.append(cq.Solid.makeCylinder(1.2, zm - zs + 1.0, cq.Vector(cx, cy, zs - 1.0)))
    # tangential hole: from the feed passage toward a point tangent to the annulus
    tx, ty = -math.sin(a), math.cos(a)
    px, py = r_ann_o * 0.85 * math.cos(a), r_ann_o * 0.85 * math.sin(a)
    vx, vy = cx - px, cy - py
    L = math.hypot(vx, vy)
    tools.append(cq.Solid.makeCylinder(d["swirl_hole_d"].value / 2, L + 1.5,
                                       cq.Vector(px + tx * 0.6, py + ty * 0.6, zs - 2.0),
                                       cq.Vector(vx / L, vy / L, 0)))
nb = int(d["flange_bolts"].value)
rbc = (d["flange_od"].value / 2 + Do / 2) / 2
for k in range(nb):
    a = math.radians(30 + k * 360.0 / nb)
    tools.append(cq.Solid.makeCylinder(d["bolt_hole"].value / 2, tf + 2, cq.Vector(rbc * math.cos(a),
                                                                                rbc * math.sin(a), -1)))
tool = tools[0]
for t in tools[1:]:
    tool = tool.fuse(t)
inj = body.cut(cq.Workplane("XY").add(tool.clean()))
_v = inj.val()
inj_solid = max(_v.Solids(), key=lambda s_: s_.Volume()) if hasattr(_v, "Solids") else _v
per_el = d["engine_flow"].value * 0.72 / d["elements"].value

part = Part(
    slug="aerojet-ar1-am-injector",
    name="Aerojet Rocketdyne AR1 additively manufactured main-injector element (single-element hot-fire article, SLM)",
    catalog_id="aerojet-ar1-am-injector",
    material="IN625",
    process="LPBF",
    grade="D",
    grade_reason="the sources say only that single AR1 main-injector elements were printed by SLM and fired above "
                 "2,000 psi (S2); the element and its test body are plausible shapes sized from AR1-class flows.",
    sources=S,
    dims=d,
    plausible=["a swirl-coaxial element: oxygen-rich turbine gas through a 12 mm post, kerosene swirled in through "
               "four tangential holes into a 1 mm annulus", "the test body, kerosene manifold, radial inlet and "
               "bolted flange", "IN625: the alloy is not published (oxygen-rich service favors nickel alloys)"],
    pins_down=[f"AR1-class flow: about {d['engine_flow'].value:.0f} kg/s, of which about 72 % is oxygen-rich gas, so "
               f"about {per_el:.1f} kg/s per element across an estimated {d['elements'].value} elements",
               "single-element hot fires above 2,000 psi of SLM-built elements, several designs (S2)"],
    still_guessed=["element type and every dimension", "the alloy", "the full-scale main injector is not drawn"],
    min_wall=d["post_wall"].value,
    min_hole=d["swirl_hole_d"].value,
    section_axis="y",
    view=(1.0, -1.3, 0.8),
    role="AR1 was Aerojet Rocketdyne's 500,000 lbf-class LOX/kerosene oxygen-rich staged-combustion booster engine "
         "(a US alternative to the RD-180; it did not enter service). In 2015 the company hot-fired single "
         "main-injector elements made by selective laser melting at over 2,000 psi to compare element designs and "
         "fabrication methods (S2). (The 70 % cost and four-month claims often attached to it belong to a 2013 "
         "LOX/hydrogen SLM injector that NASA Glenn fired for Aerojet Rocketdyne, S3.)",
    method=f"""
1. AR1 is 500,000 lbf class (S2). At an assumed sea-level Isp of 311 s the flow is about
   {d['engine_flow'].value:.0f} kg/s; in an oxygen-rich staged-combustion engine about 72 % of it reaches the main
   injector as oxygen-rich turbine gas.
2. With an estimated {d['elements'].value} elements that is about {per_el:.1f} kg/s of gas per element; at about
   110 kg/m3 and 100 m/s the post bore is about 12 mm.
3. The element is drawn as a swirl-coaxial post with a 1 mm kerosene annulus fed by four tangential holes from a
   manifold ring, inside a 60 mm single-element test body with a bolted flange. All estimates.
""",
    section_suggestion="the whole element body fits the D40 plate at 0.4x; a full-size 15 mm slice through the "
                       "swirl plane (90 mm flange) does not fit, but the body without its flange (60 mm) fits "
                       "the T3 plate as an 11 mm slice",
    print_note="""
The test body is 90 mm across the flange and 70 mm long: too big for FT-1 whole. An 11 mm-thick full-size slice
through the swirl plane (60 mm body, without the flange) on the T3 plate shows the 1.6 mm tangential holes and the
1 mm annulus, both printable at 76 um spot size; or print the whole body at 0.4x on the D40 plate.
""",
)

if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(inj_solid), HERE, tol=0.03, angtol=0.2)
