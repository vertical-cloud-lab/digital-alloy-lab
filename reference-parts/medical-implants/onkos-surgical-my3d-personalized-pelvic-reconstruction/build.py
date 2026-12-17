"""Onkos Surgical My3D personalized pelvic reconstruction (additive titanium, FDA 510(k) K212815).
Reconstruction for issue 579 (grade D): a patient-specific implant with no published dimensions. A generic 54 mm cup with
three screwed flanges (iliac, ischial, pubic) stands in. The lattice numbers are typical medians for patient-specific cups
from S2's anonymized comparison, not this maker's.
Run with the CadQuery env: python build.py (or python ../_lib/runbuild.py .)
"""
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
from refpart import Dim, Part  # noqa: E402
import medlib  # noqa: E402
import cadquery as cq  # noqa: E402

SLUG = HERE.name
S = medlib.sources_from_catalog(SLUG, used_for={'S1': 'personalized additive pelvic reconstruction: flanged cup fixed by screws',
 'S2': 'typical porous-layer values of patient-specific cups (anonymized; est.)'})
d = {
    'od': Dim(54.0, 'est.: generic cup size; the implant is patient specific', '+-8'),
    'wall': Dim(4.0, 'est.: solid cup wall of a custom flanged cup', '+-1'),
    'flange_t': Dim(3.0, 'est.: flange plate thickness', '+-1'),
    'iliac_h': Dim(38.0, 'est.: iliac flange height above the rim, patient specific', '+-15'),
    'ischial_h': Dim(26.0, 'est.: ischial flange height, patient specific', '+-10'),
    'pubic_h': Dim(20.0, 'est.: pubic flange height, patient specific', '+-10'),
    'hole_d': Dim(4.5, 'est.: flange screws, 3.5-4.5 mm class', '+-0.5'),
    'apex_hole_d': Dim(0.0, 'est.: no apical hole modeled', 'n/a'),
    'rim_band': Dim(5.0, 'est.: liner taper seat at the rim', '+-2'),
    'rim_taper': Dim(9.0, 'est.: liner taper half-angle', '+-3', unit='deg'),
    'n_scallops': Dim(0, 'est.: none modeled', '+-4', unit='count'),
}
D = {k: float(v.value) for k, v in d.items()}

R, Ri = D["od"] / 2.0, D["od"] / 2.0 - D["wall"]
shape = medlib.acetabular_shell(D["od"], D["wall"], n_holes=0, apex_hole_d=D["apex_hole_d"], rim_band=D["rim_band"],
                                rim_taper_deg=D["rim_taper"], n_scallops=int(D["n_scallops"]))
FLANGES = [(90, 75, D['iliac_h'], D['flange_t'], 25, [(14, -22), (14, 0), (14, 22), (28, -10), (28, 10)]), (270, 45, D['ischial_h'], D['flange_t'], 20, [(12, -8), (12, 8), (20, 0)]), (0, 35, D['pubic_h'], D['flange_t'], 20, [(10, -6), (10, 6)])]
HOLES = [(60, 150)]  # (polar deg from the pole, azimuth deg), est.
for pol, az in HOLES:
    p, a = math.radians(pol), math.radians(az)
    u = np.array([math.sin(p) * math.cos(a), math.sin(p) * math.sin(a), -math.cos(p)])
    shape = shape.cut(medlib.wp(medlib.cyl_between(u * (Ri - 3), u * (R + 3), D["hole_d"] / 2)))

# three flanges as sectors of a cylindrical sleeve around the cup axis, flared outward, with radial screw holes
def flange(az_c, span, height, t, flare_deg, holes):
    ro = R + t
    ring = cq.Workplane("XY").circle(ro).circle(R - 0.5).extrude(height + 6).translate((0, 0, -6))
    a0, a1 = math.radians(az_c - span / 2), math.radians(az_c + span / 2)
    big = 3 * ro
    pts = [(0, 0), (big * math.cos(a0), big * math.sin(a0)), (big * math.cos(az_c * math.pi / 180), big * math.sin(az_c * math.pi / 180)),
           (big * math.cos(a1), big * math.sin(a1))]
    sector = cq.Workplane("XY").polyline(pts).close().extrude(height + 6).translate((0, 0, -6))
    f = ring.intersect(sector)
    # bend: tilt the flange outward about a tangent axis at the rim
    ax = (R * math.cos(math.radians(az_c)), R * math.sin(math.radians(az_c)), 0)
    tang = (-math.sin(math.radians(az_c)), math.cos(math.radians(az_c)), 0)
    for (zh, daz) in holes:
        a = math.radians(az_c + daz)
        u = np.array([math.cos(a), math.sin(a), 0.0])
        z = zh
        c0 = u * (R - 6) + np.array([0, 0, z])
        c1 = u * (R + t + 8) + np.array([0, 0, z])
        f = f.cut(medlib.wp(medlib.cyl_between(c0, c1, D["hole_d"] / 2)))
    f = f.rotate(ax, (ax[0] + tang[0], ax[1] + tang[1], 0), -flare_deg)
    return f

for (azc, span, h, t, fl, hs) in FLANGES:
    shape = shape.union(flange(azc, span, h, t, fl, hs))
lat = medlib.Lattice('voronoi', {'pore_um': (1300, 'S2 typical median (est., not this device)'), 'porosity_pct': (60, 'S2 typical median (est.)'), 'porous_layer_mm': (1.2, 'S2 typical median (est.)')}, 'est.: S2 says five of six makers use TPMS, one stochastic; the cell for this device is unknown', coupon={'shape': 'cylinder', 'dia': 10.0, 'height': 5.2, 'base': 4.0})
part = Part(
    slug=SLUG,
    name='Onkos Surgical My3D personalized pelvic reconstruction, generic 54 mm flanged cup (additive titanium, K212815)',
    catalog_id=SLUG, material='Ti-6Al-4V', process='powder bed fusion (AM)', grade='D',
    grade_reason='patient-specific; no dimensions are published, so the cup and flanges are a generic model',
    sources=S, dims=d,
    plausible=['flange outlines, heights and angles (patient specific)', 'screw-hole positions', 'rim and cup wall'],
    pins_down=['flanged cup fixed with screws (S1)'],
    still_guessed=['flange geometry', 'cup wall', 'hole positions'],
    min_wall=1.0, min_hole=1.0, section_axis='y',
    method='Hemispherical cup with three flanges (iliac, ischial, pubic) as sectors of a flared sleeve, each with screw holes; all flange numbers are estimates for a generic case.',
    print_note="The implant does not fit FT-1 at full size. Print the cup's polar cap as a full-size section (`print/pole-cap-36mm.stl`) or the whole part at 50 % scale.",
    section_suggestion="the cup's polar cap inside a 35.8 mm circle fits D40 at full size",
    role='A patient-matched cup with flanges that bridge a large pelvic defect: the cup replaces the acetabulum and the iliac, ischial and pubic flanges are screwed to the remaining pelvic bone, carrying a liner for the femoral head.',
    view=(1, -1, 1.1),
)

medlib.finish_implant(part, shape, HERE, lattice=lat, field_meta=medlib.field_meta(SLUG))
