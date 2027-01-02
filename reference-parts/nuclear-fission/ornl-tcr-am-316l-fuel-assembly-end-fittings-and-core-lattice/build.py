"""Fuel assembly bottom and top caps and core lattice/support structure (printed 316L steel structures that hold the SiC/TRISO fuel elements) (Oak Ridge National Laboratory (Transformational Challenge Reactor program)). Issue 576 (nuclear fission reference parts). Run: python build.py (CadQuery env)."""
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
    Source('S4', 'Scientists building 3D-printed nuclear reactor core use HFIR to test novel materials', 'Oak Ridge National Laboratory (news release)', '2020-08-25',
           'https://www.ornl.gov/news/scientists-building-3d-printed-nuclear-reactor-core-use-hfir-test-novel-materials',
           'US-gov public domain', 'printed 316L for the lattice structure that holds the fuel in place, and for bristles and springs; HFIR irradiation at 300-600 C'),
    Source('S5', 'Mechanical Properties of Additively Manufactured 316L Stainless Steel Before and After Neutron Irradiation: FY21 (ORNL/TM-2021/2121)', 'Oak Ridge National Laboratory', '2021-08',
           'https://www.osti.gov/biblio/1828253',
           'US-gov public domain', 'LPBF 316L miniature tensile specimens irradiated in HFIR to 0.2, 2, 8 and 10 dpa at 300 and 600 C; 0.2 and 2 dpa results'),
    Source('S6', 'Conceptual design of the Transformational Challenge Reactor (Nuclear Science and Engineering, accepted manuscript)', 'Oak Ridge National Laboratory and Argonne National Laboratory', '2022-01-11',
           'https://www.osti.gov/biblio/1999105',
           'US-gov public domain', 'Table 1 reactor characteristics (3 MWt, He at 5 MPa, 350/550 C); fuel element 10.2 cm tall, 3.375 cm ID, 7.9 cm tip to tip; 8 elements per assembly, 130 cm assembly, 54 assemblies; ~75 cm OD x ~80 cm active core; Fig. 12 fuel assembly with top and bottom AM components; Fig. 16 top support plate'),
    Source('S7', 'Transformational Challenge Reactor Design Characteristics (conference paper)', 'Oak Ridge National Laboratory, Argonne National Laboratory, Idaho National Laboratory', '2022-05',
           'https://www.osti.gov/biblio/1871118',
           'US-gov public domain', 'Fig. 1 cog-shaped fuel element; Fig. 2 fuel assembly with AM bottom and top caps and a photo of a shortened fuel assembly; Type 316 SS chosen for YHx compatibility'),
]
d = {
    'fuel_element_tip_to_tip': Dim(79, 'S6 (stated for the fuel element; cap assumed same envelope, est.)', '+-5', unit='mm', note='fuel element tip-to-tip (cap envelope)'),
    'central_moderator_tube_bore_served': Dim(33.75, 'S6 (stated)', '+-0.5', unit='mm', note='central moderator tube bore served (fuel element ID)'),
    'fuel_element_height': Dim(102, 'S6 (stated)', '+-1', unit='mm', note='fuel element height'),
    'assembly_length': Dim(1300, 'S6 (stated)', '+-10', unit='mm', note='assembly length'),
}
d.update({
    'scallop_r': Dim(14, 'est.: S7 Fig. 1 (fuel element photo and model), six concave scallops between the lobes, about 1/3 of the tip-to-tip width across', '+-4', note='scallop radius of the cog outline'),
    'scallop_center_r': Dim(41, 'est.: S7 Fig. 1, scallops about 12 mm deep', '+-4', note='radius of the scallop centers'),
    'taper_h': Dim(42, 'est.: S7 Fig. 2 and S6 Fig. 12, the bottom taper is a little over half as tall as the assembly is wide', '+-12', note='bottom taper height (tip to seat)'),
    'taper_tip_od': Dim(30, 'est.: S7 Fig. 2, the taper closes to a ring about 0.4x the assembly width', '+-8', note='taper tip ring OD'),
    'taper_wall': Dim(3.0, 'est.: printed 316L shell', '+-1', note='taper shell wall'),
    'window_w': Dim(16, 'est.: S7 Fig. 2, six open windows between the fingers of the taper', '+-5', note='taper window width'),
    'seat_t': Dim(6.0, 'est.: seat plate under the first fuel element', '+-2', note='seat plate thickness'),
    'hub_od': Dim(45, 'est.: socket around the moderator tube (the tube fits the 33.75 mm element bore, S6)', '+-6', note='hub OD'),
    'socket_depth': Dim(20, 'est.: moderator tube socket depth', '+-8', note='moderator tube socket depth'),
    'channel_hole_d': Dim(7, 'est.: openings under the internal coolant channels in the lobes (S7 Fig. 1)', '+-3', note='seat plate coolant opening'),
    'channel_hole_r': Dim(30, 'est.: internal channels sit in the lobes, S7 Fig. 1', '+-4', note='radius of the seat plate coolant openings'),
    'kin_pin_d': Dim(4, 'est.: S6 states a kinematic (exact-constraint) interface between stacked elements; three bumps drawn', '+-2', note='kinematic bump diameter'),
    'retainer_od': Dim(33.5, 'est.: S7 Fig. 2 photo, the retainer ring sits in the top of the 33.75 mm element bore (S6)', '+-1', note='top retainer ring OD'),
    'retainer_id': Dim(24, 'est.: S7 Fig. 2 photo', '+-4', note='top retainer ring ID'),
    'retainer_h': Dim(12, 'est.: S7 Fig. 2 photo', '+-5', note='top retainer ring height'),
    'retainer_flange_od': Dim(40, 'est.: S7 Fig. 2 photo, a lip resting on the top element', '+-4', note='top retainer lip OD'),
    'pintle_w': Dim(18, 'est.: S7 Fig. 2 photo, fuel-handling pintle (a bent strap) on the retainer', '+-5', note='pintle strap width'),
    'pintle_h': Dim(28, 'est.: S7 Fig. 2 photo', '+-8', note='pintle height above the retainer'),
    'pintle_t': Dim(3.0, 'est.', '+-1', note='pintle strap thickness'),
    'plate_t': Dim(2.0, 'est.: stand-in build plate that joins the two printed pieces into one solid (not part of the design)', '', note='stand-in plate thickness'),

    'shell_overlap': Dim(2.0, 'est.: the taper shell meets the seat plate just outside the scallop roots', '+-1', note='taper top radius beyond the scallop roots'),
    'window_bottom': Dim(6, 'est.: S7 Fig. 2, solid ring at the tip below the windows', '+-3', note='window start above the tip'),
    'window_top_margin': Dim(8, 'est.: solid band under the seat plate above the windows', '+-3', note='solid band below the seat'),
    'tip_bore_wall': Dim(3, 'est.: wall left inside the tip ring around the central drain', '+-1', note='tip ring inner wall'),
    'kin_pin_r': Dim(35, 'est.: kinematic bumps near the lobe tips', '+-3', note='kinematic bump radius'),
    'kin_pin_h': Dim(2.5, 'est.', '+-1', note='kinematic bump height'),
    'retainer_lip_t': Dim(3, 'est.: S7 Fig. 2 photo', '+-1', note='retainer lip thickness'),
    'spoke_w': Dim(5, 'est.: S7 Fig. 2 photo, cross of spokes inside the retainer ring', '+-2', note='retainer spoke width'),
    'spoke_h': Dim(6, 'est.', '+-2', note='retainer spoke height'),
    'pintle_gap': Dim(12, 'est.: S7 Fig. 2 photo, opening of the bent strap', '+-4', note='pintle inner opening'),
    'piece_gap': Dim(12, 'est.: spacing of the two pieces on the stand-in plate (layout only)', '', note='gap between the pieces'),
    'plate_margin': Dim(4, 'est.: stand-in plate margin (layout only)', '', note='stand-in plate margin'),
})
v = lambda k: float(d[k].value)

