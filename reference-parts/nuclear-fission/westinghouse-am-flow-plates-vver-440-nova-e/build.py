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
           'copyrighted, cited only', '1,000th AM fuel flow plate; serial production; photo of both printed plates (left: bottom plate seen from its skirt side; right: top plate), measured against the rod pitch'),
    Source('S2', 'A New VVER-440 Fuel Design for Energy Security in the European Union and Ukraine (WNE 2025 innovation award entry)', 'Westinghouse Electric Sweden AB', '2025',
           'https://www.world-nuclear-exhibition.com/content/dam/sitebuilder/ref/wne/wne-2025/innovation-awards/pdf%20westinghouse.pdf.coredownload.604555296.pdf',
           'copyrighted, cited only', "NOVA E-5 data (3.2 m, 214 kg, 126 rods, 8 grids); section 'Additively Manufactured Top- and Bottom Flow Plates' (>1,500 made, safety related, AM removes welding steps); Figure 5 (page 3): CAD of both plates labeled 'Top Flow Plate: 7 components machined and welded -> 1 AM-printed component' and 'Bottom Flow Plate, NOVA E-5/E-6: 2 components -> 1 AM-printed component; support rim thickness increased, height reduced; bypass holes moved to bottom nozzle', with a side view and isometric views measured here"),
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
# Scale: S1 photo (1250 x 833 px) and S2 Figure 5 (1889 x 681 px image on page 3). Every in-plane size is scaled
# from the 12.2 mm rod pitch (S5): the bottom plate's holes sit on the rod lattice, the top plate's six rings are
# evenly spaced at the rod-ring spacing 12.2 x sqrt(3)/2 = 10.57 mm, and the slots in the bottom plate's rim sit at
# 0.5 and 2.5 pitches from each face center (S2 side view: 15.7 and 79.4 px, ratio 1:5.07), which gives that
# view's scale (31.7 px per pitch).
d = {
    'fuel_rod_count': Dim(126, 'S2 (stated)', '+-0', unit='count', note='fuel rod count: 6 rings around the central tube (6+12+18+24+30+36 = 126)'),
    'fuel_assembly_length': Dim(3200, 'S2 (3.2 m, stated)', '+-50', unit='mm', note='fuel assembly length (context)'),
    'rod_pitch_triangular': Dim(12.2, 'S5 (12.2 mm step, stated for the standard VVER-440 cassette; S3 summary says 12.3 mm)', '+-0.1', unit='mm', note='rod pitch (triangular); the scale for every in-plane size below'),
    'fuel_rod_od': Dim(9.1, 'S5 (stated)', '+-0.05', unit='mm', note='fuel rod OD (context)'),
    # ---- bottom flow plate (S1 left plate, S2 Figure 5 right half) ----
    'bp_lattice_positions': Dim(127, 'S2 Fig. 5 iso view: the corner-to-corner row has 6 cells, the hub and 6 cells; S1 photo: 13 hole rows between the flats', '+-0', unit='count', note='bottom plate: 126 rod holes plus the center (central tube) on the rod lattice'),
    'bp_across_flats': Dim(137.0, 'S2 Fig. 5 side view: one face is 6.55 pitches long (207 px at 31.7 px per pitch); iso view gives 134-137 mm (corner-to-corner 12.7-12.9 pitches)', '+-3', note='bottom plate across flats'),
    'bp_height': Dim(32.5, 'S2 Fig. 5 side view: 84.5 px = 2.66 pitches', '+-2', note='bottom plate overall height (top face to the free edge of the support rim)'),
    'bp_plate_t': Dim(16.0, 'S2 Fig. 5 side view: the see-through window at the foot of each rim slot starts 41.5 px (1.31 pitches) below the top', '+-2', note='perforated plate thickness (top face to the underside)'),
    'bp_face_t': Dim(6.0, 'est.: S2 Fig. 5 shows round cells on the top face; the S1 photo shows separate tubes on the underside; depth of the change not visible', '+-3', note='solid face sheet under the top face (the rest of the plate thickness is tubes)'),
    'bp_wall_t': Dim(2.6, 'S1 photo: the outer hole row sits about 0.2 pitch (2.5 mm) inside the rim inner face; with bp_across_flats', '+-1', note='support rim (skirt) wall thickness'),
    'bp_bore_d': Dim(5.5, 'S1 photo, left plate: hole 0.42-0.48 of the 12.2 mm pitch (S5), measured along and across the rows', '+-0.6', note='rod-position hole'),
    'bp_boss_od': Dim(9.4, 'S1 photo, left plate: ring boss 0.70-0.85 of the 12.2 mm pitch (S5)', '+-0.9', note='tube (ring boss) OD on the underside'),
    'bp_flow_d': Dim(5.6, 'est.: S2 Fig. 5 top face shows round cells between the rod holes about as large as the rod holes; one cell per lattice triangle, ligaments about 1.5 mm', '+-1', note='flow hole at each lattice triangle center (210; none in the six triangles around the center)'),
    'bp_center_d': Dim(8.4, 'S2 Fig. 5 iso view: center hole 0.69 of the pitch (14.5 px at 21.0 px per pitch)', '+-1.5', note='central hole through the face'),
    'bp_center_cbore_d': Dim(13.8, 'S1 photo, left plate: center counterbore 1.13 of the pitch on the underside', '+-1.5', note='central counterbore from the underside, through the tube layer'),
    'bp_hub_od': Dim(17.0, 'est.: solid hub around the counterbore, merging with the six inner tubes (S1 photo shows a solid area there)', '+-3', note='hub OD in the tube layer'),
    'bp_slot_w': Dim(3.4, 'S2 Fig. 5 side view: 8.5-9 px = 0.27 of the pitch', '+-0.5', note='rim slot width (24 slots, 4 per face at 0.5 and 2.5 pitches from the face center)'),
    'bp_slot_len': Dim(17.7, 'S2 Fig. 5 side view: 46 px = 1.45 pitches from the top edge, round end', '+-1.5', note='rim slot length from the top face'),
    'bp_vent_d': Dim(3.1, 'S2 Fig. 5 side view: 8 px = 0.25 of the pitch; S1 photo shows three per face near the free edge', '+-0.5', note='small rim hole (18, 3 per face at the face center and +-30 mm)'),
    'bp_vent_z': Dim(3.1, 'S2 Fig. 5 side view: center 8 px above the free edge', '+-0.6', note='small rim hole height above the free edge'),
    'bp_vent_off': Dim(30.0, 'S2 Fig. 5 side view: 78 px = 2.46 pitches from the face center', '+-1.5', note='offset of the outer small rim holes along a face'),
    # ---- top flow plate (S1 right plate, S2 Figure 5 left half) ----
    'tp_n_rings': Dim(6, 'S1 photo and S2 Fig. 5: six concentric hexagonal rings, evenly spaced (12 rib spacings of 32.8 px across the photo); open hexagon inside ring 1', '+-0', unit='count', note='concentric hexagonal rings'),
    'tp_ring_spacing': Dim(10.57, 'pitch x sqrt(3)/2 (S5): one ring over each rod ring, as the even photo spacing implies', '+-0.1', note='flat-to-flat spacing of the rings; ring 6 centerline is 126.8 mm across flats'),
    'tp_rib_w': Dim(1.5, 'S1 photo: front face 0.12-0.17 of the 10.57 mm ring spacing; S2 Fig. 5 iso: about 0.14', '+-0.4', note='ring rib width'),
    'tp_rib_h': Dim(5.0, 'S2 Fig. 5 iso view: rib side face 5.5 px at 1.09 px/mm in depth (view tilt 51 deg, from the ring spacing); S1 photo gives about 6 mm', '+-1.5', note='rib, spoke and corner boss height'),
    'tp_spoke_w': Dim(2.0, 'S1 photo: the horizontal spoke is about 0.5 mm (1.5 px) wider than the ribs', '+-0.5', note='radial spoke width (six spokes from the ring 1 corners to the corner bosses)'),
    'tp_boss_d': Dim(9.0, 'S1 photo: corner boss 0.82-0.93 of the ring spacing; S2 Fig. 5 iso: 7.5-9.8 mm', '+-1', note='corner boss diameter (at the ring 6 corners, 73.2 mm from the center)'),
    'tp_pin_d': Dim(5.0, 'S2 Fig. 5 iso view: 9 px at 21.6 px per pitch (0.41 pitch); S1 photo 4.3-5.1 mm', '+-0.7', note='corner pin diameter'),
    'tp_pin_len': Dim(28.0, 'S2 Fig. 5 iso view: about 28 px at 1.09 px/mm in depth; S1 photo about 30 mm from the plate turned about 25 deg', '+-5', note='corner pin length below the plate (pins on one side, as in S2 Fig. 5)'),
    'layout_gap': Dim(12.0, 'est.: modeling layout only, the two plates side by side', '+-0', note='gap between the plates in this model'),
}
v = lambda k: float(d[k].value)
c30 = math.sqrt(3) / 2
p = v('rod_pitch_triangular')

