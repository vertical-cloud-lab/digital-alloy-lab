"""Low-profile ("horizontally distributed") CadQuery model of the desktop LPBF, for a VLM tray (issue #260, PR #266).

Why low: in byu-vcl PR 318 every machine that would not go on a vertical-lift-module tray failed on *height*:
727.5 mm is the only product height Kardex publishes for the Shuttle XP 500, and Modula's bay S is 695 mm. The
tray is 2426 x 840 mm inside its rim, so width is cheap and height is not. This model keeps the whole machine
under 600 mm on a 2450 x 864 mm tray and spreads it sideways into three modules:

  left    laser and controls: a short 19 in. rack (UPS, laser, scan PC, DIN-rail drawer)
  centre  process module: chamber, folded Z stage hung from the chamber floor, recoater, lid with dosing,
          window and camera, optics bridge with an f = 160 mm f-theta and galvo, Class 1 laser guard
  right   gas and vacuum: dry scroll pump, sealed blower, cyclone + HEPA housing, O2 and dew point, argon valves

Run:  python desktop-lpbf/cad/lpbf_low.py                 # STEP + GLB to desktop-lpbf/cad/out/ (git-ignored)
      xvfb-run -a python desktop-lpbf/cad/render_low.py   # PNGs and GIFs

Units mm. Origin: centre of the build plate's top face at the start of a build (the powder plane).
+X is the recoat direction (left to right seen from the front), +Y points to the back, +Z up. The tray top is
at z = Z_TRAY. Every part carries its material key (MAT) so analysis/ can compute masses and run FEA from the
same geometry, and every moving part carries the motion group it belongs to (MOTION).
"""
from __future__ import annotations

import math
import os
import pathlib
import sys
from dataclasses import dataclass, field

import cadquery as cq

import module_params as MP
import modules_low as ML
import vendor_parts as VP     # real bought parts drawn to published dimensions (real-parts.md)

V = cq.Vector
HERE = pathlib.Path(__file__).resolve().parent

# --------------------------------------------------------------------------------------------
# Envelope (byu-vcl PR 318): tray, opening heights
# --------------------------------------------------------------------------------------------
TRAY = dict(outer=(2450.0, 864.0), inner=(2426.0, 840.0), rim=20.0, t=4.0)
OPENINGS = {"Modula bay S": 695.0, "Kardex Shuttle XP 500 (published)": 727.5, "Kardex, 996 mm used-unit opening (estimate)": 856.5}
# McMaster 5537T983 leveling mounts, to the dimensions measured on McMaster's own model: Ø25 x 7.62 base, a swivel housing
# tapering to Ø15.24 at 15.11, a 12 mm A/F hex from 16 to 20, and an M8 stem 32 long (52 overall). The stem threads up through
# the 15 mm base plate and ends flush with its top, so the plate bottom sits 37 mm above the tray (was 20 mm on a drawn foot).
FOOT = dict(body=20.0, stem=32.0, base_d=25.0)
# Since 2026-12-09 the frame stands MP.FRAME_RISE (140 mm) taller (tensile-bars.md §10.4: the M50C's 110 mm stroke and the KR2602A-0160):
# the base plates' top is at z -300 (was -160) and the tray's at -352 (was -212). The chamber, optics, lid and guard top don't move
Z_BASE_TOP = -160.0 - MP.FRAME_RISE
Z_TRAY = Z_BASE_TOP - (FOOT["body"] + FOOT["stem"])     # -352.0 (was -212.0)

# --------------------------------------------------------------------------------------------
# Parameters
# --------------------------------------------------------------------------------------------
P = dict(
    # process chamber (internal) and walls; the 16 mm wall is set by the O-ring groove + M5 bolt line, not stress
    # 190 mm deep (was 150): the Ø75 dose line (+/-50 mm) has to clear the recoater drive on the back wall
    ch_x=280.0, ch_y=190.0, ch_z=120.0, wall=16.0, floor=20.0, lid=16.0,
    # build modules (module_params.py): one floor port takes Ø25, Ø50 and Ø75 heated modules; 40 mm build stroke,
    # 2 mm to the bottom stop, +8 mm plate-exchange overtravel. The recoat, dose and gas geometry is sized for Ø75.
    port_d=MP.PORT_D, stroke=MP.BUILD_STROKE,
    # powder path along X (dose line and blade +/-50 mm for the Ø76.2 plate)
    x_dose=MP.X_DOSE, x_park=MP.X_PARK, x_end=MP.X_END, ovf_x0=MP.OVF_X0, ovf_x1=MP.OVF_X1, dose_y=MP.DOSE_HALF, blade_gap=0.05,
    # recoater drive on the back wall
    rc_rail_z=82.0, rc_screw_y=72.0, rc_screw_z=40.0,
    # O-ring face glands (Parker ORD 5700, design chart 4-3): 3.53 mm FKM cord, depth 2.65 mm (25 % squeeze),
    # width 4.6 mm (the "warm" width, 80 % gland fill) so the seal keeps >= 10 % void at a 200 C plate
    oring_cs=3.53, gland_d=2.65, gland_w=4.6,
    # door: 1.78 mm cord in a half-dovetail groove 1.32 deep (seals.md); analysis/seals/door_seal_fea.py reads the depth from here
    door_gland_d=1.32,
    # optics: f = 160 mm f-theta (Thorlabs FTH160-1064 envelope: WD 182.5, housing Ø90 x 50.2)
    lens_wd=182.5, lens_len=50.2, lens_d=90.0, galvo=115.0, galvo_h=110.0,
    # door
    door_open_deg=95.0,
)
# the default (M50) module's plate and bore, for scripts that read one plate size (render_low's build-cycle GIF)
P["plate_d"], P["bore_d"], P["plate_t"] = MP.MODULES["M50"]["plate_d"], MP.MODULES["M50"]["bore"], MP.PLATE_T
P["ix"], P["iy"] = P["ch_x"] / 2, P["ch_y"] / 2
P["cx"], P["cy"] = P["ix"] + P["wall"], P["iy"] + P["wall"]
P["lid_z0"], P["lid_z1"] = P["ch_z"], P["ch_z"] + P["lid"]
# focus (optics.md §1.3, §8 and §9.3): the chamber window and the cover slide sit in the converging beam and push the focus down
# by t(1 - 1/n), n = 1.44956 (fused silica at 1070 nm, Malitson). Since 2026-11-25 they are drawn as the BOM parts: window Edmund
# 38-990 (Ø50.8 x 9.53 mm, L7) and slide Edmund 36-299 (Ø50.0 x 2.0 mm, A2); they were drawn 8 + 3 mm (shift 3.41 mm).
# analysis/optics/beam_path.py §C computes the same 3.58 mm and checks this value; the lens is raised by it so the focus lands
# on the powder
# Since 2026-12-09 (tensile-bars.md §10.3 and §10.7; decisions.md item 4) the lid stack passes B3's three bars, whose beam is 81 x 37 mm
# at the lid's bottom (Ø88 round): window Edmund #29-606 (Ø100 x 5 mm, Corning 7980, NIR II broadband coat, 90 mm clear), a Ø100 x
# 2 mm cover slide (Edmund #29-621, NIR II, the nearest stock part), and every opening round: lid bore Ø88 (was Ø56), drawer opening Ø88
# (was Ø46), flange bore Ø85 (was Ø42), retaining ring Ø80 (was Ø44). One stack serves every module; the field stop (below) stays a
# per-module insert. The flange and the retaining ring are a Ø107 core with six screw lugs out to r 64, at the angles in win_lugs:
# a Ø132 ring (the first draw) ran into the layer camera's adapter, the LP port's cap and the reservoir's load cell (interference.py)
# D8 (2026-12-09, decisions.md, D8 item 1): the 5 mm window held 1 atm at a safety factor of 4.9; it is now 8 mm thick, Edmund #29-631
# (Ø100 x 8 mm, Corning 7980, 1λ, YAG-BBAR 500-1100 nm, Rabs <= 0.25 % at 1064 nm, 90 mm clear): SF 12 by Roark (fea.py case 7).
# Its top stays at z 156 under the clamp ring, so the seat moves 3 mm down into the flange and the lens comes down 0.93 mm
P["win_t"], P["win_d"], P["slide_t"], P["slide_d"] = 8.0, 100.0, 2.0, 100.0
P["lid_bore_d"], P["drawer_open_d"], P["win_flange_bore_d"], P["win_ring_d"], P["win_flange_od"] = 88.0, 88.0, 85.0, 80.0, 128.0
P["win_core_d"], P["win_lug_w"] = 107.0, 22.0
P["win_groove_r"] = (45.2, 48.43)   # inner walls of the window seat's 2-043 groove and the flange-to-lid 2-044 groove (~2 % stretch)
P["win_lugs"] = (15.0, 50.0, 85.0, 205.0, 250.0, 295.0)   # deg: clear of the camera adapter (-52..-10), the LP cap (101..147), the load cell (174..186)
# gas knife across the slide's underside: moved out to y -52..-46 and lengthened to x +/-44, outside the Ø88 bore (was x +/-32, y -42..-36)
P["knife"] = (-44.0, 44.0, -52.0, -46.0)
P["glass_t"] = P["win_t"] + P["slide_t"]
P["focus_shift"] = round(P["glass_t"] * (1 - 1 / 1.44956), 2)     # 3.10 mm with 8 + 2 mm (2.17 with the 5 mm #29-606; 3.58 with Edmund 38-990's 9.53 + 2)
P["z_win0"] = P["lid_z1"] + 20.0 - P["win_t"]   # window bottom 148.0 (151.0 with the 5 mm window): its top stays at z 156 under the clamp ring
P["z_slide0"] = P["lid_z0"] + 7.0               # slide bottom 127.0, on a 1.7 mm seat in the drawer (the Ø100 slide sits in a Ø100.4 pocket)
# nominal ring-shim stack between the lens's shoulder and the adapter ring: the extra 0.17 mm of focus shift comes out of the stack
# (3.00 -> 2.83 mm), so the lens rises 0.17 mm and the bridge, galvo and guard stay put; 0-6 mm of shims moves the lens 2.83 mm up
# (no shims) to 3.17 mm down (6 mm) from nominal
P["lens_shim"] = round(3.0 - (P["focus_shift"] - 3.41), 2)
# field stop under the window (z 131-136), one per module (optics.md §9.3): M50 gets an insert with a Ø41 bore, which passes the
# M50 edge (r 25.4) with < 0.1 % clipped at every k in the drawn range (0.33-0.63, the drawn 2.5 mm beam needs Ø40.3); the
# fixed Ø36 stop clipped it below k ~ 0.45. S25 keeps Ø36 (it passes S25 at any k). L75 keeps Ø36 until k is measured: an L75
# insert only helps for k >~ 0.60, where the slide's Ø42.5 clear aperture and the Ø42 bore under the window limit it anyway
P["field_stop_d"] = {"S25": 36.0, "M50": 41.0, "L75": 36.0, "M50C": 41.0}
# B3's field stop is a slot (tensile-bars.md §10.3: its beam is 79 x 36 mm at z 131-136); the M50C's bars are inside r 22.5 mm, so it
# takes the M50's Ø41 insert
P["field_stop_slot"] = {"B3": (80.0, 37.0, 4.0)}
P["lens_ring"] = 13.0         # f-theta adapter ring (was 16): engages 9.67 mm of the lens's ~12.5 mm M85x1 thread at 2.83 mm of shims
P["z_lens0"] = P["lens_wd"] + P["focus_shift"]                      # lens housing bottom (was 182.5)
P["z_bridge0"] = P["z_lens0"] + 9.2 + P["lens_shim"] + P["lens_ring"]   # 9.2: the lens's output ring below its shoulder
P["z_bridge1"] = P["z_bridge0"] + 25.0               # 25 mm bridge: FEA put f1 at 79 Hz with 15 mm + 40 mm posts; the lens nose (z_lens0 + 50.2) is 0.17 mm above it at 2.83 mm of shims
# basiCube 20 on a 5 mm riser (was 10): the y mirror is 30 mm above the galvo's mounting face, so it sits 35 mm above the lens
# nose (was 40); 5 mm is what the Ø18 beam tube needs to pass 4.1 mm over the reservoir lids' grip plane (z 258) in the bridge slot
P["galvo_riser"] = 5.0
P["beam_z"] = P["z_bridge1"] + P["galvo_riser"] + VP.GALVO_IN[2]   # 271.1 (was 272.7)
P["beam_y"] = VP.GALVO_IN[1]                         # -25.25: the input axis is offset from the lens axis
P["z_galvo_m2"] = P["z_bridge1"] + P["galvo_riser"] + VP.GALVO_M2[2]   # 2nd galvo mirror (the scan pupil): 35 mm above the lens nose
# layer camera (optics.md §4.6 and §8): Ø30 bore on the line of sight through the lid and the boss, Ø20 aperture under the
# window, retaining ring opening Ø21 (analysis/optics/layer_camera.py reads these)
P["cam_bore_d"], P["cam_ap_d"], P["cam_ring_d"] = 30.0, 20.0, 21.0
P["z_base1"] = Z_TRAY + FOOT["body"] + FOOT["stem"]     # module base plates (15 mm) on the leveling mounts: top z -300 (was -160)
P["z_base0"] = P["z_base1"] - 15.0

# Materials: density (kg/m3) plus the properties the FEA uses. Sources are in analysis/README.md.
MAT = {
    "al6061": dict(rho=2700, E=68.9e3, nu=0.33, sy=276.0, su=310.0, fat=96.5, alpha=23.6e-6, label="6061-T6 aluminium"),
    "mic6": dict(rho=2650, E=71.0e3, nu=0.33, sy=105.0, su=165.0, fat=None, alpha=23.4e-6, label="MIC-6 cast tooling plate"),
    "ss304": dict(rho=8000, E=193e3, nu=0.29, sy=215.0, su=505.0, fat=None, alpha=17.3e-6, label="304 stainless"),
    "ss316l": dict(rho=7990, E=193e3, nu=0.30, sy=170.0, su=485.0, fat=None, alpha=16.0e-6, label="316L stainless"),
    "ss174ph": dict(rho=7800, E=197e3, nu=0.27, sy=1000.0, su=1070.0, fat=None, alpha=10.8e-6, label="17-4 PH stainless, H1025 (magnetic)"),
    "steel": dict(rho=7850, E=205e3, nu=0.29, sy=355.0, su=600.0, fat=None, alpha=11.7e-6, label="bearing / alloy steel"),
    "fused_silica": dict(rho=2201, E=72.7e3, nu=0.16, sy=None, su=50.0, fat=None, alpha=0.55e-6, label="UV fused silica"),
    "fkm": dict(rho=1850, label="FKM (Viton) 75A"),
    "silicone": dict(rho=1150, label="silicone rubber"),
    "ptfe": dict(rho=2160, label="PTFE"),
    "felt": dict(rho=400, label="aramid felt"),
    "macor": dict(rho=2520, E=66.9e3, nu=0.29, sy=None, su=94.0, fat=None, alpha=9.3e-6, label="Macor machinable glass-ceramic"),
    "pc": dict(rho=1200, label="laser-safety polycarbonate"),
    "brass": dict(rho=8500, label="brass"),
    "powder": dict(rho=1350, label="AlSi10Mg powder (~50 % packing)"),
    "rubber": dict(rho=1200, label="rubber"),
    "misc": dict(rho=1000, label="mixed (vendor unit; mass from datasheet or estimate)"),
}

C = dict(
    tslot="#c3c9cf", alu="#b9c0c7", alu_dark="#8e979f", anod="#2d3136", ss="#a2abb3", steel="#6f777e",
    brass="#c9a54a", motor="#25292e", glass="#9fd3ff", laser_glass="#3fbf6a", panel="#46535f",
    powder="#8b8d8f", hot="#ff8a2a", beam="#ff1f1f", silicone="#d4553b", pcb="#2f7d4f", din="#c0c4c8",
    red="#d22b2b", yellow="#f0c419", green="#2bb24c", blue="#2b6cd2", fiber="#f08c1a", hose="#7f8890",
    white="#f2f2f2", black="#151719", tray="#d7dbe0", rack="#3b4148", water="#3aa0d8", argon="#9b7fd1",
)


@dataclass
class Part:
    name: str
    shape: cq.Shape
    color: str
    step: int
    explode: tuple = (0.0, 0.0, 0.0)
    group: str = ""          # motion group (MOTION) the part moves with, "" if fixed
    bom: str = ""
    mcm: str = ""
    mat: str = "al6061"
    mass_kg: float | None = None   # catalogue / datasheet mass overrides volume x density
    opacity: float = 1.0
    module: str = "process"
    section: bool = False
    tags: tuple = field(default_factory=tuple)


STEPS = {
    1: "VLM tray (2426 x 840 mm inside the rim), module base plates and feet",
    2: "Left module: 19 in. rack with UPS, fiber laser, scan PC and DIN-rail drawer",
    3: "Chamber legs and the folded Z stage hung from the chamber floor (pot-magnet coupling)",
    4: "Heated build module (spigot, cylinder, plate, heater block, Macor break, piston head, hollow rod) and overflow",
    5: "Process chamber body, cross-flow plenums and ports",
    6: "Recoater axis: rail, ball screw, carriage, blade, bearings, servo",
    7: "Lid: window, field stop, cover-slide drawer, gas knife, metering base, swappable reservoir, camera, sensors",
    8: "Drop-down chamber door, hinges and toggle latches",
    9: "Optics bridge, f-theta lens, galvo, beam tube, shutter, collimator, fiber",
    10: "Right module: dry scroll pump, sealed blower, cyclone + HEPA housing, O2/dew point, argon valves",
    11: "Gas loop and vacuum hoses",
    12: "Class 1 laser guard: frame, panels, sliding door with OD 7+ window on rails no longer than the guard, guard lock, operator panel",
    13: "Tray dock (power, Ethernet, argon, chilled water, exhaust) and umbilicals",
}

# Overflow bin (decisions.md items 9 and 10, decided 2026-12-06; powder-recovery.md). The funnel block, its KF-40 port, the jar and
# its toggle clamp are gone: the slot (x 90-110, now y -66..78, the brush cartridge's length) opens straight into a 316L bin sealed
# to the floor's underside by a face O-ring in its own flange, so no sloped surface is shared between alloys and nothing has to
# drain. Inside x 88-115, y -68..80: 52 mm deep over the right-hand zero-point module's plate (top z -79), 85 mm deep in front of
# it (y <= -8). A rail on each long wall stands on two eccentric lobes (Ø10, 1.5 mm off center, 1 mm of wall at the thin side) on
# a Ø5 shaft that runs along y under it, in line with the rail. Half a turn of a shaft drops its lobes' tops 3 mm: the bin comes
# off its O-ring and its rails lie on the lobes' low sides, 1 mm above the shafts, and slide out to the front over them. An E-clip
# on each shaft's back end is the rails' stop. Whatever stands above the shafts is in the rails' way, so neither shaft has a
# wing head (as the cover-slide drawer has), and the two shafts cannot be linked: the bin hangs between them, and a chamber leg
# stands behind the right-hand one.
# Each shaft ends in a crank at the front: a 15 mm arm and a 15.5 mm pin with a revolving grip. Arm pointing in (toward the bin's
# lane) = clamped, half a turn through the bottom to pointing out = released, so the two shafts turn in opposite directions and
# the released arms lie under the rails' lanes. The robot holds a grip with the tips of its pads, pads one above the other, and
# moves it round the half circle without turning its wrist. What the robot's checks ruled out (analysis/robot/ops.py,
# job_overflow, 2026-12-06): an L-handle turned with the wrist on the shaft's axis. On the right shaft the gripper's fingers
# reach 66 mm either side of the tool's axis and the guard's opening edge and the front-right optics post are 58 mm away; on
# the left shaft no posture of the arm is clear from the cart position the bin has to be carried out from.
#  - Right shaft: runs to y -152.5, its grip at y -168..-153.5: in front of the door balance (its spring cover ends at
#    y -150.5), and behind the fully open door's right latch bracket (y -244..-171, down to z -97), which a longer pin would
#    meet when the crank points out. A 6 mm plate on the front-right leg's front face is this shaft's front support, 43 mm
#    behind the grip's middle (a third bracket under the floor there cannot be screwed on: the leg is 6 mm from its screws,
#    analysis/ops A2).
#  - Left shaft: ends at y -113, 2 mm in front of the floor's front edge and 7 mm in front of the outlet plenum, its grip at
#    y -128.5..-114.5, under the door's hinge knuckles (27 mm above the grip). Its crank is 39.5 mm behind the right one: the
#    fingertips round the right grip (y -210..-153) end in front of it. The fingertips round the left grip do pass the right
#    crank, so the right crank is released first and clamped last.
# The outlet plenum's right end is cut back to x 80 (was 84) so the bin's flange (x >= 82) passes it.
# The grip block is under the chamber's front edge (y -104..-74), not out at y -156..-126 with the module's: out there it would
# stand in the path of the module's right-hand zero-point pin, which rises to z -91 at y -160..-140 on the module's way out, and
# in front of the two cranks. What the robot's audit and the interference check set (2026-12-06): its web is 24 mm between
# 30 mm flanges (the module's is 40 between 56) and its center is 13.5 mm left of the bin's, so the gripper's right fingertip,
# 31 mm thick behind its pad, passes 4 mm inside the front-right leg, and its left edge (x 73) is 9 mm from the build module's
# flange, which passes at x 64 on the module's way out (a 46 mm block at x 61..107 met it); its center is at z -88, as high as
# the outlet plenum above it allows (3 mm), so the arm's last wrist joint, which is over the guard sill while the gripper is
# on the block, clears the sill by 4 mm.
BIN = dict(x0=88.0, x1=115.0, y0=-68.0, y1=80.0, depth=52.0, depth_front=85.0, y_step=-8.0, wall=1.5, flange_t=5.0, flange_w=6.0,
           rail_z=(-45.0, -41.0), rail_w=9.0, lift=3.0, shaft_d=5.0, lobe_d=10.0, ecc=1.5, shaft_x=(81.0, 122.0), shaft_y=(-113.0, 80.0),
           shaft_y_right=-152.5, crank=dict(r=15.0, pin_l=15.5, grip_d=8.0, grip_l=14.0), front_plate=dict(t=6.0, z_top=-33.0),
           collar=(78.5, 79.2, 9.3), lobes_y=((-66.0, -58.0), (69.0, 77.0)), brackets_y=((-56.0, -38.0), (52.0, 68.0)),
           grip=dict(xc=88.0, y0=-104.0, y1=-74.0, web_w=24.0, z_web=(-103.0, -73.0), flange_w=30.0, flange_t=5.0, arm_x=(87.0, 99.0), z_arm=(-94.0, -82.0)),
           sensor=(-30.0, -43.0), groove_w=2.6, leg=((1.5, 7.0), (2.0, 9.0)))
# leg: the cam brackets' legs, (gap to the rail, width) on the left and the right. 2026-12-09: the left pair is 7 mm wide, 1.5 mm from the
# rail (x 69..76; was 9 mm, 2 mm off, x 66.5..75.5), so B3's flange (x +/-67.3) clears them by 1.7 mm as it drops out of the port and
# slides forward, and their M4 inserts (x 72.5) keep 2.5 mm of floor to the port's rebate (x +/-67.5)
# groove_w: the bin's face groove is 2.6 mm wide, not the other face glands' 2.3 (2026-12-06, seals.md "(c) Gland fill": at 2.3 the
# 2-047 filled to 96 % at the worst tolerance, warm; at 2.6 the land between the groove and the flange's outer edge is 1.9 mm and the
# one over the bin's wall stays 1.5 mm)
BIN["shaft_z"] = BIN["rail_z"][0] - BIN["lift"] - (BIN["lobe_d"] / 2 - BIN["ecc"])   # -51.5: the lobes' low sides are the dropped rails' underside
BIN_PATH = [(0.0, 0.0, 0.0), (0.0, 0.0, -BIN["lift"]), (0.0, -260.0, -BIN["lift"])]
# the bin released: both shafts turned half a turn (lobes down, both cranks pointing out)
BIN_RELEASED = {"bincam": -BIN["lift"], "bincrank": -180.0, "bincrankl": 180.0}
# Brush cartridge (LPBF_BRUSH=1 or build(brush=True); powder-recovery.md): the blade holder's blank with a strip brush on each long
# face, y -66..78. The front strip's bristle face starts at x -97 (the blade's place), the back strip's at x -115, so one stroke
# sweeps the dose strip under the chute and the holder's park pocket into the slot.
BRUSH = dict(y0=-66.0, y1=78.0, chan_w=5.0, chan_z=(7.0, 11.0), bristle_w=4.0, tab_y=52.0, tab_z=18.0)

# Motion groups: kind, axis/hinge, range. analysis/ sweeps every group through its range.
# drop out of the port, slide forward under the outlet plenum, rise under the door hinges, then over the guard sill
# (since the seals were drawn the gland plate and the rod end are 14 mm deeper: the module rises at y -158 (was -170) so the L75
# handle stays clear of the guard's bottom front rail, and the last rise is to +4 (was -10) so the rod end clears the guard sill)
MODULE_PATH = [(0.0, 0.0, 0.0), (0.0, 0.0, -MP.MODULE_DROP), (0.0, -158.0, -MP.MODULE_DROP), (0.0, -158.0, -22.0), (0.0, -190.0, -22.0),
               (0.0, -190.0, 4.0), (0.0, -330.0, 4.0)]
# the guard door's carriage plates, shut (x): an 85 mm tail past the door's left edge (x -330) and 125 mm onto it, so that at 515 mm
# open they end at x 310 with the rails (2026-12-16, guard-door/README.md)
GUARD_DOOR_CAR = (-415.0, -205.0)