# ---- geometry ----
Rt = v('fuel_element_tip_to_tip') / 2.0
bore = v('central_moderator_tube_bore_served')


def cog(z0, h):
    """Cog outline (six lobes, six concave scallops), extruded from z0 by h."""
    c = cq.Workplane("XY").workplane(offset=z0).circle(Rt).extrude(h)
    pts = [(v('scallop_center_r') * math.cos(math.radians(30 + 60 * k)), v('scallop_center_r') * math.sin(math.radians(30 + 60 * k)))
           for k in range(6)]
    return c.cut(cq.Workplane("XY").workplane(offset=z0 - 1).pushPoints(pts).circle(v('scallop_r')).extrude(h + 2))


# bottom taper cap, axis z, tip at z = 0
H = v('taper_h')
rb, rtop, w = v('taper_tip_od') / 2, v('scallop_center_r') - v('scallop_r') + v('shell_overlap'), v('taper_wall')
shell = (cq.Workplane("XZ").polyline([(rb - w, 0), (rb, 0), (rtop, H + 0.5), (rtop - w, H + 0.5)]).close()
         .revolve(360, (0, 0, 0), (0, 1, 0)))
# six windows between the fingers (under the scallops)
win = None
for k in range(6):
    b = (cq.Workplane("XY").box(2 * rtop, v('window_w'), H - v('window_bottom') - v('window_top_margin'), centered=(False, True, False)).translate((rb - w - 4, 0, v('window_bottom')))
         .rotate((0, 0, 0), (0, 0, 1), 30 + 60 * k))
    win = b if win is None else win.union(b)
