"""Oil scraper (racleur d'huile) of a propeller shaft-line bearing of a French Navy frigate, LPBF aluminum by AddUp on a
FormUp 350, reverse engineered from a scan and a 1990 manual drawing of the cast-and-machined original (2022-2023).
Grade C: AddUp's French case-study PDF (S2) states the size (127 x 110 mm) and the mass (224 g) and prints the original
drawing and a photo of the part. The drawing is scaled from the 127 mm flange (and checked against its own 10 mm
callout and its R 298.4 and R 3 notes); the depth into the page is not drawn and is solved from the 224 g mass.
Issue 574. Run with the CadQuery env: python build.py"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish, volume_mm3  # noqa: E402

S = [
    Source("S1", "French Navy oil scraper case study", "AddUp", "2023", "https://addupsolutions.com/applications/french-navy-scraper",
           "copyrighted, cited only", "aluminum LPBF scraper for propeller shaft-line bearings, replacing an out-of-stock cast-and-machined part; +-0.4 mm; first test because it carries no critical stress (page refused this run's network; read through S2)"),
    Source("S2", "Racleur - Marine, case study (PDF, French)", "AddUp", "2022-06", "https://addupsolutions.com/wp-content/uploads/2023/10/Oil-Scraper-Case-Study_French.pdf",
           "copyrighted, cited only", "states 'Dimensions : 127 x 110 mm' and 'Poids : 224 g' (aluminum); prints the original drawing (side view with a 10 mm callout, R = 298.4, R 3 and 'surepaisseur de fonderie 5 mm') and a photo of the printed part with its build plate; FormUp 350; 1990 drawing; tolerance +-0.4 mm"),
]
# Drawing scale: the top flange spans 840 px for the stated 127 mm (6.6 px/mm); the drawing's '10' callout spans 65 px
# (9.8 mm) and the body spans 725 px (110 mm, the second stated number), so the three agree to 2 %.
d = {
    "flange_w": Dim(127.0, "S2 stated 'Dimensions: 127 x 110 mm'; flange width in the drawing (840 px = scale reference)", "+-1 mm"),
    "body_w": Dim(110.0, "S2 stated 110 mm; drawing: width between the outer walls (725 px at 6.6 px/mm)", "+-2 mm"),
    "flange_t": Dim(4.0, "S2 drawing, scaled (26 px)", "+-1 mm"),
    "height": Dim(62.0, "S2 drawing, scaled: flange top to foot bottom (408 px); the 5 mm casting allowance below is not printed", "+-3 mm"),
    "wall": Dim(2.5, "S2 drawing, scaled (15 px): thin end walls", "+-1 mm"),
    "web_t": Dim(3.0, "S2 drawing, scaled: central web (two dashed lines 20 px apart)", "+-1 mm"),
    "web_bottom": Dim(46.0, "S2 drawing, scaled (303 px): web runs from the flange down to the crown of the pad", "+-3 mm"),
    "arc_R": Dim(298.4, "S2 drawing: 'R=298,4' on the pad's convex surface (the splash disc it follows)", "stated"),
    "arc_half": Dim(45.0, "S2 drawing, scaled: half-width of the curved pad (about 585 px)", "+-3 mm"),
    "pad_bottom": Dim(60.0, "S2 drawing, scaled (373 to 430 px below the pad crown plus the crown depth)", "+-3 mm"),
    "foot_ext": Dim(5.0, "S2 drawing, scaled: the pad's feet reach beyond the arc", "+-2 mm"),
    "depth": Dim(38.4, "solved from S2's stated 224 g in AlSi10Mg (the drawing is one side view; the depth into the page is not shown)", "+-40 %"),
    "fillet": Dim(3.0, "S2 drawing: R 3 notes (not modeled as fillets)", "stated"),
    "tol": Dim(0.4, "S2 text: tolerance +-0.4 mm", "stated"),
}
v = lambda k: float(d[k].value)
D, fw, ft, bw, H = v("depth"), v("flange_w"), v("flange_t"), v("body_w"), v("height")
R, half = v("arc_R"), v("arc_half")
z_c = -v("web_bottom")
z_e = z_c - (R - math.sqrt(R * R - half * half))
z_b = -v("pad_bottom")
flange = cq.Workplane("XY").box(fw, D, ft, centered=(True, True, False)).translate((0, 0, -ft))
# the web runs 2 mm into the pad so the two fuse into one solid (the pad crown only touches the web along a line)
web = cq.Workplane("XY").box(v("web_t"), D, -z_c - ft + 4, centered=(True, True, False)).translate((0, 0, z_c - 2))
pad = (cq.Workplane("XZ").moveTo(-half - v("foot_ext"), z_b).lineTo(half + v("foot_ext"), z_b)
       .lineTo(half + v("foot_ext"), z_e).lineTo(half, z_e).threePointArc((0, z_c), (-half, z_e))
       .lineTo(-half - v("foot_ext"), z_e).close().extrude(D / 2, both=True))
body = flange.union(web).union(pad)
for s in (-1, 1):
    body = body.union(cq.Workplane("XY").box(v("wall"), D, H - ft + 1, centered=(True, True, False))
                      .translate((s * (bw / 2 - v("wall") / 2), 0, -H)))
SHAPE = cq.Workplane("XY").add(body.val())
VOL = volume_mm3(SHAPE)

part = Part(
    slug="french-navy-frigate-shaft-bearing-oil-scraper", sources=S, dims=d,
    name="Oil scraper for propeller shaft-line bearings of a French Navy frigate, LPBF aluminum (AddUp FormUp 350)",
    catalog_id="french-navy-frigate-shaft-bearing-oil-scraper",
    material="AlSi10Mg",
    process="LPBF (AddUp FormUp 350), aluminum; reverse engineered from a scan and a 1990 manual drawing; printed at AddUp Salon-de-Provence",
    grade="C",
    grade_reason="S2 states the part's size (127 x 110 mm) and mass (224 g); the profile is scaled from the original drawing in S2 "
                 "using the 127 mm flange as the scale (cross-checked by the drawing's own 10 mm callout and R 298.4); the depth "
                 "into the page is not drawn and is solved from the mass; end-wall and web details are read from a small figure.",
    plausible=["the depth (38 mm, from the mass)", "which walls and ribs exist outside the one side view",
               "AlSi10Mg as the alloy (S2 says aluminum)", "the R 3 fillets are not modeled"],
    pins_down=["an oil scraper for the shaft-line bearings of a frigate, replacing a cast-and-machined original that was out of stock (S1, S2)",
               "LPBF on an AddUp FormUp 350 in aluminum, one piece, +-0.4 mm, 127 x 110 mm and 224 g (S2)",
               "side-view profile of the original: a flat top flange 127 mm wide, a central web, thin end walls 110 mm apart and a pad "
               "whose convex face has R = 298.4 mm (S2 drawing)"],
    still_guessed=["the depth into the page (about 38 mm from the mass, +-40 %)", "how the photo's V-shaped lower body relates to the "
                   "drawing's pad", "alloy grade", "wall and web thickness to +-1 mm"],
    min_wall=2.5, min_hole=None,
    section_axis="y", section_at=0.0, view=(1.0, -1.0, 0.7),
    role="Keeps the shaft-line bearing continuously lubricated by scraping oil off the splash disc (disque de barbotage) and guiding it to the bearing; it rubs on the disc and the bearing housing (S1, S2).",
    method="AddUp's French case-study PDF (S2) gives 'Dimensions : 127 x 110 mm' and 'Poids : 224 g', a photo of the printed part (shown with "
           "its build plate) and a hand drawing of the 1990 original in side view. In the drawing the flange spans 840 px for 127 mm "
           "(6.6 px/mm); its '10' callout measures 9.8 mm and the body width 110 mm, so the three agree. Scaled from it: a 4 mm flange, "
           "2.5 mm end walls 110 mm apart, a 3 mm central web, and a pad whose convex top has R = 298.4 mm over a 90 mm chord, with feet "
           "and a flat bottom 60 mm below the flange top (a further 5 mm casting allowance is not printed). The depth into the page is "
           "not drawn; the model extrudes the profile to the depth that gives 224 g in AlSi10Mg (38 mm). The photo shows a thin "
           "web carrying a ridge-shaped lower body with a rounded end, which is only partly reconciled with the drawing.",
    section_suggestion="a full-size 11 mm tall slice (127 mm cut to 108 mm) of the flange, web and pad fits T3; the whole part fits T3 only at about 0.29x",
    print_note="127 x 38 x 62 mm: the shortest side is 38 mm, over T3's 11 mm height, so the whole part fits only at about 0.29x on T3. "
               "A full-size piece is better: an 11 mm thick slab cut across the depth (108 x 62 x 11 mm), which tests the 4 mm flange, "
               "the 3 mm web, 2.5 mm end walls and the R 298.4 convex face at full size.",
    notes="Earlier versions of this folder drew a generic curved-blade scraper at grade D because the English page showed no size. The French PDF states the size and mass.",
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.05, angtol=0.2)
