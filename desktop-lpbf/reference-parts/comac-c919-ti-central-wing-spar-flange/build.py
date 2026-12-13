"""COMAC C919 central wing spar flange (spar cap): 3.07 m, 196 kg titanium, laser additive manufacturing by NPU and
BLT (printed January 2012). Envelope reconstruction for issue 430 (grade D): only the length and mass are public.
Run with the CadQuery env: python build.py
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import DENSITY, Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "3D printing a 3.07 m C919 central wing spar flange (in Chinese)", "Huanqiu (Global Times Chinese edition)",
           "2019-01-21", "https://m.huanqiu.com/article/9CaKrnKhf7P", "copyrighted, cited only",
           "length 3.07 m, mass 196 kg, titanium alloy, printed 22 January 2012, COMAC tests 2012, verification aircraft 2013"),
    Source("S2", "Going large on 3D printed aerospace parts", "3D Printing Industry", "2013-01-24",
           "https://3dprintingindustry.com/news/going-large-on-3d-printed-aerospace-parts-4791/", "copyrighted, cited only",
           "about 3 m titanium central wing spar from NPU's in-house laser additive manufacturing systems"),
    Source("S3", "Printed Airplane Parts", "AVweb", "2013", "https://avweb.com/news/printed-airplane-parts/",
           "copyrighted, cited only", "reports 5 m (conflicts with S1 and S2; not used)"),
]
rho = DENSITY["Ti-6Al-4V"]  # g/cm3
d = {
    "length": Dim(3070.0, "S1 (stated, 3.07 m)", "+-5 mm (rounded to 10 mm in S1)"),
    "mass": Dim(196.0, "S1 (stated)", "+-0.5 kg", unit="kg"),
    "area": Dim(196.0e6 / rho / 3070.0, "derived: S1 mass / (Ti-6Al-4V density 4.43 g/cm3 x S1 length)", "+-5 % (alloy assumed)",
                unit="mm2", note="mean cross-section of the near-net part"),
    "flange_w": Dim(180.0, "est.: a center-wing spar cap flange width, chosen with the web to match the derived area", "+-40 mm"),
    "flange_t": Dim(40.0, "est.: near-net (pre-machining) flange thickness", "+-10 mm"),
    "web_t": Dim(48.0, "est.: near-net vertical leg (web attachment) thickness", "+-12 mm"),
}
A = d["area"].value
fw, ft, wt = d["flange_w"].value, d["flange_t"].value, d["web_t"].value
web_h = (A - fw * ft) / wt  # vertical leg height that closes the area
d["web_h"] = Dim(round(web_h, 1), "derived: (area - flange_w x flange_t) / web_t", "+-30 %")
L = d["length"].value
prof = (cq.Workplane("YZ")
        .moveTo(-fw / 2, 0).lineTo(fw / 2, 0).lineTo(fw / 2, ft).lineTo(wt / 2, ft)
        .lineTo(wt / 2, ft + web_h).lineTo(-wt / 2, ft + web_h).lineTo(-wt / 2, ft).lineTo(-fw / 2, ft).close())
body = prof.extrude(L)

part = Part(
    slug="comac-c919-ti-central-wing-spar-flange",
    name="COMAC C919 central wing spar flange (3.07 m titanium spar cap, laser additive manufacturing, NPU/BLT, 2012)",
    catalog_id="comac-c919-ti-central-wing-spar-flange",
    material="Ti-6Al-4V",
    process="DED-powder (laser solid forming, est.)",
    grade="D",
    grade_reason="only the length (3.07 m) and mass (196 kg) are public (S1); the T cross-section is an estimate whose "
                 "area is set by the mass, so the envelope and mass are right but the section shape is not evidence-based.",
    sources=S,
    dims=d,
    plausible=["the T-shaped cross-section (a flange plus a vertical leg for the spar web), constant along the length",
               "Ti-6Al-4V: S1 says titanium alloy only",
               "a straight part: real spar caps taper and kink with the wing box"],
    pins_down=["overall length 3,070 mm and the mean cross-section area (about 14,400 mm2) from the stated mass"],
    still_guessed=["section shape and proportions", "taper, joggles, end fittings and fastener lands",
                   "how much machining stock the as-printed part carries"],
    min_wall=ft, min_hole=None,
    section_axis="x", view=(1.0, -0.35, 0.45),
    role="A flange (cap) of a spar in the C919's center wing box, the structure that carries wing bending through the "
         "fuselage. It was printed in titanium by Northwestern Polytechnical University's laser additive manufacturing "
         "team and the company it spun out (BLT) because no domestic forging of that size was available; it passed "
         "COMAC's performance tests in 2012 and was used on the first design-verification aircraft in 2013 (S1).",
    method="""
1. Length 3,070 mm and mass 196 kg are stated in S1 (S2 rounds the length to 3 m; S3's 5 m is treated as an error).
2. With Ti-6Al-4V (4.43 g/cm3) the mass gives a mean cross-section of about 14,400 mm2 over the length.
3. The section is drawn as a T: a 180 x 40 mm flange plus a 48 mm vertical leg whose height closes the area
   (about 150 mm). These proportions are estimates for a near-net spar cap, not read from any figure.
""",
    section_suggestion="a 0.25x slice of the T cross-section (45 x 47 mm, 11 mm thick) on the T3 plate",
    print_note="""
At 3.07 m the part is about 28x longer than the T3 plate, so only a scale model (0.035x, about 108 x 6 x 7 mm) or a
slice fits. A 0.25x slice of the T section (45 x 47 mm, 11 mm tall) on the T3 plate shows the section; at full
size even one cross-section (180 x 190 mm) is larger than any FT-1 bed. The real part is laser-DED titanium, so an
AlSi10Mg print is a shape check only.
""",
)

if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(body.val()), HERE, tol=0.5, angtol=0.3)
