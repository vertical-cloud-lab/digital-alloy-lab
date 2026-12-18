"""Monolithic AM PWR bottom nozzle with integral debris filter and fuel-rod locking (5x5 prototypes; full-size design) (NovaTech (Lynchburg, Virginia)). Issue 576 (nuclear fission reference parts). Run: python build.py (CadQuery env)."""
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
    Source('S1', '3-D Printing of Nuclear Fuel Assembly Nozzles and End Spacer Grids (AMM Technical Review Meeting webinar, Dec 17-18, 2019)', 'NovaTech / US DOE Office of Nuclear Energy', '2020-04-23',
           'https://www.energy.gov/sites/prod/files/2020/05/f74/ne-3D-printing-fuel-assembly-042320.pdf',
           'US-gov public domain', 'objectives, requirements, Phase I/II tests, HFIR plan'),
    Source('S2', 'Preliminary Research into the Viability of Additive Manufacturing of Nuclear Fuel Assembly Components (DOE-NOVATECH-15902-1, Phase I final report)', 'NovaTech', '2017',
           '',
           'US-gov public domain', 'cited in [S1]; not located'),
    Source('S3', 'AP1000 Design Control Document, Tier 2 Chapter 4 Reactor, Rev. 16, Table 4.1-1 (ADAMS ML071580895)', 'Westinghouse Electric Company / US NRC', '2007',
           'https://www.nrc.gov/docs/ML0715/ML071580895.pdf',
           'copyrighted, cited only', '17x17: rod pitch 0.496 in, overall 8.426 x 8.426 in, 24 guide thimbles + 1 instrument thimble, 2250 psia'),
]
d = {
    'assembly_nozzle_envelope': Dim(214.02, 'S3 Table 4.1-1 (8.426 in, stated)', '+-0.3', unit='mm', note='full 17x17 nozzle envelope (context; the printed prototypes are 5 x 5-rod sections)'),
    'rod_pitch': Dim(12.598, 'S3 Table 4.1-1 (0.496 in, stated)', '+-0.01', unit='mm', note='rod pitch'),
    'n_rods': Dim(5, 'S1 (Phase I prototypes are 5 x 5-rod sections of a 17x17 nozzle, stated)', '+-0', unit='rods per side', note='prototype rods per side'),
    '5x5_prototype_width': Dim(62.99, 'est.: 5 x 12.598 mm pitch', '+-1', unit='mm', note='5x5 prototype width'),
    'height': Dim(32.0, 'est.: not stated; a 5 x 5 section of a nozzle-height block with three filter levels', '+-12', note='prototype height'),
    'rim': Dim(2.0, 'est.: side wall of the section', '+-1', note='side wall'),
    'plate_bot': Dim(6.0, 'est.', '+-2', note='inlet plate thickness'),
    'plate_mid': Dim(4.0, 'est.', '+-2', note='filter plate thickness'),
    'plate_top': Dim(8.0, 'est.: must hold the rod seat and its locking pocket', '+-3', note='top (seat) plate thickness'),
    'z_mid': Dim(13.0, 'est.: bottom of the filter plate (7 mm plenum above the inlet plate)', '+-3', note='filter plate bottom height'),
    'inlet_hole': Dim(2.0, 'est.: S1 calls for a filtering flow path of small holes or tortuous channels; sizes not public', '+-1', note='inlet hole diameter'),
    'filter_hole': Dim(1.2, 'est.: finer than the inlet holes and staggered from them', '+-0.5', note='filter hole diameter'),
    'hole_pitch': Dim(4.2, 'est.: one third of the rod pitch', '+-1', note='inlet and filter hole pitch'),
    'exit_hole': Dim(3.5, 'est.: exit between four rods, where the bundle flow area is', '+-1', note='exit hole diameter at the nodes'),
    'post_d': Dim(8.0, 'est.: solid column under each rod seat', '+-2', note='post diameter'),
    'seat_d': Dim(7.0, 'est.: bore for the turned lower end cap (S1: end caps lathe-turned and wobble-broached)', '+-1', note='rod seat bore'),
    'seat_depth': Dim(6.0, 'est.', '+-2', note='rod seat depth'),
    'lock_af': Dim(5.0, 'est.: hexagonal locking pocket for a broached end-cap feature (shape not public)', '+-1', note='locking pocket across flats'),
    'lock_depth': Dim(4.0, 'est.', '+-2', note='locking pocket depth below the seat'),
}
v = lambda k: float(d[k].value)

# ---- geometry: 5 x 5-rod section, z = 0 (inlet face) .. height (rod seats on top) ----
p, nr, H, rim = v('rod_pitch'), int(v('n_rods')), v('height'), v('rim')
W = nr * p
rods = [((i - (nr - 1) / 2) * p, (j - (nr - 1) / 2) * p) for i in range(nr) for j in range(nr)]
nodes = [((i - (nr - 2) / 2) * p, (j - (nr - 2) / 2) * p) for i in range(nr - 1) for j in range(nr - 1)]
body = cq.Workplane("XY").rect(W, W).extrude(H)
# two plenums (between inlet and filter plate, between filter and top plate), with posts under the seats
zb, zm, tm, zt = v('plate_bot'), v('z_mid'), v('plate_mid'), H - v('plate_top')
for z0, z1 in ((zb, zm), (zm + tm, zt)):
    body = body.cut(cq.Workplane("XY").workplane(offset=z0).rect(W - 2 * rim, W - 2 * rim).extrude(z1 - z0))