MOTION = {
    "recoater": dict(kind="tx", lo=0.0, hi=P["x_end"] - P["x_park"], note="blade from park to end of spread"),
    "piston": dict(kind="tz", lo=MP.Z_P_MIN, hi=MP.Z_P_MAX, note="build piston: stroke, bottom stop and +8 mm plate-exchange overtravel"),
    "door": dict(kind="rx", lo=0.0, hi=P["door_open_deg"], note="drop-down door about its bottom hinge"),
    "gdoor": dict(kind="tx", lo=0.0, hi=515.0, note="laser-guard door slides right (515 mm: clears the right door latch)"),
    "cartridge": dict(kind="ty", lo=-125.0, hi=0.0, note="reservoir slides out to the front"),
    "drawer": dict(kind="ty", lo=-120.0, hi=0.0, note="cover-slide drawer pulls out of the lid's front edge"),
    "zstage": dict(kind="tz", lo=MP.ZSTAGE_RELEASE, hi=0.0, note="Z arm drops away from the rod end (magnet breaks away), piston held by its collar"),
    "module": dict(kind="path", path=MODULE_PATH, lo=0.0, hi=None, base_state={"zstage": MP.ZSTAGE_RELEASE, "gdoor": 515.0},
                   note="build module drops 22 mm out of the floor port, slides forward under the chamber, lifts over the guard sill and out"),
    # a round lobe turned half a turn about its shaft is the same lobe 2 x 1.5 mm lower: the group is exact at its two ends. The
    # cranks are turned about their shafts (kind "ry")
    "bincam": dict(kind="tz", lo=-BIN["lift"], hi=0.0, note="overflow bin's four cam lobes: both shafts turned half a turn drop the lobes' tops 3 mm"),
    "bincrank": dict(kind="ry", axis=(BIN["shaft_x"][1], BIN["shaft_z"]), lo=-180.0, hi=0.0,
                     note="the right cam shaft's crank: arm pointing in with the bin clamped, half a turn through the bottom to pointing out with it released"),
    "bincrankl": dict(kind="ry", axis=(BIN["shaft_x"][0], BIN["shaft_z"]), lo=0.0, hi=180.0,
                      note="the left cam shaft's crank, the right one's mirror image: arm pointing in with the bin clamped, half a turn through the bottom to pointing out"),
    "bin": dict(kind="path", path=BIN_PATH, lo=0.0, hi=None, base_state=dict(BIN_RELEASED, gdoor=515.0),
                note="overflow bin drops 3 mm off its O-ring with the lobes turned down, then slides out to the front over the two shafts"),
}
MOTION["module"]["hi"] = sum(math.dist(a, b) for a, b in zip(MODULE_PATH[:-1], MODULE_PATH[1:]))
# B3 (2026-12-09) went in and out by hand, with the two zero-point clamps unbolted: its 132.5 mm body couldn't drop past their plates,
# which reached x 52..66 under it. D8 (2026-12-09, decisions.md, D8 item 2): the clamps hang 44 mm lower (NSE below), so B3's body drops its
# 40 mm and goes forward 9 mm over their plates (its gland-plate screw heads 5 mm); B3 has two zero-point arms of its own (modules_low.zp_arms) and the clamps hold it, as
# they hold the round modules, so the robot swaps it by its handle like any module (analysis/robot/ops.py). Its path is the round modules' with two changes, which
# interference.py found: once dropped, it moves 1 mm to +x, since its body (x +/-66.26) passes 0.26 mm into the outlet plenum's KF-25
# flange (x -106..-66) on the way forward (the overflow bin's left bracket legs, x >= 69, stay 1.7 mm off); and it rises to -23, not -22,
# since its flange would otherwise come up flush against the outlet plenum's underside
MODULE_PATH_B3 = [(0.0, 0.0, 0.0), (0.0, 0.0, -MP.MODULE_DROP), (1.0, 0.0, -MP.MODULE_DROP), (1.0, -158.0, -MP.MODULE_DROP), (1.0, -158.0, -23.0),
                  (1.0, -190.0, -23.0), (1.0, -190.0, 4.0), (1.0, -330.0, 4.0)]
_MODULE_MOTION_ROUND = dict(path=MODULE_PATH, hi=MOTION["module"]["hi"], note=MOTION["module"]["note"])
MOTION["bin"]["hi"] = sum(math.dist(a, b) for a, b in zip(BIN_PATH[:-1], BIN_PATH[1:]))
# chamber legs (x0, x1, y0, y1) under the floor plate: front-left, back-left, front-right, back-right. Round 6 (2026-11-25, hot-swap.md
# §3.2a): the right-hand zero-point module hangs where round 5's right-side leg stood (x 128-156, y 26-56), so
#  - the front-right leg is back at the front-right corner, 18 x 36 at x 138-156, y -111..-75: the jar's lane (x <= 125.75) passes
#    12 mm inside it and the toggle clamp's side links (x <= 135.8) 2.2 mm (joints.py puts its two base screws on its long axis);
#  - the back-right leg moves 6 mm out to the floor's corner (x 126-156, y 81-111), 4.5 mm from the zero-point module; the outlet hose
#    now goes round the back-right optics post instead of between it and this leg (section 11).
LEG_BOXES = [(-P["cx"] + 6, -P["cx"] + 36, -P["cy"] + 6, -P["cy"] + 36), (-P["cx"] + 6, -P["cx"] + 36, P["cy"] - 36, P["cy"] - 6),
             (138.0, P["cx"], -P["cy"], -P["cy"] + 36), (P["cx"] - 30, P["cx"], P["cy"] - 30, P["cy"])]
# Overflow jar (round 6, 2026-11-25): its KF-40 joint is at the overflow slot's front end, so a zero-point module fits behind it.
# x 94 (the slot is x 90-110; the funnel's Ø38 outlet spans x 75-113). The joint plane is 2 mm higher than round 5's (z -82, was -84):
# the toggle clamp's ring (r 35.5, now reaching x 58.5) passes 2.5 mm under the module flange's tabs (x <= 64, z -70 when dropped) on
# the module's path, which is why the captive M6 heads under the tabs had to go (joints.py), and its hinge sits 2 mm in front of the
# zero-point module's plate (y -4) and 0.5 mm above the module (z -89)
# (the round overflow jar those lines placed, at (94, -46) on a KF-40 joint at z -82, was replaced by the bin on 2026-12-06: BIN above)
# Zero-point clamps (hot-swap.md §3.2a): two SCHUNK NSE-HT mini 88-20 V1 (ID 1460874, Ø88 x 20) hang from the floor on a 6061 plate and
# two posts each, pin face down at z -109; the module's two arms carry the clamping pins up into them. right: behind the jar; left: in
# front of the left-hand axis, behind the outlet plenum's KF-25 port. The pair's mid-point is (-1, 7), 7 mm from the module's axis.
# Posts: 16 x 16 6061, one M6 stud each up into a floor insert (the floor-plate hole pattern in hot-swap.md); all four stand outside the
# paths of the module flange's tabs (x +/-50..64) and of the arms' hangers on the module's way out
# 2026-12-09 (B3 built in; tensile-bars.md §3.2 "What breaks"): both modules hang 12 mm lower (pin face z -121, was -109), so B3's
# 20 mm-stroke body (its gland plate's bottom at z -86, out to x +/-66) passes 5 mm over their plates (top z -91, was -79); the frame's
# 140 mm rise leaves the room under them. D8 (2026-12-09): 44 mm lower again (pin face z -165, plate tops -135), so B3 can drop its 40 mm
# past them (its gland plate's bottom then at -126, 9 mm over the plates; the heads of its gland-plate screws at -130, 5 mm: at 39 mm
# lower they touched the left plate, robot audit of D8) and be swapped by the robot; every module's arms hang 44 mm
# deeper to reach them, and B3 has arms of its own. The right-hand inner post moves from (64, 40) to (64, 82): (64, 40) stood under the floor's new
# rebate (x +/-70, y +/-64.5) and 0.3 mm from B3's body. At (64, 82) it is behind the rebate, 2.5 mm from the overflow bin's left lobes
# (x >= 74.5 at their widest) and clear of the Z flange (x <= 48)
NSE = dict(d=88.0, h=20.0, z0=-165.0, plate_t=10.0, pin_d=20.0, pin_in=14.0, arm_t=8.0,
           right=(100.0, 40.0), left=(-102.0, -26.0),
           posts={"right": [(64.0, 82.0), (136.0, 40.0)], "left": [(-80.0, -45.0), (-138.0, -28.0)]}, post_w=16.0)
DOOR_HINGE = None   # (y, z) of the door hinge axis (parallel to X); set in build()
BRUSH_ON = False    # True while build() draws the brush cartridge instead of the blade cartridge (joints.py, automation.py read it)
_RES = None         # the docked reservoir's screw positions (joints.py)
GLANDS: dict = {}   # every O-ring gland drawn by build(): analysis/seals/seals.py checks each one (Parker squeeze, fill, stretch)

# Real parts drawn to their published dimensions (seal-parts.csv has the part numbers, prices and sources).
# Door: McMaster 1807A61 adjustable-grip draw latch, 304 SS, 800 lb: 5-1/4 in. long including the strike at the longest latching
# distance, 1-3/4 in. wide, 1-1/4 in. projection, latching distance 1-3/8 to 2-1/2 in.
LATCH_1807A61 = dict(L=133.35, W=44.45, H=31.75, body_L=80.0, rating_N=800 * 4.448)
# drawer: quarter-turn cam latch (stud in the drawer plate, receptacle in the lid); envelope from the vendor drawing
QTURN = dict(head_d=14.0, head_t=3.5, stud_d=6.0, rec_d=9.0, rec_l=12.0, label="quarter-turn latch", pn="", rating_N=0.0)
# magnetic-fluid rotary feedthrough envelope (vendor drawing): flange, housing, shafts; for the recoater screw and the roller
# Ferrotec SFL-006-NN (flange mount): 6 mm shaft, Ø28 housing, 82 mm overall with a 15 mm vacuum-side shaft, Ø52 flange with
# 6 x Ø4.5 on a 40 mm circle. It sits on a 9 mm 6061 spacer ring (FKM face O-rings both sides) so its vacuum-side shaft ends in
# the wall's bore, where the clamp coupling joins it to the ball screw. Split of the 82 mm between flange, housing and air shaft
# assumed (6 / 46 / 15) from the overall length.
FERRO = dict(flange_d=52.0, flange_t=6.0, body_d=28.0, body_l=46.0, shaft_d=6.0, air_shaft=15.0, vac_shaft=15.0, spacer=9.0,
             label="magnetic-fluid rotary feedthrough Ferrotec SFL-006-NN", pn="Ferrotec SFL-006-NN", oring="2-024")
# Ferrotec SSL-005-NN (nut mount): 5 mm shaft, Ø16 housing, M8 x 1 nose, 65.5 mm overall with a 12.5 mm vacuum-side shaft
# (nose 8 / housing 35 / air shaft 10 assumed); screws into an M8 x 1 hole in the metering base over a 2-012 FKM face O-ring.
FERRO_S = dict(body_d=16.0, body_l=35.0, nose_d=8.0, nose_l=8.0, shaft_d=5.0, air_shaft=10.0, vac_shaft=12.5,
               label="magnetic-fluid rotary feedthrough Ferrotec SSL-005-NN", pn="Ferrotec SSL-005-NN", oring="2-012")


# door draw latches (section 8): ear tip, latch bracket x span (foot) and length forward of the door, strike y span on the side faces
LATCH_POS = dict(ear_x=146.0, bracket_x=(128.0, 146.0), bracket_len=82.0, strike_y=(-100.0, -72.0))
# door balance (section 8; decisions.md item 11, decided 2026-12-05; analysis/door/door_hold.py): a torsion spring at each end of the
# hinge axis and a friction pack at the right end. Spring: 302 SS (ASTM A313) wire, mean coil diameter, body turns, axial ends; the
# preload is the wind-up at shut (set by where the fixed end's hole is clocked); the friction is set at assembly with the pack's nut.
# x spans are for the right end (the left one is the mirror image): crank on the door's end face, spring, fixed seat or housing.
DOOR_BALANCE = dict(wire_d=2.5, coil_D=30.0, body_turns=7.75, E_MPa=193e3, n_springs=2, preload_deg=12.3, friction_Nm=1.1,
                    x_crank=(124.0, 130.0), x_spring=(131.0, 155.0), x_housing=(156.0, 165.0), arbor_r=11.5, shaft_r=6.0,
                    cover_r=(17.5, 18.5), washer_r=(6.1, 11.0))


def door_spring_rate(db=None):
    """One spring's rate in N m/rad (Shigley eq. 10-51: k' = d^4 E / (10.8 D Na) per turn; axial ends add no active length)."""
    db = db or DOOR_BALANCE
    return db["wire_d"] ** 4 * db["E_MPa"] / (10.8 * db["coil_D"] * db["body_turns"]) / (2 * math.pi) / 1000.0
# reservoir pull tab (section 7): the lid's handle fin (y -30..30, z 248..258) carried forward to y -100
RES_TAB = dict(y=(-100.0, -30.0), z=(248.0, 258.0))
# lift-out wall liners (section 5): sheet thickness, side-liner y span is set in build(); z bands; back split at x = +/-0.5
LINER = dict(t=0.5, z_side=(16.0, 104.0), back_up=(48.0, 72.0), back_lo=(16.0, 32.0), back_split=0.5)
# upper inlet slot (decisions.md item 8, 2026-12-09; gas-flow.md §0 item 5): 100 x 4 mm where it leaves the back wall's inner face, at
# z 110-114 (the CFD ran 114-118, which would cut the lid O-ring's gland), above the back liners
# (z <= 72) and the recoater rail's screws (z <= 85.5). Its outer 12 mm are 6.35 mm tall, a 1/4 in. end mill's slot; the last 4 mm
# are 4 mm, a 1/8 in. end mill in two passes. The outer step runs 0.5 mm past the exit at each end (step_extra), so the 1/8 in. tool's
# shank clears the step's end walls (0.16 mm when both ended at x +/-50: machining.md 2026-12-09). Under the lid O-ring's groove (floor
# z 117.35) the step (top z 115.18) leaves 2.2 mm of metal, and the exit (top z 114) 3.35 mm. With the slot one 100 mm window, that
# ledge failed fea.py's case 1 (the lid's whole load on the top land: 98.8 MPa at the slot's end, Goodman 1.5 against 2), so it is cut
# as three windows that leave two ribs at x +/-17 (ribs, rib_w: 5 mm wide through the exit, 4 through the step, whose windows run
# step_extra past the exit's at every end), which put case 1 back to 53.8 MPa where it was without the slot (decisions.md, What the
# 2026-12-09 changes moved; analysis/fea/ledge_check.py). A 316L plenum on the wall's outer face feeds it, through a riser from the inlet
# plenum's top with a throttling valve that sets its share (30-40 L/min of the 180-250). The riser stands at x -24, midway between
# the inlet plenum's top screws at x -40 and -8 (z 34) and clear of the rail-hole plug screws at x -50 and 10 (z 82): at x 40 (the
# first try) it sat on a plenum screw's head, and at x 16 (the second) it and its valve stood in the x 10 plug screw's driver path
# (operations.py A2, 2026-12-09). The valve's ends are face-seal unions, so it goes in and out sideways between the fixed stubs
UPPER_SLOT = dict(half=50.0, z=(110.0, 114.0), step_h=6.35, exit_depth=4.0, step_extra=0.5, ribs=(-17.0, 17.0), rib_w=5.0,
                  riser=dict(x=-24.0, y=127.0, od=12.7, wall=0.89, valve_z=(52.0, 82.0), gland_od=19.0, gap=0.5))

# --------------------------------------------------------------------------------------------
# Geometry helpers
# --------------------------------------------------------------------------------------------
def box(x0, x1, y0, y1, z0, z1):
    return cq.Solid.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0))


def rbox(x0, x1, y0, y1, z0, z1, r=3.0, edges="|Z"):
    w = cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0, centered=False)
    if r > 0:
        w = w.edges(edges).fillet(r)
    return w.val().translate(V(x0, y0, z0))


_AX = {"x": V(1, 0, 0), "y": V(0, 1, 0), "z": V(0, 0, 1), "-x": V(-1, 0, 0), "-y": V(0, -1, 0), "-z": V(0, 0, -1)}


def upper_slot_tool(iy, cy, grow=0.0, ribs=True):
    """the upper inlet slot through the back wall (UPPER_SLOT, frame op FR-14): stadiums 6.35 tall from the outer face to 4 mm
    short of the inner face, then 4 tall through it, as three windows that leave the two ribs (UPPER_SLOT ribs, rib_w; the step's
    windows run step_extra past the exit's at every end). grow > 0 gives the plenum flange's opening (the outer step, grown);
    ribs=False, one window (the plenum flange's opening)."""
    U = UPPER_SLOT
    zc = sum(U["z"]) / 2
    def stadium(h_, y0, y1, x0, x1):
        r_ = h_ / 2 + grow
        a, b = x0 + h_ / 2, x1 - h_ / 2
        return cq.Solid.makeBox(b - a, y1 - y0, 2 * r_, V(a, y0, zc - r_)).fuse(
            cq.Solid.makeCylinder(r_, y1 - y0, V(a, y0, zc), V(0, 1, 0))).fuse(cq.Solid.makeCylinder(r_, y1 - y0, V(b, y0, zc), V(0, 1, 0))).clean()
    def windows(extra):
        e = [-U["half"] - extra]
        for xc in (sorted(U["ribs"]) if ribs else ()):
            e += [xc - U["rib_w"] / 2 + extra, xc + U["rib_w"] / 2 - extra]
        e.append(U["half"] + extra)
        return list(zip(e[0::2], e[1::2]))
    yi = iy + U["exit_depth"]
    cuts = [stadium(U["z"][1] - U["z"][0], iy - 1.0, yi + 0.01, x0, x1) for x0, x1 in windows(0.0)]
    cuts += [stadium(U["step_h"], yi, cy + 1.0, x0, x1) for x0, x1 in windows(U["step_extra"])]
    out = cuts[0]
    for c_ in cuts[1:]:
        out = out.fuse(c_)
    return out.clean()


def cyl(r, p0, axis, length):
    d = _AX[axis] if isinstance(axis, str) else V(*axis).normalized()
    return cq.Solid.makeCylinder(r, length, V(*p0), d)


def tube(ro, ri, p0, axis, length):
    return cyl(ro, p0, axis, length).cut(cyl(ri, p0, axis, length))


def comp(shapes):
    return cq.Compound.makeCompound([s for s in shapes if s is not None])


def fuse(shapes):
    s = [x for x in shapes if x is not None]
    out = s[0]
    for x in s[1:]:
        out = out.fuse(x)
    return out.clean()


def place(shape, origin, xdir, normal):
    return shape.moved(cq.Location(cq.Plane(origin=V(*origin), xDir=V(*xdir), normal=V(*normal))))


def polyline_pipe(points, r, n=10):
    """Hose or cable through a Catmull-Rom-smoothed polyline: cylinders joined by spheres."""
    pts = [V(*p) for p in points]
    if len(pts) > 2:
        ext = [pts[0] + (pts[0] - pts[1])] + pts + [pts[-1] + (pts[-1] - pts[-2])]
        sm = []
        for i in range(1, len(ext) - 2):
            p0, p1, p2, p3 = ext[i - 1], ext[i], ext[i + 1], ext[i + 2]
            for k in range(n):
                t = k / n
                t2, t3 = t * t, t * t * t
                sm.append(p0 * (-0.5 * t3 + t2 - 0.5 * t) + p1 * (1.5 * t3 - 2.5 * t2 + 1)
                          + p2 * (-1.5 * t3 + 2 * t2 + 0.5 * t) + p3 * (0.5 * t3 - 0.5 * t2))
        sm.append(pts[-1])
        pts = sm
    solids = []
    for a, b in zip(pts[:-1], pts[1:]):
        d = b - a
        if d.Length < 1e-6:
            continue
        solids.append(cq.Solid.makeCylinder(r, d.Length, a, d.normalized()))
    for p in pts[1:-1]:
        solids.append(cq.Solid.makeSphere(r, p, V(0, 0, 1), -90, 90, 360))
    return comp(solids)


# The process fiber (round 9 of the robot-build video, 2026-11-27): IPG's spec sheet gives the delivery cable a 70 mm minimum
# bend radius (quotes/ipg-ylr-500-u3-sm-ac.md); the old route was a smoothed polyline that ran through the laser's chassis and
# the rack's right post. It now leaves the laser's rear panel (the U3 drawing gives the cabinet, not the fiber's exit), turns
# back behind it (R 75), runs forward and up in the 45 mm slot between the units and the rack's right side panel, and makes
# its last bend (R 77) through grommeted holes in that panel and the guard's left wall into the collimator's strain relief.
# All bends 75-77 mm. The 5 m fiber's excess would be coiled in the rack (not drawn).
# z: the fiber's exit on the laser's rear panel, 182 mm over the tray (z -30 before the frame rose 140 mm on 2026-12-09); the vertical run in
# the rack's slot is 140 mm longer
FIBER = dict(y_rear=236.0, z=Z_TRAY + 182.0, R=75.0, R_last=77.0, boot=40.0, r=5.0, hole_r=8.0)


def fiber_path(xe, yC, bz):
    """The fiber's centre line, laser to collimator: [(kind, points)] with "line" (a, b) and "arc" (a, mid, b) pieces."""
    R, Re, zf, yr = FIBER["R"], FIBER["R_last"], FIBER["z"], FIBER["y_rear"]
    xs = xe - Re                                           # the vertical run in the rack's right slot
    x0 = xs - 2 * R                                        # the exit on the laser's rear panel
    y1 = yr + FIBER["boot"]
    yb = yC + R
    s = math.sqrt(0.5)
    return [("line", (x0, yr, zf), (x0, y1, zf)),
            ("arc", (x0, y1, zf), (x0 + R, y1 + R, zf), (xs, y1, zf)),
            ("line", (xs, y1, zf), (xs, yb, zf)),
            ("arc", (xs, yb, zf), (xs, yb - R * s, zf + R - R * s), (xs, yC, zf + R)),
            ("line", (xs, yC, zf + R), (xs, yC, bz - Re)),
            ("arc", (xs, yC, bz - Re), (xs + Re - Re * s, yC, bz - Re + Re * s), (xe, yC, bz))]


def fiber_end():
    """The collimator's back end (its strain relief), where the fiber goes in: (x, y, z), as section 9 places it (the dichroic
    at x -155, its 41.9 mm cage cube, the collimator 5 mm off it and 206 mm long with its relief, on the line 120 mm behind the
    galvo's input axis)."""
    return -155.0 - 41.9 / 2 - 5.0 - 206.0, P["beam_y"] + 120.0, P["beam_z"]


def fiber_z_at(x, xe, bz):
    """Where the fiber's last bend (centre (xe, bz - R_last)) crosses the plane at x: its z (for the pass-through holes)."""
    Re = FIBER["R_last"]
    return bz - Re + math.sqrt(max(Re * Re - (x - xe) ** 2, 0.0))


def fiber_pipe(xe, yC, bz):
    """The armoured cable (Ø10 as drawn) swept along fiber_path, with a Ø20 x 40 strain-relief boot at the laser."""
    edges = []
    for kind, *p in fiber_path(xe, yC, bz):
        edges.append(cq.Edge.makeLine(V(*p[0]), V(*p[1])) if kind == "line" else cq.Edge.makeThreePointArc(V(*p[0]), V(*p[1]), V(*p[2])))
    path = cq.Wire.assembleEdges(edges)
    a, b = fiber_path(xe, yC, bz)[0][1:]
    prof = cq.Wire.makeCircle(FIBER["r"], V(*a), (V(*b) - V(*a)).normalized())
    cable = cq.Solid.sweep(prof, [], path, makeSolid=True, isFrenet=False, transitionMode="right")
    boot = cyl(10.0, a, "y", FIBER["boot"])
    return comp([cable, boot])


RAIL_HOLES = dict(first=20.0, pitch=60.0, d=4.5, cb_d=7.5, cb_h=5.3)   # McMaster 6709K33: M4, 60 mm c-c, 20 mm from the end


