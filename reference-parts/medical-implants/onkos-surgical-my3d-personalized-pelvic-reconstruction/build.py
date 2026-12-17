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
    'iliac_len': Dim(40.0, 'est.: iliac flange length beyond the rim, patient specific', '+-15'),
    'iliac_w': Dim(26.0, 'est.: iliac flange width', '+-8'),
    'ischial_len': Dim(26.0, 'est.: ischial flange length beyond the rim, patient specific', '+-10'),
    'ischial_w': Dim(18.0, 'est.: ischial flange width', '+-6'),
    'pubic_len': Dim(20.0, 'est.: pubic flange length beyond the rim, patient specific', '+-10'),
    'pubic_w': Dim(14.0, 'est.: pubic flange width', '+-5'),
    'flange_tilt': Dim(25.0, 'est.: the flanges slope back from the opening plane to lie on the bone around the acetabulum', '+-15', unit='deg'),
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
# (azimuth deg, length beyond the rim, width, screw holes as (distance beyond the rim, sideways offset)), est.:
# opening plane z = 0 faces the joint; +y is superior (ilium), the ischium is posterior-inferior, the pubis anterior-inferior
FLANGES = [(100, D['iliac_len'], D['iliac_w'], [(9, -7), (9, 7), (21, -7), (21, 7), (33, 0)]),
           (230, D['ischial_len'], D['ischial_w'], [(8, -4.5), (8, 4.5), (19, 0)]),
           (320, D['pubic_len'], D['pubic_w'], [(7, 0), (15, 0)])]
HOLES = [(60, 150)]  # (polar deg from the pole, azimuth deg), est.
for pol, az in HOLES:
    p, a = math.radians(pol), math.radians(az)
    u = np.array([math.sin(p) * math.cos(a), math.sin(p) * math.sin(a), -math.cos(p)])
    shape = shape.cut(medlib.wp(medlib.cyl_between(u * (Ri - 3), u * (R + 3), D["hole_d"] / 2)))

# each flange is a flat plate in the opening plane, rooted 3 mm into the cup wall, with a rounded outer end; it is then
# tilted back (toward the dome) about the rim tangent so that it would lie on the bone around the acetabulum
def flange(az_c, length, width, holes):
    t, x0 = D["flange_t"], R - 3.0
    x_end = R + length - width / 2.0
    plate = (cq.Workplane("XY").center((x0 + x_end) / 2.0, 0).rect(x_end - x0, width).extrude(-t)
             .union(cq.Workplane("XY").center(x_end, 0).circle(width / 2.0).extrude(-t)))
    for (dr, dy) in holes:
        plate = plate.cut(cq.Workplane("XY").workplane(offset=-t - 1).center(R + dr, dy).circle(D["hole_d"] / 2).extrude(t + 2))
    plate = plate.rotate((x0, 0, 0), (x0, 1, 0), D["flange_tilt"])
    return plate.rotate((0, 0, 0), (0, 0, 1), az_c)

for (azc, length, width, hs) in FLANGES:
    shape = shape.union(flange(azc, length, width, hs))
# re-cut the cup's cavity after the flanges are added: each flange root, tilted about its top inner edge, would
# otherwise poke about 0.4 mm into the liner's taper seat just below the rim; the cavity is the inner sphere plus the
# same taper-seat cone that medlib.acetabular_shell cuts (Ri - 0.4 at rim_band below the rim, widening at rim_taper)
r_seat = Ri + D["rim_band"] * math.tan(math.radians(D["rim_taper"]))
cavity = cq.Workplane("XY").sphere(Ri).union(medlib.wp(cq.Solid.makeCone(
    Ri - 0.4, r_seat, D["rim_band"] + 0.01, cq.Vector(0, 0, -D["rim_band"]), cq.Vector(0, 0, 1))))
shape = shape.cut(cavity)
lat = medlib.Lattice('voronoi', {'pore_um': (1300, 'S2 typical median (est., not this device)'), 'porosity_pct': (60, 'S2 typical median (est.)'), 'porous_layer_mm': (1.2, 'S2 typical median (est.)')}, 'est.: S2 says five of six makers use TPMS, one stochastic; the cell for this device is unknown', coupon={'shape': 'cylinder', 'dia': 10.0, 'height': 5.2, 'base': 4.0})
part = Part(
    slug=SLUG,
    name='Onkos Surgical My3D personalized pelvic reconstruction, generic 54 mm flanged cup (additive titanium, K212815)',
    catalog_id=SLUG, material='Ti-6Al-4V', process='powder bed fusion (AM)', grade='D',
    grade_reason='patient-specific; no dimensions are published, so the cup and flanges are a generic model',
    sources=S, dims=d,
    plausible=['flange outlines, lengths and angles (patient specific)', 'screw-hole positions', 'rim and cup wall'],
    pins_down=['flanged cup fixed with screws (S1)'],
    still_guessed=['flange geometry', 'cup wall', 'hole positions'],
    min_wall=1.0, min_hole=1.0, section_axis='y',
    method='Hemispherical cup with three flat flanges (iliac, ischial, pubic) that run outward from the rim and slope back from the opening plane by an estimated 25 degrees, as if lying on the bone around the acetabulum, each with screw holes; all flange numbers are estimates for a generic case.',
    print_note="The implant (72 x 103 mm across the flanges, 27 mm deep) does not fit FT-1 at full size: the cup alone is 27 mm deep, taller than FT-1's 11-15 mm build height in every orientation. Print the cup's polar cap as a full-size section (`print/pole-cap-36mm.stl`) or the whole part at 0.40x on T3.",
    section_suggestion="the cup's polar cap inside a 35.8 mm circle fits D40 at full size",
    role='A patient-matched cup with flanges that bridge a large pelvic defect: the cup replaces the acetabulum and the iliac, ischial and pubic flanges are screwed to the remaining pelvic bone, carrying a liner for the femoral head.',
    view=(1, -1, 1.1),
)

medlib.finish_implant(part, shape, HERE, lattice=lat, field_meta=medlib.field_meta(SLUG))
