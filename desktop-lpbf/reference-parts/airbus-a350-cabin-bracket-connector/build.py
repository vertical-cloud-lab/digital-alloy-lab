"""Airbus A350 XWB titanium cabin bracket connector (Concept Laser LaserCUSING, Ti-6Al-4V ELI, on A350 XWB flight-test
aircraft, 2014). Reconstruction for issue 430: grade D, an envelope with the right topology (no geometry is
published). Every number is a Dim with its source. Run with the CadQuery env: python build.py
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Review: the impact of metal additive manufacturing on the aerospace industry", "Metals 9:1286",
           "2019", "https://doi.org/10.3390/met9121286", "CC BY 4.0 (text only used)",
           "the row: Ti-6Al-4V, 30 % lighter, waste down from about 95 % to 5 %, installed 2014"),
    Source("S2", "A world first: additively manufactured titanium components now onboard the Airbus A350 XWB",
           "ETMM (Concept Laser announcement)", "2014-10-24",
           "https://www.etmm-online.com/a-world-first-additively-manufactured-titanium-componentsnow-onboard-the-airbus-a350-xwb-a-486310/",
           "copyrighted, cited only",
           "a titanium 'bracket connector' replacing a milled aluminum part, >30 % lighter; one of 'thousands of flight "
           "test installation brackets' a new design needs; development time about 6 months to about 1 month; "
           "finalist, 2014 German Industry Innovation Award"),
    Source("S3", "Pioneering bionic 3D printing", "Airbus", "2016-03-03",
           "https://www.airbus.com/en/newsroom/news/2016-03-pioneering-bionic-3d-printing", "copyrighted, cited only",
           "photo captioned 'Airbus' titanium cabin bracket ... weighs 30 percent less than the traditionally milled "
           "piece' (the image itself did not download; shape not used)"),
    Source("S4", "Concept Laser material data sheet CL 41TI ELI (search summary)", "Concept Laser", "c. 2016",
           "https://www.tctmagazine.com/tct-show-exhibitors-concept-laser/", "copyrighted, cited only",
           "'bionic cabin bracket in Airbus A350 XWB built on M2 cusing', material CL 41TI ELI (Ti-6Al-4V ELI)"),
]
EST = "est.: plausible for a small cabin / flight-test-installation bracket; no published value"
d = {
    "base_len": Dim(56.0, EST, "+-50 %"),
    "base_wid": Dim(26.0, EST, "+-50 %"),
    "base_t": Dim(3.0, EST, "+-1.5"),
    "tab_h": Dim(34.0, EST, "+-50 %"),
    "tab_t": Dim(3.0, EST, "+-1.5"),
    "base_hole": Dim(4.2, "est.: M4 / #8 clearance, common for cabin brackets", "+-1"),
    "tab_hole": Dim(6.4, "est.: 1/4 in or M6 attachment", "+-1.5"),
    "strut_dia": Dim(4.0, "est.: bionic struts like those in S3's photo caption ('bionic component')", "+-1.5"),
    "mass_ratio": Dim(0.70, "S1, S2, S3 (stated): titanium part 30 % lighter than the milled aluminum original", "",
                      unit="-"),
}
v = lambda k: float(d[k].value)


def strut(p, q, r):
    p = cq.Vector(*p)
    q = cq.Vector(*q)
    return cq.Workplane("XY").add(cq.Solid.makeCylinder(r, (q - p).Length, p, q - p))


L, W, tb = v("base_len"), v("base_wid"), v("base_t")
H, tt = v("tab_h"), v("tab_t")
# base pad (x along length, y across, z up); the upright tab stands at one end of the pad
base = cq.Workplane("XY").box(L, W, tb, centered=(False, True, False)).edges("|Z").fillet(5.0)
tab = (cq.Workplane("YZ").moveTo(-W / 2, 0).lineTo(W / 2, 0).lineTo(W / 2 - 3, H - W / 2 + 3)
       .threePointArc((0, H), (-W / 2 + 3, H - W / 2 + 3)).close().extrude(tt))
tab = tab.cut(cq.Workplane("YZ").center(0, H - W / 2 + 1).circle(v("tab_hole") / 2).extrude(tt + 2).translate((-1, 0, 0)))
# bionic gussets: a pair of struts from the tab's upper edge to the pad, plus a lower strut, each side
r = v("strut_dia") / 2
st = []
for s in (-1, 1):
    st.append(strut((tt / 2, s * (W / 2 - 3.5), H - W / 2 - 2), (L * 0.55, s * (W / 2 - 3.0), tb - 0.4), r))
    st.append(strut((tt / 2, s * (W / 2 - 3.0), H * 0.42), (L * 0.42, s * (W / 2 - 2.5), tb - 0.4), r * 0.9))
body = base.union(tab)
for x in st:
    body = body.union(x)
# a thin central web (bionic membrane) with a lightening window between the struts
web = (cq.Workplane("XZ").polyline([(tt - 0.2, tb - 0.4), (tt - 0.2, H * 0.62), (L * 0.20, tb + 6), (L * 0.20, tb - 0.4)])
       .close().extrude(1.0, both=True))
body = body.union(web)
# the two base holes
for x in (L * 0.30, L * 0.85):
    body = body.cut(cq.Workplane("XY").center(x, 0).circle(v("base_hole") / 2).extrude(tb + 2).translate((0, 0, -1)))

part = Part(
    slug="airbus-a350-cabin-bracket-connector",
    name="Airbus A350 XWB titanium cabin bracket connector (Concept Laser M2 cusing, Ti-6Al-4V ELI, 2014)",
    catalog_id="airbus-a350-cabin-bracket-connector",
    material="Ti-6Al-4V",
    process="LPBF",
    grade="D",
    grade_reason="no dimension, drawing or usable photo is public: the topology (a bolted pad, an upright attachment "
                 "tab and bionic struts) and the size are plausible estimates for a small cabin / flight-test "
                 "bracket; only the material, process and the 30 % mass saving are stated (S1, S2, S4).",
    sources=S,
    dims=d,
    plausible=["the whole shape: a pad with two fastener holes, an upright tab with one attachment hole, two pairs of "
               "struts and a thin central web", "all sizes (about 56 x 26 x 34 mm)"],
    pins_down=["material Ti-6Al-4V ELI (CL 41TI ELI), LaserCUSING on an M2 cusing (S4)",
               "replaces a milled aluminum bracket and is more than 30 % lighter (S2); 'thousands' of flight-test "
               "installation brackets per new aircraft design (S2)"],
    still_guessed=["what the bracket connects in the cabin", "every dimension", "the bionic layout"],
    min_wall=1.0 * 2, min_hole=v("base_hole"),
    section_axis="y", section_at=0.0, view=(1.0, -1.1, 0.8),
    role="A small titanium bracket connector in the A350 XWB cabin, one of the many brackets that carry cabin and "
         "flight-test installations (cables, sensors, equipment) on the fuselage structure. Concept Laser and Airbus "
         "replaced a milled aluminum part with a LaserCUSING Ti-6Al-4V ELI part more than 30 % lighter, flown on A350 "
         "XWB test aircraft in 2014 (S2, S4). Not the 2017 Arconic pylon bracket (catalog row "
         "a350-xwb-pylon-bracket-arconic).",
    method="""
