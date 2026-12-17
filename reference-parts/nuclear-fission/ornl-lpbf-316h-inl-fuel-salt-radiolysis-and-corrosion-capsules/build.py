"""Fuel-salt radiolysis capsule (capsule tube plus down tube) and monolithic ex situ corrosion capsule (Oak Ridge National Laboratory for Idaho National Laboratory (DOE-NE AMMT program)). Issue 576 (nuclear fission reference parts). Run: python build.py (CadQuery env)."""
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
    # --- radiolysis capsule tube and down tube (S1 Fig. 1-2) ---
    'capsule_tube_outer_diameter': Dim(19.0, 'S1 Fig. 2 photo (ruler in frame): the 30 capsule tubes are ~0.65 of the corrosion-capsule body width at the same depth', '+-1.5', unit='mm',
                                       note='radiolysis capsule tube OD (the research row had estimated 20 +-10 mm from the plate count)'),
    'capsule_tube_wall': Dim(1.0, 'est.: thin printed wall like the corrosion-capsule neck rim in S1 Fig. 2', '+-0.3', note='radiolysis capsule tube wall'),
    'capsule_tube_length': Dim(100, 'est.: S1 Fig. 2 shows the tubes 4-6 diameters long where not hidden; the S1 Fig. 1 schematic is not to scale', '+-30', note='radiolysis capsule tube length (hemispherical bottom to open top)'),
    'down_tube_od': Dim(5.0, 'S1 Fig. 2 photo, scaled from the ruler (the 15 down tubes lie next to it)', '+-0.5', note='down tube OD'),
    'down_tube_id': Dim(3.0, 'est.: S1 Fig. 2 open ends', '+-0.5', note='down tube bore'),
    'down_tube_length': Dim(150, 'est.: S1 Fig. 2 (about 120 mm visible) and S1 Fig. 1 (the down tube runs from above the tee to near the salt, longer than the capsule tube)', '+-30', note='down tube length'),
    # --- monolithic ex situ corrosion capsule (S1 Fig. 3-4) ---
    'corr_neck_od': Dim(19.8, 'S1 Fig. 2 photo, open ends of the front-row capsules scaled from the ruler (19.4 mm) with ~4 % for their distance behind it', '+-1.0', note='corrosion capsule neck OD'),
    'corr_body_od': Dim(29.1, 'S1 Fig. 4 side view: body/neck width ratio 1.47, times the neck OD', '+-2', note='corrosion capsule body OD (salt chamber)'),
    'corr_body_len': Dim(57, 'S1 Fig. 4: 1.95 body diameters from the dome bottom to the shoulder', '+-5', note='body length including the hemispherical bottom'),
    'corr_neck_len': Dim(38, 'S1 Fig. 4: 1.32 body diameters from the shoulder to the neck rim', '+-4', note='shoulder plus neck length'),
    'corr_fill_tube_od': Dim(6.5, 'S1 Fig. 2 (ruler-scaled, 6.2-6.6 mm) and S1 Fig. 4 (0.23 of the body)', '+-0.5', note='central fuel-salt fill tube OD'),
    'corr_fill_tube_id': Dim(3.3, 'S1 Fig. 2 open ends, ruler-scaled', '+-0.5', note='fill tube bore'),
    'corr_fill_tube_proud': Dim(6.5, 'S1 Fig. 4: tube stands ~0.23 body diameters above the neck rim', '+-2', note='fill tube length above the neck rim'),
    'corr_body_wall': Dim(1.5, 'est.: salt-chamber wall, sectioned after the test (S1); not stated', '+-0.5', note='body wall'),
    'corr_neck_wall': Dim(1.0, 'est.: S1 Fig. 2 and 4 show a thin rim at the open neck', '+-0.3', note='neck wall'),
    'support_edge_z': Dim(44, 'S1 Fig. 4: a faint seam on the body ~0.45 body diameters below the shoulder, taken as where the support meets the wall', '+-5', note='height of the support\'s outer lower edge above the dome bottom'),
    'support_t': Dim(3.0, 'est.: S1 Fig. 3 hatches a band a few mm thick', '+-1', note='gas-permeable support thickness (vertical)'),
    'support_hole_d': Dim(1.2, 'est.: S1 calls the support gas-permeable and hatches it as a lattice; drawn here as axial holes', '+-0.4', note='support perforation diameter'),
    'support_pitch': Dim(2.4, 'est.: two hole diameters', '+-0.5', note='support perforation pitch (square grid)'),
    'plate_t': Dim(2.0, 'est.: a stand-in for the build plate, so the separately printed parts form one solid (not a part)', '', note='common base plate'),
    'gap': Dim(6.0, 'est.: layout spacing between the parts on the plate', '', note='spacing between parts'),
}
v = lambda k: float(d[k].value)
refpart.DENSITY.setdefault('316H', 7.95)


