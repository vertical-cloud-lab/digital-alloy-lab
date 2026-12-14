"""Isar Aerospace Aquila thrust chamber assembly, printed in house on AMCM M 450 and EOS M 290 machines (Spectrum reached
orbit on 5 September 2026). Envelope reconstruction for issue 430 (grade D): the nozzle exit (382 mm) is measured from
ESA's liftoff photo, scaled from Spectrum's stated 2 m diameter, and the thrust (75 kN at sea level) is Wikipedia's;
no photo shows the chamber or throat, so the TCA is drawn as a typical regeneratively cooled chamber.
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
    Source("S1", "How EOS and AMCM technology helped Isar Aerospace reach orbit on second attempt", "VoxelMatters", "2026-09-07",
           "https://www.voxelmatters.com/how-eos-and-amcm-technology-helped-isar-aerospace-reach-orbit-on-second-attempt/",
           "copyrighted, cited only", "TCA printed on AMCM M 450 and EOS M 290; propane/LOX; nine engines on stage 1; flights"),
    Source("S2", "Isar Aerospace Completes 260-Second Hot Fire Test", "European Spaceflight", "2023-10",
           "https://europeanspaceflight.com/isar-aerospace-completes-260-second-hot-fire-test/", "copyrighted, cited only",
           "260 s firing and six restarts at Esrange"),
    Source("S3", "Isar Aerospace launches Spectrum, fails early in first stage flight", "NASASpaceflight.com", "2025-03",
           "https://www.nasaspaceflight.com/2025/03/isar-first-launch/", "copyrighted, cited only", "first flight (context)"),
    Source("S4", "Spectrum liftoff close up (photo, Isar Aerospace's second Spectrum launch, Andoya, 5 September 2026)", "ESA",
           "2026-09-09", "https://www.esa.int/ESA_Multimedia/Images/2026/09/Spectrum_liftoff_close_up",
           "ESA Standard Licence (not open; cited only, private copy in the lab's vendor cache)",
           "the first stage's aft end from below during liftoff: the heat-shield disk as wide as the 2 m stage (651 px at "
           "1400 px width) and the nine Aquila nozzle exits (five front exits 122.5-125 px across); caption: 28 m tall, 2 m in "
           "diameter, nine in-house Aquila engines"),
    Source("S5", "Spectrum (small-lift rocket)", "Wikipedia", "accessed 2026-12-13",
           "https://en.wikipedia.org/wiki/Spectrum_(small-lift_rocket)", "CC BY-SA 4.0 (text, facts only used)",
           "infobox: Aquila 75 kN sea-level thrust (no citation given there); 9 x Aquila on stage 1, 1 on stage 2; 2 m diameter"),
    Source("S6", "Spectrum (launch vehicle page)", "Isar Aerospace", "accessed 2026-12-13", "https://www.isaraerospace.com/spectrum",
           "copyrighted, cited only", "text: 28 m vehicle length, 2 m vehicle diameter, nine first-stage engines and one "
           "second-stage engine, in-house high-pressure turbopump-fed engines; a render of the aft end shows the nine bells (a "
           "ring of eight around one) hanging about one exit diameter below the heat shield"),
    Source("S7", "AMCM M 450 data sheet", "AMCM", "2025", "https://amcm.com/assets/documents/amcm_datasheet_m450.pdf",
           "copyrighted, cited only", "building volume 450 x 450 x 360 mm (400 mm without heating)"),
]
F, pc, cf = 75000.0, 7.0e6, 1.6
at = F / (cf * pc)
rt = math.sqrt(at / math.pi) * 1000
EXIT = 382.0  # S4: 124.5 px mean exit width / 651 px stage width x 2000 mm
eps = (EXIT / (2 * rt)) ** 2
LN = round(0.8 * (math.sqrt(eps) - 1) * rt / math.tan(math.radians(15)), 0)  # 80 % bell
d = {
    "thrust": Dim(75.0, "S5: Wikipedia infobox, sea level (no citation given there)", "+-10 %", unit="kN"),
    "pc": Dim(7.0, "est.: chamber pressure of a gas-generator engine of this class", "+-30 %", unit="MPa"),
    "cf": Dim(cf, "est.: sea-level thrust coefficient", "+-5 %", unit="-"),
    "throat_dia": Dim(round(2 * rt, 1), "derived: At = F / (Cf x Pc)", "+-20 %"),
    "chamber_dia": Dim(round(2 * rt * 1.73, 1), "est.: contraction ratio 3", "+-20 %"),
    "chamber_len": Dim(220.0, "est.: L* about 0.9 m for LOX/propane", "+-60 mm"),
    "conv_len": Dim(80.0, "est.", "+-20 mm"),
    "exit_dia": Dim(EXIT, "S4 + S6: ESA's liftoff photo, the five front exits (122.5-125 px) against the 651 px heat shield "
                    "as wide as the stated 2 m stage; area ratio then about %.0f" % eps, "+-8 %"),
    "nozzle_len": Dim(LN, "derived: 80 %% bell for area ratio %.0f (est.); S6's render shows about one exit diameter of bell "
                      "below the heat shield" % eps, "+-80 mm"),
    "liner": Dim(1.2, "est.: hot wall", "+-0.4 mm"),
    "gap": Dim(2.0, "est.: coolant passage (continuous annulus)", "+-0.8 mm"),
    "jacket": Dim(2.5, "est.: outer wall", "+-1 mm"),
    "head_od": Dim(200.0, "est.: injector head", "+-40 mm"),
    "head_h": Dim(70.0, "est.: injector head with LOX dome and propane manifold", "+-20 mm"),
}
rc, lc, lv = d["chamber_dia"].value / 2, d["chamber_len"].value, d["conv_len"].value
re_, ln = d["exit_dia"].value / 2, d["nozzle_len"].value
tl, g, tj = d["liner"].value, d["gap"].value, d["jacket"].value
ho, hh = d["head_od"].value / 2, d["head_h"].value
body, inner = tca(rc, lc, lv, rt, re_, ln, tl, g, tj, n=36)
t = tl + g + tj
head = rev([(0, 0), (ho, 0), (ho, 18), (rc + t + 6, 18), (rc + t + 6, hh * 0.5), (0, hh * 0.5)])
dome = cq.Workplane("XY").add(cq.Solid.makeSphere(rc + t + 6, cq.Vector(0, 0, hh * 0.5), angleDegrees1=0, angleDegrees2=90))
head = head.union(dome).union(cq.Workplane("XY").circle(24).extrude(rc + t + 40).translate((0, 0, hh * 0.5)))
head = head.cut(cq.Workplane("XY").circle(18).extrude(rc + t + 60).translate((0, 0, hh * 0.5 - 5)))
head = head.cut(cq.Workplane("XY").add(cq.Solid.makeSphere(rc + t - 2, cq.Vector(0, 0, hh * 0.5), angleDegrees1=0, angleDegrees2=90)))
# propane inlet: a boss on the coolant manifold near the nozzle exit (regenerative counterflow), drawn as a ring with a port
zx = -(lc + lv + ln)
ring = rev([(re_ + t, zx + 5), (re_ + t + 22, zx + 5), (re_ + t + 22, zx + 40), (re_ + t, zx + 40)])
port = cq.Workplane("XY").circle(14).extrude(45).translate((re_ + t + 11, 0, zx + 40))  # axial inlet (est.)
shape = head.union(body).union(ring).union(port)
shape = shape.cut(cq.Workplane("XY").circle(9).extrude(60).translate((re_ + t + 11, 0, zx + 25)))
bolts = [((ho - 10) * math.cos(math.radians(a)), (ho - 10) * math.sin(math.radians(a))) for a in range(0, 360, 30)]
shape = shape.cut(cq.Workplane("XY").pushPoints(bolts).circle(5).extrude(20).translate((0, 0, -1)))

part = Part(
    slug="isar-aquila-thrust-chamber-assembly",
    name="Isar Aerospace Aquila thrust chamber assembly (LPBF in house on AMCM M 450 and EOS M 290; Spectrum, orbit 2026)",
    catalog_id="isar-aquila-thrust-chamber-assembly",
    material="IN718",
    process="LPBF",
    grade="D",
    grade_reason="the nozzle exit is measured from ESA's liftoff photo scaled from the stated 2 m stage (S4, S6) and the "
                 "thrust is Wikipedia's 75 kN (S5), but no photo shows the chamber, throat or injector, so the rest is a "
                 "typical regeneratively cooled TCA sized from the thrust at an assumed 7 MPa (envelope and plausible "
                 "shape: grade D).",
    sources=S,
    dims=d,
    plausible=["chamber, throat and injector sizes (7 MPa and contraction ratio 3 assumed)",
               "the TCA drawn as one body; the AMCM M 450 builds at most 450 x 450 x 400 mm (S7), so the about 0.73 m TCA "
               "is probably printed in two or more pieces (joints not shown)",
               "coolant drawn as a continuous annulus with a propane inlet manifold at the nozzle exit",
               "IN718: the alloy is not public (a copper alloy liner is also plausible)"],
    pins_down=["the TCA is printed in house on AMCM M 450 and EOS M 290 machines (S1)", "LOX/propane; nine engines on stage 1 (S1)",
               "nozzle exit 382 mm +-8 % (S4 scaled from S6's 2 m)", "75 kN sea-level thrust (S5)"],
    still_guessed=["chamber pressure, throat and chamber", "cooling layout", "how many printed pieces make up the TCA"],
    min_wall=tl, min_hole=None,
    section_axis="y", view=(1.0, -1.0, 0.45),
    role="The thrust chamber assembly of Isar Aerospace's Aquila, the LOX/propane engine of the Spectrum launcher (nine on "
         "the first stage, one vacuum version on the second). Isar prints the TCA in house on AMCM M 450 and EOS M 290 "
         "machines, the part EOS calls the heaviest, longest-lead and most expensive to make by other means (S1). Spectrum "
         "reached orbit on its second flight on 5 September 2026 (S1).",
    method="""
