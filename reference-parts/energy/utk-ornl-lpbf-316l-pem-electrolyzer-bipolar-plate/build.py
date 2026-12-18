"""UTK/ORNL LPBF 316L PEM-electrolyzer bipolar plate with a parallel flow field over a 5 cm2 active area.
Reconstruction for issue 578 (grade D): the papers (S1, S2) state the process (Renishaw AM250), the active area
(5 cm2), the material and, for the integrated plate, a mass of about 148 g; the channel layout and plate size are
estimates. Run through the build wrapper only.
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Additive manufactured bipolar plate for high-efficiency hydrogen production in proton exchange membrane "
           "electrolyzer cells (Yang et al.)", "Int. J. Hydrogen Energy 42:14734-14740", "2017",
           "https://doi.org/10.1016/j.ijhydene.2017.04.100", "copyrighted, cited only",
           "316L LPBF cathode plate on a Renishaw AM250 (200 W, 50 um layers), 5 cm2 active area, 80 C test: 2.0 A/cm2 at 1.779 V, 83.4%; milled, polished, ultrasonically cleaned; read through the Edison literature answer"),
    Source("S2", "Development of water electrolyzers with additive manufacturing for efficient and low-cost energy conversion "
           "and storage (dissertation)", "University of Tennessee (as cited by the Edison answer)", "2018", "",
           "copyrighted, cited only",
           "integrated plate (plate, pin flow field, LGDL, gasket and current distributor in one part), about 148 g, 86.48%; three plates in about 1.6 h"),
    Source("S3", "Edison literature search: hydrogen, fuel cells, electrolyzers, CSP and compact heat exchangers",
           "this repository, edison/hydrogen-fuelcells-csp-hx/answer.md", "2026-12-17",
           "edison/hydrogen-fuelcells-csp-hx/answer.md", "search summary (ours)", "summary"),
]
d = {
    "active_area": Dim(5.0, "S1 (stated)", "0", unit="cm2"),
    "field_side": Dim(22.4, "S1: 5 cm2 active area taken as a square (sqrt(5) = 2.24 cm)", "+-2"),
    "plate_w": Dim(60.0, "est.: 5 cm2 cell hardware with a bolt ring", "+-10"),
    "plate_t": Dim(5.4, "est.: tuned so the plate lands near S2's 148 g (that mass is for the integrated design)", "+-1.5"),
    "chan_w": Dim(1.0, "plausible: typical parallel-channel plate", "+-0.4"),
    "chan_d": Dim(1.0, "plausible", "+-0.4"),
    "chan_pitch": Dim(2.0, "plausible (1 mm channel, 1 mm land)", "+-0.5"),
    "port_dia": Dim(4.0, "est.", "+-1"),
    "bolt_dia": Dim(4.5, "est.", "+-1"),
}
W, T = d["plate_w"].value, d["plate_t"].value
F = d["field_side"].value
cw, cd, cp = d["chan_w"].value, d["chan_d"].value, d["chan_pitch"].value
n = int(F // cp) + 1  # parallel channels across the field
plate = cq.Workplane("XY").box(W, W, T, centered=(True, True, False))
top = T - cd  # groove floor height; grooves open on the +z face
cut = None
for i in range(n):
    x = (i - (n - 1) / 2) * cp
    g = cq.Workplane("XY").box(cw, F + 3.0, cd + 0.5, centered=(True, True, False)).translate((x, 0, top))
    cut = g if cut is None else cut.union(g)
hdr_y = F / 2 + 1.5
for sgn in (1, -1):
    # header groove across the channel ends and a feed groove to the port
    cut = cut.union(cq.Workplane("XY").box(n * cp + 1.0, 2.0, cd + 0.5, centered=(True, True, False)).translate((0, sgn * hdr_y, top)))
    cut = cut.union(cq.Workplane("XY").box(2.0, 9.0, cd + 0.5, centered=(True, True, False)).translate((0, sgn * (hdr_y + 4.0), top)))
plate = plate.cut(cut)
for sgn in (1, -1):
    plate = plate.cut(cq.Workplane("XY").center(0, sgn * (hdr_y + 7.0)).circle(d["port_dia"].value / 2).extrude(T + 1).translate((0, 0, -0.5)))
for x in (-W / 2 + 4.5, 0, W / 2 - 4.5):
    for y in (-W / 2 + 4.5, W / 2 - 4.5):
        if (x, y) != (0, y) or True:
            pass
bolts = [(-W / 2 + 4.5, -W / 2 + 4.5), (W / 2 - 4.5, -W / 2 + 4.5), (-W / 2 + 4.5, W / 2 - 4.5), (W / 2 - 4.5, W / 2 - 4.5),
         (-W / 2 + 4.5, 0), (W / 2 - 4.5, 0)]
for p in bolts:
    plate = plate.cut(cq.Workplane("XY").center(*p).circle(d["bolt_dia"].value / 2).extrude(T + 1).translate((0, 0, -0.5)))

part = Part(
    slug="utk-ornl-lpbf-316l-pem-electrolyzer-bipolar-plate",
    name="UTK/ORNL LPBF 316L PEM-electrolyzer cathode bipolar plate, parallel flow field, 5 cm2 active area",
    catalog_id="utk-ornl-lpbf-316l-pem-electrolyzer-bipolar-plate",
    material="316L",
    process="LPBF (Renishaw AM250)",
    grade="D",
    grade_reason="S1 and S2 (read through the Edison answer) state the process, the alloy, the 5 cm2 active area and, for the integrated plate, about 148 g; no dimensioned drawing was read. The plate outline, channel width and depth, ports and bolt ring are estimates, with the plate thickness tuned to the stated mass.",
    sources=S,
    dims=d,
    plausible=["60 mm square plate with six bolt holes", "11 parallel channels 1.0 mm wide and 1.0 mm deep on a 2.0 mm pitch", "header and feed grooves to two 4 mm ports", "plate thickness tuned to 148 g (the integrated plate's stated mass, not this plain plate's)"],
    pins_down=["316L LPBF on a Renishaw AM250, 200 W, 50 um layers (S1)", "5 cm2 active area (S1)", "integrated plate about 148 g, replacing plate, LGDL, gasket and current distributor (S2)", "2.0 A/cm2 at 1.779 V, 83.4% efficiency at 80 C (S1)"],
    still_guessed=["plate outline and thickness", "channel count, width, depth and land", "port and bolt layout", "whether the real field is serpentine or parallel at this pitch"],
    min_wall=round(cp - cw, 2),
    min_hole=cw,
    section_axis="y",
    section_at=0.0,
    view=(0.6, -1.2, 1.1),
    role="Cathode bipolar plate of a 5 cm2 PEM water-electrolyzer test cell: it feeds water and carries away hydrogen and current. The LPBF plate replaced a machined one and reached 83.4% efficiency at 2 A/cm2 (S1).",
    method="""
1. S1 gives 316L LPBF, a 5 cm2 active area and cell results; S2 gives about 148 g for the integrated plate.
2. The active area is taken as a 22.4 mm square carrying 11 parallel channels, 1.0 mm wide and deep on a 2.0 mm pitch,
   between two header grooves that lead to two 4 mm ports.
3. The plate is 60 mm square with six bolt holes; its thickness (5.4 mm) was tuned so that the plain plate lands near
   148 g (the stated mass is for the integrated design, so this is only a plausibility anchor).
""",
    section_suggestion="a 47 x 47 mm square through the flow field, full size, on the T3 plate (11 mm build height not needed: 5.4 mm tall)",
    print_note="""
The plate is 60 x 60 x 5.4 mm, wider than T3's usable 47 mm, so print a 46 x 46 mm cut through the channel field
(about 20 channels worth of ribs) or the whole plate at 0.78 scale. 1.0 mm channels with 1.0 mm lands are within FT-1's
resolution; print flat with the grooves up (open to the top: no roofs to support). 316L is an FT-1 alloy target.
""",
)
if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(plate.val()), HERE, tol=0.03, angtol=0.2)