body = body.union(cq.Workplane("XY").pushPoints(rods).circle(v('post_d') / 2).extrude(H))
# inlet holes (grid at 1/3 pitch) and filter holes (same grid shifted half a step): no straight line through
hp = v('hole_pitch')
m = int((W - 2 * rim) / hp)


def field(shift, clear):
    pts = [(-W / 2 + rim + hp / 2 + i * hp + shift, -W / 2 + rim + hp / 2 + j * hp + shift) for i in range(m) for j in range(m)]
    return [q for q in pts if min(math.dist(q, r) for r in rods) > clear and max(abs(q[0]), abs(q[1])) < W / 2 - rim - 1.0]


inlet = field(0.0, v('post_d') / 2 + v('inlet_hole') / 2 + 0.4)
filt = field(hp / 2, v('post_d') / 2 + v('filter_hole') / 2 + 0.4)
body = body.cut(cq.Workplane("XY").workplane(offset=-1).pushPoints(inlet).circle(v('inlet_hole') / 2).extrude(zb + 2))
body = body.cut(cq.Workplane("XY").workplane(offset=zm - 1).pushPoints(filt).circle(v('filter_hole') / 2).extrude(tm + 2))
# exits at the nodes between four rods, rod seats with a hexagonal locking pocket
body = body.cut(cq.Workplane("XY").workplane(offset=zt - 1).pushPoints(nodes).circle(v('exit_hole') / 2).extrude(v('plate_top') + 2))
sd, sdep = v('seat_d'), v('seat_depth')
body = body.cut(cq.Workplane("XY").workplane(offset=H - sdep).pushPoints(rods).circle(sd / 2).extrude(sdep + 1))
body = body.cut(cq.Workplane("XY").workplane(offset=H - sdep - v('lock_depth')).pushPoints(rods)
                .polygon(6, v('lock_af') / math.cos(math.radians(30))).extrude(v('lock_depth') + 0.5))
SHAPE = cq.Workplane("XY").add(body.val())

part = Part(
    slug='novatech-am-pwr-bottom-nozzle-prototype', sources=S, dims=d,
    name='Monolithic AM PWR bottom nozzle with integral debris filter and fuel-rod locking: 5 x 5-rod Phase I prototype section, Alloy 718 (NovaTech)',
    catalog_id='novatech-am-pwr-bottom-nozzle-prototype',
    material='Alloy 718',
    process='AM (process not stated; LPBF likely, est.) [S1]',
    grade='D',
    grade_reason='Only the lattice (12.598 mm pitch, S3) and the 5 x 5-rod size of the Phase I prototypes (S1) are public; the internal filter, the seats and the locking feature are redacted (patent pending) and are drawn as a plausible three-level filter with rod seats.',
    plausible=['flow path drawn as an inlet plate (2.0 mm holes), a plenum, a filter plate (1.2 mm holes on a grid shifted half a step, so no straight line through) and a second plenum under the seat plate',
               'rod seats as 7 mm bores with a 5 mm hexagonal locking pocket for a broached end-cap feature',
               'solid posts under the seats; exits at the 16 nodes between four rods; the 32 mm height'],
    pins_down=['5 x 5-rod sections of a 17x17 bottom nozzle printed in Inconel 718 as Phase I prototypes (S1)',
               'the full nozzle must fit the existing envelope (8.426 in square, S3) and combines the debris filter with fuel-rod locking (S1)',
               'rod-locking end caps made by lathe turning plus wobble broaching (S1)'],
    still_guessed=['the whole internal layout: filter form, hole sizes, plenums', 'the locking feature', 'height'],
    min_wall=2.0,
    min_hole=1.2,
    section_axis='y',
    section_at=0.0,
    view=(1, -1, 0.9),
    role='Bottom end fitting of a 17x17 PWR fuel assembly that also filters debris and locks the fuel rods in place; NovaTech printed 5 x 5-rod sections to test the concept (S1).',
    method='The block is a 5 x 5-rod section on the AP1000 17x17 pitch (S3). Inside, flow enters through 2.0 mm inlet holes on a 4.2 mm grid, crosses a plenum, passes a filter plate whose 1.2 mm holes sit on the same grid shifted half a step (a tortuous path with no straight line through), crosses a second plenum and leaves through exits at the 16 nodes between rods. Each rod sits in a seat with a hexagonal locking pocket. All of the interior is plausible: NovaTech\'s design is redacted (S1).',
    section_suggestion='the whole 63 x 63 mm section is the prototype; on FT-1 print a 3 x 3-rod part of it (38 x 38 x 15 mm, cut down from 32 mm) on D40',
    print_note='The 5 x 5 section is 63 x 63 x 32 mm: too wide for T3 (47 mm) and D40. A 3 x 3-rod piece (about 38 x 38 mm) fits D40 if cut to 15 mm tall, which keeps the seat plate and the filter plate. The 1.2 mm filter holes are fine for LPBF; the plenum roofs are flat 5 mm spans that need either supports or a printable roof (for example 45-degree chamfers), which a real design would have.',
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.05, angtol=0.2)
