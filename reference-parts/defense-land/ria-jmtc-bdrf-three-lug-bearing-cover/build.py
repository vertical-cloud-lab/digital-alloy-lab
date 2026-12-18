"""BDR&F bearing cover from the RIA-JMTC Advanced Manufacturing Center of Excellence: a lugged flange with a stepped,
machined spigot and a large through bore, 3D printed in metal and machined. Reconstruction for issue 575 from the
DVIDS photo of the part held in a soldier's hands (S2), scaled from the thumb on its near edge. The catalog row calls
it a three-lug cover; the photo shows three lugs plus a fourth under the thumb, and the three visible bolt holes sit
about 90 deg apart in plan, so four lugs are drawn (see the method).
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
    Source("S1", "RIA-JMTC Advanced Manufacturing Center of Excellence celebrates five years of success with BDR&F "
                 "program", "US Army (army.mil), RIA-JMTC", "2024-05-15",
           "https://www.army.mil/article/276347/ria_jmtc_advanced_manufacturing_center_of_excellence_celebrates_five_years_of_success_with_bdrf_program",
           "US-gov public domain", "names bearing covers and battery tray mounting brackets among BDR&F parts; "
                                   "parts printed and made in hours or days, typically shipped within a week"),
    Source("S2", "RIA-JMTC Advanced Manufacturing Center of Excellence celebrates five years of success as it "
                 "transforms Army sustainment with BDR&F (image series; DVIDS image 8406695)", "RIA-JMTC (via DVIDS)",
           "2024-02-27", "https://www.dvidshub.net/image/8406695", "US-gov public domain",
           "photo of the part held in two hands (1000 x 667 px thumbnail), looking down about 29 deg onto the spigot "
           "side: as-printed flange and lugs, machined stepped spigot and bore, '#3' in marker; every dimension is "
           "read from it, scaled from the thumb on its near edge"),
    Source("S3", "Additive manufacturing advances support Army ground vehicle readiness, extend fight",
           "US Army DEVCOM Ground Vehicle Systems Center (army.mil)", "2025-03-06", "https://www.army.mil/article/283566",
           "US-gov public domain", "BDR&F temporary-use approvals; some BDR&F parts outperformed the originals in "
                                   "tests (no geometry)"),
    Source("S4", "RIA-JMTC Advanced Manufacturing Center of Excellence celebrates five years of success as it "
                 "transforms Army sustainment with BDR&F (image series; DVIDS image 8406629)", "RIA-JMTC (via DVIDS)",
           "2024-02-27", "https://www.dvidshub.net/image/8406629", "US-gov public domain",
           "another BDR&F part still on a powder-bed build plate beside witness rods: the AM CoE prints these parts "
           "by powder bed fusion (process context only)"),
]
# Scale. S2's thumb rests on the flange's near edge: its nail is about 60 px wide and the thumb about 83 px (an adult
# thumbnail about 15.5 mm, a thumb about 21 mm), about 0.255 mm/px there; the spigot's center is farther from the
# camera, about 0.27 mm/px. Diameters are horizontal image widths (true at any tilt); heights are vertical image
# extents at the spigot's left and right silhouettes over cos 29 deg (the lug holes read as ellipses 0.46-0.50 as tall
# as wide). The bolt circle comes from the left and right holes' horizontal spread with the lug angles below.
d = {
    "scale": Dim(0.27, "S2: thumbnail about 60 px wide (15.5 mm, est.) and thumb about 83 px (21 mm, est.) at the "
                       "near edge, about 0.255 mm/px, a little more at the spigot's center", "+-20 %", unit="mm/px",
                 note="sets every length below"),
    "bore": Dim(90.0, "S2: the bore at the top of the spigot is 332 px across", "+-20 %"),
    "ring_od": Dim(99.0, "S2: the top ring is 368 px across", "+-20 %"),
    "step2_od": Dim(115.0, "S2: the second machined step is 425 px across", "+-20 %"),
    "groove_d": Dim(111.0, "S2: a dark, as-printed band between the two machined steps, drawn as a groove 2 mm deeper "
                           "than the second step (est.)", "+-20 %"),
    "step1_od": Dim(123.0, "S2: the first machined step, on the flange, is 454 px across", "+-20 %"),
    "flange_od": Dim(143.0, "S2: the flange's rim between the lugs is 529 px across", "+-20 %"),
    "bolt_circle": Dim(165.0, "S2: the left and right holes are 529 px apart horizontally at about 148 and -28 deg in "
                              "plan, a 612 px circle", "+-22 %"),
    "lug_end_r": Dim(13.0, "S2: the lugs' round ends are about twice as wide as their holes", "+-25 %"),
    "lug_hole": Dim(12.5, "S2: the lug holes are 43-50 px across (clearance for a 1/2 in or M12 bolt, est.)",
                    "+-25 %"),
    "lug_fillet": Dim(10.0, "S2: the lugs blend into the rim with generous concave curves", "+-40 %"),
    "flange_t": Dim(8.0, "S2: the near edge's as-printed side face is 27 px tall at the thumb, over cos 29 deg",
                    "+-25 %"),
    "step1_h": Dim(9.0, "S2: the first step reads about 29 px tall at the silhouettes, over cos 29 deg", "+-30 %"),
    "groove_h": Dim(3.0, "S2: the dark band reads about 9 px tall", "+-40 %"),
    "step2_h": Dim(9.0, "S2: the second step reads about 30 px tall", "+-30 %"),
    "ring_h": Dim(10.0, "S2: the top ring reads about 32 px tall (the spigot stands about 31 mm above the flange)",
                  "+-30 %"),
    "chamfer": Dim(1.0, "S2: bright chamfers on the machined steps' top edges and the bore", "+-0.5 mm"),
    "lug_angle0": Dim(0.0, "S2: four lugs 90 deg apart (the visible holes sit at about -28, 55 and 148 deg in plan, "
                           "within 4 deg of a 90 deg pattern; the fourth lug is under the thumb); the pattern's "
                           "rotation is arbitrary in the model", "+-5 deg", unit="deg"),
}
v = lambda k: float(d[k].value)
t = v("flange_t")
Rb, Rbc, re_ = v("flange_od") / 2, v("bolt_circle") / 2, v("lug_end_r")
c = v("chamfer")

# flange in the XY plane, z = 0 (outer face, bolted against the housing's mating part) to z = t; the spigot rises
# from z = t (the side S2 shows, which pilots into the housing)
flange = cq.Workplane("XY").circle(Rb).extrude(t)
for k in range(4):
    a = math.radians(v("lug_angle0") + 90 * k)
    lug = (cq.Workplane("XY").center((Rb - 6 + Rbc) / 2 * math.cos(a), (Rb - 6 + Rbc) / 2 * math.sin(a))
           .transformed(rotate=(0, 0, math.degrees(a))).rect(Rbc - Rb + 6, 2 * re_).extrude(t))
    lug = lug.union(cq.Workplane("XY").center(Rbc * math.cos(a), Rbc * math.sin(a)).circle(re_).extrude(t))
    flange = flange.union(lug)
# round the concave corners where the lugs meet the rim: offset the outline out and back in by the fillet radius
outer = max(flange.faces("<Z").wires().vals(), key=lambda w_: w_.BoundingBox().xlen)
w1 = outer.offset2D(v("lug_fillet"), "arc")[0]
w2 = w1.offset2D(-v("lug_fillet"), "arc")[0]
flange = cq.Workplane("XY").add(cq.Solid.extrudeLinear(cq.Face.makeFromWires(w2), cq.Vector(0, 0, t)))

# the machined spigot, revolved from its (r, z) profile; it starts 1 mm inside the flange and 1 mm inside the bore
# so the two fuse cleanly and the bore cut sets the bore's surface
rB, r1, rg, r2, r3 = v("bore") / 2, v("step1_od") / 2, v("groove_d") / 2, v("step2_od") / 2, v("ring_od") / 2
z1 = t + v("step1_h")
zg = z1 + v("groove_h")
z2 = zg + v("step2_h")
z3 = z2 + v("ring_h")
prof = [(rB - 1, t - 1), (r1, t - 1), (r1, z1 - c), (r1 - c, z1), (rg, z1), (rg, zg), (r2, zg), (r2, z2 - c),
        (r2 - c, z2), (r3, z2), (r3, z3 - c), (r3 - c, z3), (rB - 1, z3)]
spigot = cq.Workplane("XZ").polyline(prof).close().revolve(360, (0, 0, 0), (0, 1, 0))
body = flange.union(spigot)
body = body.cut(cq.Workplane("XY").workplane(offset=-1).circle(rB).extrude(z3 + 2))
# chamfer on the bore's top edge, as a cone cut
body = body.cut(cq.Workplane("XY").add(cq.Solid.makeCone(rB, rB + c + 0.01, c + 0.01, cq.Vector(0, 0, z3 - c),
                                                         cq.Vector(0, 0, 1))))
for k in range(4):
    a = math.radians(v("lug_angle0") + 90 * k)
    body = body.cut(cq.Workplane("XY").workplane(offset=-1).center(Rbc * math.cos(a), Rbc * math.sin(a))
                    .circle(v("lug_hole") / 2).extrude(t + 2))

part = Part(
    slug="ria-jmtc-bdrf-three-lug-bearing-cover",
    name="BDR&F bearing cover (cataloged as three-lug; the photo shows four lugs), a lugged flange with a machined "
         "stepped spigot, 3D printed in metal and machined at the RIA-JMTC Advanced Manufacturing Center of Excellence",
    catalog_id="ria-jmtc-bdrf-three-lug-bearing-cover", material="17-4PH",
    process="Metal powder bed fusion (est. from S4), spigot, bore and faces machined",
    grade="C",
    grade_reason="shape read from DVIDS's photo of the part in a soldier's hands (S2) and scaled from the thumb on "
                 "its near edge (thumbnail and thumb width, +-20 %). Diameters are horizontal image widths; heights "
                 "are silhouette extents corrected for the 29 deg view, measured from the lug holes' ellipses. The "
                 "alloy is not published: 17-4PH is assumed for the mass (gray as-printed steel look).",
    sources=S, dims=d,
    plausible=["the fourth lug's exact place (hidden under the thumb; drawn on the 90 deg pattern)", "the dark band "
               "between the machined steps drawn as a 2 mm groove (it may be an unmachined band at the same "
               "diameter)", "a plain through bore (the bore's lower part and any seat for a bearing or seal are not "
               "visible)", "the flange's hidden outer face, drawn flat", "the chamfers"],
    pins_down=["a flat, as-printed flange with ear lugs, each with one bolt hole, blended into the rim by concave "
               "curves (S2)", "a machined spigot rising from the flange in steps (a wide first step, a dark band, a "
               "second step, a thin top ring) around a large through bore (S2)", "the visible bolt holes sit about 90 "
               "deg apart in plan and the flange's outline turns out into a lug under the thumb, so four lugs (S2)",
               "made and machined at Rock Island Arsenal for BDR&F (S1, S2)"],
    still_guessed=["absolute size (thumb scale, +-20 %)", "the step heights and the groove", "the alloy", "the "
                   "vehicle and the bearing it covers"],
    min_wall=(v("ring_od") - v("bore")) / 2, min_hole=v("lug_hole"), section_axis="y",
    view=(1.0, -1.2, 1.1),
    role="Bearing cover or retainer for an Army ground vehicle (vehicle not named): it bolts to a housing through its "
         "lugs and its machined, stepped spigot pilots into the housing's bore. Rock Island Arsenal's AM Center of "
         "Excellence printed and machined it as a Battle Damage Repair and Fabrication part, a temporary-use spare "
         "for a long-lead or obsolete original (S1-S3).",
    method="""
