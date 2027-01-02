"""Additive-manufacturing-integrated flat surveillance test article (AMSTA): DED Alloy 625 drivers on a wrought 316H specimen, with 316H columns (Idaho National Laboratory). Issue 576 (nuclear fission reference parts). Run: python build.py (CadQuery env)."""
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
    Source('S1', 'Demonstration and Validation of Surveillance Test Articles for Monitoring Material Degradation in Advanced Nuclear Reactors (INL/RPT-26-95089)', 'Idaho National Laboratory', '2026-09',
           'https://www.osti.gov/biblio/17428147 (full text https://www.osti.gov/servlets/purl/17428147)',
           'US-gov public domain', 'Fig. 2 AMSTA fabrication steps (Alloy 625 DED blocks on 316H plate, EDM sectioning, driver-specimen dimensions in Fig. 2c, schematic Fig. 2d, finished article with 316H columns Fig. 2e); thermal-cycling strain data; 404 h FLiNaK exposure; Fig. 15 DED interface micrographs and EDS; Fig. 26 creep at 700 C/130 MPa; Fig. 8 machined CISTA (not AM)'),
]
d = {
    'ded_alloy_625_block_length': Dim(55, 'S1 Sec. 2.1 (stated nominal)', '+-1', unit='mm', note='DED Alloy 625 block length'),
    'ded_block_width': Dim(16, 'S1 Sec. 2.1 (stated nominal)', '+-1', unit='mm', note='DED block width'),
    'ded_block_height': Dim(30, 'S1 Sec. 2.1 (stated nominal)', '+-1', unit='mm', note='DED block height'),
    '316h_plate_thickness': Dim(10, 'S1 Sec. 2.1 (stated)', '+-0.1', unit='mm', note='316H plate thickness'),
}
d.update({
    'article_width': Dim(50.0, 'S1 Fig. 2c (dimensioned drawing of the driver-specimen assembly)', '+-0.1', note='overall width'),
    'article_height': Dim(52.0, 'S1 Fig. 2c', '+-0.1', note='overall height'),
    'flange_t': Dim(4.0, 'S1 Fig. 2c', '+-0.1', note='driver flange (end bar) thickness'),
    'recess_w': Dim(13.8, 'S1 Fig. 2c (13.80 from the outer edge to the driver stem, both sides)', '+-0.1', note='recess width beside the stem'),
    'shoulder_w': Dim(6.70, 'S1 Fig. 2c', '+-0.05', note='316H specimen shoulder width'),
    'gauge_l': Dim(3.00, 'S1 Fig. 2c detail B', '+-0.05', note='reduced gauge length'),
    'transition_r': Dim(1.80, 'S1 Fig. 2c detail B (R1.80 between shoulder and gauge)', '+-0.05', note='gauge transition radius'),
    'slice_t': Dim(1.5, 'est.: not stated; S1 Fig. 2b shows about ten driver-specimen slices cut by EDM across the 16 mm wide deposit', '+-0.5', note='article thickness (out of plane)'),
    'column_gap': Dim(1.0, 'est.: S1 Fig. 2e-f, a narrow slot between each column and the driver stem', '+-0.5', note='slot between column and stem'),
})
v = lambda k: float(d[k].value)
MAT = 'Alloy 625 (DED drivers) with wrought 316H specimen and columns; 8.2 g/cm3 blended density'
refpart.DENSITY.setdefault(MAT, 8.2)

# ---- geometry: plane x (width) - z (height), thickness along y ----
W, H, tf = v('article_width'), v('article_height'), v('flange_t')
hs = W / 2 - v('recess_w')            # half-width of the driver stem (11.2 mm)
hp = v('316h_plate_thickness') / 2    # the specimen spans the 10 mm plate thickness
sh = v('shoulder_w') / 2
r = v('transition_r')
gh = sh - r                            # gauge half-width (gauge = shoulder - 2 x R1.80 = 3.1 mm)
zg = v('gauge_l') / 2


def arc(cx, cz, a0, a1, n=5):
    return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cz + r * math.sin(math.radians(a0 + (a1 - a0) * i / n)))
            for i in range(1, n)]


right = ([(hs, -H / 2 + tf), (hs, -hp), (sh, -hp), (sh, -zg - r)] + arc(sh, -zg, -90, -180) + [(gh, -zg), (gh, zg)]
         + arc(sh, zg, 180, 90) + [(sh, zg + r), (sh, hp), (hs, hp), (hs, H / 2 - tf)])
