"""Intermediate heat exchanger liner (long thin-walled liner with a conical upper portion) (Oak Ridge National Laboratory for Idaho National Laboratory's MARVEL project (DOE-NE AMMT program)). Issue 576 (nuclear fission reference parts). Run: python build.py (CadQuery env)."""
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
    'overall_length': Dim(620, 'S1 (stated ~620 mm)', '+-10', unit='mm', note='overall length (full height)'),
    'wall_thickness': Dim(2.0, 'S1 (stated ~2 mm)', '+-0.3', unit='mm', note='wall thickness'),
    'radial_clearance_to_housing': Dim(0.1, 'S1 (stated 0.05-0.15 mm)', '+-0.05', unit='mm', note='radial clearance to housing (record only: the housing is not modeled)'),
    'shortened_liner_length': Dim(207, 'est.: about one-third of ~620 mm (S1)', '+-20', unit='mm', note='shortened liner length (record only: the full-height design is modeled)'),
    'bottom_stub_diameter': Dim(19.05, 'S1 (stated 0.75 in stub the DED liner was built on)', '+-0.1', unit='mm', note='bottom stub diameter (DED build); used here only as a scale check, the stub is a build fixture and is not modeled'),
    'liner_outer_diameter': Dim(133, 'est.: not stated; scale from S1 Fig. 4-9 photos (the shortened LPBF liner fit the 250 mm M2 plate with 3 mm stock per side); refined: S1 Fig. 10 photo of the full-height liner, tube 124 px against 577 px for the stated ~620 mm length; checked on S1 Fig. 7a, where the DED liner tube is 7.0x the stated 0.75 in (19.05 mm) stub = 133 mm', '+-8', unit='mm', note='liner tube outer diameter (the research row estimated 60 +-25 mm)'),
}
d.update({
    'upper_od': Dim(219, 'S1 Fig. 10 photo, scaled: upper cylinder 1.645x the tube width (204 px vs 124 px)', '+-12', note='upper cylinder outer diameter'),
    'upper_h': Dim(133, 'S1 Fig. 10 photo, scaled: upper cylinder 0.215 of the overall length', '+-10', note='upper cylinder height'),
    'cone_angle': Dim(33, 'S1 Fig. 5b-c color maps of the machined shortened liner (the clean view of the cone; on the full-height liner of Fig. 10 the cone is hidden in its support skirt), cone rise 34 px over 52 px of radius; S1 sec. 1 calls it a significant low-angle conical overhang', '+-5', unit='deg', note='cone angle from the horizontal'),
    'dome_depth': Dim(28, 'S1 Fig. 5b color map: the closed end is about 0.42x the tube radius deep (56 px over a 133.5 px radius), drawn semi-elliptical', '+-8', note='closed bottom end depth'),
})
v = lambda k: float(d[k].value)

# ---- geometry: one revolved wall, axis z, closed end at z = 0, open top at z = H ----
H, w = v('overall_length'), v('wall_thickness')
R1, R2 = v('liner_outer_diameter') / 2, v('upper_od') / 2
th = math.radians(v('cone_angle'))
hd = v('dome_depth')
hc = (R2 - R1) * math.tan(th)
z1 = H - v('upper_h') - hc   # top of the straight tube, start of the cone
z2 = H - v('upper_h')        # end of the cone
Ri1, Ri2 = R1 - w, R2 - w
z1i = z1 - w * math.tan(th) + w / math.cos(th)
z2i = z2 - w * math.tan(th) + w / math.cos(th)


def dome(a, b, z0, n=12):
    return [(a * math.sin(t), z0 + b * (1 - math.cos(t))) for t in [k * (math.pi / 2) / n for k in range(1, n + 1)]]


outer = (cq.Workplane("XZ").moveTo(0, 0).spline(dome(R1, hd, 0.0), tangents=[(1, 0), (0, 1)], includeCurrent=True)
         .lineTo(R1, z1).lineTo(R2, z2).lineTo(R2, H).lineTo(0, H).close().revolve(360, (0, 0, 0), (0, 1, 0)))
