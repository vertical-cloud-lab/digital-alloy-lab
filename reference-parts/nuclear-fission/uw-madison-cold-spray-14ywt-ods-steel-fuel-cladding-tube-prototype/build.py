"""Freestanding ODS ferritic steel (14YWT) fuel cladding tube made by cold spray, prototype (University of Wisconsin-Madison with University of California-Berkeley, Oak Ridge National Laboratory and Los Alamos National Laboratory). Issue 576 (nuclear fission reference parts). Run: python build.py (CadQuery env)."""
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
    Source('S1', 'Development of Innovative Manufacturing Approach for Oxide-Dispersion Strengthened (ODS) Steel Cladding Tubes using a Low Temperature Spray Process (Advanced Methods for Manufacturing Newsletter, Issue 12, pp. 8-10)', 'University of Wisconsin-Madison with University of California-Berkeley, Oak Ridge National Laboratory and Los Alamos National Laboratory / US DOE Office of Nuclear Energy NEET AMM program', '2020-09',
           'https://www.energy.gov/sites/default/files/2021/02/f82/ne-amm-newletter-sep-2020.pdf',
           'copyrighted, cited only', 'p. 8-9 text: cold-spray-manufactured 14YWT ODS steel tube and flats, ~1.2 mm wall in a single pass, 0.03% porosity, post-deposition heat treatment 800-1100 C, heavy-ion irradiation to 110 dpa at 500 C, FeCrAl and Cr cold-spray coatings in development; Fig. 1 photo of the tube and flats next to a ruler and an SEM cross-section of the tube wall (200 um scale bar); Fig. 2 TEM images as-deposited and after 1100 C / 1 h'),
]
d = {
    'wall': Dim(1.2, 'S1 p. 8 (stated, "about 1.2 mm", achieved in a single pass)', '+-0.2', note='wall thickness'),
    'length': Dim(208.0, 'S1 Fig. 1 photo, scaled from the ruler under the tube: its two scales are 2.54:1 apart, so inch and centimeter; the tube spans 8.2 in (about 1120 px at 137 px per inch in a 4x copy)', '+-6', note='tube length'),
    'od': Dim(11.0, 'S1 Fig. 1 photo, same ruler: the tube is about 59 px tall in the 4x copy at 5.4 px per mm (edges blurred by about 1.5 mm at the published resolution)', '+-1.5', note='outside diameter (the research row estimated 9.5 mm)'),
}
v = lambda k: float(d[k].value)
MAT = 'ODS steel (14YWT)'
refpart.DENSITY.setdefault(MAT, 7.80)

# ---- geometry: plain tube along x, square-cut ends ----
L, ro = v('length'), v('od') / 2
tube = cq.Workplane("YZ").circle(ro).circle(ro - v('wall')).extrude(L).translate((-L / 2, 0, 0))
SHAPE = cq.Workplane("XY").add(tube.val())

part = Part(
    slug='uw-madison-cold-spray-14ywt-ods-steel-fuel-cladding-tube-prototype', sources=S, dims=d,
    name='Freestanding ODS ferritic steel (14YWT) fuel cladding tube made by cold spray, prototype',
    catalog_id='uw-madison-cold-spray-14ywt-ods-steel-fuel-cladding-tube-prototype',
    material=MAT,
    process='cold spray (solid-state powder deposition), freestanding tube in a single pass, then heat treated',
    grade='C',
    grade_reason='The 1.2 mm wall is stated (S1). Length and outside diameter are scaled from S1 Fig. 1, a photo of the tube lying on a ruler whose inch and centimeter scales can be told apart by their 2.54:1 spacing even though the digits are not legible.',
    plausible=['square-cut plain ends (no end plugs or chamfers are visible at the published resolution)'],
    pins_down=['freestanding straight tube with a uniform wall of about 1.2 mm (S1)', 'about 208 mm long and 11 mm outside diameter (S1 Fig. 1, ruler-scaled)',
               '14YWT ODS ferritic steel from gas-atomized powder; heat treated at 800-1100 C after deposition (S1)'],
    still_guessed=['outside diameter +-1.5 mm (blurred edges in a 344 px wide published figure)', 'wall uniformity and ovality', 'the ODS flats in the same figure are not modeled'],
    min_wall=1.2,
    min_hole=8.6,
    section_axis='y',
    section_at=0.0,
    view=(0.6, -1, 0.5),
    role='Fuel rod cladding tube for Generation IV reactors: holds the fuel and fission products at higher temperature and radiation damage than LWR cladding sees (S1)',
    method='A plain tube: the stated 1.2 mm wall, with the length and outside diameter read off S1 Fig. 1 against the ruler under the tube. The ruler\'s upper and lower scales are 2.54:1 apart (137 and 54 px per major division in a 4x copy), so one is inches and the other centimeters with mm labels; the tube spans 8.2 in (208 mm) and is about 11 mm across.',
    section_suggestion='a full-size 15 mm long ring of the tube standing on D40, or a 100 mm length lying on T3 (11 mm tall)',
    print_note='The 208 mm tube fits FT-1 whole only at about 0.55x on T3, where the 1.2 mm wall would be 0.65 mm. Full size, a 100 mm length lying on the T3 plate is just 11 mm tall (the plate\'s limit), or a ring stands on D40. Printing it tests a thin-walled cladding geometry in LPBF, not the cold-spray route; FT-1 has no ODS powder, so use 316L.',
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.05, angtol=0.2)
