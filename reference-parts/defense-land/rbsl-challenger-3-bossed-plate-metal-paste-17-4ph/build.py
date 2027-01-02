"""Challenger 3 prototype production part: a plate with four bolt holes, two of them in raised bosses on one edge,
printed by Rheinmetall BAE Systems Land (RBSL) by Metal Paste Deposition in 17-4PH stainless steel on a 17-4PH support
that came off by hand after sintering (S1). Reconstruction for issue 575 from that one photo. No dimension, drawing
or scale object is published, so every size is an estimate.
Run with the CadQuery env: python build.py
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Huge opportunities but no hype (fonmag, Formnext magazine)",
           "Mesago Messe Frankfurt (Formnext); images from Rheinmetall BAE Systems Land", "2026-09-09",
           "https://formnext.mesago.com/frankfurt/en/industry-insights/fonmag/fonmag_articles_new/"
           "huge-opportunities-but-no-hype.html",
           "copyrighted, cited only (photos kept out of the repo)",
           "photo Media-07, captioned 'Another Challenger 3 prototype production part - printed using Metal Paste "
           "Deposition in 17-4PH stainless steel. Left is the metal support, right is the underside of the part "
           "after hand removal of the support.': the plate, its four holes and two bosses, and the support plate with "
           "a two-horned notch where the bosses sat; the material and the process"),
    Source("S2", "3D printing bolsters tank production amid new UK investments", "3D Printing Industry",
           "2025-01-15",
           "https://3dprintingindustry.com/news/3d-printing-bolsters-tank-production-amid-new-uk-investments-235670/",
           "copyrighted, cited only",
           "RBSL uses design for AM to print several production parts on Challenger 3, and as design authority leads "
           "the qualification of its printed parts"),
]

d = {
    "length": Dim(80.0, "est.: no dimension or scale object is published. With M10 clearance holes (11 mm, est.), "
                        "the holes are about 0.14 of the plate's length in S1", "+-35 %",
                  note="sets the scale of the rest"),
    "width": Dim(62.0, "S1, the plate about 0.78 as wide as it is long", "+-25 %"),
    "plate_t": Dim(5.0, "S1, the plate's edge about half as tall as the bosses stand", "+-40 %"),
    "boss_h": Dim(9.0, "S1, the bosses stand about 1.8 times the plate's thickness proud of it", "+-40 %"),
    "boss_w": Dim(24.0, "S1, rounded-square bosses about 0.3 of the plate's length, flush with its edges", "+-25 %"),
    "boss_r": Dim(6.0, "S1, the bosses' rounded corners", "+-40 %"),
    "hole": Dim(11.0, "est.: M10 clearance", "+-25 %"),
    "hole_in": Dim(12.0, "S1, the plain holes' centers about 0.15 of the length in from the edges", "+-30 %"),
    "corner_r": Dim(6.0, "S1, the plate's rounded corners", "+-40 %"),
}
v = lambda k: float(d[k].value)
L, W, t, bh, bw = v("length"), v("width"), v("plate_t"), v("boss_h"), v("boss_w")

body = cq.Workplane("XY").rect(L, W).extrude(t).edges("|Z").fillet(v("corner_r"))
boss_pts = [(L / 2 - bw / 2, sy * (W / 2 - bw / 2)) for sy in (-1, 1)]
plain_pts = [(-L / 2 + v("hole_in"), sy * (W / 2 - v("hole_in"))) for sy in (-1, 1)]
for x, y in boss_pts:
    boss = (cq.Workplane("XY").workplane(offset=t - 0.5).center(x, y).rect(bw, bw).extrude(bh + 0.5)
            .edges("|Z").fillet(v("boss_r")))
    body = body.union(boss)
for x, y in boss_pts + plain_pts:
    body = body.cut(cq.Workplane("XY").workplane(offset=-1).center(x, y).circle(v("hole") / 2).extrude(t + bh + 2))

part = Part(
    slug="rbsl-challenger-3-bossed-plate-metal-paste-17-4ph",
    name="Challenger 3 prototype production part (plate with four holes, two in raised bosses), printed by RBSL by "
         "Metal Paste Deposition in 17-4PH on a printed metal support (2026)",
    catalog_id="rbsl-challenger-3-bossed-plate-metal-paste-17-4ph", material="17-4PH",
    process="Metal Paste Deposition on a 17-4PH support with a ceramic release layer, sintered, support removed by "
            "hand",
    grade="D",
    grade_reason="the layout is read from one oblique photo of the part and its removed support (S1), with no "
                 "dimension, drawing or scale object; the 80 mm length comes from an assumed M10 clearance hole "
                 "(+-35 %) and every other length is a ratio of it.",
    sources=S, dims=d,
    plausible=["the overall size", "M10 clearance holes", "a flat plate: the X and the rings seen on its underside "
               "are read as the paths of the top layers of the support's release interface, not as shape",
               "bosses of equal height with straight sides"],
    pins_down=["a rounded-corner plate with four through holes, two of them in rounded-square bosses on one edge (S1)",
               "printed bosses down on a printed 17-4PH support whose notch held the bosses, the two separated by a "
               "release layer and parted by hand after sintering (S1)", "17-4PH, Metal Paste Deposition (S1)"],
    still_guessed=["every absolute size", "what the part does and where it fits on Challenger 3", "the fasteners",
                   "the face that is not shown"],
    min_wall=(v("boss_w") - v("hole")) / 2, min_hole=v("hole"), section_axis="y", view=(1.2, -1.4, 1.2),
    role="Not stated. RBSL calls it a Challenger 3 prototype production part (S1); a plate with four bolt holes, two "
         "of them on bosses that stand it off its mating face, reads as a mounting plate or bracket (est.). It is "
         "one of the several Challenger 3 production parts RBSL prints with design for AM (S2).",
    method="""
1. S1's photo (Media-07) shows the part's underside after the support came off, and the support beside it. The plate
   has rounded corners and four through holes; the two at one edge sit in rounded-square bosses flush with the
   plate's edges. The support is a plate with two holes and a two-horned notch at one edge, where the bosses sat.
2. Read from the photo: the plate about 0.78 as wide as it is long, the bosses about 0.3 of the length across and
   standing about 1.8 times the plate's thickness proud, and the holes about 0.14 of the length across.
3. With no scale object, the holes are taken as M10 clearance (11 mm), which makes the plate 80 mm long (+-35 %).
4. The X and the rings on the photographed face are read as the paths of the support's last layers, so the model's
   plate is flat.
""",
    section_suggestion="the whole plate at 0.7x on the T3 plate (56 x 43 x 10 mm), or one boss corner at full size "
                       "on the D40 plate",
    print_note="""
At about 80 x 62 x 14 mm the plate is wider than the T3 plate's 47 mm and taller than its 11 mm. Two pieces: the
whole plate at 0.7x (about 56 x 43 x 10 mm, T3) keeps the layout of bosses and holes, and a boss corner at full
size (about 25 x 25 x 14 mm, D40) tests a 6.5 mm boss wall around an 11 mm hole at its real size. The real part is
sintered 17-4PH paste; FT-1's 316L is the matching steel family.
""",
)
if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(body.val()), HERE, tol=0.05, angtol=0.2)
