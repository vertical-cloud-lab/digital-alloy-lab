"""Point Designs Point Digit passive ratcheting prosthetic finger (metal laser sintering). Reconstruction for
digital-alloy-lab issue 580. The MEC17 paper gives the length range (80-100 mm), the 45 g mass, ten ratchet levels and
an internal honeycomb; the phalanx split and cross-section are estimated (grade D). Drawn extended, as three
semi-hollow honeycomb-filled phalanges on a mounting base, with a pin bore in the base. The ratchet, linkage,
button and spring are not drawn. Run with the CadQuery env: python build.py
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "The Point Digit: a passive, ratcheting prosthetic finger manufactured using metal laser sintering technology "
           "(MEC17)", "Segil J, Huddle S, Sliker L, Weir R", "2017",
           "https://www.unb.ca/ibme/_assets/documents/past-docs/MEC17-papers/segil-the-point-digit.pdf",
           "copyrighted, cited only",
           "abstract: purely mechanical finger, ten ratchet levels, 250 lb (1.1 kN) static load; most parts printed on an EOS "
           "M270 in MS1 maraging steel (first version); internal honeycomb keeps strength and cuts weight; average mass "
           "45 g assembled; length scalable 80-100 mm; kinematic linkage couples the three joints; mounting bracket"),
    Source("S2", "Partial hand prosthetics company scales manufacturing with help of 3D Systems", "3D Systems", "n.d.",
           "https://www.3dsystems.com/customer-stories/partial-hand-prosthetics-company-scales-manufacturing-help-3d-systems",
           "copyrighted, cited only",
           "later version printed in LaserForm Ti Gr23 (A) (Ti-6Al-4V ELI), 30 % lighter; photos (not copied)"),
    Source("S3", "21 CFR 890.3420 External limb prosthetic component", "eCFR / US FDA", "2025",
           "https://www.ecfr.gov/current/title-21/section-890.3420", "US-gov public domain", "classification (Class I)"),
]
d = {
    "length": Dim(90.0, "S1 (stated): scalable 80-100 mm; mid-range model", "range 80-100 mm"),
    "width": Dim(16.0, "est.: adult finger width (the paper's range covers 25-75th percentile male and 50-100th "
                       "female finger lengths)", "+-3 mm"),
    "thick": Dim(14.0, "est.: finger thickness, dorsal to palmar", "+-3 mm"),
    "base_len": Dim(8.0, "est.: mounting-bracket end block (S1 mentions the bracket only)", "+-5 mm"),
    "prox_len": Dim(34.0, "est.: anatomic proportions (proximal about 38 %, middle 25 %, distal 22 % of finger length)", "+-5 mm"),
    "mid_len": Dim(22.0, "est.: anatomic proportions", "+-4 mm"),
    "dist_len": Dim(20.0, "est.: anatomic proportions", "+-4 mm"),
    "joint_gap": Dim(2.0, "est.: clearance at each joint", "+-1 mm"),
    "skin": Dim(1.2, "est.: phalanx wall, a print-robust shell around the honeycomb", "+-0.5 mm"),
    "cell_ff": Dim(3.0, "est.: honeycomb cell across flats (S1 says only 'internal honeycomb')", "+-1.5 mm"),
    "cell_wall": Dim(0.7, "est.: honeycomb septum", "+-0.3 mm"),
    "pin_d": Dim(2.0, "est.: joint pin bore (the pins and linkage are not drawn)", "+-0.5 mm"),
    "mass_stated": Dim(45.0, "S1 (stated): 45 g average fully assembled", "stated", unit="g"),
}
v = lambda k: float(d[k].value)
W, H, sk = v("width"), v("thick"), v("skin")
gap, pd_ = v("joint_gap"), v("pin_d")
cell, cw = v("cell_ff"), v("cell_wall")
assert abs(v("base_len") + v("prox_len") + v("mid_len") + v("dist_len") + 3 * gap - v("length")) < 1e-6


def honeycomb_block(x0, L, tip_round=0.0):
    """Phalanx: box (x0..x0+L) with a cavity filled by hexagonal cells whose axes lie along y."""
    ph = cq.Workplane("XY").box(L, W, H, centered=(False, True, True)).translate((x0, 0, 0))
    if tip_round:
        ph = ph.edges("|Y and >X").fillet(tip_round)
    cav = cq.Workplane("XY").box(L - 2 * sk, W - 2 * sk, H - 2 * sk, centered=(False, True, True)).translate((x0 + sk, 0, 0))
    p = cell + cw
    dz = p * math.sqrt(3) / 2
    corner = cell / math.cos(math.radians(30))
    pts = []
    nx = int((L - 2 * sk) / dz) + 2
    nz = int((H - 2 * sk) / p) + 2
    for i in range(-nx, nx + 1):
        for j in range(-nz, nz + 1):
            pts.append((x0 + L / 2 + i * dz, j * p + (p / 2 if i % 2 else 0)))
    cells = (cq.Workplane("XZ").pushPoints(pts).polygon(6, corner).extrude(W / 2 - sk, both=True))
    # keep only the cells inside the cavity: cavity minus cells is the honeycomb septa
    septa = cav.cut(cells)
    ph = ph.cut(cav).union(septa)
    return ph


x = 0.0
base = cq.Workplane("XY").box(v("base_len"), W, H, centered=(False, True, True))
base = base.cut(cq.Workplane("XZ").center(v("base_len") / 2, 0).circle(2.5).extrude(W / 2 + 1, both=True))
body = base
x = v("base_len") + gap
prox = honeycomb_block(x, v("prox_len"))
x += v("prox_len") + gap
mid = honeycomb_block(x, v("mid_len"))
x += v("mid_len") + gap
dist = honeycomb_block(x, v("dist_len"), tip_round=5.0)
body = base.union(prox).union(mid).union(dist)
part = Part(
    slug="point-designs-point-digit-titanium-prosthetic-finger",
    name="Point Digit passive ratcheting prosthetic finger (Point Designs; extended, 90 mm, honeycomb-filled phalanges)",
    catalog_id="point-designs-point-digit-titanium-prosthetic-finger", material="Ti-6Al-4V ELI", process="DMLS (LPBF)",
    grade="D",
    grade_reason="S1 states the 80-100 mm length range, the 45 g mass, the ten ratchet levels and the internal "
                 "honeycomb, but gives no drawing or cross-section. Width, thickness, phalanx lengths, wall, honeycomb "
                 "cell and the base are estimated. The ratchet, linkage, button and spring are not drawn.",
    sources=S, dims=d,
    plausible=["a straight extended pose with plain rectangular phalanges", "a hexagonal honeycomb at 3.0 mm cells",
               "the base block and joint gaps", "the phalanx length split", "the part is drawn as one fused solid (the real "
               "finger is a pinned assembly)"],
    pins_down=["a finger 80-100 mm long with three phalanges, internal honeycomb and a mounting bracket (S1)",
               "a mass target of 45 g assembled (S1)"],
    still_guessed=["every cross-section (the model weighs about 50 g in Ti-6Al-4V vs the stated 45 g assembled)", "the ratchet and linkage geometry", "the honeycomb cell", "the bracket"],
    min_wall=cw, min_hole=None, section_axis="y", view=(1, -1.1, 0.8),
    role="A passive prosthetic finger for partial-hand amputees: a user presses it against an object to ratchet it into "
         "one of ten flexion positions, and a button or full flexion returns it to extension. Printed by metal laser "
         "sintering, first in maraging steel and later in Ti-6Al-4V ELI, its phalanges are hollow with honeycomb inside.",
    method="""
1. S1 gives the length range, the mass and the honeycomb; 90 mm (mid-range) is used.
2. The length is split into an 8 mm base block and proximal, middle and distal phalanges (34, 22, 20 mm) with 2 mm joint
   gaps (three, 2 mm). Each phalanx is a 16 x 14 mm box with a 1.2 mm skin, its cavity filled with 3.0 mm hexagonal cells (0.7 mm septa)
   whose axes run across the finger.
3. The distal tip is rounded.
""",
    section_suggestion="the 34 mm proximal phalanx at full size on the D40 plate, or the whole finger at 0.75x on T3",
    print_note="""
At full size the finger (90 x 16 x 14 mm) is 14 mm thick, over the T3 plate's 11 mm build, so print it at 0.75x
(about 68 x 12 x 10.5 mm) lying flat on the T3 plate, or print one phalanx (the 34 mm proximal one) at full size on
its side on the D40 plate (15 mm tall). The honeycomb septa (0.7 mm at full size, 0.5 mm at 0.75x) and the 1.2 mm skin
are above FT-1's 0.4 mm 'near the limit' line. Ti-6Al-4V ELI is the real alloy.
""",
)
if __name__ == "__main__":
    finish(part, body, HERE, tol=0.03, angtol=0.2)
