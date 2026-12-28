"""Airbus A320 nacelle hinge bracket, topology-optimized for LPBF (DMLS) Ti-6Al-4V (EADS Innovation Works, AVLAM
project, 2011; EOS/EADS life-cycle study, 2014). Reconstruction for issue 430 from the figures and stated masses in
EADS Innovation Works' 2011 topology-optimization paper (S2). Every number is a Dim with its source. Run with the CadQuery env: python build.py
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Metal additive manufacturing in aerospace: a review", "Materials & Design", "2021",
           "https://doi.org/10.1016/j.matdes.2021.110008", "copyrighted, cited only",
           "the catalog row's original source (titanium replacing HC101 steel, about 10 kg per aircraft)"),
    Source("S2", "Topology optimization of an additive layer manufactured (ALM) aerospace part "
           "(EADS Innovation Works; 7th Altair CAE Technology Conference)", "Altair Engineering", "2011",
           "https://pfonline.com/cdn/cms/uploadedfiles/topology-optimization-of-an-additive-layer-manufactured-aerospace-part.pdf",
           "copyrighted, cited only",
           "the part and its job (6 bolts to the nacelle door, a hinge to the nacelle structure, 8 hinges per nacelle), "
           "HC101 steel 918 g original vs 326 g Ti-6Al-4V optimized, densities 7.7 and 4.42 g/cm3, 400,000-cycle "
           "fatigue case; topology from Fig. 1 (original), Fig. 2 (loading diagram), Fig. 6 and Fig. 8 (final design)"),
    Source("S3", "EADS, EOS pair for AM sustainability study", "Digital Engineering 24/7", "2014-02-05",
           "https://www.digitalengineering247.com/article/eads-eos-pair-for-am-sustainability-study/additive-manufacturing",
           "copyrighted, cited only",
           "DMLS titanium vs rapid-investment-cast steel A320 nacelle hinge brackets: about 10 kg per aircraft, "
           "about 40 % less lifetime energy and CO2"),
]
EST = "est.: plausible, no published value"
d = {
    "mass_opt": Dim(326, "S2 sec. 6 (stated): optimized Ti-6Al-4V design", "", unit="g"),
    "mass_orig": Dim(918, "S2 sec. 6 (stated): original HC101 steel part", "", unit="g"),
    "rho_ti": Dim(4.42, "S2 sec. 2.2 (stated)", "", unit="g/cm3"),
    "vol_target": Dim(73.8, "S2: 326 g / 4.42 g/cm3 (derived)", "+-3 %", unit="cm3",
                      note="the optimized part's volume, used to size the webs and struts"),
    "flange_len": Dim(130.0, "drawing value; the finished model is scaled by K (see K)", "+-15 %"),
    "K": Dim(1.058, "scale applied to the drawing so that a model of the ORIGINAL steel part (S2 fig. 1) weighs the "
             "stated 918 g at 7.7 g/cm3: (918 / 775)^(1/3) (see method); the flange is 137.5 mm long as built",
             "+-15 % in length", unit="-"),
    "flange_wid": Dim(44.0, "S2 fig. 1 and fig. 6: flange width about 1/3 of its length", "+-20 %"),
    "flange_t": Dim(4.0, "S2 fig. 8: thin flat bolting flange; thickness est.", "+-1.5"),
    "bolt_dia": Dim(6.35, "est.: 1/4 in fastener clearance; S2 says 6 bolts (count stated, size not)", "+-1.5"),
    "bolt_pitch_x": Dim(46.0, "S2 fig. 1 and fig. 6: three rows of two, evenly along the flange", "+-20 %"),
    "bolt_gauge_y": Dim(28.0, "S2 fig. 6: the pair spans about 2/3 of the flange width", "+-20 %"),
    "eye_od": Dim(24.0, "S2 fig. 8: eye OD about 1/5 of the flange length", "+-25 %"),
    "eye_bore": Dim(8.0, "S2 fig. 1 and fig. 8: bore about 1/3 of the eye OD (pin size not published)", "+-25 %"),
    "lug_t": Dim(8.0, "S2 fig. 8: each clevis lug about 1/3 of the eye OD thick", "+-25 %"),
    "clevis_gap": Dim(10.0, "S2 fig. 1 and fig. 8: slot for the mating bracket's single lug", "+-30 %"),
    "eye_x": Dim(-14.0, "S2 fig. 1 and fig. 8: eye overhangs the flange's hinge end", "+-6"),
    "eye_z": Dim(34.0, "S2 fig. 1: eye at about mid-height of the hinge end", "+-8"),
    "crest_z": Dim(60.0, "S2 fig. 1 and fig. 8: crest of the arch about 0.45 x flange length above the flange", "+-12"),
    "web_t": Dim(5.5, "S2 fig. 8: side webs about as thick as the lugs' outer half; sized with vol_target", "+-2"),
    "roof_t": Dim(3.5, "S2 fig. 8: the hood joining the webs over the crest; sized with vol_target", "+-1.5"),
    "strut_dia": Dim(7.5, "S2 fig. 8: struts about 1/3 of the eye OD; sized with vol_target", "+-2"),
}
v = lambda k: float(d[k].value)


def strut(p, q, r):
    p = cq.Vector(*p)
    q = cq.Vector(*q)
    return cq.Workplane("XY").add(cq.Solid.makeCylinder(r, (q - p).Length, p, q - p))


Lf, Wf, tf = v("flange_len"), v("flange_wid"), v("flange_t")
ex, ez, ro, rb = v("eye_x"), v("eye_z"), v("eye_od") / 2, v("eye_bore") / 2
lt, gap, wt, rt = v("lug_t"), v("clevis_gap"), v("web_t"), v("roof_t")
zc = v("crest_z")
yo = gap / 2 + lt  # outer face of each lug (13 mm)

# 1. bolting flange with six bolt holes
flange = (cq.Workplane("XY").box(Lf, Wf, tf, centered=(False, True, False)).edges("|Z").fillet(7.0))
px, gy = v("bolt_pitch_x"), v("bolt_gauge_y")
pts = [(Lf / 2 + i * px, s * gy / 2) for i in (-1, 0, 1) for s in (-1, 1)]

# 2. side webs: outline in XZ from the eye, over the crest, down to the flange; arch window open to the flange
x_land = 104.0  # where the descending edge meets the flange (fig. 8, about 0.8 x flange length; est.)
zb = tf - 0.5  # web feet sink 0.5 mm into the flange so the union is clean
outer = [(ex, ez + ro), (ex + 10, ez + ro + 10), (6.0, zc - 2), (20.0, zc), (36.0, zc - 8), (x_land, zb),
         (x_land - 14, zb), (x_land - 18, tf + 6)]
inner_window = [(34.0, zc - 20), (22.0, zc - 14), (12.0, zc - 20), (12.0, tf + 2),
                (4.0, zb), (-2.0, zb), (ex + 2, ez - ro + 2), (ex, ez - ro)]
web_profile = outer + inner_window
webs = None
for s in (-1, 1):
    y0 = s * (yo - wt / 2)
    w = (cq.Workplane("XZ", origin=(0, y0, 0)).polyline(web_profile).close().extrude(wt / 2, both=True))
    webs = w if webs is None else webs.union(w)

# 3. clevis lugs (two eyes) with the hinge bore
lugs = None
for s in (-1, 1):
    yc = s * (gap / 2 + lt / 2)
    lug = cq.Workplane("XZ", origin=(0, yc, 0)).center(ex, ez).circle(ro).extrude(lt / 2, both=True)
    lugs = lug if lugs is None else lugs.union(lug)

# 4. hood: a band along the upper edge over the crest, joining the two webs (eye slot left open, x > 0)
hood_pts = [(2.0, zc - 3), (20.0, zc), (36.0, zc - 8), (56.0, zc - 23),
            (56.0 - 2.5, zc - 23 - rt * 1.1), (35.0, zc - 8 - rt * 1.05), (20.0, zc - rt), (2.0, zc - 3 - rt)]
hood = cq.Workplane("XZ").polyline(hood_pts).close().extrude(yo, both=True)

# 5. struts from the webs' upper band down to the flange outside the webs (truss of fig. 8)
r_s = v("strut_dia") / 2
struts = [strut((14.0, s * (yo - 2), zc - 10), (32.0, s * (Wf / 2 - 4.5), tf - 0.5), r_s) for s in (-1, 1)]
struts += [strut((30.0, s * (yo - 2), zc - 12), (46.0, s * (Wf / 2 - 4.5), tf - 0.5), r_s) for s in (-1, 1)]
struts += [strut((50.0, s * (yo - 2), zc - 22), (88.0, s * (Wf / 2 - 5.0), tf - 0.5), r_s) for s in (-1, 1)]

body = flange.union(webs).union(lugs).union(hood)
for st in struts:
    body = body.union(st)
slot = (cq.Workplane("XZ").center(ex - 2, ez).rect(2 * ro + 8, 2 * ro + 6).extrude(gap / 2, both=True))
body = body.cut(slot)
K = v("K")
body = cq.Workplane("XY").add(body.val().scale(K))
# hinge bore and the six bolt holes at true size, after scaling (struts and webs must not cover them)
body = body.cut(cq.Workplane("XZ").center(ex * K, ez * K).circle(rb).extrude(40, both=True))
for x, y in pts:
    body = body.cut(cq.Workplane("XY").center(x * K, y * K).circle(v("bolt_dia") / 2).extrude(tf * K + 2)
                    .translate((0, 0, -1)))

# sanity check of the scale against the ORIGINAL steel part (S2 fig. 1): a wedge trough with a hook, same flange
# length; printed below, recorded in the method
orig = (cq.Workplane("XZ").polyline([(0, 0), (Lf, 0), (Lf, 8), (0, 62)]).close().extrude(Wf / 2 - 2, both=True))
orig = orig.cut(cq.Workplane("XZ").polyline([(6, 5), (Lf - 3, 5), (Lf - 3, 10), (6, 58)]).close()
                .extrude(Wf / 2 - 7, both=True).translate((0, 0, 0)))
hook = (cq.Workplane("XZ").center(ex + 6, ez + 4).circle(28).circle(16).extrude(yo, both=True)
        .intersect(cq.Workplane("XY").box(60, 40, 80).translate((ex - 4, 0, ez + 30))))
orig = orig.union(hook)

part = Part(
    slug="airbus-a320-nacelle-hinge-bracket",
    name="Airbus A320 nacelle hinge bracket, topology-optimized DMLS Ti-6Al-4V (EADS IW / AVLAM, 2011)",
    catalog_id="airbus-a320-nacelle-hinge-bracket",
    material="Ti-6Al-4V",
    process="LPBF",
    grade="C",
    grade_reason="topology and proportions from the published CAD figures of the original and the optimized "
                 "bracket (S2 figs. 1, 6, 8); no dimension is published, so the absolute size is set from the two "
                 "stated masses (918 g steel, 326 g Ti-6Al-4V) with the stated densities, about +-15 % in length.",
    sources=S,
    dims=d,
    plausible=["the exact web outline, the window, the hood and the strut layout: S2 fig. 8 shows a hood over the "
               "crest, perforated side webs and about six struts, redrawn here as straight cylinders",
               "bolt size (1/4 in) and the hinge pin bore (8 mm): not published",
               "the flange outline (S2 fig. 6 shows it with rounded corners and slightly tapered)"],
    pins_down=["the topology: a flat bolting flange with six bolts in three rows of two, a two-lug clevis eye "
               "overhanging the hinge end, and an arched hood-and-strut structure between them (S2 figs. 6, 8)",
               "the mass, hence the volume: 326 g / 4.42 g/cm3 = 73.8 cm3 (S2)",
               "the job: 6 bolts to the nacelle door, the eye to a mating bracket on the nacelle structure; 8 hinges "
               "per nacelle with slightly different geometry and loads; fatigue case of 400,000 cycles at moderately "
               "elevated temperature (S2)"],
    still_guessed=["absolute scale (+-15 %), from the masses only", "fastener and pin sizes",
                   "web, hood and strut thicknesses beyond matching the total volume"],
    min_wall=round(v("roof_t") * v("K"), 2), min_hole=v("bolt_dia"),
    section_axis="y", section_at=10.5 * 1.058,
    view=(-0.9, -1.2, 0.8),
    role="One of eight hinges on each A320 fan-cowl (nacelle) door: the bracket bolts to the door with six bolts and "
         "its clevis eye pins to a matching bracket on the nacelle's main structure, so the door can swing up for "
         "engine access. EADS Innovation Works redesigned the cast-and-milled HC101 steel original by topology "
         "optimization for laser powder-bed fusion in Ti-6Al-4V (AVLAM project), cutting it from 918 g to 326 g with "
         "the hinge-line stiffness held to the original's (S2); the 2014 EOS/EADS study put the saving at about "
         "10 kg per aircraft (S3), i.e. 16 brackets x 0.59 kg.",
    method="""
