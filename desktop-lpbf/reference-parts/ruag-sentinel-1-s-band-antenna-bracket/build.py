"""Sentinel-1 upper S-band antenna support bracket (RUAG Space with Altair and EOS, 2014; LPBF AlSi10Mg on an
EOS M 400 at citim GmbH). Reconstruction for issue 430: a topology-optimized truss drawn as a box base on a bolted
mounting frame, four rails that lean out to a square antenna interface, and cross struts, scaled from the stated
length (about 40 cm) and checked against the stated mass (940 g).
Run with the CadQuery env: python build.py
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "RUAG 3D printed satellite parts: antenna bracket for RUAG's Sentinel satellite (success story, "
           "web page and PDF CS_M_Aerospace_RUAG_en.pdf)", "EOS GmbH", "2018-04 (PDF)",
           "https://www.eos.info/industries/customer-success-stories/space/ruag-aerospace-3d-printed-satellite-components",
           "copyrighted, cited only (photo kept in the private cache)",
           "length (approximately 40 cm), mass (940 g from 1.6 kg), EOS M 400, AlSi10Mg, 60 um layers, about 80 h for "
           "two brackets plus 30 tensile bars, CT and overload tests; page-1 photo of the bracket lying on its side "
           "(proportions of box, arm and tip)"),
    Source("S2", "3D printed antenna support (ESA image page)", "ESA", "2014-11",
           "https://web.archive.org/web/20251107023321/https://www.esa.int/ESA_Multimedia/Images/2014/11/3D-printed_antenna_support",
           "copyrighted, cited only; returns 404 (moved) on 2026-12-13", "0.94 kg vs 1.4 kg (catalog row, earlier fetch)"),
    Source("S4", "3D-printed aluminum antenna support may be space-bound (with the Altair design-evolution figure)",
           "Microwaves & RF", "2014-12-02",
           "https://www.mwrf.com/technologies/components/passive-components/article/21845990/3d-printed-aluminum-antenna-support-may-be-space-bound",
           "copyrighted, cited only (figure kept in the private cache)",
           "the figure (image courtesy of Altair): design space, topology iterations, final CAD and the printed "
           "bracket mounted on a base plate with a dummy antenna: box base on the mounting face, arm leaning about "
           "20-30 deg off the mounting normal, antenna on the arm's tip, antenna about 0.3 x the bracket length across"),
    Source("S5", "3D printing and optimized design are pushing space systems further (Altair announcement)",
           "engineering.com (Altair release)", "2014-10-29", "https://mobile.engineering.com/amp/8805.html",
           "copyrighted, cited only",
           "OptiStruct topology optimization, solidThinking Evolve design, design freeze in four weeks, 'some 40 "
           "centimeters long', aim to fly on a future Sentinel-1"),
]

PX = 0.99  # mm per px in S1's 432 px photo: box-bottom corner to tip 405 px taken as the stated ~400 mm; +-15 %
d = {
    "overall_length": Dim(400.0, "S1, S5 (stated 'approximately 40 cm long'); taken as the box-bottom to tip "
                                 "diagonal", "+-10 %"),
    "mount_x": Dim(round(117 * PX, 1), "S1 photo, mounting face 117 px along the lean direction, scaled", "+-15 %"),
    "mount_y": Dim(90.0, "est.: S4 final CAD shows a near-square box, about 0.8 x as wide as long", "+-25 %"),
    "box_h": Dim(round(111 * PX, 1), "S1 photo, box lattice face 111 px tall above the mounting frame", "+-15 %"),
    "tip_x": Dim(round(180 * PX, 1), "S1 photo, tip center 180 px from the box's X=0 edge (lean direction)", "+-15 %"),
    "tip_z": Dim(round(320 * PX, 1), "S1 photo, tip center 320 px above the mounting face", "+-15 %"),
    "tip_side": Dim(45.0, "S1 photo, square tip frame about 46 x 40 px; S4 antenna about 37 mm across", "+-8 mm"),
    "tip_len": Dim(22.0, "est.: S1 photo, tip frame depth", "+-6 mm"),
    "tip_bore": Dim(30.0, "est.: spigot bore for the antenna foot inside the 45 mm frame", "+-8 mm"),
    "lower_bend_z": Dim(round(150 * PX, 1), "S1 photo, the lower rail runs straight up the X=0 side to about "
                                            "150 px, then bends toward the tip", "+-20 %"),
    "frame_bar": Dim(14.0, "est.: mounting-frame bar width carrying the bolt pads", "+-4 mm"),
    "frame_t": Dim(8.0, "est.: mounting-frame thickness", "+-3 mm"),
    "rail_r0": Dim(7.5, "est.: rail radius at the box, sized with the others to the stated 940 g", "+-2 mm"),
    "rail_r1": Dim(5.3, "est.: rail radius at the tip", "+-2 mm"),
    "post_r": Dim(6.4, "est.: box corner post radius", "+-2 mm"),
    "brace_r": Dim(4.25, "est.: cross-strut radius (S1 photo: struts about half the rail width)", "+-1.5 mm"),
    "bolt_hole": Dim(6.6, "est.: M6 clearance in the mounting frame (6 holes)", "+-1 mm"),
    "tip_bolt": Dim(4.5, "est.: M4 clearance at the antenna interface (4 holes)", "+-1 mm"),
    "mass_check": Dim(940.0, "S1 (stated 940 g; S2 gives 0.94 kg)", "+-1 %", unit="g",
                      note="model volume x 2.67 g/cm3 should land near this"),
}
V = cq.Vector
Lx, Ly, Hb = d["mount_x"].value, d["mount_y"].value, d["box_h"].value
tx, tz = d["tip_x"].value, d["tip_z"].value
tw, tl = d["tip_side"].value, d["tip_len"].value
fb, ft = d["frame_bar"].value, d["frame_t"].value
r0, r1, rp, rb = d["rail_r0"].value, d["rail_r1"].value, d["post_r"].value, d["brace_r"].value


def strut(p0, p1, ra, rb_=None):
    """Round strut p0 -> p1 (mm), radius ra at p0 tapering to rb_ at p1."""
    v = V(*p1) - V(*p0)
    if rb_ is None or abs(rb_ - ra) < 1e-6:
        return cq.Solid.makeCylinder(ra, v.Length, V(*p0), v.normalized())
    return cq.Solid.makeCone(ra, rb_, v.Length, V(*p0), v.normalized())


def ball(p, r):
    return cq.Solid.makeSphere(r, V(*p), angleDegrees1=-90, angleDegrees2=90)


# ---- mounting frame (Z = 0 .. ft) with six M6 holes
frame = (cq.Workplane("XY").center(Lx / 2, 0).rect(Lx, Ly).extrude(ft)
         .cut(cq.Workplane("XY").center(Lx / 2, 0).rect(Lx - 2 * fb, Ly - 2 * fb).extrude(ft)))
holes = [(fb / 2, -Ly / 2 + fb / 2), (fb / 2, Ly / 2 - fb / 2), (Lx - fb / 2, -Ly / 2 + fb / 2),
         (Lx - fb / 2, Ly / 2 - fb / 2), (Lx / 2, -Ly / 2 + fb / 2), (Lx / 2, Ly / 2 - fb / 2)]
frame = frame.cut(cq.Workplane("XY").pushPoints(holes).circle(d["bolt_hole"].value / 2).extrude(ft))

# ---- tip block: square frame with a bore, axis along the arm (box-top center -> tip center)
lean = math.atan2(tx - Lx / 2, tz - Hb)
tip = (cq.Workplane("XY").rect(tw, tw).extrude(tl).faces(">Z").workplane().hole(d["tip_bore"].value)
       .faces(">Z").workplane().rect(tw - 9, tw - 9, forConstruction=True).vertices().hole(d["tip_bolt"].value))
ux, uz = math.sin(lean), math.cos(lean)  # arm axis
nx, nz = math.cos(lean), -math.sin(lean)  # in-plane normal to the arm axis
bx, bz = tx - ux * tl / 2, tz - uz * tl / 2  # tip block base center
tip = tip.rotate((0, 0, 0), (0, 1, 0), math.degrees(lean)).translate((bx, 0, bz))
c_in = tw / 2 - 6.0


def tip_corner(sx, sy):
    return (bx + sx * c_in * nx, sy * c_in, bz + sx * c_in * nz)


# ---- nodes
y2 = Ly / 2 - fb / 2
A = [(fb / 2, -y2, ft), (fb / 2, y2, ft)]  # X=0 side, on the frame
B = [(Lx - fb / 2, -y2, ft), (Lx - fb / 2, y2, ft)]  # far side, on the frame
At = [(fb / 2 - 2, -y2 * 0.9, Hb), (fb / 2 - 2, y2 * 0.9, Hb)]  # box top, X=0 side (on the lower rails)
Bt = [(Lx - fb / 2, -y2 * 0.8, Hb), (Lx - fb / 2, y2 * 0.8, Hb)]  # box top, far side
Ab = [(-4.0, -y2 * 0.75, d["lower_bend_z"].value), (-4.0, y2 * 0.75, d["lower_bend_z"].value)]  # lower-rail bend
T = {(-1, -1): tip_corner(-1, -1), (-1, 1): tip_corner(-1, 1), (1, -1): tip_corner(1, -1), (1, 1): tip_corner(1, 1)}
Tm = [((At[i][0] + T[(-1, s)][0]) / 2 + 20, s * y2 * 0.55, (Ab[i][2] + T[(-1, s)][2]) / 2) for i, s in enumerate((-1, 1))]

parts = [frame.val(), tip.val()]
for i, s in enumerate((-1, 1)):
    # lower rail: up the X=0 side, bend, on to the tip (the long sweeping beam in S1's photo)
    parts += [strut(A[i], Ab[i], r0), ball(Ab[i], r0), strut(Ab[i], Tm[i], r0, 0.5 * (r0 + r1)),
              ball(Tm[i], 0.5 * (r0 + r1)), strut(Tm[i], T[(-1, s)], 0.5 * (r0 + r1), r1)]
    # far-side post and upper rail from the box top to the tip
    parts += [strut(B[i], Bt[i], rp), ball(Bt[i], r0), strut(Bt[i], T[(1, s)], r0, r1)]
    # box top frame and side-face cross struts
    parts += [strut(At[i], Bt[i], rp), strut(A[i], Bt[i], rb), strut(B[i], At[i], rb), ball(At[i], rp)]
    # arm side-face braces (zig-zag between the lower and upper rails)
    m1 = tuple(Bt[i][k] + 0.45 * (T[(1, s)][k] - Bt[i][k]) for k in range(3))
    parts += [strut(At[i], m1, rb), strut(m1, Tm[i], rb), ball(m1, r0 * 0.9)]
# far-side face X brace, top cross members, arm cross struts
parts += [strut(B[0], Bt[1], rb), strut(B[1], Bt[0], rb), strut(Bt[0], Bt[1], rb), strut(At[0], At[1], rb),
          strut(Ab[0], Ab[1], rb), strut(Tm[0], Tm[1], rb)]

body = parts[0].fuse(*parts[1:]).clean()
sols = body.Solids()
body = max(sols, key=lambda s_: s_.Volume()) if len(sols) > 1 else sols[0]

part = Part(
    slug="ruag-sentinel-1-s-band-antenna-bracket",
    name="Sentinel-1 upper S-band antenna support bracket (RUAG Space / Altair / EOS, LPBF AlSi10Mg, 2014)",
    catalog_id="ruag-sentinel-1-s-band-antenna-bracket",
    material="AlSi10Mg",
    process="LPBF (EOS M 400, 60 um layers)",
    grade="C",
    grade_reason="topology (box base on a bolted frame, rails leaning out to a square antenna interface) and "
                 "proportions read off the maker's photo (S1) and Altair's design figure (S4), scaled from the "
                 "stated ~40 cm length (+-15 %); strut sizes are estimates set so the volume matches the stated "
                 "940 g; no drawing or CAD is public.",
    sources=S,
    dims=d,
    plausible=["the exact strut pattern: the real part is a freeform topology-optimized lattice with a few dozen "
               "members of varying section; this model keeps the load paths (4 rails, box frame, side braces)",
               "six M6 holes in the mounting frame and four M4 holes in the tip (counts and sizes are not public)",
               "the 30 mm antenna bore in the tip block",
               "round struts of constant or linearly tapering radius (real members are blended, oval and variable)"],
    pins_down=["envelope: about 40 cm long (S1, S5); mass 940 g in AlSi10Mg (S1), which this model matches to "
               "within a few percent", "topology: box base on the mounting face, arm leaning about 30 deg off the "
               "mounting normal, antenna carried on the arm's end face (S1 photo, S4 figure)",
               "a long lower rail that runs up the box's near side and sweeps to the tip (S1 photo)"],
    still_guessed=["the mounting-face width across the lean (90 mm) and every member section",
                   "bolt pattern and fastener sizes at both interfaces", "the tip's interface details"],
    min_wall=7.5, min_hole=d["tip_bolt"].value,
    section_axis="y", section_at=0.0, view=(1.0, -1.4, 0.7),
    role="Support structure for the upper S-band (TT&C) antenna of ESA's Sentinel-1 radar satellites, redesigned "
         "by RUAG Space Switzerland with Altair (OptiStruct topology optimization, four weeks to design freeze) and "
         "printed in AlSi10Mg on an EOS M 400 by citim GmbH. It bolts to the spacecraft structure through a box-"
         "shaped base and holds the antenna on the end of a leaning arm. The printed part replaced a 1.6 kg "
         "machined and riveted support (940 g, over 40 % lighter, stiffness requirement exceeded by over 30 %) and "
         "was certified for flight after CT, mechanical tests and overload-to-failure tests (S1).",
    method="""
