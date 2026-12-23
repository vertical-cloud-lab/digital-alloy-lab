"""GE/CFM LEAP additive fuel nozzle tip (one LPBF piece replacing about 20 brazed and welded parts). Reconstruction for
issue 430 (grade D). Front-face diameters are scaled from CFM's photo of the whole LEAP fuel nozzle (GE Reports, 2015),
using its two 37 deg flared fuel fittings (assumed -4, 7/16-20 thread) as the scale; the internal layout and the feature
sizes follow GE's TAPS fuel-nozzle patent US 8,806,871 (laser-sintered unitary parts, stated hole and wall sizes).
Run with the CadQuery env: python build.py
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

IN = 25.4
PX = 0.358  # mm/px in the 540 x 721 px CFM photo: the fuel fittings' threads are about 31 px across, taken as -4 (7/16 in)
S = [
    Source("S1", "The transformation: the 3D walnut-sized part that changed how GE builds jet engines", "GE Aerospace",
           "2018", "https://www.ge.com/news/reports/transformation-3d-walnut-sized-part-changed-way-ge-aviation-builds-jet-engines",
           "copyrighted, cited only", "walnut-sized, small enough to hold in a palm; one piece replacing about 20 brazed "
           "and welded parts; 25 % lighter; the tip sits inside a ring section (photo caption)"),
    Source("S7", "Photo: 'A 3D-printed fuel nozzle for the LEAP' (image credit CFM International), in 'The FAA cleared the "
           "first 3D printed part to fly in GE jet engines'", "GE Reports / CFM International", "2015-04-14",
           "https://www.ge.com/news/sites/default/files/Reports/uploads/2015/04/14193347/tumblr_inline_nmtb8sXUfK1qzgziy_540.jpg",
           "copyrighted, cited only (copy in the private vendor cache, not committed)",
           "the whole LEAP fuel nozzle: tip cup with concentric front rings, stem, four-hole flange and two 37 deg flared "
           "fuel fittings; front-face diameters scaled from the fittings"),
    Source("S8", "US 8,806,871 B2, Fuel nozzle (unitary conduit, swirler, distributor, venturi and centerbody made by laser "
           "sintering; TAPS nozzles)", "General Electric (Google Patents)", "2014-08-19",
           "https://patents.google.com/patent/US8806871B2/en", "US patent (public domain drawings)",
           "internal layout (figs. 2-4, 18) and stated sizes: insulation gaps 0.015-0.025 in, CoCr heat shield "
           "0.030-0.060 in thick, centerbody with three rows of 60-80 openings of 0.020-0.030 in, heat-shield cooling "
           "holes 0.026-0.030 in (50-70 per row); a GE TAPS nozzle, not confirmed by GE as the LEAP tip"),
]
d = {
    "fitting_thread": Dim(7 / 16 * IN, "assumed -4 (7/16-20) 37 deg flared fitting; about 31 px in S7", "+-20 % (dash size)",
                          note="sets the photo scale, 0.358 mm/px; a -3 or -6 fitting would scale everything by 0.86 or 1.29"),
    "cup_od": Dim(207 * PX, "S7, outer mixer cup 207 px (major axis of the face ellipse); not modeled, see note", "+-25 %",
                  note="if the printed tip is the whole cup, the part is about 74 mm across, not walnut-sized"),
    "body_od": Dim(117 * PX, "S7, inner injector face 117 px across, inside the cup; consistent with 'walnut-sized' (S1)", "+-25 %"),
    "pilot_lip_od": Dim(55 * PX, "S7, bright inner ring 55 px", "+-25 %"),
    "pilot_tip_od": Dim(25 * PX, "S7, innermost ring 25 px", "+-30 %"),
    "pilot_orifice": Dim(12 * PX, "S7, central dark hole about 12 px", "+-40 %"),
    "body_len": Dim(30.0, "est.: hidden in S7; walnut-like proportions (S1)", "+-10 mm"),
    "stem_od": Dim(14.0, "est.: stub where the tip joins the stem (S7 shows the stem about 0.35 of the cup width)", "+-4 mm"),
    "stem_len": Dim(8.0, "est.", "+-4 mm"),
    "row_holes": Dim(64, "S8, 60-80 openings per centerbody row (one of the three rows drawn)", "+-10", unit="count"),
    "row_hole_dia": Dim(0.025 * IN, "S8, openings 0.020-0.030 in (stated)", "+-0.13 mm"),
    "ins_gap": Dim(0.020 * IN, "S8, insulation gaps 0.015-0.025 in (stated)", "+-0.13 mm"),
    "shield_t": Dim(0.045 * IN, "S8, CoCr heat shield 0.030-0.060 in (stated); used for the front wall", "+-0.4 mm"),
    "gallery_w": Dim(2.0, "est.: main fuel gallery radial width", "+-1 mm"),
    "feed_dia": Dim(2.5, "est.: pilot and main fuel feeds from the stem", "+-1 mm"),
}
v = lambda k: float(d[k].value)
R, L = v("body_od") / 2, v("body_len")
body = cq.Workplane("XY").circle(R).extrude(L)
# stem stub at the back (z < 0)
body = body.union(cq.Workplane("XY").workplane(offset=-v("stem_len")).circle(v("stem_od") / 2).extrude(v("stem_len") + 0.5))
# front face: conical annular recess (main air passage exit) between the rim and the pilot lip
rl = v("pilot_lip_od") / 2
cone = (cq.Workplane("XZ").polyline([(rl, L - 7.0), (R - 1.5, L + 0.1), (rl, L + 0.1)]).close()
        .revolve(360, (0, 0, 0), (0, 1, 0)))
body = body.cut(cone)
# pilot lip (thin tube) and pilot tip boss standing in the recess, with the central pilot orifice
body = body.cut(cq.Workplane("XY").workplane(offset=L - 6.0).circle(rl - 1.0).circle(v("pilot_tip_od") / 2).extrude(6.1))
body = body.cut(cq.Workplane("XY").workplane(offset=L - 9.0).circle(v("pilot_orifice") / 2).extrude(9.1))
# internal main fuel gallery (closed annulus) behind the front wall, wrapped by an insulation air gap (S8)
rg = R - 4.0
gal = (cq.Workplane("XY").workplane(offset=6.0).circle(rg).circle(rg - v("gallery_w")).extrude(L - 6.0 - 7.0 - v("shield_t")))
body = body.cut(gal)
gap = (cq.Workplane("XY").workplane(offset=4.0).circle(rg + 1.0 + v("ins_gap")).circle(rg + 1.0)
       .extrude(L - 4.0 - 7.0 - v("shield_t")))
body = body.cut(gap)
# fuel feeds: main feed into the gallery, pilot feed along the axis to the pilot orifice
body = body.cut(cq.Workplane("XY").workplane(offset=-v("stem_len") - 0.5).center(rg - v("gallery_w") / 2, 0)
                .circle(v("feed_dia") / 2).extrude(v("stem_len") + 0.5 + 6.5))
body = body.cut(cq.Workplane("XY").workplane(offset=-v("stem_len") - 0.5).circle(v("feed_dia") / 2)
                .extrude(v("stem_len") + 0.5 + L - 8.9))
# one row of centerbody openings through the outer wall into the insulation gap's air side (S8: 3 rows of 60-80)
n = int(v("row_holes"))
zr = 0.55 * L
for i in range(n):
    a = 360.0 * i / n
    hole = (cq.Workplane("YZ").workplane(offset=R - 2.6).center(0, zr).circle(v("row_hole_dia") / 2).extrude(3.2)
            .rotate((0, 0, 0), (0, 0, 1), a))
    body = body.cut(hole)

part = Part(
    slug="ge-leap-fuel-nozzle-tip", name="GE/CFM LEAP additive fuel nozzle tip (inner injector body, D-grade reconstruction)",
    catalog_id="ge-leap-fuel-nozzle-tip", material="cobalt-chrome (S8 names CoCr; GE9X's near-identical tip is CoCr)",
    process="LPBF",
    grade="D",
    grade_reason="front-face diameters are scaled from CFM's photo of the whole nozzle (S7) via its fuel fittings, "
                 "assumed -4 (+-25 %), and agree with 'walnut-sized' (S1) only if the printed tip is the inner injector "
                 "body inside the outer mixer cup, which is our reading of S1's caption, not a stated fact. The body "
                 "length is hidden and estimated. Internal features follow GE's TAPS patent (S8), whose hole and wall "
                 "sizes are stated, but GE does not tie the patent to the LEAP tip.",
    sources=S, dims=d,
    plausible=["the body length, the stem stub and the conical front recess", "the gallery, the feeds and the insulation "
               "gap's placement (sizes from S8, layout est.)", "one row of 64 openings standing for S8's three rows"],
    pins_down=["front-face ring diameters relative to the fuel fittings: body about 42 mm, pilot lip about 20 mm, pilot "
               "tip about 9 mm (S7, +-25 %)", "feature sizes of GE's laser-sintered TAPS nozzle: 0.5-0.76 mm openings, "
               "0.38-0.64 mm insulation gaps, 0.76-1.5 mm CoCr heat shield (S8, stated)"],
    still_guessed=["which part of the nozzle is the printed one-piece tip (inner body, about 42 mm, or the whole cup, "
                   "about 74 mm)", "the fitting dash size behind the scale", "the real pilot and main fuel circuits "
                   "and their 14 passages (S1), the swirlers and the length"],
    min_wall=v("ins_gap"), min_hole=v("row_hole_dia"), section_axis="y", view=(1, -1, 0.9),
    role="Tip of the LEAP engine's fuel nozzle (18-19 per engine): its pilot and main fuel passages and air swirlers "
         "make the fuel spray that burns in the TAPS combustor. GE prints it in one piece instead of about 20 brazed "
         "and welded parts, 25 % lighter and five times more durable (S1).",
    method="""
