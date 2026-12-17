"""Windowless (open-aperture) gravity flow cell for on-line optical analysis of molten salt: AM 316L upper reservoir draining into a 6 in flow-cell tube with two opposing open apertures (Argonne National Laboratory, Chemical and Fuel Cycle Technologies Division [S1]). Issue 576 (nuclear fission reference parts). Run: python build.py (CadQuery env)."""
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
    Source('S1', 'Windowless Optical Cell Flow System (ANL-21/11, milestone M3FT-21AN040105013)', 'Argonne National Laboratory, Chemical and Fuel Cycle Technologies Division, for the DOE-NE MPACT campaign', '2022-01',
           'https://doi.org/10.2172/2583371',
           'US-gov public domain', 'Sec. 2 text dimensions (reservoir ID, flow-cell length, ID and wall, aperture sizes, head, charge, run count); Fig. 2 tube-with-orifice sketch; Fig. 3 operating schematic; Fig. 4 left photo of the batch-operation cell (600 mL reservoir, 4.8 mm aperture), Fig. 4 right recirculating system; Fig. 5 aperture stills; Sec. 3 results'),
    Source('S2', 'Flow cell sample generator (US 2021/0172853 A1; granted as US 11,415,502 B2)', 'UChicago Argonne, LLC (Argonne National Laboratory)', '2021-06-10',
           'https://patents.google.com/patent/US20210172853A1/en',
           'US patent (public domain drawings)', 'gravity flow cell conduit with a sample-ejection orifice and a gas-injection orifice (Fig. 7A-7D); the earlier sample-generator use of the flow cell'),
]
d = {
    'reservoir_inner_diameter': Dim(114.3, 'S1 Sec. 2 p. 4 (stated 4.5 in)', '+-0.5', unit='mm', note='reservoir inner diameter'),
    'reservoir_capacity': Dim(600, 'S1 Fig. 4 caption (stated)', '+-50', unit='mL', note='reservoir capacity (taken as the volume up to the rim)'),
    'flow_cell_length': Dim(152.4, 'S1 Sec. 2 p. 4 (stated 6 in)', '+-2', unit='mm', note='flow cell length (modeled as the tube length outside the drain neck)'),
    'flow_cell_inner_diameter': Dim(8.103, 'S1 Sec. 2 p. 4 (stated 0.319 in)', '+-0.05', unit='mm', note='flow cell inner diameter; also used for the drain bore through the floor and neck (est.)'),
    'flow_cell_wall_thickness': Dim(0.711, 'S1 Sec. 2 p. 4 (stated 0.028 in)', '+-0.05', unit='mm', note='flow cell wall thickness'),
    'flow_cell_outer_diameter': Dim(9.525, 'est.: stated ID plus two stated walls (0.319 + 2 x 0.028 = 0.375 in, a standard 3/8 in tube)', '+-0.05', unit='mm', note='flow cell outer diameter'),
    'small_aperture_diameter': Dim(1.587, 'S1 Sec. 2 p. 4 (stated 1/16 in, drilled)', '+-0.05', unit='mm', note='small aperture diameter'),
    'large_aperture_diameter': Dim(4.762, 'S1 Sec. 2 p. 4 (stated 3/16 in, drilled); S1 Fig. 4 caption 4.8 mm', '+-0.05', unit='mm', note='large aperture diameter'),
    'salt_charge_per_batch_run': Dim(250, 'S1 Sec. 2 p. 5 (stated)', '', unit='mL', note='salt charge per batch run'),
    'fluid_head_salt_surface_to_flow_cell_out': Dim(63.5, 'S1 Sec. 2 p. 5 (stated 2.5 in with the 250 mL charge)', '+-3', unit='mm', note='fluid head, salt surface to flow-cell outlet (outlet taken as the tube end on its axis; the elbow is not modeled)'),
    'reservoir_wall_thickness': Dim(10.0, "est.: S1 Fig. 4 left photo, rim band about 0.075 of the rim's outer width, scaled from the 4.5 in ID", '+-3', unit='mm', note='reservoir wall thickness'),
    'reservoir_outer_height': Dim(71.0, 'est.: S1 Fig. 4 left photo, side about 0.52 of the outer diameter, scaled from the 4.5 in ID; also holds 600 mL with the coned floor', '+-10', unit='mm', note='reservoir outer height (sets the floor thickness under the drain)'),
    'drain_neck_outer_diameter': Dim(25.4, 'est.: S1 Fig. 4 left photo, neck below the reservoir about 0.18 of its outer diameter', '+-5', unit='mm', note='drain neck outer diameter'),
}
# dimensions the report does not give (estimates)
d.update({
    'floor_cone_angle': Dim(10.0, 'est.: S1 Fig. 3 schematic shows a coned bottom draining to the center; a shallow cone keeps 600 mL within the photo height', '+-10', unit='deg', note='floor slope from horizontal'),
    'neck_length_below_reservoir': Dim(12.0, 'est.: S1 Fig. 4 left photo, neck seen below the reservoir, partly hidden by the insulation board', '+-6', note='neck protrusion below the reservoir bottom'),
    'tube_axis_above_neck_bottom': Dim(6.0, 'est.: joint detail that keeps the bored junction inside the neck (the real cell uses a compression fitting)', '+-3', note='height of the tube axis start above the neck bottom face'),
    'aperture_position_along_tube': Dim(100.0, 'est.: S1 Fig. 4 left photo, small hole about two-thirds of the way along the tube', '+-25', note='aperture axis distance from the neck surface along the tube'),
    'rib_count': Dim(6, 'est.: S1 Fig. 4 left photo, three ribs visible across the back half of the reservoir', '+-2', unit='count', note='radial ribs on the floor'),
    'rib_thickness': Dim(3.0, 'est.: S1 Fig. 4 left photo, thin ribs', '+-1.5', note='rib thickness'),
    'rib_height_at_wall': Dim(35.0, 'est.: S1 Fig. 4 left photo, rib tops start below the rim', '+-15', note='rib height above the floor at the wall'),
    'rib_top_edge_slope': Dim(45.0, 'est.: S1 Fig. 4 left photo, rib top edges about 44 deg from horizontal after allowing for the ~12 deg camera elevation', '+-10', unit='deg', note='rib top edge slope toward the center'),
    'rib_azimuth_offset': Dim(30.0, 'est.: rib orientation relative to the tube is not visible; set so no rib lies over the tube exit', '', unit='deg', note='angle of the first rib from the tube direction'),
})
v = lambda k: float(d[k].value)