1. Topology from S2: fig. 1 (the original: a wedge-shaped trough with six bolt holes in its floor and a forked hook
   ending in the eye), fig. 2 (the eye overhangs the deep end; bolt reactions R1, R2 along the flange) and figs. 6
   and 8 (the optimized design: a flat flange, a two-lug clevis eye, a hood over the crest with perforated side webs,
   and struts down to the flange between the bolts).
2. Scale: nothing is dimensioned. The drawing is made with a 130 mm flange, with width, eye size and crest height as
   proportions read off figs. 1, 6 and 8. A simple model of the original wedge-and-hook in the same units (the
   `orig` solid in build.py, walls 5 to 6 mm) comes to 100.6 cm3, i.e. 775 g at S2's 7.7 g/cm3 against the stated
   918 g, so the whole drawing is scaled by K = (918/775)^(1/3) = 1.058: the flange is 137.5 mm long as built
   (+-15 %). Bolt holes and the hinge bore are cut after scaling, at their estimated true sizes.
3. The optimized part's volume is fixed by S2's 326 g at 4.42 g/cm3 = 73.8 cm3. The web, hood and strut
   thicknesses were set so the model comes out close to that: 75.0 cm3, i.e. 332 g at the handbook 4.43 g/cm3.
4. Six 1/4 in bolt holes (three rows of two) and an 8 mm hinge bore are estimates; the clevis slot is left open
   around the eye for the mating lug.
