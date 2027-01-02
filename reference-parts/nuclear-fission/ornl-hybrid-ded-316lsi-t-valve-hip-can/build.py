"""T-valve HIP can: fully enclosed, double-walled tee (valve-body shell) printed by hybrid laser hot-wire DED, to be powder filled and HIPed (Oak Ridge National Laboratory (DOE-NE AMMT program, large-scale DED work package)). Issue 576 (nuclear fission reference parts). Run: python build.py (CadQuery env)."""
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
           'US-gov public domain', 'Sec. 3.3: Fig. 3.8 isometric and Fig. 3.9 CAD section of the HIP valve with a 5.5 in scale bar; Figs. 3.10-3.24 build sequence (major cylinder, 90 deg overhang lid, fixturing tube, branch inner and outer walls, flange); Fig. 3.25 final HIP can after machining away the substrate; text: ~7 mm single-bead wall, 10.5 in tall x 5.5 in OD, 45 deg outer wall flanges, ~7 h for the major cylinder; Sec. 4.3 in situ monitoring; Sec. 5 conclusions'),
]
d = {
    'overall_height': Dim(266.7, 'S1 Sec. 3.3.2 and Sec. 5 (stated 10.5 in)', '+-3', unit='mm', note='overall height (run cylinder)'),
    'run_end_od': Dim(139.7, 'S1 Sec. 3.3.2 (stated 5.5 in OD; Fig. 3.9 scale bar spans the run end OD)', '+-2', unit='mm', note='run end OD'),
    'run_middle_od': Dim(160.8, 'S1 Fig. 3.9 scaled from the 5.5 in bar (373 vs 324 px)', '+-3', unit='mm', note='run middle OD'),
    'run_bore': Dim(106.9, 'S1 Fig. 3.9 scaled (248 px)', '+-3', unit='mm', note='run bore'),
    'wall_thickness': Dim(3.5, 'S1 Fig. 3.9 scaled (cut walls 6-9 px = 2.6-3.9 mm); the text gives ~7 mm as the as-deposited single bead', '+-1', unit='mm', note='wall thickness (design)'),
    'outer_wall_flange_angle': Dim(45, "S1 Sec. 3.3.2 (stated 'outer wall flanges are 45 deg')", '+-2', unit='deg', note='outer wall flange angle'),
    'run_end_straight_length': Dim(41.6, 'S1 Fig. 3.9 scaled (bottom 96 px, top 102 px, averaged)', '+-3', unit='mm', note='run end straight length'),
    'branch_axis_height_above_the_bottom': Dim(131.0, 'S1 Fig. 3.9 scaled (branch centered near mid-height)', '+-3', unit='mm', note='branch axis height above the bottom'),
    'branch_tube_od': Dim(128.5, 'S1 Fig. 3.9 scaled (298 px)', '+-4', unit='mm', note='branch tube OD'),
    'branch_bore': Dim(98.3, 'S1 Fig. 3.9 scaled (228 px)', '+-4', unit='mm', note='branch bore'),
    'branch_flange_od': Dim(171.2, 'S1 Fig. 3.9 scaled (397 px)', '+-4', unit='mm', note='branch flange OD'),
    'branch_flange_thickness': Dim(23.3, 'S1 Fig. 3.9 scaled (54 px)', '+-3', unit='mm', note='branch flange thickness'),
    'branch_end_face_from_run_axis': Dim(181.7, 'S1 Fig. 3.9 scaled (421.5 px)', '+-5', unit='mm', note='branch end face from run axis'),
}
v = lambda k: float(d[k].value)
refpart.DENSITY.setdefault('316LSi', 7.95)  # 316L handbook density (316LSi differs only in Si)

# ---- geometry ----
# Run (major) cylinder on Z (bottom at z = 0), branch (offshoot) on +X at the branch axis height. The outer
# envelope is unioned first; the bores and one continuous internal cavity (run + branch + flange) are cut after.
H = v('overall_height')
R_end, R_mid = v('run_end_od') / 2, v('run_middle_od') / 2
r_b = v('run_bore') / 2
t = v('wall_thickness')
ang = math.radians(v('outer_wall_flange_angle'))
z1 = v('run_end_straight_length')            # top of the bottom end section
z2 = z1 + (R_mid - R_end) / math.tan(ang)     # 45 deg flange (chamfer) up to the middle OD
z4 = H - v('run_end_straight_length')         # bottom of the top end section
z3 = z4 - (R_mid - R_end) / math.tan(ang)
zb = v('branch_axis_height_above_the_bottom')
R_bt, r_bb = v('branch_tube_od') / 2, v('branch_bore') / 2
R_fl, T_fl = v('branch_flange_od') / 2, v('branch_flange_thickness')
X_end = v('branch_end_face_from_run_axis')
k = t * math.tan(ang / 2)                     # inward offset of a 45 deg corner moves it by t*tan(22.5 deg) along z


def revolve(pts):
    return cq.Workplane("XZ").polyline(pts).close().revolve(360, (0, 0, 0), (0, 1, 0))


def xcyl(r, x0, x1):
    return cq.Workplane("YZ", origin=(x0, 0, zb)).circle(r).extrude(x1 - x0)