# ---- rod lattice: hexagons with corners on +-x, rod rows along x (parallel to the top and bottom flats) ----
a1, a2 = (p, 0.0), (p / 2, p * c30)
inside = lambda q, r: max(abs(q), abs(r), abs(q + r)) <= 6
lat = [(q, r) for q in range(-6, 7) for r in range(-6, 7) if inside(q, r)]
xy = lambda q, r: (q * a1[0] + r * a2[0], q * a1[1] + r * a2[1])
rods = [xy(q, r) for q, r in lat if (q, r) != (0, 0)]
tris = []
for q, r in [(q, r) for q in range(-7, 7) for r in range(-7, 7)]:
    for tri in (((q, r), (q + 1, r), (q, r + 1)), ((q + 1, r), (q, r + 1), (q + 1, r + 1))):
        if all(inside(*t) for t in tri) and (0, 0) not in tri:
            pts = [xy(*t) for t in tri]
            tris.append((sum(x for x, _ in pts) / 3, sum(y for _, y in pts) / 3))
assert len(lat) == 127 and len(rods) == 126 and len(tris) == 210, (len(lat), len(rods), len(tris))


def hex_ring(r_mid, w, h, z0=0.0):
    """Hexagonal ring of constant perpendicular width w, centerline circumradius r_mid."""
    dr = w / 2 / c30
    return (cq.Workplane("XY").workplane(offset=z0).polygon(6, 2 * (r_mid + dr)).extrude(h)
            .cut(cq.Workplane("XY").workplane(offset=z0 - 1).polygon(6, 2 * (r_mid - dr)).extrude(h + 2)))


