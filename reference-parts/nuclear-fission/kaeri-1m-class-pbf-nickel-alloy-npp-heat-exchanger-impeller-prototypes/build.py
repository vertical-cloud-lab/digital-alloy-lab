"""Nickel-alloy prototypes of a nuclear power plant heat exchanger (compact multichannel core) and an impeller, made on a 1 m-class dual-laser powder bed fusion printer (Korea Atomic Energy Research Institute (KAERI), with CSCAM Co.). The heat-exchanger block is the part reconstructed here. Issue 576 (nuclear fission reference parts). Run: python build.py (CadQuery env)."""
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
    Source('S1', "World's First Development of 3D Printer Capable of Producing Large 1m-Class Parts", 'Asia Business Daily (asiae.co.kr), reporting a Korea Atomic Energy Research Institute announcement', '2022-02-24',
           'https://www.asiae.co.kr/en/article/2022022409282378061',
           'copyrighted, cited only', 'dual-laser parallel-expansion PBF printer, 0.5 m to about 1 m build area, five nickel-alloy prototypes including NPP heat exchangers and impellers'),
    Source('S2', 'Korean edition of the same report (KAERI 1 m-class PBF 3D printer)', 'Asia Business Daily (asiae.co.kr); photo provided by Korea Atomic Energy Research Institute', '2022-02-24',
           'https://view.asiae.co.kr/article/2022022409282378061',
           'copyrighted, cited only', 'sentence on five nickel-alloy prototypes of actual NPP heat exchangers and impellers; aims (reverse engineering, i-SMR, space microreactor parts); printer photo'),
    Source('S3', "원자력연, 3D 프린터 '0.5m' 벽 깨다 (KAERI breaks the 0.5 m barrier for PBF 3D printers; press release)", 'Korea Atomic Energy Research Institute (KAERI)', '2022-02-24',
           'https://www.kaeri.re.kr/board/view?menuId=MENU00326&linkId=9990',
           'copyrighted, cited only', 'printer description (two lasers and scanners, 1 m x 0.5 m), partner CSCAM, five nickel-alloy prototypes incl. NPP heat exchanger and impeller; photo 2-1 heat-exchanger cut section with ruler; photo 2-2 printed impeller'),
]
d = {
    'printer_long': Dim(1000, 'S3 (stated)', '+-0', note='printer build area, long side (record only)'),
    'printer_short': Dim(500, 'S3 (stated)', '+-0', note='printer build area, short side (record only)'),
    'block': Dim(100.0, 'S3 photo 2-1 scaled from the cm ruler (research row, about 100 mm); checked here: the block edge under the ruler runs from the 0 mark past the 6 cm mark and on out of the frame, so it is at least 60 mm, and the four or five stepped slabs across the block are each about 15-20 mm wide', '+-30', note='heat-exchanger block side (drawn as a cube)'),
    'hole_d': Dim(1.5, 'S3 photo 2-1: holes about 40 px across where the ruler\'s mm ticks are 28.6 px apart, on the face the ruler lies on (research row: 1.8 mm)', '+-0.5', note='round channel diameter'),
    'pitch': Dim(3.5, 'S3 photo 2-1: hole rows 101 px apart along the ruler, whose mm ticks are 28.6 px apart, on the face the ruler lies on (research row: 3.8 mm)', '+-0.4', note='round channel and slot pitch'),
    'slot_h': Dim(1.0, 'S3 photo 2-1 scaled from the cm ruler (research row)', '+-0.5', note='slot channel width (drawn as the slot height)'),
    'group_cols': Dim(4, 'S3 photo 2-1: hole grids about four holes wide; slots in groups of four', '+-1', unit='count', note='holes or slots per group'),
}
d.update({
    'groups_across': Dim(5, 'est.: five groups across the block (the photo shows several groups on each cut face and four or five stepped slabs)', '+-1', unit='count', note='channel groups across the block in each layer'),
    'group_spacing': Dim(18.0, 'est.: group centers 18 mm apart leave 6 mm ribs between 12 mm wide groups', '+-4', note='group center spacing'),
    'slot_w': Dim(12.0, 'est.: slot groups as wide as a hole group', '+-4', note='slot width across the flow'),
    'layer_pitch': Dim(13.5, 'est.: alternating bands (round channels, slots) up the block', '+-3', note='band spacing'),
    'n_bands': Dim(6, 'est.: six alternating bands fill the 100 mm block with about 10 mm left at the top and bottom', '+-2', unit='count', note='bands up the block'),
})
v = lambda k: float(d[k].value)
MAT = 'nickel alloy (grade not stated; Alloy 625 density used)'
refpart.DENSITY.setdefault(MAT, 8.44)

