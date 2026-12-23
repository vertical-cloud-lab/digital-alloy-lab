"""Additively manufactured porous tantalum acetabular cup (SLM, pure Ta >99.95 wt%), Dalian 2024.
Reconstruction for issue 579 (grade D): S1 states the powder and the SLM parameters (30 um layers, 65 um hatch,
260 W) but not the cup dimensions or pore size; a typical 50 mm cup is modeled and no lattice is solved.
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
S = medlib.sources_from_catalog(SLUG, used_for={'S1': 'pure tantalum powder 15-53 um, SLM 30 um layers, 65 um hatch, 260 W; porous cup'})
d = {
    'od': Dim(50.0, 'est.: typical adult cup; the paper does not give the cup dimensions', '+-8'),
    'wall': Dim(5.0, 'est.: porous tantalum cups are typically 4-6 mm', '+-1.5'),
    'n_holes': Dim(2, 'est.: two screw holes', '+-1', unit='count'),
    'layer_um': Dim(30, 'S1 (stated SLM layer thickness)', 'exact', unit='um'),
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
HOLES = [(35, 90), (35, 140)]  # (polar deg from the pole, azimuth deg), est.
for pol, az in HOLES:
    p, a = math.radians(pol), math.radians(az)
    u = np.array([math.sin(p) * math.cos(a), math.sin(p) * math.sin(a), -math.cos(p)])
    shape = shape.cut(medlib.wp(medlib.cyl_between(u * (Ri - 3), u * (R + 3), D["hole_d"] / 2)))
lat = None
part = Part(
    slug=SLUG,
    name='Additively manufactured porous tantalum acetabular cup, 50 mm (SLM, Dalian 2024)',
    catalog_id=SLUG, material='Ta', process='SLM (LPBF), 30 um layers', grade='D',
    grade_reason='only the process parameters are stated (S1); the cup envelope is typical of the class',
    sources=S, dims=d,
    plausible=['50 mm OD, 5 mm wall, two holes'],
    pins_down=['pure Ta powder, SLM 30 um layers, 65 um hatch, 260 W (S1)'],
    still_guessed=['every dimension', 'pore size'],
    min_wall=1.0, min_hole=1.0, section_axis='y',
    method='Typical hemispherical cup (estimates); the process settings come from S1.',
    print_note='The cup does not fit FT-1 at full size. Print the polar cap as a full-size section (`print/pole-cap-36mm.stl`). Print in a stand-in metal or resin; tantalum is not available on FT-1.',
    section_suggestion='the polar cap inside a 35.8 mm circle, 15 mm tall, fits D40 at full size',
    role='A porous tantalum acetabular cup for a total hip: press-fit into the acetabulum, bone grows into its porous wall, and it carries the liner for the femoral head.',
    view=(1, -1, 0.9),
)

medlib.finish_implant(part, shape, HERE, lattice=lat, field_meta=medlib.field_meta(SLUG))