def test_tube(od, wall, length):
    """Open-top tube with a hemispherical bottom, dome bottom at z=0."""
    R = od / 2
    ri = R - wall
    o = cq.Workplane("XY").sphere(R).translate((0, 0, R)).union(cq.Workplane("XY").workplane(offset=R).circle(R).extrude(length - R))
    i = cq.Workplane("XY").sphere(ri).translate((0, 0, R)).union(cq.Workplane("XY").workplane(offset=R).circle(ri).extrude(length - R + 1))
    return o.cut(i)


def corrosion_capsule():
    """Monolithic corrosion capsule, dome bottom at z=0: salt chamber, 45 deg shoulder, open neck for the zeolite, a central
    fill tube reaching through a perforated umbrella-shaped support into the salt chamber."""
    Rb, Rn = v('corr_body_od') / 2, v('corr_neck_od') / 2
    rb, rn = Rb - v('corr_body_wall'), Rn - v('corr_neck_wall')
    zb = v('corr_body_len')
    zs = zb + (Rb - Rn)  # 45 deg shoulder
    ztop = zb + v('corr_neck_len')
    prof_o = [(0, Rb), (Rb, Rb), (Rb, zb), (Rn, zs), (Rn, ztop), (0, ztop)]
    prof_i = [(0, Rb), (rb, Rb), (rb, zb), (rn, zs + (rb - rn) * 0 + (Rb - rb)), (rn, ztop + 1), (0, ztop + 1)]
    outer = cq.Workplane("XZ").polyline(prof_o).close().revolve(360, (0, 0, 0), (0, 1, 0)).union(
        cq.Workplane("XY").sphere(Rb).translate((0, 0, Rb)))
    inner = cq.Workplane("XZ").polyline(prof_i).close().revolve(360, (0, 0, 0), (0, 1, 0)).union(
        cq.Workplane("XY").sphere(rb).translate((0, 0, Rb)))
    body = outer.cut(inner)
    # umbrella support: lower surface rises 45 deg from the wall (z = support_edge_z at r = rb) to the fill tube
    rt_o, rt_i = v('corr_fill_tube_od') / 2, v('corr_fill_tube_id') / 2
    z0 = v('support_edge_z')
    zc = z0 + (rb - rt_o)  # lower surface at the tube
    t = v('support_t')
    sup_prof = [(rt_i, zc), (rb + 0.2, z0), (rb + 0.2, z0 + t), (rt_i, zc + t)]
    sup = cq.Workplane("XZ").polyline(sup_prof).close().revolve(360, (0, 0, 0), (0, 1, 0))
    p = v('support_pitch')
    n = int(rb // p) + 1
    pts = [(i * p, j * p) for i in range(-n, n + 1) for j in range(-n, n + 1)
           if rt_o + 0.6 + v('support_hole_d') / 2 < math.hypot(i * p, j * p) < rb - 0.4 - v('support_hole_d') / 2]
    holes = cq.Workplane("XY").workplane(offset=z0 - 1).pushPoints(pts).circle(v('support_hole_d') / 2).extrude(zc + t - z0 + 2)
    sup = sup.cut(holes)
    tube = cq.Workplane("XY").workplane(offset=zc).circle(rt_o).circle(rt_i).extrude(ztop + v('corr_fill_tube_proud') - zc)
    cap = body.union(sup).union(tube)
    return cap, len(pts)


CORR, n_holes = corrosion_capsule()
RAD = test_tube(v('capsule_tube_outer_diameter'), v('capsule_tube_wall'), v('capsule_tube_length'))
DOWN = cq.Workplane("XY").circle(v('down_tube_od') / 2).circle(v('down_tube_id') / 2).extrude(v('down_tube_length'))

# layout along x on a common plate (top at z=0); the domes sink 0.5 mm into it so everything is one solid
g = v('gap')
x_c = 0.0
x_r = v('corr_body_od') / 2 + g + v('capsule_tube_outer_diameter') / 2
x_d = x_r + v('capsule_tube_outer_diameter') / 2 + g + v('down_tube_od') / 2
sink = 0.5
x0, x1 = -v('corr_body_od') / 2 - g, x_d + v('down_tube_od') / 2 + g
w_y = v('corr_body_od') + 2 * g
plate = cq.Workplane("XY").workplane(offset=-v('plate_t')).center((x0 + x1) / 2, 0).rect(x1 - x0, w_y).extrude(v('plate_t'))
SHAPE = (plate.union(CORR.translate((x_c, 0, -sink))).union(RAD.translate((x_r, 0, -sink)))
         .union(DOWN.translate((x_d, 0, -0.01))))

part = Part(
    slug='ornl-lpbf-316h-inl-fuel-salt-radiolysis-and-corrosion-capsules', sources=S, dims=d,
    name='Fuel-salt radiolysis capsule tube and down tube, and monolithic ex situ corrosion capsule (LPBF 316H, for INL)',
    catalog_id='ornl-lpbf-316h-inl-fuel-salt-radiolysis-and-corrosion-capsules',
    material='316H',
    process='LPBF',
    grade='C',
    grade_reason=('No dimension is stated. The corrosion capsule\'s diameters are scaled from the S1 Fig. 2 batch photo, which has a '
                  'ruler in frame, and its proportions from the S1 Fig. 4 side view; the radiolysis capsule tube and down tube '
                  'diameters come from the same photo, but their lengths and all walls are estimates (grade D for those).'),
    plausible=[f'the gas-permeable support drawn as a 3 mm umbrella-shaped plate rising 45 deg to the fill tube, perforated by {n_holes} axial 1.2 mm holes (S1 hatches a lattice band; its form is not shown)',
               'the fill tube ending at the underside of the support, opening into the salt chamber (S1 Fig. 3 draws it reaching the support)',
               'wall thicknesses (1.0-1.5 mm)'],
    pins_down=['radiolysis capsule: a printed test tube with a hemispherical bottom plus a separate printed down tube; compression fittings (not printed) join them so gas flows in, over the salt and out the down tube (S1 Fig. 1)',
               'corrosion capsule: one piece with a domed salt chamber, a shoulder, an open neck for zeolite, a central fill tube standing above the neck and a gas-permeable support between the two chambers (S1 Fig. 3-4)',
               'sizes relative to a ruler and to each other (S1 Fig. 2 and 4)'],
    still_guessed=['radiolysis tube lengths (+-30 mm)', 'the support\'s real lattice form and its height', 'walls', 'end details for the compression fittings (plain tube ends modeled)'],
    min_wall=1.0,
    min_hole=1.2,
    section_axis='y',
    section_at=0.0,
    view=(1, -1.3, 1.1),
    role='Radiolysis capsule: holds fuel salt while a carrier gas flows in, over the salt and out the down tube to carry radiolysis products to analysis under 8 MeV electron pulses | corrosion capsule: salt below, zeolite absorbent above a gas-permeable support; sectioned after the test to study salt corrosion of the 316H wall [S1]',
    method=(f'Three separately printed 316H parts, each a solid of revolution, stood upright as printed (S1 Sec. 2.4: downward-facing '
            'hemispherical bases on supports) on a 2 mm plate that only stands in for the build plate, so they form one solid: '
            'left, the monolithic ex situ corrosion capsule; middle, the radiolysis capsule tube; right, the radiolysis down tube. '
            'Diameters are scaled from S1 Fig. 2, which shows the 30 capsule tubes, 15 down tubes and 20 corrosion capsules of one '
            'Renishaw AM250 batch next to a ruler (ruler scale applied at the front row, with ~4 % for depth); the corrosion '
            'capsule\'s lengths come from the side view of the 17 M2-printed capsules (S1 Fig. 4) as ratios to its body. Inside the '
            'corrosion capsule the support is a representative perforated umbrella (S1 shows a hatched lattice band), printable '
            'without supports at 45 deg, with the central fill tube passing through it into the salt chamber. The plate adds '
            f'{(x1 - x0) * w_y * v("plate_t") / 1000:.1f} cm3 to the model volume and mass below.'),
    section_suggestion='the corrosion capsule\'s shoulder region (support, fill tube and neck root), a 15 mm slice through the axis, or the whole capsule at ~0.37x on T3',
    print_note=('None of the three fits FT-1 full size (the corrosion capsule is 29 x 101 mm, the tubes 100-150 mm long). The useful '
                'full-size test is a 15 mm tall band of the corrosion capsule through the shoulder: the perforated 45 deg support, the '
                'fill tube and the neck, on the D40 plate (29 mm across). The 1.2 mm support holes are fine for FT-1; the domes need '
                'rigid supports, as S1 found for the liners.'),
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.05, angtol=0.2)
