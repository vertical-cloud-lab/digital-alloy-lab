"""3D-printed anti-debris filters on fuel-assembly bottom nozzles (Framatome, with Ringhals AB (Vattenfall)). Issue 576 (nuclear fission reference parts). Run: python build.py (CadQuery env)."""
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
    Source('S1', 'Framatome installs 3D-printed components at Ringhals NPP (news item)', 'Nuclear Engineering International', '2025-01-06',
           'https://neimagazine.com/?p=92290',
           'copyrighted, cited only', 'Ringhals 4, anti-debris filters, started September 2024, multi-year program, annual inspections, ECM conventional route, Framatome photo'),
    Source('S2', 'Expanding nuclear power layer by layer', 'RISE Research Institutes of Sweden', '2024',
           'https://www.ri.se/en/expanding-nuclear-power-layer-by-layer',
           'copyrighted, cited only', 'filters in four fuel bundles at Ringhals 4, mounted on bottom nozzle, about five-year fuel cycle'),
    Source('S3', 'BEAVRS: Benchmark for Evaluation and Validation of Reactor Simulations, specification rev. 2.0.2 (Westinghouse 4-loop PWR, 17x17 assemblies)', 'MIT Computational Reactor Physics Group', '2018',
           'https://github.com/mit-crpg/BEAVRS',
           'MIT license (benchmark repository)', '17x17 lattice: pin pitch 1.25984 cm, assembly pitch 21.50364 cm, guide tube outer radius 0.60198 cm'),
    Source('S4', 'AP1000 Design Control Document, Tier 2 Chapter 4 Reactor, Rev. 16, Table 4.1-1 (ADAMS ML071580895)', 'Westinghouse Electric Company / US NRC', '2007',
           'https://www.nrc.gov/docs/ML0715/ML071580895.pdf',
           'copyrighted, cited only', '17x17 overall assembly 8.426 x 8.426 in; rod pitch 0.496 in'),
]
d = {
    'filter_plate_width': Dim(214, 'est.: a 17 x 17 PWR bottom nozzle is about 214 mm square (S4: 8.426 in); the ~25 features in the S1 photo match 24 guide thimbles + 1 instrument tube of a 17 x 17 lattice', '+-5', unit='mm', note='filter plate width'),
    'guide_tube_positions': Dim(25, 'est.: S1 photo count (24 guide thimbles + 1 instrument tube for 17 x 17)', '+-1', unit='count', note='guide-tube positions'),
    'filter_thickness': Dim(15, 'est.: typical bottom-nozzle debris filter plate', '+-8', unit='mm', note='filter thickness'),
    'pitch': Dim(12.598, 'S3 (pin pitch 1.25984 cm, stated); S4 0.496 in', '+-0.01', note='17x17 rod pitch (sets the boss pattern)'),
    'sub_pitch': Dim(4.199, 'est.: perforation drawn as a uniform grid at one third of the rod pitch (3 x 3 openings per rod cell)', '+-1', note='perforation pitch'),
    'opening': Dim(2.4, 'est.: S1 photo shows a fine, uniform perforation (~1-3 mm, row estimate); drawn as square openings', '+-1', note='perforation opening (square)'),
    'boss_od': Dim(12.6, 'est.: solid boss filling one rod cell at each guide-thimble position (S3 guide tube OD 12.04 mm)', '+-1.5', note='boss diameter'),
    'screw_hole': Dim(9.0, 'est.: clearance for the thimble-screw head seen as a bullet-shaped feature in the S1 photo', '+-2', note='screw clearance hole'),
    'collar_od': Dim(13.6, 'est.: raised collar around each screw hole', '+-2', note='collar outer diameter'),
    'collar_h': Dim(3.0, 'est.: collars stand proud of the inlet face (S1 photo: raised bosses)', '+-2', note='collar height below the plate'),
    'leg_notch': Dim(32.0, 'est.: corner cut-outs clear of the nozzle corner legs (S1 photo shows the legs around the filter)', '+-8', note='corner notch size'),
}
v = lambda k: float(d[k].value)
refpart.DENSITY.setdefault('not stated (stainless steel assumed; 316L density used)', 7.95)

