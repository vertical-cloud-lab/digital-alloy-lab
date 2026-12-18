"""Laser-sintered aluminum ridge filter of the double-scattering proton nozzle at University Proton Therapy Dresden
(Helmbrecht et al., JINST 2016). Reconstruction for digital-alloy-lab issue 580. The ridged area, base, maximum ridge
height, ridge count, width and step count are stated, and the step profile is digitized from the paper's plot of a
single ridge (grade B). Run with the CadQuery env: python build.py
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Design and implementation of a robust and cost-effective double-scattering system at a horizontal "
           "proton beamline (JINST 11 (2016) T11001)", "Helmbrecht, Baumann, Enghardt, Fiedler, Krause, Luehr "
           "(OncoRay / HZDR / University Proton Therapy Dresden)", "2016",
           "https://doi.org/10.1088/1748-0221/11/11/T11001",
           "copyrighted; read in HZDR's open manuscript copy (https://www.hzdr.de/publications/Publ-23691)",
           "sec. 2.3: 24 ridges each 5 mm wide, maximal height 13.73 mm, 50 steps per ridge with widths proportional "
           "to the Bragg-peak weights; aluminum (2.7 g/cm3) by selective laser sintering at techno-plastic "
           "(Sulzfeld); table A.3: area 120 x 120 mm2, base 3.0 mm, maximum ridge thickness 13.4 mm (measured); "
           "fig. 2(a) CT image with a 5 cm scale bar; fig. 2(b) water-equivalent thickness of a single ridge"),
]
# S1 fig. 2(b), digitized: half-width (mm) of each of the 50 steps, bottom to top
HALF = [2.104, 1.882, 1.745, 1.636, 1.545, 1.464, 1.391, 1.327, 1.273, 1.218, 1.164, 1.109, 1.064, 1.018, 0.982,
        0.936, 0.900, 0.864, 0.823, 0.791, 0.755, 0.718, 0.686, 0.655, 0.627, 0.591, 0.564, 0.536, 0.509, 0.482,
        0.455, 0.427, 0.400, 0.373, 0.350, 0.327, 0.300, 0.277, 0.255, 0.227, 0.209, 0.182, 0.164, 0.145, 0.118,
        0.100, 0.082, 0.055, 0.050, 0.050]
d = {
    "n_ridges": Dim(24, "S1 sec. 2.3 and table A.3 (stated)", "exact", unit="-"),
    "ridge_w": Dim(5.0, "S1 sec. 2.3 (stated): each ridge 5 mm wide", "design"),
    "area": Dim(120.0, "S1 table A.3 (measured): 120 x 120 mm2 (= 24 x 5 mm across the ridges)", "measured"),
    "base": Dim(3.0, "S1 table A.3 (measured): thickness of base 3.0 mm", "measured"),
    "ridge_h": Dim(13.4, "S1 table A.3 (measured): maximum ridge thickness 13.4 mm (design 13.73 mm, sec. 2.3)",
                   "-0.33 mm vs design"),
    "n_steps": Dim(50, "S1 sec. 2.3 (stated): a ridge is divided in 50 steps", "exact", unit="-"),
    "foot_half": Dim(2.104, "S1 fig. 2(b), digitized: ridge foot at +-2.10 mm, leaving 0.8 mm flat between ridges",
                     "+-0.02 mm"),
    "tip_half": Dim(0.05, "S1 fig. 2(b) narrows to about 0.04 mm at the crest; floored at 0.1 mm wide here (model "
                          "choice; a laser-sintered crest is rounded at about that size)", "model choice"),
    "margin": Dim(10.0, "S1 fig. 2(a), scaled from the 5 cm bar: plain margins about 10 mm wide at both ends "
                        "(overall about 140 mm)", "+-1 mm"),
    "hole": Dim(3.4, "est.: four countersunk M3 clearance holes in the margins, as seen in S1 fig. 2(a)", "+-0.5 mm"),
    "hole_inset": Dim(6.0, "est.: S1 fig. 2(a), holes near the corners of the margins", "+-2 mm"),
}
v = lambda k: float(d[k].value)
nr, w, A, tb, H = int(v("n_ridges")), v("ridge_w"), v("area"), v("base"), v("ridge_h")
m = v("margin")
L = A + 2 * m                       # across the ridges (x), 140 mm
dz = H / len(HALF)
pts = [(-L / 2, 0.0), (L / 2, 0.0), (L / 2, tb)]
for k in reversed(range(nr)):       # right to left, so the outline runs counterclockwise
    xc = -A / 2 + w * (k + 0.5)
    for i, a in enumerate(HALF):    # up the right flank
        pts += [(xc + a, tb + i * dz), (xc + a, tb + (i + 1) * dz)]
    for i in reversed(range(len(HALF))):   # across the crest and down the left flank
        a = HALF[i]
        pts += [(xc - a, tb + (i + 1) * dz), (xc - a, tb + i * dz)]
pts.append((-L / 2, tb))
# remove consecutive duplicates
clean = [pts[0]]
for q in pts[1:]:
    if abs(q[0] - clean[-1][0]) > 1e-9 or abs(q[1] - clean[-1][1]) > 1e-9:
        clean.append(q)
prof = cq.Workplane("XZ").polyline(clean).close()
body = prof.extrude(-A)            # XZ workplane normal is -Y, so a negative extrude runs toward +Y
body = body.translate((0, -A / 2, 0))
hx, hy = L / 2 - m / 2, A / 2 - v("hole_inset")
body = (body.copyWorkplane(cq.Workplane("XY", origin=(0, 0, tb)))   # countersunk from the ridge side
        .pushPoints([(sx * hx, sy * hy) for sx in (-1, 1) for sy in (-1, 1)])
        .cskHole(v("hole"), 6.5, 90))

part = Part(
    slug="uptd-dresden-laser-sintered-aluminum-proton-ridge-filter",
    name="Laser-sintered aluminum ridge filter, 24 ridges x 50 steps, for the double-scattering proton nozzle at "
         "University Proton Therapy Dresden (OncoRay / HZDR)",
    catalog_id="uptd-dresden-laser-sintered-aluminum-proton-ridge-filter", material="AlSi10Mg", process="LPBF",
    grade="B",
    grade_reason="S1 states the ridged area (120 x 120 mm), the 3.0 mm base, the maximum ridge thickness (13.4 mm "
                 "measured), the ridge count and width (24 x 5 mm) and the 50 steps; the step profile is digitized "
                 "from S1's plot of a single ridge (fig. 2(b)). The end margins are scaled from the CT image "
                 "(fig. 2(a)) and the mounting holes are estimated.",
    sources=S, dims=d,
    plausible=["four countersunk M3 holes in the end margins", "end margins about 10 mm wide (fig. 2(a))",
               "aluminum alloy drawn as AlSi10Mg (S1 says aluminum at 2.7 g/cm3)", "crest floored at 0.1 mm wide"],
    pins_down=["24 ridges on a 5 mm pitch over 120 x 120 mm, 3.0 mm base, 13.4 mm maximum ridge (S1 table A.3)",
               "50 steps per ridge, widths from the Bragg-peak weights, digitized from S1 fig. 2(b)",
               "aluminum by selective laser sintering at techno-plastic, Sulzfeld (S1 sec. 2.3)"],
    still_guessed=["mounting holes and margin details", "alloy (only 'aluminum' and 2.7 g/cm3 are given)"],
    min_wall=0.10, min_hole=None, section_axis="y", view=(1, -1.3, 0.9),
    role="The range-modulating element of a passive double-scattering nozzle: protons that cross more or less of each "
         "stepped ridge lose more or less energy, so the 150 MeV pencil beam's single Bragg peak becomes a spread-out "
         "Bragg peak about 2-3 cm wide. It replaced a rotating modulator wheel (no moving parts); tilting it from 0 to "
         "45 degrees widens the SOBP from 19.9 to 31.9 mm. S1 found it as good as micro-machined ridge filters.",
    method="""
