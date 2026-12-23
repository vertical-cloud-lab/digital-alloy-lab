"""Additively Manufactured Bottom Nozzle (AMBN), debris-filtering PWR bottom nozzle (Westinghouse Electric Company). Issue 576 (nuclear fission reference parts). Run: python build.py (CadQuery env)."""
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
    Source('S1', "Westinghouse's Additive Manufacturing Innovation Improves Safety and Efficiency in Operating Nuclear Reactors (copy in WNE 2025 innovation awards)", 'Westinghouse Electric Company', '2024-06-26',
           'https://www.world-nuclear-exhibition.com/content/dam/sitebuilder/ref/wne/wne-2025/innovation-awards/pdf%20WH1.pdf.coredownload.604566037.pdf',
           'copyrighted, cited only', 'four LTAs at Farley Q1 2024; 65% -> 96% debris resistance; photo of AM bottom nozzle'),
    Source('S2', 'Additively Manufactured Bottom Nozzle (AMBN) flysheet v4', 'Westinghouse Electric Company', '2025',
           'https://westinghousenuclear.com/media/va3jxssb/ambn-flysheet_v4.pdf',
           'copyrighted, cited only', 'Alloy 718, dual mesh, lowered skirt, 13x smaller particles, 8 LUAs, PIE fall 2025, 10 CFR 50.59, MIT irradiation'),
    Source('S3', 'Fuel assemblies with 3D-printed bottom nozzles tested', 'World Nuclear News', '2024-06-27',
           'https://world-nuclear-news.org/articles/fuel-assemblies-with-3d-printed-bottom-nozzles-tes',
           'copyrighted, cited only', 'photo of the AM bottom nozzle (Westinghouse image)'),
    Source('S4', 'US 11,120,918 B2, Nuclear fuel assembly debris filtering bottom nozzle', 'Westinghouse Electric Co LLC', '2021-09-14',
           'https://patents.google.com/patent/US11120918B2/en',
           'US patent (public domain drawings)', 'FIGS. 4-13 fine-mesh spire filter, spring members; dimension ranges in the description; DMLM Inconel example'),
    Source('S5', 'BEAVRS: Benchmark for Evaluation and Validation of Reactor Simulations, specification rev. 2.0.2 (Westinghouse 4-loop PWR, 17x17 assemblies)', 'MIT Computational Reactor Physics Group', '2018',
           'https://bpb-us-e1.wpmucdn.com/sites.mit.edu/dist/9/643/files/2024/07/BEAVRS_2.0.2_spec.pdf',
           'copyrighted, cited only', '17x17 lattice: assembly pitch 21.50364 cm, pin pitch 1.25984 cm, guide tube radii 0.56134/0.60198 cm; Fig. 32: bottom of fuel rod 35.0 cm, bottom of support plate 20.0 cm (nozzle + lower core plate lumped); Fig. 14 guide tube map'),
    Source('S6', 'Westinghouse AM Thimble Plugging Device / Advanced Debris Filtering Bottom Nozzle Implementation Process (US NRC Workshop on Advanced Manufacturing), ADAMS ML20344A013', 'Westinghouse Electric Company (Non-Proprietary Class 3) / US NRC', '2020-12',
           'https://www.nrc.gov/docs/ML2034/ML20344A013.pdf',
           'copyrighted, cited only', 'TPD selected Dec 2014; form-fit-function equivalence; 10 CFR 50.59; MIT-reactor irradiated AM 316 SS and Alloy 718 tensile specimens (~50 each, RT and 572 F); autoclave 2016-2018; three confirmatory builds; axial pull, lateral bending, baseplate weld tests; dye penetrant; 50x microstructure; density; ASTM E8 bars; PIE plan; AM ADFBN LTA plan (4 to 8) with GSI-191'),
    Source('S7', 'Additive Manufacturing at Westinghouse (2023 NRC Workshop on AMTs for Nuclear Applications), ADAMS ML23324A243', 'Westinghouse Electric Company / US NRC', '2023-10',
           'https://www.nrc.gov/docs/ML2332/ML23324A243.pdf',
           'copyrighted, cited only', 'EOS M 290 (250 x 250 x 325 mm build volume; 718, 316L, 304, 17-4PH, MS-1); TPD installed Byron 1 March 2020, outage 25 inspection, removal expected after Cycle 27; StrongHold AM thresholds; VVER-440 AM top flow plate; AM PWR bottom nozzle (Spire) tests'),
    Source('S8', 'AP1000 Design Control Document, Tier 2 Chapter 4 Reactor, Rev. 16, Table 4.1-1 (ADAMS ML071580895)', 'Westinghouse Electric Company / US NRC', '2007',
           'https://www.nrc.gov/docs/ML0715/ML071580895.pdf',
           'copyrighted, cited only', 'Table 4.1-1: 17x17 rod pitch 0.496 in, overall assembly dimensions 8.426 x 8.426 in, system pressure 2250 psia, inlet temperatures (AP1000 535.0 F, typical XL plant 561.2 F); section 4.1 text on bottom nozzle, top nozzle and thimble plugs'),
    Source('S9', 'US 4,900,507 A, Nuclear fuel assembly debris filter bottom nozzle', 'Westinghouse Electric Corp.', '1990-02-13',
           'https://patents.google.com/patent/US4900507A/en',
           'US patent (public domain drawings)', 'conventional DFBN (FIGS. 1-3 of US 11,120,918 cite it): flow holes ~0.190 +-0.008 in diameter at ~16 per square inch with ~0.140 in long 12-15 deg inlet chamfers; earlier nozzles used 0.25 and 0.50 in holes'),
    Source('S10', 'US 12,683,033 B2, Debris filtering arrangement for nuclear fuel assembly bottom nozzle and bottom nozzle including same', 'Westinghouse Electric Co LLC', '2026-07-14',
           'https://patents.google.com/patent/US12683033B2/en',
           'US patent (public domain drawings)', 'fine-mesh spire filters housed inside the nozzle body; double nested filter layers (120, 220) spaced ~0.050-0.25 in; spire height h2 0.250-0.600 in; lattice width 0.005-0.075 in, thickness 0.010-0.100 in; apertures stop 0.040-0.100 in debris; venturi holes 0.020-0.200 in; conventional DFBN passes debris below ~0.200 in; embodiments made by direct metal laser melting'),
    Source('S11', 'US 12,531,164 B2, Bottom nozzle with internal debris filter', 'Westinghouse Electric Co LLC', '2026-01-20',
           'https://patents.google.com/patent/US12531164B2/en',
           'US patent (public domain drawings)', 'venturi flow passages with X-shaped filtering ligaments co-formed by AM; ligament thickness T 0.005-0.050 in; passage bore 0.100-0.500 in; stops ~0.08 in debris vs ~0.2 in for the conventional DFBN'),
]
d = {
    'width': Dim(214.02, 'S8 Table 4.1-1 (17x17 overall assembly dimensions 8.426 in, stated); the AMBN keeps the existing envelope (S7)', '+-0.3',
                 note='nozzle outer width (square)'),
    'pitch': Dim(12.598, 'S5 (pin pitch 1.25984 cm, stated); S8 0.496 in', '+-0.01', note='cell pitch = fuel rod pitch'),
    'n_cells': Dim(17, 'S3 photo (17 x 17 cells) and S5 (17x17 lattice)', '+-0', unit='count', note='cells per side'),
    'cell_open': Dim(10.4, 'S3 photo: square cell opening about 0.83 of the pitch, scaled from the 17-cell row', '+-0.8', note='cell opening (square, rounded corners)'),
    'cell_r': Dim(2.0, 'S3 photo: rounded cell corners', '+-1', note='cell corner radius'),
    'height': Dim(68.0, 'est.: typical Westinghouse 17x17 bottom nozzle; BEAVRS lumps nozzle and lower core plate into 150 mm [S5]; the AMBN keeps the existing envelope (S7)', '+-15',
                  note='overall nozzle height including legs'),
    'top_layer': Dim(20.0, 'est.: depth of the top cell grid that holds the first mesh (S3 photo shows the mesh recessed a few mm)', '+-8', note='top filter grid depth'),
    'mesh_t': Dim(1.0, 'S4: lattice strut width 0.005-0.075 in (0.13-1.9 mm); 1.0 mm drawn', '+-0.9', note='mesh strut width (drawn)'),
    'mesh_open': Dim(4.5, 'drawn: a 2 x 2 sub-grid per cell stands in for the fine mesh; S4 gives debris stops of 0.040-0.100 in (1.0-2.5 mm), finer than drawn', '+-2', note='drawn mesh opening'),
    'second_layer_z': Dim(30.0, 'est.: the flysheet calls it dual-mesh filtering (S2); a second sub-grid 10 mm below the first', '+-10', note='depth of the second mesh layer below the top face'),
    'skirt_t': Dim(5.0, 'est.: side skirt wall; the flysheet mentions a lowered side skirt (S2)', '+-2', note='side skirt thickness'),
    'leg': Dim(30.0, 'est.: corner leg (pad) size typical of 17x17 bottom nozzles', '+-8', note='corner leg square size'),
    'leg_h': Dim(12.0, 'est.: legs stand below the skirt so the nozzle seats on the lower core plate', '+-6', note='leg height below the skirt'),
    'pin_hole': Dim(13.0, 'est.: lower core plate alignment-pin hole in two diagonal legs', '+-3', note='alignment pin hole diameter'),
    'chamfer': Dim(8.0, 'S3 photo: chamfered vertical corners', '+-3', note='corner chamfer'),
    'boss_od': Dim(12.6, 'S3 photo: guide-thimble bosses fill one cell; S5 guide thimble OD 12.04 mm', '+-1', note='guide-thimble boss diameter'),
    'boss_hole': Dim(6.5, 'S3 photo: tapped hole for the thimble screw, about half the boss', '+-1.5', note='thimble screw hole diameter'),
    'boss_h': Dim(2.0, 'S3 photo: bosses stand slightly proud of the grid', '+-1', note='boss height above the top face'),
}
v = lambda k: float(d[k].value)