1. S7 (CFM's photo of the whole LEAP nozzle) shows the tip cup with concentric front rings, the stem, the flange and
   two 37 deg flared fuel fittings. Taking the fittings as -4 (7/16-20 thread, about 31 px) gives 0.358 mm/px.
2. Front-face diameters read off the face ellipses (major axes): outer mixer cup 207 px (74 mm), inner injector face
   117 px (42 mm), pilot lip 55 px (20 mm), pilot tip 25 px (9 mm), central orifice about 12 px (4 mm).
3. S1 calls the printed tip walnut-sized and its photo caption puts the tip inside a ring section, so the printed part is
   read as the 42 mm inner body; the cup is not modeled.
4. Internal layout and feature sizes follow GE's TAPS patent S8 (laser-sintered unitary distributor and centerbody):
   a closed main fuel gallery wrapped by a 0.5 mm insulation gap, a 1.1 mm front wall, and one row of 64 openings of
   0.64 mm drawn for its three rows of 60-80.
""",
    section_suggestion="the front 14 mm of the tip (pilot boss, lip, recess and the opening row) at full size on the D40 plate",
    print_note="""
At about 42 mm across and 38 mm long (with the stem stub) the tip is too tall for FT-1's 15 mm builds and slightly
wider than the D40 plate's usable 35.8 mm. A full-size slice of the front 14 mm at 0.85x fits the D40 plate; full-size
pilot features fit the D25 sleeve. The patent's 0.64 mm openings are near FT-1's resolution and the 0.5 mm insulation
gap is near its limit; a closed gap cannot be cleared of powder, so print it as an open slot or leave it out.
""",
)
if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(body.val()), HERE, tol=0.03, angtol=0.15)
