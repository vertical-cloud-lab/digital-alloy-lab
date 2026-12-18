"""4WEB Medical Ankle Truss System (additively manufactured Ti-6Al-4V, FDA 510(k) K230088).
Reconstruction for issue 579 (grade D): S1 says only spherical or cuboidal, patient-matched open truss around a tibiotalocalcaneal
nail (the Stryker T2 Ankle Arthrodesis Nail or the Valor Hindfoot Fusion Nail); the cuboidal form is drawn as a 3 x 3 x 2
cell cubic truss whose central column of cells is wider, so the 12 mm nail channel passes between its struts without
cutting them (sizes est.; S1 states no nail or channel size).
Run with the CadQuery env: python build.py (or python ../_lib/runbuild.py .)
"""
import math
import sys
from pathlib import Path

import cadquery as cq

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
from refpart import Dim, Part  # noqa: E402
import medlib  # noqa: E402

SLUG = HERE.name
S = medlib.sources_from_catalog(SLUG, used_for={"S1": "510(k) summary: spherical or cuboidal open truss around an ankle fusion nail, Ti-6Al-4V"})
d = {
    "cell": Dim(12.0, "est.: edge of the outer truss cells", "+-3"),
    "cell_mid": Dim(16.0, "est.: width of the central column of cells, wide enough that the nail channel clears its struts", "+-3"),
    "nx": Dim(3, "est.: cells across", "exact", unit="count"),
    "nz": Dim(2, "est.: cells in height", "exact", unit="count"),
    "strut": Dim(1.8, "est.: strut diameter (not published)", "+-0.6"),
    "channel": Dim(12.0, "est.: central channel for a TTC nail of about 10-12 mm (S1 names the nails, not their size)", "+-2"),
}
D = {k: float(v.value) for k, v in d.items()}


def cubic_truss(cell, cell_mid, nx, nz, dia):
    """nx = 3 columns: outer cells `cell` wide, the central one `cell_mid` wide (so the nail channel clears it)."""
    r = dia / 2
    X = [-cell_mid / 2 - cell, -cell_mid / 2, cell_mid / 2, cell_mid / 2 + cell]
    Z = [(k - nz / 2) * cell for k in range(nz + 1)]
    segs = []
    for x in X:
        for y in X:
            segs.append(((x, y, Z[0]), (x, y, Z[-1])))
    for z in Z:
        for a in X:
            segs += [((X[0], a, z), (X[-1], a, z)), ((a, X[0], z), (a, X[-1], z))]
    for k in range(nz):
        for i in range(nx):
            for xy in (X[0], X[-1]):
                segs.append(((X[i], xy, Z[k]), (X[i + 1], xy, Z[k + 1])))
                segs.append(((xy, X[i], Z[k]), (xy, X[i + 1], Z[k + 1])))
    return cq.Workplane("XY").add(segs[0] and medlib.cyl_between(*segs[0], r).fuse(*[medlib.cyl_between(p, q, r) for p, q in segs[1:]]).clean())

shape = cubic_truss(D["cell"], D["cell_mid"], int(D["nx"]), int(D["nz"]), D["strut"])
# the channel must clear the central cell's struts (no thin slivers left where it cuts them)
clear = D["cell_mid"] / 2 - D["strut"] / 2 - D["channel"] / 2
assert clear >= 0.5, clear
bb = shape.val().BoundingBox()
shape = shape.cut(cq.Workplane("XY").circle(D["channel"] / 2).extrude(bb.zlen + 4).translate((0, 0, bb.zmin - 2)))
part = Part(
    slug=SLUG, name="4WEB Medical ankle truss (cuboidal, 3 x 3 x 2 cell cubic truss with nail channel, AM Ti-6Al-4V)",
    catalog_id=SLUG, material="Ti-6Al-4V", process="additive manufacturing (process not named)", grade="D",
    grade_reason="the sources give no dimensions; the envelope is a typical size for this kind of implant and the shape a plausible one",
    sources=S, dims=d,
    plausible=["cubic cell with side diagonals", "cell and strut size", "wider central cells around a round 12 mm nail channel"],
    pins_down=["a spherical or cuboidal open truss, patient matched, around an ankle fusion nail (S1)"],
    still_guessed=["all dimensions, the cell type, the block size and the channel size"],
    min_wall=1.8, min_hole=3.0, section_axis="y",
    method="A 3 x 3 x 2 grid of cylindrical struts with side-face diagonals (outer cells 12 mm, central column 16 mm), "
           "fused, with a 12 mm central channel for the nail that clears every strut by at least 1 mm.",
    print_note="{fit} For a full-size piece, print `print/lower-truss-layer-11mm.stl` (the bottom 11 mm of the truss, "
               "with the nail channel), flat on T3.",
    section_suggestion="The bottom 11 mm of the truss (about 42 x 42 mm), printed flat at full size on T3.",
    role="A spacer in salvage ankle fusion: it fills the void between the tibia and the calcaneus around the fusion nail, holds bone graft in its open cells and carries load while the bones fuse.",
    view=(1, -1.3, 0.9),
)
medlib.finish_implant(part, shape, HERE, lattice=None, field_meta=medlib.field_meta(SLUG))
