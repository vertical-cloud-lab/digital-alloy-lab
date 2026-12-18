"""Hybrid LPBF + milled CoCr telescopic (secondary) crown, from TRUMPF's TruPrint 1000 hybrid dental example page.
Reconstruction for digital-alloy-lab issue 580 (medical instruments, dental and other devices). Grade D: the maker's
page shows photos only and states no dimensions, so this is a typical secondary crown over a conical primary crown on a
mean upper first premolar.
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
    Source("S1", "Telescopic crowns produced by hybrid manufacturing (example part) and 'Smart solution for dental "
           "technicians' (hybrid LPBF + milling on a pre-referenced platform)", "TRUMPF", "2020s",
           "https://www.trumpf.com/en_GB/solutions/example-parts/telescopic-crowns-produced-by-hybrid-manufacturing/",
           "copyrighted, cited only",
           "that telescopic crowns are printed in cobalt-chrome and re-milled on the fitted areas, that the TruPrint "
           "1000 (100 mm diameter x 100 mm build cylinder) suits the process, and a build time of 12 minutes per part "
           "on a TruPrint 2000; read on 2026-12-18 in the Wayback copy of 2025-09-07 (the live page blocks the "
           "runner); no dimensions"),
    Source("S2", "Wheeler's Dental Anatomy, Physiology and Occlusion, 10th ed., tooth-measurement tables (mean crown sizes)",
           "Nelson SJ (Elsevier)", "2015",
           "https://shop.elsevier.com/books/wheelers-dental-anatomy-physiology-and-occlusion/nelson/978-0-323-26323-2",
           "copyrighted, cited only", "mean upper first premolar crown 7.0 x 9.0 mm, 8.5 mm tall"),
]
d = {
    "tooth_md": Dim(7.0, "S2 table (mean): maxillary first premolar crown, mesiodistal", "+-0.5 mm"),
    "tooth_bl": Dim(9.0, "S2 table (mean): maxillary first premolar crown, buccolingual", "+-0.5 mm"),
    "tooth_h": Dim(8.5, "S2 table (mean): maxillary first premolar crown height", "+-0.5 mm"),
    "primary_md": Dim(5.6, "est.: primary (inner) crown 80 % of the tooth's mesiodistal width at its base", "+-0.7 mm"),
    "primary_bl": Dim(7.2, "est.: primary crown 80 % of the buccolingual width at its base", "+-0.7 mm"),
    "primary_h": Dim(5.0, "est.: usual 4-6 mm height of a conical primary crown", "+-1 mm"),
    "taper": Dim(6.0, "est.: telescopic primary crowns are milled with a 0-6 deg taper per wall; 6 deg taken", "+-3 deg",
                 unit="deg"),
    "gap": Dim(0.01, "est.: milled friction fit between primary and secondary crown, about 10 um", "+-0.01 mm"),
    "wall": Dim(0.5, "est.: usual minimum metal thickness of a secondary crown's metal frame", "+-0.1 mm"),
}
v = lambda k: float(d[k].value)
primary = dental.prep_stump(v("primary_md"), v("primary_bl"), v("primary_h"), v("taper"), 0.8)
g, w = v("gap"), v("wall")
inner = dental.prep_stump(v("primary_md") + 2 * g, v("primary_bl") + 2 * g, v("primary_h") + g, v("taper"), 0.8)
outer_md = v("primary_md") + 2 * (g + w) + 1.0   # outer contour grows past the wall for the crown's own convexity
outer_bl = v("primary_bl") + 2 * (g + w) + 1.0
outer = dental.prep_stump(outer_md, outer_bl, v("primary_h") + g + w, v("taper"), 1.2)
secondary = outer.cut(inner)
secondary = secondary.intersect(cq.Workplane("XY").box(30, 30, 30, centered=(True, True, False)))
shape = secondary

part = Part(
    slug="trumpf-hybrid-cocr-telescopic-crowns",
    name="Hybrid LPBF + milled CoCr telescopic (secondary) crown, typical upper premolar (TRUMPF TruPrint 1000 hybrid workflow)",
    catalog_id="trumpf-hybrid-cocr-telescopic-crowns", material="CoCr", process="LPBF + milling (hybrid)",
    grade="D",
    grade_reason="S1 shows telescopic crowns in photos and gives no dimensions; its page was not readable by the "
                 "runner, so only the maker's claim and the 100 mm x 100 mm build cylinder are known. Tooth size is "
                 "the S2 mean; the primary crown size, taper, friction gap and wall are typical design values "
                 "(estimates). Not the maker's design.",
    sources=S, dims=d,
    plausible=["the whole shape: a 6 deg conical secondary crown over a conical primary crown on a mean premolar",
               "primary crown size and height, friction gap, wall thickness",
               "the secondary crown is drawn without a veneering retention or occlusal anatomy"],
    pins_down=["a CoCr secondary crown made by LPBF then milled on its fitted inner surface (S1)",
               "a premolar-size crown, about 9 mm across (S2)"],
    still_guessed=["every dimension of the maker's example", "the taper and the friction fit", "the tooth it was made for"],
    min_wall=w, min_hole=None, section_axis="y", section_at=0.0, view=(1, -1.1, 0.9),
    role="The outer (secondary) crown of a telescopic denture: it slides over a conical primary crown cemented on the "
         "abutment tooth and holds a removable prosthesis by friction. TRUMPF's workflow prints the crown near net shape "
         "and mills only the fitted inner surface on the same referenced platform.",
    method="""
1. S1 gives no dimensions. A mean upper first premolar (S2: 7.0 x 9.0 mm, 8.5 mm tall) sets the size.
2. The primary crown is a 5 mm tall elliptical cone, 80 % of the tooth width at the base, with 6 deg walls.
3. The secondary crown is a 0.5 mm shell over the primary crown plus a 10 um friction gap, with a slightly wider rounded
   outer contour; it is the part LPBF prints and the mill finishes inside.
""",
    section_suggestion="the whole secondary crown at full size (about 7.6 x 9.2 mm across and 5.5 mm tall) on the D25 sleeve",
    print_note="""
The crown is about 7.6 x 9.2 mm across and 5.5 mm tall, so it prints whole on any FT-1 bed. Print it open side down with
internal supports, or open side up. Its walls (0.5 mm) are above FT-1's 0.40 mm line. FT-1 has no mill, so the
telescopic fit surface stays as printed. CoCr is the real alloy; 316L or 17-4PH are FT-1's stand-ins.
""",
)
if __name__ == "__main__":
    finish(part, shape, HERE, tol=0.01, angtol=0.1)
