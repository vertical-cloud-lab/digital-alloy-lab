"""Additively manufactured Alloy 718 fuel-assembly nozzle plate (8 x 8 x 2/3 in), used as an NDE demonstration article (Westinghouse Electric Company (plate); NDE by Argonne National Laboratory). Issue 576 (nuclear fission reference parts). Run: python build.py (CadQuery env)."""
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
    Source('S1', 'Pulsed Thermal Tomography Nondestructive Examination of Additively Manufactured Reactor Materials and Components (Advanced Methods for Manufacturing annual webinar, December 17-18, 2019)', 'Argonne National Laboratory / US DOE Office of Nuclear Energy, Advanced Methods for Manufacturing program', '2019-12',
           'https://www.energy.gov/sites/default/files/2020/05/f74/ne-pulsed-thermal-tomography-042320.pdf',
           'US-gov public domain', "Slide 19 'Imaging of AM IN718 Nozzle Plate': '8in x 8in x 2/3in (17mm) Westinghouse plate', 21 s imaging time; photographs of the whole plate and a close-up (hole rows and guide-thimble features counted and scaled from the whole-plate photo), PTT plane slices at 1-4 mm depth and vertical reconstructions (holes run through); slide 20 3D imaging"),
    Source('S2', 'AP1000 Design Control Document, Tier 2 Chapter 4 Reactor, Rev. 16, Table 4.1-1 (ADAMS ML071580895)', 'Westinghouse Electric Company / US NRC', '2007',
           'https://www.nrc.gov/docs/ML0715/ML071580895.pdf',
           'copyrighted, cited only', "17x17 fuel assembly: 8.426 x 8.426 in overall, 0.496 in rod pitch (the lattice the plate's hole pattern follows)"),
]
d = {
    'plate_width': Dim(203.2, 'S1 slide 19 (stated, 8 in, both sides)', '+-1', unit='mm', note='plate width (square)'),
    'plate_thickness': Dim(17.0, 'S1 slide 19 (stated, 2/3 in, 17 mm)', '+-0.5', unit='mm', note='plate thickness'),
    'pitch': Dim(12.5984, 'S2 Table 4.1-1 (17x17 rod pitch 0.496 in, stated); the S1 photo shows the 24 guide-thimble features at the standard 17x17 positions on this lattice', '+-0.01', unit='mm', note='lattice (rod) pitch'),
    'hole_rows': Dim(31, 'S1 slide 19 photo, counted: 31 rows of holes on a half-pitch grid, alternating full rows of 31 holes (between rod rows) and rows of 16 holes (on rod rows, between the rods); i.e. half-pitch nodes from -7.5 to +7.5 pitches, every node except the rod positions', '+-0', unit='count', note='hole rows (and columns) on the half-pitch grid'),
    'flow_hole_d': Dim(4.6, 'S1 slide 19 photo: hole about 0.73 of the half-pitch hole spacing (blob analysis of the whole-plate photo, threshold edge allowed for)', '+-0.6', unit='mm', note='flow-hole diameter (the research row estimated 6.5 mm)'),
    'gt_bore': Dim(5.4, 'S1 slide 19 photo: dark center of each guide-thimble feature about 0.43 of the pitch', '+-1', unit='mm', note='guide-thimble feature through-bore'),
    'gt_ring_od': Dim(11.3, 'S1 slide 19 photo: textured (lattice) ring about 0.9 of the pitch across', '+-1.5', unit='mm', note='guide-thimble lattice ring outer diameter'),
    'gt_keepout': Dim(0.6, 'S1 slide 19 photo: the four half-pitch neighbors of each guide-thimble feature have no hole, the diagonal ones do', '+-0.1', unit='pitch', note='hole keep-out radius around a guide-thimble feature'),
    'center_keepout': Dim(0.75, 'S1 slide 19 photo: all eight half-pitch neighbors of the center (instrument) position are blank', '+-0.1', unit='pitch', note='hole keep-out radius around the center'),
    'center_hole': Dim(1.5, 'S1 slide 19 photo: a small dot at the plate center', '+-0.7', unit='mm', note='center (instrument position) hole'),
}
d.update({
    'ring_depth': Dim(1.0, 'est.: the printed lattice ring is drawn as a 1 mm recess; its depth and cell size are not visible', '+-1', note='depth of the recess standing for the lattice ring'),
    'corner_r': Dim(2.0, 'est.: S1 photo shows nearly square corners', '+-2', note='plate corner radius'),
})
v = lambda k: float(d[k].value)
refpart.DENSITY.setdefault('Alloy 718', 8.19)

# ---- geometry: plate z = 0..t, lattice centered on the origin (row 1 at +y) ----
W, T, P = v('plate_width'), v('plate_thickness'), v('pitch')
n_half = int(v('hole_rows'))           # 31 half-pitch nodes per side: -7.5 .. +7.5 pitches
k_max = (n_half - 1) // 2              # 15 half-pitch steps each side
gts = [nf_common.lattice_xy(rc, P) for rc in nf_common.GT_17x17]
ctr = nf_common.lattice_xy(nf_common.INSTRUMENT_17x17, P)
holes = []
for i in range(-k_max, k_max + 1):
    for j in range(-k_max, k_max + 1):
        if i % 2 == 0 and j % 2 == 0:
            continue                    # rod position: no hole
        x, y = j * P / 2, i * P / 2
        if any(math.hypot(x - gx, y - gy) < v('gt_keepout') * P for gx, gy in gts):
            continue
        if math.hypot(x - ctr[0], y - ctr[1]) < v('center_keepout') * P:
            continue
        holes.append((x, y))
