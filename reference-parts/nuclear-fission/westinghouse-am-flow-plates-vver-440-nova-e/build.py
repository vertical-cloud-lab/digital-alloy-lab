"""Top and bottom flow plates of the VVER-440 fuel assembly (AM, serial production) (Westinghouse Electric Sweden AB (Westinghouse Electric Company)). Issue 576 (nuclear fission reference parts). Run: python build.py (CadQuery env)."""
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
    Source('S1', 'Westinghouse Produces 1,000th Additive Manufacturing Component for VVER-440 Fuel', 'Westinghouse Electric Company', '2024-03-20',
           'https://info.westinghousenuclear.com/news/westinghouse-produces-1000-additive-manufacturing-component-for-vver-440-fuel',
           'copyrighted, cited only', '1,000th AM fuel flow plate; serial production; photo of hexagonal flow plate'),
    Source('S2', 'A New VVER-440 Fuel Design for Energy Security in the European Union and Ukraine (WNE 2025 innovation award entry)', 'Westinghouse Electric Sweden AB', '2025',
           'https://www.world-nuclear-exhibition.com/content/dam/sitebuilder/ref/wne/wne-2025/innovation-awards/pdf%20westinghouse.pdf.coredownload.604555296.pdf',
           'copyrighted, cited only', "NOVA E-5 data (3.2 m, 214 kg, 126 rods, 8 grids); section 'Additively Manufactured Top- and Bottom Flow Plates'; >1,500 made; Figures 3 and 5"),
    Source('S3', 'TopFuel 2018 paper A0205 (Loviisa VVER-440 fuel)', 'European Nuclear Society TopFuel 2018', '2018',
           'https://old.euronuclear.org/events/topfuel/topfuel2018/fullpapers/TopFuel2018-A0205-fullpaper.pdf',
           'copyrighted, cited only', 'NOT OPENED (server refused); search summary: GEN-II VVER-440 assembly 126 rods, rod pitch 12.3 mm'),
    Source('S4', 'Additive Manufacturing at Westinghouse (2023 NRC Workshop on AMTs for Nuclear Applications), ADAMS ML23324A243', 'Westinghouse Electric Company / US NRC', '2023-10',
           'https://www.nrc.gov/docs/ML2332/ML23324A243.pdf',
           'copyrighted, cited only', 'EOS M 290 (250 x 250 x 325 mm build volume; 718, 316L, 304, 17-4PH, MS-1); TPD installed Byron 1 March 2020, outage 25 inspection, removal expected after Cycle 27; StrongHold AM thresholds; VVER-440 AM top flow plate; AM PWR bottom nozzle (Spire) tests'),
    Source('S5', 'EP 2428964 A1, Working cassette for a nuclear reactor (VVER-440 type, background section)', 'Novosibirsk Chemical Concentrates Plant, Mashinostroitelny Zavod and TVEL (applicants)', '2012-03-14',
           'https://patents.google.com/patent/EP2428964A1/en',
           'copyrighted, cited only', 'background: standard VVER-440 cassette of 126 rods, 9.1 mm OD, triangular step 12.2 mm, eleven honeycomb spacers; an embodiment uses a 145.5 mm turn-key (across-flats) size'),
]
d = {
    'fuel_rod_count': Dim(126, 'S2 (stated)', '+-0', unit='count', note='fuel rod count: 6 rings around the central tube (6+12+18+24+30+36 = 126)'),
    'fuel_assembly_length': Dim(3200, 'S2 (3.2 m, stated)', '+-50', unit='mm', note='fuel assembly length (context)'),
    'rod_pitch_triangular': Dim(12.2, 'S5 (12.2 mm step, stated for the standard VVER-440 cassette)', '+-0.1', unit='mm', note='rod pitch (triangular); sets the rib spacing'),
    'plate_across_flats': Dim(141, 'est.: fits inside a casing of ~144-145.5 mm across flats (145.5 mm per a patent embodiment [S5]) minus wall', '+-4', unit='mm', note='plate across flats'),
    'fuel_rod_od': Dim(9.1, 'S5 (stated)', '+-0.05', unit='mm', note='fuel rod OD (context: the ribs pass over the rod ends)'),
    'n_ribs': Dim(6, 'est.: photo (S1) shows 5-6 concentric hexagonal ribs; one rib over each of the 6 rod rings', '+-1', unit='count', note='concentric hexagonal ribs'),
    'rib_w': Dim(3.0, 'est.: photo (S1), ribs narrow compared with the 10.6 mm spacing between rod rings', '+-1', note='rib width'),
    'rib_h': Dim(12.0, 'est.: photo (S1), ribs about 4x as tall as they are wide', '+-5', note='rib and spoke height'),
    'rim_w': Dim(4.0, 'est.: photo (S1), outer frame a little wider than the ribs', '+-1.5', note='outer rim width'),
    'rim_h': Dim(16.0, 'est.: photo (S1), outer frame taller than the ribs', '+-6', note='outer rim height'),
    'spoke_w': Dim(4.0, 'est.: photo (S1), six radial spokes a little wider than the ribs', '+-1.5', note='spoke width'),
    'hub_od': Dim(18.0, 'est.: central boss around the central tube (tube size not in the opened sources)', '+-4', note='hub outer diameter'),
    'hub_bore': Dim(11.0, 'est.: central tube bore (not in the opened sources)', '+-2', note='hub bore'),
    'pin_d': Dim(6.0, 'est.: photo (S1), pins at the six corners; S4 says the printed plate replaces 7 pieces and the welding of pins', '+-2', note='corner pin diameter'),
    'pin_h': Dim(18.0, 'est.: photo (S1)', '+-8', note='corner pin height above the rim'),
}
v = lambda k: float(d[k].value)

