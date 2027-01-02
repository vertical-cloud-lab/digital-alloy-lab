"""EPRI/SRP hydropower wicket gate: wire-arc DED leaf printed onto a forged 316L bar (convergent manufacturing, built at
Lincoln Electric Additive Solutions), replacing a CF3M casting of about 550 lb; one gate installed in SRP's 2025 outage.
Reconstruction for issue 578 (grade C): the leaf chord, leaf height and stem diameter are labeled on S1's photo of the
casting, the section's thickness distribution and the stem's position along the chord are measured from S1's section
photo (1 in scale bar) and its photo of the machined gate, and the stem length is scaled from the casting photo. Run
through the build wrapper only.
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

IN = 25.4
S = [
    Source("S1", "How EPRI's convergent approach proves the potential of large-area DED 3D printing", "3DPrint.com",
           "2026-02-19", "https://3dprint.com/324049/how-epris-convergent-approach-proves-the-potential-of-large-area-ded-3d-"
           "printing/", "copyrighted, cited only",
           "text and four figures: Fig. 1, the CF3M casting (about 550 lb before machining) with labeled leaf (18 in and "
           "10.2 in) and shaft (4 in diameter); Fig. 2, the DED build on a round 316L bar; Fig. 3, the machined AM gate; "
           "Fig. 4, a transverse section of the AM gate with a 1 in scale bar. About 250 lb of wire and 2.5 days of "
           "printing per gate at Lincoln Electric Additive Solutions; a full DED build was judged over 140 % of the "
           "casting cost; one gate destructively evaluated, one installed in SRP's 2025 outage"),
    Source("S2", "Edison literature search: geothermal, hydro and plant spares", "this repository, "
           "edison/geothermal-hydro-plant-spares/answer.md", "2026-12-17", "", "search summary (ours)", "summary"),
]
d = {
    "chord": Dim(457.0, "S1 Fig. 1: 'leaf 18 in' labeled on the casting; S1 Fig. 3 gives about 18.3 in for the machined "
                        "AM gate (scaled from its 4 in stem, +-10 %)", "+-5"),
    "leaf_h": Dim(259.0, "S1 Fig. 1: 'leaf 10.2 in' labeled on the casting (the leaf's height along the stem); Fig. 3 gives "
                         "about 11.0 in for the AM gate, +-10 %", "+-10"),
    "stem_d": Dim(102.0, "S1 Fig. 1: 'shaft 4 in diameter' labeled; the AM gate's forged bar is about 4.3 in (109 mm) "
                         "before machining (S1 Fig. 4, measured)", "+-2"),
    "tail": Dim(241.0, "S1 Fig. 4: stem axis to the pointed (trailing) edge, 9.47 in, measured against the 1 in scale bar "
                       "(+-3 %); so the stem sits 0.47 of the chord from the nose (Fig. 3 gives about 0.45)", "+-8"),
    "tmax": Dim(122.0, "S1 Fig. 4: maximum section thickness about 4.8 in, 2 to 3 in behind the stem axis, measured "
                       "against the scale bar (+-3 %); thickness / chord 0.27", "+-4"),
    "stem_up": Dim(900.0, "S1 Fig. 1: the long stem runs about 35-36 in beyond the leaf, scaled from its labeled 4 in "
                          "diameter (+-15 %, perspective)", "+-135"),
    "stem_lo": Dim(150.0, "est.: the short lower stub behind the casting's leaf in Fig. 1 is not measurable", "+-60"),
}
C, H, D = d["chord"].value, d["leaf_h"].value, d["stem_d"].value
TAIL = d["tail"].value
NOSE = C - TAIL
TMAX = d["tmax"].value
# thickness (in) behind the stem axis, from S1 Fig. 4 (distance in in -> thickness in in); 0 is interpolated
FIG4 = [(0.0, 4.55), (1, 4.68), (2, 4.79), (3, 4.76), (4, 4.63), (5, 4.29), (6, 3.74), (7, 3.08), (8, 2.30), (9, 1.18)]
k = TMAX / (4.79 * IN)  # scale so the peak is the stated tmax (1.0 with the defaults)


def half_t(z):
    """Half thickness (mm) at chord position z (mm; stem axis at 0, nose negative, tail positive)."""
    if z >= 0:
        zi = z / IN
        for (a, ta), (b, tb) in zip(FIG4, FIG4[1:]):
            if a <= zi <= b:
                return k * IN * (ta + (tb - ta) * (zi - a) / (b - a)) / 2
        # last inch to the pointed edge
        return k * IN * 1.18 / 2 * max(0.0, (TAIL - z) / (TAIL - 9 * IN))
    # nose side: elliptical, from the thickest station (2 in behind the axis) to the nose; not measured in S1
    zm = 2 * IN
    return k * IN * 4.79 / 2 * (1 - ((z - zm) / (-NOSE - zm)) ** 2) ** 0.5


zs = [-NOSE + f * NOSE for f in (0.004, 0.02, 0.06, 0.13, 0.25, 0.42, 0.62, 0.82)] + [0.0] + \
     [i * IN for i in range(1, 10)] + [TAIL - 6.0]
up = [(half_t(z), z) for z in zs]
lo = [(-u, z) for u, z in reversed(up)]
# section in the YZ plane: thickness along Y, chord along Z (nose down, pointed tail up); extruded along X (the stem axis)
sec = (cq.Workplane("YZ").moveTo(0, -NOSE).spline(up + [(0, TAIL)], tangents=[(1, 0), (-1.0, 1.0)], includeCurrent=True)
       .spline(lo + [(0, -NOSE)], tangents=[(-1.0, -1.0), (1, 0)], includeCurrent=True).close())
leaf = sec.extrude(H)
stem = cq.Workplane("YZ").workplane(offset=-d["stem_lo"].value).circle(D / 2).extrude(d["stem_lo"].value + H + d["stem_up"].value)
body = leaf.union(stem)

part = Part(
    slug="epri-srp-convergent-ded-wicket-gate",
    name="EPRI/SRP wicket gate: wire-arc DED leaf printed onto a forged 316L bar (replaces a CF3M casting)",
    catalog_id="epri-srp-convergent-ded-wicket-gate",
    material="316L",
    process="wire arc DED (Lincoln Electric Additive Solutions), leaf printed onto a forged bar",
    grade="C",
    grade_reason="S1's photo of the casting labels the leaf chord (18 in), the leaf height (10.2 in) and the stem "
                 "diameter (4 in), which the machined AM gate matches within about 10 % in S1's photo of it. The section's "
                 "thickness distribution behind the stem and the stem's place along the chord are measured from S1's "
                 "transverse section with its 1 in scale bar, and the stem length is scaled from the casting photo. The "
                 "nose half of the section and the lower stub are estimates.",
    sources=S,
    dims=d,
    plausible=["an elliptical nose half of the section (S1's section photo shows only the tail half)",
               "a symmetric section without camber (S1's half section is nearly symmetric)",
               "one stem diameter end to end, no keyway or lever seat; a 150 mm lower stub",
               "flat leaf ends without fillets to the stem"],
    pins_down=["leaf chord 18 in, leaf height 10.2 in and a 4 in shaft, labeled on the casting (S1 Fig. 1)",
               "the leaf was printed by wire-arc DED onto a round 316L forged bar running through it; about 250 lb of "
               "wire and 2.5 days of printing per gate (S1)",
               "section thickness from the stem to the pointed edge, maximum about 4.8 in (S1 Fig. 4, scale bar)",
               "stem axis about 0.45-0.47 of the chord from the nose; long stem about 36 in beyond the leaf (S1 Figs. 1, 3, 4)",
               "CF3M casting about 550 lb before machining; one AM gate installed in SRP's 2025 outage (S1)"],
    still_guessed=["the nose half of the section", "camber (small)", "the lower stub and the stem ends",
                   "the AM gate's leaf height, which S1's photo puts closer to 11 in"],
    min_wall=20.0,
    min_hole=0.0,
    section_axis="x",
    section_at=H / 2,
    view=(1.0, -1.4, 0.6),
    role="Wicket gate of a hydropower turbine: one of the movable vanes ringing the runner that meter the water flow. "
         "The leaf was printed by wire-arc DED onto a forged 316L bar instead of casting the whole gate in CF3M, which "
         "cut wire use by about half against a full DED build; one gate went into SRP's century-old plant in its 2025 "
         "outage (S1).",
    method="""
