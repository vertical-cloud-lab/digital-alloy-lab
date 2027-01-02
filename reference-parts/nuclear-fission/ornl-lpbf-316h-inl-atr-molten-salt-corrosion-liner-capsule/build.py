"""In situ molten-salt corrosion liner capsule (printed liner with as-printed and machined inner surfaces) (Oak Ridge National Laboratory for Idaho National Laboratory (DOE-NE AMMT program)). Issue 576 (nuclear fission reference parts). Run: python build.py (CadQuery env)."""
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
    Source('S1', 'Additively Manufactured Components for Nuclear Power Applications (ORNL/TM-2026/4722)', "Oak Ridge National Laboratory, DOE-NE AMMT program (work package 'Component Manufacturing and Demonstrations from AM 316 SS', FY26)", '2026-09',
           'https://www.osti.gov/biblio/3413706 (full text https://www.osti.gov/servlets/purl/3413706; ORNL page https://www.ornl.gov/?p=232479)',
           'US-gov public domain', 'Fig. 1 radiolysis capsule parts and assembly; Fig. 2 Renishaw AM250 batch (30 capsule tubes, 15 down tubes, 20 corrosion capsules); Fig. 3 ex situ corrosion capsule; Fig. 4 17 M2-printed corrosion capsules; Fig. 5 liner print-and-machine sequence; Fig. 6 five ATR corrosion liners and two sectioned liners; Fig. 7-12 support styles, GOM 3D-scan deviation maps and in situ imaging of liner distortion'),
]
d = {
    'liner_base_outer_radius': Dim(10.1, 'S1 Fig. 11a (CAD model diametric section: the outer wall turns vertical at x = +-10.1 mm and the dome is a hemisphere from z = 0 to ~10 mm); S1 Fig. 12b print radii run to ~10 mm', '+-0.2', unit='mm',
                                   note='outer radius of the body and hemispherical base (the research row had estimated 8 +-3 mm before Fig. 11a was read)'),
    'liner_length': Dim(117, 'S1 Fig. 6a photo of five liners, scaled against the 20.2 mm body OD (length/OD 5.8-5.9); the S1 Fig. 5 schematic is stubbier (~5.1)', '+-8', unit='mm', note='overall liner length'),
    'collar_od': Dim(21.6, 'S1 Fig. 6a, scaled (top collar ~1.07 x the body width); S1 Fig. 5 and 6b show a top collar', '+-0.5', unit='mm', note='top collar OD'),
    'collar_h': Dim(3.5, 'S1 Fig. 6a (~4 mm) and Fig. 5 (~3 mm), scaled', '+-1', unit='mm', note='top collar height'),
    'wall_final': Dim(2.0, 'S1 Fig. 6b sectioned liners, scaled against the body OD (1.6-2.4 mm)', '+-0.5', unit='mm', note='finished wall (as-printed lower zone and machined upper zone)'),
    'machining_stock': Dim(0.5, 'est.: S1 Fig. 5 draws the as-printed bore undersized above the as-printed zone, then machined out to the lower bore', '+-0.3', unit='mm', note='radial machining stock left in the upper bore as printed'),
    'as_printed_zone_h': Dim(64, 'S1 Fig. 6b half-machined liner: the as-printed surface covers ~0.55 of the length from the bottom (the S1 Fig. 5 schematic shows a shorter zone)', '+-10', unit='mm', note='height of the lower bore left as printed'),
    'support_length': Dim(10, 'S1 Sec. 2.4 (stated: 10 mm enhanced supports, 500 um radial rectangles, chosen)', '+-0', unit='mm', note='support length under the dome (not modeled; removed after printing)'),
    'swelling_threshold_radius': Dim(5.5, 'S1 Sec. 2.4 (stated: swelling anomaly above a print radius of about 5.5 mm on standard supports)', '+-0.5', unit='mm', note='recorded; explains why the dome needs rigid supports'),
}
v = lambda k: float(d[k].value)
refpart.DENSITY.setdefault('316H', 7.95)

