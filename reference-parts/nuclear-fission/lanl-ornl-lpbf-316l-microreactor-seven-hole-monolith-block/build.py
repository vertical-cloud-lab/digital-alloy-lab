"""Microreactor hex-block test article (LPBF 316L, seven holes, UAM-embedded sensors) (Los Alamos, Oak Ridge and Idaho national laboratories, DOE-NE Microreactor Program). Issue 576 (nuclear fission reference parts). Run: python build.py (CadQuery env)."""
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
    Source('S1', 'Performance of Microreactor Test Article with Embedded Sensors during Testing in the Single Primary Heat Extraction and Removal Emulator (ORNL/TM-2022/2619, milestone M3AT-22OR0804011)', 'Oak Ridge National Laboratory with Idaho National Laboratory, DOE-NE Microreactor Program', '2022-09',
           'https://doi.org/10.2172/1886457',
           'US-gov public domain', 'Sec. 2.2 hex block design (seven through holes, heaters ~18 mm from center, LPBF 316L on an EOS M400-4 at LANL, UAM sensor embedding); Fig. 2 machined sensor channels, SS304 foils, end view of the seven holes (photo); Fig. 3 photo and axial schematic (280 mm long, embedded region 25 mm from each end, sensor positions); Fig. 4 transverse cross-section schematic (hex, holes, sensor channels); Sec. 2.3 SPHERE setup and 24 h temperature profile; Sec. 3 strain, temperature and heat-pipe efficiency results; Sec. 3.2 heater diameter (6.35 mm = half the heater diameter), 279 mm block height, ~3 mm from embedded TC to the outer surface'),
]
d = {
    'block_length': Dim(280.0, 'S1 Fig. 3 caption (stated; 279 mm in Sec. 3.2)', '+-1', unit='mm', note='block length'),
    'heater_hole_radius_from_center': Dim(18.0, "S1 Sec. 2.2 (stated '~18 mm from the center')", '+-0.5', unit='mm', note='heater hole radius from center'),
    'cartridge_heater_diameter': Dim(12.7, 'S1 Sec. 3.2 (stated: 6.35 mm is half the heater diameter)', '+-0.1', unit='mm', note='cartridge heater diameter'),
    'across_flats': Dim(57.0, 'S1 Fig. 4 scaled from the stated 18 mm heater radius (622 px flat-to-flat vs 196 px radius at 300 dpi; across corners 716 px = 65.7 mm)', '+-2', unit='mm', note='across flats'),
    'heater_hole_diameter': Dim(14.7, 'S1 Fig. 4 scaled (outer edge of the BN paste ring, 160 px at 300 dpi)', '+-0.8', unit='mm', note='heater hole diameter'),
    'heat_pipe_hole_diameter': Dim(16.5, 'S1 Fig. 4 scaled (heat-pipe ring outer edge, 180 px at 300 dpi)', '+-1', unit='mm', note='heat pipe hole diameter'),
    'embedded_region_offset_from_each_end': Dim(25.0, 'S1 Fig. 3 caption (stated)', '+-1', unit='mm', note='embedded region offset from each end'),
    'floating_fiber_channel_width': Dim(1.6, 'est.: S1 Fig. 4 inset, scaled roughly against the top heater arc (inset scale uncertain)', '+-0.5', unit='mm', note='floating fiber channel width'),
    'floating_fiber_channel_depth': Dim(1.6, 'est.: S1 Fig. 4 inset (U-shaped channel about as deep as wide)', '+-0.8', unit='mm', note='floating fiber channel depth'),
    'floating_fiber_channel_offset_from_face_': Dim(6.0, 'est.: S1 Fig. 4 inset (channels either side of the embedded TCs, inside the embedded fibers)', '+-2', unit='mm', note='floating fiber channel offset from face center'),
    'uam_foil_cover_over_the_channels': Dim(1.0, "est.: 'multiple foils' welded over the sensors (S1 Sec. 2.2); foil count and thickness not stated", '+-0.5', unit='mm', note='UAM foil cover over the channels'),
}
v = lambda k: float(d[k].value)

# ---- geometry ----
L = v('block_length')
AF = v('across_flats')
AC = AF / math.cos(math.radians(30))  # across corners of the regular hexagon
R_H = v('heater_hole_radius_from_center')
D_H = v('heater_hole_diameter')
D_HP = v('heat_pipe_hole_diameter')
E0 = v('embedded_region_offset_from_each_end')
CW = v('floating_fiber_channel_width')
CD = v('floating_fiber_channel_depth')
CX = v('floating_fiber_channel_offset_from_face_')
COVER = v('uam_foil_cover_over_the_channels')
assert D_H > v('cartridge_heater_diameter')  # the heater hole clears the 12.7 mm heater (BN paste gap)

