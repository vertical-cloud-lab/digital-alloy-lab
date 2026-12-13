"""EWIRA aileron hinge fitting, strut-based EBM Ti-6Al-4V (Aciturri with the MTC, Clean Sky 2 EWIRA regional-aircraft
wing demonstrator). Reconstruction for issue 430 from the MTC photo of the printed fittings, scaled from an assumed
1/4 in foot-pad hole. Every number is a Dim with its source. Run with the CadQuery env: python build.py
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Design for additive manufacturing with case studies on aircrafts and propulsion systems (O. Poyraz, "
           "M. C. Kushan)", "Scientific Research and Education in the Air Force (AFASES)", "2019",
           "https://doi.org/10.19062/2247-3173.2019.21.23", "copyrighted, cited only",
           "the catalog row (EBM Ti-6Al-4V hinge fitting, topology-optimized, milled-and-drilled baseline); its "
           "Table 2 shows the original and the AM fitting without dimensions (read through the lab network for the "
           "catalog; not used for geometry here)"),
    Source("S2", "EWIRA: External Wing for Regional Aircraft demonstrator", "Manufacturing Technology Centre (MTC)",
           "c. 2022", "https://www.the-mtc.org/insights/ewira-external-wing-regional-aircraft-demonstrator",
           "copyrighted, cited only",
           "the photo of four printed fittings (topology: four foot pads, A-frame legs, two top pads, a central hub "
           "with a bore); EBM Ti-6Al-4V, topology optimization, strut-based design, 15 % weight reduction, design "
           "allowables test program, surface finishing for fatigue, flight-test demonstration planned"),
    Source("S3", "EWIRA project page", "MTC / National Centre for Additive Manufacturing", "c. 2022",
           "https://web.archive.org/web/20240226095400/https://ncam.the-mtc.org/resources/publicly-funded-collaborative-projects/ewira/", "copyrighted, cited only",
           "project facts (April 2016 to March 2022, Clean Sky 2, Aciturri, MTC, Caetano Aeronautic, Airbus D&S topic "
           "manager); 15 % weight and 90 % waste reduction for the redesigned hinge fitting (search summary)"),
]
PX = 0.635  # mm/px in S2's 900 px photo (front fitting), from the assumed 1/4 in foot-pad hole (about 10 px)
PH = f"S2 photo (front fitting), scaled at {PX} mm/px from the assumed 1/4 in foot-pad hole"
d = {
    "pad_hole": Dim(6.35, "est.: 1/4 in fastener; about 10 px in S2", "+-40 %", note="sets the photo scale"),
    "foot_span_x": Dim(160 * PX, PH + "; 160 px between foot centers along the hinge line", "+-40 %"),
    "foot_span_y": Dim(115 * PX, PH + "; 115 px across (foreshortened, est.)", "+-45 %"),
    "height": Dim(110 * PX, PH + "; 110 px from feet to top pads", "+-40 %"),
    "foot_pad_dia": Dim(38 * PX, PH, "+-40 %"),
    "foot_pad_t": Dim(4.0, "est.: machined foot pads", "+-1.5"),
    "hub_od": Dim(46 * PX, PH + "; the round boss on the hinge axis", "+-40 %"),
    "hub_len": Dim(85 * PX, PH, "+-40 %"),
    "hub_bore": Dim(12.0, "est.: hinge pin / bushing bore; S2 shows a small central hole", "+-50 %"),
    "strut_dia": Dim(11 * PX, PH + "; struts about 11 px", "+-40 %"),
    "top_pad": Dim(30 * PX, PH + "; diamond top pads about 30 px", "+-40 %"),
}
v = lambda k: float(d[k].value)


def strut(p, q, r):
    p = cq.Vector(*p)
    q = cq.Vector(*q)
    return cq.Solid.makeCylinder(r, (q - p).Length, p, q - p)


ax_, ay_, H = v("foot_span_x") / 2, v("foot_span_y") / 2, v("height")
rs, hz = v("strut_dia") / 2, 0.55 * H  # hub axis height (S2: the hub sits a little above mid-height)
feet = [(sx * ax_, sy * ay_, 0.0) for sx in (-1, 1) for sy in (-1, 1)]
tops = [(sx * 0.62 * ax_, 0.0, H) for sx in (-1, 1)]
hl = v("hub_len") / 2
hub_ends = [(-hl, 0.0, hz), (hl, 0.0, hz)]
sol = []
# hub (hinge lug) along x with its bore
sol.append(cq.Solid.makeCylinder(v("hub_od") / 2, 2 * hl, cq.Vector(-hl, 0, hz), cq.Vector(1, 0, 0)))
# foot pads: discs lying flat at the four corners
fp, ft = v("foot_pad_dia") / 2, v("foot_pad_t")
for f in feet:
    sol.append(cq.Solid.makeCylinder(fp, ft, cq.Vector(f[0], f[1], 0), cq.Vector(0, 0, 1)))
# top pads: flat diamonds
tp = v("top_pad")
for t in tops:
    dia = (cq.Workplane("XY", origin=(t[0], t[1], H - ft)).polyline([(-tp / 2, 0), (0, tp / 2.6), (tp / 2, 0), (0, -tp / 2.6)])
           .close().extrude(ft))
    sol.append(dia.val())
# struts: A-frame legs from each foot to its top pad and to its hub end; top pads to hub ends; a tie between the
# top pads; diagonal braces from the feet to the middle of the hub
for f in feet:
    sx = 1 if f[0] > 0 else -1
    t = tops[0] if sx < 0 else tops[1]
    he = hub_ends[0] if sx < 0 else hub_ends[1]
    # legs land on the inboard edge of each foot pad, clear of its bolt hole (as in S2's photo)
    r0 = (f[0] * (1 - 0.55 * fp / ax_), f[1] * (1 - 0.55 * fp / ay_), ft / 2)
    sol.append(strut(r0, (t[0], t[1], H - ft / 2), rs))
    sol.append(strut(r0, he, rs))
    sol.append(strut(r0, (0.0, f[1] * 0.25, hz - v("hub_od") * 0.3), rs * 0.85))
for t, he in zip(tops, hub_ends):
    sol.append(strut((t[0], 0, H - ft / 2), he, rs))
    sol.append(strut((t[0], 0, H - ft / 2), (0, 0, hz + v("hub_od") * 0.3), rs * 0.85))
sol.append(strut((tops[0][0], 0, H - ft / 2), (tops[1][0], 0, H - ft / 2), rs * 0.85))
body = cq.Workplane("XY").add(sol[0])
for s_ in sol[1:]:
    body = body.union(cq.Workplane("XY").add(s_))
# hinge bore and pad holes
body = body.cut(cq.Workplane("XY").add(cq.Solid.makeCylinder(v("hub_bore") / 2, 2 * hl + 4, cq.Vector(-hl - 2, 0, hz),
                                                              cq.Vector(1, 0, 0))))
for f in feet:
    body = body.cut(cq.Workplane("XY").add(cq.Solid.makeCylinder(v("pad_hole") / 2, ft + 2, cq.Vector(f[0], f[1], -1),
                                                                  cq.Vector(0, 0, 1))))
for t in tops:
    body = body.cut(cq.Workplane("XY").add(cq.Solid.makeCylinder(v("pad_hole") / 2, ft + 2, cq.Vector(t[0], 0, H - ft - 1),
                                                                  cq.Vector(0, 0, 1))))
# trim anything below the foot pads' seat plane (strut ends)
body = body.cut(cq.Workplane("XY").box(1000, 1000, 50).translate((0, 0, -25)))

part = Part(
    slug="aciturri-ewira-aileron-hinge-fitting",
    name="EWIRA aileron hinge fitting, strut-based EBM Ti-6Al-4V (Aciturri / MTC, Clean Sky 2)",
    catalog_id="aciturri-ewira-aileron-hinge-fitting",
    material="Ti-6Al-4V",
    process="EBM",
    grade="C",
    grade_reason="topology from the MTC photo of four printed fittings (S2): four foot pads, A-frame strut legs, two "
                 "top pads and a central hub with a bore; the scale rests on assuming the foot-pad holes are 1/4 in "
                 "(about 10 px), so sizes are +-40 %.",
    sources=S,
    dims=d,
    plausible=["the exact strut layout (the photo shows about 16 struts and curved webs, drawn here as 17 straight "
               "struts)", "the hinge bore (12 mm) and which features carry the hinge pin",
               "the y spacing of the feet (foreshortened in the photo)"],
    pins_down=["EBM Ti-6Al-4V, topology-optimized strut design, 15 % lighter than the conventional fitting (S2)",
               "the topology: a four-footed strut node with two top pads and a central hub (S2 photo)"],
    still_guessed=["absolute scale (+-40 %)", "what bolts to the feet and what pins through the hub",
                   "strut diameters"],
    min_wall=v("foot_pad_t"), min_hole=v("pad_hole"),
    section_axis="y", section_at=0.0, view=(1.0, -1.3, 0.7),
    role="A fitting that attaches the aileron of the EWIRA wing demonstrator (Clean Sky 2 regional aircraft, Airbus "
         "Defence and Space as topic manager) to the wing structure and carries its hinge. Aciturri and the MTC "
         "redesigned the conventional machined fitting by topology optimization into a strut-based EBM Ti-6Al-4V part, "
         "15 % lighter with about 90 % less waste, backed by a design-allowables coupon program and surface finishing "
         "for fatigue, for demonstration in flight testing (S2, S3).",
    method="""
1. Topology from S2's photo (four fittings, two machined and polished, one as-built): four round foot pads with a
   hole each, A-frame strut legs, two diamond top pads with holes, a central hub on the long axis.
2. Scale: the only small known-type feature is the foot-pad hole, about 10 px across; assuming 1/4 in (6.35 mm)
   gives 0.635 mm/px, so the fitting is about 125 x 95 x 70 mm over the foot pads (+-40 %).
3. Struts are drawn straight, 7 mm across; the hub is a 29 mm boss with an estimated 12 mm bore.
""",
    section_suggestion="one foot pad with the roots of its two legs, full size (about 30 x 25 x 11 mm), on the T3 plate",
    print_note="""
At about 125 x 95 x 70 mm the fitting is too tall for FT-1. Print the whole node at the scale the wrapper reports
(foot pads down; the struts lean less than 45 deg from vertical, so most build without supports), or a full-size
11 mm slice through the feet and legs to test 7 mm struts. The real part is EBM Ti-6Al-4V; an AlSi10Mg print is a
shape check only.
""",
)

if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(body.val()), HERE, tol=0.03, angtol=0.2)