1. S2 looks down about 29 deg onto the spigot side (the lug holes read as ellipses 0.46-0.50 as tall as they are
   wide). Diameters are taken as horizontal image widths: bore 332 px, top ring 368, second step 425, first step
   454, flange rim 529.
2. Scale: the thumb on the near edge has a nail about 60 px wide and is about 83 px across (15.5 and 21 mm for an
   adult, est.), about 0.255 mm/px; the spigot's center is a little farther away, so 0.27 mm/px is used there.
3. Lugs: undoing the 29 deg view, the three visible holes sit at about -28, 55 and 148 deg in plan, within 4 deg of
   a 90 deg pattern and nowhere near a 120 deg one; at the near left, under the thumb, the flange's outline turns out
   into a lug just like the visible ones. So four lugs are drawn, although the catalog row says three. The holes'
   horizontal spread gives a 165 mm bolt circle.
4. Heights from the spigot's left and right silhouettes over cos 29 deg: first step 9 mm, dark band 3 mm, second
   step 9 mm, top ring 10 mm, on an 8 mm flange; 39 mm overall.
""",
    section_suggestion="a radial strip through one lug, 47 x 57 x 11 mm (x -23.5 to 23.5, y 36 to 97, z up to 11 mm: "
                       "bore edge, foot of the spigot, flange, lug and bolt hole), full size, flat on T3",
    print_note="""
At about 191 x 191 x 39 mm the cover fits FT-1 whole only at about 0.28x (the T3 plate's 11 mm build height
limits it). The useful full-size piece is a radial strip through one lug, 47 x 57 x 11 mm, flat on the T3 plate:
the bore's edge, the 8 mm flange with the foot of the machined spigot (3 of its 31 mm), and the lug with its
12.5 mm bolt hole and concave fillets.
The real part is machined after printing, so a test print should carry machining stock on the spigot and bore.
""",
)
if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(body.val()), HERE, tol=0.05, angtol=0.2)
