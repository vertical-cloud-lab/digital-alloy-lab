"""Intermediate heat exchanger downcomer (inner flow tube of the liner assembly) (Oak Ridge National Laboratory for Idaho National Laboratory's MARVEL project (DOE-NE AMMT program)). Issue 576 (nuclear fission reference parts). Run: python build.py (CadQuery env)."""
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
    Source('S1', 'Fabrication of a Liner Assembly for the MARVEL Microreactor (ORNL/TM-2024/3332, M3CR-22OR0405011)', 'Oak Ridge National Laboratory, DOE-NE AMMT program', '2024-04',
           'https://info.ornl.gov/sites/publications/Files/Pub211575.pdf (record https://www.ornl.gov/publication/fabrication-liner-assembly-marvel-microreactor)',
           'US-gov public domain', 'Fig. 1 MARVEL illustration; Fig. 2 exploded view of liner and downcomer in the IHX; Table 1 printers, envelopes and alloys; Fig. 3 shortened Inconel 625 downcomer; Fig. 4-6 shortened oversize 316L LPBF liner, machining, blue-light deviation maps, fit with downcomer; Fig. 7-8 shortened 316L DED liner; Fig. 9-11 full-height Inconel 718 liner and downcomer and deviation maps'),
    Source('S2', 'MARVEL microreactor (program web page)', 'Idaho National Laboratory', '2026',
           'https://inl.gov/marvel/',
           'US-gov public domain', 'program context: MARVEL is a DOE microreactor test platform at INL'),
]
d = {
    'downcomer_printed_height': Dim(425, 'S1: printer needs at least ~425 mm vertical capacity for the 316L downcomer (stated), est. part height <= 425 mm; checked on S1 Fig. 9b, where the full-height downcomer is about 0.67x the ~620 mm liner standing beside it (about 415 mm)', '+-25', unit='mm', note='downcomer overall length, modeled as 425 mm'),
    'shortened_downcomer_height': Dim(207, 'est.: about one-third of full height like the shortened liner (S1)', '+-30', unit='mm', note='shortened downcomer height (record only: the full-height design is modeled)'),
    'downcomer_outer_diameter': Dim(125, 'est.: must fit inside the ~60 mm liner (est.) with clearance; scale from S1 Fig. 3 and 6; refined: the liner tube is about 133 mm OD with a 2 mm wall (see the liner row), and in S1 Fig. 9b the finned body is 0.94x the width of the liner tube beside it', '+-8', unit='mm', note='diameter across the fin tips (the research row estimated 45 +-20 mm)'),
}
d.update({
    'tube_od': Dim(90, 'est.: S1 Fig. 3b and 9b, the bore is about 0.45x the funnel mouth; tube with a thin wall inside the fins', '+-12', note='central tube outer diameter'),
    'tube_wall': Dim(2.5, 'est.: thin printed wall, like the ~2 mm liner wall (S1)', '+-1', note='central tube wall'),
    'fin_n': Dim(8, 'est.: S1 Fig. 3a and 9a show eight thin radial fins along the body', '+-2', unit='count', note='number of fins'),
    'fin_t': Dim(2.5, 'est.: S1 Fig. 3a and 9a', '+-1', note='fin thickness'),
    'funnel_od': Dim(172, 'est.: S1 Fig. 9b, the machined funnel is about 0.76x the 219 mm upper liner cylinder in the same photo; S1 Fig. 3 and 6, the funnel flange of the shortened pair sits inside the liner flare', '+-15', note='funnel rim outer diameter'),
    'funnel_angle': Dim(33, 'est.: same as the liner cone it nests in (liner row: S1 Fig. 5 color maps)', '+-5', unit='deg', note='funnel outer surface angle from the horizontal'),
    'funnel_wall': Dim(3.0, 'est.: S1 Fig. 9b, machined funnel', '+-1', note='funnel wall thickness'),
    'rim_land': Dim(4.0, 'est.: short cylindrical land at the funnel rim', '+-2', note='funnel rim land height'),
})
v = lambda k: float(d[k].value)

# ---- geometry: axis z, plain lower end at z = 0, funnel rim at z = L (in-service orientation) ----
L = v('downcomer_printed_height')
Rt, Rb = v('tube_od') / 2, v('tube_od') / 2 - v('tube_wall')
Rf, Rfin = v('funnel_od') / 2, v('downcomer_outer_diameter') / 2
th = math.radians(v('funnel_angle'))
tf = v('funnel_wall')
zf = L - v('rim_land') - (Rf - Rt) * math.tan(th)  # where the funnel leaves the tube
body = (cq.Workplane("XZ").polyline([(0, 0), (Rt, 0), (Rt, zf), (Rf, L - v('rim_land')), (Rf, L), (0, L)]).close()
        .revolve(360, (0, 0, 0), (0, 1, 0)))
