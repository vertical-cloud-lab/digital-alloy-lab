"""StrongHold AM fully 3D-printed BWR bottom filter (bottom nozzle with debris filter) (Westinghouse Electric Company (release datelined Vasteras, Sweden) [S1]). Issue 576 (nuclear fission reference parts). Run: python build.py (CadQuery env)."""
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
    Source('S1', "Westinghouse Creates and Installs Industry's First 3D-Printed Fuel Debris Filter for Nuclear Power Plants", 'Westinghouse Electric Company', '2022-06-13',
           'https://info.westinghousenuclear.com/news/westinghouse-creates-and-installs-industrys-first-3d-printed-fuel-debris-filter-for-nuclear-power-plants',
           'copyrighted, cited only', 'installation at OL2 and O3; fully printed; photo of the filter'),
    Source('S2', 'Fuel assemblies with 3D-printed bottom nozzles tested', 'World Nuclear News', '2024-06-27',
           'https://world-nuclear-news.org/articles/fuel-assemblies-with-3d-printed-bottom-nozzles-tes',
           'copyrighted, cited only', 'restates the StrongHold AM installation'),
    Source('S3', 'Additive Manufacturing at Westinghouse (2023 NRC Workshop on AMTs for Nuclear Applications), ADAMS ML23324A243', 'Westinghouse Electric Company / US NRC', '2023-10',
           'https://www.nrc.gov/docs/ML2332/ML23324A243.pdf',
           'copyrighted, cited only', 'EOS M 290 (250 x 250 x 325 mm build volume; 718, 316L, 304, 17-4PH, MS-1); TPD installed Byron 1 March 2020, outage 25 inspection, removal expected after Cycle 27; StrongHold AM thresholds; VVER-440 AM top flow plate; AM PWR bottom nozzle (Spire) tests'),
    Source('S4', 'US 5,519,746 A, Large BWR fuel channel design (background)', 'General Electric Co.', '1996-05-21',
           'https://patents.google.com/patent/US5519746A/en',
           'US patent (public domain drawings)', 'background: typical BWR fuel assembly (channel) size 5.518 x 5.518 in square by 166.9 in long'),
    Source('S5', 'First use of 3D-printed nuclear fuel debris filters', 'World Nuclear News', '2022-06-14',
           'https://world-nuclear-news.org/articles/first-use-of-3d-printed-nuclear-fuel-debris-filter',
           'copyrighted, cited only', "filters made by Westinghouse Electric Sweden AB and fully 3D-printed; two fuel assemblies with them loaded at Olkiluoto 2 in a refueling outage; also installed at Oskarshamn 3 (read through the lab's network on 2026-12-18)"),
]
d = {
    'cell_count_across': Dim(17, 'est.: counted on the photo released with S1', '+-1', unit='count', note='cell count across (photo)'),
    'cell_count_other_direction': Dim(19, 'est.: counted on the photo released with S1', '+-1', unit='count', note='cell count in the other direction (photo)'),
    'n_cells': Dim(18, 'est.: mean of the 17 x 19 photo count; the block is drawn square because a BWR channel is square (S4)', '+-1', unit='count', note='cells per side, drawn'),
    'filter_width': Dim(120, 'est.: must pass inside a BWR channel (inner width ~134.5 mm, est. from S4)', '+-20', unit='mm', note='filter block outer width'),
    'cell_pitch': Dim(6.5, 'est.: (filter width - rims) / 18 cells', '+-1.5', unit='mm', note='cell pitch'),
    'wall_thickness': Dim(0.6, 'est.: photo wall/cell ratio ~0.1', '+-0.3', unit='mm', note='cell wall thickness'),
    'rim': Dim(1.5, 'est.: photo shows a thin solid rim, a little thicker than the cell walls', '+-1', note='outer rim wall thickness'),
    'layer_h': Dim(10.0, 'est.: depth is not visible in the photo; three 10 mm layers drawn', '+-6', note='height of one cell layer'),
    'n_layers': Dim(3, 'est.: S3 says the flow follows a tortuous pathway past internal capture features; drawn as three cell layers, the middle one offset half a pitch', '+-1', unit='count', note='cell layers'),
    '100_capture_threshold': Dim(5, 'S3 (stated: 100% capture threshold of the additive StrongHold)', '+-0', unit='mm', note='100% capture threshold (max debris passing); the drawn straight-through window must stay below it'),
    'typical_bwr_assembly_channel_outer_width': Dim(140.16, "S4 (5.518 in, stated as typical for BWR assemblies; not specific to this plant's fuel)", '+-1', unit='mm', note='typical BWR assembly / channel outer width'),
    'channel_inner_width': Dim(134.5, 'est.: 140.16 mm outer [S4] minus two walls of ~2.5-3 mm', '+-2', unit='mm', note='channel inner width (est.)'),
    'transition_h': Dim(60.0, 'est.: plausible square-to-round transition of a BWR bottom piece (S3 calls the part a fully printed bottom nozzle); not in any source', '+-30', note='square-to-round transition height'),
    'nose_od': Dim(85.0, 'est.: plausible inlet (nose) diameter of a BWR bottom piece seated in the fuel support; not in any source', '+-15', note='nose outer diameter'),
    'nose_h': Dim(35.0, 'est.: plausible nose length; not in any source', '+-15', note='nose length'),
    'shell_t': Dim(3.0, 'est.: typical cast bottom-piece wall', '+-1.5', note='transition and nose wall thickness'),
}
v = lambda k: float(d[k].value)
refpart.DENSITY.setdefault('not stated (stainless steel assumed; 316L density used)', 7.95)

