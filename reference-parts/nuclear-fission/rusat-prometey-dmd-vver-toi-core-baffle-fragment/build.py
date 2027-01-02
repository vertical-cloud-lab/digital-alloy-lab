"""Core baffle (vygorodka) of the reactor internals, 1 m high fragment made by laser DMD (Rosatom Fuel Division (TVEL) / Rusatom Additive Technologies (RusAT); process development by NRC Kurchatov Institute - CRISM Prometey [S1][S2]). Issue 576 (nuclear fission reference parts). Run: python build.py (CadQuery env)."""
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
    Source('S1', 'New 3D printer will benefit nuclear industry, says Rosatom', 'World Nuclear News', '2023-05-23',
           'https://world-nuclear-news.org/articles/3d-printer-can-print-large-sized-parts-of-reactors',
           'copyrighted, cited only', 'RusAT DMD printer, 2.2 m x 1 m envelope, 8 t, two robots, 1 m high baffle fragment; photo (RusAT)'),
    Source('S2', 'Creating an element of the reactor vessel internals of the VVER by directed metal deposition (DMD) methods', 'NRC Kurchatov Institute - CRISM Prometey, Materials Today: Proceedings 38, 1946-1951', '2020-10-31',
           'https://doi.org/10.1016/j.matpr.2020.09.090',
           'copyrighted, cited only', 'VVER-TOI baffle chosen for direct laser growth; 18Cr-10Ni-Ti powder; properties studied (abstract)'),
    Source('S3', "V Rosatome vpervye na 3D-printere napechatana detal' dlya yadernogo ob'ekta (press release, Russian)", 'Rosatom Fuel Division (TVEL), via Atommedia', '2024-11-06',
           'https://atommedia.online/wp-content/uploads/2024/11/koleso-6-11-10.00.docx',
           'copyrighted, cited only', 'VVER-TOI internals baffle among 10 reference parts of different safety classes'),
    Source('S4', 'Rosatom 3D-prints first part for use in a nuclear facility', 'World Nuclear News', '2024-11-06',
           'https://world-nuclear-news.org/articles/rosatom-3d-prints-first-part-for-use-in-a-nuclear-facility',
           'copyrighted, cited only', 'reference parts list (anti-debris filter, VVER-TOI baffle)'),
    Source('S5', 'Modelling of residual stresses, radiation swelling and stressed state of in-service WWER-1000 reactor baffle', 'E.O. Paton Electric Welding Institute (NASU), The Paton Welding Journal 2016 No. 4', '2016',
           'https://doi.org/10.15407/tpwj2016.04.03',
           'copyrighted, cited only', 'Fig. 1 drawing of the WWER-1000 (V-338) baffle central ring section with weld locations; rings welded from forged segments by electroslag welding; metal thickness at the welds 76-79 mm; weld length 814 mm'),
]
d = {
    'fragment_height': Dim(1000, 'S1 (stated as 1 meter high)', '+-50', unit='mm', note='fragment height'),
    'max_fragment_envelope_diameter': Dim(2200, 'S1 (printer limit, stated)', 'upper bound', unit='mm', note='max fragment envelope diameter'),
    'baffle_outer_diameter': Dim(3450, 'est.: fits inside a VVER-1000/1200 core barrel of ~3.5 m inner diameter', '+-150', unit='mm', note='baffle outer diameter (full ring)'),
    'cooling_channel_diameter': Dim(20, 'est.: vertical coolant channels through the baffle wall', '+-10', unit='mm', note='cooling channel diameter'),
    'ring_wall_thickness_at_segment_welds': Dim(77.5, 'S5 (stated 76-79 mm; conventional WWER-1000 baffle, VVER-TOI assumed similar)', '+-1.5', unit='mm', note='ring wall thickness at segment welds (WWER-1000 V-338 baffle)'),
    'ring_height': Dim(814, 'S5 (stated weld length 814 mm, read as the ring height, est. meaning)', '+-20', unit='mm', note='ring height (weld length of a segment joint, WWER-1000)'),
    'baffle_radial_wall_thickness_away_from_w': Dim(200, 'est.: stepped inner contour; thickest at the polygon corners', '+-80', unit='mm', note='baffle radial wall thickness away from welds (max)'),
}
v = lambda k: float(d[k].value)