# Hexagonal prism along Z (bottom end z = 0, top end z = L). polygon() puts corners on +-X, so flats face +-Y,
# as in S1 Fig. 4 (flats top and bottom); the sensor face is the +Y flat.
body = cq.Workplane("XY").polygon(6, AC).extrude(L)
# seven through holes: the central heat-pipe hole and six heater holes behind the flats (30, 90, 150 ... deg)
heater_pts = [(R_H * math.cos(math.radians(30 + 60 * k)), R_H * math.sin(math.radians(30 + 60 * k))) for k in range(6)]
holes = cq.Workplane("XY").pushPoints(heater_pts).circle(D_H / 2).extrude(L)
holes = holes.union(cq.Workplane("XY").circle(D_HP / 2).extrude(L))
body = body.cut(holes)
# two vacant 'floating fiber' channels under the UAM foil cover on the +Y face: from the bottom end of the
# embedded region (z = E0) out through the top end, where the sensors exit (S1 Fig. 3)
y_top = AF / 2 - COVER
chan = (cq.Workplane("XY").pushPoints([(-CX, y_top - CD / 2), (CX, y_top - CD / 2)])
        .rect(CW, CD).extrude(L - E0).translate((0, 0, E0)))
body = body.cut(chan)
SHAPE = body

part = Part(
    slug='lanl-ornl-lpbf-316l-microreactor-seven-hole-monolith-block', sources=S, dims=d,
    name='Microreactor hex-block test article (LPBF 316L, seven holes, UAM-embedded sensors)',
    catalog_id='lanl-ornl-lpbf-316l-microreactor-seven-hole-monolith-block',
    material='316L',
    process='LPBF (EOS M400-4) + UAM sensor embedding',
    grade='C',
    grade_reason=('The 280 mm length, the ~18 mm heater radius and the 12.7 mm heater diameter are stated in the text (S1). '
                  'The across-flats size and the two hole diameters are not: they are scaled from the transverse schematic '
                  '(S1 Fig. 4) against the stated 18 mm radius. The schematic looks drawn to scale, since its heaters scale to '
                  '13.0 mm against the stated 12.7 mm, but it is still a figure, so the grade is C. The sensor channels are rough estimates.'),
    plausible=['two vacant floating-fiber channels, 1.6 x 1.6 mm, 6 mm either side of the sensor-face center under a 1 mm foil cover, '
               'open at the top end (channels are shown in S1 Fig. 2a and Fig. 4; sizes and depth estimated)'],
    pins_down=['280 mm long hexagonal block (S1 Fig. 3)', 'seven through holes: central heat pipe plus six heaters on an ~18 mm radius (S1 Sec. 2.2)',
               '12.7 mm cartridge heaters (S1 Sec. 3.2)', 'heaters sit behind the flats, sensor face on one flat (S1 Fig. 4)',
               'embedded-sensor region from 25 mm below the top end to 25 mm above the bottom end (S1 Fig. 3)'],
    still_guessed=['across flats (~57 mm, scaled, +-2 mm)', 'heater and heat-pipe hole diameters (scaled, +-1 mm)',
                   'sensor channel sizes, depth and positions; the filled TC and fiber grooves under the foils are not modeled',
                   'any end chamfers, fixturing features or other details not shown'],
    min_wall=1.0,
    min_hole=1.6,
    section_axis='z',
    section_at=140.0,
    view=(1, -1, 0.8),
    role="Electrically heated stand-in for a section of a heat-pipe microreactor's monolithic core block: one central Na heat pipe, six cartridge heaters that simulate fuel, and embedded fiber-optic and thermocouple sensors [S1]",
    method=('The report (S1) states the 280 mm length, that the seven holes are one central heat-pipe hole and six heater holes ~18 mm from '
            'the center, and the 12.7 mm heater diameter. Its transverse schematic (Fig. 4, rendered at 300 dpi) was measured in pixels: '
            'the heater circles sit on a 196 px radius, which is the stated 18 mm, so 0.092 mm/px. At that scale the drawn heaters are 13.0 mm '
            '(12.7 mm stated), which shows the schematic is close to scale. The hexagon is 622 px flat to flat (57 mm) and 716 px corner to '
            'corner (65.7 mm, a regular hexagon of 56.9 mm across flats). The heater holes, to the outer edge of the BN paste ring, are 14.7 mm '
            'and the heat-pipe ring is 16.5 mm. The model is a regular hexagonal prism with the seven through holes, flats at +-Y '
            'as in Fig. 4, and the heaters behind the flats. Two vacant floating-fiber channels run under the foil cover on the +Y sensor face, from the bottom end of the '
            'embedded region out through the top end. The embedded TC and fiber grooves are filled by the sensors and SS304 foils, so they '
            'are not modeled.'),
    section_suggestion='a full-size 11 mm slice of the hex block (57 mm across flats with all seven holes) does not fit T3 (51 mm deep); a 0.8x slice fits T3, or print a full-size 40 mm x 11 mm wedge with the heat-pipe hole, two heater holes and the sensor face',
    print_note=('The 280 mm block does not fit FT-1 whole. The useful coupon is a slice across the block: the hexagon is 57 mm across flats '
                'and 65.7 mm across corners, so a full-size slice is 10 mm too deep for the T3 plate (47 mm usable). Print the slice at '
                '0.8x (45.6 mm across flats, 11 mm tall, axis vertical) on T3, or print a full-size 11 mm tall wedge containing the '
                'central hole, two heater holes and the sensor face with its channels. The 2.4 mm ligament between the heater and '
                'heat-pipe holes and the 1.6 mm channels are well above FT-1\'s resolution. Axis-vertical holes print round without supports.'),
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.05, angtol=0.2)