# ---- geometry: top flow plate, z = 0 at the bottom of the ribs; hexagons with corners on +-x (the rod rows run along x) ----
p, W = v('rod_pitch_triangular'), v('plate_across_flats')
R_out = W / math.sqrt(3)  # circumradius of the outer hexagon
c30 = math.sqrt(3) / 2


def hex_ring(r_mid, w, h, z0=0.0):
    """Hexagonal ring of constant perpendicular width w, centerline circumradius r_mid."""
    dr = w / 2 / c30
    return (cq.Workplane("XY").workplane(offset=z0).polygon(6, 2 * (r_mid + dr)).extrude(h)
            .cut(cq.Workplane("XY").workplane(offset=z0 - 1).polygon(6, 2 * (r_mid - dr)).extrude(h + 2)))


rw, rh = v('rib_w'), v('rib_h')
body = hex_ring(R_out - v('rim_w') / 2 / c30, v('rim_w'), v('rim_h'))  # outer flats at plate_across_flats
for k in range(1, int(v('n_ribs')) + 1):
    body = body.union(hex_ring(k * p, rw, rh))
# six radial spokes from the hub to the rim corners
r_in_rim = R_out - v('rim_w') / c30
for i in range(6):
    sp = (cq.Workplane("XY").center((r_in_rim + 1.0) / 2, 0).rect(r_in_rim + 1.0, v('spoke_w')).extrude(rh)
          .rotate((0, 0, 0), (0, 0, 1), 60 * i))
    body = body.union(sp)
body = body.union(cq.Workplane("XY").circle(v('hub_od') / 2).extrude(rh))
body = body.cut(cq.Workplane("XY").workplane(offset=-1).circle(v('hub_bore') / 2).extrude(rh + 2))
# pins standing on the six rim corners (printed in one piece with the plate, S4)
r_pin = R_out - v('pin_d') / 2 / c30 - 0.1  # pin as far out as the 120-degree rim corner allows
pins = [(r_pin * math.cos(math.radians(60 * i)), r_pin * math.sin(math.radians(60 * i))) for i in range(6)]
body = body.union(cq.Workplane("XY").workplane(offset=v('rim_h') - 0.5).pushPoints(pins).circle(v('pin_d') / 2).extrude(v('pin_h') + 0.5)
                  .faces(">Z").edges().chamfer(1.0))
SHAPE = cq.Workplane("XY").add(body.val())

part = Part(
    slug='westinghouse-am-flow-plates-vver-440-nova-e', sources=S, dims=d,
    name='Top flow plate of the VVER-440 fuel assembly, LPBF 316L (Westinghouse, NOVA E fuel; serial production)',
    catalog_id='westinghouse-am-flow-plates-vver-440-nova-e',
    material='316L',
    process='LPBF (est.; process not stated); Westinghouse prints 316L on an EOS M 290 (S4); solution heat treated (S2)',
    grade='D',
    grade_reason='Only assembly-level data are stated (126 rods, S2; 12.2 mm triangular pitch and 9.1 mm rods, S5). The plate itself is drawn from a photo without a scale object (S1): concentric hexagonal ribs over the rod rings, six spokes and six corner pins. All plate sizes are estimates.',
    plausible=['one hexagonal rib over each of the six rod rings (the ribs retain the rods, S4), 3 mm wide and 12 mm tall',
               'outer rim, hub and corner pins sized from the photo by eye', 'no notches, holes or chamfers beyond the pin tips'],
    pins_down=['VVER-440 hexagonal assembly with 126 rods in six rings around a central tube on a 12.2 mm triangular pitch (S2, S5)',
               'printed in 316L; one printed plate replaces 7 pieces and eliminates the welding of pins; retains the fuel rods in accident scenarios (S4)',
               'concentric hexagonal ribs tied by six radial spokes with pins at the corners (photo, S1)',
               'serial production since 2023 (Rivne 2 region), over 1,500 flow plates made (S1, S2, S4)'],
    still_guessed=['across flats (+-4 mm), rib and rim heights (+-5 mm)', 'rib, spoke and rim widths (+-1.5 mm)', 'pin size and the hub and central-tube bore'],
    min_wall=3.0,
    min_hole=11.0,
    section_axis='y',
    section_at=5.0,
    view=(1, -1, 1.2),
    role='Top end plate of a VVER-440 fuel assembly: passes the coolant out of the 126-rod bundle and holds the rods down if they try to lift in an accident (S4).',
    method='Rod rings are fixed by the stated 12.2 mm triangular pitch (S5) and the 126-rod count (S2): ring k of the lattice is a hexagon of circumradius k x 12.2 mm, and the model puts one 3 mm rib over each of the six rings, so every rod end sits under a rib. The open frame, six spokes from the hub to the corners and the six corner pins follow the Westinghouse photo (S1, not committed); "combines 7 pieces into 1" and "eliminates welding of pins" (S4) read as a plate plus six pins printed as one part. The bottom flow plate (the trefoil lattice in the same photo) is not modeled.',
    section_suggestion='a full-size 60-degree sector from the hub to one corner pin (about 82 x 47 x 34 mm), cut to 11 mm tall for T3; or the corner with its pin and two rib ends on D40',
    print_note='The plate is about 141 mm across flats: beyond FT-1. A full-size sector or a corner with its pin is the useful piece: the 3 x 12 mm ribs and the pin printed integrally are what removed the welds (S4). The 316L ribs are easy for LPBF; the pin tops need no support when printed upright.',
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.05, angtol=0.2)
