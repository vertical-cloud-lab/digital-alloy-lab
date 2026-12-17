"""ACP100 reactor pressure vessel sample (test piece) made by heavy-metal 3D printing (Nuclear Power Institute of China (NPIC), CNNC [S1]). Issue 576 (nuclear fission reference parts). Run: python build.py (CadQuery env)."""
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
    Source('S1', 'China 3D-prints first ACP100 pressure vessel sample', 'Xinhua Silk Road (Xinhua)', '2016-12-20',
           'https://en.imsilkroad.com/p/58182.html',
           'copyrighted, cited only', 'NPIC printed the first ACP100 pressure vessel sample; heavy-metal 3D print technology by Nanfang Zengcai'),
    Source('S2', 'CGN: metal 3D-printed chiller end cover completes engineering demonstration application at Daya Bay NPP (Chinese)', 'National Business Daily (nbd.com.cn)', '2018-02-12',
           'https://www.nbd.com.cn/articles/2018-02-12/1192392.html',
           'copyrighted, cited only', 'mentions ACP100 small-reactor pressure vessel test piece printed December 2016'),
    Source('S3', 'A Review of the Latest Developments in the Field of Additive Manufacturing Techniques for Nuclear Reactors', 'Nuclear Power Institute of China, Crystals 12(7) 918', '2022-06-28',
           'https://doi.org/10.3390/cryst12070918',
           'CC BY 4.0', "AM applied to 'the pressure vessel of a small reactor with 508-III steel'"),
]
d = {
    'sample_outer_diameter': Dim(1000, 'est.: reduced-scale vessel sample; full ACP100 RPV is ~3.4 m diameter (est.)', '+-600', unit='mm', note='sample outer diameter'),
    'wall_thickness': Dim(100, 'est.: thick low-alloy steel shell representative of an RPV', '+-60', unit='mm', note='wall thickness'),
}
v = lambda k: float(d[k].value)

MAT = '508-III low-alloy steel (SA508 Gr.3 type; 7.85 g/cm3 used)'
refpart.DENSITY.setdefault(MAT, 7.85)
# no image or dimension of the sample is public (S1-S3): a generic thick shell ring with one nozzle boss
d.update({
    'sample_h': Dim(600.0, 'est.: shell-ring test piece height', '+-300', note='sample height'),
    'nozzle_od': Dim(300.0, 'est.: nozzle boss, the feature that distinguishes a vessel shell course from a plain ring', '+-120', note='nozzle boss outer diameter'),
    'nozzle_bore': Dim(150.0, 'est.', '+-60', note='nozzle bore'),
    'nozzle_proj': Dim(150.0, 'est.: boss projection beyond the shell outer surface', '+-80', note='nozzle boss projection'),
})

# ---- geometry ----
Ro = v('sample_outer_diameter') / 2.0
t, H = v('wall_thickness'), v('sample_h')
body = cq.Workplane("XY").circle(Ro).circle(Ro - t).extrude(H)
xo = Ro + v('nozzle_proj')
boss = cq.Workplane("YZ").workplane(offset=Ro - t / 2.0).center(0, H / 2.0).circle(v('nozzle_od') / 2.0).extrude(xo - (Ro - t / 2.0))
body = body.union(boss)
body = body.cut(cq.Workplane("YZ").workplane(offset=Ro - t - 1).center(0, H / 2.0).circle(v('nozzle_bore') / 2.0).extrude(xo - (Ro - t) + 2))
SHAPE = cq.Workplane("XY").add(body.val())
print('mass check: %.0f kg' % (SHAPE.val().Volume() / 1e6 * 7.85))

part = Part(
    slug='npic-nanfang-arc-am-acp100-pressure-vessel-sample', sources=S, dims=d,
    name='ACP100 reactor pressure vessel sample (test piece) made by heavy-metal 3D printing',
    catalog_id='npic-nanfang-arc-am-acp100-pressure-vessel-sample',
    material=MAT,
    process='arc-based heavy-metal 3D printing ("electric melting" / electro-fusion forming, wire-arc DED type)',
    grade='D',
    grade_reason='Only the part type (an ACP100 pressure vessel sample), the printing route and the material class are public (S1-S3); no image or dimension. The model is a generic thick shell ring with a nozzle boss in the researcher\'s estimated 1 m envelope.',
    plausible=['the whole geometry: a 1 m shell ring, 100 mm wall, 600 mm tall, with one 300 mm nozzle boss'],
    pins_down=['NPIC printed the first ACP100 pressure vessel sample in China with Nanfang Zengcai\'s heavy-metal printing, reported December 2016 (S1, S2)',
               'NPIC\'s AM work on the small-reactor pressure vessel used 508-III steel (S3)'],
    still_guessed=['size, shape and features of the sample (shell ring, head or nozzle section)', 'wall thickness', 'test results'],
    min_wall=75.0,
    min_hole=150.0,
    section_axis='y',
    section_at=0.0,
    view=(1, -1, 0.8),
    role='Test piece for the reactor pressure vessel of the ACP100 (Linglong One) small modular reactor, printed to show that a heavy low-alloy steel vessel section can be made by arc-based AM [S1][S2][S3]',
    method='Xinhua reports that NPIC printed the first ACP100 pressure vessel sample using Nanfang Zengcai\'s heavy-metal 3D printing (S1); NPIC\'s review says the small-reactor vessel work used 508-III steel (S3). No geometry is published. The sample is drawn as a 1 m shell ring with a 100 mm wall (the researcher\'s estimates; the full ACP100 vessel is ~3.4 m across, est.), 600 mm tall, with one radial nozzle boss through the wall at mid-height. Treat every number as a placeholder.',
    section_suggestion='a full-size 108 x 47 x 11 mm block across the 100 mm wall, on the T3 plate',
    print_note='A 1 m, ~2.5 t shell is far beyond FT-1 and was made by wire-arc DED in a low-alloy steel FT-1 does not print. The only meaningful FT-1 print is a full-size block across the wall for comparison with a 316L coupon.',
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.05, angtol=0.2)
