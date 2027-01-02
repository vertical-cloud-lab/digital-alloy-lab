"""DMLS CoCr custom post-and-core for a mandibular premolar (EOS CobaltChrome SP2 on an EOSINT M270), from the
fracture-resistance study of Bilgin et al. 2016. Reconstruction for digital-alloy-lab issue 580 (medical
instruments, dental and other devices). The root, its post space and the drill are dimensioned in the paper's
Methods; the core height and the post's coronal width are scaled from its Fig. 1C photo against the stated 8 mm
post length.
Run with the CadQuery env: python build.py
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402
import dental  # noqa: E402

S = [
    Source("S1", "Comparison of fracture resistance between cast, CAD/CAM milling, and direct metal laser sintering "
           "metal post systems (J Prosthodont Res 60(1):23-28)", "Bilgin MS, Erdem A, Dilber E, Ersoy I", "2016",
           "https://doi.org/10.1016/j.jpor.2015.08.001", "copyrighted, cited only (free to read on J-STAGE)",
           "Methods: mandibular premolar roots cut at the CEJ 12 mm from the apex, 6.5 +- 0.3 mm buccolingual and "
           "4.7 +- 0.2 mm mesiodistal at the CEJ and 4.8 x 3.1 mm 8 mm below it; canals shaped to a no. 50 file; "
           "8 mm of filling removed, leaving 4 mm of gutta percha, with drill size 2 ('1 mm'); post-cores designed "
           "in Dental Wings DWOS from scanned canal impressions and built on an EOSINT M270 in EOS CobaltChrome SP2 "
           "(20 um layers); loaded 3.0 mm below the occlusal edge of the core at 135 deg to the root axis. Fig. 1B "
           "CAD view and Fig. 1C photo of the DMLS post-core (used for the core height and the post's taper)"),
    Source("S2", "EOS CobaltChrome SP2 material data sheet (dental crown and bridge alloy)", "EOS GmbH", "2011",
           "https://www.eos.info/en-us/metal-solutions/metal-materials", "copyrighted, cited only",
           "alloy family (Co-Cr-Mo-W, ISO 22674 type 5, CE marked as a dental alloy)"),
]
d = {
    "post_len": Dim(8.0, "S1 Methods (stated): 8 mm of the root filling removed for the post space", "+-0.5 mm"),
    "root_len": Dim(12.0, "S1 Methods (stated): roots cut at the CEJ 12 mm from the apex (not part of the model)",
                    "+-0.3 mm"),
    "apical_seal": Dim(4.0, "S1 Methods (stated): 4 mm of gutta percha left (12 - 8 mm)", "+-0.5 mm"),
    "post_tip_dia": Dim(1.0, "S1 Methods (stated): post space prepared with drill size 2, '1 mm'", "+-0.2 mm",
                        note="the reading of the drill size is uncertain; the canal was shaped to a no. 50 file first"),
    "post_coronal_dia": Dim(1.8, "S1 Fig. 1C, scaled: the post is about 1.8 times as wide below the flare as at "
                                 "its tip", "+-0.3 mm"),
    "flare_dia": Dim(3.0, "S1 Fig. 1C, scaled: the funnel where the post widens into the core (canal orifice)",
                     "+-0.6 mm"),
    "flare_depth": Dim(1.0, "S1 Fig. 1C, scaled: the funnel runs about 1/8 of the post length", "+-0.5 mm"),
    "core_bl": Dim(6.5, "S1 Methods (stated): root 6.5 mm buccolingual at the CEJ, where the core's margin sits "
                        "(no ferrule was prepared)", "+-0.3 mm"),
    "core_md": Dim(4.7, "S1 Methods (stated): root 4.7 mm mesiodistal at the CEJ", "+-0.2 mm"),
    "core_h": Dim(4.0, "S1 Fig. 1C and 1D, scaled from the stated 8 mm post: the core is about half the post's "
                       "length (consistent with S1's load point 3.0 mm below the core's occlusal edge)", "+-1.0 mm"),
    "core_taper_deg": Dim(4.0, "est.: 4 deg per side (8 deg total convergence), a usual core preparation; Fig. 1C "
                               "shows nearly upright sides", "+-2 deg", unit="deg"),
    "core_top_round": Dim(0.8, "est.: rounded occlusal line angles of the core (Fig. 1B/1C show rounded edges)",
                          "+-0.4 mm"),
}
v = lambda k: float(d[k].value)

# z = 0 at the root face (CEJ cut), core above, post below
core = dental.prep_stump(v("core_md"), v("core_bl"), v("core_h"), v("core_taper_deg"), v("core_top_round"))
r_tip, r_cor, r_fl = v("post_tip_dia") / 2, v("post_coronal_dia") / 2, v("flare_dia") / 2
L, Lf = v("post_len"), v("flare_depth")
shaft_len = L - Lf - r_tip  # the hemispherical tip makes up the rest of the 8 mm
shaft = cq.Workplane("XY").add(cq.Solid.makeCone(r_tip, r_cor, shaft_len, cq.Vector(0, 0, -(L - r_tip)),
                                                 cq.Vector(0, 0, 1)))
tip = cq.Workplane("XY").add(cq.Solid.makeSphere(r_tip * 1.001, angleDegrees1=-90, angleDegrees2=90)) \
    .translate((0, 0, -(L - r_tip)))
flare = cq.Workplane("XY").add(cq.Solid.makeCone(r_cor, r_fl, Lf + 0.05, cq.Vector(0, 0, -Lf), cq.Vector(0, 0, 1)))
body = core.union(flare).union(shaft).union(tip)
shape = cq.Workplane("XY").add(body.val())

part = Part(
    slug="eos-sp2-dmls-post-and-core",
    name="DMLS CoCr custom post-and-core for a mandibular premolar (EOS CobaltChrome SP2, EOSINT M270; in-vitro "
         "fracture study)",
    catalog_id="eos-sp2-dmls-post-and-core", material="CoCr", process="DMLS (LPBF)",
    grade="B",
    grade_reason="the post's length (8 mm) and apical width (drill size 2, '1 mm') and the core's base, which sits "
                 "on the root face cut at the CEJ (6.5 x 4.7 mm root section, no ferrule), are stated in S1's "
                 "Methods. Scaled from S1's Fig. 1C photo against the 8 mm post: the core height (about 4 mm, "
                 "+-1 mm), the post's 1.8 mm coronal width and the funnel into the core. Estimated: the core's 8 deg "
                 "convergence and edge rounding. The post is drawn round; S1's posts were copied from canal "
                 "impressions.",
    sources=S, dims=d,
    plausible=["the core drawn as an elliptical frustum on the root outline with a flat, rounded-edge top (Fig. 1B "
               "shows a crown-preparation form)", "a round, straight-tapered post with a hemispherical tip",
               "the conical funnel where the post meets the core"],
    pins_down=["a post 8 mm long in a 12 mm root, ending 4 mm short of the apex, about 1 mm wide at its tip (S1)",
               "the core's footprint: the 6.5 x 4.7 mm root face at the CEJ (S1)",
               "the build: EOSINT M270, EOS CobaltChrome SP2, 20 um layers (S1)"],
    still_guessed=["the core height (4 +- 1 mm, from the photo) and form", "the post's cross-section (the canal "
                   "impressions of oval premolar canals would give a slightly oval post)",
                   "the build orientation and supports (not stated)"],
    min_wall=v("post_tip_dia"), min_hole=None, section_axis="y", view=(1, -1.2, 0.5),
    role="A one-piece custom post-and-core that rebuilds an endodontically treated mandibular premolar so it can "
         "carry a crown: the post is cemented 8 mm into the root canal and the core above the root face replaces "
         "the lost crown structure. S1 printed it by DMLS from scanned canal impressions; it broke at 689 N, like a "
         "cast post-core (609 N) and below a milled one (959 N).",
    method="""