# ---- geometry ----
# z = 0 at the bottom of the coned floor (drain inlet), reservoir axis = z, tube leaves along +x
R = v('reservoir_inner_diameter') / 2.0
Ro = R + v('reservoir_wall_thickness')
A_res = math.pi * R ** 2                                    # mm2
cone_h = R * math.tan(math.radians(v('floor_cone_angle')))  # depth of the coned floor
V_cone = A_res * cone_h / 3.0                               # mm3 held by the cone
h_wall = (v('reservoir_capacity') * 1000.0 - V_cone) / A_res  # straight inner wall above the cone (600 mL to the rim)
z_rim = cone_h + h_wall
t_bot = v('reservoir_outer_height') - z_rim                  # floor thickness under the drain
assert t_bot > 2.0, t_bot
z_bot = -t_bot

# reservoir: revolved profile (outer wall, flat outer bottom, coned inner floor)
prof = [(0.0, z_bot), (Ro, z_bot), (Ro, z_rim), (R, z_rim), (R, cone_h), (0.0, 0.0)]
body = cq.Workplane("XZ").polyline(prof).close().revolve(360, (0, 0, 0), (0, 1, 0)).val()

# radial ribs on the floor (triangles: wall height h at r = R, top edge sloping down to the floor)
tan_f = math.tan(math.radians(v('floor_cone_angle')))
tan_r = math.tan(math.radians(v('rib_top_edge_slope')))
h_rib = v('rib_height_at_wall')
r_end = R - h_rib / (tan_r - tan_f) * 1.0 if tan_r > tan_f else 0.0  # where the top edge meets the floor
r_end = max(r_end, v('flow_cell_inner_diameter'))
zf = lambda r: r * tan_f
z_top = lambda r: zf(R) + h_rib - (R - r) * tan_r
r0 = r_end - 1.0
rib_pts = [(r0, zf(r0) - 3.0), (R + 2.0, zf(R) - 3.0), (R + 2.0, zf(R) + h_rib), (R, zf(R) + h_rib), (r0, z_top(r0))]
rib0 = cq.Workplane("XZ").polyline(rib_pts).close().extrude(v('rib_thickness') / 2.0, both=True).val()
n_rib = int(v('rib_count'))
for i in range(n_rib):
    ang = v('rib_azimuth_offset') + i * 360.0 / n_rib
    body = body.fuse(rib0.rotate(cq.Vector(0, 0, 0), cq.Vector(0, 0, 1), ang))