# ---- geometry: nozzle from z = 0 (leg feet) to z = height (top filter face) ----
import nf_common as nfc  # noqa: E402
W, P, H = v('width'), v('pitch'), v('height')
n = int(v('n_cells'))
zt = H - v('top_layer')
gt = [nfc.lattice_xy(rc, P) for rc in nfc.GT_17x17] + [nfc.lattice_xy(nfc.INSTRUMENT_17x17, P)]
gt_set = {(round(x, 3), round(y, 3)) for x, y in gt}
cells = [((c - (n + 1) / 2) * P, ((n + 1) / 2 - r) * P) for r in range(1, n + 1) for c in range(1, n + 1)]
open_cells = [p for p in cells if (round(p[0], 3), round(p[1], 3)) not in gt_set]


def sq(w, z0, h):
    return cq.Workplane("XY").workplane(offset=z0).rect(w, w).extrude(h).edges("|Z").chamfer(v('chamfer'))


# skirt shell from the leg tops to the top face, with the top filter grid on it
body = sq(W, v('leg_h'), H - v('leg_h')).cut(sq(W - 2 * v('skirt_t'), v('leg_h') - 1, zt - v('leg_h') + 1))
co = v('cell_open')
cutter = (cq.Workplane("XY").workplane(offset=zt - 1).pushPoints(open_cells)
          .sketch().rect(co, co).vertices().fillet(v('cell_r')).finalize().extrude(v('top_layer') + 2))