1. S1 cuts the premolar roots at the CEJ, 12 mm from the apex (6.5 x 4.7 mm there), removes 8 mm of root filling
   with a size 2 ('1 mm') drill, and builds the post-cores from scanned canal impressions. The post is 8 mm long
   with a 1.0 mm hemispherical tip.
2. S1 Fig. 1C (the DMLS post-core) shows a straight conical post that widens through a short funnel into a
   flat-topped core block. Against the stated 8 mm post the core is about 4 mm tall and the post about 1.8 mm wide
   below the funnel, which is about 3 mm across and 1 mm deep.
3. The core is an elliptical frustum (dental.prep_stump) on the root's 6.5 x 4.7 mm CEJ section, 4 mm tall, 8 deg
   total convergence, with rounded occlusal edges; S1 loads it 3.0 mm below that edge.
""",
    section_suggestion="the whole post-and-core at full size: about 6.5 x 4.7 x 12 mm, upright on the D25 sleeve "
                       "or D40 plate, or lying down on T3",
    print_note="""
At about 6.5 x 4.7 x 12 mm the whole post-and-core fits FT-1 at full size: upright (core down, post up, so the
1 mm post tip is built last and needs no support) on the D25 sleeve or D40 plate within 15 mm, or lying on its side
on the T3 plate (6.5 mm tall), where the post's underside needs supports. The 1.0 mm post tip is a fair test of a
slender pin (well above the 0.40 mm wall line); a tilted build as dental labs use spreads the supports along the
post. CoCr is the real alloy; 316L or 17-4PH are FT-1's stand-ins until a CoCr powder is run.
""",
)
if __name__ == "__main__":
    finish(part, shape, HERE, tol=0.01, angtol=0.1)