inner = (cq.Workplane("XZ").moveTo(0, w).spline(dome(Ri1, hd - w, w), tangents=[(1, 0), (0, 1)], includeCurrent=True)
         .lineTo(Ri1, z1i).lineTo(Ri2, z2i).lineTo(Ri2, H + 1).lineTo(0, H + 1).close().revolve(360, (0, 0, 0), (0, 1, 0)))
SHAPE = cq.Workplane("XY").add(outer.cut(inner).val())

part = Part(
    slug='ornl-am-316l-in718-marvel-ihx-liner', sources=S, dims=d,
    name='MARVEL intermediate heat exchanger liner (full-height design: thin-walled tube, low-angle cone, upper cylinder)',
    catalog_id='ornl-am-316l-in718-marvel-ihx-liner',
    material='316L',
    process='LPBF',
    grade='C',
    grade_reason='S1 states the overall length (~620 mm), the ~2 mm wall and the housing clearance, but no diameter. The diameters, cone and closed end are scaled from S1 photos and blue-light color maps against the stated length, and the tube diameter is confirmed independently against the stated 0.75 in DED build stub (S1 Fig. 7a). Material is the design alloy, 316L (S1); the full-height demonstrator was printed in Inconel 718 and the shortened ones in 316L.',
    plausible=['semi-elliptical closed end (the color map shows a rounded end about 0.42x the tube radius deep)',
               'plain open top edge with no lip or flange'],
    pins_down=['~620 mm overall length, ~2 mm walls, 0.05-0.15 mm clearance to the IHX housing (S1, stated)',
               'long tube, a low-angle conical overhang near the top and a wider upper cylinder (S1 Fig. 2, 9, 10)',
               'tube diameter: two independent photo scalings agree (620 mm length in Fig. 10; 19.05 mm stub in Fig. 7a), both 133 mm',
               'one closed end (S1 Fig. 5, 8)'],
    still_guessed=['diameters +-6 %, cone angle +-5 deg, closed-end shape and depth',
                   'how the upper cylinder joins the cone (the full-height demonstrator was printed as a lower liner and a separate upper liner ring and assembled, S1 Fig. 9)'],
    min_wall=2.0,
    min_hole=129.0,
    section_axis='y',
    section_at=0.0,
    view=(1, -1, 2.0),
    role='Replaceable liner inside each of the four MARVEL intermediate heat exchanger housings: heat passes from the liquid-metal coolant through the housing and the 2 mm liner wall, with a 0.05-0.15 mm gap between them; the downcomer hangs inside it [S1]',
    method='Full-height design, revolved as one 2 mm wall about the axis: a semi-elliptical closed end, a 133 mm tube, a 33-degree cone and a 219 mm upper cylinder, open at the top, 620 mm overall. Diameters and the upper-cylinder height are scaled from the full-height liner photo (S1 Fig. 10) against the stated 620 mm length; the cone angle and closed-end depth from the color maps of the machined shortened liner (S1 Fig. 5), because on the full-height part the cone is hidden in its support skirt. The demonstrators differ: the shortened liners are about one-third height (cone and closed end with a short tube); the LPBF one was printed 3 mm oversize on each wall in 316L and machined (S1 Fig. 4-5); the DED one was printed net shape in 316L onto a 0.75 in stub with about 2.4 mm walls (Fig. 7-8); and the full-height Inconel 718 liner was printed as a lower liner and a separate upper ring, then assembled (Fig. 9).',
    section_suggestion='a full-size 35 mm arc of the cone-to-tube transition (2 mm wall, 33-degree overhang) on D40, 15 mm tall',
    print_note='The 620 mm liner fits FT-1 only at about 0.05x, where the 2 mm wall would be 0.1 mm, below FT-1\'s resolution. Print a full-size piece instead: a 35 mm wide, 15 mm tall arc of the wall where the tube turns into the 33-degree cone. That is the low-angle overhang S1 identifies as the hard feature (it needed supports and caused elliptical distortion on the full-height print).',
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.05, angtol=0.2)
