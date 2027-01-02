"""ATRIUM 11 upper tie plate grid (3D-printed stainless steel) (Framatome). Issue 576 (nuclear fission reference parts). Run: python build.py (CadQuery env)."""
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
    Source('S1', '3D-printed fuel component installed at Swedish reactor', 'World Nuclear News', '2022-09-21',
           'https://world-nuclear-news.org/articles/3d-printed-fuel-component-installed-at-swedish-rea',
           'copyrighted, cited only', 'function, KSB partnership, conventional laser-welded comb design, photo of the grid'),
    Source('S2', 'Framatome installs first 3D printed stainless steel fuel component at Forsmark NPP', 'Nuclear Engineering International', '2022-09-22',
           'https://www.neimagazine.com/news/framatome-installs-first-3d-printed-stainless-steel-fuel-component-at-forsmark-npp-10026030/',
           'copyrighted, cited only', "installation at Forsmark 3 for a multi-year irradiation program with KSB; stainless steel; a non-structural weight-bearing part that secures the fuel rods and keeps larger debris out from the top; conventional grids are laser-welded from stamped comb-like sheets (read through the lab's network on 2026-12-18)"),
    Source('S3', 'US 5,519,746 A, Large BWR fuel channel design (background)', 'General Electric Co.', '1996-05-21',
           'https://patents.google.com/patent/US5519746A/en',
           'US patent (public domain drawings)', 'background: typical BWR fuel assembly (channel) size 5.518 x 5.518 in square by 166.9 in long'),
]
d = {
    'rod_lattice': Dim(11, 'est.: ATRIUM 11 is an 11x11 BWR lattice (product name); the photo (S1) shows 11 bosses along an edge', '+-0', unit='rods per side', note='rod lattice'),
    'water_channel_rods': Dim(3, 'est.: the central 3 x 3 rod positions are taken by a square water channel (general knowledge of ATRIUM 11, not an opened source); the photo (S1) shows a large square central opening', '+-0', unit='rods per side', note='water channel size in rod positions'),
    'fuel_rod_pitch': Dim(11.9, 'est.: ~134.5 mm channel inner width (est. from [S3]) / 11 minus edge gaps', '+-0.4', unit='mm', note='fuel rod pitch'),
    'grid_outer_width': Dim(130, 'est.: fits inside a BWR channel of ~134 mm inner width; photo [S1] shows a plate a little wider than a gloved hand (the model gives 10 pitches + one boss = 125 mm)', '+-5', unit='mm', note='grid outer width'),
    'grid_height': Dim(15, 'est. from photo [S1]: bosses about 2.5x their outer diameter tall', '+-6', unit='mm', note='grid height (boss length)'),
    'boss_outer_diameter': Dim(6.0, 'est.: photo [S1] scaled from the chamfer wall at the serial-number corner, which spans one pitch diagonal (11.9 x 1.414 = 16.8 mm = 95 px); boss 33 px across', '+-1.5', unit='mm', note='boss outer diameter'),
    'boss_bore': Dim(4.5, 'est.: photo [S1], bore 25 px at the same scale (receives the rod upper end plug)', '+-1', unit='mm', note='boss bore'),
    'web_t': Dim(0.6, 'est.: photo [S1], webs much thinner than the boss wall', '+-0.3', note='web (strip) thickness'),
    'web_drop': Dim(1.0, 'est.: photo [S1], boss tops stand slightly proud of the webs', '+-1', note='boss top above the web top'),
    'funnel_bottom_half': Dim(16.85, 'est.: 1.5 pitches less 1 mm, so the funnel bottom fits a 3 x 3-rod water channel', '+-3', note='half-width of the funnel bottom opening'),
    'typical_bwr_assembly_channel_outer_width': Dim(140.16, "S3 (5.518 in, stated as typical for BWR assemblies; not specific to this plant's fuel)", '+-1', unit='mm', note='typical BWR assembly / channel outer width'),
    'channel_inner_width': Dim(134.5, 'est.: 140.16 mm outer [S3] minus two walls of ~2.5-3 mm', '+-2', unit='mm', note='channel inner width (est.)'),
}
v = lambda k: float(d[k].value)
refpart.DENSITY.setdefault('stainless steel (grade not stated; 316L density used)', 7.95)

# ---- geometry: grid z = 0 .. H, rod positions (i, j) * pitch, i, j = -5 .. 5 ----
n, p, H = int(v('rod_lattice')), v('fuel_rod_pitch'), v('grid_height')
k = (n - 1) // 2
wc = (int(v('water_channel_rods')) - 1) // 2
Db, db, tw = v('boss_outer_diameter'), v('boss_bore'), v('web_t')
Hw = H - v('web_drop')
corner = (k, -k)  # the corner with the chamfer wall (serial-number corner in the photo)
pos = [(i, j) for i in range(-k, k + 1) for j in range(-k, k + 1)
       if not (abs(i) <= wc and abs(j) <= wc) and (i, j) != corner]