# ---- geometry: cube centered in x and y, z = 0..B; fluid A in round channels along x, fluid B in slots along y ----
B, p, n = v('block'), v('pitch'), int(v('group_cols'))
ng, gs = int(v('groups_across')), v('group_spacing')
lp = v('layer_pitch')
nb = int(v('n_bands'))
centers_z = [B / 2 + (i - (nb - 1) / 2) * lp for i in range(nb)]  # alternating bands, A B A B ... from the bottom
offs = [(k - (n - 1) / 2) * p for k in range(n)]                 # four rows/columns per group
gcs = [(g - (ng - 1) / 2) * gs for g in range(ng)]              # group centers across the block
block = cq.Workplane("XY").box(B, B, B, centered=(True, True, False))
# fluid A: round channels along x (faces normal to x show hole grids)
pts_a = [(y0 + dy, zc + dz) for zc in centers_z[0::2] for y0 in gcs for dy in offs for dz in offs]
holes = cq.Workplane("YZ", origin=(-B / 2 - 1, 0, 0)).pushPoints(pts_a).circle(v('hole_d') / 2).extrude(B + 2)
# fluid B: groups of four stacked slots along y (faces normal to y show groups of parallel lines)
pts_b = [(x0, zc + dz) for zc in centers_z[1::2] for x0 in gcs for dz in offs]
slots = cq.Workplane("XZ", origin=(0, B / 2 + 1, 0)).pushPoints(pts_b).rect(v('slot_w'), v('slot_h')).extrude(B + 2)
block = block.cut(holes).cut(slots)
SHAPE = cq.Workplane("XY").add(block.val())

part = Part(
    slug='kaeri-1m-class-pbf-nickel-alloy-npp-heat-exchanger-impeller-prototypes', sources=S, dims=d,
    name='Nickel-alloy compact heat-exchanger block (one of five prototypes from KAERI\'s 1 m-class dual-laser PBF printer)',
    catalog_id='kaeri-1m-class-pbf-nickel-alloy-npp-heat-exchanger-impeller-prototypes',
    material=MAT,
    process='LPBF (dual-laser, 1 m x 0.5 m build area)',
    grade='D',
    grade_reason='Only the heat-exchanger block of this row is reconstructed (the impeller photo has no scale). The hole size and pitch and the slot width are scaled from the cm ruler lying on the block in KAERI\'s photo (S3 photo 2-1); the block size only roughly (it runs out of the frame). The photo shows the block already wire-cut in steps, and how the channel groups run through it is not readable, so the internal layout is a plausible two-fluid cross-flow core.',
    plausible=['two-fluid cross-flow layout: bands of round channels along x alternating with bands of stacked slots along y',
               'five groups of 4 x 4 round channels and five groups of four 12 mm slots per band; six bands',
               'the block drawn intact (the photo shows it sectioned in stair steps for display)'],
    pins_down=['near-cubic printed block on a thick build plate, cut in steps to show the inside (S3 photo 2-1)',
               'two kinds of passage: grids of small round channels (about 1.5 mm at 3.5 mm pitch) and groups of four thin slots (about 1 mm), on alternating faces (S3 photo 2-1)',
               'nickel alloy, printed on KAERI\'s 1 m-class dual-laser PBF printer (S3)'],
    still_guessed=['block size +-30 %: the edge under the ruler is at least 60 mm and runs out of the frame',
                   'channel routing, group counts, slot width across the flow, headers (none modeled)',
                   'alloy grade; the impeller shown in S3 photo 2-2 (open, about 7 full and 7 splitter blades, no scale) is not modeled'],
    min_wall=2.0,
    min_hole=1.0,
    section_axis='x',
    section_at=0.0,
    view=(1, -1, 0.8),
    role='Prototype of a compact two-fluid heat exchanger core for a nuclear power plant, printed to show the 1 m-class PBF printer and the reverse-engineering of discontinued plant parts (S2, S3)',
    method='KAERI\'s photo 2-1 (S3) shows the printed block on its build plate, cut in stair steps, with a cm ruler alongside. The ruler lies on the block, so the round channels (about 1.5 mm on a 3.5 mm pitch) and the slots (about 1 mm) scale well; the block itself (about 100 mm, near-cubic) runs out of the frame and scales only roughly. The cut faces show hole grids on faces of one orientation and groups of four parallel slots on the faces at right angles, which reads as a cross-flow core. The model is that core drawn intact: six bands up the block, alternately five 4 x 4 groups of round channels running along x and five groups of four stacked 12 x 1 mm slots running along y.',
    section_suggestion='a full-size 25 x 25 x 15 mm corner of the core with both channel kinds on D40',
    print_note='The 100 mm block fits FT-1 whole only at about 0.15x, where the 1.5 mm channels become about 0.2 mm and would not clear of powder. A full-size 25 x 25 x 15 mm corner of the core on D40 keeps the real channels: 1.5 mm round channels on a 3.5 mm pitch and 1 mm slots. Print with the round channels horizontal (they are self-supporting at 1.5 mm) and check that the flat 1 mm slot roofs bridge.',
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.05, angtol=0.2)