shell = shell.cut(win)
# fingers continue the lobes down onto the cone: cog prism trimmed by the cone
cone_env = (cq.Workplane("XZ").polyline([(0, 0), (rb, 0), (Rt, H), (0, H)]).close().revolve(360, (0, 0, 0), (0, 1, 0)))
fingers = cog(0, H).intersect(cone_env).cut(cq.Workplane("XY").circle(rtop - 0.5).extrude(H + 1))
cap = shell.union(fingers)
# seat plate (cog outline) and hub with the moderator-tube socket
cap = cap.union(cog(H, v('seat_t')))
cap = cap.union(cq.Workplane("XY").workplane(offset=H - v('socket_depth')).circle(v('hub_od') / 2).extrude(v('socket_depth') + v('seat_t')))
cap = cap.cut(cq.Workplane("XY").workplane(offset=H + v('seat_t') - v('socket_depth')).circle(bore / 2).extrude(v('socket_depth') + 1))
cap = cap.cut(cq.Workplane("XY").workplane(offset=-1).circle(rb - w - v('tip_bore_wall')).extrude(H))
holes = [(v('channel_hole_r') * math.cos(math.radians(60 * k)), v('channel_hole_r') * math.sin(math.radians(60 * k))) for k in range(6)]
cap = cap.cut(cq.Workplane("XY").workplane(offset=H - 1).pushPoints(holes).circle(v('channel_hole_d') / 2).extrude(v('seat_t') + 2))
kin = [(v('kin_pin_r') * math.cos(math.radians(60 * k)), v('kin_pin_r') * math.sin(math.radians(60 * k))) for k in (0, 2, 4)]
cap = cap.union(cq.Workplane("XY").workplane(offset=H + v('seat_t') - 0.01).pushPoints(kin).circle(v('kin_pin_d') / 2).extrude(v('kin_pin_h')))

# top retainer with the fuel-handling pintle, standing beside it
xr = Rt + v('retainer_flange_od') / 2 + v('piece_gap')
ret = (cq.Workplane("XY").circle(v('retainer_od') / 2).circle(v('retainer_id') / 2).extrude(v('retainer_h'))
       .union(cq.Workplane("XY").workplane(offset=v('retainer_h')).circle(v('retainer_flange_od') / 2).circle(v('retainer_id') / 2).extrude(v('retainer_lip_t'))))
spokes = (cq.Workplane("XY").workplane(offset=v('retainer_h') + v('retainer_lip_t') - v('spoke_h')).rect(v('retainer_id') + 1, v('spoke_w')).extrude(v('spoke_h'))
          .union(cq.Workplane("XY").workplane(offset=v('retainer_h') + v('retainer_lip_t') - v('spoke_h')).rect(v('spoke_w'), v('retainer_id') + 1).extrude(v('spoke_h'))))