plate = cq.Workplane("XY").rect(W, W).extrude(T).edges("|Z").fillet(v('corner_r'))
plate = plate.cut(cq.Workplane("XY").workplane(offset=-1).pushPoints(holes).circle(v('flow_hole_d') / 2).extrude(T + 2))
plate = plate.cut(cq.Workplane("XY").workplane(offset=-1).pushPoints(gts).circle(v('gt_bore') / 2).extrude(T + 2))
plate = plate.cut(cq.Workplane("XY").workplane(offset=T - v('ring_depth')).pushPoints(gts)
                  .circle(v('gt_ring_od') / 2).circle(v('gt_bore') / 2).extrude(v('ring_depth') + 1))
plate = plate.cut(cq.Workplane("XY").workplane(offset=-1).center(*ctr).circle(v('center_hole') / 2).extrude(T + 2))
SHAPE = cq.Workplane("XY").add(plate.val())
N_HOLES = len(holes)

part = Part(
    slug='westinghouse-am-in718-17x17-bottom-nozzle-plate-anl-ndt-article', sources=S, dims=d,
    name='Additively manufactured Alloy 718 fuel-assembly nozzle plate (8 x 8 x 2/3 in), used as an NDE demonstration article',
    catalog_id='westinghouse-am-in718-17x17-bottom-nozzle-plate-anl-ndt-article',
    material='Alloy 718',
    process='AM (process not stated; LPBF likely)',
    grade='C',
    grade_reason=f'The plate size (8 x 8 x 2/3 in) is stated on S1 slide 19. The hole layout is counted from the slide\'s whole-plate photo: 31 rows on a half-pitch grid, alternating 31 and 16 holes, with 24 ringed guide-thimble features at the standard 17x17 positions, so it is drawn on the 17x17 rod pitch (S2). Hole and feature diameters are scaled from the photo against that pitch. The model has {N_HOLES} flow holes; blob analysis of the photo finds about 646 hole-like spots, within 2 %.',
    plausible=['the printed lattice ring around each guide-thimble bore drawn as a 1 mm deep annular recess (lattice cells not modeled)',
               'the 1.5 mm hole at the center (instrument) position'],
    pins_down=['8 x 8 in plate, 2/3 in (17 mm) thick, Alloy 718, printed by Westinghouse (S1)',
               'flow holes on a half-pitch grid at every node except the rod positions, from -7.5 to +7.5 pitches (S1 photo, counted)',
               '24 guide-thimble features at the standard 17x17 positions, no large feature at the center (S1 photo)',
               'holes run through the full thickness (S1 vertical PTT reconstructions)'],
    still_guessed=['plate width: the photo puts the plate at 17.0 pitches across, 214 mm on the 17x17 pitch, so the stated "8 in" may be rounded from the 8.426 in assembly width (or the article is a scaled demo); the model keeps the stated 8 in',
                   'flow-hole diameter (+-0.6 mm) and the guide-thimble bore and ring sizes',
                   'a small lattice patch near one corner and two round marks at the left corners in the photo, not modeled'],
    min_wall=1.0,
    min_hole=1.5,
    section_axis='y',
    section_at=0.0,
    view=(1, -1, 1.2),
    role='Perforated fuel-assembly nozzle plate (17x17 PWR layout) that would seat the guide thimbles and pass coolant through its flow holes; here a printed article used to show that pulsed thermal tomography can image an AM nuclear part (S1)',
    method='S1 slide 19 gives the size and a photo of the whole plate. Blob analysis of that photo finds 31 hole rows on a half-pitch grid (30 row spacings over the 15 pitches between the outer rows), alternating rows of 31 holes (between rod rows) and 16 holes (on rod rows, between the rods): the plate has a hole at every half-pitch node except under the rods. Around each of the 24 guide-thimble features (a dark bore in a textured ring, at the standard 17x17 positions in `nf_common.GT_17x17`) the four nearest half-pitch holes are missing; around the center position all eight are missing and a small hole sits at the center. The pattern is drawn on the 17x17 rod pitch (S2) and centered on the stated 8 in plate.',
    section_suggestion='a full-size 25 x 25 mm patch (2 x 2 pitches) around one guide-thimble feature on D40, 15 of the 17 mm thick; or an 8 x 3-pitch strip on T3 at 11 mm',
    print_note='The 203 mm plate fits FT-1 only at about 0.23x on T3 (47 mm square, 4 mm thick), where the 1.7 mm ligaments between holes would be 0.4 mm and the thinnest web, about 1 mm between a lattice ring and its diagonal holes, 0.23 mm: both near FT-1\'s limit. Print a full-size patch instead: 2 x 2 pitches around one guide-thimble feature on the D40 plate (15 mm of the 17 mm thickness), or a 101 x 38 mm strip on T3 at 11 mm thick. The 4.6 mm through-holes are self-supporting with the plate flat on the bed; they show whether FT-1 can hold the 1.7 mm ligaments of a debris-filtering plate.',
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.05, angtol=0.2)
