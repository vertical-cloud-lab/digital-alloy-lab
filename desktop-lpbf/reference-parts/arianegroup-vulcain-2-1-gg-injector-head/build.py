"""ArianeGroup Vulcain 2 / 2.1 gas-generator injector head, printed in one piece by selective laser melting
(form-fit-function copy of the flight design, hot-fired 2015-2016; flown on Ariane 6's Vulcain 2.1).
Reconstruction for issue 430 from the photo in EUCASS2017-306 Fig. 7; every number is a Dim with its source.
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
    Source("S1", "Design and testing of liquid rocket engine injectors for additive manufacturing (EUCASS2017-306)",
           "Airbus Safran Launchers (Soller et al.)", "2017", "https://www.eucass.eu/doi/EUCASS2017-306.pdf",
           "copyrighted, cited only",
           "Sec. 2.4: the Vulcain 2 GG injector printed by SLM with orifices, recess and interfaces unchanged "
           "(form, fit, function); Fig. 7 photo of the printed head (shape and proportions read here) and on the "
           "P8 bench; Fig. 8 the redesigned Vulcain 2.1 head; both hot-fired 2015 and 2016; IN718 and 316L "
           "material programme"),
    Source("S2", "Vulcain 2.1 test fired, 3D printed rocket engine parts lift off 2020", "3D Printing Industry",
           "2018-01-25", "https://3dprintingindustry.com/news/vulcain-2-1-test-fired-3d-printed-rocket-engine-parts-lift-off-2020-127970/",
           "copyrighted, cited only", "the Vulcain 2.1 with a printed gas generator test-fired at DLR Lampoldshausen"),
]
d = {
    "flange_od": Dim(230.0, "est.: absolute scale not published; set for a gas generator of about 10 kg/s "
                            "LOX/LH2 (est.) and checked against the bench photo in S1 Fig. 7", "+-30 %"),
    "flange_t": Dim(0.07 * 230.0, "S1 Fig. 7, flange thickness about 0.07 x its OD", "+-30 %"),
    "bolts": Dim(36, "S1 Fig. 7, about 18 holes on the visible half", "+-4", unit="count"),
    "bolt_d": Dim(9.0, "est.: M8 clearance; S1 Fig. 7 holes about 0.04 x the OD", "+-2 mm"),
    "body_od": Dim(0.84 * 230.0, "S1 Fig. 7, dome body about 0.84 x the flange OD", "+-10 %"),
    "body_h": Dim(0.26 * 230.0, "S1 Fig. 7, body height above the flange about 0.26 x the OD", "+-20 %"),
    "top_flat_d": Dim(0.45 * 230.0, "S1 Fig. 7, recessed flat top about 0.45 x the OD", "+-10 %"),
    "elements": Dim(13, "S1 Fig. 7: a ring of about 12 round features around a central boss on the top, read as "
                        "element caps (count not stated)", "+-4", unit="count"),
    "element_ring_d": Dim(0.30 * 230.0, "S1 Fig. 7", "+-10 %"),
    "port_flange_od": Dim(0.30 * 230.0, "S1 Fig. 7, inlet flanges about 0.30 x the OD", "+-15 %"),
    "port_bolts": Dim(8, "S1 Fig. 7 (8 holes on each inlet flange)", "exact as seen", unit="count"),
    "port_angle": Dim(55.0, "S1 Fig. 7, the two inlets about +-55 deg either side of the viewer, read as "
                            "opposite (110 deg apart is equally possible)", "+-20 deg", unit="deg"),
    "port_tilt": Dim(25.0, "S1 Fig. 7, inlet faces tilted about 25 deg up from vertical", "+-10 deg", unit="deg"),
    "igniter_boss_d": Dim(0.07 * 230.0, "S1 Fig. 7, central boss", "+-30 %"),
    "face_t": Dim(10.0, "est.: injector face plate", "+-4 mm"),
    "wall": Dim(4.0, "est.: dome wall", "+-1.5 mm"),
    "element_lox_bore": Dim(4.0, "est.: LOX post bore", "unknown"),
    "element_annulus_od": Dim(9.0, "est.: hydrogen annulus outer diameter", "unknown"),
    "element_post_od": Dim(7.0, "est.: LOX post outer diameter", "unknown"),
}
Df, tf_, Db, Hb = d["flange_od"].value, d["flange_t"].value, d["body_od"].value, d["body_h"].value
Dt_ = d["top_flat_d"].value
w = d["wall"].value
fp = d["face_t"].value
# body of revolution: face plate and flange at the bottom, a rounded dome with a recessed flat top
prof = (cq.Workplane("XZ").moveTo(0, 0).lineTo(Db / 2, 0).lineTo(Db / 2, tf_)
        .spline([(Db / 2 - 0.10 * Db, tf_ + 0.85 * Hb), (Dt_ / 2 + 6, Hb + tf_)], includeCurrent=True)
        .lineTo(Dt_ / 2, Hb + tf_ - 6).lineTo(0, Hb + tf_ - 6).close())
body = prof.revolve(360, (0, 0, 0), (0, 1, 0))
body = body.union(cq.Workplane("XY").circle(Df / 2).extrude(tf_))
# hydrogen torus manifold (outer) and oxygen dome (center) inside the body
h2 = (cq.Workplane("XZ").moveTo(Db / 2 - w, fp).lineTo(Db / 2 - w, tf_ + 0.2 * Hb)
      .spline([(Db / 2 - 0.12 * Db - w, tf_ + 0.75 * Hb - w)], includeCurrent=True)
      .lineTo(Dt_ / 2 + 10, tf_ + 0.75 * Hb - w).lineTo(Dt_ / 2 + 10, fp).close().revolve(360, (0, 0, 0), (0, 1, 0)))
lox = cq.Workplane("XY").workplane(offset=fp + 12).circle(Dt_ / 2 + 4).extrude(Hb + tf_ - 6 - w - fp - 12)
body = body.cut(h2).cut(lox)
# element ring + center (count read from S1 Fig. 7): LOX bores into the dome, hydrogen annuli open to the face
n_el = int(d["elements"].value)
pts = [(0.0, 0.0)] + [(d["element_ring_d"].value / 2 * math.cos(2 * math.pi * k / (n_el - 1)),
                       d["element_ring_d"].value / 2 * math.sin(2 * math.pi * k / (n_el - 1))) for k in range(n_el - 1)]
h2_feed = cq.Workplane("XY").workplane(offset=fp).circle(Dt_ / 2 + 10.5).circle(0).extrude(10)
posts = cq.Workplane("XY").workplane(offset=fp - 1).pushPoints(pts).circle(d["element_post_od"].value / 2).extrude(12)
body = body.cut(h2_feed.cut(posts))
body = body.cut(cq.Workplane("XY").workplane(offset=-1).pushPoints(pts).circle(d["element_annulus_od"].value / 2)
                .circle(d["element_post_od"].value / 2).extrude(fp + 2))
body = body.cut(cq.Workplane("XY").workplane(offset=-1).pushPoints(pts).circle(d["element_lox_bore"].value / 2)
                .extrude(fp + 14))
# central igniter boss and bore
body = body.union(cq.Workplane("XY").workplane(offset=Hb + tf_ - 8).circle(d["igniter_boss_d"].value / 2).extrude(14))
body = body.cut(cq.Workplane("XY").workplane(offset=-1).circle(d["igniter_boss_d"].value / 2 - 4).extrude(Hb + tf_ + 20))
body = body.cut(cq.Workplane("XY").workplane(offset=-1).circle(d["igniter_boss_d"].value / 2 - 4 + 0.01).extrude(1))
# two inlet necks with 8-bolt flanges (one feeds the hydrogen torus, one the oxygen dome)
Dp = d["port_flange_od"].value
tilt = math.radians(d["port_tilt"].value)
for k, (ang, target_r, target_z) in enumerate(((d["port_angle"].value, Db / 2 - 0.12 * Db, tf_ + 0.45 * Hb),
                                               (180 + d["port_angle"].value, Dt_ / 2 - 5, tf_ + 0.55 * Hb))):
    L = 0.38 * Df
    neck = cq.Workplane("XY").circle(0.36 * Dp).extrude(L)
    fl = cq.Workplane("XY").workplane(offset=L - 10).circle(Dp / 2).extrude(10)
    fl = fl.cut(cq.Workplane("XY").workplane(offset=L - 11).polarArray(0.38 * Dp, 22.5, 360, int(d["port_bolts"].value))
                .circle(3.5).extrude(12))
    bore = cq.Workplane("XY").workplane(offset=-30).circle(0.36 * Dp - 4).extrude(L + 31)
    nk = neck.union(fl)
    xf = lambda s: (s.rotate((0, 0, 0), (0, 1, 0), 90 - math.degrees(tilt)).translate((target_r, 0, target_z))
                    .rotate((0, 0, 0), (0, 0, 1), ang))
    body = body.union(xf(nk))
    body = body.cut(xf(bore))
body = body.cut(cq.Workplane("XY").workplane(offset=-1).polarArray((Df + Db) / 4 + 2, 0, 360, int(d["bolts"].value))
                .circle(d["bolt_d"].value / 2).extrude(tf_ + 2))

part = Part(
    slug="arianegroup-vulcain-2-1-gg-injector-head",
    name="Vulcain 2 / 2.1 gas-generator injector head, one-piece SLM (form-fit-function copy, ArianeGroup)",
    catalog_id="arianegroup-vulcain-2-1-gg-injector-head",
    material="IN718",
    process="LPBF",
    grade="D",
    grade_reason="shape and proportions read from the photo of the printed head (S1 Fig. 7), but no dimension or "
                 "scale reference is published, so the absolute size (230 mm flange) is an estimate (+-30 %); "
                 "the internal manifolds and elements are plausible only.",
    sources=S,
    dims=d,
    plausible=["internal layout: hydrogen torus manifold, central oxygen dome, 13 coax elements (12 on a ring plus "
               "one at the center), element sizes", "which inlet feeds which manifold", "IN718: S1's material "
               "programme covers IN718 and 316L; the flight head's alloy is not stated"],
    pins_down=["the topology: a domed head on a bolted flange with two flanged inlet necks and a central igniter "
               "boss, all one piece (S1 Fig. 7)", "proportions of flange, dome, top flat and inlet flanges (S1 Fig. 7, "
               "+-10-20 %)", "interfaces identical to the flight hardware (S1 Sec. 2.4)"],
    still_guessed=["absolute scale", "element count and pattern (S1 says orifices and recess lengths are unchanged "
                   "from the flight design, not what they are)", "the inlet positions on the far side"],
    min_wall=round((d["element_annulus_od"].value - d["element_post_od"].value) / 2, 2),
    min_hole=d["element_lox_bore"].value,
    section_axis="y",
    view=(1.0, -1.0, 0.8),
    role="Injector head of the gas generator that drives the Vulcain 2.1 turbopumps (Ariane 6 core stage): it meters "
         "and mixes LOX and LH2 into the GG combustion chamber, whose hot gas feeds the turbine inlet ducts. The "
         "printed head keeps the flight design's orifices and its interfaces to the feed valves, igniter and GG "
         "chamber (S1).",
    method="""
1. S1 Fig. 7 (photo of the printed head, near side view from above) gives the proportions: dome body 0.84 x the
   flange OD, body height 0.26 x, recessed top 0.45 x, inlet flanges 0.30 x, about 36 flange bolts, 8 bolts per
   inlet flange, a ring of about 12 round features around a central boss.
2. No scale is published. The flange OD is set at 230 mm (est.) for a LOX/LH2 gas generator of about 10 kg/s;
   every other outside dimension follows from the ratios.
3. Inside (plausible): a hydrogen torus feeding the element annuli through a plenum above the face plate, the
   oxygen dome feeding the element posts, the igniter bore on the axis.
""",
    section_suggestion="a 36 mm-diameter core of the face plate with the central element and igniter bore, 15 mm tall, on the D40 plate",
    print_note="""
The head (about 230 mm across) is well beyond FT-1; a 0.15x whole-part print (35 mm, 12 mm tall) fits the D40 plate
as a shape model, and a full-size 36 mm core of the face plate with the central element checks the 1 mm hydrogen
annulus around a 7 mm LOX post.
""",
)

if __name__ == "__main__":
    finish(part, body, HERE, tol=0.06, angtol=0.25)
