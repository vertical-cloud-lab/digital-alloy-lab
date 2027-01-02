"""Ghent University MR-compatible 20-pinhole SPECT collimator, SLM pure tungsten (Deprez et al., Med Phys 2013).
Reconstruction for digital-alloy-lab issue 580 (medical instruments). The paper's full text is paywalled; only the
block size, thickness, pinhole count and aperture are known, so the layout and channel shape are estimated (grade D).
Run with the CadQuery env: python build.py
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Rapid additive manufacturing of MR compatible multipinhole collimators with selective laser melting "
           "of tungsten powder (Deprez, Vandenberghe, Van Audenhaege, Van Vaerenbergh, Van Holen), Med Phys 40(1)",
           "Ghent University", "2013-01-15", "https://doi.org/10.1118/1.4769122", "copyrighted, cited only",
           "abstract (via https://www.osti.gov/biblio/22099187): 20 pinholes (loftholes) of 500 um opening, about 16 mm "
           "thick, density 17.31 g/cm3, tested in a 7 T MRI; 70 x 52 mm from a search snippet of the paper"),
    Source("S2", "Accuracy and density of pure tungsten collimators (JNM 2013 supplement abstract)", "J Nucl Med 54 "
           "suppl 2:2165", "2013", "https://jnm.snmjournals.org/content/54/supplement_2/2165",
           "copyrighted, cited only", "refined version: mean aperture 509 um (range 457-542 um), 96.4 % density"),
    Source("S3", "21 CFR 892.1100 Scintillation (gamma) camera", "eCFR / US FDA", "2025",
           "https://www.ecfr.gov/current/title-21/section-892.1100", "US-gov public domain", "classification"),
]
d = {
    "length": Dim(70.0, "S1 (search snippet of the paper): 70 x 52 mm", "+-5 %"),
    "width": Dim(52.0, "S1 (search snippet of the paper): 70 x 52 mm", "+-5 %"),
    "thick": Dim(16.0, "S1 abstract (stated, approximate): about 16 mm thick", "+-5 %"),
    "n_holes": Dim(20, "S1 abstract (stated)", "exact", unit="pinholes"),
    "aperture": Dim(0.5, "S1 abstract (stated): 500 um opening (measured 0.464 +- 0.019 mm in S1; 0.509 mm in S2)",
                    "+-0.03 mm"),
    "face_dia": Dim(4.0, "est.: double-cone channel opening to 4 mm on each face (about 25 degrees full angle); the "
                    "'lofthole' profile is not given in the abstract", "+-50 %"),
    "cols": Dim(5, "est.: 5 columns x 4 rows for the 20 pinholes", "est.", unit="holes"),
    "rows": Dim(4, "est.: 5 columns x 4 rows for the 20 pinholes", "est.", unit="holes"),
    "pitch_x": Dim(12.0, "est.: spreads 5 columns over the 70 mm length", "+-30 %"),
    "pitch_y": Dim(11.0, "est.: spreads 4 rows over the 52 mm width", "+-30 %"),
    "focus": Dim(60.0, "est.: every channel aimed at one point 60 mm beyond the object-side face (a common field of "
                 "view for small-animal imaging)", "+-50 %"),
}
v = lambda k: float(d[k].value)
L, W, T = v("length"), v("width"), v("thick")
block = cq.Workplane("XY").box(L, W, T, centered=(True, True, False))
r0, rf = v("aperture") / 2, v("face_dia") / 2
slope = (rf - r0) / (T / 2)
ext = T / 2 + 4.0
cols, rows = int(v("cols")), int(v("rows"))
cutters = []
for i in range(cols):
    for j in range(rows):
        ax, ay = (i - (cols - 1) / 2) * v("pitch_x"), (j - (rows - 1) / 2) * v("pitch_y")
        # aperture at mid-thickness; axis points from the aperture to the common focus 60 mm beyond the top face
        dirv = cq.Vector(-ax, -ay, T / 2 + v("focus"))
        dirv = dirv.normalized()
        apt = cq.Vector(ax, ay, T / 2)
        for sgn in (1, -1):
            cutters.append(cq.Solid.makeCone(r0, r0 + slope * ext, ext, apt, dirv * sgn))
body = block.cut(cq.Workplane("XY").newObject([cutters[0].fuse(*cutters[1:])]))
n = len(cutters) // 2
assert n == int(v("n_holes"))
part = Part(
    slug="ghent-univ-mr-compatible-multipinhole-tungsten-collimator",
    name="Ghent University MR-compatible 20-pinhole SPECT collimator, SLM pure tungsten (70 x 52 x 16 mm)",
    catalog_id="ghent-univ-mr-compatible-multipinhole-tungsten-collimator", material="W", process="SLM (LPBF)",
    grade="D",
    grade_reason="S1's abstract and a search snippet state the block (about 70 x 52 x 16 mm), the 20 pinholes and the "
                 "500 um aperture; the full text with the layout and channel profile is paywalled and was not read. "
                 "The pinhole layout (5 x 4), pitch, channel shape (a double cone opening to 4 mm on each face), "
                 "channel tilt and the common focus are estimates, so most of the geometry is estimated.",
    sources=S, dims=d,
    plausible=["the 5 x 4 pinhole layout and its pitch", "the double-cone channel with a 4 mm face opening",
               "axes all converging on one point 60 mm from the face", "a plain rectangular block with no mounting "
               "features, chamfers or labels"],
    pins_down=["pure tungsten SLM block, about 70 x 52 x 16 mm, 20 pinholes of 0.5 mm aperture, 17.31 g/cm3 (S1)"],
    still_guessed=["the layout, the channel profile (the 'lofthole'), the tilt angles, the mounting features"],
    min_wall=1.0, min_hole=v("aperture"), section_axis="y", section_at=-(rows - 1) / 2 * v("pitch_y"), view=(1, -1.15, 0.95),
    role="Placed in front of a small SPECT detector inside a 7 T MRI, the 20 oblique pinholes project the activity "
         "of a small animal onto the detector at several angles at once; tungsten is nonmagnetic enough that the "
         "MR image is hardly distorted.",
    method="""
1. S1 gives about 70 x 52 mm, about 16 mm thick, 20 pinholes with a 0.5 mm aperture.
2. A block of that size is cut by 20 double cones (aperture at mid-thickness, opening to 4 mm on each face), laid out
   5 x 4 at 12 x 11 mm and all aimed at a point 60 mm beyond one face (all three estimated).
""",
    section_suggestion="the whole collimator at full size (70 x 52 mm needs the T3 plate's 108 x 47 mm: it does not "
                       "fit the 47 mm depth; print a 70 x 40 mm strip, 11 mm tall)",
    print_note="""
At 70 x 52 x 16 mm the collimator is deeper than the T3 plate (47 mm usable) and taller than its 11 mm build. Print
a 70 x 40 mm strip (three rows of channels) at 11 mm height, or the full block on the D40 plate scaled to 0.6x. The
0.5 mm aperture is above FT-1's hole limit (0.4 mm) but the knife edge is thinner than 0.2 mm, near resolution.
""",
)
if __name__ == "__main__":
    finish(part, body, HERE, tol=0.02, angtol=0.3)