def around(shape):
    """Six copies of a solid, turned in 60-degree steps about z."""
    return [shape.rotate((0, 0, 0), (0, 0, 1), 60 * i) for i in range(6)]


# ---- bottom flow plate: z = 0 at the free edge of the support rim, top face (rod side) at z = H ----
W, H, tp_, tf, tw = v('bp_across_flats'), v('bp_height'), v('bp_plate_t'), v('bp_face_t'), v('bp_wall_t')
zu = H - tp_  # underside of the perforated plate
half_in = W / 2 - tw  # rim inner face, from the center
bp = cq.Workplane("XY").polygon(6, 2 * W / 2 / c30).extrude(H)
bp = bp.cut(cq.Workplane("XY").workplane(offset=-1).polygon(6, 2 * half_in / c30).extrude(H - tf + 1))  # skirt cavity + tube layer
tube_h = tp_ - tf + 0.5
bp = bp.union(cq.Workplane("XY").workplane(offset=zu).pushPoints(rods).circle(v('bp_boss_od') / 2).extrude(tube_h))
bp = bp.union(cq.Workplane("XY").workplane(offset=zu).circle(v('bp_hub_od') / 2).extrude(tube_h))
bp = bp.cut(cq.Workplane("XY").workplane(offset=zu - 1).pushPoints(rods).circle(v('bp_bore_d') / 2).extrude(tp_ + 2))
bp = bp.cut(cq.Workplane("XY").workplane(offset=zu - 1).pushPoints(tris).circle(v('bp_flow_d') / 2).extrude(tp_ + 2))
bp = bp.cut(cq.Workplane("XY").workplane(offset=zu - 1).circle(v('bp_center_d') / 2).extrude(tp_ + 2))
bp = bp.cut(cq.Workplane("XY").workplane(offset=zu - 1).circle(v('bp_center_cbore_d') / 2).extrude(tp_ - tf + 1))
# rim slots (open at the top face, round end) and small holes near the free edge, made on the +y face and turned
sw, sl = v('bp_slot_w'), v('bp_slot_len')
y0, y1 = half_in - 0.3, W / 2 + 1.0
cutters = []
for xs in (-2.5 * p, -0.5 * p, 0.5 * p, 2.5 * p):
    slot = (cq.Workplane("XY").box(sw, y1 - y0, sl - sw / 2 + 1.0, centered=(True, False, False))
            .translate((xs, y0, H - sl + sw / 2))
            .union(cq.Workplane("XZ").workplane(offset=-y1).center(xs, H - sl + sw / 2).circle(sw / 2).extrude(y1 - y0)))
    cutters += around(slot.val())
