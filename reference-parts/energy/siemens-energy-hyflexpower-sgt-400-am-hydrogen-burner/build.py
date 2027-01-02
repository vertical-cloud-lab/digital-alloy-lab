"""Siemens Energy HYFLEXPOWER burner: the printed, single-piece 100% hydrogen-capable DLE burner of the SGT-400 at the
Smurfit Kappa paper mill in Saillat-sur-Vienne (10 MW on 100% H2, 2023). Reconstruction for issue 578 (grade D): the
sources give the burner type (DLE premix burner of the SGT-400), that it is printed in one piece without supports,
that it has miniature cooling and purge channels, and that it has a third fuel injection port (two for natural gas),
but no dimensions. The shape is a plausible radial-swirler DLE burner of the SGT-100/300/400 family: a mounting
flange with three fuel ports, a base plate whose center is the pilot face, twelve angled swirler vanes, a front plate
and a prechamber, with cooling microchannels under the pilot face. Run through the build wrapper only.
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Siemens Energy: digital thread case study (HYFLEXPOWER burner)", "Siemens Digital Industries Software", "n.d.",
           "https://resources.sw.siemens.com/hu-HU/case-study-siemens-energy-digital-thread/", "copyrighted, cited only",
           "the burner is printed without support structures; cooling media pass through microscopic channels in the burner before "
           "combustion; hole diameters and angles changed; about 1,000 design iterations and 26 variants"),
    Source("S2", "Gas turbine runs with 100% green hydrogen: a world first", "CORDIS (European Commission)", "2023-11-10",
           "https://cordis.europa.eu/article/id/447634-gas-turbine-runs-with-100-green-hydrogen-a-world-first",
           "(c) European Union, reuse with attribution", "SGT-400 at Saillat-sur-Vienne; 30% hydrogen in 2022, 100% in 2023"),
    Source("S3", "HYFLEXPOWER project demonstrates 100% hydrogen (Gas Turbine World, March 2024, reprinted by Siemens Energy)",
           "Gas Turbine World / Siemens Energy", "2024-03",
           "https://assets.siemens-energy.com/dam/6852a745-ba3a-4d52-933d-b19400657d20/HYFLEXPOWER-Article-from-GTW-pdf_Original%20file.pdf",
           "copyrighted, cited only",
           "SGT-400 made 10 MW on 100% H2; burners printed as a single piece of metal with miniature cooling and purge flow channels; "
           "design raises the upstream speed of the fuel-air mixture against flashback; a third fuel injection port (two for natural "
           "gas); single-burner high-pressure rig at Ludwigsfelde, engine test at Lincoln; NOx below 25 ppm"),
]
d = {
    "flange_od": Dim(230.0, "est.: burner mounting flange of a 10-15 MW can combustor", "+-30"),
    "flange_t": Dim(18.0, "est.", "+-5"),
    "bolt_n": Dim(8, "est.", "+-4", unit="count"),
    "bolt_pcd": Dim(205.0, "est.", "+-25"),
    "port_n": Dim(3, "S3 (a third fuel injection port; two for natural gas)", "0", unit="count"),
    "port_od": Dim(22.0, "est.: fuel port boss", "+-6"),
    "port_bore": Dim(8.0, "est.", "+-3"),
    "base_od": Dim(170.0, "est.: swirler base plate", "+-25"),
    "base_t": Dim(8.0, "est.: base plate; its center is the pilot face", "+-3"),
    "sw_ro": Dim(84.0, "est.: swirler outer radius", "+-12"),
    "sw_ri": Dim(48.0, "est.: swirler inner radius = prechamber radius", "+-8"),
    "sw_h": Dim(24.0, "est.: swirler passage height", "+-6"),
    "vane_n": Dim(12, "est.: typical radial swirler of the SGT-100/400 family", "+-4", unit="count"),
    "vane_t": Dim(7.0, "est.: vane thickness (fuel gallery inside, drawn solid)", "+-3"),
    "vane_angle": Dim(40.0, "est.: vane angle to the radial direction", "+-10", unit="deg"),
    "front_t": Dim(8.0, "est.: front plate", "+-3"),
    "pc_len": Dim(85.0, "est.: prechamber length", "+-25"),
    "pc_wall": Dim(5.0, "est.", "+-2"),
    "pc_exit_r": Dim(42.0, "est.: converging prechamber exit radius", "+-8"),
    "mc_n": Dim(16, "est.: cooling microchannels under the pilot face (S1, S3 say they exist)", "+-8", unit="count"),
    "mc_d": Dim(0.8, "est.: 'microscopic' / 'miniature' channels (S1, S3)", "+-0.4"),
    "eff_d": Dim(0.8, "est.: outlet holes through the pilot face", "+-0.4"),
}
v = {k: float(x.value) for k, x in d.items()}
FO, FT = v["flange_od"] / 2, v["flange_t"]
BO, BT = v["base_od"] / 2, v["base_t"]
RO, RI, SH = v["sw_ro"], v["sw_ri"], v["sw_h"]
z_base0 = FT              # base plate from FT to FT+BT; its center (r < RI) is the pilot face at z = FT+BT
z_face = FT + BT
z_front0 = z_face + SH    # front plate
z_pc0 = z_front0 + v["front_t"]

# flange, base plate, front plate (annulus) and prechamber
body = cq.Workplane("XY").circle(FO).extrude(FT)
body = body.union(cq.Workplane("XY").workplane(offset=z_base0).circle(BO).extrude(BT))
body = body.union(cq.Workplane("XY").workplane(offset=z_front0).circle(RO).circle(RI).extrude(v["front_t"]))
pc = (cq.Workplane("XZ").polyline([(RI, z_pc0 - 0.5), (RI + v["pc_wall"], z_pc0 - 0.5), (RI + v["pc_wall"], z_pc0 + 0.6 * v["pc_len"]),
                                    (v["pc_exit_r"] + v["pc_wall"], z_pc0 + v["pc_len"]), (v["pc_exit_r"], z_pc0 + v["pc_len"]),
                                    (RI, z_pc0 + 0.6 * v["pc_len"])]).close().revolve(360, (0, 0, 0), (0, 1, 0)))
body = body.union(pc)
# twelve angled swirler vanes between the base and front plates
n, ang = int(v["vane_n"]), math.radians(v["vane_angle"])
chord = (RO - RI) / math.cos(ang) * 0.95
vanes = []
for k in range(n):
    th = 2 * math.pi * k / n
    rm = (RO + RI) / 2
    vb = cq.Workplane("XY").box(chord, v["vane_t"], SH + 1.0).translate((0, 0, z_face + SH / 2))
    vb = vb.rotate((0, 0, 0), (0, 0, 1), math.degrees(ang)).translate((rm, 0, 0)).rotate((0, 0, 0), (0, 0, 1), math.degrees(th))
    vanes.append(vb.val())
body = body.union(cq.Workplane().add(cq.Compound.makeCompound(vanes)))
# trim vanes to the swirler annulus
body = body.cut(cq.Workplane("XY").workplane(offset=z_face).circle(RO + 30).circle(RO).extrude(SH))
body = body.cut(cq.Workplane("XY").workplane(offset=z_face).circle(RI).extrude(SH))

# three fuel port bosses on the back of the flange (main 1, main 2, and the third port added for hydrogen; S3)
pr = 0.55 * BO
for k in range(int(v["port_n"])):
    th = math.radians(90 + 120 * k)
    x, y = pr * math.cos(th), pr * math.sin(th)
    body = body.union(cq.Workplane("XY").workplane(offset=-20).center(x, y).circle(v["port_od"] / 2).extrude(20.5))
    body = body.cut(cq.Workplane("XY").workplane(offset=-21).center(x, y).circle(v["port_bore"] / 2).extrude(FT + 21 - 3))
# flange bolt holes
holes = [cq.Solid.makeCylinder(6.75, FT + 2, cq.Vector(v["bolt_pcd"] / 2 * math.cos(2 * math.pi * (k + 0.5) / int(v["bolt_n"])),
                                                       v["bolt_pcd"] / 2 * math.sin(2 * math.pi * (k + 0.5) / int(v["bolt_n"])), -1))
         for k in range(int(v["bolt_n"]))]
body = body.cut(cq.Workplane().add(cq.Compound.makeCompound(holes)))

# cooling microchannels under the pilot face: a central feed from the back, radial channels, and outlet holes
zc = z_face - BT / 2
mc = [cq.Solid.makeCylinder(2.0, z_face - 2.0 + 1, cq.Vector(0, 0, -1))]  # central feed, 4 mm
for k in range(int(v["mc_n"])):
    th = 2 * math.pi * k / int(v["mc_n"])
    dr = cq.Vector(math.cos(th), math.sin(th), 0)
    mc.append(cq.Solid.makeCylinder(v["mc_d"] / 2, RI - 6.0, cq.Vector(0, 0, zc) + dr * 1.0, dr))
    mc.append(cq.Solid.makeCylinder(v["eff_d"] / 2, BT / 2 + 1, cq.Vector(0, 0, zc) + dr * (RI - 5.5), cq.Vector(0, 0, 1)))
for c in mc:  # one at a time: overlapping tools in one compound give OCC a broken solid
    body = body.cut(cq.Workplane().add(c))

part = Part(
    slug="siemens-energy-hyflexpower-sgt-400-am-hydrogen-burner",
    name="Siemens Energy HYFLEXPOWER printed 100% hydrogen DLE burner for the SGT-400 (single piece, cooling microchannels)",
    catalog_id="siemens-energy-hyflexpower-sgt-400-am-hydrogen-burner",
    material="Ni-based (alloy not stated)",
    process="Metal AM, built without supports (process not named; LPBF, est.)",
    grade="D",
    grade_reason="The sources give the burner type, the single-piece print without supports, the existence of miniature cooling "
                 "and purge channels and the third fuel port, but no dimensions or drawing. Every size, the swirler, the "
                 "prechamber and the channel layout are a plausible radial-swirler DLE burner of the SGT-100/400 family.",
    sources=S,
    dims=d,
    plausible=["230 mm flange with 8 bolt holes", "12-vane radial swirler, 84 mm outer and 48 mm inner radius, 24 mm passages",
               "85 mm prechamber converging to 84 mm at the exit", "16 radial 0.8 mm cooling channels under the pilot face, fed from a "
               "4 mm central feed and exiting through 0.8 mm holes"],
    pins_down=["a printed single-piece DLE burner of the SGT-400 that ran 10 MW on 100% hydrogen at Saillat-sur-Vienne in 2023 (S2, S3)",
               "built without supports, with miniature cooling and purge channels (S1, S3)",
               "three fuel injection ports (S3)"],
    still_guessed=["all dimensions", "the swirler vane count, angle and the fuel injection holes in the vanes",
                   "the routing of the cooling and purge channels", "the alloy"],
    min_wall=round(BT / 2 - v["mc_d"] / 2, 1),
    min_hole=v["mc_d"],
    section_axis="y",
    section_at=0.25,  # just off the channel axes
    view=(1.0, -1.0, 0.9),
    role="Premix (DLE) burner at the head of one SGT-400 combustor: it mixes fuel and compressor air in a radial swirler and "
         "anchors the flame in a prechamber. Redesigned and printed so the same engine runs from 100% natural gas to 100% hydrogen "
         "without flashback (S1-S3).",
    method="""
1. S1-S3 give the burner type, that it is printed as one piece without supports, the cooling and purge channels, the third fuel port and the engine results; no dimension is public.
2. The model is a radial-swirler DLE burner of the SGT-100/400 family: a 230 mm flange with three fuel port bosses, a base plate whose center is the pilot face, twelve vanes angled 40 degrees to the radial, a front plate and an 85 mm prechamber.
3. Under the pilot face, 16 radial 0.8 mm channels run from a central feed to outlet holes at the swirler exit: one plausible reading of "cooling media pass through microscopic channels in the burner before combustion" (S1).
""",
    section_suggestion="a 104 x 47 mm slab through the pilot face, its microchannels and two swirler vanes (11 mm thick) on T3 at full size",
    print_note="""
The burner is about 230 x 230 x 160 mm, larger than FT-1. A full-size 11 mm slab through the base plate carries the 0.8 mm
cooling channels under the pilot face and the swirler vane roots: the channels sit at FT-1's estimated near-limit for
clearing powder, which is the feature S1 and S3 credit to printing.
""",
)

if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(body.val()), HERE, tol=0.05, angtol=0.2)
