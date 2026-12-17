"""WAAM HIP build cans A and B: concentric single-bead thin walls with 60 deg inclined sections; can B sealed with a welded 1/4 in annular top plate and a weld tube (Oak Ridge National Laboratory (DOE-NE AMMT program, large-scale DED work package)). Issue 576 (nuclear fission reference parts). Run: python build.py (CadQuery env)."""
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
    Source('S1', 'In Situ Monitoring Assisted Large-Scale Additive Manufacturing of Mild Steel and 316L Alloys for Nuclear Applications (ORNL/TM-2023/3090, milestone M3CR-22OR0402031)', 'Oak Ridge National Laboratory, DOE-NE Advanced Materials and Manufacturing Technologies (AMMT) program', '2023-09',
           'https://doi.org/10.2172/2007714',
           'US-gov public domain', 'Sec. 3.2.2: Fig. 3.4 CAD of can A (60 deg inclined walls), Fig. 3.5 views of can A, Fig. 3.6 CAD steps and section of can B (lip, sheet-metal top, enclosed volume), Fig. 3.7 photo of cans A and B; Table 3.1 heights, max OD, min ID and termination; Sec. 4.2 WAAM monitoring; Sec. 5 conclusions'),
]
d = {
    'can_b_height': Dim(342.9, 'S1 Table 3.1 (stated 13.5 in)', '+-3', unit='mm', note='can B height'),
    'can_b_od_max': Dim(254.0, 'S1 Table 3.1 (stated 10 in)', '+-3', unit='mm', note='can B OD max'),
    'can_b_id_min': Dim(101.6, 'S1 Table 3.1 (stated 4.0 in)', '+-2', unit='mm', note='can B ID min'),
    'top_annular_plate_thickness': Dim(6.35, 'S1 Table 3.1 (stated 1/4 in)', '+-0.3', unit='mm', note='top annular plate thickness'),
    'wall_inclination_from_vertical': Dim(60, "S1 Sec. 3.2.2 (stated for can A, 60 deg inward and outward inclined walls); can B's Fig. 3.6 transitions agree", '+-10', unit='deg', note='wall inclination from vertical'),
    'neck_od': Dim(212.0, 'S1 Fig. 3.6 section scaled from the 10 in OD (229 vs 274 px)', '+-8', unit='mm', note='neck OD'),
    'top_neck_height': Dim(47.0, 'S1 Fig. 3.6 section scaled (49 px)', '+-6', unit='mm', note='top neck height'),
    'bottom_neck_height': Dim(37.0, 'S1 Fig. 3.6 section scaled (39 px)', '+-6', unit='mm', note='bottom neck height'),
    'top_plate_od': Dim(223.0, 'S1 Fig. 3.6 section scaled (241 px)', '+-8', unit='mm', note='top plate OD'),
    'substrate_square_side': Dim(292.0, 'S1 Fig. 3.6 section scaled (315 px)', '+-15', unit='mm', note='substrate square side'),
}
# assumptions (not stated in S1)
d.update({
    'wall_t': Dim(5.0, 'est.: S1 says the walls are one bead wide (Sec. 5) but gives no width; single-bead GMAW walls from 0.045 in wire are typically 5-8 mm, and the Fig. 3.6 CAD walls scale to about 3-4 mm', '+-2', note='wall thickness (inner and outer wall, normal to the surface)'),
    'substrate_t': Dim(6.35, 'est.: Fig. 3.6 base plate scales to about 0.23 in; a 1/4 in plate assumed', '+-3', note='substrate (build plate) thickness'),
    'tube_od': Dim(12.7, 'est.: Fig. 3.7 photo shows a thin weld tube on top of can B; size not stated (1/2 in tube assumed)', '+-4', note='weld (fill/evacuation) tube OD'),
    'tube_id': Dim(9.5, 'est.: 1/2 in tube with a 1.6 mm wall', '+-3', note='weld tube bore'),
    'tube_h': Dim(40.0, 'est.: Fig. 3.7 photo, tube rises roughly 1.5 in above the top plate', '+-20', note='weld tube height above the plate'),
})
v = lambda k: float(d[k].value)
MILD = 'mild steel (ER70S-6 wire)'
refpart.DENSITY.setdefault(MILD, 7.85)  # handbook density of low-carbon steel

# ---- geometry ----
# Can B on its substrate, axis on Z, substrate top at z = 0. Table 3.1's 13.5 in height is taken as the walls plus
# the 1/4 in top plate (est.). Outer wall: bottom neck, 60 deg (from vertical) cone out to the 10 in OD, straight wall,
# cone back in, top neck. Inner wall: straight 4.0 in ID tube. The annulus between them is the powder volume,
# closed by the substrate and the welded annular plate, open only through the weld tube.
H = v('can_b_height'); tp = v('top_annular_plate_thickness'); Hw = H - tp
t = v('wall_t')
r_n, r_m = v('neck_od') / 2, v('can_b_od_max') / 2
r_i = v('can_b_id_min') / 2
phi = math.radians(v('wall_inclination_from_vertical'))
dz = (r_m - r_n) / math.tan(phi)              # height of each 60 deg cone
za, zb = v('bottom_neck_height'), v('bottom_neck_height') + dz
zd = Hw - v('top_neck_height'); zc = zd - dz
k = t * math.tan(phi / 2)                     # z shift of an inward-offset corner (turn angle phi)
e = 0.5                                       # walls overlap the substrate and plate by 0.5 mm (clean unions)


