"""Instrument valve body with complex internal flow passages (CGN's first metal 3D-printed valve body), SLM trial piece (China General Nuclear Power Group (CGN)). Issue 576 (nuclear fission reference parts). Run: python build.py (CadQuery env)."""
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
    Source('S1', "3D打印进入核电领域，中广核首个金属3D打印阀体诞生 (3D printing enters the nuclear power field: CGN's first metal 3D-printed valve body)", 'China General Nuclear Power Group (CGN), group news', '2016-09-19',
           'https://www.cgnpc.com.cn/cgn/c100944/2017-10/19/content_3b11bfc4da8f48d1a1ee6d07bbc90292.shtml',
           'copyrighted, cited only', 'SLM instrument valve body with complex flow passages; 140 x 76 x 56 mm; Z2CND17-12 (316L); chemistry and basic mechanical properties meet RCC-M; replaces forging plus machining'),
]
d = {
    'body_length': Dim(140, 'S1 (stated)', '+-1', unit='mm', note='body length along the flow axis'),
    'body_width': Dim(76, 'S1 (stated)', '+-1', unit='mm', note='body width'),
    'body_height': Dim(56, 'S1 (stated)', '+-1', unit='mm', note='body height'),
    'port_bore': Dim(10, 'est.: instrument valve for about 1/2 in tubing', '+-4', unit='mm', note='inlet/outlet passage bore'),
    'bonnet_bore': Dim(24, 'est.: typical small globe/needle instrument valve', '+-8', unit='mm', note='bonnet (stem) bore'),
}
d.update({
    'edge_r': Dim(5.0, 'est.: rounded edges of a block body (no photo; a forged-style contoured body is equally possible)', '+-5', note='edge radius of the block'),
    'port_z': Dim(20.0, 'est.: ports low on the end faces so the inlet can turn up into the seat from below (globe pattern)', '+-8', note='port centerline height above the bottom face'),
    'socket_d': Dim(21.8, 'est.: ASME B16.11 socket-weld end for 1/2 in NPS pipe (21.3 mm OD); the ends are not described in S1', '+-4', note='socket (counterbore) diameter at each port'),
    'socket_depth': Dim(10.0, 'est.: B16.11 minimum socket depth for 1/2 in NPS is 10 mm', '+-3', note='socket depth'),
    'elbow_r': Dim(10.0, 'est.: inlet passage turns up into the seat on a 1 x bore radius (the curved, not drilled, passage SLM allows)', '+-4', note='inlet elbow centerline radius'),
    'seat_d': Dim(8.0, 'est.: seat orifice a little under the 10 mm bore', '+-3', note='seat orifice diameter'),
    'seat_z0': Dim(31.0, 'est.: seat land from z 31 to 37 mm, above the inlet elbow', '+-5', note='seat orifice bottom height'),
    'seat_len': Dim(6.0, 'est.', '+-3', note='seat land length'),
    'outlet_z': Dim(44.0, 'est.: outlet leaves the bonnet chamber above the seat, then falls to the port height in an S-bend', '+-5', note='outlet passage height where it leaves the bonnet chamber'),
    'outlet_bend_r': Dim(12.0, 'est.: two 12 mm bends drop the outlet 24 mm from the chamber to the port', '+-4', note='outlet S-bend centerline radius'),
    'bonnet_bolt_sq': Dim(46.0, 'est.: four bonnet studs on a 46 mm square around the bonnet bore', '+-8', note='bonnet stud square'),
    'bonnet_tap_d': Dim(6.8, 'est.: M8 tap drill for the bonnet studs', '+-1.5', note='bonnet stud tap drill'),
    'bonnet_tap_depth': Dim(14.0, 'est.: 1.75 x M8', '+-4', note='bonnet stud hole depth'),
    'mount_tap_x': Dim(40.0, 'est.: two panel-mounting holes under the body at +-40 mm', '+-15', note='mounting hole offset from center'),
    'mount_tap_depth': Dim(10.0, 'est.: leaves 5 mm under the 10 mm passages', '+-3', note='mounting hole depth'),
})
v = lambda k: float(d[k].value)
refpart.DENSITY.setdefault('316L (RCC-M Z2CND17-12)', 7.95)

# ---- geometry: x along the flow (inlet at -x), y across, z up; bottom face at z = 0, bonnet on top ----
L, W, H = v('body_length'), v('body_width'), v('body_height')
rb = v('port_bore') / 2
zp = v('port_z')
body = cq.Workplane("XY").box(L, W, H, centered=(True, True, False)).edges().fillet(v('edge_r'))

# inlet: straight in at port height, one elbow turning up into the seat from below
er = v('elbow_r')
z_seat0 = v('seat_z0')
inlet_path = (cq.Workplane("XZ").moveTo(-L / 2 - 5, zp).lineTo(-er, zp)
              .tangentArcPoint((er, er), relative=True).lineTo(0, z_seat0 + 1.0))