for xs in (-v('bp_vent_off'), 0.0, v('bp_vent_off')):
    vent = cq.Workplane("XZ").workplane(offset=-y1).center(xs, v('bp_vent_z')).circle(v('bp_vent_d') / 2).extrude(y1 - y0)
    cutters += around(vent.val())
bp = bp.cut(cq.Workplane("XY").add(cq.Compound.makeCompound(cutters)))

# ---- top flow plate: pins below (as drawn in S2 Fig. 5), rings from z = pin length up ----
rw, rh, z0 = v('tp_rib_w'), v('tp_rib_h'), v('tp_pin_len')
tp = hex_ring(p, rw, rh, z0)
for k in range(2, int(v('tp_n_rings')) + 1):
    tp = tp.union(hex_ring(k * p, rw, rh, z0))
spoke = (cq.Workplane("XY").workplane(offset=z0).center(3.5 * p, 0).rect(5 * p, v('tp_spoke_w')).extrude(rh)).val()
for sp in around(spoke):
    tp = tp.union(cq.Workplane("XY").add(sp))
corners = [(6 * p * math.cos(math.radians(60 * i)), 6 * p * math.sin(math.radians(60 * i))) for i in range(6)]
tp = tp.union(cq.Workplane("XY").workplane(offset=z0).pushPoints(corners).circle(v('tp_boss_d') / 2).extrude(rh))
pins = (cq.Workplane("XY").pushPoints(corners).circle(v('tp_pin_d') / 2).extrude(z0 + 0.5)
        .faces("<Z").edges().chamfer(0.5))
tp = tp.union(pins)

# ---- layout: bottom plate on -x, top plate on +x, both standing on z = 0 ----
g = v('layout_gap')
bx = -(W / 2 / c30 + g / 2)
tx = 6 * p + v('tp_boss_d') / 2 + g / 2
solids = [s.translate(cq.Vector(bx, 0, 0)) for s in bp.solids().vals()] + [s.translate(cq.Vector(tx, 0, 0)) for s in tp.solids().vals()]
assert len(solids) == 2, f"expected two solids, got {len(solids)}"
SHAPE = cq.Workplane("XY").add(cq.Compound.makeCompound(solids))

