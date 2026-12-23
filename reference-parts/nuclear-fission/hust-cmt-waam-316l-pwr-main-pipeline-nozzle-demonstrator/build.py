"""316L nozzles deposited directly on a large-curvature PWR main pipeline by CMT wire-arc AM (feasibility demonstrator) (Huazhong University of Science and Technology). Issue 576 (nuclear fission reference parts). Run: python build.py (CadQuery env)."""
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
    Source('S1', 'Fabrication of 316L nuclear nozzles on the main pipeline with large curvature by CMT wire arc additive manufacturing and self-developed slicing algorithm', 'Huazhong University of Science and Technology; Materials Science and Engineering: A, vol. 820, article 141539 (Elsevier)', '2021-07',
           'https://doi.org/10.1016/j.msea.2021.141539',
           'copyrighted, cited only', 'abstract (read via the Semantic Scholar record): 316L nozzles deposited directly on a large-curvature PWR main pipeline by WAAM-CMT; delta-ferrite fractions; 25 C and 350 C tensile results vs ASTM A370'),
    Source('S2', 'OpenAlex work record for DOI 10.1016/j.msea.2021.141539', 'OpenAlex', '2021-06-04',
           'https://api.openalex.org/works/doi:10.1016/j.msea.2021.141539',
           'CC0 (metadata)', 'institutions (Huazhong University of Science and Technology; State Key Laboratory of Materials Processing and Die & Mould Technology) and online publication date 2021-06-04'),
    Source('S3', 'A Review of the Latest Developments in the Field of Additive Manufacturing Techniques for Nuclear Reactors', 'Nuclear Power Institute of China (Crystals 2022, 12, 918, MDPI)', '2022-06-28',
           'https://doi.org/10.3390/cryst12070918',
           'CC BY 4.0', 'Section 2, p. 3: cites this work as WAAM fabrication of 316L nuclear nozzles on a large-curvature PWR pipe with a self-developed slicing algorithm'),
]
d = {
    'pipe_id': Dim(736.6, 'est.: typical 3-loop PWR hot leg (29 in ID); the paper\'s pipe size is not known from the abstract (S1)', '+-150 (could be a reduced mock-up)', note='main pipeline inside diameter'),
    'pipe_wall': Dim(63.5, 'est.: typical PWR main coolant pipe wall (about 2.5 in)', '+-25', note='main pipeline wall thickness'),
    'nozzle_od': Dim(90, 'est.: small branch nozzle plausible for a laboratory WAAM feasibility build', '+-50', note='nozzle outside diameter'),
    'nozzle_h': Dim(80, 'est.', '+-50', note='nozzle height above the pipe crown'),
    'nozzle_wall': Dim(15, 'est.: several CMT bead widths', '+-8', note='nozzle wall thickness'),
}
d.update({
    'seg_len': Dim(360, 'est.: pipe section about two nozzle diameters either side of the nozzle (research row)', '+-100', note='length of the pipe section modeled'),
    'seg_angle': Dim(60, 'est.: only a 60 deg arc of the pipe wall around the crown is modeled, to keep the nozzle legible; the specimen may be a full pipe ring or a reduced mock-up', '+-60', unit='deg', note='arc of the pipe wall modeled'),
    'fuse_depth': Dim(10, 'est.: the nozzle solid is run 10 mm into the pipe wall so the deposit and the pipe are one solid (no bore through the pipe wall is stated)', '+-5', note='nozzle overlap into the pipe wall (modeling only)'),
})
v = lambda k: float(d[k].value)
refpart.DENSITY.setdefault('316L', 7.95)

# ---- geometry: pipe axis along x, crown at +z; nozzle axis along z on the crown ----
Ro = v('pipe_id') / 2 + v('pipe_wall')
Ri = v('pipe_id') / 2
L = v('seg_len')
half = math.radians(v('seg_angle') / 2)
ring = cq.Workplane("YZ").circle(Ro).circle(Ri).extrude(L).translate((-L / 2, 0, 0))
# keep the arc within +-seg_angle/2 of the crown: intersect with a wedge (prism over the 2D sector)
R_big = Ro + 50
wedge = (cq.Workplane("YZ").polyline([(0, 0), (R_big * math.sin(-half) / math.cos(half), R_big),
                                      (R_big * math.sin(half) / math.cos(half), R_big)]).close()
         .extrude(L + 2).translate((-L / 2 - 1, 0, 0)))
