"""restor3d Total Talus Replacement (CoCr, ASTM F3213 from F75 powder, LPBF, FDA HDE H230003).
Reconstruction for issue 579 (grade D): a near replica of the patient's talus, so no dimensions are published; the
envelope is a typical adult talus (est.). The porous suture-attachment regions (type and size unpublished) are not
modeled.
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
S = medlib.sources_from_catalog(SLUG, used_for={"S1": "FDA HDE summary: CoCr LPBF, patient-matched, up to 10 % size steps, 4,500 N fatigue", "S2": "approval record"})
d = {
    "L": Dim(54.0, "est.: typical adult talus length 50-60 mm (anatomy literature; not in the catalog sources)", "+-6"),
    "W": Dim(38.0, "est.: typical adult talus width about 40 mm", "+-5"),
    "H": Dim(29.0, "est.: typical adult talus height 30-35 mm, taken low because the underside is flattened", "+-4"),
    "dome_r": Dim(22.0, "est.: sagittal radius of the trochlear dome", "+-5"),
    "under_flat": Dim(11.0, "est.: depth below the body axis at which the underside is flattened", "+-3"),
    "size_set": Dim(10.0, "S1 (stated): small, nominal and large, up to 10 % either way", "exact", unit="%"),
}
D = {k: float(v.value) for k, v in d.items()}


def _loft(secs, grow=0.0):
    """Loft of ellipse sections in the YZ plane at x positions; secs = [(x, ry, rz, zc, yc)]."""
    w = None
    x_prev = secs[0][0]
    for i, (x, ry, rz, zc, yc) in enumerate(secs):
        if w is None:
            w = cq.Workplane("YZ").workplane(offset=x).center(yc, zc).ellipse(ry + grow, rz + grow)
        else:
            w = w.workplane(offset=x - x_prev).center(yc - yc_prev, zc - zc_prev).ellipse(ry + grow, rz + grow)
        x_prev, yc_prev, zc_prev = x, yc, zc
    return w.loft(combine=True)


def talus(L, W, H, dome_r, under_flat):
    """Talus-like envelope, x = anterior-posterior (head at +x), y = medial-lateral, z up. Sections are sized for a
    nominal 54 x 38 x 29 mm and scaled to L x W x H."""
    secs = [(-27, 11, 8, 0.5, 0), (-18, 18, 12.5, 1.5, 0), (-4, 19, 13.5, 1.5, 0), (8, 16, 12, 0.5, 1.5),
            (15, 10.5, 9, -1.5, 3.5), (21, 12, 10, -2.0, 4.5), (27, 8, 7.5, -2.5, 4.5)]
    body = _loft(secs)
    # trochlear dome: a cylinder with axis along y (convex sagittal profile), clipped to a slightly larger body
    top = 13.5 + 3.5
    cyl = cq.Workplane("XZ").center(-9, top - dome_r).circle(dome_r).extrude(17.5, both=True)
    dome = cyl.intersect(_loft(secs, grow=3.0)).intersect(cq.Workplane("XY").box(60, 60, 30, centered=(True, True, False)))
    body = body.union(dome)
    body = body.cut(cq.Workplane("XY").box(80, 80, 30, centered=(True, True, False)).translate((0, 0, -under_flat - 30)))
    bb = body.val().BoundingBox()
    sx, sy, sz = L / bb.xlen, W / bb.ylen, H / bb.zlen
    s = body.val().transformGeometry(cq.Matrix([[sx, 0, 0, 0], [0, sy, 0, 0], [0, 0, sz, 0]]))
    return cq.Workplane("XY").add(s)


shape = talus(D["L"], D["W"], D["H"], D["dome_r"], D["under_flat"])
part = Part(
    slug=SLUG, name="restor3d Total Talus Replacement (generic adult talus envelope, CoCr)",
    catalog_id=SLUG, material="CoCrMo", process="LPBF (laser powder bed fusion)", grade="D",
    grade_reason="the sources give no dimensions (patient specific); the envelope is a typical adult talus and the shape a plausible one",
    sources=S, dims=d,
    plausible=["talus-like body, convex trochlear dome, head and neck forward, flattened underside", "porous suture pads are left out (no pore data in S1)"],
    pins_down=["CoCr (ASTM F75 powder) made by laser powder bed fusion, polished articulating surfaces",
               "size steps of about 10 % above and below nominal"],
    still_guessed=["every dimension (a generic adult talus, 54 x 38 x 29 mm +-5), the facet shapes, the porous regions"],
    min_wall=3.0, min_hole=3.0, section_axis="y",
    method="Five to seven elliptical sections lofted along the anterior-posterior axis, a cylindrical trochlear dome "
           "added on top, the underside flattened, then scaled to the stated envelope.",
    print_note="About 54 x 38 x 29 mm, taller than FT-1's 11 mm build: print a 0.35-scale copy, or the lower 10 mm slab "
               "of the body lying flat.",
    section_suggestion="A 10 mm thick horizontal slab of the lower body, printed flat.",
    role="Replaces a collapsed or necrotic talus between the tibia, calcaneus and navicular, with polished joint surfaces and porous regions where soft tissue is sutured on.",
    view=(1, -1.3, 0.8),
)
medlib.finish_implant(part, shape, HERE, lattice=None, field_meta=medlib.field_meta(SLUG))
