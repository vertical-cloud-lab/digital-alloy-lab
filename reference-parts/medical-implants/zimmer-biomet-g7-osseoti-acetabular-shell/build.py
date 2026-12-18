"""Zimmer Biomet G7 OsseoTi acetabular shell (additive Ti-6Al-4V, FDA 510(k) K140669).
Reconstruction for issue 579, grade B: the modeled size's outer diameter (54 mm, shell size F) is stated in its GUDID
record (S4, 110010245); the wall, porous layer and hole layout are estimates (the record does not say whether this
catalog number is the limited-hole or the multi-hole design; it is drawn multi-hole). The only sourced structure numbers
are the marketing pore size (475 um) and porosity (70 %) of OsseoTi (S2).
Run with the CadQuery env: python build.py (or python ../_lib/runbuild.py .)
"""
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
from refpart import Dim, Part, Source  # noqa: E402
import medlib  # noqa: E402
import cadquery as cq  # noqa: E402

SLUG = HERE.name
S = medlib.sources_from_catalog(SLUG, used_for={'S1': 'Ti-6Al-4V per ASTM F2924, limited-hole and multi-hole designs',
 'S2': 'OsseoTi pore 475 um, porosity 70 % (marketing)',
 'S3': 'later OsseoTi change: 1.5 mm layer (related device)'}, extra=(
    Source("S4", "GUDID record 110010245: G7 OsseoTi Acetabular Shell, 54MM SHELL SIZE F LINER SIZE", "US FDA (GUDID, via openFDA)", "2026-12",
           "https://api.fda.gov/device/udi.json?search=version_or_model_number:%22110010245%22",
           "US-gov public record", "outer diameter of the modeled size (54 mm shell, liner size F), filed under K140669; the record does not say whether 110010245 is the limited-hole or the multi-hole design (G7 OsseoTi shells are listed in two parallel 42-80 mm series, 110010239-258 and 110010259-278)"),
))
d = {
    'od': Dim(54.0, 'S4 GUDID 110010245 (stated: 54MM SHELL SIZE F LINER SIZE)', 'exact'),
    'wall': Dim(5.0, 'est.: comparable additive shells measure 5-6.4 mm overall (Trident II 4.96 mm, Delta TT 5.97 mm)', '+-1'),
    'porous_layer': Dim(1.5, 'est.: S3 gives 1.5 mm for the related OsseoTi sleeve layer; not for this shell', '+-0.7'),
    'n_holes': Dim(6, 'est.: multi-hole variant; count not published', '+-3', unit='count'),
    'hole_polar_in': Dim(28.0, 'est.: inner ring of three holes near the pole; layout not published', '+-8', unit='deg'),
    'hole_polar_out': Dim(55.0, 'est.: outer ring of three holes, offset 60 deg in azimuth from the inner ring, below the liner seat', '+-8', unit='deg'),
    'hole_d': Dim(6.9, 'est.: clearance for 6.5 mm bone screws', '+-0.3'),
    'apex_hole_d': Dim(6.0, 'est.: apical hole for the introducer, typical of the cup family', '+-1.5'),
    'rim_band': Dim(5.0, 'est.: liner taper seat at the rim', '+-2'),
    'rim_taper': Dim(9.0, 'est.: liner taper half-angle', '+-3', unit='deg'),
    'n_scallops': Dim(12, 'est.: anti-rotation scallops for the liner', '+-4', unit='count'),
}
D = {k: float(v.value) for k, v in d.items()}

R, Ri = D["od"] / 2.0, D["od"] / 2.0 - D["wall"]


def min_gap(holes, r_in, hole_d):
    """Smallest metal (mm) between two radial holes, measured along the inner surface (where it is narrowest)."""
    us = [np.array([math.sin(math.radians(p)) * math.cos(math.radians(a)), math.sin(math.radians(p)) * math.sin(math.radians(a)),
                    -math.cos(math.radians(p))]) for p, a in holes]
    alpha = math.asin(hole_d / 2.0 / r_in)  # angular radius of a hole at the inner surface
    return min(r_in * (math.acos(max(-1.0, min(1.0, float(us[i] @ us[j])))) - 2 * alpha)
               for i in range(len(us)) for j in range(i + 1, len(us)))


