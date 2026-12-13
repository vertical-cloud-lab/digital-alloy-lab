"""ESA miniaturized Ka-band beam-forming network breadboard built with additive manufacturing (study summary only).
Drawn as a plausible one-input, four-output WR-28 H-plane power-divider tree in one printed block. Issue 430.
Run with the CadQuery env: python build.py"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402


# ---- waveguide helpers (H-plane polylines in the XY plane, guide height b along Z) -------------------------------
def _seg(p, q, w, h, z0):
    L = math.dist(p, q)
    ang = math.degrees(math.atan2(q[1] - p[1], q[0] - p[0]))
    bx = cq.Workplane("XY").box(L, w, h, centered=(False, True, False)).translate((0, 0, z0))
    return bx.rotate((0, 0, 0), (0, 0, 1), ang).translate((p[0], p[1], 0))


def guide_path(pts, w, h, z0=0.0):
    """Union of rectangular segments w wide (in XY) and h tall (Z), with round fills at the joints."""
    sol = None
    for p, q in zip(pts[:-1], pts[1:]):
        s = _seg(p, q, w, h, z0)
        sol = s if sol is None else sol.union(s)
    for p in pts[1:-1]:
        sol = sol.union(cq.Workplane("XY").workplane(offset=z0).center(*p).circle(w / 2).extrude(h))
    return sol


def flange(center, ang_deg, size, thk, hole_d, hole_off, z_mid):
    f = cq.Workplane("XY").box(thk, size, size).translate((-thk / 2, 0, 0))
    f = f.cut(cq.Workplane("YZ").pushPoints([(hole_off, hole_off), (-hole_off, hole_off), (hole_off, -hole_off), (-hole_off, -hole_off)])
              .circle(hole_d / 2).extrude(-thk * 2).translate((thk, 0, 0)))
    return f.rotate((0, 0, 0), (0, 0, 1), ang_deg).translate((center[0], center[1], z_mid))

S = [
    Source("S1", "Miniaturised Ka Band Beam Forming Networks Using Additive Manufacturing Techniques", "ESA", "2021",
           "https://resilience.esa.int/?p=18496", "copyrighted, cited only (study summary; no figures used)",
           "ESA study of printed Ka-band beam-forming networks (BFN); the breadboard is a printed waveguide network"),
    Source("S2", "WR-28 rectangular waveguide, standard inner size 7.112 x 3.556 mm", "industry standard", "n/a",
           "https://en.wikipedia.org/wiki/Waveguide_(radio_frequency)", "standard dimensions (cited only)",
           "inner cross-section assumed for Ka band"),
]
d = {
    "wr_a": Dim(7.112, "WR-28 inner width (standard, Ka band)", "assumed"),
    "wr_b": Dim(3.556, "WR-28 inner height", "assumed"),
    "wall": Dim(0.8, "plausible", "+-0.3"),
    "block_len": Dim(80.0, "plausible", "+-30"),
    "out_pitch": Dim(10.0, "plausible output spacing (about 1 free-space wavelength at 30 GHz)", "+-3"),
    "n_out": Dim(4, "plausible: a 1:4 divider as the unit cell of a BFN", "unknown", unit="count"),
    "flange": Dim(19.0, "assumed WR-28 flange (UG-599/U-class), 19 mm square, 4 holes", "assumed"),
}
a, b, w, L = (d[k].value for k in ("wr_a", "wr_b", "wall", "block_len"))
pitch = d["out_pitch"].value
z0 = w
W = 3 * pitch + a + 2 * w + 6
H = b + 2 * w
box = cq.Workplane("XY").box(L, W, H, centered=(False, True, False))
ys = [(-1.5 + i) * pitch for i in range(4)]
paths = [[(-1, 0), (12, 0)],
         [(12, 0), (24, 0), (28, pitch * 1.0), (36, pitch * 1.0)],
         [(12, 0), (24, 0), (28, -pitch * 1.0), (36, -pitch * 1.0)]]
# second stage: each branch splits again into two outputs
for sy, y0 in ((1, pitch), (-1, -pitch)):
    for oy in (ys[2 if sy > 0 else 0], ys[3 if sy > 0 else 1]):
        paths.append([(36, y0), (46, y0), (52, oy), (L + 1, oy)])
void = None
for p in paths:
    g = guide_path(p, a, b, z0)
    void = g if void is None else void.union(g)
solid = box.cut(void)
# mounting holes between the output guides and at the corners
for x in (10, L - 10):
    for y in (-W / 2 + 3, W / 2 - 3):
        solid = solid.cut(cq.Workplane("XY").center(x, y).circle(1.3).extrude(H))

part = Part(
    slug="esa-ka-band-beamforming-network-breadboard",
    name="ESA miniaturized Ka-band beam-forming network breadboard (plausible WR-28 1:4 divider tree)",
    catalog_id="esa-ka-band-beamforming-network-breadboard",
    material="aluminum (assumed)", process="LPBF", grade="D",
    grade_reason="S1 is a study summary with no dimensions or figures; the layout is a plausible unit cell (1:4 divider) "
                 "in standard WR-28.",
    sources=S, dims=d,
    plausible=["WR-28 guide, a 1:4 H-plane T-junction tree, output spacing, wall, block size, mounting holes"],
    pins_down=["Ka band and printed (additive) waveguide beam-forming networks are the subject of the ESA study (S1)"],
    still_guessed=["everything geometric: layout, guide, layers, material, mass"],
    min_wall=w, min_hole=b, section_axis="z", section_at=z0 + b / 2, view=(0.6, -1.3, 1.0),
    role="Beam-forming network of a Ka-band phased-array or multi-beam antenna: waveguide power dividers and "
         "combiners, printed as one miniaturized block instead of many machined and brazed parts.",
    method="""
1. Ka band means WR-28 (7.112 x 3.556 mm). A BFN is mostly power dividers; the unit cell drawn is a 1:4 tree of
   H-plane T-junctions with mitered bends, 10 mm output pitch.
2. 0.8 mm walls, 80 mm block, four mounting holes. All plausible.
""",
    section_suggestion="the whole divider (80 x 45 x 5.2 mm) at full size on the T3 plate",
    print_note=f"""
The whole block is {L:.0f} x {W:.0f} x {H:.1f} mm and lies flat on the T3 plate at full size (usable area 108 x 47 mm). The 3.6 mm guide height
and 0.8 mm walls are printable on FT-1; a 3.6 mm flat-roof guide bridging 7.1 mm is a mild overhang. RF-wise, Ka
band at 30 GHz needs wall roughness under about 1 um to keep loss low: as printed roughness will be several times that,
so use it for geometry and powder removal tests, and plating or smoothing for RF.""",
)
if __name__ == "__main__":
    finish(part, solid, HERE, tol=0.05, angtol=0.2)