part = Part(
    slug='westinghouse-am-flow-plates-vver-440-nova-e', sources=S, dims=d,
    name='Top and bottom flow plates of the VVER-440 fuel assembly, LPBF 316L (Westinghouse, NOVA E fuel; serial production)',
    catalog_id='westinghouse-am-flow-plates-vver-440-nova-e',
    material='316L',
    process='LPBF (est.; process not stated); Westinghouse prints 316L on an EOS M 290 (S4); solution heat treated (S2)',
    grade='C',
    grade_reason=('Both plates are scaled from the stated 12.2 mm rod pitch (S5) in the maker\'s photo (S1) and the CAD views '
                  'of S2 Figure 5. In plane: the bottom plate\'s 127 holes sit on the rod lattice and its hole, boss, rim and '
                  'slot sizes are measured in pitches; the top plate\'s six rings sit at the 10.57 mm rod-ring spacing and its '
                  'rib, spoke, boss and pin sizes are measured against it. Heights are scaled too, from the S2 side view (bottom '
                  'plate 32.5 mm, plate 16 mm, slots 17.7 mm) and from the tilted S2 iso view (top plate ribs 5 mm, pins 28 mm). '
                  'Still estimated: the depth of the bottom plate\'s face sheet, the flow-hole size and the web layout between '
                  'the underside tubes (simplified), and the hub; uncertainties are 10-30 % on the small sizes.'),
    plausible=['bottom plate drawn as two layers: a 6 mm face sheet with round flow holes at all 210 lattice triangle centers, over '
               'free-standing tubes; the real part joins the tubes with curved webs around three-lobed openings (S1) whose '
               'layout could not be resolved',
               'flow holes run through the tube layer and nick each tube about 0.5 mm (modeling artifact)',
               'no corner rounds, top-edge chamfer or fillets (S2 side view suggests a small top chamfer and rounded rim corners)',
               'top plate ribs, spokes and bosses share one height; pins have a 0.5 mm tip chamfer',
               'the two plates are laid side by side for the model; in the assembly they sit at the two ends of the 3.2 m bundle'],
    pins_down=['VVER-440 hexagonal assembly with 126 rods in six rings around a central tube on a 12.2 mm triangular pitch (S2, S5)',
               'which plate is which: S2 Figure 5 labels the spider-web plate "Top Flow Plate" (7 machined and welded pieces -> 1 '
               'printed) and the perforated plate with a slotted support rim "Bottom Flow Plate" (2 pieces -> 1 printed; rim '
               'thicker, height reduced, bypass holes moved to the bottom nozzle)',
               'bottom plate: 126 rod holes plus a counterbored center on the rod lattice (13 rows; 6 + hub + 6 across the corners), '
               'tubes on the underside, a rim with 4 top slots and 3 small holes per face (S1, S2 Fig. 5)',
               'top plate: six evenly spaced hexagonal rings, an open center, six spokes to round corner bosses, and one pin per '
               'corner on one side, printed as one piece (S1, S2 Fig. 5, S4)',
               'safety related, serial production since 2023, over 1,500 flow plates made (S1, S2, S4)'],
    still_guessed=['bottom plate face-sheet depth (+-3 mm), flow-hole size (+-1 mm), hub, and the web layout between the tubes',
                   'across flats of the bottom plate (+-3 mm) and all heights (+-1.5 to 5 mm)',
                   'small sizes measured in a 1250 px photo and a 300 dpi figure: ribs 1.5 +-0.4 mm, holes and bosses +-0.6 to 1 mm'],
    min_wall=1.5,
    min_hole=3.1,
    section_axis='y',
    section_at=0.0,
    view=(0.9, -1.3, 1.2),
    role='End plates of a VVER-440 fuel assembly: the bottom flow plate passes the inlet coolant through its perforated lattice under the rod bundle and takes the higher accident loads (S2); the top flow plate lets the coolant out and holds the rods down if they try to lift in an accident (S4).',
    method=('Both plates were measured in the Westinghouse photo (S1, two printed plates, not committed) and in the CAD views of '
            'S2 Figure 5 (page 3), each scaled from the 12.2 mm rod pitch (S5). S2 Figure 5 settles which plate is which. '
            'Bottom plate: hole centers fit the rod lattice (13 rows in the photo; the iso view\'s corner-to-corner row has 6 '
            'cells, the hub and 6 cells at 21.0 px per pitch). Hole and boss diameters are ratios of the local pitch along and '
            'across the rows. The S2 side view gives its own scale from the rim slots, whose centers sit 15.7 and 79.4 px from '
            'each face center (0.5 and 2.5 pitches); that scale gives the face length (across flats 137 mm), the height '
            '(32.5 mm), the plate thickness (16 mm, where the see-through window at the foot of each slot starts), the slot '
            'size and the small holes. Top plate: the photo\'s 12 evenly spaced rib crossings set the 10.57 mm ring spacing; '
            'rib width, spoke width, boss and pin are ratios of it, and the rib depth and pin length come from the S2 iso view, '
            'whose 51 deg tilt follows from the ring spacing it shows. "7 components into 1" (S2) is one plate and six pins.'),
    section_suggestion='bottom plate: a 100 x 45 mm strip through the hub (8 rod holes, flow holes, tubes), cut 11 mm tall (face sheet plus 5 mm of tubes) for T3; top plate: one corner with its boss and 10 mm of pin (about 30 x 25 x 15 mm) on D40',
    print_note=('Neither plate fits FT-1 at full size (bottom about 137 mm across flats, top about 155 mm over the corner bosses). '
                'The useful full-size pieces are a strip of the bottom plate (about 1.5 mm ligaments between 5.5 mm holes, with '
                'the tubes below) and a top-plate corner with its integral pin, which is what removed the welds (S2, S4). Print '
                'the bottom plate strip face down; the 1.5 x 5 mm top-plate ribs print upright without support.'),
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.3, angtol=0.5)  # coarser mesh: ~340 holes and 126 tubes
