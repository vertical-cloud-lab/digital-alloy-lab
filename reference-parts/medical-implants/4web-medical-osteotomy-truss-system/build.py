"""4WEB Medical Osteotomy Truss System (additively manufactured Ti-6Al-4V ELI, FDA 510(k) K172294, later Stryker).
Reconstruction for issue 579 (grade D): the sources give three footprints and 28 utility, 28 Cotton and 18 Evans sizes but
no millimeter values; a mid-size Evans-type wedge is drawn as an open truss (rails, posts and diagonals, no solid body).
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
S = medlib.sources_from_catalog(SLUG, used_for={"S1": "510(k) summary: three footprints, widths and thicknesses, Ti-6Al-4V ELI", "S2": "3D printed", "S3": "size counts", "S4": "supporting"})
d = {
    "L": Dim(20.0, "est.: footprint length along the taper for an Evans-type wedge (S1 only says three footprints)", "+-4"),
    "W": Dim(18.0, "est.: footprint width", "+-4"),
    "t_small": Dim(4.0, "est.: thin edge thickness", "+-1.5"),
    "t_big": Dim(10.0, "est.: thick edge thickness (about a 15 deg opening)", "+-3"),
    "strut": Dim(1.5, "est.: truss strut diameter (4WEB struts are not published)", "+-0.5"),
}
D = {k: float(v.value) for k, v in d.items()}


def strut(p, q, r):
    return medlib.cyl_between(p, q, r)


def truss_wedge(L, W, ts, tb, dia):
    """Open truss wedge: x along the taper (thin end at -x), z the thickness, centered on z = 0. Edge rails on the top and
    bottom faces, posts at the four corners, X-bracing on the four sides and a cross on the top and bottom faces."""
    r = dia / 2
    hx = lambda x: (ts + (tb - ts) * (x + L / 2) / L) / 2
    xs, ys = L / 2 - r, W / 2 - r
    top = {(sx, sy): (sx * xs, sy * ys, hx(sx * xs) - r) for sx in (-1, 1) for sy in (-1, 1)}
    bot = {k: (v[0], v[1], -v[2]) for k, v in top.items()}
    segs = []
    keys = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
    for i in range(4):
        a, b = keys[i], keys[(i + 1) % 4]
        segs += [(top[a], top[b]), (bot[a], bot[b]), (top[a], bot[a]), (top[a], bot[b]), (bot[a], top[b])]
    segs += [(top[(-1, -1)], top[(1, 1)]), (top[(1, -1)], top[(-1, 1)]), (bot[(-1, -1)], bot[(1, 1)]), (bot[(1, -1)], bot[(-1, 1)])]
    solids = [strut(p, q, r) for p, q in segs]
    solids += [cq.Solid.makeSphere(r * 1.15, cq.Vector(*p)) for p in list(top.values()) + list(bot.values())]
    s = solids[0].fuse(*solids[1:]).clean()
    return cq.Workplane("XY").add(s)

shape = truss_wedge(D["L"], D["W"], D["t_small"], D["t_big"], D["strut"])
part = Part(
    slug=SLUG, name="4WEB Medical osteotomy truss wedge (mid-size, open truss, AM Ti-6Al-4V ELI)",
    catalog_id=SLUG, material="Ti-6Al-4V ELI", process="LPBF (additive manufacturing; process not named)", grade="D",
    grade_reason="the sources give no dimensions; the envelope is a typical size for this kind of implant and the shape a plausible one",
    sources=S, dims=d,
    plausible=["open truss layout: edge rails, corner posts, X-bracing", "strut diameter", "footprint and thickness"],
    pins_down=["Ti-6Al-4V ELI (ASTM F136), additively manufactured, open-truss wedge in three footprints (S1, S2)"],
    still_guessed=["all dimensions and the truss geometry"],
    min_wall=1.5, min_hole=3.0, section_axis="y",
    method="Eight edge rails, four corner posts and diagonal bracing built from cylinders between the corners of a wedge-shaped envelope, fused.",
    print_note="Fits FT-1 at full size lying on its side (20 x 18 x 10 mm).",
    section_suggestion="The whole wedge, on its side.",
    role="Packed with bone graft and tapped into an opening-wedge cut in the foot (for example a calcaneal Evans osteotomy), it holds the opening while the bone heals; graft flows through the open truss.",
    view=(1, -1.3, 0.9),
)
medlib.finish_implant(part, shape, HERE, lattice=None, field_meta=medlib.field_meta(SLUG))