pipe = ring.intersect(wedge)
rn = v('nozzle_od') / 2
rb = rn - v('nozzle_wall')
z_top = Ro + v('nozzle_h')
z0 = Ro - v('fuse_depth')
nozzle = cq.Workplane("XY").workplane(offset=z0).circle(rn).extrude(z_top - z0)
# bore only above the pipe's outer surface: the deposit starts on the curved surface (saddle-shaped first layers)
outer_cyl = cq.Workplane("YZ").circle(Ro).extrude(L + 2).translate((-L / 2 - 1, 0, 0))
bore = cq.Workplane("XY").workplane(offset=z0).circle(rb).extrude(z_top - z0 + 1).cut(outer_cyl)
body = pipe.union(nozzle).cut(bore)
SHAPE = cq.Workplane("XY").add(body.val())
SADDLE = Ro - math.sqrt(Ro ** 2 - rn ** 2)

part = Part(
    slug='hust-cmt-waam-316l-pwr-main-pipeline-nozzle-demonstrator', sources=S, dims=d,
    name='316L branch nozzle deposited by CMT wire-arc AM directly on a curved PWR main-pipeline section (feasibility demonstrator)',
    catalog_id='hust-cmt-waam-316l-pwr-main-pipeline-nozzle-demonstrator',
    material='316L',
    process='WAAM (CMT wire-arc DED) on a non-planar spatial path',
    grade='D',
    grade_reason='Only the abstract is public (S1); it gives no dimension of the pipe or the nozzles. The model is a typical-class branch nozzle stub grown on a section of a PWR hot-leg-sized pipe, as the research row suggests.',
    plausible=['pipe 736.6 mm ID with a 63.5 mm wall (a typical 3-loop PWR hot leg)', 'nozzle 90 mm OD, 15 mm wall, 80 mm tall, one per specimen, on the crown',
               'a 60 deg arc of the pipe wall, 360 mm long, standing for the pipe the nozzles were deposited on'],
    pins_down=['316L nozzles deposited directly on the outer surface of a large-curvature PWR main pipeline by CMT WAAM with a self-developed spatial slicing path (S1)',
               'studied as deposited: delta-ferrite fractions, no hot cracks, tensile at 25 C and 350 C above the ASTM A370 criteria (S1)'],
    still_guessed=['every dimension: pipe and nozzle sizes, nozzle count and spacing, whether the pipe is full size or a mock-up',
                   f'"large curvature" in the title suggests a pipe that is small relative to the nozzle, or a bend; on the hot-leg-sized pipe drawn here the saddle under the nozzle is only {SADDLE:.1f} mm deep',
                   'whether the pipe wall is bored through under the nozzle (not stated; drawn solid)', 'wire-arc bead texture on the nozzle (not modeled)'],
    min_wall=15.0,
    min_hole=60.0,
    section_axis='y',
    section_at=0.0,
    view=(1, -1, 0.7),
    role='Branch nozzle on a PWR reactor coolant main pipeline, grown in place by wire-arc AM to avoid forging and welding a separate nozzle (S1, est. role)',
    method='A 60 deg, 360 mm long arc of a hot-leg-sized pipe wall (736.6 mm ID, 63.5 mm wall) with a 90 mm OD, 15 mm wall nozzle stub standing 80 mm on the crown. The nozzle solid runs 10 mm into the pipe wall so the two are one solid, and its bore is cut only above the pipe\'s outer surface, so the bottom of the bore follows the saddle-shaped surface the first CMT layers were laid on. All sizes are typical-class estimates (S1 is abstract-only).',
    section_suggestion='a full-size 35 mm piece of the nozzle wall where it meets the pipe (15 mm wall on a curved base), 15 mm tall, on D40',
    print_note='The demonstrator is hundreds of millimeters across, far beyond FT-1, and it is a wire-arc part: its 15 mm walls and bead texture come from a process FT-1 does not use. If a coupon is wanted, print a full-size 35 mm piece of the nozzle wall on its curved base on D40 to compare LPBF 316L with the as-deposited WAAM structure reported in S1.',
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.05, angtol=0.2)
