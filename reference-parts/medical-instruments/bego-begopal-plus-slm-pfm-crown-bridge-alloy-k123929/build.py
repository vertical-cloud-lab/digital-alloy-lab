"""SLM CoCr (BegoPal+ powder) crown and bridge framework, from the BEGOPAL+ 510(k) K123929, which names SLM processing
and lists crowns and bridges but gives no geometry.
Reconstruction for digital-alloy-lab issue 580 (medical instruments, dental and other devices). Grade D: the filing or
case study states no dimensions, so this is a typical three-unit framework of its class on mean tooth sizes.
Run with the CadQuery env: python build.py
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402
import dental  # noqa: E402

S = [
    Source("S1", "K123929 BEGOPAL+ (palladium-containing CoCr powder for SLM; crown and bridge frameworks)",
           "US FDA, via fda.innolitics.com", "2013-03-14", "https://fda.innolitics.com/device/K123929",
           "US-gov public domain",
           "indication (crown and bridge frameworks, 21 CFR 872.3710), SLM processing and compatible systems "
           "(EOSINT M 270/M 280, SLM 125HL/250HL); no geometry"),
    Source("S2", "BEGO USA case study (German): DMLS dental restorations on EOSINT M 270", "EOS GmbH", "2017-11",
           "https://www.eos.info/01_parts-and-applications/case_studies_applications_parts/_case_studies_pdf/de_cases/cs_m_medical_begousa_de.pdf",
           "copyrighted, cited only", "a CoCr three-unit bridge framework made by LPBF as the product's typical form"),
    Source("S3", "Wheeler's Dental Anatomy, Physiology and Occlusion, 10th ed., tooth-measurement tables (mean crown sizes)",
           "Nelson SJ (Elsevier)", "2015",
           "https://shop.elsevier.com/books/wheelers-dental-anatomy-physiology-and-occlusion/nelson/978-0-323-26323-2",
           "copyrighted, cited only", "mean crown widths and heights of the abutment and pontic teeth (also in _lib/dental.py)"),
]
TEETH = dict((n, (md, bl, h)) for n, md, bl, h in (dental.MAX_TEETH))
ABUT_A, PONTIC, ABUT_B = "first premolar", "second premolar", "first molar"
d = {}
for tag, name in (("abut_a", ABUT_A), ("pontic", PONTIC), ("abut_b", ABUT_B)):
    md, bl, h = TEETH[name]
    d[tag + "_md"] = Dim(md, "S3 table (mean): " + name + " crown, mesiodistal", "+-0.5 mm")
    d[tag + "_bl"] = Dim(bl, "S3 table (mean): " + name + " crown, buccolingual", "+-0.5 mm")
    d[tag + "_h"] = Dim(h, "S3 table (mean): " + name + " crown height", "+-0.5 mm")
d.update({
    "prep_frac": Dim(0.80, "est.: prepared abutment is about 80 % of the crown width at the cervical margin after axial "
                           "reduction (not stated)", "+-0.07", unit="ratio"),
    "prep_h": Dim(5.0, "est.: usual 4-5 mm axial height of a crown preparation", "+-1 mm"),
    "taper": Dim(6.0, "est.: usual 6 deg per-wall taper of a crown preparation", "+-2 deg", unit="deg"),
    "wall": Dim(0.5, "est.: usual minimum metal thickness of an LPBF CoCr coping, 0.5 mm (the first-attempt "
                     "catalog note cites 0.5 mm copings for three-unit FDPs)", "+-0.1 mm"),
    "conn_area": Dim(7.0, "est.: usual minimum posterior connector cross-section, about 7 mm2 (catalog note)",
                     "+-1.5 mm2", unit="mm2"),
    "conn_h": Dim(3.4, "est.: connector height (occluso-gingival), taller than wide as is usual", "+-0.5 mm"),
    "pontic_reduce": Dim(1.0, "est.: the pontic substructure is the pontic crown reduced by this on each side "
                              "to leave room for ceramic", "+-0.4 mm"),
    "ridge_lap": Dim(1.0, "est.: lowest point of the pontic substructure above the cervical plane", "+-0.5 mm"),
    "embrasure": Dim(0.4, "est.: gap between neighboring crowns' outer surfaces at the contact", "+-0.3 mm"),
})
v = lambda k: float(d[k].value)
cw = v("wall")
conn_w = v("conn_area") / (3.14159265 / 4 * v("conn_h"))
d["conn_w"] = Dim(round(conn_w, 2), "derived: area / (pi/4 x height)", "+-0.4 mm")


def abut(tag):
    md, bl = v(tag + "_md") * v("prep_frac"), v(tag + "_bl") * v("prep_frac")
    return md, bl, dental.coping(md, bl, v("prep_h"), cw, taper_deg=v("taper"), top_round=1.0)


mdA, blA, cA = abut("abut_a")
mdB, blB, cB = abut("abut_b")
tooth_p_md, tooth_p_bl, tooth_p_h = v("pontic_md"), v("pontic_bl"), v("pontic_h")
gap = v("embrasure")
# centers along x: neighbors spaced by their crown widths (contacts), pontic in the middle
xA = 0.0
xP = xA + v("abut_a_md") / 2 + tooth_p_md / 2 + gap
xB = xP + tooth_p_md / 2 + v("abut_b_md") / 2 + gap
pontic = dental.pontic(tooth_p_md - 2 * v("pontic_reduce"), tooth_p_bl - 2 * v("pontic_reduce"),
                       tooth_p_h - v("ridge_lap") - 0.5, ridge_lap=v("ridge_lap")).translate((xP, 0, 0))
zc = v("prep_h") * 0.55
# connectors run from each coping's wall (inside it) to the pontic center
conA = dental.connector((xA, 0), (xP, 0), conn_w, v("conn_h"), zc)
conB = dental.connector((xP, 0), (xB, 0), conn_w, v("conn_h"), zc)
framework = cA.translate((xA, 0, 0)).union(cB.translate((xB, 0, 0))).union(pontic)
framework = framework.union(conA).union(conB)
# the connectors must not fill the abutment copings' bores: remove the prep volumes again
for (x, md, bl) in ((xA, mdA, blA), (xB, mdB, blB)):
    framework = framework.cut(dental.prep_stump(md + 0.1, bl + 0.1, v("prep_h") + 0.05, v("taper"), 1.0)
                              .translate((x, 0, 0)))
shape = framework
span = xB + (mdB + 2 * cw) / 2 - (xA - (mdA + 2 * cw) / 2)

part = Part(
    slug="bego-begopal-plus-slm-pfm-crown-bridge-alloy-k123929", name="SLM CoCr crown and bridge framework (BegoPal+ powder, 510(k) K123929), typical upper posterior three-unit bridge", catalog_id="bego-begopal-plus-slm-pfm-crown-bridge-alloy-k123929", material="CoCr", process="SLM (LPBF)",
    grade="D",
    grade_reason="K123929 (S1) names crown and bridge frameworks and SLM but contains no geometry at all. Every dimension here is a mean tooth size (S3) or a typical design value "
                 "(0.5 mm copings, about 7 mm2 connectors, 80 % preparation): none is stated for this product. "
                 "The model is a typical three-unit framework of this class, not the maker's design.",
    sources=S, dims=d,
    plausible=["the whole framework shape: two copings (elliptical, lofted) joined by two elliptical connectors "
               "to a reduced pontic substructure, in a straight row (a real bridge follows the arch curve)",
               "preparation size and taper, coping wall, connector size, pontic reduction"],
    pins_down=["a three-unit CoCr framework of mean-size upper first premolar, second premolar (pontic) and first molar teeth, about 24 mm long and 10 mm wide (typical, S3); SLM processing of a CoCr powder (S1)"],
    still_guessed=["every dimension of the real product", "the arch curvature, occlusal anatomy, margin design",
                   "the build orientation and supports"],
    min_wall=cw, min_hole=None, section_axis="y", section_at=0.0, view=(1, -1.1, 0.9),
    role="The metal framework of a porcelain-fused-to-metal crown or bridge: copings cemented on prepared teeth that carry fired porcelain. The 510(k) clears BegoPal+ powder (palladium-containing CoCr) for SLM of such frameworks.",
    method="""
1. The sources give no dimensions, so the framework is a typical three-unit bridge: abutment teeth and a pontic of
   mean size (S3), in a row with contacts 0.4 mm apart.
2. Each abutment gets a 0.5 mm thick elliptical coping over a preparation of 80 % of the crown width, 5 mm tall with 6 deg taper walls.
3. The pontic substructure is the mean pontic reduced by 1 mm per side, with its lowest point 1 mm above the cervical plane.
4. Two elliptical connectors of about 7 mm2 join the copings to the pontic at 55 % of the preparation height.
""",
    section_suggestion="the whole bridge framework at full size (about 25 mm long) on the T3 plate",
    print_note="""
The framework is about 24 mm long, 10 mm wide and 8 mm tall, so it prints whole at full size on the T3 plate
(108 x 47 mm usable). It is open on the underside of the copings: print it occlusal side down with supports in the
copings, or on its side. The 0.5 mm walls are above FT-1's 0.40 mm line. CoCr is the real alloy; 316L or 17-4PH are
FT-1's stand-ins.
""",
)
if __name__ == "__main__":
    finish(part, shape, HERE, tol=0.02, angtol=0.1)