# eight radial fins; under the funnel they run on as gussets (trimmed by the mouth cut below)
zfin = zf + (Rfin - Rt) * math.tan(th)
fins = None
for k in range(int(v('fin_n'))):
    f = (cq.Workplane("XY").box(Rfin - Rt + 1.0, v('fin_t'), zfin, centered=(False, True, False)).translate((Rt - 1.0, 0, 0))
         .rotate((0, 0, 0), (0, 0, 1), 360.0 * k / v('fin_n') + 22.5))
    fins = f if fins is None else fins.union(f)
body = body.union(fins)
# bore through the tube, and the funnel mouth (inner cone parallel to the outer one, tf thick)
body = body.cut(cq.Workplane("XY").workplane(offset=-1).circle(Rb).extrude(L + 2))
dz = tf / math.cos(th)
rim_in = Rf - tf
mouth = (cq.Workplane("XZ").polyline([(0, zf + (Rb - Rt) * math.tan(th) + dz), (Rb, zf + (Rb - Rt) * math.tan(th) + dz),
                                      (rim_in, zf + (rim_in - Rt) * math.tan(th) + dz), (rim_in, L + 1), (0, L + 1)]).close()
         .revolve(360, (0, 0, 0), (0, 1, 0)))
body = body.cut(mouth)
SHAPE = cq.Workplane("XY").add(body.val())

part = Part(
    slug='ornl-lpbf-in625-in718-marvel-ihx-downcomer', sources=S, dims=d,
    name='MARVEL intermediate heat exchanger downcomer (full-height design: finned tube with a top funnel)',
    catalog_id='ornl-lpbf-in625-in718-marvel-ihx-downcomer',
    material='316L',
    process='LPBF',
    grade='D',
    grade_reason='S1 gives no downcomer dimension; its length follows from the stated ~425 mm printer height needed for a one-piece downcomer, and its diameters are scaled from photos against the liner, which is itself scaled from photos. Material is the alloy S1 recommends for the real part, 316L; the demonstrators were Inconel 625 (shortened) and Inconel 718 (full height).',
    plausible=['eight 2.5 mm radial fins running the full length and continuing as gussets under the funnel',
               'a 90 mm central tube with a 2.5 mm wall',
               'a 3 mm funnel wall at 33 degrees, matching the liner cone',
               'plain lower end with no feature'],
    pins_down=['finned tubular body with a funnel flange at one end (S1 Fig. 3, 6, 9)',
               'it slides into the liner and the funnel sits in the liner flare (S1 Fig. 6b)',
               'a one-piece downcomer needs about 425 mm of printer height (S1, stated)',
               'individually replaceable, immersed in liquid metal (S1)'],
    still_guessed=['every diameter (fin tips +-8 mm, funnel +-15 mm, tube +-12 mm)', 'fin count and thickness', 'length +-25 mm'],
    min_wall=2.5,
    min_hole=32.0,
    section_axis='y',
    section_at=0.0,
    view=(1, -1, 2.0),
    role='Inner flow tube of the MARVEL IHX liner assembly: hangs in the liner from its funnel and routes coolant down inside the liner; individually replaceable [S1]',
    method='Full-height design in its service orientation (funnel up). A revolved body (tube plus a 33-degree funnel that nests in the liner cone) carries eight radial fins that center it in the liner bore; the bore and the funnel mouth are then cut, which leaves the fins running on as gussets under the funnel. The demonstrators differ: the shortened Inconel 625 downcomer (about one-third height, EOS M290) was printed funnel-down with a waffle support filling the mouth (S1 Fig. 3); the full-height Inconel 718 downcomer was printed beside the liner in the X Line and its mouth machined (Fig. 9).',
    section_suggestion='a full-size 11 mm tall 90-degree ring sector of the finned tube (tube wall and two fins, about 88 x 33 mm) on T3',
    print_note='At 425 x 172 mm the downcomer fits FT-1 only at about 0.08x, where its 2.5 mm fins would be 0.2 mm, at the edge of FT-1\'s resolution. Print a full-size slice instead: an 11 mm tall 90-degree ring sector of the finned tube on T3 (about 88 x 33 mm), or a 15 mm tall funnel-to-fin gusset corner on D40, to test the thin fins and the 33-degree funnel overhang. S1 printed it funnel-down on a waffle support; funnel-up avoids that support, but the funnel underside then becomes a 33-degree overhang carried by the gussets.',
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.05, angtol=0.2)
