"""EU-DEMO sacrificial limiter concept: LPBF tungsten-tantalum (W-6Ta) and tungsten lattice armor targets, about 11 mm
cubes of the L6 strut lattice (ligaments 0.556 mm long, 0.25 mm radius), exposed to 0.25 ms hydrogen plasma pulses of
1.8 to 3 MJ/m2 at 500 C on the Kh-50 quasi-stationary plasma accelerator, against cold-rolled tungsten from a DEMO
monoblock prototype (S1). These are armor test targets, not a limiter component.
Grade C: the lattice's ligament sizes are stated in S1; the target's size is scaled from S1 fig. 3b's 10 mm scale bar,
and the cell topology (defined in a paper not read) is drawn as a simple cubic stand-in of square struts.
Run with the CadQuery env: python build.py
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Development and testing of an additively manufactured lattice for DEMO limiters (Nucl. Fusion 62, "
           "036022)", "UKAEA with IPP Garching; tests at NSC KIPT Kharkiv", "2022",
           "https://doi.org/10.1088/1741-4326/ac486a", "CC BY 4.0",
           "sec. 2.1 lattice parameters (L6: ligament 0.556 mm, radius 0.25 mm, aspect ratio 0.5); fig. 2 lattice faces; "
           "fig. 3b four targets in the holder with a 10 mm scale bar; sec. 2.3 Kh-50 tests and the rear calorimeter hole"),
]
d = {
    "face": Dim(11.0, "est.: S1 fig. 3b, face diagonal about 15 mm against the 10 mm scale bar", "+-1.5"),
    "height": Dim(10.0, "est.: S1 calls them lattice cubes; height not stated", "+-3"),
    "strut": Dim(0.5, "S1 sec. 2.1: L6 ligament radius 0.25 mm, drawn as 0.5 mm square struts", "+-0.05"),
    "pitch": Dim(0.9, "est.: about 12 cells across the face in S1 fig. 3b (L6 ligament length 0.556 mm)", "+-0.2"),
    "base": Dim(2.0, "est.: solid base that carries the calorimeter hole (S1 sec. 2.3)", "+-1"),
    "hole_d": Dim(3.0, "est.: rear calorimeter hole; size not stated", "+-1"),
}
v = {k: x.value for k, x in d.items()}
F, Hh, s, p = v["face"], v["height"], v["strut"], v["pitch"]
n = int(round(F / p))
F = n * p + s                                  # whole cells, struts on both outer faces
pore = p - s
body = cq.Workplane("XY").box(F, F, Hh, centered=(True, True, False))
c0 = -(n - 1) / 2 * p                          # pore centers
# three orthogonal sets of square pores leave a simple cubic lattice of square struts
zlo = v["base"]
nz = int((Hh - zlo - s) // p)
pz = cq.Workplane("XY").workplane(offset=zlo).rarray(p, p, n, n).rect(pore, pore).extrude(Hh - zlo + 1)
body = body.cut(pz)
zc = [zlo + s + pore / 2 + k * p for k in range(nz)]
for axis in ("x", "y"):
    tools = None
    for z in zc:
        for i in range(n):
            c = c0 + i * p
            if axis == "x":
                b = cq.Workplane("XY").box(F + 2, pore, pore).translate((0, c, z))
            else:
                b = cq.Workplane("XY").box(pore, F + 2, pore).translate((c, 0, z))
            tools = b if tools is None else tools.add(b)
    body = body.cut(tools.combine())
body = body.cut(cq.Workplane("XY").workplane(offset=-0.5).circle(v["hole_d"] / 2).extrude(v["base"] + 0.5 + 1.5))

part = Part(
    slug="eu-demo-lpbf-tungsten-lattice-limiter-targets",
    name="EU-DEMO limiter concept: LPBF W-6Ta / W lattice armor target (L6 lattice), Kh-50 plasma-pulse tested",
    catalog_id="eu-demo-lpbf-tungsten-lattice-limiter-targets", material="W", process="LPBF", grade="C",
    grade_reason="the lattice's ligament length and radius are stated in S1; the target's size is scaled from S1 fig. "
                 "3b's 10 mm scale bar, and the cell topology is drawn as a simple cubic stand-in.",
    sources=S, dims=d,
    plausible=["simple cubic lattice of 0.5 mm square struts at 0.9 mm pitch (the real L6 cell differs)",
               "2 mm solid base with a 3 mm calorimeter hole", "10 mm height"],
    pins_down=["LPBF W-6 wt% Ta and pure W lattice targets, L6 lattice: 0.556 mm ligaments of 0.25 mm radius (S1)",
               "Kh-50: five 0.25 ms pulses at each of 1.8, 2.3 and up to 3 MJ/m2, 500 C base temperature (S1)"],
    still_guessed=["the cell topology", "the target's outer size (+-15 %)", "the base and hole"],
    min_wall=s, min_hole=pore, section_axis="y", section_at=0.0,
    method="An 11.3 mm square block, 10 mm tall, with a 2 mm solid base; above it, three orthogonal sets of 0.4 mm "
           "square pores at 0.9 mm pitch leave a simple cubic lattice of 0.5 mm struts, standing in for S1's L6 lattice. "
           "A 3 mm hole enters the base from the rear for the calorimeter.",
    print_note="Fits FT-1 whole at full size (11 x 11 x 10 mm on D25 or T3). The 0.5 mm struts and 0.4 mm pores sit at "
               "FT-1's resolution, which is the point: it shows how far a laser lattice of this scale holds its shape.",
    section_suggestion="the whole target",
    role="Lattice armor test target for a sacrificial DEMO limiter, printed in tungsten alloys.",
    view=(1.0, -1.2, 0.9),
)
finish(part, body, HERE)