""",
    section_suggestion="one clevis lug with its eye and the root of the web, full size, lying on the lug face (about "
                       "35 x 30 x 9 mm) on the D40 plate; the 137 x 47 mm flange is longer than the T3 plate's 108 mm",
    print_note="""
At about 165 x 47 x 64 mm the bracket is far taller than FT-1's 11 mm (T3) and 15 mm (D40) builds. Useful prints: (a)
the whole bracket at the best scale the wrapper reports, flange down, as a shape check; (b) a full-size slice of the
clevis eye, lying on a lug face (a 25 mm eye on an 8.5 mm lug fits the D40 plate and its 15 mm builds, one lug at a time). In AlSi10Mg either is a geometry demonstrator only; the real part is Ti-6Al-4V.
""",
    notes="Overall dims follow from the stated masses; the topology follows S2's figures. Copies of S2 figs. 1, 2, 6 "
          "and 8 are in the lab's private cache, not in this repo.",
)

if __name__ == "__main__":
    vo = orig.val().Volume() / 1000 * K ** 3
    print("original-model volume cm3 (scaled):", round(vo, 1), "-> mass at 7.7 g/cm3:", round(vo * 7.7), "g (S2: 918 g)")
    print("optimized-model volume cm3:", round(body.val().Volume() / 1000, 1), "(target 73.8)")
    finish(part, cq.Workplane("XY").add(body.val()), HERE, tol=0.03, angtol=0.2)
