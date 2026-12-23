"""United Technologies (RTX) duplex fuel injector whose internal passages are cast around an additively manufactured
sacrificial core, US 9,975,169 B2 (priority 2013-10-04, granted 2018-05-22). The model is the fuel component body
142 with its internal geometry 136 (the core is its negative). Reconstruction for issue 430, drawn from the patent's
FIG. 3-5 (US patent drawings, public domain). Run through the build wrapper only.
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

IN = 25.4
S = [
    Source("S1", "US 9,975,169 B2, Additive manufactured fuel nozzle core for a gas turbine engine (J. Xu)",
           "United Technologies Corp. (now RTX), USPTO", "2018-05-22",
           "https://patents.google.com/patent/US9975169B2/en", "US patent (public domain drawings)",
           "FIG. 3 (outside of the duplex injector: inlets 100 and 102, flange 106, support 104, tip 108), FIG. 4 "
           "(section: tube 124, walls 126 and 130, helical member 128, volumes 132 and 134), FIG. 5 (section 5-5), "
           "FIG. 6-7 (sacrificial cores); text: refractory-metal (Mo, Nb, Ta, W) DMLS core, layers 0.0127-0.0254 mm, "
           "powder 10-74 um, casting then leaching"),
]
# Scale (FIG. 3, sheet 3 at full resolution, 1662 x 2346 px): the liquid inlet 100 is a tube end, 162 px across at
# its neck; read as a 1/2 in tube (12.7 mm) that is 0.0784 mm/px. Every outside size below is px x 0.0784.
PX = 0.5 * IN / 162
d = {
    "inlet_neck_ref": Dim(0.5 * IN, "assumed: inlet 100's neck in S1 FIG. 3 read as a 1/2 in tube end (162 px)",
                          "3/8 in would scale everything by 0.75"),
    "body_height": Dim(round(1618 * PX, 1), "S1 FIG. 3, 1618 px from the top of inlet 100 to the bottom of the "
                       "support", "+-30 % (scale assumption)"),
    "stem_od": Dim(round(199 * PX, 1), "S1 FIG. 3, support 104 below the bowl, 199 px", "+-30 %"),
    "flange_w": Dim(round(449 * PX, 1), "S1 FIG. 3, mount flange 106, 449 px", "+-30 %"),
    "flange_d": Dim(56.0, "est.: an oblong two-bolt flange, long across the drawing plane so the bolts clear the bowl (S1 shows it edge-on only)", "+-10"),
    "flange_t": Dim(4.0, "S1 FIG. 3-4, flange about 0.25 x the stem OD thick", "+-1.5"),
    "flange_top_z": Dim(round(498 * PX, 1), "S1 FIG. 3, 498 px below the top of inlet 100", "+-30 %"),
    "bowl_dia": Dim(round(416 * PX, 1), "S1 FIG. 3, widest part of the support just below the flange, 416 px",
                    "+-30 %"),
    "bowl_bottom_z": Dim(round(861 * PX, 1), "S1 FIG. 3, bowl necks down to the stem 861 px below the top",
                         "+-30 %"),
    "neck_dia": Dim(0.5 * IN, "= the scale reference", "+-30 %"),
    "gas_inlet_angle": Dim(28.0, "S1 FIG. 3, inlet 102 rises at about 28 deg from horizontal", "+-5 deg", unit="deg"),
    "gas_inlet_z": Dim(round(334 * PX, 1), "S1 FIG. 3, branch of inlet 102 meets the neck axis 334 px below the top",
                       "+-30 %"),
    "gas_inlet_len": Dim(25.0, "S1 FIG. 3, inlet 102 ends about 22 mm from the axis", "+-30 %"),
    "gas_inlet_dia": Dim(12.0, "S1 FIG. 3, about 0.95 x the neck", "+-30 %"),
    "tip_dia": Dim(round(175 * PX, 1), "S1 FIG. 3, nozzle tip 108, 175 px", "+-30 %"),
    "tip_reach": Dim(39.0, "S1 FIG. 3, tip end 398 px beyond the stem's side, about 39 mm from the stem axis",
                     "+-30 %"),
    "tip_z": Dim(round(1482 * PX, 1), "S1 FIG. 3, tip axis 1482 px below the top", "+-30 %"),
    "tip_collar_dia": Dim(round(246 * PX, 1), "S1 FIG. 3, collar where the tip leaves the support, 246 px", "+-30 %"),
    # internal geometry 136, radii from S1 FIG. 4 and FIG. 5 as fractions of the stem OD
    "liquid_bore": Dim(3.2, "S1 FIG. 5, passage 120 about 0.2 x the stem OD", "+-1"),
    "tube_124_od": Dim(4.6, "S1 FIG. 4-5", "+-1"),
    "gas_annulus_od": Dim(7.2, "S1 FIG. 4-5, passage 122 between tube 124 and first wall 126", "+-1.5"),
    "wall_126": Dim(0.6, "S1 FIG. 4 (thin walls drawn at about 0.04 x the stem OD)", "+-0.3"),
    "volume_132_gap": Dim(0.4, "S1 FIG. 4, inner volume 132 drawn as a thin gap", "+-0.2"),
    "wall_130": Dim(0.6, "S1 FIG. 4, second wall 130 (heat shield)", "+-0.3"),
    "outer_wall": Dim(0.9, "S1 FIG. 4-5, support 104 outer wall", "+-0.4"),
    "helix_pitch": Dim(6.0, "S1 FIG. 4, helical member 128 crosses each side about every 3 mm", "+-2"),
    "helix_rib_w": Dim(0.6, "est.", "+-0.3"),
    "bend_radius": Dim(9.0, "S1 FIG. 4, passages turn 90 deg into the tip on about this centerline radius", "+-3"),
    "tip_counterbore": Dim(9.0, "est.: seat for the nozzle insert and swirler brazed in later (S1 step 208)", "+-2"),
    "bolt_hole": Dim(5.5, "est.: two #10 bolts", "+-1"),
}
H = d["body_height"].value
Rs = d["stem_od"].value / 2
z_fl = -d["flange_top_z"].value
z_bowl = -d["bowl_bottom_z"].value
z_tip = -d["tip_z"].value
Rb = d["bend_radius"].value
r_liq = d["liquid_bore"].value / 2
r_tube = d["tube_124_od"].value / 2
r_gas = d["gas_annulus_od"].value / 2
r_132_in = r_gas + d["wall_126"].value
r_132_out = r_132_in + d["volume_132_gap"].value
r_134_in = r_132_out + d["wall_130"].value
r_134_out = Rs - d["outer_wall"].value
V = cq.Vector


def path(z_start, x_end):
    """Centerline of the internal passages: down the support, a 90 deg bend, out along the tip (XZ plane)."""
    zb = z_tip + Rb
    c = V(Rb, 0, zb)
    mid = c + V(-Rb * math.cos(math.radians(45)), 0, -Rb * math.sin(math.radians(45)))
    return cq.Wire.assembleEdges([cq.Edge.makeLine(V(0, 0, z_start), V(0, 0, zb)),
                                  cq.Edge.makeThreePointArc(V(0, 0, zb), mid, V(Rb, 0, z_tip)),
                                  cq.Edge.makeLine(V(Rb, 0, z_tip), V(x_end, 0, z_tip))])


def swept_rod(r, z_start, x_end):
    pl = cq.Plane(origin=V(0, 0, z_start), xDir=V(1, 0, 0), normal=V(0, 0, -1))
    return cq.Workplane(pl).circle(r).sweep(path(z_start, x_end))


def revolve_z(pts):
    return cq.Workplane("XZ").polyline(pts).close().revolve(360, (0, 0, 0), (0, 1, 0))


# ---- outside: stem, bowl, flange, neck with inlet 100, gas inlet 102, tip 108
body = cq.Workplane("XY").workplane(offset=-H).circle(Rs).extrude(z_bowl + H)
body = body.union(revolve_z([(0, z_bowl), (Rs, z_bowl), (d["bowl_dia"].value / 2, z_fl - d["flange_t"].value - 5.0),
                             (d["bowl_dia"].value / 2, z_fl - d["flange_t"].value + 0.01),
                             (0, z_fl - d["flange_t"].value + 0.01)]))
fl = (cq.Workplane("XY").workplane(offset=z_fl - d["flange_t"].value)
      .rect(d["flange_w"].value, d["flange_d"].value).extrude(d["flange_t"].value).edges("|Z").fillet(10.0))
fl = fl.cut(cq.Workplane("XY").workplane(offset=z_fl - 10).pushPoints([(0, -21.5), (0, 21.5)])
            .circle(d["bolt_hole"].value / 2).extrude(20))
body = body.union(fl)
rn = d["neck_dia"].value / 2
body = body.union(revolve_z([(0, z_fl - 0.5), (rn, z_fl - 0.5), (rn, -6.0), (rn + 0.5, -6.0), (rn + 0.5, -1.5),
                             (rn - 1.0, 0.0), (0, 0.0)]))
ga = math.radians(d["gas_inlet_angle"].value)
u = V(math.cos(ga), 0, math.sin(ga))
z_g = -d["gas_inlet_z"].value
p_g = V(0, 0, z_g)
gpl = cq.Plane(origin=p_g, xDir=V(0, 1, 0), normal=u)
L_g = d["gas_inlet_len"].value
body = body.union(cq.Workplane(gpl).circle(d["gas_inlet_dia"].value / 2).extrude(L_g))
body = body.union(cq.Workplane(cq.Plane(origin=p_g + u * (L_g - 5.0), xDir=V(0, 1, 0), normal=u))
                  .circle(d["gas_inlet_dia"].value / 2 + 0.75).extrude(4.0))
rt = d["tip_dia"].value / 2
reach = d["tip_reach"].value
# revolve the tip about the global X axis: build it on the Z axis, then rotate to X
tipz = revolve_z([(0, Rs - 1.0), (rt, Rs - 1.0), (rt, reach - 2.5), (rt - 1.8, reach), (0, reach)])
tipz = tipz.union(revolve_z([(rt - 0.5, Rs - 1.0), (d["tip_collar_dia"].value / 2, Rs - 1.0),
                             (d["tip_collar_dia"].value / 2, Rs + 1.5), (rt - 0.5, Rs + 1.5)]))
body = body.union(tipz.rotate((0, 0, 0), (0, 1, 0), 90).translate((0, 0, z_tip)))

# ---- internal geometry 136
# gas plenum where inlet 102 joins, and the bore from inlet 102 into it
z_pl = z_g + 4.5 * math.tan(ga)
body = body.cut(revolve_z([(r_tube, z_pl - 3.0), (4.6, z_pl - 3.0), (4.6, z_pl + 3.0), (r_tube, z_pl + 3.0)]))
p_e = p_g + u * (4.5 / math.cos(ga))
body = body.cut(cq.Workplane(cq.Plane(origin=p_e, xDir=V(0, 1, 0), normal=u)).circle(2.0).extrude(L_g))
# gas passage 122 (cut as a rod, then tube 124 restored inside it)
x_cb = reach - 6.0
body = body.cut(swept_rod(r_gas, z_pl - 0.5, x_cb + 3.0))
body = body.union(swept_rod(r_tube, z_pl - 0.5, x_cb + 3.0))
# helical member 128 in the gas passage, along the straight part of the support
z_h0, h_len = z_tip + Rb + 6.0, 40.0
helix = cq.Wire.makeHelix(d["helix_pitch"].value, h_len, (r_tube + r_gas) / 2, center=V(0, 0, z_h0), dir=V(0, 0, 1))
rib = (cq.Workplane(cq.Plane(origin=V((r_tube + r_gas) / 2, 0, z_h0), xDir=V(1, 0, 0), normal=V(0, 1, 0)))
       .rect(r_gas - r_tube + 0.3, d["helix_rib_w"].value).sweep(helix, isFrenet=True))
body = body.union(rib)
# sealed insulating volumes 132 and 134 along the support (S1: 'may be sealed from one or both' passages)
body = body.cut(revolve_z([(r_132_in, z_tip + Rb + 3.0), (r_132_out, z_tip + Rb + 3.0), (r_132_out, z_fl - 7.0),
                           (r_132_in, z_fl - 7.0)]))
body = body.cut(revolve_z([(r_134_in, z_tip + Rb + 3.0), (r_134_out, z_tip + Rb + 3.0), (r_134_out, z_bowl + 9.0),
                           (r_134_in, z_bowl + 9.0)]))
# tip counterbore for the brazed-in nozzle insert and swirler
cb = cq.Workplane("YZ").workplane(offset=x_cb).center(0, z_tip).circle(d["tip_counterbore"].value / 2).extrude(10)
body = body.cut(cb)
# liquid passage 120 through tube 124, from inlet 100 to the tip
body = body.cut(swept_rod(r_liq, 1.0, reach + 2.0))

part = Part(
    slug="utc-additive-core-duplex-fuel-injector-patent-us9975169",
    name="UTC duplex fuel injector body cast around an AM sacrificial core (US 9,975,169 B2)",
    catalog_id="utc-additive-core-duplex-fuel-injector-patent-us9975169",
    material="IN625",
    process="investment or die casting around an LPBF (DMLS) refractory-metal sacrificial core",
    grade="C",
    grade_reason="outside proportions measured on S1 FIG. 3 and internal layering from FIG. 4-5 (public domain), "
                 "scaled by reading inlet 100 as a 1/2 in tube end (+-30 %); S1 states no dimension; the flange "
                 "plan shape, bolt holes and counterbore are estimates.",
    sources=S,
    dims=d,
    plausible=["oblong two-bolt flange (S1 shows it edge-on), bolt size",
               "the tip counterbore for the brazed nozzle insert and swirler; the gas plenum where inlet 102 joins",
               "single-start helical member at a 6 mm pitch; volumes 132 and 134 sealed at both ends",
               "body alloy IN625 (S1 names only the core's refractory metals)"],
    pins_down=["the duplex layout: liquid in a central tube 124 (passage 120), gas in the annulus 122 around it with "
               "a helical member 128, wrapped by the first wall 126, inner volume 132, second wall 130 (heat shield) "
               "and outer volume 134 inside the support 104 (S1 text, FIG. 4-5)",
               "the passages bend 90 deg in the foot of the support into the tip 108; inlet 100 on the axis, inlet "
               "102 branching at about 28 deg; flange 106 between the head and the bowl (S1 FIG. 3-4)",
               "outside proportions (stem, flange, bowl, tip and their heights) measured on FIG. 3 to about +-5 %"],
    still_guessed=["absolute scale (hinges on the inlet 100 tube size)", "wall and gap thicknesses inside (FIG. 4 "
                   "is schematic)", "transverse structures 138 other than the helix", "the cast-in core prints and "
                   "the nozzle insert and swirler brazed into the tip (not drawn)"],
    min_wall=d["wall_126"].value,
    min_hole=d["volume_132_gap"].value,
    section_axis="y",
    view=(1.0, -1.4, 0.6),
    role="Duplex (liquid plus natural gas) fuel injector for a gas turbine combustor, mounted on the diffuser case by "
         "flange 106 with the tip 108 in the combustor swirler. S1's point is the method: the injector's nested "
         "passages and insulating volumes are printed as one self-supporting refractory-metal (Mo, Nb, Ta, W) or "
         "ceramic core by DMLS, the body is cast around it, and the core is leached out, replacing a multi-piece "
         "brazed build-up.",
    method="""