pts = [(i * p, j * p) for i, j in pos]
L = 2 * k * p
# egg-crate strips through the boss centers along rows and columns (the conventional grid is laser-welded comb strips, S1)
rows = cq.Workplane("XY").pushPoints([(0, j * p) for j in range(-k + 1, k + 1)]).rect(L, tw).extrude(Hw)
rows = rows.union(cq.Workplane("XY").center(-p / 2, -k * p).rect(L - p, tw).extrude(Hw))
cols = cq.Workplane("XY").pushPoints([(i * p, 0) for i in range(-k, k)]).rect(tw, L).extrude(Hw)
cols = cols.union(cq.Workplane("XY").center(k * p, p / 2).rect(tw, L - p).extrude(Hw))
cham = (cq.Workplane("XY").center((k - 0.5) * p, -(k - 0.5) * p).rect(p * math.sqrt(2), tw).extrude(Hw)
        .rotate(((k - 0.5) * p, -(k - 0.5) * p, 0), ((k - 0.5) * p, -(k - 0.5) * p, 1), 45))
body = rows.union(cols).union(cham)
bosses = cq.Workplane("XY").pushPoints(pts).circle(Db / 2).extrude(H)
body = body.union(bosses)
# central water-channel funnel: a thin square frustum from the ring of bosses (2 pitches out) at the top down to the
# 3 x 3-rod water channel at the bottom; everything inside it is cleared
a_top = (wc + 1) * p
a_bot = v('funnel_bottom_half')


def frustum(a0, a1, z0, z1):
    return (cq.Workplane("XY").workplane(offset=z0).rect(2 * a0, 2 * a0).workplane(offset=z1 - z0)
            .rect(2 * a1, 2 * a1).loft(combine=True))


outer = frustum(a_bot + tw, a_top + tw / 2, 0, H - v('web_drop'))
inner = frustum(a_bot - 0.05, a_top - tw / 2 - 0.05, -0.5, H - v('web_drop') + 0.5)
body = body.cut(frustum(a_bot + tw, a_top + tw / 2, -0.01, H + 0.01)).union(outer.cut(inner))
ring = [(i * p, j * p) for i, j in pos if max(abs(i), abs(j)) == wc + 1]
body = body.union(cq.Workplane("XY").pushPoints(ring).circle(Db / 2).extrude(H))
body = body.cut(cq.Workplane("XY").workplane(offset=-1).pushPoints(pts).circle(db / 2).extrude(H + 2))
SHAPE = cq.Workplane("XY").add(body.val())

part = Part(
    slug='framatome-ksb-am-upper-tie-plate-grid-atrium-11-forsmark-3', sources=S, dims=d,
    name='ATRIUM 11 upper tie plate grid, 3D-printed stainless steel (Framatome with KSB, Forsmark 3)',
    catalog_id='framatome-ksb-am-upper-tie-plate-grid-atrium-11-forsmark-3',
    material='stainless steel (grade not stated; 316L density used)',
    process='AM, process not stated (S1, S2); powder bed fusion likely (est.)',
    grade='D',
    grade_reason='No dimension is public. The 11 x 11 lattice comes from the product name and the boss count on the photo (S1); the pitch and width are set to fit a typical BWR channel (S3); boss sizes are scaled from the photo against the estimated pitch.',
    plausible=['webs drawn as straight egg-crate strips through the boss centers along rows and columns (the photo is taken corner-on, so the square pockets read as diamonds and triangles)',
               'central funnel drawn as a thin square frustum from the ring of bosses two pitches out down to a 3 x 3-rod water channel',
               'one chamfered corner without a boss (the serial-number corner in the photo); the other three corners carry bosses'],
    pins_down=['a square open grid of thin-walled vertical bosses at the rod positions joined by thin webs, with a large square central opening framed by sloped walls (photo, S1)',
               'replaces a grid laser-welded from stamped comb-like strips (S1)',
               'non-structural but weight-bearing; secures the rods and keeps larger debris out from the top (S1)',
               'stainless steel, installed at Forsmark 3 in 2022 for a multi-year irradiation program (S1, S2)'],
    still_guessed=['pitch (+-0.4 mm) and outer width (+-5 mm)', 'boss diameter and bore (+-1.5 mm), grid height (+-6 mm)', 'web layout and the funnel slope'],
    min_wall=0.6,
    min_hole=4.5,
    section_axis='y',
    section_at=1.4,
    view=(1, -1, 1.1),
    role='Top grid of an ATRIUM 11 BWR fuel assembly: holds the upper end plugs of the fuel rods in position and keeps larger debris out of the bundle from the top (S1).',
    method='Drawn from Framatome\'s photo of the printed grid (in S1, not committed), read corner-on: 11 bosses along each edge, a chamfer wall with the serial number at one corner, thin webs between the bosses and a square funnel at the center. The lattice is 11 x 11 with the central 3 x 3 positions given to the water channel (112 positions remain, one of them dropped at the chamfered corner). The pitch (11.9 mm) is the row\'s estimate for an 11-rod lattice inside a typical BWR channel (S3); the boss and bore diameters are scaled from the photo against that pitch using the chamfer wall, which spans one pitch diagonal. The webs are 22 straight strips (one boolean each way) and the bosses one extrusion.',
    section_suggestion='a full-size 3 x 3-boss corner with the chamfer wall (about 30 x 30 x 15 mm) fits D40 as is',
    print_note='The grid is about 125 mm square and 15 mm tall: beyond FT-1 in width. A full-size corner patch of 3 x 3 bosses with its webs and the chamfer wall (about 30 x 30 x 15 mm) fits the D40 plate and is the useful test: 0.6 mm webs and 0.75 mm boss walls at 15 mm height, printed upright as KSB would have to. The webs are near FT-1\'s resolution; check straightness and the 4.5 mm bores for powder.',
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.05, angtol=0.2)