body = body.cut(cutter)
# first mesh: a thin 2 x 2 sub-grid inside every open cell, 3 mm below the top face
mt, mo = v('mesh_t'), v('mesh_open')
inner = W - 2 * v('skirt_t')


def mesh_layer(z0):
    lay = cq.Workplane("XY").workplane(offset=z0).rect(inner, inner).extrude(mt)
    subs = [(x + dx, y + dy) for (x, y) in cells for dx in (-P / 4, P / 4) for dy in (-P / 4, P / 4)]
    return lay.cut(cq.Workplane("XY").workplane(offset=z0 - 1).rarray(P / 2, P / 2, 2 * n, 2 * n)
                   .rect(P / 2 - mt, P / 2 - mt).extrude(mt + 2))


body = body.union(mesh_layer(H - 3.0 - mt))
body = body.union(mesh_layer(H - v('second_layer_z')))
# guide-thimble bosses with screw holes (and the instrument-tube boss), standing on short posts down to the mesh
posts = cq.Workplane("XY").workplane(offset=H - v('second_layer_z')).pushPoints(gt).circle(v('boss_od') / 2).extrude(v('second_layer_z') + v('boss_h'))
body = body.union(posts).cut(cq.Workplane("XY").workplane(offset=H - v('second_layer_z') - 1).pushPoints(gt).circle(v('boss_hole') / 2).extrude(v('second_layer_z') + v('boss_h') + 2))
# corner legs with alignment-pin holes in two diagonal legs
L = v('leg')
c = W / 2 - L / 2
legs = cq.Workplane("XY").pushPoints([(c, c), (-c, c), (c, -c), (-c, -c)]).rect(L, L).extrude(v('leg_h') + 1)
legs = legs.cut(cq.Workplane("XY").workplane(offset=-1).pushPoints([(c, c), (-c, -c)]).circle(v('pin_hole') / 2).extrude(v('leg_h') + 3))
body = body.union(legs)
# clip mesh layers and legs to the chamfered envelope
body = body.intersect(sq(W, -1, H + v('boss_h') + 2))
SHAPE = cq.Workplane("XY").add(body.val())