# drain neck under the center
Rn = v('drain_neck_outer_diameter') / 2.0
z_neck = z_bot - v('neck_length_below_reservoir')
body = body.fuse(cq.Solid.makeCylinder(Rn, z_bot - z_neck + 1.0, cq.Vector(0, 0, z_neck), cq.Vector(0, 0, 1)))

# flow-cell tube: slope set so the outlet sits the stated head below the surface of a 250 mL charge
V_charge = v('salt_charge_per_batch_run') * 1000.0
z_salt = (V_charge * 3.0 / A_res) ** 0 * 0 + (cone_h + (V_charge - V_cone) / A_res if V_charge > V_cone else
                                              (3.0 * V_charge / (math.pi * (1.0 / tan_f) ** 2)) ** (1.0 / 3.0))
z_out = z_salt - v('fluid_head_salt_surface_to_flow_cell_out')
z_p0 = z_neck + v('tube_axis_above_neck_bottom')
L = v('flow_cell_length')
drop = z_p0 - z_out  # = Rn*tan(a) + L*sin(a)
lo, hi = 0.0, math.radians(60)
for _ in range(60):
    a = 0.5 * (lo + hi)
    if Rn * math.tan(a) + L * math.sin(a) > drop:
        hi = a
    else:
        lo = a
alpha = 0.5 * (lo + hi)
dvec = cq.Vector(math.cos(alpha), 0.0, -math.sin(alpha))
P0 = cq.Vector(0.0, 0.0, z_p0)
L_ax = Rn / math.cos(alpha) + L
ro, ri = v('flow_cell_outer_diameter') / 2.0, v('flow_cell_inner_diameter') / 2.0
body = body.fuse(cq.Solid.makeCylinder(ro, L_ax, P0, dvec))
body = body.fuse(cq.Solid.makeSphere(ro, P0, angleDegrees1=-90, angleDegrees2=90))

# bores: drain through the floor and neck, a spherical turn, the tube bore (open at the outlet)
bore = cq.Solid.makeCylinder(ri, 1.0 - z_p0, P0, cq.Vector(0, 0, 1))
bore = bore.fuse(cq.Solid.makeSphere(ri, P0, angleDegrees1=-90, angleDegrees2=90))
bore = bore.fuse(cq.Solid.makeCylinder(ri, L_ax + 1.0, P0, dvec))
body = body.cut(bore)

# two opposing apertures on a horizontal axis (each drilled through one wall only)
Q = P0 + dvec * (Rn / math.cos(alpha) + v('aperture_position_along_tube'))
body = body.cut(cq.Solid.makeCylinder(v('small_aperture_diameter') / 2.0, ro + 2.0, Q, cq.Vector(0, 1, 0)))
body = body.cut(cq.Solid.makeCylinder(v('large_aperture_diameter') / 2.0, ro + 2.0, Q, cq.Vector(0, -1, 0)))
SHAPE = cq.Workplane("XY").add(body.clean())
print(f"cone depth {cone_h:.2f} mm, straight wall {h_wall:.2f} mm, floor under drain {t_bot:.2f} mm, "
      f"250 mL surface z={z_salt:.2f}, outlet z={z_out:.2f}, tube slope {math.degrees(alpha):.2f} deg, rib inner end r={r_end:.1f}")

