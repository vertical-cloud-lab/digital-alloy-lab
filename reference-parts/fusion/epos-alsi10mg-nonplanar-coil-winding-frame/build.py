"""EPOS tabletop stellarator (IPP / Max Planck): LPBF AlSi10Mg winding frame of a strain-optimized non-planar ReBCO test
coil, 10-cm scale. Trench 3.2 mm wide and 5 mm deep for a stack of 3 mm ReBCO tape (21 turns), a flat plate for the
cryocooler cold head and radial blocks for the 12 mm current leads (S1). The coil path and frame section beyond the
trench are estimated: grade D. Run with the CadQuery env: python build.py
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "A non-planar ReBCO test coil with 3D-printed aluminum support structure for the EPOS stellarator "
           "(arXiv:2505.08488)", "Max Planck Institute for Plasma Physics and partners", "2025",
           "https://arxiv.org/abs/2505.08488", "arXiv non-exclusive license, cited only",
           "trench 3.2 mm wide, 5 mm high; 21 turns of 3 mm tape; 12 mm current leads on radial blocks; flat plate to the "
           "cold head; AlSi10Mg SLM by 3D Activation; scan deviation up to ~0.3 mm; 10-cm-scale coil"),
    Source("S2", "Manufacturing tolerances of non-planar coils for an optimized tabletop stellarator (arXiv:2507.22516)",
           "Max Planck Institute for Plasma Physics and partners", "2025-07-30", "https://arxiv.org/abs/2507.22516",
           "CC BY 4.0", "EPOS coils 20-50 cm across; plasma major radius ~20 cm"),
]
d = {
    "r0": Dim(50.0, "S1: 10-cm-scale coil (mean radius 50 mm, est.)", "+-15"),
    "r_mod": Dim(8.0, "est.: radial wobble of the non-planar path", "+-5"),
    "z_mod": Dim(12.0, "est.: out-of-plane excursion", "+-6"),
    "trench_w": Dim(3.2, "S1: trench 3.2 mm wide", "+-0"),
    "trench_d": Dim(5.0, "S1: trench 5 mm high", "+-0"),
    "flange": Dim(2.0, "est.: trench side walls", "+-1"),
    "base": Dim(4.0, "est.: frame below the trench floor", "+-2"),
    "plate": Dim(40.0, "est.: flat plate to the cold head, 40 x 30 x 5 mm", "+-15"),
    "lead_w": Dim(12.0, "S1: 12 mm wide current leads (blocks sized to carry them)", "+-0"),
}
R0, a, hz = d["r0"].value, d["r_mod"].value, d["z_mod"].value
tw, td, fl, bs = d["trench_w"].value, d["trench_d"].value, d["flange"].value, d["base"].value


def path_pt(th):
    r = R0 + a * math.cos(2 * th)
    return cq.Vector(r * math.cos(th), r * math.sin(th), hz * math.cos(2 * th))


def tangent(th, e=1e-5):
    return (path_pt(th + e) - path_pt(th - e)).normalized()


W2 = tw / 2 + fl
prof = [(-(td + bs), -W2), (0, -W2), (0, -tw / 2), (-td, -tw / 2), (-td, tw / 2), (0, tw / 2), (0, W2), (-(td + bs), W2)]


def section(th):
    """U-section normal to the path, trench opening away from the coil axis."""
    p, t = path_pt(th), tangent(th)
    er = cq.Vector(math.cos(th), math.sin(th), 0)
    xd = (er - t * er.dot(t)).normalized()
    yd = t.cross(xd)
    return cq.Wire.makePolygon([p + xd * u + yd * v for u, v in prof], close=True)


N = 120  # ruled loft through N sections, closed on itself (a periodic sweep collapses in OCCT's fixed-binormal mode)
# two half lofts fused at theta = 0 and 180 deg: one loft closed on itself leaves its end caps coincident, which
# splits any cut across theta = 0 into two solids and leaves the STL non-manifold there
_h = N // 2
frame = (cq.Workplane().add(cq.Solid.makeLoft([section(2 * math.pi * i / N) for i in range(_h + 1)], ruled=True))
         .union(cq.Workplane().add(cq.Solid.makeLoft([section(2 * math.pi * i / N) for i in range(_h, N)] + [section(0)],
                                                     ruled=True))))
# flat plate for the cold head on the inside at theta = 90 deg, joined to the frame by a web
p = d["plate"].value
c90 = path_pt(math.pi / 2)
web = cq.Workplane("XY").box(8, c90.y - (td + bs) - 10, 5).translate((0, (c90.y - (td + bs)) / 2 + 5, c90.z - 2.5))
plate = cq.Workplane("XY").box(p, 30, 5).translate((0, 10 - 15 + 5, c90.z - 2.5))
frame = frame.union(web).union(plate)
# two radial blocks carrying the 12 mm current leads near theta = 180 deg
lw = d["lead_w"].value
for dth in (-0.18, 0.18):
    q = path_pt(math.pi + dth)
    ang = math.degrees(math.pi + dth)
    blk = (cq.Workplane("XY").box(16, lw + 4, 2 * W2).rotate((0, 0, 0), (0, 0, 1), ang)
           .translate((q.x - 17 * math.cos(math.pi + dth), q.y - 17 * math.sin(math.pi + dth), q.z)))
    frame = frame.union(blk)
part = Part(
    slug="epos-alsi10mg-nonplanar-coil-winding-frame",
    name="EPOS non-planar ReBCO test coil: SLM AlSi10Mg winding frame (strain-optimized, 10-cm scale)",
    catalog_id="epos-alsi10mg-nonplanar-coil-winding-frame", material="AlSi10Mg", process="LPBF", grade="D",
    grade_reason="the trench (3.2 x 5 mm), tape and leads, the cold-head plate and the 10-cm scale are stated (S1); the coil "
                 "path is a plausible saddle curve, not EPOS's SIMSOPT shape.",
    sources=S, dims=d,
    plausible=["the saddle-shaped path", "the frame section outside the trench", "plate and block positions"],
    pins_down=["AlSi10Mg SLM frame with a 3.2 mm wide, 5 mm deep trench for 3 mm ReBCO tape (S1)",
               "largest scan deviation about 0.3 mm in the most non-planar region (S1)", "cooled to ~60 K on a cryocooler (S1)"],
    still_guessed=["the 3D coil path", "the plate and lead-block shapes"],
    min_wall=fl, min_hole=tw, section_axis="x", section_at=0.0,
    method="A U-section (3.2 x 5 mm trench between 2 mm walls) lofted through 120 sections around a closed saddle curve of 50 mm mean radius "
           "with +-8 mm radial and +-12 mm vertical excursions, keeping the trench opening radially outward. A flat plate "
           "for the cold head and two blocks for the 12 mm current leads are added.",
    print_note="About 120 x 116 x 33 mm, so it fits FT-1 only at about 0.4x; print a full-size arc of the frame (about 50 mm "
               "of path, 11 mm tall) to check the trench width and the non-planar wall, the features the paper measured.",
    section_suggestion="a 50 mm arc of the frame at full size",
    role="Printed support and winding frame of a non-planar high-temperature-superconductor stellarator coil.",
    view=(1, -1.2, 0.9),
)
finish(part, frame, HERE)