# ---- geometry: the liner as printed (before INL machines the upper bore), axis z, dome down ----
Ro = v('liner_base_outer_radius')
L = v('liner_length')
ch = v('collar_h')
ri = Ro - v('wall_final')
ri_top = ri - v('machining_stock')
z_step = v('as_printed_zone_h')

outer = (cq.Workplane("XY").sphere(Ro).translate((0, 0, Ro))
         .union(cq.Workplane("XY").workplane(offset=Ro).circle(Ro).extrude(L - ch - Ro))
         .union(cq.Workplane("XY").workplane(offset=L - ch).circle(v('collar_od') / 2).extrude(ch)))
inner = (cq.Workplane("XY").sphere(ri).translate((0, 0, Ro))
         .union(cq.Workplane("XY").workplane(offset=Ro).circle(ri).extrude(z_step - Ro))
         .union(cq.Workplane("XY").workplane(offset=z_step - 0.01).circle(ri_top).extrude(L - z_step + 1)))
SHAPE = outer.cut(inner)
SHAPE = SHAPE.rotate((0, 0, 0), (0, 1, 0), 90)  # lay along x for the render (printed upright, dome down)

part = Part(
    slug='ornl-lpbf-316h-inl-atr-molten-salt-corrosion-liner-capsule', sources=S, dims=d,
    name='In situ molten-salt corrosion liner for the INL Advanced Test Reactor (LPBF 316H, as printed, before half-machining the bore)',
    catalog_id='ornl-lpbf-316h-inl-atr-molten-salt-corrosion-liner-capsule',
    material='316H',
    process='LPBF',
    grade='C',
    grade_reason=('The 20.2 mm body diameter and hemispherical base come from the CAD-model section plotted in S1 Fig. 11a (an axis '
                  'in mm); the length, collar, wall and the as-printed zone are scaled from S1 photos (Fig. 6a-b) against that '
                  'diameter. No dimension is stated in the text.'),
    plausible=['0.5 mm radial machining stock in the upper bore (S1 Fig. 5 shows the step, not its size)'],
    pins_down=['test-tube liner with a downward-facing hemispherical base and a top collar, printed upright (S1 Fig. 5-6)',
               'outer radius ~10.1 mm and a hemispherical dome (S1 Fig. 11a CAD section)',
               'upper bore machined, lower bore left as printed so one liner compares both surfaces (S1 Fig. 5, 6b)'],
    still_guessed=['length (117 mm, photo-scaled, +-8)', 'wall thickness (2.0 +-0.5 mm)', 'where the as-printed zone ends (photo and schematic disagree)',
                   'the outer capsule hardware at INL that the liner sits in (not described)'],
    min_wall=2.0,
    min_hole=15.2,
    section_axis='y',
    section_at=0.0,
    view=(1, -1.6, 0.9),
    role='Liner that holds molten salt or fuel salt during an in-reactor corrosion test in the INL Advanced Test Reactor, so that corrosion on an as-printed 316H surface and a machined 316H surface can be compared in one test [S1]',
    method=('Solid of revolution of the liner as printed: a hemispherical base of the outer radius read off the CAD-model section '
            'in S1 Fig. 11a, a straight body and a top collar scaled from the five printed liners in S1 Fig. 6a. Inside, the lower '
            'bore is the finished bore (left as printed) and the upper bore is undersized by a machining stock, as S1 Fig. 5 draws '
            'it; INL then machines the upper bore to the lower one (S1 Fig. 6b shows a fully machined and a half-machined liner). '
            'The 10 mm radial-rectangle supports under the dome (S1 Fig. 7b) are removed after printing and are not modeled. '
            'Laid along x for the render; it is printed upright, dome down.'),
    section_suggestion='the lower 15 mm of the liner (the downward-facing dome, 20.2 mm across) upright on the D40 plate, on supports, to repeat S1\'s dome-distortion test',
    print_note=('At 21.6 x 117 mm the liner fits FT-1 only at about half scale lying down. The interesting full-size piece is the dome: '
                'print the lower 15 mm upright on D40 with the dome facing down on short rigid supports, then compare its profile '
                'with the CAD as S1 did with a GOM scan (S1 found the dome distorting on compliant supports above a print radius of '
                'about 5.5 mm).'),
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.05, angtol=0.2)
