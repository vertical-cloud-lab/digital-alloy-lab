"""Debris filter for a fuel assembly bottom end part, at least partly additively manufactured, with retention capacity graded from inlet to outlet (Framatome (assignee listed as Framatome SA / Areva NP SAS)). Issue 576 (nuclear fission reference parts). Run: python build.py (CadQuery env)."""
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
    Source('S1', 'US 12,412,673 B2, Debris filter for a nuclear fuel assembly bottom end part and method of manufacturing such a debris filter', 'Framatome', '2025-09-09',
           'https://patents.google.com/patent/US12412673B2/en',
           'US patent (public domain drawings)', 'FIGS. 1-8, description of graded layers and AM methods'),
    Source('S2', 'US 5,519,746 A, Large BWR fuel channel design (background)', 'General Electric Co.', '1996-05-21',
           'https://patents.google.com/patent/US5519746A/en',
           'US patent (public domain drawings)', 'background: typical BWR fuel assembly (channel) size 5.518 x 5.518 in square by 166.9 in long'),
]
d = {
    'number_of_filtering_layers': Dim(3, 'S1 (inlet, one intermediate, outlet layer; stated)', '+-0', unit='count', note='number of filtering layers (FIG. 2 embodiment)'),
    'bwr_nozzle_part_inner_width': Dim(120, 'est.: typical BWR lower nozzle under a ~134.5 mm channel (est. from [S2])', '+-20', unit='mm', note='BWR nozzle part inner width (upper section)'),
    'typical_bwr_assembly_channel_outer_width': Dim(140.16, "S2 (5.518 in, stated as typical for BWR assemblies; not specific to this plant's fuel)", '+-1', unit='mm', note='typical BWR assembly / channel outer width'),
    'channel_inner_width': Dim(134.5, 'est.: 140.16 mm outer [S2] minus two walls of ~2.5-3 mm', '+-2', unit='mm', note='channel inner width (est.)'),
    'wall': Dim(3.0, 'est.: nozzle wall', '+-1.5', note='nozzle wall thickness'),
    'upper_h': Dim(45.0, 'est.: upper section of constant cross-section (S1 FIG. 2); height not stated', '+-15', note='upper section height'),
    'taper_h': Dim(70.0, 'est.: downward-tapering lower section (S1 FIG. 2); height not stated', '+-20', note='tapering section height'),
    'inlet_d': Dim(80.0, 'est.: inlet at the bottom of the tapering section (drawn square)', '+-15', note='inlet inner width'),
    'inlet_ring_h': Dim(12.0, 'est.', '+-5', note='inlet ring height'),
    'pitch_in': Dim(10.0, 'est.: coarsest cells at the inlet (S1: retention capacity grows from inlet to outlet); sizes not stated', '+-3', note='inlet layer cell pitch'),
    'wall_in': Dim(1.2, 'est.: thicker walls at the inlet (S1)', '+-0.4', note='inlet layer wall'),
    'pitch_mid': Dim(7.0, 'est.', '+-2', note='intermediate layer cell pitch'),
    'wall_mid': Dim(0.9, 'est.', '+-0.3', note='intermediate layer wall'),
    'pitch_out': Dim(5.0, 'est.: finest cells at the outlet, under the lower tie plate (S1)', '+-1.5', note='outlet layer cell pitch'),
    'wall_out': Dim(0.6, 'est.: thinnest walls at the outlet (S1)', '+-0.2', note='outlet layer wall'),
    'z_in': Dim(8.0, 'est.: inlet layer from 8 mm above the inlet face', '+-5', note='inlet layer bottom'),
    'z_mid': Dim(40.0, 'est.: layers stacked from inlet to outlet, filling the nozzle (S1 FIG. 2)', '+-10', note='intermediate layer bottom'),
    'z_out': Dim(70.0, 'est.: outlet layer in the constant section', '+-10', note='outlet layer bottom'),
    'top_gap': Dim(5.0, 'est.: space under the lower tie plate', '+-3', note='gap from the outlet layer to the top face'),
}
v = lambda k: float(d[k].value)
refpart.DENSITY.setdefault('metal, not stated (316L density used)', 7.95)

# ---- geometry: inlet collar z = -inlet_ring_h .. 0, tapering section z = 0 .. taper_h, square section above ----
# The tapering section is drawn as a square frustum (planar faces): a lofted square-to-round surface cut by ~1,500
# filter cells ran past the 3 GB / 15 min limits.
Wi, wl = v('bwr_nozzle_part_inner_width'), v('wall')
Wo = Wi + 2 * wl
Ht, Hu, Di = v('taper_h'), v('upper_h'), v('inlet_d')
Htop = Ht + Hu


def frustum(a0, a1, z0, z1):
    return (cq.Workplane("XY").workplane(offset=z0).rect(a0, a0).workplane(offset=z1 - z0).rect(a1, a1).loft(combine=True))


ring = cq.Workplane("XY").workplane(offset=-v('inlet_ring_h')).rect(Di + 2 * wl, Di + 2 * wl).rect(Di, Di).extrude(v('inlet_ring_h') + 0.5)
shell = frustum(Di + 2 * wl, Wo, 0, Ht).cut(frustum(Di, Wi, 0, Ht).union(
    cq.Workplane("XY").workplane(offset=-1).rect(Di, Di).extrude(1.01)).union(
    cq.Workplane("XY").workplane(offset=Ht - 0.01).rect(Wi, Wi).extrude(1.0)))
