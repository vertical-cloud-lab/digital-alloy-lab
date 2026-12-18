"""UK Warrior IFV front towing eye, cold-spray printed in aluminum 6061 by the British Army and SPEE3D at the US
Army's Project Convergence 2022, then heat treated and machined on site. Reconstruction for issue 575 from SPEE3D's
photos (the machined part, and the as-sprayed part beside work gloves), sized to the stated 6 kg print weight.
Run with the CadQuery env: python build.py
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "SPEE3D chosen by the British Army for the US Army's Project Convergence exercise", "SPEE3D", "2022-11",
           "https://www.spee3d.com/spee3d-chosen-by-the-british-army-for-the-us-armys-project-convergence-exercise/",
           "copyrighted, cited only (photos kept out of the repo)",
           "captions 'Aluminium 6061 UK Warrior IFV Front Towing Eye. Print time: 5 hours. Print weight: 6kg/13.2lbs.' "
           "and '... newly printed from WarpSPEE3D while at Project Convergence, Fort Irwin'; photo of the machined "
           "part (base plate with a row of four counterbored holes along each long edge, a central lug with a "
           "sloped front and a machined pin bore); photo of the as-sprayed part beside a pair of work gloves; towing "
           "eye and shackle together printed in 8 hours, then heat treated and machined on site"),
    Source("S2", "Additive manufacturing technology demonstrated at US Army Project Convergence exercise",
           "Defense Advancement", "2022-11",
           "https://www.defenseadvancement.com/news/additive-manufacturing-technology-demonstrated-at-us-army-project-convergence-exercise/",
           "copyrighted, cited only", "second account of the same parts"),
]
d = {
    "base_l": Dim(280.0, "sized so the as-printed volume matches the stated 6 kg in Al 6061 (2220 cm3) with a "
                         "machining allowance of about 20 % (the as-sprayed part in S1 is visibly oversize); the gloves beside it give up to about 320 mm",
                  "+-25 %", note="sets the scale; every other length is a ratio read from S1's machined-part photo"),
    "base_w": Dim(0.62 * 280, "S1 machined photo, base width about 0.62 of its length", "+-15 %"),
    "base_t": Dim(0.09 * 280, "S1 machined photo, base plate thickness about 0.09 of its length", "+-25 %"),
    "lug_t": Dim(0.34 * 280, "S1, lug thickness (measured along the bore axis, parallel to the hole rows) about 0.34 of the base length",
                 "+-20 %"),
    "lug_h": Dim(0.50 * 280, "S1, lug top about 0.50 of the base length above the base's underside", "+-20 %"),
    "lug_len": Dim(121.0, "S1, the lug runs front to back from just behind the front hole row to the back edge (about "
                          "0.7 of the base width), sloping up from its toe", "+-20 %"),
    "bore": Dim(0.17 * 280, "S1, machined pin bore about 0.17 of the base length (about 0.5 of the lug thickness)",
                "+-20 %"),
    "bolt_d": Dim(17.0, "S1, four holes along each long edge about 0.068 of the base length (M16 clearance, est.)",
                  "+-3 mm"),
    "cbore_d": Dim(28.0, "S1, the holes are counterbored (counterbore about 1.6x the hole)", "+-5 mm"),
    "corner_r": Dim(18.0, "S1, rounded base corners (radius est.)", "+-8 mm"),
}
v = lambda k: float(d[k].value)
L, W, t = v("base_l"), v("base_w"), v("base_t")
lt, lh, ll = v("lug_t"), v("lug_h"), v("lug_len")

# x along the base length (the hole rows), y front (-) to back (+), z up
base = cq.Workplane("XY").box(L, W, t, centered=(True, True, False)).edges("|Z").fillet(v("corner_r"))
# lug side profile in the YZ plane: rises from the front edge on a slope to a rounded top carrying the bore
y1 = W / 2 - 5.0
y0 = y1 - ll
yc, zc = y1 - lh * 0.33, lh - lh * 0.33  # bore center near the back-top
r_top = lh * 0.33
prof = (cq.Workplane("YZ").moveTo(y0, t).lineTo(y1, t).lineTo(y1, zc)
        .threePointArc((yc + r_top * 0.7071, zc + r_top * 0.7071), (yc, zc + r_top))
        .lineTo(y0 + ll * 0.18, t + t * 1.4).close())
lug = prof.extrude(lt / 2, both=True)
try:
    lug = lug.edges("|Y").fillet(6.0)
except Exception:
    pass
body = base.union(lug)
body = body.cut(cq.Workplane("YZ").center(yc, zc).circle(v("bore") / 2).extrude(lt, both=True))
xs = [(-1.5 + i) * (L - 2 * 30) / 3 for i in range(4)]
holes = [(x, -W / 2 + 22) for x in xs] + [(sx * (L / 2 - 30), W / 2 - 24) for sx in (-1, 1)]
for x, y in holes:  # a row of four along the front edge, one at each back corner beside the lug
    body = body.cut(cq.Workplane("XY").center(x, y).circle(v("bolt_d") / 2).extrude(t + 2).translate((0, 0, -1)))
    body = body.cut(cq.Workplane("XY").workplane(offset=t - 6).center(x, y).circle(v("cbore_d") / 2).extrude(8))

part = Part(
    slug="spee3d-pc22-warrior-front-towing-eye",
    name="UK Warrior IFV front towing eye, cold-spray printed in Al 6061 at Project Convergence 2022",
    catalog_id="spee3d-pc22-warrior-front-towing-eye", material="Al 6061",
    process="Cold spray AM (SPEE3D WarpSPEE3D), heat treated and machined",
    grade="D",
    grade_reason="shape and proportions read from SPEE3D's photo of the machined part (S1): a base plate with "
                 "counterbored holes along its long edges and a central lug with a sloped front and a machined pin "
                 "bore. No dimension is published; the size is set so the as-printed volume matches the stated 6 kg "
                 "print weight with a 20 % allowance, and the gloves beside the as-sprayed part bound it to under about 320 mm (+-25 %).",
    sources=S, dims=d,
    plausible=["the two back-corner holes (S1's as-sprayed photo shows one at a back corner; the machined photo shows "
               "only the front row of four)", "the lug's exact side profile",
               "counterbore depth"],
    pins_down=["the topology: bolt-on base plate and a single central towing lug with a transverse pin bore (S1)",
               "aluminum 6061, 6 kg as printed in 5 hours, heat treated and machined on site (S1)"],
    still_guessed=["absolute size (scaled to the print weight)", "hole count and pitch on the far edge",
                   "the bore diameter, which must take the tow pin or shackle"],
    min_wall=t, min_hole=v("bolt_d"), section_axis="x", view=(1.2, -1.0, 0.8),
    role="Front towing eye of the British Army's Warrior infantry fighting vehicle: bolted to the hull front, it "
         "takes the tow bar or shackle used to recover a damaged, immobile vehicle. Printed with the HEMTT shackle "
         "in a combined 8 hours at Project Convergence 2022, then heat treated and machined on site (S1).",
    method="""
1. S1's machined-part photo gives the proportions as ratios of the base length: base width 0.62, plate thickness
   0.09, lug thickness 0.34, lug height 0.50, pin bore 0.17; four counterbored holes along the visible long edge.
2. The size is set so the as-printed volume (about 20 % over the machined volume) matches the stated 6 kg print
   weight in Al 6061 (2220 cm3) with about 20 % allowance: a 280 mm base. The gloves beside the as-sprayed part in
   S1 suggest up to about 320 mm.
3. The lug rises from the front edge on a slope to a rounded top carrying the bore near the back, as in S1.
""",
    section_suggestion="the lug top with the pin bore: an 11 mm slice about 95 x 60 mm across the bore, flat on the T3 plate",
    print_note="""
At about 280 x 174 x 140 mm the towing eye needs about 0.1x to fit FT-1's beds whole. Useful pieces: the lug's
top with the pin bore at full size, sliced to 11 mm builds, or a 0.3-0.35x whole eye on the D40 plate (15 mm build
height limits it). The real part is cold-sprayed Al 6061; AlSi10Mg is the LPBF stand-in.
""",
)
if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(body.val()), HERE, tol=0.05, angtol=0.2)
