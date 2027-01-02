"""Smith+Nephew REDAPT CONCELOC porous acetabular shell (additive Ti-6Al-4V, FDA 510(k) K181366).
Reconstruction for issue 579 (grade B): the shell is fully porous; GUDID states the 56 mm size of the modeled REDAPT
fully porous shell (S4, 71354233). The wall and hole layout are estimates. Lattice: S3's marketing pore range (228-633 um, midpoint 430 um) and about 80 % porosity.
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
import refpart  # noqa: E402
import cadquery as cq  # noqa: E402

SLUG = HERE.name
S = medlib.sources_from_catalog(SLUG, used_for={'S1': 'Ti-6Al-4V additive shell',
 'S2': 'augments (not modeled)',
 'S3': 'CONCELOC fully randomized structure, pore 228-633 um, porosity about 80 %'},
    extra=(refpart.Source('S4', 'GUDID record 71354233: REDAPT FULLY POROUS SHELL 56MM', 'US FDA (GUDID, via openFDA)', '2026-12',
                          'https://api.fda.gov/device/udi.json?search=version_or_model_number:%2271354233%22', 'US-gov public record', 'the 56 mm outer diameter of the modeled shell'),))
d = {
    'od': Dim(56.0, 'S4 GUDID 71354233 (stated: REDAPT FULLY POROUS SHELL 56MM)', 'exact'),
    'wall': Dim(4.5, 'est.: fully porous wall, thicker than a 1.5 mm layer on a solid shell is not expected', '+-1.2'),
    'n_holes': Dim(8, 'est.: multi-hole shell', '+-4', unit='count'),
    'hole_d': Dim(6.9, 'est.: clearance for 6.5 mm bone screws', '+-0.3'),
    'apex_hole_d': Dim(6.0, 'est.: apical hole for the introducer, typical of the cup family', '+-1.5'),
    'rim_band': Dim(5.0, 'est.: liner taper seat at the rim', '+-2'),
    'rim_taper': Dim(9.0, 'est.: liner taper half-angle', '+-3', unit='deg'),
    'n_scallops': Dim(0, 'est.: none modeled', '+-4', unit='count'),
}
D = {k: float(v.value) for k, v in d.items()}

R, Ri = D["od"] / 2.0, D["od"] / 2.0 - D["wall"]
shape = medlib.acetabular_shell(D["od"], D["wall"], n_holes=0, apex_hole_d=D["apex_hole_d"], rim_band=D["rim_band"],
                                rim_taper_deg=D["rim_taper"], n_scallops=int(D["n_scallops"]))
HOLES = [(30, 60), (30, 100), (30, 140), (30, 180), (30, 220), (55, 80), (55, 160), (55, 240)]  # (polar deg from the pole, azimuth deg), est.
for pol, az in HOLES:
    p, a = math.radians(pol), math.radians(az)
    u = np.array([math.sin(p) * math.cos(a), math.sin(p) * math.sin(a), -math.cos(p)])
    shape = shape.cut(medlib.wp(medlib.cyl_between(u * (Ri - 3), u * (R + 3), D["hole_d"] / 2)))
lat = medlib.Lattice('voronoi', {'pore_um': (430, 'S3 (range 228-633 um, midpoint, est.)'), 'porosity_pct': (80, 'S3 (marketing)')}, 'S3: fully randomized structure; a periodic Voronoi foam stands in')
part = Part(
    slug=SLUG,
    name='Smith+Nephew REDAPT CONCELOC porous acetabular shell, 56 mm (additive Ti-6Al-4V, K181366)',
    catalog_id=SLUG, material='Ti-6Al-4V', process='powder bed fusion (AM; process not named)', grade='B',
    grade_reason='the 56 mm outer diameter is stated in the GUDID record of the modeled shell (S4); wall and hole layout are estimates, lattice numbers are marketing values',
    sources=S, dims=d,
    plausible=['4.5 mm fully porous wall, eight holes', 'liner taper band'],
    pins_down=['56 mm OD (S4)', 'fully porous Ti-6Al-4V shell (S1)', 'pore range and 80 % porosity (S3)'],
    still_guessed=['wall thickness', 'hole layout'],
    min_wall=0.3, min_hole=0.43, section_axis='y',
    method='Hemispherical shell at the 56 mm OD stated in GUDID (S4), 4.5 mm wall (estimate); the wall is porous throughout so the coupon is fully porous.',
    print_note='The shell does not fit FT-1 at full size. Print the polar cap as a full-size section (`print/pole-cap-36mm.stl`) and the lattice coupon (`print/lattice-coupon.stl`) at full scale.',
    section_suggestion='the polar cap inside a 35.8 mm circle, 15 mm tall, fits D40 at full size',
    role='The cementless acetabular component of a total hip: it is pressed into the reamed acetabulum, held by bone ingrowth into its porous surface and optional screws, and carries the liner that the femoral head articulates in.',
    view=(1, -1, 0.9),
)

medlib.finish_implant(part, shape, HERE, lattice=lat, field_meta=medlib.field_meta(SLUG))