def revolve(pts):
    return cq.Workplane("XZ").polyline(pts).close().revolve(360, (0, 0, 0), (0, 1, 0))


outer_wall = revolve([(r_n - t, -e), (r_n, -e), (r_n, za), (r_m, zb), (r_m, zc), (r_n, zd), (r_n, Hw + e),
                      (r_n - t, Hw + e), (r_n - t, zd + k), (r_m - t, zc + k), (r_m - t, zb - k), (r_n - t, za - k)])
inner_wall = revolve([(r_i, -e), (r_i + t, -e), (r_i + t, Hw + e), (r_i, Hw + e)])
S_sub, t_sub = v('substrate_square_side'), v('substrate_t')
substrate = cq.Workplane("XY").workplane(offset=-t_sub).rect(S_sub, S_sub).extrude(t_sub)
plate = cq.Workplane("XY").workplane(offset=Hw).circle(v('top_plate_od') / 2).circle(r_i).extrude(tp)
r_tube = (r_i + t + r_n - t) / 2              # weld tube over the middle of the annulus at the top neck
tube = (cq.Workplane("XY").workplane(offset=Hw).center(r_tube, 0).circle(v('tube_od') / 2)
        .extrude(tp + v('tube_h')))
body = (substrate.union(outer_wall).union(inner_wall).union(plate).union(tube)
        .cut(cq.Workplane("XY").workplane(offset=Hw - 1).center(r_tube, 0).circle(v('tube_id') / 2)
             .extrude(tp + v('tube_h') + 2)))
SHAPE = cq.Workplane("XY").add(body.val())

# shape notes: Two concentric single-bead walls standing on a square substrate: a straight inner tube (4.0 in ID) and an outer wall with a narrow neck at the bottom, a 60 deg (from vertical) outward cone to the 10 in maximum OD, a tall straight section, an inward cone and a narrow top neck; a 1/4 in annular plate closes the top of the annulus and a small weld tube rises from the plate. The annulus between the walls is the enclosed powder volume.
# grade hint: C: Table 3.1 states height, max OD, min ID and the 1/4 in plate; necks and plate OD scaled from the Fig. 3.6 CAD section; wall thickness and weld tube estimated
part = Part(
    slug='ornl-waam-mild-steel-concentric-hip-can', sources=S, dims=d,
    name='WAAM HIP build can B (concentric single-bead walls, welded 1/4 in annular top plate)',
    catalog_id='ornl-waam-mild-steel-concentric-hip-can',
    material=MILD,
    process='WAAM (wire-arc DED, GMAW)',
    grade='C',
    grade_reason="Table 3.1 of S1 states can B's height (13.5 in), maximum OD (10 in), minimum ID (4.0 in) and the 1/4 in annular top plate, and the text gives the 60 deg inclined walls (for can A); the neck diameter, neck heights, plate OD and substrate are scaled from the CAD section in Fig. 3.6, and the wall thickness (one bead, not given) and the weld tube are estimates.",
    plausible=['5 mm single-bead walls', 'a 1/2 in weld tube 40 mm tall over the middle of the annulus', '1/4 in substrate plate'],
    pins_down=['13.5 in height, 10 in maximum OD, 4.0 in minimum ID and the 1/4 in annular top plate (Table 3.1)',
               '60 deg inclined transitions between the necks and the full-diameter wall (stated for can A; same form in Fig. 3.6)',
               'two concentric walls standing on a substrate, the annulus between them closed by the top plate (Fig. 3.6 section)'],
    still_guessed=['wall thickness (one bead, width not stated)', 'neck OD and neck heights (scaled from Fig. 3.6, +-6-8 mm)',
                   'whether Table 3.1 height includes the plate (taken as walls plus plate)', 'weld tube size and position', 'substrate size and thickness'],
    min_wall=t,
    min_hole=v('tube_id'),
    section_axis='y',
    section_at=0.0,
    view=(1, -1, 0.7),
    role="Printed thin-walled pressure vessel (HIP can) whose annulus is to be powder filled and HIPed; mild steel is the report's alloy for such nuclear manufacturing aids [S1 Abstract, Sec. 3.2.2]",
    method="Table 3.1 of S1 gives can B's height, maximum OD, minimum ID and the 1/4 in plate. The outer wall's form (narrow necks at both ends, 60 deg cones to the full 10 in diameter) and the substrate come from the CAD section of can B in Fig. 3.6, scaled from the 10 in OD (0.93 mm per pixel at 200 dpi) and the 13.5 in height; the cones use the 60 deg inclination stated for can A. Both walls are revolved profiles of one assumed bead width; the annulus is closed by the substrate and the welded annular plate and is open only through a weld tube (size assumed).",
    section_suggestion='a full-size 11 mm thick slab of the outer wall cut on the XZ plane, from the substrate up through the bottom neck and the 60 deg cone into the straight wall (about 100 x 30 mm), printed flat on T3',
    print_note="Can B is 292 x 292 x 389 mm on its substrate, so FT-1 takes the whole can only at about 0.05x on D40, where the 5 mm walls shrink to 0.26 mm, near FT-1's resolution. Print a full-size slab of the half-section instead: the outer wall from a stub of the substrate up through the bottom neck and the 60 deg cone into the straight wall (about 100 x 30 mm), 11 mm thick, flat on T3. That keeps the single-bead wall at its real thickness and shows the overhang the WAAM build had to manage.",
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.05, angtol=0.2)
