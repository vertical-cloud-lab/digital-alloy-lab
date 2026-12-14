"""COMAC C919 central wing spar flange (spar cap, "chord"): 3.07 m, 196 kg titanium, laser solid forming by NPU and
BLT (printed January 2012). Reconstruction for issue 430, grade C: the cross-section and the stepped base are read
from NPU's own 2013 paper on laser-solid-forming scan paths for the C919 center-wing upper and lower chords (S4,
Fig. 2 one layer's scan path, Fig. 6 the printed chord), scaled from the 430 mm overall width stated there; the
length is S1's 3.07 m.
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
           "length 3.07 m, mass 196 kg, titanium alloy, printed 22 January 2012, COMAC tests 2012, verification aircraft "
           "2013; its photo shows the part standing upright in BLT's showroom beside a person"),
    Source("S2", "Going large on 3D printed aerospace parts", "3D Printing Industry", "2013-01-24",
           "https://3dprintingindustry.com/news/going-large-on-3d-printed-aerospace-parts-4791/", "copyrighted, cited only",
           "about 3 m titanium central wing spar from NPU's in-house laser additive manufacturing systems"),
    Source("S3", "Printed Airplane Parts", "AVweb", "2013", "https://avweb.com/news/printed-airplane-parts/",
           "copyrighted, cited only", "reports 5 m (conflicts with S1 and S2; not used)"),
    Source("S4", "Scanning path optimization of laser solid forming based on style (in Chinese), Laser & Optoelectronics "
           "Progress 50(3): 031405, doi:10.3788/LOP50.031405",
           "Northwestern Polytechnical University, State Key Laboratory of Solidification Processing", "2013-02-27",
           "http://www.researching.cn/ArticlePdf/m00002/2013/50/3/031405.pdf", "copyrighted, cited only",
           "the C919 center-wing upper and lower chords: Fig. 1 part model (a long plate with ribs, curved along its "
           "height), Fig. 2 one layer's scan path (the cross-section drawn here), Fig. 6 the printed chord standing "
           "upright (stepped wider base); text: built upright on NPU's LSF-V machine (1500 x 1500 x 3000 mm, Rofin "
           "8000 CO2 laser, Fagor 8070 CNC), 1 mm layers (~3000), part size 430 x 250 x 2900 mm, blank ~100 kg"),
    Source("S5", "BLT: from making aircraft parts to 3D printing (in Chinese; from China Industry & Commerce Times)",
           "Sina Finance", "2022-09-21", "https://finance.sina.cn/2022-09-21/detail-imqqsmrn9872452.d.html",
           "copyrighted, cited only",
           "a cross-shaped central wing flange about 3 m tall stands in BLT's showroom (the section is a cross)"),
]
PX = 430.0 / 1832.0  # mm per pixel in S4 Fig. 2 (1913 px image): the 1832 px plate is the stated 430 mm width
d = {
    "length": Dim(3070.0, "S1 (stated, 3.07 m)", "+-5 mm (rounded to 10 mm in S1)",
                  note="S4's sibling chord is 2900 mm; S2 rounds to 3 m"),
    "mass": Dim(196.0, "S1 (stated)", "+-0.5 kg", unit="kg"),
    "width": Dim(430.0, "S4 text (stated part size 430 x 250 x 2900 mm); the plate in S4 Fig. 2 (1832 px)", "+-10 mm",
                 note="sets the figure scale, 0.235 mm/px, uniform in both directions"),
    "plate_t": Dim(round(45 * PX, 1), "S4 Fig. 2, 45 px (outer scan contour)", "+-25 %",
                   note="the horizontal plate of the section: skin or fitting flange (est. role)"),
    "leg_w": Dim(round(80 * PX, 1), "S4 Fig. 2, 80 px across each leg", "+-25 %"),
    "r_junction": Dim(round((1128 - 970) * PX, 1), "S4 Fig. 2, right junction 158 px right of the plate center", "+-5 mm"),
    "l_junction": Dim(round((775.5 - 970) * PX, 1), "S4 Fig. 2, left junction 195 px left of the plate center", "+-5 mm"),
    "r_down": Dim(round((1285 - 587) * PX, 1), "S4 Fig. 2, right perpendicular leg 698 px below the plate center",
                  "+-10 %", note="the long leg (spar web attachment, est. role)"),
    "r_up": Dim(round((587 - 19) * PX, 1), "S4 Fig. 2, right inclined leg 568 px above the plate center", "+-10 %"),
    "l_down": Dim(round((861 - 587) * PX, 1), "S4 Fig. 2, left perpendicular leg 274 px below the plate center", "+-10 %"),
    "l_up": Dim(round((587 - 327) * PX, 1), "S4 Fig. 2, left inclined leg 260 px above the plate center", "+-10 %"),
    "lean": Dim(0.21, "S4 Fig. 2, both inclined legs lean 0.21 px sideways per px up (about 12 deg)", "+-0.02",
                unit="mm/mm"),
    "w_mid": Dim(380.0, "S4 Fig. 6, the silhouette narrows from 408 to 361 px at the lower step, scaled to the 430 mm "
                 "base", "+-30 mm"),
    "w_top": Dim(242.0, "S4 Fig. 6, 230 px above the upper step, scaled to the 430 mm base", "+-30 mm"),
    "z_step1": Dim(round(0.076 * 3070), "S4 Fig. 6, lower step 220 of 2890 px up from the base (0.076 L)", "+-50 mm"),
    "z_step2": Dim(round(0.33 * 3070), "S4 Fig. 6, upper step 950 of 2890 px up from the base (0.33 L)", "+-80 mm"),
}
L = d["length"].value
pt, lw, k = d["plate_t"].value, d["leg_w"].value, d["lean"].value
xr, xl = d["r_junction"].value, d["l_junction"].value
w0, w1, w2 = d["width"].value, d["w_mid"].value, d["w_top"].value
z1, z2 = d["z_step1"].value, d["z_step2"].value

# plate: stepped width along the length (45 deg chamfers at the steps), extruded through its thickness (Y)
half = [(w0 / 2, 0), (w0 / 2, z1), (w1 / 2, z1 + (w0 - w1) / 2), (w1 / 2, z2), (w2 / 2, z2 + (w1 - w2) / 2),
        (w2 / 2, L)]
pts = [(-x, z) for x, z in reversed(half)] + half
plate = cq.Workplane("XZ").polyline(pts).close().extrude(pt / 2, both=True)


def straight_leg(xc, v_end):
    """Perpendicular leg from the plate center line (y = 0) to y = v_end, full length."""
    return cq.Workplane("XY").center(xc, v_end / 2).rect(lw, abs(v_end)).extrude(L)


def inclined_leg(xc, v_end):
    """Leg leaning k mm sideways per mm up (S4 Fig. 2), from y = 0 to y = v_end, constant horizontal width."""
    return (cq.Workplane("XY").polyline([(xc - lw / 2, 0), (xc + lw / 2, 0), (xc + lw / 2 + k * v_end, v_end),
                                         (xc - lw / 2 + k * v_end, v_end)]).close().extrude(L))


body = plate
for leg in (straight_leg(xr, -d["r_down"].value), inclined_leg(xr, d["r_up"].value),
            straight_leg(xl, -d["l_down"].value), inclined_leg(xl, d["l_up"].value)):
    body = body.union(leg)

vol_mm3 = body.val().Volume()
mass_kg = vol_mm3 * DENSITY["Ti-6Al-4V"] / 1e6
d["model_mass"] = Dim(round(mass_kg, 1), "model volume x 4.43 g/cm3 (Ti-6Al-4V)", "+-35 % (leg thickness)", unit="kg",
                      note=f"{100 * (mass_kg / 196.0 - 1):+.0f} % vs S1's 196 kg; S4's 2.9 m sibling blank is ~100 kg")

part = Part(
    slug="comac-c919-ti-central-wing-spar-flange",
    name="COMAC C919 central wing spar flange (3.07 m titanium spar cap, laser additive manufacturing, NPU/BLT, 2012)",
    catalog_id="comac-c919-ti-central-wing-spar-flange",
    material="Ti-6Al-4V",
    process="DED-powder (laser solid forming)",
    grade="C",
    grade_reason="the cross-section (a plate crossed by four legs at two junctions) is measured from one layer's scan "
                 "path in NPU's own paper on the C919 center-wing chords (S4 Fig. 2) and scaled from the 430 mm overall "
                 "width stated there; the stepped base is scaled from S4's photo of the printed chord (Fig. 6); the "
                 "length (3,070 mm) and mass (196 kg) are stated in S1. Leg and plate thicknesses are read from the "
                 "figure (+-25 %), and the model's mass (145 kg) misses S1's 196 kg by about a quarter, so S1's part may carry "
                 "thicker legs than the S4 chord drawn here (S4's 2.9 m blank was ~100 kg).",
    sources=S,
    dims=d,
    plausible=["constant section above and below the steps: S4 says the chord's curvature changes along its height "
               "(a spatially bent plate) and the legs' lengths vary; the model is straight",
               "the end cuts (S4 Fig. 1 shows a V-shaped top end; drawn square)",
               "Ti-6Al-4V: S1 and S4 say titanium alloy only (NPU's LSF work of the period is TC4)"],
    pins_down=["the section topology: a 430 mm plate crossed at two junctions by a perpendicular leg on one face and "
               "a leg leaning about 12 deg on the other (S4 Fig. 2; S5 calls it cross-shaped)",
               "relative leg lengths and positions (S4 Fig. 2, +-10 %)",
               "a stepped base: the plate widens near the bottom end in two steps (S4 Fig. 6)",
               "build orientation: upright along the length, chosen by NPU for least distortion and thermal stress "
               "(S4), on a dedicated LSF machine with a 3,000 mm build height"],
    still_guessed=["leg and plate thicknesses (the figure's scan contours, +-25 %) and so the mass",
               "whether S1's 3.07 m, 196 kg part has the same section as S4's 2.9 m chord (it is from the same "
               "program, team and year; S4's text says 250 mm across the legs where its Fig. 2 layer spans 297 mm at "
               "the 430 mm scale)", "the curvature along the length and the end shapes",
               "machining stock: the drawn section is the as-deposited blank"],
    min_wall=d["plate_t"].value, min_hole=None,
    section_axis="x", view=(1.0, -0.55, 0.45),
    role="A flange (cap, or chord) of a spar in the C919's center wing box, the structure that carries wing bending "
         "through the fuselage; its cross-shaped section joins a plate to the spar web and adjoining structure. It was "
         "printed in titanium by Northwestern Polytechnical University's laser solid forming team and BLT, the company "
         "spun out for the job, because no domestic forging of that size was available; it passed COMAC's tests in "
         "2012 and flew on the first design-verification aircraft in 2013 (S1).",
    method="""