MAT = '08Kh18N10T-type 18Cr-10Ni-Ti stainless steel (7.90 g/cm3 used)'
refpart.DENSITY.setdefault(MAT, 7.90)
d.update({
    'fa_pitch': Dim(236.0, 'researcher shape notes: VVER-1000-type core lattice pitch 236 mm (est. for VVER-TOI)', '+-2', note='fuel assembly lattice pitch'),
    'fa_flats': Dim(234.0, 'est.: VVER-1000 fuel assembly width across flats (recalled)', '+-2', note='fuel assembly width across flats'),
    'fa_gap': Dim(2.0, 'est.: radial clearance between the outer assemblies and the baffle', '+-1.5', note='assembly-to-baffle gap'),
    'core_rings': Dim(7, 'est.: 163-assembly VVER core = hexagonal rings 0-7 less the six ring-7 corners', 'exact for VVER-1000/1200', unit='count', note='hexagonal rings of assemblies'),
    'sector_angle': Dim(60.0, 'est.: one 60 deg sector (the core\'s hexagonal symmetry), chord 1.73 m, inside the printer\'s 2.2 m envelope (S1)', '+-20', unit='deg', note='fragment sector angle'),
    'channel_ligament': Dim(10.0, 'est.: minimum metal between a cooling channel and any surface', '+-5', note='cooling-channel ligament'),
    'channel_spacing': Dim(1.5, 'est.: angular pitch of candidate channel positions on each row', '+-0.5', unit='deg', note='cooling-channel angular pitch'),
})

# ---- geometry ----
H = v('fragment_height')
Ro = v('baffle_outer_diameter') / 2.0
p, F, g = v('fa_pitch'), v('fa_flats'), v('fa_gap')
half = v('sector_angle') / 2.0
K = int(v('core_rings'))
# assembly centers (axial coordinates), excluding the six ring-K corners; flats face the six neighbors
fa = []
for a in range(-K, K + 1):
    for b in range(-K, K + 1):
        k = (abs(a) + abs(b) + abs(a + b)) // 2
        if k > K or (k == K and (a, b) in {(K, 0), (0, K), (-K, K), (-K, 0), (0, -K), (K, -K)}):
            continue
        fa.append((p * (a + 0.5 * b), p * b * math.sqrt(3) / 2.0))
Fc = F + 2 * g                                         # cut-out across flats (adjacent cut-outs overlap: no slivers)
# every assembly that can reach into the sector (the overlapping cut-outs then clear the whole core region)
near = [c for c in fa if abs(math.degrees(math.atan2(c[1], c[0]))) < half + 30 or math.hypot(*c) < 2 * p]
R_in = p / 2.0                                         # inside the central assembly's cut-out
# 60 deg annular sector, axis z, centered on a ring-K corner direction (+x)
sector = (cq.Workplane("XY").moveTo(R_in * math.cos(math.radians(-half)), R_in * math.sin(math.radians(-half)))
          .lineTo(Ro * math.cos(math.radians(-half)), Ro * math.sin(math.radians(-half)))
          .threePointArc((Ro, 0), (Ro * math.cos(math.radians(half)), Ro * math.sin(math.radians(half))))
          .lineTo(R_in * math.cos(math.radians(half)), R_in * math.sin(math.radians(half)))
          .threePointArc((R_in, 0), (R_in * math.cos(math.radians(-half)), R_in * math.sin(math.radians(-half))))
          .close().extrude(H))
Rv = Fc / math.sqrt(3.0)                              # cut-out circumradius; vertices at 30, 90, ... deg so flats face the neighbors
hex0 = cq.Solid.extrudeLinear(cq.Wire.makePolygon([cq.Vector(Rv * math.cos(math.radians(30 + 60 * i)), Rv * math.sin(math.radians(30 + 60 * i)), -1)
                                                   for i in range(6)], close=True), [], cq.Vector(0, 0, H + 2))
# the cut-outs overlap one another, so pass them as separate tools (one compound of overlapping solids is invalid input)
body = cq.Workplane("XY").add(sector.val().cut(*[hex0.translate(cq.Vector(c[0], c[1], 0)) for c in near]))
# vertical cooling channels wherever the wall leaves the ligament around them (rows every 40 mm in radius)
rc, lig = v('cooling_channel_diameter') / 2.0, v('channel_ligament')
normals = [(math.cos(math.radians(t)), math.sin(math.radians(t))) for t in (0, 60, 120)]


