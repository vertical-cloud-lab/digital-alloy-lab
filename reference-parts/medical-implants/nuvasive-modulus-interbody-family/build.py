"""NuVasive Modulus ALIF interbody (additively manufactured Ti-6Al-4V ELI); the family also has XLIF and TLIF cages.
Material Ti-6Al-4V ELI (ASTM F3001); powder bed fusion, solid and porous structures built together; FDA 510(k) K172123 and related.
Reconstruction for issue 579 (grade B): one listed implant's stated size, GUDID record 1921022P2 "Modulus ALIF,
8x34x28mm 10 deg" (S6): 34 mm wide, 28 mm deep, 8 mm tall, 10 deg. The 8 mm is taken as the posterior height, since
the same series lists 6 mm at 30 deg over 28 mm (1921037P2), which only a posterior height allows. The D shape,
cavity, teeth and porous regions are typical for the class.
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
import refpart  # noqa: E402

SLUG = HERE.name
S = medlib.sources_from_catalog(
    SLUG, used_for={'S4': 'GUDID brand search: the number order (height x width x length) and the 6 mm, 30 deg size',
                    'S3': 'ALIF 510(k) summary', 'S1': 'powder bed fusion, Ti-6Al-4V ELI'},
    extra=(refpart.Source(
        'S6', 'GUDID record 1921022P2: Modulus ALIF, 8x34x28mm 10\u00b0 (sterile; K193593)', 'US FDA (GUDID, via openFDA)',
        '2026-12', 'https://api.fda.gov/device/udi.json?search=version_or_model_number:%221921022P2%22',
        'US-gov public record', 'width 34 mm, depth 28 mm, height 8 mm and 10 deg lordosis of the modeled size'),))
d = {
    'L': Dim(34.0, 'S6 GUDID 1921022P2 (stated: 34, the medial-lateral width; Modulus strings read height x width x '
                   'length, as the TLIF-A strings in S4 step 7-14 mm, then 9/11/14 mm, then 30/34/40 mm)', 'exact'),
    'W': Dim(28.0, 'S6 GUDID 1921022P2 (stated: 28, the anterior-posterior depth)', 'exact'),
    'H': Dim(8.0, 'S6 GUDID 1921022P2 (stated: 8 mm); taken as the posterior height, est.: S4 lists 6 mm at 30 deg '
                  'over the same 28 mm depth (1921037P2), impossible as an anterior or mean height', 'exact'),
    'lordosis': Dim(10.0, 'S6 GUDID 1921022P2 (stated: 10 deg)', 'exact', unit="deg"),
    'win_l': Dim(22.0, 'est.: large central vertical cavity', '+-4'),
    'win_w': Dim(14.0, 'est.', '+-3'),
    'tooth_pitch': Dim(1.6, 'est.: endplate teeth', '+-0.4'),
    'tooth_depth': Dim(0.6, 'est.', '+-0.2'),
    'inserter_d': Dim(5.0, 'est.: threaded inserter hole in the anterior face', '+-1'),
    'inserter_depth': Dim(5.0, 'est.: blind hole in the 5.5 mm anterior wall, stopping short of the cavity', '+-1.5'),
}
D = {k: float(v.value) for k, v in d.items()}
h_post = D["H"]                                                     # posterior (flat edge, -y)
h_ant = D["H"] + D["W"] * math.tan(math.radians(D["lordosis"]))    # anterior (arc apex, +y): 12.9 mm
cage = medlib.interbody_cage(
    'd-shape', D["L"], D["W"], h_post, h_ant, lord_axis='y',
    windows=[(0, 1.5, D["win_l"], D["win_w"], 4.0)],
    side_windows=[],
    tooth_pitch=D["tooth_pitch"], tooth_depth=D["tooth_depth"], inserter_d=0.0)
# the inserter hole is cut here: medlib's "+y" inserter tool sits outside the part (y 14-22 mm on a 28 mm deep cage)
cage = cage.cut(cq.Workplane("XZ").circle(D["inserter_d"] / 2).extrude(D["inserter_depth"] + 0.5)
                .translate((0, D["W"] / 2 + 0.5, 0)))
lat = None
part = Part(
    slug=SLUG, name='NuVasive Modulus ALIF, 34 x 28 mm, 8 mm posterior height, 10 deg (AM Ti-6Al-4V ELI, GUDID 1921022P2)',
    catalog_id=SLUG, material='Ti-6Al-4V ELI', process='powder bed fusion (AM; solid and porous structures built together)', grade='B',
    grade_reason='width, depth, height and lordosis are one listed implant\'s stated size (GUDID 1921022P2, S6); which '
                 'end the 8 mm height is measured at is inferred (posterior), and the shape and porous regions are '
                 'typical for the class.',
    sources=S, dims=d,
    plausible=['D-shaped outline', 'central cavity', 'teeth', 'inserter hole', 'porous surfaces drawn solid; pore size and porosity are not published'],
    pins_down=['34 x 28 mm footprint, 8 mm height and 10 deg (S6, GUDID 1921022P2)',
               'number order height x width x length (S4 strings)'],
    still_guessed=['8 mm as the posterior height (inferred from the 6 mm, 30 deg size)', 'outline shape', 'cavity',
                   'teeth', 'porous layers'],
    min_wall=1.0, min_hole=0.4, section_axis='x',
    method='D-shaped outline cut by a lordotic wedge from the stated 8 mm at the back to 12.9 mm at the front, '
           'central cavity, teeth and inserter hole.',
    print_note="{fit} Lying flat it is taller at the front than T3's 11 mm build height, and its footprint is wider across than D40 takes. A full-size slice of the lower part (posterior wall, cavity and teeth) fits T3.",
    section_suggestion='A full-size slice of the lower 10.8 mm (posterior wall, cavity and teeth) fits T3.',
    role='Anterior lumbar interbody spacer placed through the abdomen to hold disc height and graft until the vertebrae fuse.', view=(1, -1.3, 0.9),
)
medlib.finish_implant(part, cage, HERE, lattice=lat, field_meta=medlib.field_meta(SLUG))