1. S1 (Google Patents, read 2026-12-13) gives the layout in words and FIG. 3-5 and no dimensions. Widths and
   heights of the outside were measured on the full-resolution sheet of FIG. 3 with a dark-pixel scan.
2. Scale: inlet 100 is a plain tube end, 162 px across at its neck; read as a 1/2 in tube, 0.0784 mm/px
   (+-30 %): 127 mm tall body, 15.6 mm support, 35 mm flange, 13.7 mm tip reaching 39 mm from the axis.
3. Internal radii from FIG. 4-5 as fractions of the support OD: liquid bore 3.2 mm in a 4.6 mm tube, gas annulus
   to 7.2 mm, 0.6 mm walls 126 and 130 around a 0.4 mm inner volume, outer volume to a 0.9 mm outer wall.
4. The passages are swept down the support, round a 9 mm bend and out the tip; the helix (6 mm pitch) runs
   40 mm in the straight part; the volumes are sealed annuli along the support.
""",
    section_suggestion="an 11 mm slice across the support (15.6 mm OD, with tube, gas annulus, helix, walls and both volumes) on the D25 sleeve, full size",
    print_note="""
The body is a casting in S1, and the AM part is its core: the negative of passages 120 and 122 and volumes
132 and 134, printed in a refractory metal. On FT-1 either is a geometry study. Full size, an 11 mm slice across
the 15.6 mm support fits the D25 sleeve and shows the nested walls (0.6 mm) and the 0.4 mm inner gap, which is
at FT-1's limit and, as a sealed volume, would trap powder: print it open-ended. The tip 108 (14 mm, 32 mm long)
fits the T3 plate lying down. The whole injector would need about 0.08x.
""",
    images=[("ref-us9975169-fig4.png", "S1", "US patent drawing (public domain)",
             "S1 FIG. 4, section of the duplex injector body with the internal geometry, downsized to 1200 px")],
)

if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(body.val()), HERE, tol=0.03, angtol=0.2)