1. S1's photo shows the bracket lying on its side with the mounting face (the box bottom) edge-on at the left and
   the arm running to the tip at the right; S4's figure shows it upright on a base plate with a dummy antenna, which
   fixes which face mounts and that the antenna continues the arm's axis.
2. Scale: in S1's photo the box-bottom corner to the tip spans 405 px; taking that as the stated ~400 mm gives
   0.99 mm/px (+-15 %, the photo is a mild perspective view).
3. Read off S1 at that scale: mounting face 117 px along the lean (116 mm), box 111 px tall (110 mm), tip center
   180 px out and 320 px up (178 mm, 317 mm), lower rail straight to about 150 px before it bends toward the tip.
   The width across the lean (90 mm) is an estimate from S4's final CAD (box about 0.8 as wide as long).
4. Members: four rails (two lower rails that run up the near side and sweep to the tip, two upper rails from the
   far top corners), a box-top frame, X braces on the side and far faces, zig-zag braces in the arm.
5. Member radii were set so the model's volume times 2.67 g/cm3 matches the stated 940 g (part.yaml gives the
   model mass).
""",
    section_suggestion="the tip block with 25 mm rail stubs (about 50 x 45 x 11 mm slice) on the T3 plate, or one "
                       "mounting-frame corner with its bolt pad and strut roots (40 x 40 x 11 mm)",
    print_note="""
At about 0.2 x 0.1 x 0.35 m the bracket is far larger than FT-1's beds; the whole part fits only at about 0.03x, which
turns 8 mm struts into 0.25 mm wires. Print a full-size slice instead: an 11 mm slab through the tip block (square
frame, bore and rail roots) or a mounting-frame corner with its bolt pad and two strut roots on the T3 plate. Both
are AlSi10Mg in the real part, so FT-1's alloy matches; the struts' 45-60 deg overhangs build without supports.
""",
)

if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(body), HERE, tol=0.1, angtol=0.3)
