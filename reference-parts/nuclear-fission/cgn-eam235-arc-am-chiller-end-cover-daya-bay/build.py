"""Chiller end cover (head) of the compressed-air production system refrigeration unit (China General Nuclear Power Group (CGN) [S1]). Issue 576 (nuclear fission reference parts). Run: python build.py (CadQuery env)."""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import nf_common  # noqa: E402
refpart = nf_common.setup()
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source('S1', 'CGN: metal 3D-printed chiller end cover completes engineering demonstration application at Daya Bay NPP (Chinese)', 'National Business Daily (nbd.com.cn), from CGN information', '2018-02-12',
           'https://www.nbd.com.cn/articles/2018-02-12/1192392.html',
           'copyrighted, cited only', 'part, EAM235 alloy, electric-melting AM, reason (obsolete imported spare), demonstration at Daya Bay'),
]
d = {
    'end_cover_outer_diameter': Dim(500, 'est.: typical shell-and-tube chiller head for a plant compressed-air refrigeration dryer', '+-250', unit='mm', note='end cover outer (flange) diameter'),
    'wall_thickness': Dim(12, 'est.: low-pressure water head', '+-6', unit='mm', note='wall thickness'),
}
v = lambda k: float(d[k].value)

MAT = 'EAM235 alloy (C-Si-Mn-Cr-Ni-Mo-Cu steel; 7.85 g/cm3 of steel used)'
refpart.DENSITY.setdefault(MAT, 7.85)
# CGN publishes only the part type and alloy (S1): a generic two-pass water head (end cover) of a shell-and-tube chiller
d.update({
    'box_id': Dim(400.0, 'est.: water box bore inside the bolted flange ring', '+-200', note='water box inner diameter'),
    'box_depth': Dim(130.0, 'est.: water box depth for two-pass flow with DN100 nozzles', '+-60', note='water box depth (flange face to end)'),
    'flange_t': Dim(25.0, 'est.: bolted flange ring for a low-pressure water head', '+-10', note='flange thickness'),
    'bolt_pcd': Dim(465.0, 'est.: bolt circle in the flange ring', '+-30', note='bolt circle'),
    'bolt_n': Dim(16, 'est.', '+-6', unit='count', note='bolt count'),
    'bolt_hole': Dim(22.0, 'est.: clearance for M20 bolts', '+-4', note='bolt hole'),
    'rib_t': Dim(12.0, 'est.: pass-partition rib, same as the wall', '+-6', note='pass-partition rib thickness'),
    'nozzle_od': Dim(114.3, 'est.: DN100 (NPS 4) water nozzles', '+-40', note='nozzle outer diameter'),
    'nozzle_wall': Dim(6.0, 'est.: NPS 4 schedule 40 wall (6.0 mm)', '+-2', note='nozzle wall'),
    'nozzle_len': Dim(100.0, 'est.: nozzle stub length beyond the end', '+-40', note='nozzle length'),
    'nozzle_x': Dim(100.0, 'est.: one nozzle on each side of the partition rib', '+-30', note='nozzle offset from the axis'),
})

# ---- geometry ----
t = v('wall_thickness')
Rb = v('box_id') / 2.0
H = v('box_depth')
body = cq.Workplane("XY").circle(v('end_cover_outer_diameter') / 2.0).circle(Rb).extrude(v('flange_t'))
body = body.cut(cq.Workplane("XY").workplane(offset=-1).polarArray(v('bolt_pcd') / 2.0, 180.0 / v('bolt_n'), 360, int(v('bolt_n')))
                .circle(v('bolt_hole') / 2.0).extrude(v('flange_t') + 2))
body = body.union(cq.Workplane("XY").circle(Rb + t).circle(Rb).extrude(H))
body = body.union(cq.Workplane("XY").workplane(offset=H).circle(Rb + t).extrude(t))
body = body.union(cq.Workplane("XY").box(2 * Rb + 1, v('rib_t'), H + 0.5, centered=(True, True, False)))
xn, Rn = v('nozzle_x'), v('nozzle_od') / 2.0
body = body.union(cq.Workplane("XY").workplane(offset=H + t - 0.01).pushPoints([(xn, 0), (-xn, 0)]).circle(Rn).extrude(v('nozzle_len') + 0.01))
body = body.cut(cq.Workplane("XY").workplane(offset=H - 1).pushPoints([(xn, 0), (-xn, 0)]).circle(Rn - v('nozzle_wall')).extrude(t + v('nozzle_len') + 2))
SHAPE = cq.Workplane("XY").add(body.val())
print('mass check: %.0f kg' % (SHAPE.val().Volume() / 1e6 * 7.85))

part = Part(
    slug='cgn-eam235-arc-am-chiller-end-cover-daya-bay', sources=S, dims=d,
    name='Chiller end cover (head) of the compressed-air production system refrigeration unit',
    catalog_id='cgn-eam235-arc-am-chiller-end-cover-daya-bay',
    material=MAT,
    process='wire-arc DED ("electric melting" additive manufacturing)',
    grade='D',
    grade_reason='CGN\'s report (S1) gives the part type, the EAM235 alloy and the arc-based process, but no size, photo or drawing. The model is a generic two-pass water head of a shell-and-tube chiller in the researcher\'s estimated 500 mm envelope.',
    plausible=['the whole geometry: a 500 mm flange ring with 16 M20 holes, a 400 mm water box 130 mm deep with a flat end, a pass-partition rib and two DN100 nozzles'],
    pins_down=['a chiller end cover of the compressed-air system refrigeration unit at Daya Bay, made by arc-based AM in EAM235 alloy to replace an obsolete imported spare (S1)',
               'in engineering demonstration use since early 2018 (S1)'],
    still_guessed=['size, shape (dished or flat), nozzles and partition', 'alloy density and properties', 'operating history after 2018'],
    min_wall=6.0,
    min_hole=22.0,
    section_axis='y',
    section_at=v('rib_t'),
    view=(1, -1, 0.8),
    role='Water head of the chiller in the refrigeration unit that dries the plant\'s compressed air at Daya Bay; reported as the first engineering use of metal AM in China\'s nuclear power sector [S1]',
    method='The only source (S1, from CGN) names the part, the EAM235 alloy (C, Si, Mn, Cr, Ni, Mo, Cu) and the arc-based "electric melting" AM process. The cover is drawn as a typical two-pass water head in the researcher\'s estimated 500 mm envelope with a 12 mm wall: a bolted flange ring, a cylindrical water box with a flat end, a pass-partition rib across it and two DN100 nozzles, one on each side of the rib. The section plane is set just off the rib so the box interior shows.',
    section_suggestion='a full-size 108 x 47 x 11 mm piece of the flange-to-box corner (12 mm wall and 25 mm flange), on the T3 plate',
    print_note='A ~500 mm, ~240 mm deep head is far beyond FT-1 (and was made by wire-arc DED, not LPBF). For a material comparison, print a full-size block of the flange-to-wall corner on T3.',
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.05, angtol=0.2)