box = cq.Workplane("XY").workplane(offset=Ht).rect(Wo, Wo).rect(Wi, Wi).extrude(Hu)
body = ring.union(shell).union(box)
# cavity (slightly oversize so the filter walls fuse into the shell): taper frustum + square section
cav_big_t = frustum(Di + 0.8, Wi + 0.8, 0, Ht)
cav_big_u = cq.Workplane("XY").workplane(offset=Ht).rect(Wi + 0.8, Wi + 0.8).extrude(Hu)


def layer(z0, z1, pitch, wall, region):
    """Square-cell layer between z0 and z1 (cells centered on the axis), clipped to the cavity region."""
    span = Wi + 2 * pitch
    m = int(span / pitch) + 1
    m += (m + 1) % 2  # odd count so a cell sits on the axis
    pts = [((i - m // 2) * pitch, (j - m // 2) * pitch) for i in range(m) for j in range(m)]
    g = cq.Workplane("XY").workplane(offset=z0).rect(span, span).extrude(z1 - z0)
    g = g.cut(cq.Workplane("XY").workplane(offset=z0 - 1).pushPoints(pts).rect(pitch - wall, pitch - wall).extrude(z1 - z0 + 2))
    return g.intersect(region)


lay_in = layer(v('z_in'), v('z_mid'), v('pitch_in'), v('wall_in'), cav_big_t)
lay_mid = layer(v('z_mid'), v('z_out'), v('pitch_mid'), v('wall_mid'), cav_big_t.union(cav_big_u))
lay_out = layer(v('z_out'), Htop - v('top_gap'), v('pitch_out'), v('wall_out'), cav_big_u)
body = body.union(lay_in).union(lay_mid).union(lay_out)
SHAPE = cq.Workplane("XY").add(body.val())

part = Part(
    slug='framatome-am-graded-debris-filter-patent-us12412673', sources=S, dims=d,
    name='Graded debris filter in a BWR fuel assembly bottom end part, at least partly additively manufactured (Framatome patent US 12,412,673 B2, FIG. 2 embodiment)',
    catalog_id='framatome-am-graded-debris-filter-patent-us12412673',
    material='metal, not stated (316L density used)',
    process='AM, unspecified: the claims cover powder bed fusion or sintering, powder or wire deposition, material jetting and binder jetting; fully or partly printed [S1]',
    grade='D',
    grade_reason='Patent figures without dimensions (S1): the layout (upper section of constant cross-section, downward-tapering lower section, three stacked filter layers growing finer toward the outlet) is from FIG. 2; the nozzle size is a typical BWR envelope (S2) and every filter size is an estimate.',
    plausible=['the three layers drawn as square-cell grids (10 / 7 / 5 mm pitch, 1.2 / 0.9 / 0.6 mm walls) clipped to the nozzle cavity; the patent does not fix the cell form',
               'tapering section drawn as a square frustum to an 80 mm square inlet with a collar (a BWR inlet is round); heights of the two sections',
               'layers stacked edge to edge with no gaps; the FIG. 3 variant grades continuously instead'],
    pins_down=['debris filter filling the internal space of a BWR bottom end part from the inlet to the lower tie plate (S1 FIG. 2)',
               'three layers (inlet 40, intermediate 42, outlet 44) whose retention capacity grows toward the outlet: smaller openings and thinner walls (S1)',
               'upper section of constant cross-section and a downward-tapering lower section that the filter follows (S1)'],
    still_guessed=['every dimension: nozzle width (+-20 mm), heights, cell pitches and walls', 'the cell form of each layer', 'whether any such filter was printed'],
    min_wall=0.6,
    min_hole=4.4,
    section_axis='y',
    section_at=1.0,
    view=(1, -1, 0.9),
    role='Debris filter inside the bottom nozzle (bottom end part) of a BWR fuel assembly, graded so coarse debris is caught at the inlet and fine debris near the outlet, spreading the pressure drop and the trapped debris over the filter depth (S1).',
    method='The nozzle body follows S1 FIG. 2: a square upper section of constant cross-section (120 mm inside, est. from a typical BWR channel, S2) above a tapering lower section (drawn as a square frustum to an 80 mm inlet; a square-to-round loft cut by the filter cells ran past the build limits). The filter is three stacked square-cell layers, each one grid extruded once and clipped to the cavity by one boolean, with pitch and wall falling from 10 / 1.2 mm at the inlet to 7 / 0.9 and 5 / 0.6 mm at the outlet, so the openings fall from 8.8 to 6.1 to 4.4 mm (coarse enough to keep the build within its limits; the real filter is likely finer). All sizes are estimates.',
    section_suggestion='a full-size column through all three layers at the wall (about 30 x 30 mm, cut to 15 mm tall for each layer; or 25 x 25 x 15 mm on D40 per layer)',
    print_note='The part is about 126 mm square and 127 mm tall, beyond FT-1. Print the grading itself: a full-size 30 x 30 mm column of each layer (or one D40 coupon per layer, 15 mm tall) at 1.2, 0.9 and 0.6 mm walls. The outlet layer\'s 0.6 mm walls are near FT-1\'s resolution and are the best test of the grading.',
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.05, angtol=0.2)