1. The sources give only the material and machine (S4), the replaced part (milled aluminum) and the mass saving
   (> 30 %, S2), and that the part belongs to the flight-test-installation bracket family (S2).
2. The model is a generic small bracket with that job: a 56 x 26 x 3 mm pad with two M4 clearance holes, an upright
   34 mm tab with a 6.4 mm attachment hole, and bionic struts and a thin web between them. Every size is an estimate.
3. Check against the 30 % saving: a titanium part 30 % lighter than an aluminum one has 0.70 x 2.70 / 4.43 = 43 % of
   its volume, i.e. it must be much more open than the milled original; the strut-and-web layout reflects that.
""",
    section_suggestion="the whole bracket fits the T3 plate's footprint lying on its side but is 26 mm tall; print it "
                       "at about 0.4x, or the pad with the strut feet as a full-size 11 mm slice",
    print_note="""
At about 56 x 26 x 34 mm the bracket fits the T3 plate's footprint but not its 11 mm build height. Print the whole
bracket at the scale the wrapper reports (pad down), or a full-size 11 mm slice of the pad with the strut roots. A
generic shape: use it as a stand-in for small LPBF titanium cabin brackets, not as this part's geometry.
""",
)

if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(body.val()), HERE, tol=0.02, angtol=0.2)