def rail_hole_x(L):
    return [RAIL_HOLES["first"] + k * RAIL_HOLES["pitch"] for k in range(int((L - RAIL_HOLES["first"]) // RAIL_HOLES["pitch"]) + 1)]


def guide_rail(L, w, h):
    """15 mm profile rail along local +x 0..L, centred in y, base on z = 0, with its M4 counterbored holes."""
    r = cq.Workplane("XY").box(L, w, h, centered=(False, True, False)).edges("|X and >Z").chamfer(0.8).val()
    for x in rail_hole_x(L):
        r = r.cut(cyl(RAIL_HOLES["d"] / 2, (x, 0, -1), "z", h + 2)).cut(cyl(RAIL_HOLES["cb_d"] / 2, (x, 0, h - RAIL_HOLES["cb_h"]), "z", RAIL_HOLES["cb_h"] + 1))
    return r


def guide_carriage(cl, cw, H, clear, w_rail, h_rail):
    body = cq.Workplane("XY").box(cl, cw, H - clear, centered=(True, True, False)).edges("|X").fillet(1.0).val()
    body = body.translate(V(0, 0, clear))
    return body.cut(box(-cl, cl, -w_rail / 2 - 0.5, w_rail / 2 + 0.5, 0, h_rail + 0.5))


def ball_screw(L, d, j_d=8.0, j_l=30.0):
    return fuse([cyl(j_d / 2, (0, 0, 0), "x", j_l), cyl(d / 2, (j_l, 0, 0), "x", L - 2 * j_l),
                 cyl(j_d / 2, (L - j_l, 0, 0), "x", j_l)])


def ball_nut(d, body_d=24.0, body_l=40.0, fl_d=40.0, fl_t=10.0, flats=None):
    """Nut on local x, flange at the -x end, bore = screw diameter (contact, not interference)."""
    body = tube(body_d / 2, d / 2, (-body_l / 2 + fl_t, 0, 0), "x", body_l - fl_t)
    fl = tube(fl_d / 2, d / 2, (-body_l / 2, 0, 0), "x", fl_t)
    if flats:
        fl = fl.cut(box(-body_l, body_l, flats, fl_d, -fl_d, fl_d)).cut(box(-body_l, body_l, -fl_d, -flats, -fl_d, fl_d))
    return fuse([body, fl])


def servo_nema23(length=100.0, shaft_l=22.0):
    """ClearPath-style NEMA 23 servo: mount face at local z = 0, body toward -z, shaft +z."""
    sq = 57.15
    body = cq.Workplane("XY").box(sq, sq, length, centered=(True, True, False)).edges("|Z").chamfer(4).val()
    body = body.translate(V(0, 0, -length))
    pilot = cyl(19.05, (0, 0, 0), "z", 1.6)
    shaft = cyl(9.525 / 2, (0, 0, 1.6), "z", shaft_l)
    return fuse([body, pilot, shaft])


def stepper_nema17(length=40.0):
    sq = 42.3
    body = cq.Workplane("XY").box(sq, sq, length, centered=(True, True, False)).edges("|Z").chamfer(3.5).val()
    return fuse([body.translate(V(0, 0, -length)), cyl(11, (0, 0, 0), "z", 2)])


KF = {16: (30.0, 17.2), 25: (40.0, 25.4), 40: (55.0, 41.3), 50: (75.0, 52.0)}


def kf_stub(size, stub=20.0, wall=1.6):
    """Flange face at local z = 0, tube toward -z, hollow."""
    fo, to = KF[size]
    fl = cq.Workplane("XY").circle(fo / 2).extrude(-5.5).faces("<Z").chamfer(2.0).val()
    t = cyl(to / 2, (0, 0, -stub), "z", stub - 5.5)
    return fuse([fl, t]).cut(cyl(to / 2 - wall, (0, 0, -stub - 1), "z", stub + 2))


def kf_clamp(size):
    fo, _ = KF[size]
    return fuse([tube(fo / 2 + 7, fo / 2 + 0.5, (0, 0, -6), "z", 12), box(fo / 2 + 6, fo / 2 + 20, -5, 5, -4, 4)])


def shcs_head(p, axis="z", d=8.5, k=5.0):
    return cyl(d / 2, p, axis, k).cut(cyl(2.0, p, axis, k + 0.01).translate(_AX[axis] * (k - 2.5)))


def ring_loop(axis, c, half_in, width, depth_range, r_in):
    """Rounded-rectangle annulus (a face gland or the O-ring in it). axis: the face normal 'x', 'y' or 'z'; c: centre (3-tuple);
    half_in: half-sizes of the inner wall along the two in-plane axes (in x, y, z order skipping `axis`); depth_range: (a0, a1)
    along `axis`; r_in: inner corner radius."""
    a0, a1 = depth_range
    ax = {"x": 0, "y": 1, "z": 2}[axis]
    other = [k for k in range(3) if k != ax]
    def rr(h0, h1, r):
        lo, hi = [0.0] * 3, [0.0] * 3
        lo[ax], hi[ax] = a0, a1
        for k, hh in zip(other, (h0, h1)):
            lo[k], hi[k] = c[k] - hh, c[k] + hh
        return rbox(lo[0], hi[0], lo[1], hi[1], lo[2], hi[2], r, "|" + "XYZ"[ax])
    return rr(half_in[0] + width, half_in[1] + width, r_in + width).cut(rr(half_in[0], half_in[1], r_in))


def loop_perimeter(half_in, r_in):
    """Perimeter of a rounded rectangle with these half-sizes and corner radius (the groove's inner wall)."""
    return 4 * (half_in[0] + half_in[1]) - (8 - 2 * math.pi) * r_in


def fit_loop(hi, r_in, grow_max=3.0, shrink_max=1.0):
    """Lengthen (or shorten) a loop's longer side so that a standard AS568 1.78 mm ring sits on the groove's inner wall at ~2 %
    stretch. Returns (half-sizes, (dash, ID, stretch))."""
    base = loop_perimeter(hi, r_in)
    k = 0 if hi[0] >= hi[1] else 1
    best = None
    for dash, (d, c) in MP.AS568.items():
        if not dash.startswith("2-0") or abs(c - 1.78) > 0.05:
            continue
        delta = (1.02 * math.pi * d - base) / 4.0
        if -shrink_max <= delta <= grow_max and (best is None or abs(delta) < abs(best[1])):
            best = (dash, delta)
    if best is None:
        return tuple(hi), MP.pick_ring(base)
    h2 = list(hi)
    h2[k] += best[1]
    return tuple(h2), MP.pick_ring(loop_perimeter(h2, r_in))


def dovetail_loop(origin, normal, xdir, w_in, h_in, r_in, width=2.3, depth=1.32, deg=24.0):
    """Half-dovetail groove cut into a face: origin on the face, normal pointing out of the face. The inner wall is
    straight; the outer wall is undercut by `deg` so the groove is `width` wide at its bottom and narrower at the face, which
    keeps the cord in the groove when the closure opens (Parker ORD 5700, half-dovetail glands)."""
    n = V(*normal).normalized()
    pl = cq.Plane(origin=V(*origin) - n * depth, xDir=V(*xdir), normal=n)
    outer = (cq.Workplane(pl).sketch().rect(w_in + 2 * width, h_in + 2 * width).vertices().fillet(r_in + width).finalize()
             .extrude(depth + 0.01, taper=deg).val())
    pl2 = cq.Plane(origin=V(*origin) - n * (depth + 0.02), xDir=V(*xdir), normal=n)
    inner = cq.Workplane(pl2).sketch().rect(w_in, h_in).vertices().fillet(r_in).finalize().extrude(depth + 0.1).val()
    return outer.cut(inner)


def tslot20(p0, axis, L):
    """20 mm T-slot (simplified: square with four slot grooves)."""
    s = cq.Workplane("XY").rect(20, 20).extrude(L)
    for dx, dy in ((0, 10), (0, -10), (10, 0), (-10, 0)):
        s = s.cut(cq.Workplane("XY").center(dx, dy).rect(6 if dx == 0 else 4, 4 if dx == 0 else 6).extrude(L))
    s = s.val()
    if axis == "x":
        s = s.rotate(V(0, 0, 0), V(0, 1, 0), 90)
    elif axis == "y":
        s = s.rotate(V(0, 0, 0), V(1, 0, 0), -90)
    return s.translate(V(*p0))


# --------------------------------------------------------------------------------------------
# Chamber body (chamber-construction.md): a through-frame cut from 5-1/2 in. 6061-T651 plate and a bolted 20 mm floor plate, in
# place of the block with a 120 mm deep pocket. The core comes out as one slug (waterjet or bandsaw), the walls are finished
# from the top and from the bottom with a 3/4 in. end mill at 63 mm stick-out (3.3:1), and nothing needs a long or special
# tool. The walls hang 3.9 mm below the floor-joint plane (z = 0) as a skirt round a 4 mm pad on the floor plate, so every
# seal on an outer face (inlet plenum, through-beam heads, door) lands on the frame and none crosses the joint. The floor
# O-ring sits in the pad's top face 1.5 mm outside the walls' inner faces, so the only crevice at the floor is that 1.5 mm
# hairline, clamped metal to metal.
# --------------------------------------------------------------------------------------------
FRAME = dict(
    r_in=10.0,                  # inner vertical corners: 3/4 in. end mill (R9.5), 63 mm stick-out, half the height from each side
    skirt=3.9,                  # frame bottom at z = -3.9, 0.1 mm above the floor plate's edge band: the screws clamp the O-ring face
    rebate=8.0,                 # the skirt starts 8 mm outside the inner faces (rebate 8 x 3.9, milled from the bottom)
    pad=4.0, pad_clear=0.25,    # floor plate: 4 mm pad inside the skirt, 0.25 mm clear per side
    gland_t=1.5,                # floor O-ring groove's inner wall 1.5 mm outside the inner faces (3.53 mm cord, 2.65 x 4.6 like the lid)
    bolt_t=12.0,                # floor screws on the skirt's centre line, 12 mm outside the inner faces
    notch=8.0,                  # screw heads sit in 8 mm deep U-notches in the plate's underside, open to its edge
    door_r=6.5, slot_r=3.9,     # door-opening corners (1/2 in. end mill); round ends of the 8 mm inlet and outlet slots
    blank_in=(15.0, 9.5, 5.5),  # saw-cut frame blank, 5-1/2 in. 6061-T651 plate (in.): 1 in. end tabs (x) for setup 1's toe clamps, sawn off
                                # after it; 5 in. plate is +/-0.130 in.
                                # thick (OnlineMetals), so it can come in under the 123.9 mm frame; McMaster's thickest rolled plate is 4 in.
    floor_blank_in=(15.0, 9.5, 1.0),   # from a 1 in. 12 x 24 in. plate (McMaster 89155K165); end tabs as the frame's
    core_off=3.0,               # waterjet / bandsaw line, 3 mm inside the finished opening
)
CHAMBER_OPS: dict = {}          # "frame" / "floor": dict(blank=solid, ops=[(op id, label, solid removed)] in machining order, part=shape before joints.py)


# --------------------------------------------------------------------------------------------
# The machine
# --------------------------------------------------------------------------------------------
def build(include_tray=True, module="M50", reservoir=None, fasteners=True, monitoring=None, brush=None):
    """The machine with one build module (S25, M50 or L75) and one reservoir (S, M or L; default: the module's).
    monitoring=True adds the in-situ monitoring hardware (cad/monitoring_parts.py, monitoring/mechanics.md); None reads
    LPBF_MONITORING from the environment (1 = on), so scripts that call build() unchanged can include it.
    brush=True fits the brush cartridge in the recoater arm's pocket in place of the blade cartridge (BRUSH above; powder-recovery.md);
    None reads LPBF_BRUSH from the environment the same way."""
    global DOOR_HINGE, _RES, BRUSH_ON
    if brush is None:
        brush = os.environ.get("LPBF_BRUSH", "") not in ("", "0")
    BRUSH_ON = bool(brush)
    GLANDS.clear()
    MOTION["piston"]["lo"] = MP.z_p_min(module)      # each module's own bottom stop (-42; -22 for B3, -112 for the M50C)
    if MP.MODULES[module].get("shape") == "rect":     # B3: its own hand path (MODULE_PATH_B3 above)
        MOTION["module"].update(path=MODULE_PATH_B3, hi=sum(math.dist(a, b) for a, b in zip(MODULE_PATH_B3[:-1], MODULE_PATH_B3[1:])),
                                note="B3 out (by the robot since D8): the clamps' release air lets go of its pins, it drops 40 mm out of the floor port "
                                     "past the lowered clamps, 1 mm to +x, forward under the chamber, up over the guard sill and out")
    else:
        MOTION["module"].update(_MODULE_MOTION_ROUND)
    parts: list[Part] = []
    F = MP.FACE_1P78
    sae4 = dict(thread_d=11.11, depth=11.5, csk_d=12.9, csk_depth=1.6, drill_d=4.0)   # SAE J1926-1 / MS16142 size -4 port (7/16-20 UNF)

    def sae_port(shape, p0, axis, wall):
        """SAE J1926 straight-thread O-ring-boss port (-4): thread drawn at its major diameter, 12 deg O-ring chamfer, then a Ø4 drilling."""
        d = _AX[axis]
        shape = shape.cut(cyl(sae4["thread_d"] / 2, p0, axis, sae4["depth"]))
        shape = shape.cut(cq.Solid.makeCone(sae4["csk_d"] / 2, sae4["thread_d"] / 2, sae4["csk_depth"], V(*p0) - d * 0.01, d))
        return shape.cut(cyl(sae4["drill_d"] / 2, tuple(V(*p0) + d * (sae4["depth"] - 0.1)), axis, wall - sae4["depth"] + 1.2))

    def add(name, shape, color, step, explode=(0, 0, 0), **kw):
        parts.append(Part(name, shape, color, step, tuple(float(e) for e in explode), **kw))

    ix, iy, iz = P["ix"], P["iy"], P["ch_z"]
    cx, cy = P["cx"], P["cy"]
    fl = P["floor"]
    lz0, lz1 = P["lid_z0"], P["lid_z1"]
    zb0, zb1 = P["z_base0"], P["z_base1"]
    reservoir = reservoir or MP.MODULES[module]["reservoir"]

    # ===================== 1. Tray, base plates, feet =====================
    if include_tray:
        ox, oy = TRAY["outer"][0] / 2, TRAY["outer"][1] / 2
        inx, iny = TRAY["inner"][0] / 2, TRAY["inner"][1] / 2
        tr = box(-ox, ox, -oy, oy, Z_TRAY - TRAY["t"], Z_TRAY)
        rim = box(-ox, ox, -oy, oy, Z_TRAY, Z_TRAY + TRAY["rim"]).cut(box(-inx, inx, -iny, iny, Z_TRAY - 1, Z_TRAY + TRAY["rim"] + 1))
        add("VLM tray 2450 x 864 mm (context)", fuse([tr, rim]), C["tray"], 1, (0, 0, -200), mat="steel", mass_kg=0.0, module="tray", tags=("context",))
    bases = {"rack": (-990.0, -430.0, -300.0, 300.0), "process": (-420.0, 310.0, -265.0, 215.0), "gas": (400.0, 990.0, -250.0, 300.0)}
    for mod, (x0, x1, y0, y1) in bases.items():
        if mod == "rack":
            continue   # the rack stands on its own frame
        bp = box(x0, x1, y0, y1, zb0, zb1)
        if mod == "process":     # window for the Z stage: arm, actuator and folded servo hang through it toward the tray
            bp = bp.cut(fuse([rbox(-45, 100, -32, 114, zb0 - 1, zb1 + 1, 8), box(-56, 56, y0 - 1, 0, zb0 - 1, zb1 + 1)]))   # + slot for the module's rod end
            # round 6 (2026-11-25): the Z servo folds to the back of the actuator (modules_low.ZSERVO), so the window reaches back to y 166
            bp = bp.cut(rbox(-57.0, 34.0, 96.0, 166.0, zb0 - 1, zb1 + 1, 8))
        add(f"Base plate, {mod} module (MIC-6, 15 mm)", bp, C["alu"], 1, (0, 0, -150), mat="mic6", module=mod, bom="F4")
        feet = []
        for x in (x0 + 30, x1 - 30):
            for y in (y0 + 30, y1 - 30):
                z0 = Z_TRAY
                hexa = cq.Workplane("XY").polygon(6, 12.0 / math.cos(math.pi / 6)).extrude(4.0).val().translate(V(x, y, z0 + 16.0))
                feet += [fuse([cyl(FOOT["base_d"] / 2, (x, y, z0), "z", 7.62),
                               cq.Solid.makeCone(12.5, 8.05, 2.4, V(x, y, z0 + 7.62), V(0, 0, 1)),
                               cyl(7.62, (x, y, z0 + 10.0), "z", 5.11), cyl(5.5, (x, y, z0 + 15.1), "z", 1.0), hexa,
                               cyl(4.0, (x, y, z0 + FOOT["body"]), "z", FOOT["stem"])])]
        add(f"Leveling mounts, {mod} module (McMaster 5537T983: Ø25 base, M8 stem threaded up through the plate)", comp(feet), C["anod"], 1, (0, 0, -200),
            mat="steel", module=mod, bom="F3", mcm="5537T983")

    # ===================== 2. Rack module =====================
    rx0, rx1, ry0, ry1 = bases["rack"]
    # 12U (was 11U, 515): a 4U control drawer (electrical.md §12, cad/electrical.py). 580 mm (was 560, round 9 of the robot-build
    # video, 2026-11-27): the top rails stand over the 12th U, not in it; at 560 the 4U drawer's top 17 mm ran through the front
    # top rail as it slid in (the frame audit's "DIN drawer in the rack posts")
    rz0, rz1 = Z_TRAY, Z_TRAY + 25.0 + 12 * 44.45 + 1.6 + 20.0
    posts = []
    for x in (rx0, rx1 - 25):
        for y in (ry0, ry1 - 25):
            posts.append(box(x, x + 25, y, y + 25, rz0 + 20, rz1 - 20))
    for z in (rz0 + 0, rz1 - 20):
        posts += [box(rx0, rx1, ry0, ry0 + 25, z, z + 20), box(rx0, rx1, ry1 - 25, ry1, z, z + 20),
                  box(rx0, rx0 + 25, ry0 + 25, ry1 - 25, z, z + 20), box(rx1 - 25, rx1, ry0 + 25, ry1 - 25, z, z + 20)]
    add("19 in. rack frame (12U, 580 mm tall)", comp(posts), C["rack"], 2, (0, 0, 0), mat="steel", mass_kg=22.0, module="rack", bom="S9")
    ux0, ux1 = (rx0 + rx1) / 2 - 241.3, (rx0 + rx1) / 2 + 241.3      # 19 in. front panel width
    u = 44.45
    zr = rz0 + 25.0
    units = [("UPS (Eaton 5PX1500RTG2, 2U)", 2, C["black"], 23.0, "C6"), ("Fiber laser source, 500 W single-mode, IPG YLR-500-U3-SM-AC (4U)", 4, C["white"], 40.0, "L1"),
             ("Scan + laser controller PC (2U)", 2, C["anod"], 8.0, "C1"), ("DIN-rail drawer: 24 V supply, safety relay, ClearCore, Pi 5 (4U: the safety controller stands 129 mm off its rail)", 4, C["din"], 9.0, "C3")]
    for nm, nu, col, m, b in units:
        bx = box(ux0 + 18, ux1 - 18, ry0 + 30, ry1 - 40, zr + 1, zr + nu * u - 1)
        face = box(ux0, ux1, ry0 + 26, ry0 + 30, zr + 1, zr + nu * u - 1)
        shp = comp([bx, face])
        if b == "L1":        # real chassis: 4U, 506 deep, handles 51 mm proud (vendor_parts.ipg_ylr500_u3)
            shp = VP.ipg_ylr500_u3().translate(V((rx0 + rx1) / 2, ry0 + 30, zr + 0.5))
        elif b == "C6":      # Eaton 5PX1500RTG2 (vendor_parts.eaton_5px1500rtg2)
            shp = VP.eaton_5px1500rtg2().translate(V((rx0 + rx1) / 2, ry0 + 30, zr + 1))
        add(nm, shp, col, 2, (0, -400, 0), mat="misc", mass_kg=m, module="rack", bom=b)
        zr += nu * u
    xf_, yf_, zf_ = fiber_end()                            # the process fiber passes the right panel through a grommeted hole
    hole_ = cyl(FIBER["hole_r"], (rx1 - 1.0, yf_, fiber_z_at(rx1 + 1.0, xf_, zf_)), "x", 4.0)
    add("Rack side panels (vented)", comp([box(rx0 - 2, rx0, ry0, ry1, rz0 + 20, rz1), box(rx1, rx1 + 2, ry0, ry1, rz0 + 20, rz1).cut(hole_)]), C["panel"], 2, (0, 0, 0), mat="al6061", module="rack", opacity=0.35, bom="S9")

    # ===================== 3. Chamber legs and Z stage =====================
    zf = -fl
    # the front-right leg moved back to the right side (2026-11-23, robot-ops.md patch request 6): at x 120-150, y -105 to -75 it stood in
    # the overflow jar's lane to the front. It is 28 x 30 at x 128-156, y 26-56: behind the jar's sensor, 2.7 mm outside the KF-40 toggle
    # clamp's ring, and 2 mm clear of the U-notches of the floor-plate screws at (148, 20) and (148, 62), so those stay reachable.
    # joints.py and analysis/fea/fea.py read LEG_BOXES.
    legs = [box(x0, x1, y0, y1, zb1, zf) for x0, x1, y0, y1 in LEG_BOXES]
    add("Chamber legs (6061, 30 x 30; the right-hand one 28 x 30, at the side)", comp(legs), C["alu_dark"], 3, (0, 0, -120), mat="al6061", bom="G1")
    ML.add_zstage(sys.modules[__name__], add, 3)
    az1 = ML.zstage_span()[1]          # the KR2602A-0160's top end (2026-12-09; was the 99 mm envelope's)
    zsx, zsy = ML.ZSERVO["x"], ML.ZSERVO["y"]
    for p_ in parts:         # real Teknic CPM-SDSK-2311S in place of modules_low's generic NEMA 23 (same mount point)
        if p_.name.startswith("Z servo (ClearPath-SD"):
            # round 6: behind the actuator, connector block toward -x (local +y on the y-pointing frame), clear of the hose run at y 178
            p_.shape = place(VP.clearpath_sd_231x(18.0, connector="+y"), (zsx, zsy, az1), (0, 1, 0), (0, 0, 1))
            p_.mass_kg = 0.6

    # ===================== 4. Heated build module, overflow =====================
    ML.add_build_module(sys.modules[__name__], add, module, 4)
    if MP.MODULES[module]["shape"] == "round":       # B3's own body fills the 119 x 100 port; the round modules seal in the insert
        ML.add_port_insert(sys.modules[__name__], add, 4)
    # Overflow bin (BIN above; decisions.md items 9 and 10; powder-recovery.md). Clamped position drawn: flange on the floor's underside.
    B = BIN
    bx0, bx1, by0, by1, bw = B["x0"], B["x1"], B["y0"], B["y1"], B["wall"]
    zb_back, zb_front = zf - B["depth"], zf - B["depth_front"]            # inside bottoms: -72 over the zero-point plate, -97 in front of it
    shell = fuse([box(bx0 - bw, bx1 + bw, by0 - bw, by1 + bw, zb_back - bw, zf),
                  box(bx0 - bw, bx1 + bw, by0 - bw, B["y_step"], zb_front - bw, zf)])
    cavity = fuse([box(bx0, bx1, by0, by1, zb_back, zf + 1.0), box(bx0, bx1, by0, B["y_step"] - bw, zb_front, zf + 1.0)])
    fw = B["flange_w"]
    flange = box(bx0 - fw, bx1 + fw, by0 - fw, by1 + fw, zf - B["flange_t"], zf)
    # the two rails are Nitronic 60 (UNS S21800) flat, 9 x 4, welded to the 316L walls: the lobes' line contact (380-490 MPa,
    # analysis/mech/overflow_bin.py) is above annealed 316L's yield, and 316L sliding on the 303 shafts would gall
    rz0, rz1 = B["rail_z"]
    rails = [box(bx0 - bw - B["rail_w"], bx0 - bw, by0 - bw, by1 - 2.0, rz0, rz1), box(bx1 + bw, bx1 + bw + B["rail_w"], by0 - bw, by1 - 2.0, rz0, rz1)]
    binb = fuse([shell, flange] + rails).cut(cavity)
    hi_b = ((bx1 - bx0) / 2 + 1.5, (by1 - by0) / 2 + 1.5)                 # groove's inner wall 1.5 mm outside the mouth
    c_b = ((bx0 + bx1) / 2, (by0 + by1) / 2, 0.0)
    gw_b = B["groove_w"]
    binb = binb.cut(ring_loop("z", c_b, hi_b, gw_b, (zf - F["depth"], zf + 0.01), 1.5))
    B["vol_cm3"] = round(((bx1 - bx0) * (by1 - by0) * B["depth"] + (bx1 - bx0) * (B["y_step"] - bw - by0) * (B["depth_front"] - B["depth"])) / 1000.0, 0)
    add(f"Overflow bin (316L, 1.5 mm, welded: {bx1 - bx0:.0f} x {by1 - by0:.0f} mm mouth under the slot, {B['depth']:.0f} mm deep, {B['depth_front']:.0f} mm in front; "
        f"~{B['vol_cm3']:.0f} cm3; face O-ring in its flange, a Nitronic 60 lift rail on each long wall)", binb, C["ss"], 4, (0, 0, -260), group="bin", mat="ss316l", bom="M4", section=True)
    pk = MP.pick_ring(loop_perimeter(hi_b, 1.5))
    add(f"Overflow bin O-ring (FKM 75A {pk[0]}, face seal on the floor's underside)", ring_loop("z", c_b, hi_b, gw_b - 0.3, (zf - F["depth"], zf), 1.5),
        C["black"], 4, (0, 0, -260), group="bin", mat="fkm", bom="M4")
    GLANDS["overflow_bin"] = dict(kind="face", ring=pk[0], cs=1.78, depth=F["depth"], width=gw_b, inner_perimeter=loop_perimeter(hi_b, 1.5), groove_mat="ss",
                                  T=50.0, closure="overflow bin (316L) on the floor's underside (6061), lifted by four cam lobes")
    # two cam shafts (17-4 PH H1025, Ø5) along y under the rails. Each runs in C-shaped bores in its brackets' feet (the foot
    # wraps 1 mm above the shaft's center, so the shaft goes in from the front along its axis and cannot lift out; the dropped
    # rail passes 2.5 mm over the feet). The lobes are threaded on between the brackets as the shaft goes in, each fixed by an
    # M3 set screw on a flat; an E-clip behind the back lobe is the rail's stop
    zs_c, rs_c = B["shaft_z"], B["shaft_d"] / 2
    sy0, sy1 = B["shaft_y"]
    sy0r = B["shaft_y_right"]
    cy0_, cy1_, cd_ = B["collar"]
    sxl, sxr = B["shaft_x"]
    add(f"Overflow bin cam shafts (2 x 17-4 PH H1025, Ø5: the left one {sy1 - sy0:.0f} long, the right one {sy1 - sy0r:.0f}; the dropped bin slides out over them)",
        comp([cyl(rs_c, (sxl, sy0, zs_c), "y", sy1 - sy0), cyl(rs_c, (sxr, sy0r, zs_c), "y", sy1 - sy0r)]), C["ss"], 4, (0, -120, -200), mat="ss304", bom="M4")
    add("Overflow bin shaft retaining rings (2 x E-style, DIN 6799-4, behind the rails' back ends: the bin's stop)",
        comp([cyl(cd_ / 2, (sx, cy0_, zs_c), "y", cy1_ - cy0_) for sx in B["shaft_x"]]), C["steel"], 4, (0, -120, -200), mat="steel", bom="M4")
    # a crank on each shaft's front end, drawn clamped (arm pointing in, toward the bin's lane): a 15 mm arm and a pin forward
    # from it, with a revolving grip. Each is turned about its own shaft (groups bincrankl and bincrank, kind ry)
    K = B["crank"]
    for side, sx_, ye_, sg_, grp_ in (("left", sxl, sy0, 1.0, "bincrankl"), ("right", sxr, sy0r, -1.0, "bincrank")):
        xk = sx_ + sg_ * K["r"]
        # a plain fuse: fuse()'s clean() (UnifySameDomain) left the left crank an invalid solid of 184 mm3 (the right one is 655)
        crank = cyl(rs_c, (min(xk, sx_), ye_ + rs_c, zs_c), "x", K["r"]).fuse(cyl(rs_c, (xk, ye_ - K["pin_l"], zs_c), "y", K["pin_l"] + 2 * rs_c))
        add(f"Overflow bin cam crank, {side} (17-4 PH, Ø5: a {K['r']:.0f} mm arm and a {K['pin_l']:.0f} mm pin welded to the {side} shaft's front end; arm in = clamped, "
            "half a turn through the bottom to arm out = released)", crank, C["red"] if "red" in C else C["ss"], 4, (0, -120, -200), group=grp_, mat="ss304", bom="M4")
        yg0 = ye_ - K["pin_l"] + 0.5
        add(f"Overflow bin crank grip, {side} (acetal, Ø{K['grip_d']:.0f} x {K['grip_l']:.0f}, turns on the crank's pin; kept by a push-on ring)",
            cyl(K["grip_d"] / 2, (xk, yg0, zs_c), "y", K["grip_l"]).cut(cyl(rs_c + 0.1, (xk, yg0 - 1.0, zs_c), "y", K["grip_l"] + 2.0)), C["black"], 4, (0, -120, -200),
            group=grp_, mat="misc", mass_kg=0.002, bom="M4")
    for tag_, (ly0, ly1) in zip(("front", "back"), B["lobes_y"]):
        add(f"Overflow bin cam lobes, {tag_} (2 x 17-4 PH, Ø{B['lobe_d']:.0f} x {ly1 - ly0:.0f}, {B['ecc']} mm off center, an M3 set screw on a flat; drawn clamped, lobes up)",
            comp([cyl(B["lobe_d"] / 2, (sx, ly0, zs_c + B["ecc"]), "y", ly1 - ly0) for sx in B["shaft_x"]]), C["steel"], 4, (0, -120, -200), group="bincam", mat="steel", bom="M4")
    brs = []
    for k, sx in enumerate(B["shaft_x"]):
        sgn = -1.0 if k == 0 else 1.0                                      # the leg stands outside the rail
        xr_ = (bx0 - bw - B["rail_w"]) if k == 0 else (bx1 + bw + B["rail_w"])
        lg_gap, lg_w = B["leg"][k]                                         # left: 7 mm, 1.5 mm outside the rail; right: 9 mm, 2 mm outside
        xl0, xl1 = sorted((xr_ + sgn * lg_gap, xr_ + sgn * (lg_gap + lg_w)))
        xw_ = (bx0 - bw) if k == 0 else (bx1 + bw)                         # the bin's wall on this side
        xf0, xf1 = sorted((xr_ + sgn * (lg_gap + lg_w), xw_ + sgn * 1.0))  # foot under the shaft, its inner end 1 mm off the bin's wall (side guide)
        for by_0, by_1 in B["brackets_y"]:
            b_ = fuse([box(xl0, xl1, by_0, by_1, zs_c - 7.5, zf), box(xf0, xf1, by_0, by_1, zs_c - 7.5, zs_c + 1.0)])
            brs.append(b_.cut(cyl(rs_c + 0.05, (sx, by_0 - 1.0, zs_c), "y", by_1 - by_0 + 2.0)))
    add(f"Overflow bin cam brackets ({len(brs)} x 6061: a 7 mm (left) or 9 mm (right) leg under the floor, a foot with a C-shaped Ø5 bore under each shaft; shimmed at assembly)", comp(brs),
        C["alu"], 4, (0, 0, -200), mat="al6061", bom="M4")
    # the right shaft's front support: a plate on the front-right leg's front face (2 x M4 from the front, joints.py). Its low bar
    # runs in under the shaft with the same C-shaped bore and the same top as the brackets' feet; its upright stays right of the
    # rail's lane and under the door balance's spring cover (z -30.5)
    FP_ = B["front_plate"]
    lgx0, lgx1, lgy0 = LEG_BOXES[2][0], LEG_BOXES[2][1], LEG_BOXES[2][2]
    xw_r = bx1 + bw
    fp = fuse([box(xw_r + 1.0, lgx1, lgy0 - FP_["t"], lgy0, zs_c - 7.5, zs_c + 1.0), box(xw_r + B["rail_w"] + 3.0, lgx1, lgy0 - FP_["t"], lgy0, zs_c - 7.5, FP_["z_top"])])
    fp = fp.cut(cyl(rs_c + 0.05, (sxr, lgy0 - FP_["t"] - 1.0, zs_c), "y", FP_["t"] + 2.0))
    add(f"Overflow bin shaft front support (6061, {FP_['t']:.0f} mm plate on the front-right leg's front face; a C-shaped Ø5 bore under the right shaft)", fp,
        C["alu"], 4, (0, -120, 0), mat="al6061", bom="M4")
    # inductive M12, 2 mm from the right-hand rail's edge, between the two right-hand brackets: it sees the rail whether the bin is
    # clamped or dropped (present, not sealed; the pump-down's leak rate says sealed). Its 6 mm bracket is still on the front-right
    # leg's back face (2 x M4, joints.py), with a 45 mm arm back to the sensor
    ys_, zs_ = B["sensor"]
    xs0 = bx1 + bw + B["rail_w"] + 2.0
    add("Overflow-bin present sensor (inductive M12, PNP)", cyl(6.0, (xs0, ys_, zs_), "x", 30.0), C["blue"], 4, (120, 0, 0), mat="misc", mass_kg=0.02, bom="A1")
    yl = LEG_BOXES[2][3]                                                     # the front-right leg's back face, y -75
    lx0_ = LEG_BOXES[2][0]
    sb = fuse([box(lx0_, P["cx"], yl, yl + 6.0, zs_ - 12.0, zs_ + 12.0), box(lx0_, lx0_ + 6.0, yl + 6.0, ys_ + 6.0, zs_ - 8.0, zs_ + 8.0)]).cut(
        cyl(6.0, (lx0_ - 10.0, ys_, zs_), "x", 30.0))
    add("Overflow-bin sensor bracket (6061, 6 mm, on the front-right leg)", sb, C["alu"], 4, (120, 0, 0), mat="al6061", bom="A1")

    # Zero-point clamps (round 6, 2026-11-25; hot-swap.md §3.2a): two SCHUNK NSE-HT mini 88-20 V1 hang pin-face-down under a 10 mm 6061 plate
    # each, on two 16 x 16 posts up to M6 inserts in the floor; the module's arms (modules_low.zp_arms) carry the clamping pins up into them.
    # Right: (100, 33), 3.5 mm behind the jar's cup, 2.5 mm from the back-right leg, its plate cut back to y -4 so the toggle clamp's
    # hinge (z -84.5 to -71.5) passes 2 mm in front of it; the clamp's ring sits 1.5 mm above the module (z -87.5 vs -89). Left: (-102, -26),
    # 2.1 mm from the outlet plenum's KF-25 port. The posts stand clear of the module flange's tabs and the arms' hangers on the module's path.
    # 2026-12-09: B3 had no zero-point arms and its body couldn't drop past these plates, so for a B3 campaign a person unbolted both
    # assemblies and the model left them out. D8: the clamps hang 44 mm lower and B3 has arms, so they stay for every module
    zp_on = True
    N = NSE
    zn0, zn1 = N["z0"], N["z0"] + N["h"]
    zp1 = zn1 + N["plate_t"]
    pw = N["post_w"] / 2
    nses, plates, posts, fits = [], [], [], []
    for side in ("right", "left"):
        nx, ny = N[side]
        nses.append(cyl(N["d"] / 2, (nx, ny, zn0), "z", N["h"]).cut(cyl(N["pin_d"] / 2 + 0.2, (nx, ny, zn0 - 1.0), "z", N["pin_in"] + 1.5)))
        pl = [cyl(N["d"] / 2, (nx, ny, zn1), "z", N["plate_t"])]
        for qx, qy in N["posts"][side]:
            pl.append(box(qx - pw - 4, qx + pw + 4, qy - pw - 4, qy + pw + 4, zn1, zp1))
            L_ = math.hypot(qx - nx, qy - ny)
            ang = math.degrees(math.atan2(qy - ny, qx - nx))
            pl.append(box(0.0, L_, -pw - 4, pw + 4, zn1, zp1).rotate(V(0, 0, 0), V(0, 0, 1), ang).translate(V(nx, ny, 0)))
            posts.append(box(qx - pw, qx + pw, qy - pw, qy + pw, zp1, zf))
        pl = fuse(pl)
        if side == "right":      # clear of the toggle clamp's hinge (y <= -6) and of the right hanger's path (x <= 49.8)
            pl = pl.cut(box(-200, 200, -200, -4.0, zn1 - 1, zp1 + 1)).cut(box(-200, 52.0, -200, 200, zn1 - 1, zp1 + 1))
        else:                    # clear of the left hanger's path (x >= -53.7)
            pl = pl.cut(box(-56.0, 200, -200, 200, zn1 - 1, zp1 + 1))
        plates.append(pl)
        # the release-air port (M5) on the module's back side, a push-in elbow fitting standing 12 mm out of it
        fits.append(cyl(4.5, (nx, ny + N["d"] / 2, zn0 + 10.0), "y", 12.0))
    if zp_on:
        add("Zero-point clamping modules (2 x SCHUNK NSE-HT mini 88-20 V1, ID 1460874: Ø88 x 20, 0.5 kN pull, 2.5 kN turbo, opened by 6 bar, 200 C)",
            comp(nses), C["steel"], 4, (0, 0, -200), mat="steel", mass_kg=2.0, bom="B3", mcm="SCHUNK 1460874")
        add("Zero-point module plates (2 x 6061, 10 mm, each on two posts)", comp(plates), C["alu"], 4, (0, 0, -200), mat="al6061", bom="B3")
        add("Zero-point posts (4 x 6061, 16 x 16, M6 studs into floor inserts)", comp(posts), C["alu_dark"], 4, (0, 0, -200), mat="al6061", bom="B3")
    # release air: one 3/2 normally-closed 24 V valve (air on opens both modules; with the air off their springs hold the module, so a power
    # or air cut leaves it clamped) on the base plate behind the left module, a union Y and Ø4 tube to each module's port. The valve's
    # supply comes from the A3 air prep in the rack (not drawn)
    # 2026-12-09: the base plate is 140 mm lower, so the valve no longer stands on it: it stays at the same height (z -160..-128) on a
    # 6061 angle screwed to the back-left leg's inner face (x -120), with a shelf under it
    vx0, vx1, vy0, vy1, vz1 = -116.0, -96.0, 60.0, 104.0, -128.0
    vz0 = vz1 - 32.0
    add("Zero-point release valve (3/2 NC, 24 V DC, on a single-station sub-base; envelope)", box(vx0, vx1, vy0, vy1, vz0, vz1), C["blue"], 4, (0, 0, -200),
        mat="misc", mass_kg=0.15, bom="B4")
    lb = LEG_BOXES[1]
    add("Zero-point valve bracket (6061 angle, 5 mm, on the back-left leg's inner face)",
        fuse([box(lb[1], lb[1] + 3.0, vy0 + 4.0, vy1 - 4.0, vz0 - 5.0, vz1 + 10.0), box(lb[1], vx1, vy0 + 4.0, vy1 - 4.0, vz0 - 5.0, vz0)]), C["alu"], 4,
        (0, 0, -200), mat="al6061", bom="B4")
    rfit, lfit = N["right"], N["left"]
    # left: up off the valve and forward to the left module's port; right: up, back over the valve, behind the folded Z servo at y 172
    # (under the outlet hose, between the recoater sensor posts at x +/-100..120) and forward to the right module's port
    # D8: the fittings are 44 mm lower with the modules (z -155), so each tube runs down to them from where it ran before
    tubes = [[(-110.0, 70.0, vz1), (-110.0, 70.0, -122.0), (-110.0, 60.0, -126.0), (-106.0, 44.0, zn0 + 14.0), (lfit[0], lfit[1] + N["d"] / 2 + 20.0, zn0 + 10.0),
              (lfit[0], lfit[1] + N["d"] / 2 + 12.0, zn0 + 10.0)],
             [(-102.0, 98.0, vz1), (-102.0, 98.0, -122.0), (-102.0, 106.0, -120.0), (-92.0, 120.0, -130.0), (-90.0, 172.0, -140.0), (88.0, 172.0, -140.0),
              (90.0, 125.0, -144.0), (rfit[0], rfit[1] + N["d"] / 2 + 20.0, zn0 + 10.0), (rfit[0], rfit[1] + N["d"] / 2 + 12.0, zn0 + 10.0)]]
    if zp_on:
        add("Zero-point push-in fittings (2 x M5 elbow on the modules' release ports)", comp(fits), C["steel"], 4, (0, 0, -200), mat="misc", mass_kg=0.02,
            bom="B4")
        add("Zero-point release-air line (Ø4 tube, valve to a union Y to each module)", comp([polyline_pipe(t, 2.0, n=6) for t in tubes]), C["blue"], 4,
            (0, 0, -200), mat="misc", mass_kg=0.03, bom="B4")

    # ===================== 5. Chamber body: through-frame + bolted floor plate (FRAME, chamber-construction.md) =====================
    # Each part is its saw-cut blank minus an ordered list of cuts, one per machining operation, which CHAMBER_OPS keeps so that
    # analysis/out/machining/setup_plan.json and the build animation can name them; joints.py then adds the fastener holes.
    FR = FRAME
    CHAMBER_OPS.clear()
    sk, rb, pc, gt = FR["skirt"], FR["rebate"], FR["pad_clear"], FR["gland_t"]
    gw, gd = P["gland_w"], P["gland_d"]
    ry_, rz_ = P["rc_screw_y"], P["rc_screw_z"]
    zf0 = -sk                                                    # frame bottom (the skirt)

    def sae_tool(p0, axis, wall):
        """The cut sae_port() makes, as one solid: SAE J1926 -4 thread at its major diameter, 12 deg O-ring cone, Ø4 drilling."""
        d = _AX[axis]
        return fuse([cyl(sae4["thread_d"] / 2, p0, axis, sae4["depth"]), cq.Solid.makeCone(sae4["csk_d"] / 2, sae4["thread_d"] / 2, sae4["csk_depth"], V(*p0) - d * 0.01, d),
                     cyl(sae4["drill_d"] / 2, tuple(V(*p0) + d * (sae4["depth"] - 0.1)), axis, wall - sae4["depth"] + 1.2)])

    bx_, by_, bz_ = [v * 25.4 for v in FR["blank_in"]]
    zc_ = (zf0 + lz0) / 2
    fr_blank = box(-bx_ / 2, bx_ / 2, -by_ / 2, by_ / 2, zc_ - bz_ / 2, zc_ + bz_ / 2)
    outer = rbox(-cx, cx, -cy, cy, zf0, lz0, 8)
    co, zm = FR["core_off"], zc_                                 # the top and bottom finishing passes meet at mid-height
    opening = rbox(-ix, ix, -iy, iy, zf0 - 1, lz0 + 1, FR["r_in"])
    rebate = rbox(-ix - rb, ix + rb, -iy - rb, iy + rb, zf0 - 1, 0.0, FR["r_in"] + rb)
    # inner corners R13 (were R4): Parker's minimum bend for a 3.53 mm ring is 3 x CS = 10.6 mm (assembly.md: R4 put 29 % bend strain on the cord)
    lid_gland = rbox(-ix - 3 - gw, ix + 3 + gw, -iy - 3 - gw, iy + 3 + gw, lz0 - gd, lz0 + 1, 13.0 + gw).cut(rbox(-ix - 3, ix + 3, -iy - 3, iy + 3, lz0 - gd - 1, lz0 + 2, 13.0))
    dz0, dz1 = 8.0, 100.0                                        # door opening: sill 8 mm above the floor
    beam = []
    for sx in (-1, 1):                                           # plate-at-exchange-height through-beam (fibre heads): M6 x 0.75 through,
        ax_ = "x" if sx > 0 else "-x"                          # and a Ø10.8 x 1.32 O-ring counterbore round it (the 2-010 sits on the thread's
        beam += [cyl(3.0, (sx * (ix - 1), 0, 5.0), ax_, P["wall"] + 2),     # crest, as in an SAE / ISO 6149 port: the old groove's inner
                 cyl(5.4, (sx * (cx - 1.32), 0, 5.0), ax_, 1.4)]          # wall was 0.1 mm thick round the M6 thread)
    fops = [
        ("FR-01", "face top and bottom to 123.9 mm; outer profile 312 x 222 with R8 corners (half from each side)", fr_blank.cut(outer)),
        ("FR-02", "core out as one 274 x 184 slug (3 mm left on every inside face): waterjet from a Ø12 start hole, or trepanned from both sides "
                  "with the 3/4 in. end mill, or a contour bandsaw",
         rbox(-ix + co, ix - co, -iy + co, iy - co, zf0 - 1, lz0 + 1, FR["r_in"] - co)),
        ("FR-03", "finish the opening from the top, 280 x 190 with R10 corners, down to mid-height (3/4 in. end mill, 63 mm stick-out)",
         rbox(-ix, ix, -iy, iy, zm - 0.5, lz0 + 1, FR["r_in"])),
        ("FR-04", "finish the opening from the bottom up to mid-height (same tool)", rbox(-ix, ix, -iy, iy, zf0 - 1, zm + 0.5, FR["r_in"])),
        ("FR-05", "rebate 8 x 3.9 round the bottom of the opening, for the floor plate's pad", rebate),
        ("FR-06", "lid O-ring face gland in the top face (4.6 x 2.65, 1/8 in. end mill)", lid_gland),
        ("FR-07", "door opening 220 x 92 through the front wall, R6.5 corners", rbox(-110, 110, -cy - 1, -iy + 1, dz0, dz1, FR["door_r"], "|Y")),
        ("FR-08", "cross-flow inlet slot 120 x 8 through the back wall, round ends", rbox(-MP.INLET_HALF, MP.INLET_HALF, iy - 1, cy + 1, 4, 12, FR["slot_r"], "|Y")),
        ("FR-09", "argon inlet: SAE-4 O-ring-boss port in the back wall", sae_tool((100, cy, 100), "-y", P["wall"])),
        ("FR-10", "recoater screw bores Ø18 through both side walls", fuse([cyl(9, (-cx - 1, ry_, rz_), "x", P["wall"] + 2), cyl(9, (ix - 1, ry_, rz_), "x", P["wall"] + 2)])),
        ("FR-11", "vacuum port bore Ø25.4 through the right wall (KF-25 adapter plate)", cyl(12.7, (ix - 1, 0, 70), "x", P["wall"] + 2)),
        ("FR-12", "O2 sample: SAE-4 port in the right wall", sae_tool((cx, -40, 18), "-x", P["wall"])),
        ("FR-13", "through-beam: M6 x 0.75 tapped through each side wall, Ø10.8 x 1.32 O-ring counterbore outside", fuse(beam)),
        ("FR-14", "upper inlet slot 100 x 4 through the back wall at z 110-114, round ends: its outer 12 mm 6.35 tall (1/4 in. end mill), "
                  "the last 4 mm 4 tall (1/8 in. end mill, two passes), as three windows that leave two ribs at x +/-17 (decisions.md item 8)",
         upper_slot_tool(iy, cy)),
    ]
    ch = outer.cut(opening).cut(*[t for _, _, t in fops[4:]])
    CHAMBER_OPS["frame"] = dict(blank=fr_blank, ops=fops, part=ch)          # part: before joints.py adds the fastener holes
    add("Process chamber body (6061-T6 through-frame from 5.5 in. plate, R10 inside corners; floor plate bolted under it)", ch, C["alu"], 5, (0, 0, 260),
        mat="al6061", bom="G1", mcm="PLATE_CHAMBER", section=True)
    # floor plate: 20 mm (z -20..0) from 1 in. plate. A 4 mm pad (inside the frame's skirt) carries the floor O-ring; the edge band
    # under the skirt is 4 mm lower and takes the 18 screws in U-notches (joints.py). Every under-floor mount bolts to this plate.
    pbx, pby, pbz = [v * 25.4 for v in FR["floor_blank_in"]]
    fp_blank = box(-pbx / 2, pbx / 2, -pby / 2, pby / 2, -fl / 2 - pbz / 2, -fl / 2 + pbz / 2)
    fp_outer = rbox(-cx, cx, -cy, cy, -fl, 0.0, 8)
    pad_h = (ix + rb - pc, iy + rb - pc)
    band = rbox(-cx - 1, cx + 1, -cy - 1, cy + 1, -FR["pad"], 1.0, 9).cut(rbox(-pad_h[0], pad_h[0], -pad_h[1], pad_h[1], -FR["pad"] - 1, 2.0, FR["r_in"] + rb - pc))
    fl_gland = ring_loop("z", (0, 0, 0), (ix + gt, iy + gt), gw, (-gd, 0.01), FR["r_in"] + gt)
    pre = []
    PR_, RB_ = MP.PORT_RECT, MP.PORT_REBATE
    zr_ = -fl + RB_["depth"]                                     # the rebate's ceiling, z -14
    for sx in (-1, 1):                                           # dowel / diamond pin holes, 10 mm deep in the rebate's ceiling (the
        pre += [cyl(3.0, (0, sx * MP.DOWEL_Y, zr_ - 1), "z", 11.0)]   # module thumb-screw inserts moved into the port insert, 2026-12-09)
    pops = [
        ("FP-01", "square the blank: profile 312 x 222 with R8 corners; face both sides to 20 mm", fp_blank.cut(fp_outer)),
        ("FP-02", "step the edge band down 4 mm, leaving the 4 mm pad that fits inside the frame's skirt", band),
        ("FP-03", "floor O-ring face gland in the pad's top face (4.6 x 2.65, 1.5 mm outside the walls)", fl_gland),
        # 2026-12-09 (tensile-bars.md §10.3): one 119 x 100 port with R12 corners that passes B3's module, and a 6 mm rebate under it for
        # the plug's flange (the port insert's, or B3's). The Ø96 bore and its 20 deg lead-in moved into the port insert (modules_low)
        ("FP-04", f"module port {2 * PR_['x']:.0f} x {2 * PR_['y']:.0f}, R{PR_['r']:.0f} corners, through; 6 mm rebate {2 * RB_['x']:.0f} x {2 * RB_['y']:.0f}, "
                  f"R{RB_['r']:.0f}, in the underside (the port insert's or B3's flange)",
         fuse([rbox(-PR_["x"], PR_["x"], -PR_["y"], PR_["y"], -fl - 1, 1.0, PR_["r"]),
               rbox(-RB_["x"], RB_["x"], -RB_["y"], RB_["y"], -fl - 1, zr_, RB_["r"])])),
        ("FP-05", "cross-flow outlet slot 124 x 8 near the door, round ends", rbox(-MP.OUTLET_HALF, MP.OUTLET_HALF, MP.OUTLET_Y[0], MP.OUTLET_Y[1], -fl - 1, 1, FR["slot_r"])),
        ("FP-06", f"overflow slot 20 x {MP.OVF_Y[1] - MP.OVF_Y[0]:.0f}, R4 corners (the brush cartridge's length; was 20 x 104)",
         rbox(P["ovf_x0"], P["ovf_x1"], MP.OVF_Y[0], MP.OVF_Y[1], -fl - 1, 1, 4.0)),
        ("FP-07", "the module's dowel / diamond-pin holes, from below, in the rebate's ceiling", fuse(pre)),
    ]
    flp = fp_outer.cut(*[t for _, _, t in pops[1:]])
    CHAMBER_OPS["floor"] = dict(blank=fp_blank, ops=pops, part=flp)
    add("Chamber floor plate (6061-T6, 20 mm, bolted under the frame; floor O-ring gland, module port, slots)", flp, C["alu"], 5, (0, 0, 150),
        mat="al6061", bom="G1", mcm="PLATE_CHAMBER", section=True)
    # the cord as squeezed (2.65 tall, ~3.7 wide) against the groove's inner wall, as the lid's
    add("Floor O-ring (FKM 75A, 3.53 mm cord, vulcanized splice, 25 % squeeze; face seal in the floor plate's pad)",
        ring_loop("z", (0, 0, 0), (ix + gt + 0.3, iy + gt + 0.3), 3.7, (-gd, 0.0), FR["r_in"] + gt + 0.3), C["black"], 5, (0, 0, 200), mat="fkm", bom="G8",
        mcm="ORING_CORD", section=True)
    GLANDS["floor"] = dict(kind="face", ring="cord", cs=3.53, depth=gd, width=gw, inner_perimeter=loop_perimeter((ix + gt, iy + gt), FR["r_in"] + gt), groove_mat="al",
                           T=60.0, closure="chamber floor plate on the frame (18 x M4)")
    # the cord as squeezed: 2.65 mm tall, ~3.7 mm wide, sitting in the 4.6 mm gland
    add("Lid O-ring (FKM 75A, 3.53 mm cord, 25 % squeeze)", rbox(-ix - 3.3 - 3.7, ix + 3.3 + 3.7, -iy - 3.3 - 3.7, iy + 3.3 + 3.7, lz0 - gd, lz0, 17.0).cut(rbox(-ix - 3.3, ix + 3.3, -iy - 3.3, iy + 3.3, lz0 - gd - 1, lz0 + 1, 13.3)),
        C["black"], 5, (0, 0, 300), mat="fkm", bom="G8", mcm="ORING_CORD", section=True)
    # 316L on 6061 cannot be welded: a 6 mm bolting flange, 7 x M4 (joints.py) and an FKM face O-ring round the opening. The frame
    # ends at z = -3.9, so the plenum does too: its cavity floor is at z +1.5 (was -3) and the groove at z >= -2.3, all on the frame;
    # the four screws that were below the floor line moved to the sides (x +/-71).
    zpi = (1.5 + 25.0) / 2                                             # cavity z 1.5..25, centre 13.25
    plen_in = fuse([rbox(-65, 65, cy, cy + 32, zf0, 30, 4), rbox(-78, 78, cy, cy + 6, zf0, 40, 4, "|Y")]).cut(box(-60, 60, cy - 1, cy + 27, 1.5, 25)).cut(cyl(12.7, (0, cy + 26, 11), "y", 8))
    hi_in, ri_in = fit_loop((61.5, 25.0 - zpi + 1.5), 1.5)[0], 1.5     # groove inner wall: >= 1.5 mm outside the plenum's opening (x +/-60, z 1.5..25)
    plen_in = plen_in.cut(ring_loop("y", (0, 0, zpi), hi_in, F["width"], (cy - 0.01, cy + F["depth"]), ri_in))
    plen_in = plen_in.cut(cyl(UPPER_SLOT["riser"]["od"] / 2 + 0.05, (UPPER_SLOT["riser"]["x"], UPPER_SLOT["riser"]["y"], 24.0), "z", 7.0))   # the riser's socket
    add("Cross-flow inlet plenum + nozzle (316L, bolted flange)", plen_in, C["ss"], 5, (0, 180, 0), mat="ss316l", bom="G4", section=True)
    pk = MP.pick_ring(loop_perimeter(hi_in, ri_in))
    add(f"Inlet plenum O-ring (FKM 75A {pk[0]}, face seal on the back wall)", ring_loop("y", (0, 0, zpi), hi_in, F["width"] - 0.3, (cy, cy + F["depth"]), ri_in),
        C["black"], 5, (0, 180, 0), mat="fkm", bom="G8", section=True)
    # upper-slot plenum (decisions.md item 8, 2026-12-09; UPPER_SLOT): 316L, a 6 mm flange on the back wall's outer face (4 x M4,
    # joints.py "plenum_up", outside the lid screws at x +/-60) with an FKM face O-ring round the slot; its cavity behind the flange.
    # The flange stops at the wall's top (z 120): the lid lifts clear of it. Fed from below by the riser
    U_ = UPPER_SLOT
    zpu = sum(U_["z"]) / 2
    plen_up = fuse([rbox(-76, 76, cy, cy + 6, 98, 120, 4, "|Y"), rbox(-57, 57, cy, cy + 24, 101, 119, 4, "|Y")])
    plen_up = plen_up.cut(box(-54, 54, cy + 6, cy + 21, 104, 116)).cut(upper_slot_tool(iy, cy + 7.0, ribs=False))
    hi_up, ri_up = fit_loop((U_["half"] + U_["step_extra"] + 1.5, U_["step_h"] / 2 + 1.5), 1.5)[0], 1.5     # 1.5 mm outside the flange's opening
    plen_up = plen_up.cut(ring_loop("y", (0, 0, zpu), hi_up, F["width"], (cy - 0.01, cy + F["depth"]), ri_up))
    R_ = U_["riser"]
    plen_up = plen_up.cut(cyl(R_["od"] / 2 + 0.05, (R_["x"], R_["y"], 100.0), "z", 5.0))              # the riser's socket in its floor
    add("Upper-slot plenum (316L, bolted flange; FKM face O-ring round the slot; decisions.md item 8)", plen_up, C["ss"], 5, (0, 180, 0),
        mat="ss316l", bom="G4", section=True)
    pk_up = MP.pick_ring(loop_perimeter(hi_up, ri_up))
    add(f"Upper-slot plenum O-ring (FKM 75A {pk_up[0]}, face seal on the back wall)",
        ring_loop("y", (0, 0, zpu), hi_up, F["width"] - 0.3, (cy, cy + F["depth"]), ri_up), C["black"], 5, (0, 180, 0), mat="fkm", bom="G8", section=True)
    GLANDS["plenum_up"] = dict(kind="face", ring=pk_up[0], cs=F["cs"], depth=F["depth"], width=F["width"], inner_perimeter=loop_perimeter(hi_up, ri_up),
                               groove_mat="ss", T=60.0, closure="upper-slot plenum on the back wall (4 x M4)")
    # the riser: a 1/2 in. 316 tube from the inlet plenum's top (z 30) to the upper plenum's floor (z 101), in two stubs welded into
    # the plenums and a throttling valve between them, put in after both plenums are bolted on. Each stub ends in a face-seal gland
    # (VCR-type, Ø19 nut envelope) and the valve's ends meet them across the gasket (0.5 mm), so it drops in sideways (+y) with no
    # axial play needed; a compression end would need the stub pushed 20 mm into it, which two fixed stubs cannot give. Its
    # handle points out from the wall (+y), so it stays 13 mm either side of the riser
    v0, v1 = R_["valve_z"]
    rr_, ri_ = R_["od"] / 2, R_["od"] / 2 - R_["wall"]
    rg_, gp_ = R_["gland_od"] / 2, R_["gap"]
    stubs = [fuse([cyl(rr_, (R_["x"], R_["y"], 26.0), "z", v0 - 26.0), cyl(rg_, (R_["x"], R_["y"], v0 - 8.0), "z", 8.0)]),
             fuse([cyl(rr_, (R_["x"], R_["y"], v1), "z", 101.5 - v1), cyl(rg_, (R_["x"], R_["y"], v1), "z", 8.0)])]
    stubs = [t.cut(cyl(ri_, (R_["x"], R_["y"], 20.0), "z", 100.0)) for t in stubs]
    add("Upper-slot riser, lower stub (1/2 in. x 0.035 in. 316 tube, welded into the inlet plenum's top, a face-seal gland on its end; comes with it)",
        stubs[0], C["ss"], 5, (0, 180, 0), mat="ss316l", mass_kg=0.03, bom="G4")
    add("Upper-slot riser, upper stub (1/2 in. x 0.035 in. 316 tube, welded into the upper-slot plenum's floor, a face-seal gland on its end; comes with it)",
        stubs[1], C["ss"], 5, (0, 180, 0), mat="ss316l", mass_kg=0.025, bom="G4")
    valve = fuse([box(R_["x"] - 13.0, R_["x"] + 13.0, R_["y"] - 13.0, R_["y"] + 13.0, v0 + 6.0, v1 - 6.0),
                  cyl(rg_, (R_["x"], R_["y"], v0 + gp_), "z", 6.0 - gp_), cyl(rg_, (R_["x"], R_["y"], v1 - 6.0), "z", 6.0 - gp_),
                  cyl(4.0, (R_["x"], R_["y"] + 13.0, (v0 + v1) / 2), "y", 22.0)])
    add("Upper-slot throttling valve (1/2 in. face-seal ends, 316, Cv >= 4, set and locked at commissioning; not chosen: envelope)", valve, C["ss"], 5,
        (0, 180, 0), mat="misc", mass_kg=0.35, bom="G4")
    GLANDS["inlet_plenum"] = dict(kind="face", ring=pk[0], cs=1.78, depth=F["depth"], width=F["width"], inner_perimeter=loop_perimeter(hi_in, ri_in),
                                  groove_mat="ss", T=45.0, closure="inlet plenum (316L) on the back wall (6061)")
    add("Inlet plenum port (KF-25)", place(VP.kf_weld_stub(25, 26), (0, cy + 32 + 20, 11), (1, 0, 0), (0, 1, 0)), C["ss"], 5, (0, 200, 0), mat="ss304", bom="G7", mcm="KF25_WELD")
    # flat (16 mm) under the module's path to the front, with a deeper boot at the right end for the KF-25 port
    y0o, y1o = MP.OUTLET_Y
    # 9 mm flanges along the slot carry an FKM face O-ring and 6 counterbored M4 screws up into the floor (joints.py)
    # the boot and its KF-25 port are at the plenum's LEFT end (x -100 to -72; 2026-11-23, A1): at the right end (x 72-100) the port and
    # its hose stood in the overflow jar's only lane to the front (robot-ops.md patch request 6). The hose now runs back under the left
    # side and behind the chamber (section 11). Mirror of the old boot; the flow now leaves at the left end (gas-flow.md, analysis/cfd)
    xb_o = -86.0
    # right end at x 80 (was 84) since 2026-12-06: the overflow bin's flange (x >= 82) slides past it; 2.2 mm of flange stay outside the groove
    plo = fuse([rbox(-75, 80, y0o - 11, y1o + 11, zf - 16, zf, 3), rbox(xb_o - 14, xb_o + 14, y0o - 12, y1o + 8, zf - 45, zf, 4)])
    plo = plo.cut(fuse([box(-63, 72, y0o - 1, y1o + 1, zf - 13, zf + 1), box(xb_o - 10, xb_o + 10, y0o - 8, y1o + 4, zf - 41, zf - 3),
                        box(xb_o + 6, xb_o + 26, y0o - 1, y1o + 1, zf - 13, zf - 3)]))
    plo = plo.cut(cyl(12.7, (xb_o, (y0o + y1o) / 2, zf - 46), "z", 6))
    hi_o, c_o = fit_loop((69.0, 6.5), 1.5, 2.0, 0.5)[0], (4.5, (y0o + y1o) / 2, 0.0)   # groove inner wall >= 1.5 mm outside the opening (x -63..72, y -95..-85)
    plo = plo.cut(ring_loop("z", c_o, hi_o, F["width"], (zf - F["depth"], zf + 0.01), 1.5))
    add("Cross-flow outlet plenum under the floor (316L, flat over the module path, bolted flange)", plo, C["ss"], 5, (0, 0, -180), mat="ss316l", bom="G4", section=True)
    pk = MP.pick_ring(loop_perimeter(hi_o, 1.5))
    add(f"Outlet plenum O-ring (FKM 75A {pk[0]}, face seal under the floor)", ring_loop("z", c_o, hi_o, F["width"] - 0.3, (zf - F["depth"], zf), 1.5),
        C["black"], 5, (0, 0, -180), mat="fkm", bom="G8", section=True)
    GLANDS["outlet_plenum"] = dict(kind="face", ring=pk[0], cs=1.78, depth=F["depth"], width=F["width"], inner_perimeter=loop_perimeter(hi_o, 1.5),
                                   groove_mat="ss", T=45.0, closure="outlet plenum (316L) under the floor (6061)")
    # flange face down at z -91, its tube up into the boot's bottom (it was drawn hanging from -91 to -117, off the boot)
    add("Outlet plenum port (KF-25)", place(VP.kf_weld_stub(25, 26), (xb_o, (y0o + y1o) / 2, zf - 45 - 26), (1, 0, 0), (0, 0, -1)), C["ss"], 5, (-180, 0, -180), mat="ss304", bom="G7", mcm="KF25_WELD")
    # 304 cannot be welded to the 6061 body: the KF-25 stub is welded into a 304 adapter plate that bolts on (4 x M5, joints.py)
    # over an FKM face O-ring (seals.md item 10)
    add("Vacuum port (KF-25, stub welded into the adapter plate)", place(VP.kf_weld_stub(25, 10), (cx + 18, 0, 70), (0, 1, 0), (1, 0, 0)), C["ss"], 5, (180, 0, 0), mat="ss304", bom="G7", mcm="KF25_WELD")
    vap = box(cx, cx + 8, -28, 28, 42, 98).cut(cyl(11.1, (cx - 1, 0, 70), "x", 10)).cut(tube(16.8, 14.5, (cx - 0.01, 0, 70), "x", F["depth"] + 0.01))
    add("Vacuum port adapter plate (304, 8 mm, FKM face O-ring)", vap, C["ss"], 5, (180, 0, 0), mat="ss304", bom="G7", section=True)
    add("Vacuum port adapter O-ring (FKM 75A 2-024)", tube(16.6, 14.5, (cx, 0, 70), "x", F["depth"]), C["black"], 5, (180, 0, 0), mat="fkm", bom="G8")
    GLANDS["vacuum_port"] = dict(kind="face", ring="2-024", cs=1.78, depth=F["depth"], width=2.3, groove_id=29.0, groove_mat="ss", T=40.0,
                                 closure="KF-25 vacuum-port adapter plate on the right wall")
    # layer light: out of the chamber since 2026-12-09 (decisions.md item 7; optics.md §9.2 option D). It shines in through the
    # back-wall (BW) window from outside, raking at 8-13 deg (monitoring_parts.ports(): _bw_light(white=True)). The LED bar that hung
    # from the lid's underside along the right wall, and the feedthrough it needed, are gone.
    # lift-out wall liners: 0.5 mm 316L held by spring clips; they take the condensate and come out through the door. Each is its own
    # part (operations.md M3.2, robot-ops.md patch 7):
    #  - the side liners stop 24.5 mm short of the front inside corners (15 mm shorter than before) and 9.5 mm short of the back
    #    ones, clear of the frame's R10 corners; their Ø22 ball-screw holes are slotted open to the back edge, so each steps 4 mm in
    #    off the wall, slides 21 mm forward off the screw, moves in to x +/-105 and comes out through the door. They are 88 mm tall
    #    (z 16..104, were 94): the door opening is 92 mm (z 8..100), so a side liner passes it upright, lowered 6 mm;
    #  - the back liner is two pieces in two bands, all behind the ball screw (y 66..78, z 34..46) and the carriage block: an upper
    #    band (z 48..72, between the screw and the rail at z 74.5) and a lower band (z 16..32, under the screw and the chute), each
    #    split at x = 0 so a half comes forward clear of the carriage block with the recoater at the other end of its stroke.
    ry_, rz_ = P["rc_screw_y"], P["rc_screw_z"]
    ys0, ys1 = -iy + 24.5, iy - 9.5
    slot_r = fuse([cyl(11, (ix - 2, ry_, rz_), "x", 3), box(ix - 2, ix + 1, ry_, ys1 + 1, rz_ - 11, rz_ + 11)])
    slot_l = fuse([cyl(11, (-ix - 1, ry_, rz_), "x", 3), box(-ix - 1, -ix + 2, ry_, ys1 + 1, rz_ - 11, rz_ + 11)])
    ll = box(-ix + 0.1, -ix + 0.6, ys0, ys1, LINER["z_side"][0], LINER["z_side"][1]).cut(slot_l)
    lr = box(ix - 0.6, ix - 0.1, ys0, ys1, LINER["z_side"][0], LINER["z_side"][1]).cut(slot_r).cut(cyl(14, (ix - 2, 0, 70), "x", 3)).cut(cyl(4.5, (ix - 2, -40, 18), "x", 3))
    lkw = dict(mat="ss316l", bom="A2", section=True, opacity=0.8)
    add("Lift-out wall liner, left (0.5 mm 316L, screw hole slotted to the back edge, spring clips)", ll, C["ss"], 5, (-60, 0, 160), **lkw)
    add("Lift-out wall liner, right (0.5 mm 316L, screw hole slotted to the back edge, spring clips)", lr, C["ss"], 5, (60, 0, 160), **lkw)
    for band, (z0_, z1_) in (("upper", LINER["back_up"]), ("lower", LINER["back_lo"])):
        for side, (x0_, x1_) in (("left", (-ix + 9.5, -LINER["back_split"])), ("right", (LINER["back_split"], ix - 9.5))):
            add(f"Lift-out wall liner, back {band} {side} (0.5 mm 316L, behind the ball screw, spring clips)", box(x0_, x1_, iy - 0.6, iy - 0.1, z0_, z1_),
                C["ss"], 5, (0, -60, 160), **lkw)
    # threaded M6 fibre heads screwed into the walls from outside, each sealed by a 2-010 FKM face O-ring under its flange
    fib = comp([fuse([cyl(2.98, (sx * (ix + 1.0), 0, 5.0), "x" if sx > 0 else "-x", P["wall"] - 1.0), cyl(6.5, (sx * cx, 0, 5.0), "x" if sx > 0 else "-x", 2.5),
                      cyl(3.0, (sx * (cx + 2.5), 0, 5.0), "x" if sx > 0 else "-x", 19.5)]) for sx in (-1, 1)])
    add("Plate-height through-beam (M6 threaded fibre heads in the side walls, z +5 mm)", fib, C["blue"], 5, (0, 0, 0), mat="misc", mass_kg=0.03, bom="A1")
    add("Fibre-head O-rings (2 x FKM 75A 2-010, face seals)", comp([tube(5.3, 3.1, ((cx - 1.32) if sx > 0 else -cx, 0, 5.0), "x", 1.32) for sx in (-1, 1)]), C["black"], 5, (0, 0, 0), mat="fkm", bom="A1")
    GLANDS["fibre_heads"] = dict(kind="face", ring="2-010", cs=1.78, depth=1.32, width=2.3, groove_id=6.2, groove_mat="al", T=45.0, n=2,
                                 closure="threaded fibre heads in the side walls")
    th = math.radians(200.0)
    # 2026-12-09: the round modules' sensor stands where B3's body goes, so it rides on a bracket under the port insert and comes out with
    # it; B3 has its own, fixed under the floor at x -68.7, 2.5 mm off its body's -x face (interference.py found the first one inside B3)
    if MP.MODULES[module]["shape"] == "round":
        add("Module-present sensor (inductive M12, on a bracket under the port insert, sees the module flange)",
            cyl(6.0, (52.5 * math.cos(th), 52.5 * math.sin(th), zf - 6.5), (math.cos(th), math.sin(th), 0), 30.0),
            C["blue"], 5, (0, 0, -120), mat="misc", mass_kg=0.02, bom="A1")
    add("Module-present sensor, B3 (inductive M12, under the floor, sees B3's body; reads nothing with a round module in)",
        cyl(6.0, (-68.7, 0.0, zf - 10.0), (-1.0, 0.0, 0.0), 30.0), C["blue"], 5, (-120, 0, 0), mat="misc", mass_kg=0.02, bom="A1")

    # ===================== 6. Recoater =====================
    # 260 mm (was 270): its ends stop at x +/-130, where the frame's R10 back corners begin; the carriage block stays on it over the full
    # stroke (x_park -106: block -125.4, end seal -134.3; x_end 100: +128.3). Cut to length by McMaster; 4 holes at x -110/-50/10/70.
    rr = place(VP.mcm_6709K33(260.0), (-130, iy, P["rc_rail_z"]), (1, 0, 0), (0, -1, 0))
    add("Recoater guide rail (15 mm, 260 mm)", rr, C["steel"], 6, (0, 0, 220), mat="steel", bom="M1", mcm="6709K33")
    xc = P["x_park"]
    add("Recoater carriage (15 mm rail)", place(VP.mcm_6709K12(), (xc, iy, P["rc_rail_z"]), (1, 0, 0), (0, -1, 0)), C["steel"], 6, (0, 0, 220), group="recoater", mat="steel", bom="M1", mcm="6709K12")
    yc = iy - 28.0                                              # carriage mounting face
    # the Ø75 blade is 104 mm long, so the holder cantilevers ~106 mm from the arm (66 mm before): 18 x 31 instead of
    # 18 x 19 keeps the tip deflection near the 3.4 um the FEA found for the short holder (L^3 / h^3)
    holder = rbox(xc - 9, xc + 9, -P["dose_y"] - 3, iy - 34, 3.0 + P["blade_gap"], 34, 2, "|Y")
    bl = box(xc + 9, xc + 10.5, -P["dose_y"] - 2, P["dose_y"] + 2, P["blade_gap"], 18.0)
    blk = fuse([box(xc - 22, xc + 22, iy - 42, yc, 25, P["rc_rail_z"] + 17), box(xc - 22, xc + 22, yc, iy - 3, 25, P["rc_rail_z"] - 18)])
    blk = blk.cut(cyl(12.0, (xc - 23, ry_, rz_), "x", 46)).cut(holder)
    add("Recoater carriage block (6061)", blk, C["alu"], 6, (0, 0, 220), group="recoater", mat="al6061", bom="M1")
    # the screw now ends inside the left wall's bore, where a clamp coupling joins it to the feedthrough's vacuum-side shaft
    xs0 = -cx + FERRO["vac_shaft"] - FERRO["spacer"]
    add("Recoater ball screw (M12, 10 mm lead)", place(ball_screw(cx + 5 - xs0, 12.0, 8.0, 11.0), (xs0, ry_, rz_), (1, 0, 0), (0, 0, 1)), C["steel"], 6, (0, 0, 220), mat="steel", bom="M1", mcm="4566N101")
    add("Recoater ball nut (flange on the +x face)", place(VP.mcm_4566N401(), (xc + 10.5, ry_, rz_), (-1, 0, 0), (0, 0, 1)), C["steel"], 6, (0, 0, 220), group="recoater", mat="steel", bom="M1", mcm="4566N401")
    # stiffened after FEA (analysis/out/fea): a 12 x 8 arm and 14 x 11 holder let the blade deflect 17 um under a 10 N
    # spreading load; a 40 x 14 web and an 18 x 19 holder bring it to 3.4 um (< 5 um, 1/6 of a 30 um layer)
    add("Recoater arm (6061, 40 x 14 web)", box(xc - 20, xc + 20, iy - 42, iy - 28, 14, 25).cut(holder).cut(bl), C["alu"], 6, (0, 0, 220), group="recoater", mat="al6061", bom="M5")
    if brush:
        # Brush cartridge (powder-recovery.md): the same holder blank in the same pocket (two dowels, two ball plungers, the grip fin),
        # with a strip brush on each long face instead of the blade. Each strip is a 5 x 4 mm stainless channel with a 1.5 mm
        # mounting tab up to z 18 over the blade's length (2 x M3, the blade's own holes on the front face) and static-dissipative
        # bristles trimmed 1 mm longer than drawn, so they bear on the floor. Channel tops at z 11 pass 3 mm under the arm
        # (z 14); the strips run y -66..78, so a 27 mm pull brings the back ends out from under the arm before the lift over the sill.
        Bq = BRUSH
        cz0, cz1 = Bq["chan_z"]
        strips, tufts = [], []
        for sgn in (1.0, -1.0):
            xa, xb_ = sorted((xc + sgn * 9.0, xc + sgn * (9.0 + Bq["chan_w"])))
            xt0, xt1 = sorted((xc + sgn * 9.0, xc + sgn * 10.5))
            strips += [box(xa, xb_, Bq["y0"], Bq["y1"], cz0, cz1), box(xt0, xt1, -Bq["tab_y"], Bq["tab_y"], cz1 - 0.01, Bq["tab_z"])]
            xm = xc + sgn * (9.0 + Bq["chan_w"] / 2)
            tufts.append(box(xm - Bq["bristle_w"] / 2, xm + Bq["bristle_w"] / 2, Bq["y0"], Bq["y1"], P["blade_gap"], cz0))
        add("Brush holder (6061, 18 x 31, quick-swap: the blade holder's blank, M3 holes in both long faces)", holder, C["anod"], 6, (0, 0, 220),
            group="recoater", mat="al6061", bom="M5")
        add(f"Recoater brush strips (2 x 304 SS channel 5 x 4 with a 1.5 mm mounting tab, {Bq['y1'] - Bq['y0']:.0f} mm long, one on each face of the holder)",
            comp(strips), C["ss"], 6, (0, 0, 220), group="recoater", mat="ss304", bom="M5")
        add("Recoater brush bristles (2 rows, static-dissipative, 4 mm thick; drawn 0.05 mm above the floor, trimmed 1 mm longer)", comp(tufts), C["black"], 6,
            (0, 0, 220), group="recoater", mat="misc", mass_kg=0.004, bom="M5")
    else:
        add("Blade holder (6061, 18 x 31, quick-swap)", holder, C["anod"], 6, (0, 0, 220), group="recoater", mat="al6061", bom="M5")
    # default blade: HSS, 1.5 mm, wide (rounded) nose; EOS's standard blade for AlSi10Mg. Compliant FKM or silicone
    # cords and a carbon brush are the swap-in options (silicone only where Si pickup does not matter).
    if not brush:
        add("HSS recoater blade (1.5 mm, wide nose)", bl, C["steel"], 6, (0, 0, 220), group="recoater", mat="steel", bom="M5", mcm="9011K104")
    # left: a magnetic-fluid rotary feedthrough (its own bearings take the screw's axial load) flange-mounted on the wall over an FKM
    # face O-ring, instead of a bearing + PTFE V-ring (a V-ring is a dirt excluder, not a vacuum seal: seals.md item 8)
    FT = FERRO
    x_sp = -cx - FT["spacer"]
    x_f = x_sp - FT["flange_t"]
    ft = fuse([cyl(FT["flange_d"] / 2, (x_f, ry_, rz_), "x", FT["flange_t"]), cyl(FT["body_d"] / 2, (x_f - FT["body_l"], ry_, rz_), "x", FT["body_l"]),
               cyl(FT["shaft_d"] / 2, (x_f - FT["body_l"] - FT["air_shaft"], ry_, rz_), "x", FT["air_shaft"]),
               cyl(FT["shaft_d"] / 2, (x_sp, ry_, rz_), "x", FT["vac_shaft"])])
    sp = tube(FT["flange_d"] / 2, 9.0, (x_sp, ry_, rz_), "x", FT["spacer"]).cut(tube(14.5 + 2.3, 14.5, (-cx - 1.35, ry_, rz_), "x", 1.36))
    sp = sp.cut(tube(14.5 + 2.3, 14.5, (x_sp - 0.01, ry_, rz_), "x", 1.36))
    add("Recoater feedthrough spacer ring (6061, 9 mm, FKM face O-rings both sides)", sp, C["anod"], 6, (-160, 0, 0), mat="al6061", bom="M1")
    add(f"Recoater fixed bearing: {FT['label']} on the left wall ({FT['pn'] or 'envelope'}; FKM face O-ring)", ft, C["anod"], 6, (-160, 0, 0), mat="misc", mass_kg=0.45, bom="M1", mcm=FT["pn"])
    add(f"Recoater feedthrough O-rings (2 x FKM 75A {FT['oring']}, spacer to wall and to flange)", comp([tube(16.6, 14.5, (-cx - 1.32, ry_, rz_), "x", 1.32),
        tube(16.6, 14.5, (x_sp, ry_, rz_), "x", 1.32)]), C["black"], 6, (-160, 0, 0), mat="fkm", bom="M1")
    GLANDS["recoater_feedthrough"] = dict(kind="face", ring=FT["oring"], cs=1.78, depth=1.32, width=2.3, groove_id=29.0, groove_mat="ss", T=40.0,
                                          closure="recoater feedthrough flange on the left wall")
    add("Recoater shaft coupling (clamp type, 6 to 8 mm, in the wall bore)", fuse([tube(7.0, FT["shaft_d"] / 2, (xs0 - 7.0, ry_, rz_), "x", 7.0), tube(7.0, 4.0, (xs0, ry_, rz_), "x", 7.0)]),
        C["steel"], 6, (-160, 0, 0), mat="steel", bom="M1")
    # right: the screw's free end runs in a blind bearing cap bolted to the wall over an FKM face O-ring (no rotary seal)
    bcap = cyl(20, (cx, ry_, rz_), "x", 14).cut(cyl(4.0, (cx - 1, ry_, rz_), "x", 11)).cut(tube(12.7, 10.4, (cx - 0.01, ry_, rz_), "x", 1.33))
    add("Recoater floating bearing housing (blind cap, FKM face O-ring)", bcap, C["anod"], 6, (160, 0, 0), mat="al6061", bom="M1")
    add("Recoater bearing-cap O-ring (FKM 75A 2-019)", tube(12.5, 10.4, (cx, ry_, rz_), "x", 1.32), C["black"], 6, (160, 0, 0), mat="fkm", bom="M1")
    GLANDS["recoater_cap"] = dict(kind="face", ring="2-019", cs=1.78, depth=1.32, width=2.3, groove_id=20.8, groove_mat="al", T=40.0,
                                  closure="blind bearing cap on the right wall")
    x_m = x_f - FT["body_l"] - FT["air_shaft"]                         # end of the feedthrough's air-side shaft
    x_m0 = min(x_m - 25.0, -cx - 101.0)                                # servo mount face (was -cx - 60 before the feedthrough)
    add("Recoater motor standoff", tube(30, 26, (x_m0, ry_, rz_), "x", x_m - x_m0), C["alu_dark"], 6, (-200, 0, 0), mat="al6061", bom="M1")
    rmot = place(VP.clearpath_sd_231x(20.57), (x_m0, ry_, rz_), (0, 1, 0), (1, 0, 0))   # Teknic CPM-SDSK-2311S
    add("Recoater servo (ClearPath-SD, NEMA 23)", rmot, C["motor"], 6, (-260, 0, 0), mat="misc", mass_kg=0.6, bom="M2")
    add("Recoater motor bracket", box(max(x_m0 - 90.0, -347.0), x_m0, ry_ - 30, ry_ + 30, zb1, rz_ - 29.6), C["alu_dark"], 6, (-260, 0, 0), mat="al6061", bom="M1")   # 59.1 mm motor

    # ===================== 7. Lid =====================
    lid = rbox(-cx, cx, -cy, cy, lz0, lz1, 8)
    lid = lid.cut(cyl(P["lid_bore_d"] / 2, (0, 0, lz0 - 1), "z", P["lid"] + 2))     # Ø88 (was Ø56): B3's beam is 81 x 37 here
    xd = P["x_dose"]
    lid = lid.cut(box(xd - 6, xd + 6, -P["dose_y"], P["dose_y"], lz0 - 1, lz1 + 1))
    cam_p = V(75, -45, lz1)
    cam_up = (cam_p - V(0, 0, 0)).normalized()             # the layer camera's line of sight, from the plate centre up through cam_p
    # Ø30 bore drilled on the line of sight (was a vertical Ø22 hole that cut off the far half of every plate: optics.md §4.6)
    lid = lid.cut(cq.Solid.makeCylinder(P["cam_bore_d"] / 2, (P["lid"] + 4) / cam_up.z, cam_p - cam_up * ((P["lid"] + 2) / cam_up.z), cam_up))
    for (x, y) in [(100, 50), (40, 70)]:                     # pressure transducer, relief valve: SAE-4 O-ring-boss ports
        lid = sae_port(lid, (x, y, lz1), "-z", P["lid"])
    dz0, dz1 = lz0 + 5.0, lz0 + 11.0                       # cover-slide drawer slot through the lid's front edge
    # 104.4 mm wide (was 72) for the Ø100 slide; the two front lid screws at x +/-42 went with it (joints.py). Its back end is a half
    # circle round the slide (was square to y 56.3), so the LP port's line of sight passes behind it
    dw_ = P["slide_d"] / 2 + 0.2 + 1.5                     # the drawer's half width: Ø100.4 pocket, 1.5 mm walls
    lid = lid.cut(fuse([box(-dw_ - 0.5, dw_ + 0.5, -cy - 1, 0.0, dz0, dz1), cyl(dw_ + 0.5, (0, 0, dz0), "z", dz1 - dz0)]))
    QT = QTURN
    x_qt = 70.0                                            # drawer latch receptacles: between the lid screws at x 60 and 100 (was 51)
    for sx in (-1, 1):
        lid = lid.cut(cyl(QT["rec_d"] / 2, (sx * x_qt, -cy - 0.01, lz0 + 8.0), "y", QT["rec_l"] + 0.01))
    add("Chamber lid (6061-T6, 16 mm, cover-slide drawer slot)", lid, C["alu"], 7, (0, 0, 300), mat="al6061", bom="G1", mcm="PLATE_CHAMBER", section=True)
    # lid screws: joints.py (18 x M5 x 25, 316, into helical inserts in the body; the two at x +/-20 over the upper slot went 2026-12-09)
    # window (seals.md item 3): an O-ring sandwich. The window sits on a 2-031 FKM O-ring in a groove in the seat; a 1 mm FKM flat
    # ring on top; the retaining ring's spigot presses that ring to 0.75 mm when the ring bottoms metal-to-metal on the flange, so
    # the squeeze is set by the geometry, not the screw torque. A 2-036 FKM face O-ring seals the flange to the lid.
    # 2026-12-09: Edmund #29-606, Ø100 x 5 mm (tensile-bars.md §10.7), in a flange with a Ø85 bore (D8: #29-631, Ø100 x 8 mm); the window seat's O-ring is a
    # 2-043 (groove inner wall Ø90.4, 2 % stretch, round the window's 90 mm clear aperture), the flange-to-lid one a 2-044 (Ø96.9).
    # The flange and the ring are a Ø107 core (1.5 mm outside the 2-044's groove) with six lugs (22 mm wide, out to r 64) for the
    # screws, at P["win_lugs"]: a full Ø132 ring met the layer camera's adapter, the LP cap and the load cell
    zs = P["z_win0"]                                       # window seat: 148.0 for the 8 mm window (151.0 for the 5 mm one, 146.47 for Edmund 38-990's 9.53 mm)
    rw, rf_o, rf_b = P["win_d"] / 2, P["win_flange_od"] / 2, P["win_flange_bore_d"] / 2
    r_wg, r_fg = P["win_groove_r"]                         # groove inner walls: 2-043 and 2-044 at ~2 % stretch

    def win_outline(z0, hgt):
        """The flange's and the ring's outline: the Ø107 core and the six screw lugs, rounded at r 64."""
        lugs = [box(0.0, rf_o + 1.0, -P["win_lug_w"] / 2, P["win_lug_w"] / 2, z0, z0 + hgt).rotate(V(0, 0, 0), V(0, 0, 1), a)
                for a in P["win_lugs"]]
        return fuse([cyl(P["win_core_d"] / 2, (0, 0, z0), "z", hgt)] + lugs).intersect(cyl(rf_o, (0, 0, z0 - 1), "z", hgt + 2))
    wf = win_outline(lz1, 22).cut(cyl(rf_b, (0, 0, lz1 - 1), "z", 24)).cut(cyl(rw + 0.6, (0, 0, zs), "z", lz1 + 23.0 - zs))
    wf = wf.cut(tube(r_wg + F["width"], r_wg, (0, 0, zs - F["depth"]), "z", F["depth"] + 0.01))           # lower window O-ring groove (2-043)
    wf = wf.cut(tube(r_fg + F["width"], r_fg, (0, 0, lz1 - 0.01), "z", F["depth"] + 0.01))                # flange-to-lid face groove (2-044)
    add("Window flange (6061, Ø107 with six screw lugs, Ø85 bore, two FKM O-ring grooves)", wf, C["anod"], 7, (0, 0, 360), mat="al6061", bom="L7", section=True)
    add(f"Ø100 x {P['win_t']:g} mm fused-silica window, YAG-BBAR coat (500-1100 nm), 90 mm clear (Edmund #29-631)", cyl(rw, (0, 0, zs), "z", P["win_t"]), C["glass"], 7,
        (0, 0, 380), mat="fused_silica", bom="L7", opacity=0.45, section=True)
    add("Window O-ring, lower (FKM 75A 2-043, under the window)", tube(r_wg + F["width"] - 0.3, r_wg, (0, 0, zs - F["depth"]), "z", F["depth"]), C["black"], 7,
        (0, 0, 370), mat="fkm", bom="G8", section=True)
    add("Window clamp ring, upper (FKM 75A sheet, 1.0 mm, squeezed to 0.75)", tube(rw - 0.1, r_wg + 2.0, (0, 0, zs + P["win_t"]), "z", 0.75), C["black"], 7,
        (0, 0, 390), mat="fkm", bom="G8", section=True)
    add("Window-flange O-ring (FKM 75A 2-044, face seal on the lid)", tube(r_fg + F["width"] - 0.3, r_fg, (0, 0, lz1), "z", F["depth"]), C["black"], 7,
        (0, 0, 350), mat="fkm", bom="G8", section=True)
    GLANDS["window_lower"] = dict(kind="face", ring="2-043", cs=1.78, depth=F["depth"], width=F["width"], groove_id=2 * r_wg, groove_mat="al", T=80.0, closure="window on its seat")
    GLANDS["window_flange"] = dict(kind="face", ring="2-044", cs=1.78, depth=F["depth"], width=F["width"], groove_id=2 * r_fg, groove_mat="al", T=60.0, closure="window flange on the lid")
    rrb = fuse([win_outline(lz1 + 22, 5).cut(cyl(P["win_ring_d"] / 2, (0, 0, lz1 + 21), "z", 7)),
                tube(rw + 0.4, P["win_ring_d"] / 2, (0, 0, zs + P["win_t"] + 0.75), "z", lz1 + 22 - zs - P["win_t"] - 0.75)])
    add("Window retaining ring (Ø80 opening; spigot bottoms metal-to-metal: squeeze set by geometry)", rrb, C["anod"], 7, (0, 0, 400), mat="al6061", bom="L7", section=True)
    # field stop: a ring in the lid bore under the flange's lip (z 131-136), one per module: Ø36 (S25, L75), Ø41 (M50, M50C), B3's 80 x 37 slot
    rfs = P["lid_bore_d"] / 2 - 0.1
    if module in P["field_stop_slot"]:
        sx_, sy_, sr_ = P["field_stop_slot"][module]
        fs = cyl(rfs, (0, 0, dz1), "z", lz1 - dz1).cut(rbox(-sx_ / 2, sx_ / 2, -sy_ / 2, sy_ / 2, dz1 - 1, lz1 + 1, sr_))
        fs_name = f"Field-stop aperture, {module} insert ({sx_:.0f} x {sy_:.0f} slot, passive beam limit; swapped with the module)"
    else:
        fs_d = P["field_stop_d"].get(module, 36.0)       # Ø41 insert for M50 and M50C; S25 and L75 keep the Ø36 stop (P block)
        fs = tube(rfs, fs_d / 2, (0, 0, dz1), "z", lz1 - dz1)
        fs_name = (f"Field-stop aperture, {module} insert (Ø{fs_d:.0f}, passive beam limit; swapped with the module)" if fs_d != 36.0
                   else "Field-stop aperture (Ø36, passive beam limit)")
    add(fs_name, fs, C["black"], 7, (0, 0, 300), mat="al6061", bom="L7", section=True)
    # cover-slide drawer: pulls out of the lid's front edge (a person or the robot through the guard door) without
    # lifting the lid; an FKM O-ring on its front plate seals it against the lid. Only opened at atmosphere.
    # the Ø50.0 x 2 mm slide (Edmund 36-299) sits on a 1.7 mm seat in a Ø50.4 pocket (optics-bom O12; the pocket was Ø51.2, cut
    # through, so the drawn slide had nothing under it); the Ø46 opening under the seat is the "drawer opening" in beam_path.py
    zsl = P["z_slide0"]
    # 2026-12-09: a Ø100 x 2 mm slide (Edmund #29-621) in a Ø100.4 pocket on a 6 mm seat round the Ø88 drawer opening; the drawer's back
    # end is a half circle, 1.5 mm round the pocket, as the slot's is
    drw = fuse([box(-dw_, dw_, -cy, 0.0, dz0 + 0.3, dz1 - 0.3), cyl(dw_, (0, 0, dz0 + 0.3), "z", dz1 - dz0 - 0.6)])
    drw = drw.cut(cyl(P["slide_d"] / 2 + 0.2, (0, 0, zsl), "z", dz1 - zsl + 1.0))
    drw = drw.cut(cyl(P["drawer_open_d"] / 2, (0, 0, dz0 - 1), "z", 8))
    # front plate x +/-80 (was 64) for the two quarter-turn latches at x +/-70; 1.78 mm FKM ring in a half-dovetail groove round the slot
    fp = rbox(-80, 80, -cy - 8, -cy, lz0 - 2, lz1, 3)                   # top at the lid's top: clears the front lid screws' heads
    hd_r = 1.5
    hd_w, hd_h = [2 * v for v in fit_loop((dw_ + 1.5, 4.5), hd_r, 1.5, 0.5)[0]]   # groove inner wall: >= 1 mm outside the slot (107 x 6, z 125..131)
    fp = fp.cut(dovetail_loop((0, -cy, (dz0 + dz1) / 2), (0, 1, 0), (1, 0, 0), hd_w, hd_h, hd_r, F["width"], F["depth"], MP.DOVETAIL_DEG))
    for sx in (-1, 1):
        fp = fp.cut(cyl(QT["stud_d"] / 2 + 0.25, (sx * x_qt, -cy - 8.01, lz0 + 8.0), "y", 8.02))
    drw = fuse([drw, fp, box(-20, 20, -cy - 20, -cy - 8, dz0 + 1, dz1 - 1), box(-20, -14, -cy - 20, -cy - 8, lz0 + 1, lz1 - 1), box(14, 20, -cy - 20, -cy - 8, lz0 + 1, lz1 - 1)])
    add("Cover-slide drawer (6061, robot pull tab, half-dovetail seal groove)", drw, C["anod"], 7, (0, -200, 0), group="drawer", mat="al6061", bom="A2", section=True)
    add("Cover slide (Ø100 x 2 mm fused silica, NIR II coat, Edmund #29-621; consumable)", cyl(P["slide_d"] / 2, (0, 0, zsl), "z", P["slide_t"]), C["glass"], 7, (0, -200, 0),
        group="drawer", mat="fused_silica", bom="A2", opacity=0.5, section=True)
    per = loop_perimeter((hd_w / 2, hd_h / 2), hd_r)
    pk = MP.pick_ring(per)
    add(f"Drawer O-ring (FKM 75A {pk[0]} in a half-dovetail groove, seals on the lid's front face)",
        ring_loop("y", (0, 0, (dz0 + dz1) / 2), (hd_w / 2 + 0.1, hd_h / 2 + 0.1), 1.5, (-cy - F["depth"], -cy), hd_r + 0.1), C["black"], 7, (0, -200, 0), group="drawer", mat="fkm", bom="A2")
    GLANDS["drawer"] = dict(kind="face", ring=pk[0], cs=1.78, depth=F["depth"], width=F["width"], inner_perimeter=per, groove_mat="al", T=60.0, dovetail=True,
                            closure="cover-slide drawer on the lid's front face")
    qs = [fuse([cyl(QT["head_d"] / 2, (sx * x_qt, -cy - 8.0 - QT["head_t"], lz0 + 8.0), "y", QT["head_t"]),
                cyl(QT["stud_d"] / 2, (sx * x_qt, -cy - 8.0, lz0 + 8.0), "y", 8.0 + QT["rec_l"] - 1.0)]) for sx in (-1, 1)]
    add(f"Drawer latches: 2 x {QT['label']} studs ({QT['pn'] or 'envelope'})", comp(qs), C["ss"], 7, (0, -200, 0), group="drawer", mat="ss304", mass_kg=0.02, bom="A2", mcm=QT["pn"])
    add(f"Drawer latch receptacles in the lid (2 x {QT['label']})", comp([tube(QT["rec_d"] / 2, QT["stud_d"] / 2, (sx * x_qt, -cy, lz0 + 8.0), "y", QT["rec_l"]) for sx in (-1, 1)]),
        C["ss"], 7, (0, -200, 0), mat="ss304", mass_kg=0.01, bom="A2")
    add("Drawer-closed sensor (inductive M12, on the lid's front face, sees the plate's end)", cyl(6.0, (84.0, -cy - 7.0, lz0 + 8.0), "x", 30.0), C["blue"], 7, (0, -200, 0), mat="misc", mass_kg=0.02, bom="A1")
    kx0, kx1, ky0, ky1 = P["knife"]                        # outside the Ø88 bore, as long as it is wide (was x +/-32, y -42..-36)
    add("Gas knife (cover-slide purge, 316L)", box(kx0, kx1, ky0, ky1, lz0 - 14, lz0 - 8), C["ss"], 7, (0, 0, 200), mat="ss316l", bom="L7", section=True)
    # chute ends 37 mm above the floor so the deeper (31 mm) blade holder passes under it
    chute = box(xd - 6, xd + 6, -P["dose_y"], P["dose_y"], 37, lz0).cut(box(xd - 4.5, xd + 4.5, -P["dose_y"] + 1.5, P["dose_y"] - 1.5, 36, lz0 + 1))
    add("Dose chute (316L)", chute, C["ss"], 7, (0, 0, 260), mat="ss316l", bom="M4", section=True)
    # metering base (fixed): fluted roller along Y over the full Ø75 dose line, its own shaft seal and stepper; the
    # reservoirs dock on top. Each reservoir's outlet slot (45 / 70 / 95 mm) sets the active dose length.
    zd = lz1 + 44.0                                         # dock face
    dox, doy = MP.DOCK_OPENING
    mb = rbox(xd - 17, xd + 17, -62, 62, lz1, zd, 3).cut(box(xd - dox / 2, xd + dox / 2, -doy / 2, doy / 2, zd - 10, zd + 1))   # dose opening into the roller
    mb = mb.cut(box(xd - 17.01, xd - 14, -28, -8, zd - 22, zd - 3))                     # NFC antenna pocket in the -x side face (outside the seals)
    rzc = lz1 + 28.0
    mb = mb.cut(cyl(4.0, (xd, 62.0 - FERRO_S["nose_l"], rzc), "y", FERRO_S["nose_l"] + 0.5)).cut(cyl(3.0, (xd, 62.0 - 25.0, rzc), "y", 25.0 - FERRO_S["nose_l"] + 0.1))
    mb = mb.cut(tube(4.75 + 2.3, 4.75, (xd, 62.0 - 1.35, rzc), "y", 1.36))           # 2-012 face groove for the roller feedthrough
    mb = fuse([mb, rbox(xd - 17, xd + 17, -72, -60, lz1, lz1 + 8, 3), rbox(xd - 17, xd + 17, 60, 72, lz1, lz1 + 8, 3)])   # screw tabs
    # face O-rings: under the base round the lid's 12 x 100 dose slot, and in the dock face round the dose opening (reservoir seal)
    hi_m = fit_loop((dox / 2 + 1.5, doy / 2 + 1.5), 1.5, 2.0, 0.5)[0]
    mb = mb.cut(ring_loop("z", (xd, 0, 0), hi_m, F["width"], (lz1 - 0.01, lz1 + F["depth"]), 1.5))
    mb = mb.cut(ring_loop("z", (xd, 0, 0), hi_m, F["width"], (zd - F["depth"], zd + 0.01), 1.5))
    add("Metering base (6061, fluted roller over a 100 mm dose line, two FKM face O-rings)", mb, C["alu"], 7, (0, 0, 300), mat="al6061", bom="M4", section=True)
    per = loop_perimeter(hi_m, 1.5)
    pk = MP.pick_ring(per)
    add(f"Metering-base O-ring on the lid (FKM 75A {pk[0]}, round the dose slot)", ring_loop("z", (xd, 0, 0), hi_m, F["width"] - 0.3, (lz1, lz1 + F["depth"]), 1.5),
        C["black"], 7, (0, 0, 300), mat="fkm", bom="M4")
    add(f"Metering-base dock-face O-ring (FKM 75A {pk[0]}, seals the reservoir's base plate)", ring_loop("z", (xd, 0, 0), hi_m, F["width"] - 0.3, (zd - F["depth"], zd), 1.5),
        C["black"], 7, (0, 0, 300), mat="fkm", bom="M4")
    GLANDS["metering_base"] = dict(kind="face", ring=pk[0], cs=1.78, depth=F["depth"], width=F["width"], inner_perimeter=per, groove_mat="al", T=45.0,
                                   closure="metering base on the lid (4 x M4)")
    GLANDS["reservoir_dock"] = dict(kind="face", ring=pk[0], cs=1.78, depth=F["depth"], width=F["width"], inner_perimeter=per, groove_mat="al", T=45.0,
                                    closure="reservoir base plate on the dock face (wedge rails + detent)")
    add("NFC reader antenna (in the dock's side face, reads the tag on the reservoir plate's edge)", box(xd - 16.5, xd - 14.0, -27.5, -8.5, zd - 21.5, zd - 3.5), C["pcb"], 7, (0, 0, 300), mat="misc", mass_kg=0.01, bom="A1")
    # rails with 2 mm lips over the plate's edges; the lips' undersides carry the 2 deg docking ramps (not drawn: 0.5 mm over 15 mm)
    add("Dovetail rails for the reservoirs (lips pull the plate onto the dock O-ring)",
        comp([fuse([box(xd - 19, xd - 15, -62, 62, zd, zd + 6), box(xd - 19, xd - 13, -62, 62, zd + MP.GATE_T, zd + 6)]),
              fuse([box(xd + 15, xd + 19, -62, 62, zd, zd + 6), box(xd + 13, xd + 19, -62, 62, zd + MP.GATE_T, zd + 6)])]), C["ss"], 7, (0, 0, 320), mat="ss316l", bom="M4")
    rzc = lz1 + 28.0                                        # roller axis; the stepper clears the lid screws
    FS_ = FERRO_S
    yb = 62.0                                                           # metering base back face
    rft = fuse([cyl(FS_["nose_d"] / 2 - 0.02, (xd, yb - FS_["nose_l"], rzc), "y", FS_["nose_l"]), cyl(FS_["body_d"] / 2, (xd, yb, rzc), "y", FS_["body_l"]),
                cyl(FS_["shaft_d"] / 2, (xd, yb + FS_["body_l"], rzc), "y", FS_["air_shaft"]),
                cyl(FS_["shaft_d"] / 2, (xd, yb - FS_["nose_l"] - FS_["vac_shaft"], rzc), "y", FS_["vac_shaft"])])
    add(f"Roller shaft: {FS_['label']} in the metering base (M8 x 1 nose; FKM face O-ring)", rft, C["anod"], 7, (0, 160, 300), mat="misc", mass_kg=0.06, bom="M4", mcm=FS_["pn"])
    add(f"Roller feedthrough O-ring (FKM 75A {FS_['oring']}, under the housing's shoulder)", tube(7.0, 4.75, (xd, yb - 1.32, rzc), "y", 1.32), C["black"], 7, (0, 160, 300), mat="fkm", bom="M4")
    GLANDS["roller_feedthrough"] = dict(kind="face", ring=FS_["oring"], cs=1.78, depth=1.32, width=2.3, groove_id=9.5, groove_mat="al", T=45.0,
                                        closure="roller feedthrough in the metering base")
    ys = yb + FS_["body_l"] + FS_["air_shaft"] + 26.0                    # stepper face: the 6627T91 shaft is 24 mm + 2 mm pilot                    # stepper face: room for a 5 to 5 mm coupling
    add("Roller drive coupling (5 mm to 5 mm)", tube(6.0, 2.5, (xd, yb + FS_["body_l"] + 1.0, rzc), "y", FS_["air_shaft"] + 23.0), C["steel"], 7, (0, 160, 300), mat="steel", bom="M4")
    add("Dosing stepper (NEMA 17)", place(VP.mcm_6627T91(), (xd, ys, rzc), (1, 0, 0), (0, -1, 0)), C["motor"], 7, (0, 160, 300), mat="misc", mass_kg=0.32, bom="M4", mcm="6627T91")
    add("Side reservoir port (KF-16 flange machined in the 6061 base, blanked; reserved for a >= 500 cm3 reservoir beside the chamber with an auger)",
        place(kf_stub(16, 18), (xd - 17 - 18, 35, rzc), (0, 1, 0), (-1, 0, 0)), C["ss"], 7, (-120, 0, 0), mat="ss304", bom="R1")
    add("Reservoir-docked sensor (inductive M12, at the back of the dock)", cyl(6.0, (xd, 60.0, zd + 14.0), "y", 30.0), C["blue"], 7, (0, 160, 300), mat="misc", mass_kg=0.02, bom="A1")
    _RES = dict(ML.add_reservoir(sys.modules[__name__], add, reservoir, xd, zd, 7), key=reservoir)
    # B3 doses from the L reservoir through an outlet insert (2026-12-09, tensile-bars.md §10.3): two 304 plugs over the ends of its 95 mm
    # slot, in the wedge's bottom, leave a 70 mm dose line over the 51 mm plate (one 80 % fill, 250 g, covers a build's 187 g)
    rs_ = MP.MODULES[module].get("res_slot")
    if rs_ and reservoir == MP.MODULES[module]["reservoir"]:
        r_ = MP.RESERVOIRS[reservoir]
        zi_ = zd + MP.GATE_T
        w_ = MP.SLOT_W / 2 - 0.1
        plugs = [box(xd - w_, xd + w_, rs_ / 2, r_["slot"] / 2, zi_, zi_ + 8.0), box(xd - w_, xd + w_, -r_["slot"] / 2, -rs_ / 2, zi_, zi_ + 8.0)]
        add(f"Reservoir {reservoir} outlet insert for {module} (304, two plugs in the wedge's bottom: a {r_['slot']:.0f} mm slot to {rs_:.0f} mm)",
            comp(plugs), C["ss"], 7, (0, 0, 380), group="cartridge", mat="ss304", bom="R1")
    # pull tab (operations.md U1.1, 2026-11-23): the lid's handle fin (x xd +/-4, z 248..258, y -30..30) runs under the enclosed beam tube
    # (y -35.25..-15.25, z 262.7..282.7), so no hand can close on it from the front. The same 8 x 10 mm fin carried 70 mm further
    # forward, to y -100, puts a grip 35-65 mm in front of the tube: a hand pinches it there with the forearm over the optics bridge
    # (bridge top z 232.7), and the robot's reservoir fingers close on it as they did on the handle. Same plane (z 248..258) for S, M
    # and L; it rides out with the reservoir through the bridge's slot. Screwed to the handle fin (2 x M3, not drawn).
    # over the M and L lids (half-length 37.2 / 56.2 > 30) the tab is a web above the lid's top and its two M3 heads (top + 3 mm)
    tab = box(xd - 4, xd + 4, RES_TAB["y"][0], RES_TAB["y"][1], RES_TAB["z"][0], RES_TAB["z"][1])
    oy_ = MP.RESERVOIRS[reservoir]["iy"] / 2 + 1.2
    if oy_ > -RES_TAB["y"][1]:
        tab = tab.cut(box(xd - 5, xd + 5, -oy_ - 1.0, RES_TAB["y"][1] + 1.0, RES_TAB["z"][0] - 1.0, _RES["frame_top"] + 4.0 + 3.6))
    add(f"Reservoir {reservoir} pull tab (6061, 8 mm fin, the lid's handle carried 70 mm forward, in front of the beam tube)",
        tab, C["anod"], 7, (0, 0, 420), group="cartridge", mat="al6061", bom="R1")
    add("Load cell (single-point, 2 kg, carries the dock rails: reservoir inventory)", box(xd + 17, xd + 30, -6, 6, lz1, zd), C["ss"], 7, (0, 0, 380), mat="steel", bom="M4", mcm="LOADCELL_SP")
    d = (V(0, 0, 0) - cam_p).normalized()
    up = d * -1
    # camera viewport (item 10; optics.md §8.5): the Ø30 bore runs on the line of sight through the lid and the boss up to a Ø20
    # aperture under the Ø1 in. window. The bore's ellipse on the lid's top face is 30 x 35.7, so the adapter's face O-ring
    # moves out to a groove of ID 42 (2-030 FKM, 2.4 % stretch) on a Ø64 adapter (was 2-022 on Ø50, which the Ø30 bore cuts), and
    # the window sits on a 1 mm FKM flat gasket (ID 21) instead of a 2-017 O-ring, whose groove (ID 17.6) a Ø20 aperture would
    # cut. 4 x M3 screws on a Ø56 circle (not drawn); a retaining ring bottoms on the boss over a 1 mm FKM flat ring.
    r_ag = 21.0                                            # adapter groove inner radius (bore ellipse half-length 17.8 + 3.2 land)
    adp = cyl(32, (75, -45, lz1), "z", 12)
    t_b0 = 12.0 / up.z                                     # where the line of sight leaves the adapter's top face
    bl_ = 26.0
    t_top = t_b0 + bl_
    rb_, ra_ = P["cam_bore_d"] / 2, P["cam_ap_d"] / 2
    # the Ø38 boss runs down to the lid's top face (trimmed there), so its wall closes on the adapter all round
    bcyl = cq.Solid.makeCylinder(rb_ + 4.0, t_top + 30.0, cam_p - up * 30.0, up).intersect(box(-1e3, 1e3, -1e3, 1e3, lz1, lz1 + 300))
    boss = fuse([adp, bcyl, cq.Solid.makeCylinder(rb_ + 4.5, 6.0, cam_p + up * (t_top - 6.0), up)])
    boss = boss.cut(tube(r_ag + F["width"], r_ag, (75, -45, lz1 - 0.01), "z", F["depth"] + 0.01))       # adapter face groove (after the fuse)
    boss = boss.cut(cq.Solid.makeCylinder(rb_, 20 + t_top - 8.5, cam_p - up * 20, up))       # Ø30 bore on the line of sight
    boss = boss.cut(cq.Solid.makeCylinder(ra_, 10, cam_p + up * (t_top - 8.6), up))           # Ø20 aperture under the window
    w_top = cam_p + up * t_top
    zw0 = w_top - up * 3.75                                                                      # window seat (3 mm window + 0.75 squeezed ring)
    boss = boss.cut(cq.Solid.makeCylinder(12.8, 4.51, zw0 - up * 0.75, up))                    # window + its 0.75 mm gasket below
    add("Camera viewport adapter + boss (6061; Ø30 bore on the line of sight, Ø20 aperture, Ø1 in. window; FKM seals)", boss, C["anod"], 7, (0, 0, 300), mat="al6061", bom="M6")
    pk_c = MP.pick_ring(2 * math.pi * r_ag)
    add(f"Camera adapter O-ring (FKM 75A {pk_c[0]}, face seal on the lid)", tube(r_ag + F["width"] - 0.3, r_ag, (75, -45, lz1), "z", F["depth"]), C["black"], 7, (0, 0, 300), mat="fkm", bom="M6")
    add("Camera window (Ø1 in. x 3 mm fused silica; FESH0950 short-pass filter behind it in the lens)", cq.Solid.makeCylinder(12.7, 3.0, zw0, up), C["glass"], 7, (0, 0, 330), mat="fused_silica", bom="M6", opacity=0.5)
    add("Camera window gasket, under the window (FKM 75A sheet, 1.0 mm, squeezed to 0.75; ID 21)", cq.Solid.makeCylinder(12.6, 0.75, zw0 - up * 0.75, up).cut(cq.Solid.makeCylinder(P["cam_ring_d"] / 2, 1.0, zw0 - up * 0.85, up)),
        C["black"], 7, (0, 0, 330), mat="fkm", bom="M6")
    add("Camera window flat ring (FKM 75A sheet, 1.0 mm, squeezed to 0.75)", cq.Solid.makeCylinder(12.6, 0.75, zw0 + up * 3.0, up).cut(cq.Solid.makeCylinder(P["cam_ring_d"] / 2, 1.0, zw0 + up * 2.9, up)),
        C["black"], 7, (0, 0, 330), mat="fkm", bom="M6")
    rr_c = cq.Solid.makeCylinder(16.5, 3.0, w_top, up).cut(cq.Solid.makeCylinder(P["cam_ring_d"] / 2, 3.2, w_top - up * 0.1, up))
    add("Camera window retaining ring (bottoms metal-to-metal on the boss)", rr_c, C["anod"], 7, (0, 0, 335), mat="al6061", bom="M6")
    GLANDS["camera_adapter"] = dict(kind="face", ring=pk_c[0], cs=1.78, depth=F["depth"], width=F["width"], groove_id=2 * r_ag, groove_mat="al", T=45.0, closure="camera adapter on the lid")
    cam_base = w_top + up * 3.0
    cam = comp([cq.Solid.makeCylinder(15, 38, cam_base, up),
                place(box(-19, 19, -19, 19, 0, 8), (cam_base + up * 38).toTuple(), (0, 1, 0), up.toTuple())])
    add("Layer camera (Pi HQ + C-mount lens)", cam, C["black"], 7, (0, 0, 340), mat="misc", mass_kg=0.15, bom="M6")
    # both screw into SAE-4 (7/16-20) O-ring-boss ports in the lid, each sealed by an AS568-904 FKM O-ring in the port's chamfer
    # McMaster 3861N11 on BOM G7's SAE-4 x 1/4 NPT adapter (vendor_parts.transmitter_on_sae4, oem-parts.md round 6): its cable
    # gland ends at lz1 + 73.75, 1.25 mm under the optics bridge, so its lead has no room to leave upward (open question)
    add("Pressure transducer (7/16-20 SAE-4 O-ring-boss port; McMaster 3861N11 on an SAE-4 x 1/4 NPT adapter)", VP.transmitter_on_sae4().translate(V(100, 50, lz1)),
        C["black"], 7, (0, 0, 300), mat="ss316l", mass_kg=0.17, bom="G7", mcm="TRANSDUCER")
    add("Overpressure relief valve (316 SS, FKM seat, +34 mbar; SAE-4 O-ring-boss port)", comp([cyl(5.5, (40, 70, lz1 - 9.0), "z", 9.0), cyl(7.9, (40, 70, lz1), "z", 10), cyl(9, (40, 70, lz1 + 10), "z", 28)]), C["ss"], 7, (0, 0, 300), mat="ss316l", bom="G7", mcm="RELIEF")
    GLANDS["sae4_ports"] = dict(kind="sae", ring="3-904", cs=1.83, n=4, closure="SAE-4 O-ring-boss ports: argon in, O2 sample, transducer, relief valve")

    # ===================== 8. Drop-down door =====================
    dy1 = -cy
    dy0 = dy1 - 15.0
    # door seal (item 2): 1.78 mm FKM 75A cord (spliced ring) in a half-dovetail groove, Parker depth 1.32, width 2.3; the
    # groove's centre line is the old 232 x 104 rectangle. Two ears at mid-height carry the draw latches' brackets (since 2026-11-23).
    LT = LATCH_1807A61
    zl_c = 54.0                                            # latch centre line at the seal's centroid height (seals.md); since
                                                           # 2026-11-25 the hinge holds the bottom edge too (see the hinge below)
    ex_ = LATCH_POS["ear_x"]                               # ears end at x +/-146 (were +/-156): the latch brackets bolt to their front faces
    door = fuse([rbox(-124, 124, dy0, dy1, -6, 114, 6, "|Y")] + [box(124.0, ex_, dy0, dy1, zl_c - 18.0, zl_c + 18.0), box(-ex_, -124.0, dy0, dy1, zl_c - 18.0, zl_c + 18.0)])
    dw_in, dh_in, dr_in = 232.0 - 2.3, 104.0 - 2.3, 4.4
    door = door.cut(dovetail_loop((0, dy1, 54.0), (0, 1, 0), (1, 0, 0), dw_in, dh_in, dr_in, F["width"], F["depth"], MP.DOVETAIL_DEG))
    add("Chamber door (6061-T6, 15 mm, drops down; half-dovetail seal groove, latch ears)", door, C["alu"], 8, (0, -240, 0), group="door", mat="al6061", bom="G1", mcm="PLATE_CHAMBER", section=True)
    add("Door O-ring (FKM 75A 1.78 mm cord, vulcanized splice, in a half-dovetail groove)",
        ring_loop("y", (0, 0, 54.0), (dw_in / 2 + 0.1, dh_in / 2 + 0.1), 1.5, (dy1 - F["depth"], dy1), dr_in + 0.1), C["black"], 8, (0, -200, 0), group="door", mat="fkm", bom="G8", mcm="ORING_CORD", section=True)
    GLANDS["door"] = dict(kind="face", ring="cord", cs=1.78, depth=F["depth"], width=F["width"], inner_perimeter=loop_perimeter((dw_in / 2, dh_in / 2), dr_in),
                          groove_mat="al", T=60.0, dovetail=True, closure="chamber door")
    hy, hz = dy0 - 6.0, -12.0                              # hinge axis (parallel to X) in front of the door's bottom edge
    DOOR_HINGE = (hy, hz)
    hx = (-100.0, 80.0)
    leaves = []
    for x in hx:                                           # door leaf + middle knuckle, rotates with the door
        # round pin hole (2026-11-25; it was a +/-0.6 mm slot so the door floated and the latches alone set the squeeze). The latches
        # pull 12 mm outboard of the ears' tips, where the door bears on the chamber, so on their own they pry the door off its seal:
        # 15 % squeeze at the top and bottom centres with 1.2 kN latches (door_seal_fea.md D1200). With the hinge holding the bottom
        # edge on its land, 23.6-25.8 % at 0.75 kN (E750). Reamed for a close-fit pin; drawn Ø5.2 like the chamber's knuckles.
        kslot = cyl(2.6, (x - 1, hy, hz), "x", 22)
        leaves += [box(x, x + 20, dy0 - 3, dy0, hz + 5, 30), cyl(6, (x, hy, hz), "x", 20).cut(kslot)]
    add("Door hinge leaves + knuckles (304 SS, round pin holes: the hinge holds the door's bottom edge on its land)", comp(leaves), C["ss"], 8, (0, -240, 0),
        group="door", mat="ss304", bom="G1", mcm="1151A87", section=True)
    blocks = []
    for x in hx:                                           # outer knuckles bolted to the chamber's front face, on shims chosen at assembly
        for xa, xb in ((x - 12.0, x - 0.5), (x + 20.5, x + 32.0)):    # so the shut door's bottom land just touches (the shims are not drawn)
            blocks.append(fuse([box(xa, xb, hy, dy1, zf, hz), cyl(6, (xa, hy, hz), "x", xb - xa)]).cut(cyl(2.6, (xa - 1, hy, hz), "x", xb - xa + 2)))
    add("Door hinge knuckles on the chamber (304 SS, shimmed at assembly so the shut door's land just touches)", comp(blocks), C["ss"], 8, (0, -240, 0),
        mat="ss304", bom="G1", mcm="1151A87", section=True)
    # 17-4 PH (2026-11-25, assembly run 10): magnetic, so the robot's pin pusher holds a pin by its end face on a magnet
    # (analysis/assembly/tooling.pin_pusher), and harder than the 304 knuckles (316 on 304 galls)
    add("Hinge pins (Ø5, 17-4 PH)", comp([cyl(2.5, (x - 12.0, hy, hz), "x", 44) for x in hx]), C["steel"], 8, (0, -240, 0), mat="ss174ph", bom="G1",
        section=True)
    # Door balance (decisions.md item 11, decided 2026-12-05; analysis/door/door_hold.py). With the latches, their brackets and
    # actuators on it (2026-11-23) the door is 2.30 kg and its centre of mass is 5.2 mm in front of the hinge line when shut, so once
    # unlatched gravity opens it: 0.12 N m at 0 deg, 1.57 N m at most (near 86 deg); released from shut it reached 1.89 m/s at the
    # free edge (fold of 2026-12-05). A torsion spring at each end of the hinge axis cancels gravity to within about +/-0.25 N m over
    # 0-95 deg, and a friction pack at the right end (1.1 N m, set at assembly) holds the door wherever it is left: latched or not,
    # air and power on or off, and still with one spring broken. Nothing has to be switched or released for it to hold, so there is
    # no state in which the door swings free. The door drive (cad/automation.py) and a hand or the robot on the handle (about 12 N)
    # move it against the friction. Each end: a 6 mm 6061 crank screwed to the door's end face (after the hinge pins are in: the pins
    # go in from the outer sides along this axis) carries an arbor inside the spring; the spring's axial ends sit in a hole in the
    # crank and one in the fixed seat (right: the housing; left: a plate on the door drive's face); a 1 mm cover tube on the fixed
    # side keeps fingers off the coils. Right end: a Ø12 shaft from the crank runs through the housing, flanged onto the chamber's
    # right side face; a friction facing on each face of the housing, preloaded by two disc springs and a lock nut.
    DB = DOOR_BALANCE
    xc0, xc1 = DB["x_crank"]
    xs0, xs1 = DB["x_spring"]
    xh0, xh1 = DB["x_housing"]
    ra, rs = DB["arbor_r"], DB["shaft_r"]
    rw0, rw1 = DB["washer_r"]
    ro_s, ri_s = DB["coil_D"] / 2 + DB["wire_d"] / 2, DB["coil_D"] / 2 - DB["wire_d"] / 2
    # crank: the door's own section over z -6..26 on its end face (0.5 mm short of the chamber's front face), a web down to the axis
    # and a Ø18 hub round it (every point of the web and hub is within 15 mm of the axis, inside the 21 mm to the chamber's front
    # face, so it sweeps clear of the chamber)
    crank_r = fuse([box(xc0, xc1, dy0, dy1 - 0.5, -6.0, 26.0), box(xc0, xc1, hy, dy0 + 4.0, hz, -2.0), cyl(9.0, (xc0, hy, hz), "x", xc1 - xc0)])
    arbor_r = cyl(ra, (xc1, hy, hz), "x", xs1 - 0.6 - xc1)                               # x 130..154.4
    shaft_r = cyl(rs, (xc1, hy, hz), "x", 176.5 - xc1)                                   # Ø12, through the housing to the nut
    add("Door balance cranks (2 x 6061, 6 mm, screwed to the door's end faces with 2 x M4; the spring's moving end sits in a hole in each)",
        comp([crank_r, crank_r.mirror("YZ").cut(cyl(3.0, (-xc1 - 1.0, hy, hz), "x", 8.0))]), C["alu"], 8, (0, -240, 0), group="door", mat="al6061", bom="G1",
        section=True)
    arbor_l = cyl(ra, (-xs1 + 0.6, hy, hz), "x", xs1 - 0.6 - xc1).cut(cyl(3.0, (-xs1, hy, hz), "x", xs1 - xc1 + 1.0))
    add("Door balance shaft, right (303 SS: Ø23 arbor in the spring, Ø12 through the housing, M12 x 1 end) and left arbor (6061 sleeve on the door drive's shaft)",
        comp([fuse([arbor_r, shaft_r]), arbor_l]), C["ss"], 8, (0, -240, 0), group="door", mat="ss304", bom="G1", section=True)
    spr = [tube(ro_s, ri_s, (xs0, hy, hz), "x", xs1 - xs0), tube(ro_s, ri_s, (-xs1, hy, hz), "x", xs1 - xs0)]
    add(f"Door balance springs (2 x torsion spring, 302 SS wire Ø{DB['wire_d']:g}, mean Ø{DB['coil_D']:g}, {DB['body_turns']:g} turns, axial ends; "
        f"{door_spring_rate():.2f} N m/rad each, wound {DB['preload_deg']:g} deg at shut; drawn as their envelope)", comp(spr), C["steel"], 8, (0, -240, 0),
        mat="ss304", mass_kg=2 * 0.030, bom="G1", section=True)
    rc0, rc1 = DB["cover_r"]
    covers = [tube(rc1, rc0, (xs0, hy, hz), "x", xh0 - xs0), tube(rc1, rc0, (-xh0 + 0.8, hy, hz), "x", xh0 - 0.8 - xs0)]
    add("Door balance spring covers (2 x 1 mm 304 SS tube on the fixed side: fingers stay off the coils)", comp(covers), C["ss"], 8, (0, -240, 0),
        mat="ss304", bom="G1", section=True)
    # right housing: a block round the axis (y -148..-116, z -28..4) with a flange behind it on the chamber's right side face, under the
    # right strike (z <= 4); bore Ø12.2 for the shaft (a flanged bronze bushing in it, not drawn)
    hsg = fuse([box(xh0, xh1, hy - 16.0, hy + 16.0, hz - 16.0, hz + 16.0), box(xh0, xh0 + 4.0, hy + 16.0, -80.0, -18.0, 4.0)])
    hsg = hsg.cut(cyl(rs + 0.1, (xh0 - 1.0, hy, hz), "x", xh1 - xh0 + 2.0))
    add("Door balance housing, right (6061; the spring's fixed end in it, flanged onto the chamber's right side face with 2 x M5)", hsg, C["alu_dark"], 8,
        (120, -240, 0), mat="al6061", bom="G1", section=True)
    fw = [tube(rw1, rw0, (xh0 - 1.5, hy, hz), "x", 1.4), tube(rw1, rw0, (xh1 + 0.1, hy, hz), "x", 1.4)]
    add("Door friction facings (2 x slip-clutch facing, Ø22 x Ø12.2 x 1.4, keyed to the housing, one on each face; friction about 0.25-0.4 on steel)", comp(fw),
        C["brass"], 8, (120, -240, 0), mat="misc", mass_kg=0.002, bom="G1", section=True)
    pack = comp([tube(rw1, rw0, (xh1 + 1.6, hy, hz), "x", 1.0), tube(12.5, rw0 + 0.1, (xh1 + 2.7, hy, hz), "x", 3.0),
                 tube(10.5, rs, (xh1 + 5.8, hy, hz), "x", 5.2)])
    add("Door friction pack: steel washer, 2 disc springs (Ø25 x Ø12.2) and an M12 x 1 lock nut on the right shaft, set to 1.1 N m at assembly",
        pack, C["steel"], 8, (120, -240, 0), group="door", mat="steel", mass_kg=0.015, bom="G1", section=True)
    # draw latches (McMaster 1807A61, 800 lb, adjustable grip), mirrored onto the door (operations.md U2.2, 2026-11-23): each latch sits on a
    # bracket bolted to the front face of a door ear and points forward, so its lever is in front of the door at y -207, ahead of the
    # front-right optics post (x 180..240, y -185..-125) that hid the right latch when it was on the chamber's side face. The strike moved
    # to the chamber's side face, 35..63 mm behind the latch (the 1807A61's latching distance). The pull is still straight back (+y) on
    # the ears at the seal's centroid height (z 54), one each side of the door's centre line (x +/-158), so the resultant stays at the
    # seal's centroid. Set each to ~0.75 kN and no more (door_seal_fea.md, 2026-11-25): the pull line is 12 mm outboard of the ears' tips,
    # so extra preload goes into prying the door about them, not into the seal.
    # This also takes the left latch off the chamber's left side face, out of the recoater feedthrough's way to the front (M8.4).
    lb_ = LT["body_L"]
    xb0, xb1 = LATCH_POS["bracket_x"]                      # bracket: 6 mm plate (x 140..146) on an 18 x 6 foot on the ear's front face
    yb0 = dy0 - LATCH_POS["bracket_len"]
    brk = fuse([box(xb1 - 6.0, xb1, yb0, dy0, zl_c - 20.0, zl_c + 46.0), box(xb0, xb1, dy0 - 6.0, dy0, zl_c - 18.0, zl_c + 18.0)])
    add("Draw-latch brackets on the door's ears (2 x 6061, 6 mm plate on a foot bolted to each ear's front face)", comp([brk, brk.mirror("YZ")]), C["alu_dark"], 8,
        (0, -240, 0), group="door", mat="al6061", bom="G1", section=True)
    lat_r = box(xb1, xb1 + LT["H"], dy0 - 1.0 - lb_, dy0 - 1.0, zl_c - LT["W"] / 2, zl_c + LT["W"] / 2)
    add(f"Draw latches on the door's latch brackets, pointing forward (2 x McMaster 1807A61, 304 SS, {LT['rating_N'] / 1000:.1f} kN rated, preload set to ~0.75 kN)",
        comp([lat_r, lat_r.mirror("YZ")]), C["ss"], 8, (0, -240, 0), group="door", mat="ss304", mass_kg=2 * 0.25, bom="G1", mcm="1807A61", section=True)
    ys0_, ys1_ = LATCH_POS["strike_y"]
    strike = [box(cx, cx + 3.0, ys0_, ys1_, zl_c - 14.0, zl_c + 14.0), box(-cx - 3.0, -cx, ys0_, ys1_, zl_c - 14.0, zl_c + 14.0)]
    add("Draw-latch strikes on the chamber's side faces (1807A61 strike plates)", comp(strike), C["ss"], 8, (0, -240, 0), mat="ss304", mass_kg=2 * 0.03, bom="G1",
        mcm="1807A61", section=True)
    add("Door handle", comp([cyl(5, (-30, dy0, 95), "-y", 26), cyl(5, (30, dy0, 95), "-y", 26), cyl(6, (-36, dy0 - 26, 95), "x", 72)]), C["anod"], 8, (0, -260, 0), group="door", mat="al6061", bom="G1", section=True)

    # ===================== 9. Optics =====================
    zb0_, zb1_ = P["z_bridge0"], P["z_bridge1"]
    br = box(-360, 245, -190, 180, zb0_, zb1_)
    br = br.cut(cyl(P["lens_d"] / 2 + 3, (0, 0, zb0_ - 1), "z", 27))
    br = br.cut(box(xd - 28, xd + 28, -191, 60, zb0_ - 1, zb1_ + 1))       # slot: the reservoirs (up to 50 x 112 mm) slide out to the front
    br = br.cut(cyl(40, (112, -66, zb0_ - 1), "z", 27))                     # clearance for the layer camera
    add("Optics bridge (6061, 25 mm)", br, C["alu"], 9, (0, 0, 260), mat="al6061", bom="F5")
    pst = []
    for x in (-345.0, 180.0):
        for y in (-185.0, 115.0):
            t_ = box(x, x + 60, y, y + 60, zb1, zb0_).cut(box(x + 5, x + 55, y + 5, y + 55, zb1 + 10, zb0_ - 10))
            pst.append(t_)
    add("Optics bridge posts (60 x 60 x 5 square 6061 tube, 10 mm end caps TIG-welded in)", comp(pst), C["alu_dark"], 9, (0, 0, 200), mat="al6061", bom="F5")
    zl0 = P["z_lens0"]
    lens = VP.thorlabs_fth160_1064().translate(V(0, 0, zl0))
    add("f-theta lens, f = 160 mm (Thorlabs FTH160-1064)", lens, C["black"], 9, (0, 0, 300), mat="misc", mass_kg=0.8, bom="L6")
    # focus (optics.md §8.1 and §9.3): the lens sits 3.58 mm higher than its flange focal length so the 9.53 mm window and the 2 mm
    # slide put the focus on the powder. Its shoulder (z_lens0 + 9.2) bears on a 2.83 mm stack of ring shims (ID 85.5, OD 105,
    # laser-cut from McMaster 18-8 shim stock 95055K25 0.5 mm, 95055K19 0.25 mm and 95055K13 0.1 mm: McMaster has no ring shim over
    # 80 mm ID; 5 x 0.5 + 1 x 0.25 + 1 x 0.1 = 2.85 mm, 0.02 mm off) under a 13 mm adapter ring: 0-6 mm of shims moves the lens
    # 2.83 mm up to 3.17 mm down (burn test, optics.md §4.2); the M85x1 thread engages 6.5-12.5 mm over that range (9.67 mm nominal)
    zsh = zl0 + 9.2
    add(f"f-theta focus shims (85.5 x 105 rings cut from McMaster 95055K25 / K19 / K13 18-8 shim stock; {P['lens_shim']:.2f} mm nominal stack: "
        f"0-6 mm: lens {P['lens_shim']:.2f} mm up to {6 - P['lens_shim']:.2f} mm down)",
        tube(52.5, 42.75, (0, 0, zsh), "z", P["lens_shim"]), C["steel"], 9, (0, 0, 270), mat="ss304", bom="F5", mcm="95055K25")
    add("f-theta adapter ring (6061, 13 mm, M85x1 internal thread, bolted under the bridge)", tube(55.0, 42.5, (0, 0, zsh + P["lens_shim"]), "z", P["lens_ring"]),
        C["anod"], 9, (0, 0, 280), mat="al6061", bom="F5")
    zg0 = zb1_ + P["galvo_riser"]
    galvo = VP.scanlab_basicube20().translate(V(0, 0, zg0))
    add("2-axis galvo scan head (SCANLAB basiCube 20)", galvo, C["anod"], 9, (0, 0, 340), mat="misc", mass_kg=3.75, bom="L5")
    # Ø56 bore (was Ø40, 2026-11-25): the lens's Ø53 nose is flush with the bridge top only at 3 mm of shims; with fewer shims
    # (2.83 nominal now, 0 at the top of the range) it rises up to 3.0 mm into the riser, so the bore clears the nose by 1.5 mm
    # radially and the nose stays 2.0 mm under the galvo's base at the top of the range. The scanned beam needs only Ø40
    rs = box(-57.15, 97.85, -71.75, 58.25, zb1_, zg0).cut(cyl(28, (0, 0, zb1_ - 1), "z", P["galvo_riser"] + 2))
    add("Galvo riser plate (6061, 5 mm, Ø56 bore: clears the f-theta's Ø53 nose over the shim range and the scanned beam)", rs, C["alu_dark"], 9, (0, 0, 330),
        mat="al6061", bom="F5")
    # beam line (optics.md §4.5 and §8.4): the collimator lies along x 120 mm behind the galvo's input line; a laser-line mirror
    # folds the beam to -y, through the shutter, onto a 45 deg short-pass dichroic (DMSP1000) that reflects 1070 nm into the
    # galvo. The melt pool's 520-985 nm light comes back de-scanned through the galvo, passes the dichroic and reaches the
    # photodiode behind it: the laser only ever reflects off dielectric HR coats and never crosses a substrate.
    yb_, bz_ = P["beam_y"], P["beam_z"]
    hc = 41.9 / 2                                          # cage-cube half side (VP.thorlabs_cage_cube)
    xD, yC = -155.0, yb_ + 120.0                           # dichroic on the galvo's input line; collimator line (+y)
    ym = (yb_ + yC) / 2                                    # shutter centre on the fold leg
    bt = [tube(9, 7, (xD + hc, yb_, bz_), "x", VP.GALVO_IN[0] - xD - hc),
          tube(9, 7, (xD, yb_ + hc, bz_), "y", ym - 30.0 - yb_ - hc),
          tube(9, 7, (xD, ym + 30.0, bz_), "y", yC - hc - ym - 30.0)]
    add("Enclosed beam tubes (6061, Ø18 x 2: dichroic to galvo, fold leg)", comp(bt), C["anod"], 9, (0, 0, 340), mat="al6061", bom="F5")
    cube_posts = [box(xD - 12, xD + 12, y - 12, y + 12, zb1_, bz_ - hc) for y in (yb_, yC)]
    add("Coaxial-monitoring dichroic (Thorlabs DMSP1000, 45 deg: reflects 1070 nm into the galvo, passes 520-985 nm) in a 30 mm cage cube",
        fuse([VP.thorlabs_cage_cube().translate(V(xD, yb_, bz_)), cube_posts[0]]), C["anod"], 9, (0, 0, 340), mat="misc", mass_kg=0.15, bom="T2")
    add("Fold mirror (Thorlabs NB1-K14, Ø1 in. Nd:YAG laser-line mirror, 45 deg) in a 30 mm cage cube",
        fuse([VP.thorlabs_cage_cube().translate(V(xD, yC, bz_)), cube_posts[1]]), C["anod"], 9, (0, 0, 340), mat="misc", mass_kg=0.15, bom="T2")
    sh = fuse([rbox(xD - 32, xD + 32, ym - 30, ym + 30, bz_ - 26, bz_ + 26, 4), box(xD - 20, xD + 20, ym - 20, ym + 20, zb1_, bz_ - 26)])
    add("Safety shutter + beam dump", sh, C["yellow"], 9, (0, 0, 340), mat="misc", mass_kg=1.2, bom="L4")
    xp0 = xD - hc                                          # dichroic cube's -x face: the photodiode chain runs on along -x
    pdc = [tube(15.25, 12.7, (xp0 - 55.0, yb_, bz_), "x", 55.0), VP.thorlabs_pda36a2().translate(V(xp0 - 55.0, yb_, bz_)),
           box(xp0 - 72.0, xp0 - 60.0, yb_ - 10, yb_ + 10, zb1_, bz_ - 25.4)]
    add("Coaxial photodiode chain (SM1 tube: FESH1000 short-pass, NF1064-44 notch, AC254-050-B lens; Thorlabs PDA36A2)", comp(pdc), C["black"], 9, (0, 0, 340),
        mat="misc", mass_kg=0.35, bom="T2")
    xc_ = xD - hc - 5.0                                    # collimator output face, beam toward +x
    coll = fuse([VP.ipg_collimator_d25().translate(V(xc_, yC, bz_)), box(xc_ - 90, xc_ - 20, yC - 20, yC + 20, zb1_, bz_ - 15)])
    add("Collimator (IPG affixed, 2.5 mm beam: 96 µm at f = 160; housing drawn as the 5 mm unit, 128 mm + 78 mm strain relief) on V-mount", coll, C["ss"], 9, (0, 0, 340), mat="misc", mass_kg=0.5, bom="L3")
    xe_ = xc_ - 206.0
    # round 9 (2026-11-27): from the laser's rear panel to here, every bend 75-77 mm (IPG: 70 mm at least): fiber_path above
    assert max(abs(a - b) for a, b in zip(fiber_end(), (xe_, yC, bz_))) < 1e-6
    add("Process fiber (armoured, ≥ 70 mm bend radius, drawn at 75-77 mm)", fiber_pipe(xe_, yC, bz_), C["fiber"], 9, (0, 0, 300), mat="misc",
        mass_kg=0.6, bom="L1", module="rack")
    # calibration fixture (optics.md §4.1 and §8.4): a thin water-cooled 500 W head on a stand on the plate, aperture 95 mm above
    # it (31 mm under the slide), for the power through the f-theta, window and slide. The fan-cooled 600 W head (UP55G-600F,
    # 120 x 120 x 135) is taller than the chamber (120). Tagged 'calibration' (+ 'context': not part of the machine's mass,
    # envelope or inventory); analysis/interference.py checks it only in its calibration state.
    zh_ = 95.0
    add("Calibration power head on the plate (Gentec-EO UP55M-500W-H12-D0, water-cooled 500 W, aperture z 95; calibration state only)",
        VP.gentec_up55m_500w().translate(V(0, 0, zh_)), C["black"], 9, (0, -200, 0), mat="misc", mass_kg=0.81, bom="T1", tags=("context", "calibration"))
    std = fuse([cyl(12.0, (0, 0, 0), "z", 6.0), cyl(6.0, (0, 0, 5.9), "z", zh_ - 43.0 - 6.0 - 5.8), box(-30, 30, -30, 30, zh_ - 43.0 - 6.0, zh_ - 43.0)])
    add("Calibration stand for the power head (6061: Ø24 foot on the plate, Ø12 column, 60 x 60 table)", std, C["alu"], 9, (0, -200, 0), mat="al6061", bom="T1",
        tags=("context", "calibration"))

    # ===================== 10. Gas & vacuum module =====================
    g0 = zb1
    # Edwards nXDS6i (BOM G2) from Edwards' dimension drawing (vendor_parts.edwards_nxds6i; oem-parts.md round 6, 2026-11-25): motor
    # end at x 557, fan end toward +x (989), centre line y 150; NW25 inlet on top at (782, 95), NW25 exhaust on the front side (-y)
    # at x 904, z g0 + 145. The 420 x 250 x 270 envelope it replaces had its inlet at (640, 165) and its exhaust on the +x end.
    PUMP_O = (557.0, 150.0, g0)
    add("Dry scroll pump (Edwards nXDS6i, A73501983: 432 x 282 x 302 mm, NW25 inlet and exhaust)", VP.edwards_nxds6i().translate(V(*PUMP_O)), C["alu"], 10, (300, 0, 0),
        mat="misc", mass_kg=26.2, module="gas", bom="G2", mcm="PUMP")
    xpi, ypi = PUMP_O[0] + 225.0, PUMP_O[1] - 55.0
    add("Pump inlet (KF-25)", place(kf_stub(25, 20), (xpi, ypi, g0 + 285 + 20), (1, 0, 0), (0, 0, 1)), C["ss"], 10, (300, 0, 0), mat="ss304", module="gas", bom="G7", mcm="KF25_WELD")
    # McMaster 5169K72 HEPA housing on KF-25 adapters and elbows (vendor_parts.filter_train_5169K72; round 6): axis at (470, -40), side
    # inlet turned to the front; the outlet elbow lands on the unchanged outlet stub below, the inlet stub moves onto the inlet elbow
    add("Sealed cyclone + HEPA housing (McMaster 5169K72 + 9179K14 HEPA element on KF-25 adapters and elbows; cyclone stage not chosen)",
        VP.filter_train_5169K72().translate(V(470, -40, g0)), C["anod"], 10, (0, -300, 0), mat="steel", mass_kg=1.5, module="gas", bom="G5", mcm="FILTER")   # 1.5 kg: estimate (no listed weight)
    fin_ = VP.FILTER_TRAIN_INLET
    add("Filter inlet (KF-25)", place(kf_stub(25, 20), (470 + fin_[0], -40 + fin_[1], g0 + fin_[2] + 20), (1, 0, 0), (0, 0, 1)), C["ss"], 10, (0, -300, 0), mat="ss304", module="gas", bom="G7")
    add("Filter outlet (KF-25)", place(kf_stub(25, 20), (470 + 55 + 20, -40, g0 + 60), (0, 1, 0), (1, 0, 0)), C["ss"], 10, (0, -300, 0), mat="ss304", module="gas", bom="G7")
    bl = fuse([rbox(600, 800, -240, -60, g0, g0 + 200, 12), cyl(40, (700, -150, g0 + 200), "z", 30)])
    add("Sealed side-channel blower (gas-tight, 240 L/min at 2.5-4 kPa: the bed slot, the upper slot and the slide purge; not chosen: envelope)", bl, C["blue"], 10, (0, -300, 0), mat="misc", mass_kg=9.0, module="gas", bom="G4", mcm="BLOWER")
    add("Blower inlet (KF-25)", place(kf_stub(25, 20), (600 - 20, -150, g0 + 60), (0, 1, 0), (-1, 0, 0)), C["ss"], 10, (0, -300, 0), mat="ss304", module="gas", bom="G7")
    add("Blower outlet (KF-25)", place(kf_stub(25, 20), (700, -150, g0 + 230 + 20), (1, 0, 0), (0, 0, 1)), C["ss"], 10, (0, -300, 0), mat="ss304", module="gas", bom="G7")
    o2 = rbox(830, 980, -240, -80, g0, g0 + 210, 6)
    add("Trace O2 analyzer + dew-point transmitter (panel box)", o2, C["white"], 10, (300, 0, 0), mat="misc", mass_kg=5.0, module="gas", bom="G6")
    man = comp([box(420, 535, 150, 280, g0, g0 + 22)] + [fuse([cyl(13, (x, 215, g0 + 22), "z", 45), box(x - 10, x + 10, 205, 225, g0 + 67, g0 + 82)]) for x in (445, 477, 509)])
    add("Argon solenoid manifold (purge / make-up / vent)", man, C["brass"], 10, (0, 300, 0), mat="brass", mass_kg=2.0, module="gas", bom="G7", mcm="8077K237")
    add("Argon pressure regulator + flowmeter", comp([cyl(22, (500, 120, g0), "z", 60), cyl(14, (500, 120, g0 + 60), "z", 40)]), C["brass"], 10, (0, 300, 0), mat="brass", mass_kg=1.2, module="gas", bom="G3")

    # Pirani gauge on a KF-25 tee at the chamber's vacuum port (electrical.md 2026-11-23; no new chamber port: the frame's machining
    # is frozen). The tee clamps to the isolation valve's pump-side flange (x = cx + 18 + 124.2, section 11), its run along +x through
    # the guard's right panel where the vacuum hose passed before, its branch up with a KF-25 to KF-16 reducer and the NW-16 transmitter
    # (G7's Vacuum Research 902377). With the valve open, as in every purge, it reads the chamber through 0.1 m of KF-25.
    xpv = cx + 18 + 124.2
    PIR_TEE = dict(A=38.1, fo=40.0, to=25.4)            # centre-to-face 1.5 in. (assumed: no catalogue drawing read), KF-25 flanges
    xpt = xpv + PIR_TEE["A"]
    prun = tube(PIR_TEE["to"] / 2, PIR_TEE["to"] / 2 - 1.6, (xpv + 11.0, 0, 70.0), "x", 2 * PIR_TEE["A"] - 22.0)
    pbrn = tube(PIR_TEE["to"] / 2, PIR_TEE["to"] / 2 - 1.6, (xpt, 0, 70.0 + 11.0), "z", PIR_TEE["A"] - 22.0)
    # ISO-KF 25 flange ends with the real profile (McMaster weld fitting, vendor_parts.kf_weld_stub), so the clamps seat on the tapers
    pfl = [place(VP.kf_weld_stub(25, 12), (xpv, 0, 70.0), (0, 1, 0), (-1, 0, 0)),
           place(VP.kf_weld_stub(25, 12), (xpv + 2 * PIR_TEE["A"], 0, 70.0), (0, 1, 0), (1, 0, 0)),
           place(VP.kf_weld_stub(25, 12), (xpt, 0, 70.0 + PIR_TEE["A"]), (1, 0, 0), (0, 0, 1))]
    ptee = fuse([prun, pbrn] + pfl).cut(cyl(PIR_TEE["to"] / 2 - 1.6, (xpt, 0, 70.0), "z", PIR_TEE["A"] + 1.0))
    ptee = ptee.cut(cyl(PIR_TEE["to"] / 2 - 1.6, (xpv - 1, 0, 70.0), "x", 2 * PIR_TEE["A"] + 2))
    add("Vacuum line Pirani tee (KF-25 304 SS tee on the isolation valve's pump-side flange)", ptee, C["ss"], 11, (220, 0, 120), mat="ss304",
        mass_kg=0.25, bom="G7", tags=("electrical",))
    zpr = 70.0 + PIR_TEE["A"]
    pred = fuse([cyl(20.0, (xpt, 0, zpr), "z", 5.5), tube(9.0, 7.5, (xpt, 0, zpr + 5.5), "z", 20.0), cyl(15.0, (xpt, 0, zpr + 25.5), "z", 5.5)])
    add("Vacuum line Pirani reducer (KF-25 to KF-16, 304 SS)", pred, C["ss"], 11, (220, 0, 160), mat="ss304", mass_kg=0.08, bom="G7", tags=("electrical",))
    zpg = zpr + 31.0
    pga = fuse([cyl(15.0, (xpt, 0, zpg), "z", 5.5), cyl(17.5, (xpt, 0, zpg + 5.5), "z", 70.0), cyl(7.0, (xpt, 0, zpg + 75.5), "z", 15.0)])
    add("Pirani transmitter Vacuum Research 902377 on the vacuum line (NW-16, 0-10 V; envelope Ø35 x 76 mm + connector, assumed)", pga, C["anod"], 11,
        (220, 0, 200), mat="misc", mass_kg=0.2, bom="G7", tags=("electrical",))
    for xj in (xpv, xpv + 2 * PIR_TEE["A"]):
        add("Vacuum line Pirani tee clamp (KF-25 wing-nut clamp, McMaster 4518K72)", place(VP.kf_wing_clamp(25), (xj, 0, 70.0), (0, 0, 1), (1, 0, 0)),
            C["ss"], 11, (220, 0, 120), mat="ss304", mass_kg=0.05, bom="G7", mcm="4518K72", tags=("electrical",))

    # ===================== 11. Hoses =====================
    vv = comp([place(VP.kf_wing_clamp(25), (cx + 18, 0, 70), (0, 0, 1), (1, 0, 0)),   # ears up, hinge down: clear of the side draw latch
               VP.mcm_4123K45("-x").translate(V(cx + 18, 0, 70))])   # McMaster 4123K45
    add("Vacuum isolation valve (McMaster 4123K45 KF-25 manual ball valve)", vv, C["ss"], 11, (220, 0, 0), mat="ss304", bom="G7", mcm="VALVE_KF25")
    hoses = {
        # from the port at the plenum's left end (2026-11-23). Round 6 (2026-11-25): the left-hand zero-point module and its arm now stand
        # where the hose ran back along x -86, and the arm's path out to the front sweeps x -116 to -34 down to z -157, so the hose turns
        # forward under the plenum (12 mm over that sweep), runs left in front of the front-left leg (6 mm), back outside the left legs
        # (x -172, 9 mm), behind the chamber at y 178 (5.4 mm behind the folded Z servo), behind the back-right optics post (y 192) and
        # forward on its right (x 262) to the old route up to the filter; about 0.7 m longer than round 5's
        "Outlet plenum to filter": [(-86, -90, zf - 45 - 26), (-86, -90, -108), (-86, -124, -110), (-172, -124, -110), (-172, 178, -110), (150, 178, -110),
                                    (178, 192, -110), (262, 192, -104), (262, 100, -90), (300, -60, 20), (400, -40, 160),
                                    (470 + fin_[0], -40 + fin_[1], 160), (470 + fin_[0], -40 + fin_[1], g0 + fin_[2] + 40)],   # round 6 (OEM): to the 5169K72's inlet elbow
        "Filter to blower": [(470 + 55 + 40, -40, g0 + 60), (560, -100, g0 + 60), (580 - 20, -150, g0 + 60)],
        "Blower to inlet plenum": [(700, -150, g0 + 270), (650, 20, 150), (420, 205, 100), (250, 205, 60), (110, cy + 78, 30), (0, cy + 32 + 46, 11)],
        "Vacuum line to pump": [(xpv + 2 * PIR_TEE["A"], 0, 70), (400, 70, 60), (500, 165, 80), (600, 150, 185), (720, 100, 205), (xpi, ypi, 192),
                                (xpi, ypi, g0 + 285 + 40)],   # from the Pirani tee (section 10); round 6: over the nXDS6i to its inlet
    }
    add("Gas-loop + vacuum hoses (KF-25 SS bellows)", comp([polyline_pipe(h, 13) for h in hoses.values()]), C["hose"], 11, (0, 0, -160), mat="ss316l", mass_kg=3.0, bom="G7", mcm="HOSE_KF25")
    add("Argon line (1/4 in. 316L)", polyline_pipe([(477, 215, g0 + 82), (477, 215, 140), (300, 100, 130), (150, 100, 105), (100, 100, 100), (100, cy + 0.0, 100)], 3.2), C["argon"], 11, (0, 200, 0), mat="ss316l", bom="G7", mcm="TUBE_SS")
    # 2026-12-09: in front of the outlet hose's drop to the filter (x 471, y -188), which the 140 mm rise carries down through z 85
    add("O2 sample line (1/8 in. 316L)", polyline_pipe([(cx, -40, 18), (cx + 30, -40, 18), (300, -150, 75), (440, -212, 80), (600, -205, 85), (790, -205, 85), (900, -160, 70), (900, -160, 50)], 2.0), C["ss"], 11, (0, -200, 0), mat="ss316l", bom="G6", mcm="TUBE_SS")

    # ===================== 12. Laser guard =====================
    gx0, gx1, gy0, gy1 = -420.0, 310.0, -265.0, 215.0     # was -370 / 290: real collimator (206 mm) and KF-25 ball valve (124 mm)
    gz0, gz1 = zb1, P["z_bridge1"] + P["galvo_riser"] + VP.GALVO_H + 3.0   # top panel 3 mm over the galvo (was z_bridge1 + 135 = 367.7)
    fr = []
    for x in (gx0 + 10, gx1 - 10):
        for y in (gy0 + 10, gy1 - 10):
            fr.append(tslot20((x, y, gz0), "z", gz1 - gz0))
    for z in (gz0 + 10, gz1 - 10):
        for y in (gy0 + 10, gy1 - 10):
            fr.append(tslot20((gx0 + 20, y, z), "x", gx1 - gx0 - 40))
        for x in (gx0 + 10, gx1 - 10):
            fr.append(tslot20((x, gy0 + 20, z), "y", gy1 - gy0 - 40))
    add("Guard frame (20 mm T-slot)", comp(fr), C["tslot"], 12, (0, 0, 0), mat="al6061", module="process", bom="S9", mcm="TSLOT")
    pt = 1.5
    xf_, yf_, zf_ = fiber_end()                            # the process fiber's grommeted hole in the left wall (round 9)
    hole_ = cyl(FIBER["hole_r"], (gx0 - pt - 1.0, yf_, fiber_z_at(gx0 - pt / 2, xf_, zf_)), "x", pt + 2.0)
    pn = [box(gx0 - pt, gx0, gy0, gy1, gz0, gz1).cut(hole_), box(gx1, gx1 + pt, gy0, gy1, gz0, gz1), box(gx0, gx1, gy1, gy1 + pt, gz0, gz1),
          box(gx0 - pt, gx1 + pt, gy0, gy1 + pt, gz1, gz1 + pt), box(gx0, -320.0, gy0 - pt, gy0, gz0, gz1), box(180.0, gx1, gy0 - pt, gy0, gz0, gz1)]
    add("Laser guard panels (1.5 mm aluminium)", comp(pn), C["panel"], 12, (0, 0, 0), mat="al6061", opacity=0.22, bom="S9", mcm="SHEET", section=True)
    gd = box(-330.0, 190.0, gy0 - pt - 6, gy0 - pt - 2, gz0 + 10, gz1 - 10)
    gd = gd.cut(box(-300.0, 160.0, gy0 - 10, gy0, gz0 + 40, gz1 - 40))
    add("Sliding guard door (aluminium)", gd, C["panel"], 12, (0, -260, 0), group="gdoor", mat="al6061", opacity=0.35, bom="S9", mcm="SHEET", section=True)
    add("OD 7+ viewing window (1070 nm, polycarbonate)", box(-300.0, 160.0, gy0 - pt - 5, gy0 - pt - 3, gz0 + 40, gz1 - 40), C["laser_glass"], 12, (0, -260, 0), group="gdoor", mat="pc", opacity=0.45, bom="S5", section=True)
    # 2026-12-16 (guard-door/README.md, a student's comment on the CB 154 animation): the rails end at the guard's sides. They
    # ran x -340..720, 410 mm past the guard and across the gas module's front, so they had to go on after both modules stood
    # and come off to move the process module. Now the door's roller wheels sit on two carriage plates at its left end (an
    # 85 mm tail past the door's edge, 190 mm between wheel pairs), and the door hangs out past the guard only while it is open
    add("Guard door rail (top + bottom)", comp([box(gx0, gx1, gy0 - pt - 12, gy0 - pt - 7, gz1 - 8, gz1), box(gx0, gx1, gy0 - pt - 12, gy0 - pt - 7, gz0, gz0 + 8)]), C["steel"], 12, (0, -260, 0), mat="steel", bom="S9", section=True)
    # the carriages: a 6 mm 6061 plate, 26 mm tall, in front of each rail with 4 of the 8 wheels in the rail's slot, in pairs 190 mm
    # apart (the plate drawn as the envelope of plate and wheels), on a 7 mm spacer screwed to the door's face inside its left edge.
    # Pairs, not single wheels: open, a 50 N push down on the door's free end puts ~94 N on a single wheel against the 5537T353's
    # 23 lb (102 N) rating, ~47 N on each of a pair (guard-door/README.md). The two carriages are mirror images. The top one stays 4 mm above the guard lock (z <= 336.1) and inside the guard's top; open, both end at x 310 with the rails
    cx0, cx1 = GUARD_DOOR_CAR
    yc0, yc1 = gy0 - pt - 19, gy0 - pt - 13              # plate y -285.5..-279.5: 1 mm in front of the rail
    car = []
    for zp0, zs0 in ((gz1 - 26.0, gz1 - 25.0), (gz0, gz0 + 10.0)):
        car.append(fuse([box(cx0, cx1, yc0, yc1, zp0, zp0 + 26.0),                    # plate (and the wheels behind it, in the slot)
                         box(-325.0, cx1, yc1, gy0 - pt - 6, zs0, zs0 + 15.0)]))       # spacer onto the door's face (door z -290..356.1)
    add("Guard door carriages (2 x 6061 plates at the door's left end, 4 roller wheels each in the rail's slot)", comp(car), C["anod"], 12,
        (0, -260, 0), group="gdoor", mat="al6061", bom="S9", section=True)
    # the door's stiffeners (2026-12-16): open, the door hangs 395 mm past its carriages, and its 30 mm sheet border and the
    # polycarbonate window alone would bend ~440 mm under a 50 N push on the free end. A 5/8 in. square aluminum tube (1/16 in. wall)
    # along each long edge, on the door's face from the carriage's end to the door's free edge, brings that to ~2.4 mm
    # (guard-door/README.md). The top tube stays 4.1 mm above the guard lock (z <= 336.1), as the carriage does, and 2 mm under the
    # top rail; the bottom one 2 mm above the bottom rail. Each is screwed to the door through its back wall and to its carriage's end
    ts_, tw_ = 15.875, 1.5875
    yt0, yt1 = gy0 - pt - 6 - ts_, gy0 - pt - 6            # y -288.4..-272.5: on the door's face
    stf = []
    for zt0 in (gz1 - 10.0 - ts_, gz0 + 10.0):             # top z 340.2..356.1, bottom z -290..-274.1, flush with the door's edges
        stf.append(box(cx1, 190.0, yt0, yt1, zt0, zt0 + ts_).cut(box(cx1 - 1.0, 191.0, yt0 + tw_, yt1 - tw_, zt0 + tw_, zt0 + ts_ - tw_)))
    add("Guard door stiffeners (2 x 5/8 in. square aluminum tube, 1/16 in. wall, along the door's long edges)", comp(stf), C["anod"], 12,
        (0, -260, 0), group="gdoor", mat="al6061", bom="S9", section=True)
    add("Guard-locking door switch (Omron D4JL)", box(181.0, 200.0, gy0 - pt - 30, gy0 - pt - 13, gz1 - 120, gz1 - 30), C["yellow"], 12, (0, -280, 0), mat="misc", mass_kg=0.4, bom="S2", section=True)
    oy = bases["rack"][2]                                  # rack front plane; the panel hangs on the right-hand post
    pnl = rbox(-470.0, -420.0, oy - 32, oy, Z_TRAY + 140, Z_TRAY + 440, 4)
    add("Operator panel box (on the rack's front post)", pnl, C["anod"], 12, (0, -200, 0), mat="al6061", bom="S4", module="rack")
    bxp, gyp = -445.0, oy - 32
    ops = [("E-stop", comp([cyl(20, (bxp, gyp, Z_TRAY + 400), "-y", 8), cyl(17, (bxp, gyp - 8, Z_TRAY + 400), "-y", 14)]), C["red"], "S3"),
           ("Key switch", comp([cyl(13, (bxp, gyp, Z_TRAY + 345), "-y", 6), box(bxp - 4, bxp + 4, gyp - 14, gyp - 6, Z_TRAY + 342, Z_TRAY + 348)]), C["ss"], "S4"),
           ("Emission indicator", cyl(11, (bxp, gyp, Z_TRAY + 295), "-y", 10), C["red"], "S4"),
           ("Reset button", cyl(11, (bxp, gyp, Z_TRAY + 250), "-y", 10), C["blue"], "S4")]
    for nm, shp, col, b in ops:
        add(nm, shp, col, 12, (0, -220, 0), mat="misc", mass_kg=0.1, bom=b, module="rack")

    # ===================== 13. Dock and umbilicals =====================
    if include_tray:
        dx0, dy0_ = TRAY["inner"][0] / 2 - 110, TRAY["inner"][1] / 2 - 90
        dock = fuse([box(dx0, dx0 + 100, dy0_, dy0_ + 80, Z_TRAY, Z_TRAY + 140), box(dx0 + 100, dx0 + 108, dy0_ + 5, dy0_ + 75, Z_TRAY + 20, Z_TRAY + 130)])
        add("Tray dock (CombiTac-type, mates sideways)", dock, C["yellow"], 13, (200, 0, 0), mat="misc", mass_kg=6.0, module="tray", bom="D1")
        duct = box(-980.0, dx0, 320.0, 380.0, Z_TRAY, Z_TRAY + 50)
        add("Umbilical duct along the back edge", duct, C["anod"], 13, (0, 200, 0), mat="al6061", mass_kg=4.0, module="tray", bom="D1", opacity=0.6)
        cw = [polyline_pipe([(dx0, 350, Z_TRAY + 70), (900, 350, Z_TRAY + 70), (-700, 350, Z_TRAY + 70), (-760, 300, Z_TRAY + 140)], 7),
              polyline_pipe([(dx0, 335, Z_TRAY + 95), (900, 335, Z_TRAY + 95), (-660, 335, Z_TRAY + 95), (-720, 300, Z_TRAY + 160)], 7)]
        add("Chilled-water supply + return to the laser", comp(cw), C["water"], 13, (0, 200, 0), mat="misc", mass_kg=1.5, module="tray", bom="D1")
        add("Argon supply from the dock", polyline_pipe([(dx0, 365, Z_TRAY + 115), (700, 360, Z_TRAY + 115), (548, 300, Z_TRAY + 115), (548, 120, g0 + 30), (522, 120, g0 + 30)], 4), C["argon"], 13, (0, 200, 0), mat="ss316l", module="tray", bom="D1")
        # round 6: from the nXDS6i's exhaust on its front side (x 904, y 1, z g0 + 145) round the fan end to the old route
        add("Pump exhaust to the dock", polyline_pipe([(904, 1, g0 + 145), (904, -25, g0 + 145), (950, -40, g0 + 135), (1035, 0, g0 + 100), (1055, 120, Z_TRAY + 80), (1060, 200, Z_TRAY + 60),
                                                       (dx0, 395, Z_TRAY + 60)], 10), C["hose"], 13, (0, 200, 0), mat="misc", mass_kg=0.5, module="tray", bom="D1")

    # ===================== Fasteners: real McMaster-Carr parts, their holes cut into the parts they join =====================
    if fasteners:
        import joints as J
        J.add_joints(sys.modules[__name__], parts, add, module)
    __import__("automation").add_features(add, sys.modules[__name__], module)   # robot-tending features (cad/automation.py, robot-ops.md)
    __import__("electrical_parts").add_features(add, sys.modules[__name__], module)   # electrical parts (cad/electrical_parts.py, electrical.md)
    if monitoring is None:
        monitoring = os.environ.get("LPBF_MONITORING", "") not in ("", "0")
    if monitoring:   # ports, windows, cameras, coaxial cage, AE path, digitizer (cad/monitoring_parts.py)
        __import__("monitoring_parts").apply(parts, add, sys.modules[__name__], module)
    else:            # 2026-12-09 (decisions.md items 7 and 16): the ports, their windows, the LW purge, the LP blank and the layer light
        __import__("monitoring_parts").ports(parts, add, sys.modules[__name__], module)
    __import__("logos").apply(parts, sys.modules[__name__])   # 0.5 mm debosses: VCL lockup on the door, BYU block Y on the 4U drawer (cad/logos.py); keep last
    return parts


# --------------------------------------------------------------------------------------------
# Motion: poses of each moving group
# --------------------------------------------------------------------------------------------
def path_point(path, s):
    """Point at arc length s along a polyline path."""
    for a, b in zip(path[:-1], path[1:]):
        d = math.dist(a, b)
        if s <= d or b == path[-1]:
            t = 0.0 if d == 0 else min(max(s / d, 0.0), 1.0)
            return tuple(a[k] + t * (b[k] - a[k]) for k in range(3))
        s -= d
    return path[-1]


def group_location(group, value):
    """cq.Location for a motion group at `value` (mm or degrees)."""
    m = MOTION[group]
    if m["kind"] == "path":
        return cq.Location(V(*path_point(m["path"], value)))
    if m["kind"] == "tx":
        return cq.Location(V(value, 0, 0))
    if m["kind"] == "ty":
        return cq.Location(V(0, value, 0))
    if m["kind"] == "tz":
        return cq.Location(V(0, 0, value))
    if m["kind"] == "ry":                                  # about a line along y through (x, z) = m["axis"]
        ax_, az_ = m["axis"]
        return cq.Location(V(ax_, 0, az_)) * cq.Location(V(0, 0, 0), V(0, 1, 0), value) * cq.Location(V(-ax_, 0, -az_))
    if m["kind"] == "rx":
        hy, hz = DOOR_HINGE
        # door drops toward -y: positive angle rotates the top edge forward (about +X by -angle)
        t1 = cq.Location(V(0, hy, hz))
        r = cq.Location(V(0, 0, 0), V(1, 0, 0), value)
        t0 = cq.Location(V(0, -hy, -hz))
        return t1 * r * t0
    raise ValueError(group)


def part_location(p, state):
    """cq.Location of part p in `state` = {group: value}, or None if it doesn't move.
    The Z stage follows the piston (its own value is an offset, used to drop the arm away from the rod end);
    parts tagged 'in_module' (plate, heater stack, rod) also ride along when the 'module' group moves."""
    loc = None
    g = p.group
    if g == "zstage":
        v = state.get("zstage", 0.0) + state.get("piston", 0.0)
        if v != 0.0:
            loc = cq.Location(V(0, 0, v))
    elif g and state.get(g, 0.0) != 0.0:
        loc = group_location(g, state[g])
    if "in_module" in p.tags and state.get("module", 0.0) != 0.0:
        mloc = group_location("module", state["module"])
        loc = mloc if loc is None else mloc * loc
    return loc


def moves_with(p, group):
    """True if part p moves when `group` moves (for sweeps)."""
    return p.group == group or (group == "piston" and p.group == "zstage") or (group == "module" and "in_module" in p.tags)


def posed(parts, state):
    """Shapes moved to `state` = {group: value}; missing groups stay at 0 (recoater parked, piston up, doors shut)."""
    out = []
    for p in parts:
        loc = part_location(p, state)
        out.append(p.shape if loc is None else p.shape.moved(loc))
    return out


def to_assembly(parts):
    a = cq.Assembly(name="desktop_lpbf_low")
    for i, p in enumerate(parts):
        r, g, b = (int(p.color[k:k + 2], 16) / 255 for k in (1, 3, 5))
        nm = "".join(ch if ch.isalnum() else "_" for ch in p.name)[:60] + f"_{i:03d}"
        a.add(p.shape, name=nm, color=cq.Color(r, g, b, p.opacity))
    return a


def envelope(parts, skip_context=True):
    bb = None
    for p in parts:
        if skip_context and "context" in p.tags:
            continue
        b = p.shape.BoundingBox()
        bb = b if bb is None else bb.add(b)
    return bb


if __name__ == "__main__":
    import sys
    import time
    t0 = time.time()
    parts = build()
    print(f"{len(parts)} parts built in {time.time() - t0:.1f} s")
    bb = envelope(parts)
    print(f"machine envelope: x {bb.xmin:.0f}..{bb.xmax:.0f} ({bb.xlen:.0f}), y {bb.ymin:.0f}..{bb.ymax:.0f} ({bb.ylen:.0f}), "
          f"z {bb.zmin:.0f}..{bb.zmax:.0f}; height above tray {bb.zmax - Z_TRAY:.1f} mm")
    if "--no-export" not in sys.argv:
        out = HERE / "out"
        out.mkdir(exist_ok=True)
        a = to_assembly(parts)
        a.export(str(out / "desktop-lpbf-low.step"))
        a.export(str(out / "desktop-lpbf-low.glb"))
        print("wrote", *(p.name for p in out.iterdir()))