left = [(-x, z) for x, z in reversed(right)]
outline = ([(-W / 2, -H / 2), (W / 2, -H / 2), (W / 2, -H / 2 + tf)] + right + [(W / 2, H / 2 - tf), (W / 2, H / 2), (-W / 2, H / 2),
           (-W / 2, H / 2 - tf)] + left + [(-W / 2, -H / 2 + tf)])
T = v('slice_t')
ds = cq.Workplane("XZ").polyline(outline).close().extrude(T / 2, both=True)
# 316H columns welded into the two recesses (the welds are where they meet the driver flanges)
cols = (cq.Workplane("XZ").pushPoints([(sx * (hs + v('column_gap') + (W / 2 - hs - v('column_gap')) / 2), 0) for sx in (-1, 1)])
        .rect(W / 2 - hs - v('column_gap'), H - 2 * tf + 0.02).extrude(T / 2, both=True))
SHAPE = cq.Workplane("XY").add(ds.union(cols).val())

part = Part(
    slug='inl-ded-alloy625-on-316h-advanced-reactor-surveillance-test-article', sources=S, dims=d,
    name='Additive-manufacturing-integrated flat surveillance test article (AMSTA): DED Alloy 625 drivers on a wrought 316H specimen, with 316H columns',
    catalog_id='inl-ded-alloy625-on-316h-advanced-reactor-surveillance-test-article',
    material=MAT,
    process='DED (powder, laser) of Alloy 625 onto wrought 316H, then EDM, machining and laser welding',
    grade='B',
    grade_reason='The driver-specimen outline is a dimensioned drawing (S1 Fig. 2c: 50 x 52 mm, 4 mm flanges, 13.8 mm recesses, 6.70 mm shoulder, 3.00 mm gauge, R1.80 transitions) and the 10 mm plate and deposit sizes are stated in the text; only the slice thickness, the column-to-stem slot and the gauge width (derived from the shoulder and R1.80) are estimated.',
    plausible=['1.5 mm article thickness (not stated)', '1 mm slot between each column and the driver stem',
               'small R0.50 and R1.00 corner fillets of Fig. 2c are left sharp'],
    pins_down=['outline 50 x 52 mm with 4 mm driver flanges and 13.8 mm recesses (S1 Fig. 2c)',
               '316H specimen through the 10 mm plate thickness, shoulder 6.70 mm, gauge 3.00 mm long with R1.80 transitions (S1 Fig. 2c, sec. 2.1)',
               'Alloy 625 deposited as 55 x 16 x 30 mm blocks on both faces of the 316H plate, then cut into slices by EDM (S1 sec. 2.1, Fig. 2a-b)',
               'two wrought 316H columns in the recesses, laser-welded to the drivers (S1 Fig. 2e)'],
    still_guessed=['article thickness (+-0.5 mm)', 'gauge width 3.1 mm (from the shoulder width and the R1.80 transition)', 'weld bead shape (columns are simply fused to the flanges)'],
    min_wall=1.5,
    min_hole=1.0,
    section_axis='x',
    section_at=0.0,
    view=(0.6, -1, 0.7),
    role='Self-loading surveillance coupon: the thermal expansion mismatch between the Alloy 625 drivers and the 316H gauge imposes a controlled cyclic strain on the 316H specimen during plant temperature cycles, so creep-fatigue and corrosion-fatigue damage can be monitored in the reactor environment [S1]',
    method='The I-shaped driver-specimen slice is drawn from the dimensioned outline of S1 Fig. 2c as one polyline (flanges, 22.4 mm stems, then the 316H specimen across the 10 mm plate: 6.70 mm shoulders, R1.80 arcs, a 3.00 mm gauge), extruded to an estimated 1.5 mm. The two 316H columns fill the recesses with a 1 mm slot to the stem and are fused to the flanges where S1 Fig. 2e shows the welds. The DED deposit blocks of Fig. 2a (55 x 16 x 30 mm) are recorded as dimensions but are machined away; the model is the finished article.',
    section_suggestion='the whole article at 0.94x on T3 (it is 52 mm tall against the 47 mm usable plate depth), or the full-size driver-specimen slice without columns turned to fit',
    print_note='At 50 x 52 x 1.5 mm the article lies flat on the T3 plate at 0.94x (the plate is 47 mm deep inside the margins). An all-LPBF version would print the drivers and specimen in one alloy, which defeats the expansion mismatch; FT-1 is better used for the Alloy 625 driver alone, or for a bimetallic coupon if FT-1 can switch powders.',
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.02, angtol=0.2)