part = Part(
    slug='westinghouse-am-bottom-nozzle-ambn-farley', sources=S, dims=d,
    name='Additively manufactured debris-filtering bottom nozzle, Alloy 718 (Westinghouse AMBN, Farley lead use assemblies)',
    catalog_id='westinghouse-am-bottom-nozzle-ambn-farley',
    material='Alloy 718',
    process='LPBF (likely; Westinghouse prints Alloy 718 on an EOS M 290, S7)',
    grade='C',
    grade_reason='The envelope (8.426 in square, S8), the 17 x 17 cell grid on the 12.598 mm pitch (S5) and the 25 bosses at the guide-thimble and instrument positions are fixed by public data and match Westinghouse\'s photo (S3); cell openings and corners are scaled from the photo against the pitch. The height, legs and skirt are typical-nozzle estimates and the fine mesh is drawn as a coarse 2 x 2 sub-grid.',
    plausible=['fine filter mesh drawn as two 1 mm sub-grids with 4.5 mm openings (the real mesh stops 1.0-2.5 mm debris, S4)',
               'skirt, corner legs, alignment-pin holes and the 68 mm height follow a typical 17x17 bottom nozzle, not the AMBN itself',
               'posts under the bosses that carry the thimble screws down through the mesh'],
    pins_down=['8.426 in (214.0 mm) square envelope unchanged from the conventional nozzle (S7, S8)',
               '17 x 17 cells on the rod pitch with mesh in each cell; bosses at the 24 guide thimbles and the instrument tube (S3 photo, S5)',
               'Alloy 718 replacing 304 stainless (S2); dual-mesh filtering (S2); same pressure drop as the existing nozzle (S7)'],
    still_guessed=['height (+-15 mm), skirt and legs', 'mesh form, depth and the spacing of the two mesh layers', 'boss height and screw-hole size'],
    min_wall=1.0,
    min_hole=4.5,
    section_axis='y',
    section_at=0.0,
    view=(1, -1, 0.9),
    role='Bottom end fitting of a 17x17 PWR fuel assembly: seats the assembly on the lower core plate, takes the guide-thimble screws, spreads the coolant flow into the rod bundle and, with its printed mesh, stops debris before it can fret the fuel rods (S2, S7).',
    method='The square envelope, the 17 x 17 cell grid at the BEAVRS pitch and the boss positions (the standard 17x17 guide-thimble map in `nf_common.GT_17x17`) come from public data; Westinghouse\'s photo (S3, not committed) confirms the layout and gives the cell opening (0.83 of the pitch) and chamfered corners. Below the top grid the model has two thin mesh layers (a 2 x 2 sub-grid per cell, coarser than the real mesh), posts carrying the thimble-screw bosses, a side skirt and four corner legs, the last three sized as a typical bottom nozzle.',
    section_suggestion='a full-size 5 x 5-cell corner of the top filter grid with one guide-thimble boss (63 x 63 mm, cut to 47 mm deep and 11 mm tall for T3; or a 3 x 3 patch on D40)',
    print_note='The nozzle is 214 mm square: far beyond FT-1. The useful FT-1 piece is a full-size filter patch: 3 x 3 cells with mesh (38 x 38 x 11 mm) on the D40 plate, or a 8 x 3-cell strip on T3. That is exactly the feature that makes the part worth printing: 1-2 mm struts and openings that only powder bed fusion can make, in Alloy 718. Expect the mesh struts to be near FT-1\'s limits; check powder removal from the closed cells.',
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.05, angtol=0.2)