ret = ret.union(spokes)
ph, pw, pt = v('pintle_h'), v('pintle_w'), v('pintle_t')
g2 = v('pintle_gap') / 2
pintle = (cq.Workplane("XZ").polyline([(-g2 - pt, 0), (-g2, 0), (-g2, ph - pt), (g2, ph - pt), (g2, 0), (g2 + pt, 0), (g2 + pt, ph), (-g2 - pt, ph)])
          .close().extrude(pw / 2, both=True).translate((0, 0, v('retainer_h') + v('retainer_lip_t') - 0.01)))
ret = ret.union(pintle).translate((xr, 0, 0))

pl_x0, pl_x1 = -Rt - v('plate_margin'), xr + v('retainer_flange_od') / 2 + v('plate_margin')
plate = cq.Workplane("XY").workplane(offset=-v('plate_t')).center((pl_x0 + pl_x1) / 2, 0).rect(pl_x1 - pl_x0, 2 * Rt + 2 * v('plate_margin')).extrude(v('plate_t') + 0.01)
SHAPE = cq.Workplane("XY").add(plate.union(cap).union(ret).val())

part = Part(
    slug='ornl-tcr-am-316l-fuel-assembly-end-fittings-and-core-lattice', sources=S, dims=d,
    name='TCR fuel assembly end fittings: printed bottom taper cap and top retainer with handling pintle (316L)',
    catalog_id='ornl-tcr-am-316l-fuel-assembly-end-fittings-and-core-lattice',
    material='316L',
    process='LPBF',
    grade='D',
    grade_reason='The fuel element the caps serve is dimensioned in the text (79 mm tip to tip, 33.75 mm bore, 102 mm tall; S6), so the seat outline and the socket follow stated numbers, but the caps themselves are shown only in small renderings and one photo (S6 Fig. 12, S7 Fig. 2) with no dimension of their own; taper height, windows, hub and pintle are plausible shapes.',
    plausible=['six-window conical taper with a 3 mm shell and fingers that continue the lobes',
               'six 7 mm coolant openings under the lobes and three kinematic bumps on the seat',
               'moderator-tube socket 20 mm deep in a 45 mm hub',
               'top retainer ring with a cross of spokes and a bent-strap pintle',
               'the 2 mm plate joining the two pieces is a stand-in build plate, not part of the design'],
    pins_down=['cog-shaped seat matching the fuel element: 79 mm tip to tip, 33.75 mm bore (S6, stated)',
               'fuel elements stack onto the bottom caps; the bottom taper seats in the tapered bottom reflector (S6, S7 Fig. 2)',
               'top retainer with a fuel-handling pintle at the top of the assembly (S7 sec. 2.1, Fig. 2 photo)',
               'printed 316L for the structures that hold the fuel (S4); Type 316 chosen for YHx compatibility (S7)'],
    still_guessed=['every cap dimension not tied to the fuel element', 'how the caps fasten to the moderator tube',
                   'the conical top pin and the top support plate (S6 Fig. 16) are not modeled; the "core lattice" of S4 has no public geometry and is not modeled'],
    min_wall=3.0,
    min_hole=7.0,
    section_axis='y',
    section_at=0.0,
    view=(1, -1, 0.8),
    role='Printed steel end pieces of a TCR fuel assembly: the bottom cap on which the cog-shaped SiC fuel elements stack and whose taper seats the assembly in the bottom reflector, and the top retainer with the fuel-handling pintle [S6][S7]',
    method='Seat outline is the stated fuel element envelope (S6): a 79 mm cog with six lobes and six concave scallops, sized from the S7 Fig. 1 photo. The bottom taper is a revolved cone shell with six windows plus lobe fingers clipped to the cone, under a cog seat plate with a moderator-tube socket (S6 Fig. 12, S7 Fig. 2). The top retainer and pintle are drawn from the S7 Fig. 2 photo. The two pieces stand side by side on a 2 mm stand-in plate so the model is one solid.',
    section_suggestion='the bottom taper cap alone at about 0.3x on D40 (79 mm across, 50 mm tall), or a full-size 35 mm core of its seat plate and hub, 15 mm tall, on D40',
    print_note='Neither piece fits FT-1 whole at full size. Print the top retainer and pintle at about 0.35x on D40 (40 mm lip, 43 mm tall), or the bottom taper at about 0.3x; the windows and fingers of the taper are self-supporting when printed tip down, as drawn.',
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.05, angtol=0.2)
