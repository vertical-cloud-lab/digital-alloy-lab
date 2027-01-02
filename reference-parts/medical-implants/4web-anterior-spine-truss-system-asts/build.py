"""4WEB Medical Anterior Spine Truss System (ASTS) stand-alone anterior lumbar truss cage (additively manufactured Ti-6Al-4V).
Material Ti-6Al-4V; 4WEB additive manufacturing process (powder bed type not named); FDA 510(k) K233966 and earlier (K170851).
Reconstruction for issue 579 (grade B): the 21 x 32 mm footprint and the 8 / 10.5 / 5.9 mm anterior / center / posterior heights are stated (S2); the strut layout and strut diameter are estimated.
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
S = medlib.sources_from_catalog(SLUG, used_for={'S1': '510(k) summary: Ti-6Al-4V, additive manufacturing', 'S2': 'brochure size table: footprint, heights, lordosis, graft volume', 'S4': 'ovine study: strut diameters 0.75-1.5 mm'})
d = {
    'L': Dim(32.0, 'S2 brochure (stated; ASTS SM)', 'exact'),
    'W': Dim(21.0, 'S2 brochure (stated)', 'exact'),
    'h_ant': Dim(8.0, 'S2 brochure (stated anterior height)', 'exact'),
    'h_mid': Dim(10.5, 'S2 brochure (stated center height)', 'exact'),
    'h_post': Dim(5.9, 'S2 brochure (stated posterior height)', 'exact'),
    'lordosis': Dim(6.0, 'S2 brochure (stated)', 'exact', unit="deg"),
    'strut_d': Dim(1.1, 'est.: midpoint of the 0.75-1.5 mm strut range of the S4 ovine study; production strut not published', '+-0.3'),
    'rim_w': Dim(1.2, 'est.: thin solid endplate rim', '+-0.4'),
    'rim_t': Dim(0.8, 'est.', '+-0.3'),
    'corner_r': Dim(4.0, 'est.', '+-1.5'),
    'spacing': Dim(9.0, 'est.: node spacing of the perimeter truss', '+-2'),
}
D = {k: float(v.value) for k, v in d.items()}
def truss_cage(L, W, h_ant, h_post, h_mid, strut_d, rim_w=1.2, rim_t=0.8, corner_r=4.0, inset=1.0, spacing=9.0):
    """Open truss interbody frame: x along L, y along W (anterior +y). Top and bottom faces are domed in y
    (h_post at -y, h_ant at +y, h_mid at y = 0). Thin solid rim at each endplate, vertical posts and zigzag
    diagonals around the perimeter, and cross braces over the graft volume."""
    def htot(y):
        lin = h_post + (h_ant - h_post) * (y + W / 2) / W
        lin_mid = (h_post + h_ant) / 2
        return lin + (h_mid - lin_mid) * (1 - (2 * y / W) ** 2)
    ys = [-W / 2 + W * i / 24 for i in range(25)]
    prof = [(y, htot(y) / 2) for y in ys] + [(y, -htot(y) / 2) for y in reversed(ys)]
    prof_s = cq.Workplane("YZ").polyline(prof).close().extrude(L / 2 + 1, both=True)
    outline = cq.Workplane("XY").box(L, W, 40).edges("|Z").fillet(corner_r)
    env = outline.intersect(prof_s)
    inner = cq.Workplane("XY").box(L - 2 * rim_w, W - 2 * rim_w, 40).edges("|Z").fillet(corner_r - rim_w)
    ring = outline.cut(inner)
    top_band = env.cut(env.translate((0, 0, -rim_t)))
    bot_band = env.cut(env.translate((0, 0, rim_t)))
    body = ring.intersect(top_band.union(bot_band))
    # perimeter nodes
    xa, ya = L / 2 - inset - rim_w / 2, W / 2 - inset - rim_w / 2
    nx = max(2, round(2 * xa / spacing))
    ny = max(2, round(2 * ya / spacing))
    nodes = []
    nodes += [(-xa + 2 * xa * i / nx, -ya) for i in range(nx)]
    nodes += [(xa, -ya + 2 * ya * i / ny) for i in range(ny)]
    nodes += [(xa - 2 * xa * i / nx, ya) for i in range(nx)]
    nodes += [(-xa, ya - 2 * ya * i / ny) for i in range(ny)]
    def zt(y):
        return htot(y) / 2 - 0.35
    r = strut_d / 2
    struts = []
    def add(p, q):
        struts.append(medlib.cyl_between(p, q, r))
    n = len(nodes)
    for k, (x, y) in enumerate(nodes):
        add((x, y, -zt(y)), (x, y, zt(y)))
        x2, y2 = nodes[(k + 1) % n]
        add((x, y, zt(y)), (x2, y2, zt(y2)))      # top rim strut
        add((x, y, -zt(y)), (x2, y2, -zt(y2)))    # bottom rim strut
        if k % 2 == 0:
            add((x, y, zt(y)), (x2, y2, -zt(y2)))
        else:
            add((x, y, -zt(y)), (x2, y2, zt(y2)))
    # cross braces over the graft volume: front-to-back diagonals in each x column
    for i in range(nx + 1):
        x = -xa + 2 * xa * i / nx
        add((x, -ya, zt(-ya)), (x, ya, -zt(ya)))
        add((x, -ya, -zt(-ya)), (x, ya, zt(ya)))
    for s_ in struts:
        body = body.union(medlib.wp(s_))
    return body.intersect(env)

cage = truss_cage(D["L"], D["W"], D["h_ant"], D["h_post"], D["h_mid"], D["strut_d"], D["rim_w"], D["rim_t"], D["corner_r"],
                  spacing=D["spacing"])
lat = None
part = Part(
    slug=SLUG, name='4WEB ASTS anterior truss cage, 21 x 32 mm, 8 mm anterior height, 6 deg (AM Ti-6Al-4V)',
    catalog_id=SLUG, material='Ti-6Al-4V', process='4WEB additive manufacturing process (powder bed type not stated)', grade='B',
    grade_reason='the 21 x 32 mm footprint and the 8 / 10.5 / 5.9 mm anterior / center / posterior heights are stated (S2); the strut layout and strut diameter are estimated.',
    sources=S, dims=d,
    plausible=['perimeter posts, zigzag diagonals and front-to-back cross braces (the real truss topology is not public)', 'thin solid endplate rims', 'biconvex dome of both faces (the stated center height is above both end heights)'],
    pins_down=['32 x 21 mm footprint', 'anterior 8, center 10.5, posterior 5.9 mm heights, 6 deg lordosis (S2)'],
    still_guessed=['strut diameter and layout', 'rim width', 'whether the bottom face is domed like the top'],
    min_wall=0.8, min_hole=3.0, section_axis='x',
    method='Rounded-rectangle outline cut by a domed height profile in y; a thin solid rim at each endplate; cylinders between perimeter nodes (posts, rim struts, zigzag diagonals) and cross braces over the graft volume.',
    print_note="Fits FT-1 at full size (32 x 21 mm, about 10.5 mm tall). Strut diameter near 1.1 mm is near the printer's limit; print flat on the T3 plate and check strut bridging.",
    section_suggestion='Full part fits FT-1; print whole.',
    role='Stand-alone anterior lumbar interbody cage placed from the front into the disc space; the open truss carries load and holds bone graft while the vertebrae fuse.', view=(1, -1.3, 0.9),
)
medlib.finish_implant(part, cage, HERE, lattice=lat, field_meta=medlib.field_meta(SLUG))