1. S1 table A.3 gives the measured area (120 x 120 mm), base (3.0 mm) and maximum ridge thickness (13.4 mm); sec. 2.3
   gives 24 ridges, each 5 mm wide, divided in 50 steps.
2. S1 fig. 2(b) plots the water-equivalent thickness of one ridge against position (-2.5 to 2.5 mm). The red step
   curve is digitized at each of the 50 levels (0.009 mm per pixel) and scaled so the top step sits at 13.4 mm.
3. The whole cross-section (plate plus 24 stepped ridges) is one outline, extruded 120 mm along the ridges; plain
   10 mm margins (fig. 2(a), scaled from its 5 cm bar) carry four countersunk holes (est.).
""",
    section_suggestion="a 10 x 60 mm strip of two ridges, printed lying on its side on the T3 plate (10 mm tall)",
    print_note="""
The filter (140 x 120 x 16.4 mm) is too big for FT-1 and its 16.4 mm height is over every bed's limit. A strip of two
ridges (10 mm across, 60 mm long, with its 3 mm base) printed lying on its side puts the 50-step profile in the build
plane, where FT-1's 76 um spot resolves steps 0.27 mm tall and down to 0.1 mm wide. It is aluminum, FT-1's first
powder, and a beam test of the strip would show any step error as a dent in the depth-dose curve.
""",
)
if __name__ == "__main__":
    finish(part, body, HERE, tol=0.02, angtol=0.2)