# ---- geometry: flow upward (+z); filter block z = 0 .. 3 x layer_h, transition and nose below z = 0 ----
n, p, t, W, rim, h = int(v('n_cells')), v('cell_pitch'), v('wall_thickness'), v('filter_width'), v('rim'), v('layer_h')
Win = W - 2 * rim
assert abs(n * p - Win) < 0.6, (n * p, Win)


def cell_layer(z0, shift):
    """One layer of square cells: a grid of t-thick walls inside the rim, cell centers shifted by `shift`."""
    grid = cq.Workplane("XY").workplane(offset=z0).rect(Win, Win).extrude(h)
    m = n + 2
    pts = [(-Win / 2 + p / 2 + (i - 1) * p + shift, -Win / 2 + p / 2 + (j - 1) * p + shift) for i in range(m) for j in range(m)]
    cells = cq.Workplane("XY").workplane(offset=z0 - 1).pushPoints(pts).rect(p - t, p - t).extrude(h + 2)
    grid = grid.cut(cells)
    ring = cq.Workplane("XY").workplane(offset=z0).rect(W, W).rect(Win + 0.2, Win + 0.2).extrude(h)
    return grid.union(ring)


nl = int(v('n_layers'))
body = None
for k in range(nl):
    lay = cell_layer(k * h, (p / 2) if k % 2 else 0.0)
    body = lay if body is None else body.union(lay)
# square-to-round transition and nose (plausible; the photo shows only the cell face)
Ht, Dn, Hn, st = v('transition_h'), v('nose_od'), v('nose_h'), v('shell_t')
outer = (cq.Workplane("XY").workplane(offset=-Ht).circle(Dn / 2).workplane(offset=Ht).rect(W, W).loft(combine=True))
inner = (cq.Workplane("XY").workplane(offset=-Ht - 0.5).circle(Dn / 2 - st).workplane(offset=Ht + 1.0).rect(W - 2 * st, W - 2 * st).loft(combine=True))
trans = outer.cut(inner)
nose = cq.Workplane("XY").workplane(offset=-Ht - Hn).circle(Dn / 2).circle(Dn / 2 - st).extrude(Hn + 0.5)
nose = nose.faces("<Z").edges().chamfer(1.0)
body = body.union(trans).union(nose)
SHAPE = cq.Workplane("XY").add(body.val())
win = p / 2 - t  # straight-through window between the aligned and the offset layers
assert win < v('100_capture_threshold')

