"""EPOS tabletop stellarator (IPP / Max Planck): two identical non-planar coil winding frames printed by SLM in stainless
steel 1.4404 (316L) and Ti-6Al-4V, 3D-scanned against CAD and against a 5-axis-milled 7075 aluminum twin to set the
manufacturing tolerances of EPOS's coils (S1). S1 gives no frame dimensions: this uses the same 10-cm-scale frame
geometry as the AlSi10Mg test coil (trench 3.2 x 5 mm, S2) and is grade D. Run with the CadQuery env: python build.py
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S2", "A non-planar ReBCO test coil with 3D-printed aluminum support structure for the EPOS stellarator "
           "(arXiv:2505.08488)", "Max Planck Institute for Plasma Physics and partners", "2025",
           "https://arxiv.org/abs/2505.08488", "arXiv non-exclusive license, cited only",
           "trench 3.2 mm wide, 5 mm high; 21 turns of 3 mm tape; 12 mm current leads on radial blocks; flat plate to the "
           "cold head; AlSi10Mg SLM by 3D Activation; scan deviation up to ~0.3 mm; 10-cm-scale coil"),
    Source("S1", "Manufacturing tolerances of non-planar coils for an optimized tabletop stellarator (arXiv:2507.22516)",
           "Max Planck Institute for Plasma Physics and partners", "2025-07-30", "https://arxiv.org/abs/2507.22516",
           "CC BY 4.0", "two identical frames SLM-printed in 1.4404 steel and Ti-6Al-4V by 3D Activation, one 7075 frame "
           "milled; deviations up to 1 mm (printed) vs 0.5 mm (milled); trench-wall discrepancies 0.2 mm (steel), 0.3 mm (Ti), "
           "< 0.05 mm (milled); EPOS coils 20-50 cm across"),
]
d = {
    "r0": Dim(50.0, "est.: same 10-cm-scale test frame as the AlSi10Mg coil (S2); EPOS coils are 20-50 cm (S1)", "+-25"),
    "r_mod": Dim(8.0, "est.: radial wobble of the non-planar path", "+-5"),
    "z_mod": Dim(12.0, "est.: out-of-plane excursion", "+-6"),
    "trench_w": Dim(3.2, "S2: trench 3.2 mm wide on the test-coil frame (assumed the same here)", "+-0.5"),
    "trench_d": Dim(5.0, "S2: trench 5 mm high on the test-coil frame (assumed the same here)", "+-1"),
    "flange": Dim(2.0, "est.: trench side walls", "+-1"),
    "base": Dim(4.0, "est.: frame below the trench floor", "+-2"),
    "plate": Dim(40.0, "est.: flat plate to the cold head, 40 x 30 x 5 mm", "+-15"),
    "lead_w": Dim(12.0, "S2: 12 mm current leads (assumed the same here)", "+-0"),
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
    slug="epos-lpbf-steel-titanium-coil-frames",
    name="EPOS non-planar coil frames: SLM 1.4404 steel and Ti-6Al-4V twins, scanned for manufacturing tolerances",
    catalog_id="epos-lpbf-steel-titanium-coil-frames", material="316L", process="LPBF", grade="D",
    grade_reason="S1 gives the materials, process and measured deviations but no dimensions; the geometry is the "
                 "AlSi10Mg test frame's (S2), with a plausible saddle path.",
    sources=S, dims=d,
    plausible=["the saddle-shaped path", "the frame section outside the trench", "plate and block positions"],
    pins_down=["two identical frames, SLM 1.4404 steel and Ti-6Al-4V, by 3D Activation (S1)",
               "printed frames deviate up to 1 mm from CAD (milled 7075: up to 0.5 mm); trench walls 0.2 mm (steel) and "
               "0.3 mm (Ti) (S1)"],
    still_guessed=["every dimension", "the 3D coil path", "the plate and lead-block shapes"],
    min_wall=fl, min_hole=tw, section_axis="x", section_at=0.0,
    method="A U-section (3.2 x 5 mm trench between 2 mm walls) lofted through 120 sections around a closed saddle curve of 50 mm mean radius "
           "with +-8 mm radial and +-12 mm vertical excursions, keeping the trench opening radially outward. A flat plate "
           "for the cold head and two blocks for the 12 mm current leads are added.",
    print_note="About 120 x 116 x 33 mm, so it fits FT-1 only at about 0.4x; print a full-size arc of the frame (about 50 mm "
               "of path, 11 mm tall) to check the trench width and the non-planar wall, the features the paper measured.",
    section_suggestion="a 50 mm arc of the frame at full size",
    role="Printed winding frames used to measure how accurately printed steel and titanium hold a non-planar coil path.",
    view=(1, -1.2, 0.9),
)
finish(part, frame, HERE)