def clear(q):
    if math.hypot(*q) > Ro - rc - lig:
        return False
    ang = math.degrees(math.atan2(q[1], q[0]))
    if abs(ang) > half - math.degrees((rc + lig) / math.hypot(*q)):
        return False
    for c in near:
        if all(abs((q[0] - c[0]) * n[0] + (q[1] - c[1]) * n[1]) <= Fc / 2.0 + rc + lig for n in normals):
            return False
    return True


chan = []
r = Ro - rc - lig
while r > R_in:
    step = v('channel_spacing')
    t = -half
    while t <= half:
        q = (r * math.cos(math.radians(t)), r * math.sin(math.radians(t)))
        if clear(q):
            chan.append(q)
        t += step
    r -= 2 * (rc + lig)
body = body.cut(cq.Workplane("XY").workplane(offset=-1).pushPoints(chan).circle(rc).extrude(H + 2))
SHAPE = cq.Workplane("XY").add(body.val())
print('channels: %d; mass check: %.0f kg' % (len(chan), SHAPE.val().Volume() / 1e6 * 7.90))

part = Part(
    slug='rusat-prometey-dmd-vver-toi-core-baffle-fragment', sources=S, dims=d,
    name='Core baffle (vygorodka) of the reactor internals, 1 m high fragment made by laser DMD',
    catalog_id='rusat-prometey-dmd-vver-toi-core-baffle-fragment',
    material=MAT,
    process='laser DED (direct metal deposition, powder)',
    grade='D',
    grade_reason='The fragment\'s 1 m height and the printer\'s 2.2 m x 1 m envelope are stated (S1) and the alloy class is known (S2), but no drawing or photo of the fragment is published. The model is a 60 deg sector of a VVER-type baffle: a thick ring whose inner contour follows the outer assemblies of a 163-assembly hexagonal core (VVER-1000 lattice, est. for VVER-TOI), with vertical cooling channels.',
    plausible=['60 deg sector centered on a corner of the core outline', '3.45 m outer diameter', 'cooling channels (20 mm) placed wherever a 10 mm ligament fits, on rows 40 mm apart in radius',
               'VVER-1000 lattice (pitch 236 mm, 234 mm across flats) used for VVER-TOI'],
    pins_down=['1 m high fragment of a reactor-internals baffle printed by DMD (S1); VVER-TOI baffle chosen for direct laser growth (S2)',
               '18Cr-10Ni-Ti austenitic stainless powder (S2)', 'printer envelope 2.2 m diameter x 1 m height (S1)',
               'conventional WWER-1000 baffle: rings of forged segments, 76-79 mm thick at the welds, 814 mm long welds (S5)'],
    still_guessed=['which part of the ring was printed and its angular extent', 'outer diameter and inner contour of the VVER-TOI baffle', 'cooling-channel layout'],
    min_wall=40.0,
    min_hole=20.0,
    section_axis='z',
    section_at=v('fragment_height') / 2.0,
    view=(1, -1, 0.9),
    role='Core baffle of a VVER reactor\'s internals: the thick ring that fills the space between the hexagonal core outline and the core barrel, shaping the coolant flow and shielding the vessel; this is a 1 m printed fragment [S1][S2]',
    method='WNN reports a 1 m high baffle fragment printed by RusAT\'s DMD machine (2.2 m x 1 m envelope, S1); CRISM Prometey chose the VVER-TOI baffle for direct laser growth in 18Cr-10Ni-Ti steel (S2). No fragment geometry is published. The model is a 1 m tall, 60 deg sector of a 3.45 m baffle ring (chord 1.73 m, within the envelope), centered on a corner of the core outline. Its inner contour is cut by hexagonal prisms at every assembly position of a 163-assembly core (rings 0-7 less the six ring-7 corners) on a 236 mm pitch, each 2 mm larger than the 234 mm assembly on every flat. Vertical 20 mm cooling channels are drilled wherever a 10 mm ligament fits, on rows 40 mm apart. The half section is horizontal at mid-height to show the plan contour.',
    section_suggestion='a full-size 108 x 47 x 11 mm slice across the thinnest wall with a cooling channel, on the T3 plate',
    print_note='The fragment is about 1.7 m across and 1 m tall (and was made by powder DED, not LPBF): FT-1 can only make a ~0.03x shape model or a full-size slice of the wall with a cooling channel for material comparison.',
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.05, angtol=0.2)
