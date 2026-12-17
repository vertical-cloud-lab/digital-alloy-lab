"""Laser-sintered CoCr half-round dumbbell clasp-arm fatigue specimen (3D Systems ProX, Sint-Tech ST2724G), from the
cantilever fatigue study of removable partial denture clasps (Clin Exp Dent Res, CC BY 4.0).
Reconstruction for digital-alloy-lab issue 580 (medical instruments, dental and other devices). Only the 1.25 mm half-round
center section is stated in the text; the figure with the full dimensions was not scaled, so the rest is estimated (grade D).
Run with the CadQuery env: python build.py
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Fatigue behavior of removable partial denture cast and laser-sintered cobalt-chromium (CoCr) and "
           "milled PEEK clasps (Clin Exp Dent Res)", "see the paper", "2022",
           "https://doi.org/10.1002/cre2.645", "CC BY 4.0 (cited only; no figure reproduced)",
           "Methods: dumbbell-shaped specimens designed with the center part half-round, 1.25 mm cross-sectional "
           "dimension, to simulate a typical clasp, 'according to the dimension outlined in ISO 1143:2021' (Fig. 1, "
           "not scaled here); 3D Systems ProX direct metal printer, Sint-Tech ST2724G CoCr powder; one end clamped "
           "in a cantilever jig, the other deflected 0.25-0.75 mm"),
]
d = {
    "center_w": Dim(1.25, "S1 Methods (stated): half-round center section, 1.25 mm cross-sectional dimension; taken "
                          "as the width (flat side) of the half-round", "+-0.05 mm"),
    "center_h": Dim(0.625, "derived: a true half-round is half as tall as it is wide (S1 says 'half-round')", "+-0.05 mm"),
    "center_len": Dim(20.0, "est.: the clasp-arm gauge length; S1's Fig. 1 not scaled (a real clasp arm is 11-15 mm; "
                            "the specimen is longer so the deflection is measured from a clamp)", "+-5 mm"),
    "end_len": Dim(12.0, "est.: each dumbbell end (grip) is 12 mm long", "+-4 mm"),
    "end_w": Dim(5.0, "est.: grip width", "+-1.5 mm"),
    "end_t": Dim(2.5, "est.: grip thickness", "+-1 mm"),
    "transition": Dim(4.0, "est.: loft length from grip to the half-round center", "+-2 mm"),
    "deflection": Dim(0.75, "S1 (stated): largest test deflection, 0.75 mm (the most typical undercut depth); "
                            "load case only, not drawn", "exact"),
}
v = lambda k: float(d[k].value)
w, h = v("center_w"), v("center_h")
Lc, Le, T = v("center_len"), v("end_len"), v("transition")


def half_round(wp, w_, h_):
    r = w_ / 2
    return wp.moveTo(-r, 0).lineTo(r, 0).threePointArc((0, h_ * r / (w_ / 2)), (-r, 0)).close()


def end_block():
    return (cq.Workplane("YZ").rect(v("end_w"), v("end_t"), centered=(True, False)).extrude(Le))


# axis along x; flat face at z = 0 (the clasp's tissue side), round face up
x0 = 0.0
grip_a = end_block().translate((x0, 0, 0))
xt1 = x0 + Le
xc0 = xt1 + T
xc1 = xc0 + Lc
xt2 = xc1 + T
# center half-round bar
center = half_round(cq.Workplane("YZ").workplane(offset=xc0), w, h).extrude(Lc)
# lofts: rectangle -> half-round (ruled via a thin intermediate keeps the section valid)
tr1 = (cq.Workplane("YZ").workplane(offset=xt1).rect(v("end_w"), v("end_t"), centered=(True, False))
       .workplane(offset=T).rect(w, h, centered=(True, False)).loft(ruled=True))
tr2 = (cq.Workplane("YZ").workplane(offset=xc1).rect(w, h, centered=(True, False))
       .workplane(offset=T).rect(v("end_w"), v("end_t"), centered=(True, False)).loft(ruled=True))
grip_b = end_block().translate((xt2, 0, 0))
shape = grip_a.union(tr1).union(center).union(tr2).union(grip_b)
total = 2 * Le + 2 * T + Lc

part = Part(
    slug="3dsystems-cocr-rpd-clasp-fatigue-specimen",
    name="Laser-sintered CoCr half-round dumbbell clasp-arm fatigue specimen (3D Systems ProX, Sint-Tech ST2724G)",
    catalog_id="3dsystems-cocr-rpd-clasp-fatigue-specimen", material="CoCr", process="LPBF (DMP)",
    grade="D",
    grade_reason="the only stated dimension is the 1.25 mm half-round center section (S1 Methods); the dumbbell's "
                 "overall length, grips and transitions are in S1's Fig. 1 (ISO 1143), which was not scaled here, so "
                 "they are estimates. The center section is drawn as a true half-round, 0.625 mm tall.",
    sources=S, dims=d,
    plausible=["gauge and grip lengths, grip size and the straight lofted transitions (est.)",
               "the center section is the rectangle-flat half-round, not the clasp's taper (S1's specimen is uniform)"],
    pins_down=["a uniform half-round center section 1.25 mm wide (S1)", "CoCr by DMP on a 3D Systems ProX (S1)"],
    still_guessed=["overall length, grip and transition dimensions (S1 Fig. 1)", "build orientation (not stated)"],
    min_wall=h, min_hole=None, section_axis="y", section_at=0.0, view=(1, -1.1, 0.9),
    role="A test specimen standing in for an RPD clasp arm: S1 clamped one grip in a cantilever jig and deflected the "
         "other 0.25 to 0.75 mm for up to 30,000 cycles to compare laser-sintered CoCr, cast CoCr and milled PEEK. "
         "Laser-sintered CoCr lasted as long as cast CoCr at 0.75 mm.",
    method="""
1. S1's dumbbell has a half-round center section 1.25 mm across; here that is a half-disk 1.25 mm wide and 0.625 mm tall.
2. Its ends and length (S1 Fig. 1, ISO 1143) are not in the text, so they are drawn as a 20 mm center, two 4 mm
   lofted transitions and two 12 x 5 x 2.5 mm grips (estimates).
""",
    section_suggestion="the whole specimen at full size on the T3 plate",
    print_note="""
The specimen is about 52 mm long, so it prints whole on the T3 plate (108 x 47 mm usable) lying flat, flat face down.
The 0.625 mm center height is above FT-1's 0.40 mm line, so this specimen is a fair test of printing a thin
half-round clasp arm. CoCr is the real alloy; 316L or 17-4PH are FT-1's stand-ins.
""",
)
if __name__ == "__main__":
    finish(part, shape, HERE, tol=0.005, angtol=0.1)