part = Part(
    slug='westinghouse-stronghold-am-debris-filter-olkiluoto-2-oskarshamn-3', sources=S, dims=d,
    name='StrongHold AM fully 3D-printed BWR bottom filter (bottom nozzle with debris filter), Westinghouse, Olkiluoto 2 and Oskarshamn 3',
    catalog_id='westinghouse-stronghold-am-debris-filter-olkiluoto-2-oskarshamn-3',
    material='not stated (stainless steel assumed; 316L density used)',
    process='AM, process not stated (S1, S3); Westinghouse prints on an EOS M 290 LPBF machine (S3)',
    grade='D',
    grade_reason='No dimension of the filter is public. The cell count is from one end-on photo with no scale object (S1), the width is set to fit inside a typical BWR channel (S4), and only the 5 mm 100% capture threshold is stated (S3). The internal tortuous path and the nozzle body below the filter are not shown anywhere and are drawn as plausible.',
    plausible=['three 10 mm cell layers with the middle layer offset half a pitch in both directions, standing in for the "tortuous pathway" and internal capture features of S3 (straight-through window 2.65 mm, below the stated 5 mm threshold)',
               'square-to-round transition and round nose below the filter block (S3 calls the part a fully printed bottom nozzle; its body is not shown)',
               'block drawn square with 18 x 18 cells (the photo count is about 17 x 19)'],
    pins_down=['a square block of thin-walled square through-cells with a thin solid rim, about 17 x 19 cells (photo, S1)',
               'the whole bottom nozzle is printed, with internal debris-capturing features and a tortuous flow path (S3)',
               '100% capture of debris 5 mm and larger (S3), versus about 7 mm for the conventional StrongHold and over 10 mm for TripleWave+ (S3)',
               'fits inside a BWR fuel channel, about 134.5 mm inside (S4, est.)'],
    still_guessed=['filter width (+-20 mm), cell pitch (+-1.5 mm) and wall thickness (+-0.3 mm)', 'filter depth and the number and offset of the internal layers', 'everything below the filter block: transition, nose, seat'],
    min_wall=0.6,
    min_hole=2.65,
    section_axis='y',
    section_at=1.625,
    view=(1, -1, 0.9),
    role='Bottom nozzle (bottom piece) of a BWR fuel assembly: takes the coolant from the fuel support into the bundle and, with its printed cell filter, stops debris that could fret the fuel rod cladding (S1, S3).',
    method='The photo released with S1 (not committed) shows the inlet face end-on: a square block of thin square cells with a thin rim. The block is drawn 120 mm square to fit inside a BWR channel (S4) with 18 x 18 cells of 6.5 mm pitch and 0.6 mm walls. S3 describes internal capture features and a tortuous path; the model has three 10 mm cell layers with the middle one shifted half a pitch, so no straight line through the filter is wider than 2.65 mm (below the 5 mm threshold of S3). Each layer is one extruded grid (one boolean of the cell array). Below the block, a square-to-round loft and a round nose stand in for the nozzle body, which no source shows.',
    section_suggestion='a full-size 6 x 6-cell corner of the filter block with its rim, all three layers (41 x 41 x 30 mm; on D40 cut to 25 x 25 x 15 mm)',
    print_note='The nozzle is about 120 mm square and 125 mm tall, beyond FT-1. The feature worth printing is the filter block itself: a full-size corner patch of 6 x 6 cells with the offset middle layer (41 x 41 mm, cut to 15 mm tall for D40, or 2 layers on T3 at 11 mm). The 0.6 mm walls are close to FT-1\'s resolution (76 um spot) but printable; the offset layer makes overhang-free bridges only if the walls cross, so print with the cells vertical and check that the 2.65 mm windows clear of powder.',
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.05, angtol=0.2)