# shape notes: Thick-walled cylindrical cup (4.5 in ID, about 10 mm wall, about 71 mm tall) holding 600 mL, with a shallow coned floor draining to a central bore (Fig. 3 schematic shows a coned bottom); radial ribs are visible inside (Fig. 4 left, about six, top edges sloping about 45 deg toward the center; purpose not stated). A neck about 25 mm across protrudes below the center. The flow cell is a straight 3/8 in OD x 0.028 in wall tube, 6 in long, leaving the neck and sloping gently down (the outlet sits 2.5 in below the surface of a 250 mL charge) to a compression nut and 90 deg elbow (commercial fittings). Two opposing apertures (1/16 in and 3/16 in) are drilled through the tube wall on a horizontal axis, about two-thirds of the way along the tube (Fig. 4 photo).
# grade hint: B: the reservoir ID and capacity, the flow-cell length, ID and wall, the aperture sizes and the head are stated in the text; the reservoir wall, height and neck are scaled from the Fig. 4 photo (C-level) and the floor cone, ribs and tube slope are estimates
part = Part(
    slug='anl-am-316l-windowless-optical-salt-flow-cell', sources=S, dims=d,
    name='Windowless (open-aperture) gravity flow cell for molten salt: AM 316L reservoir and 6 in flow-cell tube with opposing open apertures',
    catalog_id='anl-am-316l-windowless-optical-salt-flow-cell',
    material='316L',
    process='metal AM (process not stated) plus machining; drilled 3/8 in tube',
    grade='B',
    grade_reason=("The report states the reservoir's 4.5 in ID and 600 mL capacity, the flow cell's 6 in length, 0.319 in ID "
                  "and 0.028 in wall, the 1/16 in and 3/16 in aperture sizes and the 2.5 in head of a 250 mL charge (S1 "
                  "Sec. 2, Fig. 4 caption), which fix the reservoir bore and depth, the whole flow cell and the tube slope. "
                  "The reservoir's wall, height and drain neck are scaled from the Fig. 4 photo against the 4.5 in ID "
                  "(C-level), and the floor cone, ribs and aperture position are estimates."),
    plausible=['shallow 10 deg coned floor draining to a central bore (S1 Fig. 3 schematic shows a coned bottom; the angle is assumed)',
               'six radial ribs on the floor, 3 mm thick and 35 mm tall at the wall, top edges sloping 45 deg (lines seen inside the reservoir in S1 Fig. 4; count, size and purpose assumed)',
               'drain neck 25.4 mm across and 12 mm long, with the tube leaving it through a bored junction (the real cell uses a compression fitting, not modeled)',
               'apertures 100 mm along the tube, on a horizontal axis'],
    pins_down=['4.5 in (114.3 mm) reservoir ID and 600 mL capacity (stated)',
               'flow cell 6 in long, 0.319 in ID and 0.028 in wall (stated), i.e. 3/8 in tubing',
               'opposing 1/16 in and 3/16 in apertures drilled through the tube wall (stated)',
               'outlet 2.5 in below the surface of a 250 mL charge (stated), which sets the gentle tube slope (about 7 deg in the model)'],
    still_guessed=['reservoir wall (10 +-3 mm) and height (71 +-10 mm), scaled from the photo',
                   'which pieces were printed: the report says AM plus traditional machining, not which part; the reservoir is taken to be the printed piece',
                   'floor shape, rib count and size, the drain neck, the tube slope and the aperture position along the tube',
                   'the compression nut and 90 deg elbow at the outlet (commercial fittings, left out)'],
    min_wall=0.711,
    min_hole=1.587,
    section_axis='y',
    section_at=0.0,
    view=(1, -1, 0.8),
    role=("Reservoir and open-aperture flow cell of a molten salt sampling loop: salt drains by gravity past holes in the "
          "tube wall, giving optical instruments a windowless view of the flowing salt for safeguards monitoring of "
          "pyroprocessing facilities and molten salt reactors [S1]"),
    method=("The report gives the reservoir's 4.5 in ID and 600 mL capacity, the flow cell's length, ID and wall, the two "
            "aperture sizes and the 2.5 in head of a 250 mL charge; its Fig. 4 photo shows the thick-walled printed "
            "reservoir with ribs inside and a neck below, and the tube running down to a compression nut and elbow. The "
            "reservoir is a revolved profile: a 10 mm wall (photo), a 10 deg coned floor (assumed) and a straight bore "
            "whose depth is solved so the cup holds 600 mL to the rim; the 71 mm outer height from the photo then sets "
            "the floor thickness. Six triangular ribs sit on the floor. The 3/8 in x 0.028 in tube leaves a 25.4 mm "
            "neck through a bored junction; its slope is solved so the tube end sits 2.5 in below the surface of a "
            "250 mL charge (about 7 deg). The 1/16 in and 3/16 in apertures are drilled on one horizontal axis, each "
            "through one wall. Fittings are left out."),
    section_suggestion=("the flow cell at full size: a 100 mm length of 9.53 mm OD x 0.71 mm wall tube with the 1.6 mm and "
                        "4.8 mm apertures, lying on the T3 plate (9.5 mm tall)"),
    print_note=("The assembly (about 236 x 134 x 103 mm) does not fit FT-1 whole. The useful test is the flow cell itself at "
                "full size: a 100 mm length of the 3/8 in tube (0.71 mm wall, 8.1 mm bore) with the 1.6 mm and 4.8 mm "
                "apertures fits the T3 plate lying down (9.5 mm tall, under the 11 mm limit); the 8.1 mm bore's crown "
                "is a horizontal overhang that LPBF usually bridges at this size with some droop, so check the bore "
                "and the aperture edges. The 0.71 mm wall is above the 0.4 mm flag. For the reservoir, print a "
                "15 mm tall 60 deg sector of the wall with one rib on the D40 plate, or the whole cup at about 0.25x."),
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.05, angtol=0.2)
