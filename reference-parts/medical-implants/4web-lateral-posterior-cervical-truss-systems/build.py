"""4WEB Medical Lateral / Posterior / Cervical Spine Truss Systems, lateral truss cage (additively manufactured Ti-6Al-4V).
Material Ti-6Al-4V; 4WEB additive manufacturing process; 510(k)s K171351 (posterior), K143258 and later (lateral, cervical).
Reconstruction for issue 579 (grade D): only an 18 x 40 mm lateral footprint is named (secondary press summary); heights, lordosis and the truss layout are typical for the class and not published here.
The GUDID records for the lateral truss implants (S6, for example LSTS-MD1814-50-SP) carry no description or size
fields, so they give no stated size; the model-number code is not published.
Run with the CadQuery env: python build.py (or python ../_lib/runbuild.py .)
"""
import math
import sys
from pathlib import Path

import cadquery as cq

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
from refpart import Dim, Part  # noqa: E402
import refpart  # noqa: E402
import medlib  # noqa: E402

SLUG = HERE.name
S = medlib.sources_from_catalog(SLUG, used_for={'S2': 'lateral truss 510(k) summary: Ti-6Al-4V, 4WEB additive manufacturing', 'S4': 'strut diameters of the truss study'}, extra=(
    refpart.Source("S6", "GUDID record LSTS-MD1814-50-SP (4WEB Medical lateral truss cage)", "US FDA (GUDID, via openFDA)",
                   "2026-12", "https://api.fda.gov/device/udi.json?search=version_or_model_number:%22LSTS-MD1814-50-SP%22",
                   "US-gov public record",
                   "confirms sterile metallic interbody cage records; no description or size is given, so no dimension is taken"),
))
d = {
    'L': Dim(40.0, 'press summary of a biomechanical comparison (secondary; est.)', '+-3'),
    'W': Dim(18.0, 'same (est.)', '+-2'),
    'h_ant': Dim(12.0, 'est.: typical lateral cage height', '+-3'),
    'lordosis': Dim(6.0, 'est.: typical lordotic lateral cage', '+-6', unit="deg"),
    'dome': Dim(1.0, 'est.: slight convexity as on the ASTS (see the ASTS reconstruction)', '+-1'),
    'strut_d': Dim(1.1, 'est.: 0.75-1.5 mm range of the S4 truss study', '+-0.3'),
    'rim_w': Dim(1.2, 'est.', '+-0.4'),
    'rim_t': Dim(0.8, 'est.', '+-0.3'),
    'corner_r': Dim(4.0, 'est.', '+-1.5'),
    'spacing': Dim(9.0, 'est.', '+-2'),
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

h_post = D["h_ant"] - D["W"] * math.tan(math.radians(D["lordosis"]))
h_mid = (D["h_ant"] + h_post) / 2 + D["dome"]
cage = truss_cage(D["L"], D["W"], D["h_ant"], h_post, h_mid, D["strut_d"], D["rim_w"], D["rim_t"], D["corner_r"],
                  spacing=D["spacing"])
lat = None
part = Part(
    slug=SLUG, name='4WEB lateral truss cage, 18 x 40 mm, 12 mm (est.), 6 deg (AM Ti-6Al-4V)',
    catalog_id=SLUG, material='Ti-6Al-4V', process='4WEB additive manufacturing process (powder bed type not stated)', grade='D',
    grade_reason='only an 18 x 40 mm lateral footprint is named (secondary press summary); heights, lordosis and the truss layout are typical for the class and not published here.',
    sources=S, dims=d,
    plausible=['whole truss layout (taken from the ASTS reconstruction)', 'height and lordosis', 'endplate rims'],
    pins_down=['18 x 40 mm footprint is named in a secondary source (est.)', 'open-truss construction in Ti-6Al-4V'],
    still_guessed=['heights', 'lordosis', 'strut diameter and layout', 'footprint (GUDID gives no sizes, S6)'],
    min_wall=0.8, min_hole=3.0, section_axis='x',
    method='Same open-truss construction as the ASTS reconstruction at the 18 x 40 mm footprint.',
    print_note='40 x 18 x 12.3 mm: 1.3 mm too tall for T3 (11 mm build height) at full size, and at 41.5 mm across too wide '
               'for a D40 plate. Print at 0.89x on T3, or the full-size piece lower-11mm (the lower 10.9 mm of the cage, '
               '40 x 18 mm, on a T3 plate). Strut diameter 1.1 mm.',
    section_suggestion='lower-11mm: the lower 10.9 mm of the cage at full size (40 x 18 x 10.8 mm) on a T3 plate; or a 20 mm '
                       'half-length (20 x 18 x 12.3 mm) on a D40 plate.',
    role='Lateral (and, in smaller sizes, posterior and cervical) truss interbody cage that spans the disc space and carries load while bone grows through the open truss.', view=(1, -1.3, 0.9),
)
medlib.finish_implant(part, cage, HERE, lattice=lat, field_meta=medlib.field_meta(SLUG))