shape = medlib.acetabular_shell(D["od"], D["wall"], n_holes=0, apex_hole_d=D["apex_hole_d"], rim_band=D["rim_band"],
                                rim_taper_deg=D["rim_taper"], n_scallops=int(D["n_scallops"]))
# (polar deg from the pole, azimuth deg), est.: a multi-hole shell spreads its holes over the dome, here two rings of three
HOLES = [(D['hole_polar_in'], az) for az in (90, 210, 330)] + [(D['hole_polar_out'], az) for az in (30, 150, 270)]
GAP = min_gap(HOLES, Ri, D['hole_d'])
assert GAP >= 1.5, GAP
for pol, az in HOLES:
    p, a = math.radians(pol), math.radians(az)
    u = np.array([math.sin(p) * math.cos(a), math.sin(p) * math.sin(a), -math.cos(p)])
    shape = shape.cut(medlib.wp(medlib.cyl_between(u * (Ri - 3), u * (R + 3), D["hole_d"] / 2)))
lat = medlib.Lattice('voronoi', {'pore_um': (475, 'S2 (marketing, animal-study footnote)'), 'porosity_pct': (70, 'S2 (marketing)'), 'porous_layer_mm': (1.5, 'est.: S3, related sleeve')}, 'S2 describes a randomized (stochastic) CT-derived structure; a periodic Voronoi foam stands in', coupon={'shape': 'cylinder', 'dia': 10.0, 'height': 6.5, 'base': 5.0})
part = Part(
    slug=SLUG,
    name='Zimmer Biomet G7 OsseoTi acetabular shell 110010245, 54 mm (shell size F), drawn multi-hole (additive Ti-6Al-4V, K140669)',
    catalog_id=SLUG, material='Ti-6Al-4V', process='powder bed fusion (AM; 2014 summary names no energy source)', grade='B',
    grade_reason='the outer diameter of the modeled size (54 mm, shell size F) is stated in its GUDID record (S4, 110010245); the wall, porous layer and hole layout are estimates, and the lattice numbers are marketing values',
    sources=S, dims=d,
    plausible=['5 mm wall', 'six holes in two rings of three spread over the dome (the multi-hole layout is not published), at least 1.5 mm of metal between neighbors at the inner surface', 'liner taper band and scallops', 'porous layer drawn solid in the envelope'],
    pins_down=['OD 54 mm (S4 GUDID 110010245: 54MM SHELL SIZE F LINER SIZE)', 'Ti-6Al-4V (S1)', 'OsseoTi pore 475 um and porosity 70 % (S2, marketing)'],
    still_guessed=['wall, porous-layer thickness, rim band and liner taper', 'hole count and positions, and whether 110010245 is the limited-hole or the multi-hole design'],
    min_wall=0.3, min_hole=0.4, section_axis='y',
    method='Hemispherical shell at the 54 mm OD stated for 110010245 (S4), with a 5.0 mm wall and six radial holes in two rings of three (28 and 55 deg from the pole, the rings offset 60 deg), the wall and holes estimates for the class; the build checks that neighboring holes keep at least 1.5 mm of metal between them at the inner surface.',
    print_note='The shell does not fit FT-1 at full size. Print the polar cap as a full-size section (`print/pole-cap-36mm.stl`) and the lattice coupon (`print/lattice-coupon.stl`) at full scale.',
    section_suggestion='the polar cap inside a 35.8 mm circle, 15 mm tall, fits D40 at full size',
    role='The cementless acetabular component of a total hip: it is pressed into the reamed acetabulum, held by bone ingrowth into its porous surface and optional screws, and carries the liner that the femoral head articulates in.',
    view=(1, -1, 0.9),
)

medlib.finish_implant(part, shape, HERE, lattice=lat, field_meta=medlib.field_meta(SLUG))
