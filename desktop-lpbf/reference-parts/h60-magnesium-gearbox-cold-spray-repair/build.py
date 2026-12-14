"""H-60 magnesium gearbox housing with a cold-spray repair. Grade D: curved-wall coupon with a repair pocket and deposit. Issue 430. Run with the CadQuery env: python build.py"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

IN = 25.4
S = [
    Source('S1', 'MP-AVT-373-19 cold spray', 'NATO STO', 'unknown',
           'https://www.sto.nato.int/publications/STO Meeting Proceedings/STO-MP-AVT-373/MP-AVT-373-19.pdf',
           'unknown, not opened (cited only)', 'reported (via search summary) cold-spray repair approvals for magnesium gearbox housings; no geometry'),
]
d = {
    'housing_radius': Dim(140.0, 'est.: curved gearbox housing wall region', '+-100 %', unit='mm', note=''),
    'arc_len': Dim(60.0, 'est.: width of the coupon along the arc', '+-50 %', unit='mm', note=''),
    'height': Dim(80.0, 'est.: axial height of the coupon', '+-50 %', unit='mm', note=''),
    'wall': Dim(6.0, 'est.: housing wall thickness', '+-50 %', unit='mm', note=''),
    'pocket_dia': Dim(26.0, 'est.: the corroded or worn area blended out before spraying', '+-60 %', unit='mm', note=''),
    'pocket_depth': Dim(1.5, 'est.: depth of blended-out damage (cold spray repairs are typically about 1-2 mm deep)', '+-60 %', unit='mm', note=''),
    'clear': Dim(0.2, 'est.: gap drawn between substrate and deposit so they print as separate solids', 'n/a', unit='mm', note=''),
}
v = lambda k: d[k].value
R, A, Hh, T = v("housing_radius"), v("arc_len"), v("height"), v("wall")
import math
ang = A / R
sect = cq.Workplane("XY").circle(R + T).circle(R).extrude(Hh)
wedge = (cq.Workplane("XY").polyline([(0, 0), (2 * (R + T) * math.cos(-ang / 2), 2 * (R + T) * math.sin(-ang / 2)),
         (2 * (R + T) * math.cos(ang / 2), 2 * (R + T) * math.sin(ang / 2))]).close().extrude(Hh))
sub = sect.intersect(wedge)
# worn pocket on the outer surface, center at mid-height, mid-arc (+X side)
pk = cq.Workplane("YZ").workplane(offset=R + T - v("pocket_depth")).center(0, Hh / 2).circle(v("pocket_dia") / 2).extrude(v("pocket_depth") + 2)
sub = sub.cut(pk)
# the cold-sprayed deposit: fills the pocket and stands 0.3 mm proud, as a separate solid
dep = (cq.Workplane("YZ").workplane(offset=R + T - v("pocket_depth") + v("clear")).center(0, Hh / 2).circle(v("pocket_dia") / 2 - v("clear")).extrude(v("pocket_depth") - v("clear") + 0.3))
SHAPE = cq.Workplane("XY").add(cq.Compound.makeCompound([sub.val(), dep.val()]))

part = Part(
    slug='h60-magnesium-gearbox-cold-spray-repair', sources=S, dims=d,
    name='H-60 magnesium gearbox housing, cold-spray repair region (coupon envelope)',
    catalog_id='h60-magnesium-gearbox-cold-spray-repair',
    material='Magnesium casting alloy (ZE41A assumed for H-60 transmission housings; not verified)',
    process='Cold spray (repair, not printed); the coupon could be LPBF-printed as a test substrate',
    grade='D',
    grade_reason='no geometry is published (S1 not opened); the coupon is an envelope for a patched housing wall.',
    plausible=['curved wall coupon with one circular repair pocket and its deposit (drawn as a separate solid)', 'all dimensions'],
    pins_down=['it is a cold-spray repair of a gearbox housing, not a new part'],
    still_guessed=['housing geometry, damage shape and depth, deposit material'],
    min_wall=6.0,
    min_hole=None,
    section_axis='y',
    view=(1, -1, 0.8),
    role='Cold-spray repair of corroded or worn magnesium gearbox housings on the H-60 helicopter family (S1, unverified); the feature is a patched area on a curved housing wall.',
    method='No geometry is published. The repaired feature is reconstructed as an envelope: a curved housing-wall coupon with a blended-out circular pocket and the cold-spray deposit in it. Sizes are guesses typical of a depot cold-spray repair.',
    section_suggestion='a 50 mm tall slice of the coupon through the repair patch at full size on the T3 plate',
    print_note='The coupon is about 60 x 80 x 7 mm, so on the T3 plate the best whole-part scale is about 0.8 (the 80 mm height lies along the 112 mm axis); at full size print a 50 mm tall slice of it, which includes the repair patch. Its value to FT-1 is as a **substrate for a cold-spray or LPBF repair-process test**, not as a likeness; the real housing and damage are not public.',
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.1, angtol=0.2)