inlet = cq.Workplane("YZ", origin=(-L / 2 - 5, 0, zp)).circle(rb).sweep(inlet_path, transition="round")
# seat orifice and bonnet chamber
z_seat1 = z_seat0 + v('seat_len')
seat = cq.Workplane("XY").workplane(offset=z_seat0 - 0.5).circle(v('seat_d') / 2).extrude(v('seat_len') + 1.0)
bonnet = cq.Workplane("XY").workplane(offset=z_seat1).circle(v('bonnet_bore') / 2).extrude(H - z_seat1 + 1)
# outlet: leaves the chamber at outlet_z heading +x, S-bend down to the port height, straight out
zo, ro = v('outlet_z'), v('outlet_bend_r')
assert abs((zo - zp) - 2 * ro) < 1e-6, "S-bend must drop exactly two radii"
x0 = v('bonnet_bore') / 2 - 4.0   # start inside the chamber so the passage opens into it
x1 = x0 + 12.0
outlet_path = (cq.Workplane("XZ").moveTo(x0, zo).lineTo(x1, zo)
               .tangentArcPoint((ro, -ro), relative=True)
               .tangentArcPoint((ro, -ro), relative=True)
               .lineTo(L / 2 + 5, zp))
outlet = cq.Workplane("YZ", origin=(x0, 0, zo)).circle(rb).sweep(outlet_path, transition="round")
# socket-weld counterbores at both ports
sk = v('socket_depth')
sockets = (cq.Workplane("YZ", origin=(-L / 2 - 1, 0, zp)).circle(v('socket_d') / 2).extrude(sk + 1)
           .union(cq.Workplane("YZ", origin=(L / 2 - sk, 0, zp)).circle(v('socket_d') / 2).extrude(sk + 1)))
# bonnet stud holes (four) and two mounting holes underneath
a = v('bonnet_bolt_sq') / 2
studs = (cq.Workplane("XY").workplane(offset=H - v('bonnet_tap_depth'))
         .pushPoints([(a, a), (-a, a), (a, -a), (-a, -a)]).circle(v('bonnet_tap_d') / 2).extrude(v('bonnet_tap_depth') + 1))
mx = v('mount_tap_x')
mounts = (cq.Workplane("XY").workplane(offset=-1).pushPoints([(mx, 0), (-mx, 0)])
          .circle(v('bonnet_tap_d') / 2).extrude(v('mount_tap_depth') + 1))
for c in (inlet, seat, bonnet, outlet, sockets, studs, mounts):
    body = body.cut(c)
SHAPE = cq.Workplane("XY").add(body.val())

part = Part(
    slug='cgn-slm-316l-instrument-valve-body-prototype', sources=S, dims=d,
    name="Instrument valve body with complex internal flow passages (CGN's first metal 3D-printed valve body), SLM trial piece",
    catalog_id='cgn-slm-316l-instrument-valve-body-prototype',
    material='316L (RCC-M Z2CND17-12)',
    process='LPBF (selective laser melting, SLM)',
    grade='D',
    grade_reason='S1 states the outer size (140 x 76 x 56 mm), which is B-quality evidence for the envelope only. No photo or drawing of the body was found, so the outer form, ports, bonnet bore and the curved internal passages are a plausible globe-pattern instrument valve drawn inside that envelope.',
    plausible=['block body with 5 mm rounded edges (a contoured forged-style body is equally possible)',
               'globe pattern: inlet at the -x end turning up through a 10 mm elbow into an 8 mm seat; outlet leaving the 24 mm bonnet chamber and falling to the +x port in an S-bend',
               '1/2 in socket-weld ends, four M8 bonnet stud holes and two mounting holes underneath'],
    pins_down=['outer size 140 x 76 x 56 mm (S1, stated)', 'one-piece SLM body with complex (non-drilled) internal flow passages (S1)',
               'material Z2CND17-12, the RCC-M 316L grade (S1)'],
    still_guessed=['everything inside the envelope: port positions and end type, bonnet arrangement, seat and passage routing',
                   'whether the 140 mm is port-to-port or includes bosses'],
    min_wall=5.0,
    min_hole=6.8,
    section_axis='y',
    section_at=0.0,
    view=(1, -1, 0.8),
    role='Pressure-retaining body of a nuclear power plant instrument valve with complex internal flow passages; CGN calls it a typical nuclear pressure-bearing part [S1]',
    method='S1 gives only the envelope (140 x 76 x 56 mm), the material and that the body and its complex passages were built in one piece by SLM, replacing a forging plus machining. The model is a rounded block of that size holding a plausible globe-pattern instrument valve: socket-weld ports on the two 76 x 56 mm end faces, an inlet passage swept along a straight run and a tangent elbow up into the seat, a 24 mm bonnet chamber from the top face, and an outlet swept along a two-bend S-curve back down to the port height. The swept passages are the kind of curved routing a drilled forging cannot have, which is the point S1 makes.',
    section_suggestion='a full-size 25 x 25 x 15 mm block around the seat (inlet elbow turning up into the 8 mm seat) on the D40 plate',
    print_note='At 140 x 76 x 56 mm the body does not fit FT-1; whole, it prints at about 0.2x (D40), where the 10 mm passages become 2 mm and still clear of powder. A better test is a full-size block around the seat: the 10 mm elbow turning up into the 8 mm seat is the feature that replaces drilling. Build the passages with their axis near vertical, or accept that the horizontal 10 mm bores need a teardrop top or supports.',
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.05, angtol=0.2)
