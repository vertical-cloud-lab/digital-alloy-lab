"""SLM single crowns in CoCr (remanium star CL) and Ti-6Al-4V (rematitan CL), 30 of each, built on a Concept Laser
Mlab cusing R by the Technical University of Kosice (Acta Polytechnica CTU Proceedings / CTJ, 2018, CC BY 4.0).
Reconstruction for digital-alloy-lab issue 580. The paper states the machine, the powders and the method but no
crown dimensions or tooth, so one crown of each alloy is drawn as a full-contour crown on a mean lower first molar
(grade D). Run with the CadQuery env: python build.py
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402
import dental  # noqa: E402

S = [
    Source("S1", "A comparison of the quality of dental crowns from CoCr alloy and Ti-6Al-4V alloy manufactured by "
           "SLM technology", "Technical University of Kosice (see the paper)", "2018",
           "https://ojs.cvut.cz/ojs/index.php/CTJ/article/view/4704", "CC BY 4.0 (cited only; no figure reproduced)",
           "30 crowns of CoCr (remanium star CL, Dentaurum, 10-30 um powder) and 30 of Ti-6Al-4V (rematitan CL, "
           "Dentaurum, 15-45 um powder) built on a Concept Laser Mlab cusing R with the maker's recommended settings; "
           "crowns positioned and supported in 3Shape CAMbridge; annealed after the build; scanned with a Medit "
           "Identica scanner; 95 % of the surface within +-50 um; fig. 1 shows the crowns on the plate. No crown "
           "dimensions or tooth position"),
    Source("S2", "Wheeler's Dental Anatomy, Physiology and Occlusion, 10th ed., tooth-measurement tables (mean crown sizes)",
           "Nelson SJ (Elsevier)", "2015",
           "https://shop.elsevier.com/books/wheelers-dental-anatomy-physiology-and-occlusion/nelson/978-0-323-26323-2",
           "copyrighted, cited only", "mean lower first molar crown 11.0 x 10.5 mm, 7.5 mm tall (also in _lib/dental.py)"),
]
d = {
    "md": Dim(11.0, "S2 table (mean): mandibular first molar crown, mesiodistal (the tooth is not stated in S1)",
              "+-1.5 mm"),
    "bl": Dim(10.5, "S2 table (mean): mandibular first molar crown, buccolingual", "+-1.5 mm"),
    "h": Dim(7.5, "S2 table (mean): mandibular first molar crown height", "+-1.5 mm"),
    "prep_frac": Dim(0.80, "est.: prepared tooth is about 80 % of the crown width at its base", "+-0.07", unit="ratio"),
    "prep_h": Dim(5.0, "est.: usual 4-5 mm axial height of a crown preparation", "+-1 mm"),
    "taper": Dim(6.0, "est.: usual 6 deg per-wall taper", "+-2 deg", unit="deg"),
    "gap": Dim(0.03, "est.: cement space (S1 does not state one)", "+-0.02 mm"),
    "spacing": Dim(14.0, "est.: the CoCr and Ti crowns are drawn side by side 14 mm apart; S1 built 30 of each", "n/a"),
}
v = lambda k: float(d[k].value)
md, bl = v("md"), v("bl")
one = dental.full_crown(md, bl, v("h"), md * v("prep_frac"), bl * v("prep_frac"), v("prep_h"),
                        taper_deg=v("taper"), cusps=4, cement_gap=v("gap"))
shape = one.union(one.translate((v("spacing"), 0, 0)))
sols = shape.solids().vals()
assert len(sols) == 2, len(sols)
shape = cq.Workplane("XY").add(cq.Compound.makeCompound(sols))
vol_one = sols[0].Volume()

part = Part(
    slug="tuke-mlab-cusing-r-remanium-rematitan-slm-crowns",
    name="SLM single crowns in CoCr (remanium star CL) and Ti-6Al-4V (rematitan CL) on a Concept Laser Mlab cusing R "
         "(Kosice, 2018; one of each drawn)",
    catalog_id="tuke-mlab-cusing-r-remanium-rematitan-slm-crowns", material="CoCr", process="SLM (LPBF)",
    grade="D",
    grade_reason="S1 states the machine, the two Dentaurum powders, the count (30 + 30), the design and scanning "
                 "method and the accuracy result, but no crown dimensions, tooth or wall; its fig. 1 shows crowns on "
                 "the plate without a scale. Both crowns are drawn as full-contour crowns on a mean lower first molar "
                 "(S2) with a typical preparation, so D.",
    sources=S, dims=d,
    plausible=["which tooth: a lower first molar, drawn as the example", "full-contour crowns (S1 says 'dental "
               "crowns'; copings are as likely)", "the 80 % preparation, 6 deg taper and 30 um cement space",
               "two crowns side by side (S1 built 30 of each alloy)"],
    pins_down=["Concept Laser Mlab cusing R, maker's recommended settings, annealed after the build (S1)",
               "remanium star CL (CoCr, 10-30 um) and rematitan CL (Ti-6Al-4V grade 5, 15-45 um) from Dentaurum (S1)",
               "95 % of each crown's surface within +-50 um of the design (S1)"],
    still_guessed=["the crowns' tooth, size and wall", "their orientation and supports on the plate"],
    min_wall=None, min_hole=None, section_axis="y", section_at=0.0, view=(1, -1.1, 0.9),
    role="A single crown cemented on a prepared tooth. S1 built 30 crowns in each of the two Dentaurum laser-melting "
         "alloys on one small dental LPBF machine and compared how accurately each alloy reproduces the design.",
    method=f"""
1. S1 gives the machine, the powders, the method and the accuracy (95 % of the surface within +-50 um), with no crown
   dimensions or tooth.
2. Each crown is a full-contour crown on a mean lower first molar (S2: 11.0 x 10.5 mm, 7.5 mm tall) over an 80 %
   preparation 5 mm tall with 6 deg walls and a 30 um cement space (all estimated).
3. One CoCr and one Ti-6Al-4V crown are drawn side by side 14 mm apart. Each is {vol_one:.0f} mm3, so about
   {vol_one / 1000 * 8.3:.1f} g in CoCr and {vol_one / 1000 * 4.43:.1f} g in Ti-6Al-4V.
""",
    section_suggestion="both crowns at full size (about 25 x 11 x 7.5 mm)",
    print_note="""
Each crown is about 11 x 10.5 x 7.5 mm, so both fit any FT-1 bed at full size, open side down with internal supports
as dental labs build them. A plate of them printed in one alloy and scanned against the design repeats S1's test
(95 % of the surface within +-50 um). CoCr and Ti-6Al-4V are the real alloys; 316L or 17-4PH are FT-1's stand-ins.
""",
)
if __name__ == "__main__":
    finish(part, shape, HERE, tol=0.01, angtol=0.1)
