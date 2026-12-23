"""SpaceX Raptor 3 engine with integrated (printed) cooling and secondary flow circuits. Coarse envelope reconstruction
for issue 430 (grade D): main chamber and regenerative nozzle sized from 2,750 kN sea-level thrust at an assumed
chamber pressure, plus an injector dome, a manifold ring and two turbopump envelopes. No Raptor dimension is used.
Run with the CadQuery env: python build.py
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

def rev(pts):
    """closed (r, z) polygon revolved about z"""
    return cq.Workplane("XZ").polyline(pts).close().revolve(360, (0, 0, 0), (0, 1, 0))


def tca(rc, lc, lv, rt, re_, ln, tl, g, tj, n=40):
    """thrust chamber from the injector face (z = 0) downward: cylinder rc x lc, cosine convergent lv to throat rt,
    power-law bell ln to exit re_. Liner tl, coolant annulus g (0 for none), jacket tj. Returns (solid, inner contour)."""
    def r_of(z):
        if z <= lc:
            return rc
        if z <= lc + lv:
            s = (z - lc) / lv
            return rc - (rc - rt) * (0.5 - 0.5 * math.cos(math.pi * s))
        s = (z - lc - lv) / ln
        return rt + (re_ - rt) * (1 - (1 - s) ** 1.7)
    zs = [i * lc / 6 for i in range(6)] + [lc + i * (lv + ln) / n for i in range(n + 1)]
    inner = [(r_of(z), -z) for z in zs]
    t = tl + g + tj
    outer = [(r + t, z) for (r, z) in inner]
    body = rev(inner + outer[::-1])
    if g > 0:
        gi = [(r + tl, z) for (r, z) in inner[1:-1]]
        go = [(r + tl + g, z) for (r, z) in inner[1:-1]]
        body = body.cut(rev(gi + go[::-1]))
    return body, inner


S = [
    Source("S1", "SpaceX Optimizes Raptor 3 Engine With the Help of DfAM and 3D Printing", "3Dnatives", "2024-08-12",
           "https://www.3dnatives.com/en/spacex-optimizes-raptor-3-dfam-3d-printing-120820244/", "copyrighted, cited only",
           "integrated cooling and secondary flow circuits; no bolted connections or heat shields"),
    Source("S2", "SpaceX secures Velo3D licensing and service agreement in $8 million deal", "Metal AM magazine", "2025",
           "https://www.metal-am.com/spacex-secures-velo3d-licensing-and-service-agreement-in-8-million-deal/",
           "copyrighted, cited only", "Velo3D Sapphire machines for Raptor 3 parts"),
    Source("S3", "SpaceX Raptor", "Wikipedia", "2026", "https://en.wikipedia.org/wiki/SpaceX_Raptor", "CC BY-SA 4.0 (text; no image used)",
           "Raptor 3: 280 tf, 1,525 kg (SpaceX card, August 2024)"),
]
F, pc, cf = 2.746e6, 35.0e6, 1.6
at = F / (cf * pc)
rt = math.sqrt(at / math.pi) * 1000
d = {
    "thrust": Dim(2746.0, "S3: 280 tf sea level (stated)", "+-10 % (sources disagree, 250-280 tf)", unit="kN"),
    "pc": Dim(35.0, "est.: about 350 bar, widely reported for Raptor but not in the sources read", "+-15 %", unit="MPa"),
    "cf": Dim(cf, "est.: sea-level thrust coefficient", "+-5 %", unit="-"),
    "throat_dia": Dim(round(2 * rt), "derived: At = F / (Cf x Pc)", "+-15 %"),
    "chamber_dia": Dim(round(2 * rt * 1.5), "est.: contraction ratio about 2.3", "+-15 %"),
    "chamber_len": Dim(320.0, "est.", "+-100 mm"),
    "conv_len": Dim(140.0, "est.", "+-50 mm"),
    "exit_dia": Dim(1300.0, "est.: sea-level nozzle exit of about 1.3 m", "+-15 %"),
    "nozzle_len": Dim(1400.0, "est.", "+-300 mm"),
    "liner": Dim(1.5, "est.", "+-0.5 mm"),
    "gap": Dim(3.0, "est.: coolant passage (continuous annulus)", "+-1 mm"),
    "jacket": Dim(6.0, "est.", "+-2 mm"),
    "pump_dia": Dim(380.0, "est.: oxygen and methane turbopump envelopes", "+-100 mm"),
    "pump_h": Dim(700.0, "est.", "+-200 mm"),
}
rc, lc, lv = d["chamber_dia"].value / 2, d["chamber_len"].value, d["conv_len"].value
re_, ln = d["exit_dia"].value / 2, d["nozzle_len"].value
tl, g, tj = d["liner"].value, d["gap"].value, d["jacket"].value
body, inner = tca(rc, lc, lv, rt, re_, ln, tl, g, tj, n=30)
t = tl + g + tj
dome = cq.Workplane("XY").add(cq.Solid.makeSphere(rc + t + 40, cq.Vector(0, 0, 0), angleDegrees1=0, angleDegrees2=90))
dome = dome.cut(cq.Workplane("XY").add(cq.Solid.makeSphere(rc + t + 25, cq.Vector(0, 0, 0), angleDegrees1=0, angleDegrees2=90)))
ring = (cq.Workplane("XY").circle(rc + t + 140).circle(rc + t).extrude(90).translate((0, 0, -120)))
ring = ring.cut(cq.Workplane("XY").circle(rc + t + 130).circle(rc + t + 10).extrude(70).translate((0, 0, -110)))
shape = body.union(dome).union(ring)
pr, ph = d["pump_dia"].value / 2, d["pump_h"].value
for sx in (-1, 1):
    x = sx * (rc + t + 140 + pr - 30)
    pump = cq.Workplane("XY").circle(pr).extrude(ph).translate((x, 0, -ph * 0.55))
    duct = cq.Workplane("YZ").circle(70).extrude(abs(x)).translate((min(x, 0.0), 0, 60))
    shape = shape.union(pump).union(duct)

part = Part(
    slug="spacex-raptor-3-integrated-am-hardware",
    name="SpaceX Raptor 3 engine envelope (integrated cooling and secondary flow circuits; LPBF parts on Velo3D machines)",
    catalog_id="spacex-raptor-3-integrated-am-hardware",
    material="IN718",
    process="LPBF (reported; parts not named)",
    grade="D",
    grade_reason="no Raptor dimension is in the sources read and SpaceX does not say which parts are printed; the chamber "
                 "is sized from the published thrust at an assumed chamber pressure, and the rest is a coarse envelope.",
    sources=S,
    dims=d,
    plausible=["everything except the thrust: chamber pressure, contour, nozzle exit, manifold ring, pump envelopes",
               "which parts are printed (not published)", "IN718: SpaceX uses its own alloys"],
    pins_down=["thrust class 280 tf and engine mass 1,525 kg (S3)", "integrated cooling and secondary flow circuits (S1)",
               "LPBF on Velo3D machines for Raptor 3 parts (S2)"],
    still_guessed=["all geometry", "the printed part list"],
    min_wall=tl, min_hole=None,
    section_axis="y", view=(1.0, -1.0, 0.45),
    role="Raptor 3 is the full-flow staged-combustion LOX/methane engine of Starship and Super Heavy. SpaceX says it "
         "integrates the cooling and secondary flow circuits into the engine's components, removing external lines, "
         "bolted joints and heat shields (S1); trade press reports that Raptor 3 parts are printed on Velo3D LPBF machines "
         "under a license deal (S2). It produces about 280 tf at 1,525 kg (S3).",
    method="""
1. Thrust 2,746 kN (280 tf, S3). With an assumed 35 MPa and Cf 1.6 the throat is about 250 mm.
2. A 375 mm chamber (320 mm cylindrical, 140 mm convergent) and a regenerative nozzle to a 1.3 m exit (est.);
   1.5 mm liner, 3 mm coolant annulus, 6 mm jacket.
3. Injector dome, a box-section manifold ring around the chamber and two 380 x 700 mm turbopump envelopes with
   hot-gas ducts (plausible), as a coarse picture of the integrated engine.
""",
    section_suggestion="a full-size 11 mm segment of the chamber wall at the throat on the T3 plate",
    print_note="""
The engine is over 1.3 m across (est.); only a scale model (about 0.03x) or a full-size wall segment fits FT-1.
""",
)

if __name__ == "__main__":
    finish(part, shape, HERE, tol=0.5, angtol=0.3)