run_outer = revolve([(0, 0), (R_end, 0), (R_end, z1), (R_mid, z2), (R_mid, z3), (R_end, z4), (R_end, H), (0, H)])
outer = run_outer.union(xcyl(R_bt, 0, X_end - T_fl)).union(xcyl(R_fl, X_end - T_fl, X_end))

run_cav = revolve([(r_b + t, t), (R_end - t, t), (R_end - t, z1 + k), (R_mid - t, z2 + k), (R_mid - t, z3 - k),
                   (R_end - t, z4 - k), (R_end - t, H - t), (r_b + t, H - t)])
cav = (run_cav.union(xcyl(R_bt - t, 0, X_end - t)).union(xcyl(R_fl - t, X_end - T_fl + t, X_end - t))
       .cut(cq.Workplane("XY").workplane(offset=-1).circle(r_b + t).extrude(H + 2))  # keeps the run inner wall
       .cut(xcyl(r_bb + t, 0, X_end + 1)))                                           # keeps the branch inner wall

body = (outer.cut(cq.Workplane("XY").workplane(offset=-1).circle(r_b).extrude(H + 2))
        .cut(xcyl(r_bb, 0, X_end + 1))
        .cut(cav))
SHAPE = cq.Workplane("XY").add(body.val())

# shape notes: Tee: a vertical run (major) cylinder, 5.5 in OD at both ends, stepping out with 45 deg chamfers to a larger middle section; a horizontal branch (offshoot) tube at mid-height ending in a wider flange. Everything is double-walled: inner and outer walls (~3.5 mm in the CAD, ~7 mm single bead as printed) enclose one continuous cavity that runs through the run cylinder, the branch tube and the flange, closed by flat 90 deg end lids. Both bores are open (run bore through, branch bore meeting it). Powder-fill and HIP later.
# grade hint: C: two stated dimensions (10.5 in tall, 5.5 in OD) plus a CAD section with a scale bar from which bores, steps, branch, flange and walls are scaled
part = Part(
    slug='ornl-hybrid-ded-316lsi-t-valve-hip-can', sources=S, dims=d,
    name='T-valve HIP can (fully enclosed double-walled tee, hybrid laser hot-wire DED)',
    catalog_id='ornl-hybrid-ded-316lsi-t-valve-hip-can',
    material='316LSi',
    process='DED (laser hot-wire, hybrid additive/subtractive)',
    grade='C',
    grade_reason="The report states the overall size (10.5 in tall, 5.5 in OD), the ~7 mm single-bead wall and the 45 deg outer flanges (S1 Sec. 3.3.2); everything else (run bore, the bulged middle section, branch tube, bore and flange, the cavity and the design walls) is scaled from the CAD section in Fig. 3.9 against its 5.5 in scale bar, to about +-3-5 mm.",
    plausible=[],
    pins_down=['10.5 in (267 mm) overall height and 5.5 in (140 mm) run OD (stated)', '45 deg outer wall flanges and flat 90 deg overhang lids (stated)',
               'double-walled tee with one continuous enclosed cavity through the run, branch and flange (Fig. 3.9 section)',
               'proportions of bores, middle section, branch and flange (Fig. 3.9, scaled from the 5.5 in bar)'],
    still_guessed=['wall thickness: Fig. 3.9 scales to about 3.5 mm, the text says the single bead is about 7 mm (the run outside was machined to net shape); the model follows the figure',
                   'branch axis height (scaled, about mid-height)', 'no powder-fill or evacuation tube is shown in the report, so none is modeled',
                   'the sacrificial fixturing tube opposite the branch (Figs. 3.16-3.17, 3.25) is left off'],
    min_wall=t,
    min_hole=round((R_bt - t) - (r_bb + t), 1),
    section_axis='y',
    section_at=0.0,
    view=(1, -1, 0.6),
    role='Printed, fully enclosed shell of a tee valve body; its inner cavity is to be powder filled and HIPed to make a PM-HIP valve body in place of a casting or forging [S1 Sec. 3.3.2]',
    method="The CAD section in S1 Fig. 3.9 has a 5.5 in scale bar that spans the run cylinder's end OD; radial and branch-direction features were scaled from it (0.431 mm per pixel at 200 dpi) and heights from the stated 10.5 in (0.420 mm per pixel; the figure's height comes out about 4 % taller than stated). The run cylinder is a revolved profile with 45 deg steps to the bulged middle section; the branch tube and flange are cylinders on +X at mid-height. One cavity (the run annulus offset inward by the wall, plus the branch and flange annuli) is cut from the inside, leaving the inner wall of the branch crossing the run cavity as in the figure. The result is one solid with an internal void (two shells).",
    section_suggestion='a full-size 11 mm thick slab of the run wall cut on the XZ plane (bottom lid, end section and 45 deg flange, about 60 x 27 mm, both walls and the cavity) printed flat on T3',
    print_note="The whole tee (262 x 171 x 267 mm) fits FT-1 only at about 0.09x on D40, where the 3.5 mm walls shrink to 0.31 mm and the 8 mm cavity gap to 0.7 mm, both near FT-1's resolution. The better coupon is full size: an 11 mm thick slab of the half-section through the run wall from the bottom lid up past the 45 deg flange (about 60 x 27 mm), printed flat on T3. It shows the double wall, the cavity and the flat 90 deg lid, which are what the report is about. Printed whole, the enclosed cavity would trap powder, so a scaled print needs a drain hole (for example in the flange face).",
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.05, angtol=0.2)