1. Length 3,070 mm and mass 196 kg are stated in S1 (S2 rounds the length to 3 m; S3's 5 m is treated as an error).
2. S4, NPU's 2013 paper on scan paths for the C919 center-wing upper and lower chords, gives the part size
   (430 x 250 x 2900 mm, blank about 100 kg) and shows one layer's scan path (Fig. 2): a plate crossed at two
   junctions, each with a perpendicular leg on one face and a leg leaning about 12 deg on the other. The figure
   (1913 px) was measured by pixel: the plate is 1832 px long, so 430 mm sets 0.235 mm/px, used in both directions.
   That gives a 10.6 mm plate, 18.8 mm legs, a 164 mm and a 64 mm perpendicular leg, and 133 mm and 61 mm inclined
   legs. At that scale the layer spans 297 mm across the legs where S4's text says 250 mm; the 430 mm width was
   kept as the more reliable number.
3. S4 Fig. 6 (the printed chord standing upright) shows the plate widening in two steps near the base: the
   silhouette is 230 px wide above a step at 0.33 of the length, 361 px between the steps and 408 px below one at
   0.076 of the length. Scaled to the 430 mm base: 242, 380 and 430 mm, with 45 deg transitions.
4. Mass check: the model weighs about 145 kg in Ti-6Al-4V (4.43 g/cm3), 26 % under S1's 196 kg; cut to S4's
   2.9 m it would weigh about 137 kg, 37 % over S4's 100 kg blank. The thicknesses read from the figure are the weak link; S1's part may be a
   heavier sibling chord. The model keeps the figure's proportions rather than forcing the mass.
""",
    section_suggestion="a 0.25x slice of the cross section (108 x 74 mm footprint at 0.25x, 11 mm thick) on the T3 plate, "
                       "or a full-size 40 x 11 mm piece of one leg-to-plate junction",
    print_note="""
At 3.07 m the part is about 28x longer than the T3 plate, so only a scale model or a slice fits. A 0.25x slice of
the cross section (about 108 x 74 mm, 11 mm tall) lies flat on the T3 plate and shows the plate and its four legs;
the inclined legs build at 12 deg from vertical when the chord stands upright as NPU built it. The real part is
laser-DED titanium with 1 mm layers, so an AlSi10Mg print is a shape check only.
""",
)

if __name__ == "__main__":
    print(f"model mass {mass_kg:.1f} kg in Ti-6Al-4V (S1 states 196 kg)")
    # laid along X for the renders (NPU built it upright along this axis): length on X, plate width on Z
    finish(part, cq.Workplane("XY").add(body.rotate((0, 0, 0), (0, 1, 0), 90).val()), HERE, tol=0.5, angtol=0.3)