1. S1's photo of the CF3M casting labels the leaf (18 in chord, 10.2 in along the stem) and the shaft (4 in diameter).
   Scaled by that diameter, the long stem runs about 36 in beyond the leaf (+-15 % for perspective).
2. S1's transverse section of the AM gate has a 1 in scale bar. A row-by-row scan of its outline gives the thickness from
   the stem axis to the pointed edge: 4.55 in at the axis, a maximum of 4.8 in 2-3 in behind it, then 3.74 in at 6 in,
   2.30 in at 8 in and 1.18 in at 9 in, with the edge at 9.47 in. The nose half is not shown and is modeled as an
   ellipse from the thickest station to the nose, which sits at 18 in minus 9.47 in.
3. The leaf is extruded 10.2 in along the stem; the 4 in stem runs through it, 36 in out on one side and an estimated
   150 mm on the other. In the AM gate the stem is the forged bar the leaf was printed onto; the model is one solid.
""",
    section_suggestion="an 11 mm slab across the leaf (the whole hydrofoil section) at about 0.23x on T3; or the last 45 mm "
                       "of the pointed edge, full size on T3",
    print_note="""
The gate is about 1.3 m long with a 457 x 122 mm leaf section, far beyond FT-1. An 11 mm slab of the whole section at
about 0.23x fits T3 (105 x 28 mm) and shows the section shape; the pointed edge's last 45 mm fits T3 at full size and is
the thin, heat-sensitive end of a wire-arc build.
""",
)

if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(body.val()), HERE, tol=0.3, angtol=0.3)