# ---- geometry: filter plate z = 0 .. t (inlet face at z = 0), collars below it ----
import nf_common as nfc  # noqa: E402
W, P, t = v('filter_plate_width'), v('pitch'), v('filter_thickness')
gt = [nfc.lattice_xy(rc, P) for rc in nfc.GT_17x17] + [nfc.lattice_xy(nfc.INSTRUMENT_17x17, P)]
assert len(gt) == int(v('guide_tube_positions'))
sp, op = v('sub_pitch'), v('opening')
nsub = 3 * 17
plate = cq.Workplane("XY").rect(W, W).extrude(t)
plate = plate.cut(cq.Workplane("XY").workplane(offset=-1).rarray(sp, sp, nsub, nsub).rect(op, op).extrude(t + 2))
# solid bosses back in at the guide-thimble cells, screw clearance holes and collars on the inlet face
plate = plate.union(cq.Workplane("XY").pushPoints(gt).circle(v('boss_od') / 2).extrude(t))
plate = plate.union(cq.Workplane("XY").workplane(offset=-v('collar_h')).pushPoints(gt).circle(v('collar_od') / 2).extrude(v('collar_h') + 0.5))
plate = plate.cut(cq.Workplane("XY").workplane(offset=-v('collar_h') - 1).pushPoints(gt).circle(v('screw_hole') / 2).extrude(t + v('collar_h') + 2))
# corner notches clear of the nozzle legs
ln = v('leg_notch')
c = W / 2 - ln / 2 + 0.5
plate = plate.cut(cq.Workplane("XY").workplane(offset=-v('collar_h') - 1).pushPoints([(c, c), (-c, c), (c, -c), (-c, -c)])
                  .rect(ln + 1, ln + 1).extrude(t + v('collar_h') + 2))
SHAPE = cq.Workplane("XY").add(plate.val())

part = Part(
    slug='framatome-am-anti-debris-filter-ringhals-4', sources=S, dims=d,
    name='3D-printed anti-debris filter on a 17x17 PWR fuel-assembly bottom nozzle (Framatome with Ringhals AB, Ringhals 4)',
    catalog_id='framatome-am-anti-debris-filter-ringhals-4',
    material='not stated (stainless steel assumed; 316L density used)',
    process='AM, process not stated [S1] (est.: LPBF)',
    grade='D',
    grade_reason='No dimension is public. The Framatome photo in S1 shows an assembly bottom with a finely perforated filter face, corner legs and about 25 bullet-shaped features at the 17 x 17 guide-tube positions, but the caption does not say the pictured filter is the printed one. The size is the standard 17 x 17 nozzle envelope (S4) and the lattice is from S3; the perforation and thickness are estimates.',
    plausible=['perforation drawn as a uniform grid of 2.4 mm square openings at one third of the rod pitch (3 x 3 per rod cell), about 2,300 openings',
               'solid bosses with 9 mm screw clearance holes and 3 mm collars at the 25 guide-thimble and instrument positions',
               '15 mm plate thickness and 32 mm corner notches for the nozzle legs'],
    pins_down=['anti-debris filters mounted on the bottom nozzles of four fuel assemblies at Ringhals 4, in a multi-year program from September 2024 with annual visual inspections (S1, S2)',
               'a finely perforated filter face around about 25 features at the guide-tube positions of a 17 x 17 lattice (photo, S1)',
               '17 x 17 lattice pitch 12.598 mm (S3) and nozzle envelope 8.426 in square (S4)'],
    still_guessed=['whether the photo shows the printed filter', 'perforation size and form', 'thickness (+-8 mm)', 'how the filter is fixed to the nozzle'],
    min_wall=1.8,
    min_hole=2.4,
    section_axis='y',
    section_at=0.5,
    view=(1, -1, -0.9),
    role='Debris filter on the bottom nozzle of a PWR fuel assembly: traps debris in the coolant at the base of the assembly before it can damage the fuel rods (S1).',
    method='A 214 mm square plate (the 17 x 17 nozzle envelope, S4) with a uniform field of square openings at one third of the rod pitch (S3), cut in one boolean as a rectangular array; the 25 guide-thimble and instrument cells are filled back with solid bosses carrying screw clearance holes and short collars on the inlet face, as the bullet-shaped features in Framatome\'s photo (S1, not committed) suggest; the corners are notched for the nozzle legs. Viewed from below (inlet side), like the photo.',
    section_suggestion='a full-size 3 x 3-cell patch with one guide-thimble boss (38 x 38 x 15 mm) fits D40 as is',
    print_note='The filter is 214 mm square, beyond FT-1. A full-size 3 x 3-cell patch with a boss (38 x 38 x 15 mm) fits the D40 plate and carries the 2.4 mm openings with 1.8 mm ligaments; print it with the openings vertical. Finer real perforation (1-2 mm, est.) would be close to FT-1\'s powder-removal limit.',
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.05, angtol=0.2)
