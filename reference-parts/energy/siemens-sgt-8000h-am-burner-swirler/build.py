"""Siemens SGT5/6-8000H burner swirler, printed 16 to a build by LPBF. Reconstruction for issue 578 (grade D): S1
shows the 16-part build (no scale, not scaled here); no dimension is public. Drawn as an axial swirler with hollow
fuel-bearing vanes and a fuel gallery in the hub, sized so 16 fit a 400 mm class build plate. Run through the build
wrapper only.
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Improving efficiency of micro gas turbine systems by integration of combustor and recuperator by "
           "additive manufacturing", "Int. J. Adv. Manuf. Technol.", "2023", "https://doi.org/10.1007/s00170-023-11396-z",
           "copyrighted, cited only", "16-part LPBF build of SGT-8000H swirlers/burners; photo not scaled (catalog row; "
           "not re-read)"),
    Source("S2", "Edison literature search: industrial and power-generation gas turbines", "this repository, "
           "edison/gas-turbines-power/answer.md", "2026-12-17", "edison/gas-turbines-power/answer.md",
           "search summary (ours)", "summary"),
]
d = {
    "per_build": Dim(16, "S1: 16 swirlers per build plate", "stated", unit="count"),
    "od": Dim(92.0, "est.: 16 swirlers with supports on a 400 mm class plate (4 x 4 at about 100 mm pitch)", "+-30 %"),
    "length": Dim(70.0, "est.", "+-30 %"),
    "hub_od": Dim(32.0, "plausible", "+-10"),
    "shroud_wall": Dim(2.5, "plausible", "+-1"),
    "vanes": Dim(14, "plausible", "+-4", unit="count"),
    "vane_t": Dim(4.2, "plausible: hollow vane", "+-1.5"),
    "vane_wall": Dim(1.4, "plausible", "+-0.5"),
    "vane_angle": Dim(38.0, "plausible", "+-10", unit="deg"),
    "fuel_hole": Dim(0.8, "plausible: trailing-edge fuel holes", "unknown"),
}
Ro, L = d["od"].value / 2, d["length"].value
Rh, sw = d["hub_od"].value / 2, d["shroud_wall"].value
N, vt, vw, ang = int(d["vanes"].value), d["vane_t"].value, d["vane_wall"].value, d["vane_angle"].value
fh = d["fuel_hole"].value


def ring(r1, r2, a, b):
    return cq.Workplane("XY").workplane(offset=a).circle(r2).circle(r1).extrude(b - a)


body = ring(Ro - sw, Ro, 0, L)                                       # shroud
body = body.union(cq.Workplane("XY").circle(Rh).extrude(L))           # hub (solid, then hollowed)
zv0, zv1 = 12.0, 52.0
vs, cav = [], []
for k in range(N):
    for t_, lst, ext in ((vt, vs, 1.0), (vt - 2 * vw, cav, -0.0)):
        b = cq.Solid.makeBox(Ro - Rh + 0.4 if lst is vs else Ro - Rh - 2.0, t_, zv1 - zv0 if lst is vs else zv1 - zv0 - 2 * vw,
                             cq.Vector(Rh - 0.2 if lst is vs else Rh - 3.0, -t_ / 2, zv0 if lst is vs else zv0 + vw))
        b = b.rotate(cq.Vector(Rh, 0, (zv0 + zv1) / 2), cq.Vector(Rh + 1, 0, (zv0 + zv1) / 2), ang)
        lst.append(b.rotate(cq.Vector(0, 0, 0), cq.Vector(0, 0, 1), 360.0 * k / N))
body = body.union(cq.Workplane().add(vs)).intersect(cq.Workplane("XY").circle(Ro).extrude(L))
tools = [cq.Workplane("XY").workplane(offset=-1).circle(4.0).extrude(L + 2.0).val()]         # central pilot bore
tools.append(cq.Solid.makeCylinder(Rh - 5.0, zv1 - zv0 - 6.0, cq.Vector(0, 0, zv0 + 3.0)))  # hub gallery
for k in range(N):
    tools.append(cav[k])
    a = math.radians(360.0 * k / N)
    # trailing-edge holes: radial row on the aft face of each vane, drilled axially
    for r in (Rh + 10.0, Rh + 20.0):
        px, py = r * math.cos(a), r * math.sin(a)
        off = math.tan(math.radians(ang)) * 0.0
        tools.append(cq.Solid.makeCylinder(fh / 2, vw + 3.0, cq.Vector(px, py, zv1 - vw - 2.0)))
tools.append(cq.Solid.makeCylinder(3.0, 20.0, cq.Vector(0, 0, zv0 + 8.0), cq.Vector(1, 0, 0)).translate(cq.Vector(0, 0, 0)))
for t in tools:
    body = body.cut(cq.Workplane().add(t))
body = body.translate((0, 0, -L / 2))

part = Part(
    slug="siemens-sgt-8000h-am-burner-swirler",
    name="Siemens SGT5/6-8000H burner swirler, printed 16 to a build",
    catalog_id="siemens-sgt-8000h-am-burner-swirler",
    material="Ni-based (alloy not stated)",
    process="LPBF",
    grade="D",
    grade_reason="S1 shows 16 swirlers in one build but no scale and no dimension; the part is drawn as a typical "
                 "axial swirler sized to fit 16 on a 400 mm class plate.",
    sources=S,
    dims=d,
    plausible=["92 mm OD, 70 mm long", "14 hollow vanes of 4.2 mm at 38 deg with a hub gallery and 0.8 mm trailing "
               "holes", "central 8 mm pilot bore", "alloy"],
    pins_down=["SGT5/6-8000H burner swirlers are printed 16 to a build by LPBF (S1)"],
    still_guessed=["all dimensions", "swirler type (axial vs radial)", "internal fuel passages", "alloy"],
    min_wall=vw, min_hole=fh, section_axis="y", section_at=0.0, view=(1.0, -1.2, 0.7),
    role="Swirler of the can burner of the Siemens SGT5-8000H / SGT6-8000H heavy-duty gas turbines: it spins the air "
         "that carries fuel into the flame for stable lean combustion. Siemens prints them 16 to a plate by LPBF (S1).",
    method="""
1. S1 gives the process and that 16 swirlers are printed together, with a photo but no dimension.
2. 16 parts on a 400 mm class plate bounds the OD near 90-100 mm; hollow vanes, hub gallery and holes are plausible.
""",
    section_suggestion="an 11 mm axial slab through the vane ring (z 18-29) of 92 mm OD fits only the T3 plate "
                       "(92 x 47 mm cut half)",
    print_note="""
92 mm OD x 70 mm tall: too tall for FT-1. A full-size 11 mm slice through the vanes shows the hollow vanes (1.4 mm
walls) and the hub gallery; it fits the T3 plate if cut in half (92 x 46 mm).
""",
)

if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(body.val()), HERE, tol=0.05, angtol=0.25)