1. S1 gives the machines and the part (TCA) but no size; S2 gives the test record.
2. Nozzle exit: in ESA's liftoff close-up (S4) the heat-shield disk is as wide as the stage silhouette, 651 px across
   at 1400 px image width, and the five front nozzle exits are 122.5-125 px across (mean 124.5 px). Spectrum is 2 m
   in diameter (S4 caption, S6), so the exit is 124.5 / 651 x 2000 = 382 mm (+-8 %: edge picking and the exits sitting
   nearer the camera than the disk).
3. Throat: 75 kN at sea level (S5) at an assumed 7 MPa with Cf 1.6 gives a 92 mm throat, so the area ratio is about
   17; the bell is an 80 % bell (about 430 mm long), consistent with S6's render showing about one exit diameter of bell
   below the heat shield. Chamber 160 mm across (contraction ratio 3), 220 mm cylinder and 80 mm convergent (est.).
4. Walls: 1.2 mm liner, 2 mm coolant annulus, 2.5 mm jacket; a 200 mm injector head with a LOX dome and axial inlet;
   a propane manifold ring at the nozzle exit with an axial inlet (all est.).
5. Check: the exit plus manifold is about 0.44 m across, inside the AMCM M 450's 450 x 450 mm plate (S7); the TCA is
   about 0.73 m from injector face to exit (0.89 m with the LOX inlet), over its 400 mm height, so it is probably
   printed in pieces.
""",
    section_suggestion="a full-size 11 mm segment of the chamber wall at the throat on the T3 plate",
    print_note="""
The TCA is about 0.44 m across and 0.89 m long (est.), beyond FT-1. A full-size wall segment at the throat keeps the
1.2 mm liner and 2 mm coolant passage at true size; the whole TCA at 0.06x fits the D40 plate as a shape model.
""",
)

if __name__ == "__main__":
    finish(part, shape, HERE, tol=0.1, angtol=0.25)
