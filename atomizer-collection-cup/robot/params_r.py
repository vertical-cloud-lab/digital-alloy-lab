"""Sizes of the twist-collar cup (concept 2 in README.md), in mm, in the frame of ../cad/parts.py.

z = 0 at the mid-plane of the cone's KF joint, z up; the cup's KF sealing face is at z = -2.0 and the floor at
params.Z_FLOOR (-238.0, the 240 mm Gage measured). x is to the operator's right, y away from the operator, so the
robot comes in along +y from y < 0 (DAL PR 189's whole-machine model uses the same axes).

Everything above the joint, and the adapter down to its neck, is B''s (../params.py, ../cad/parts.py
b_adapter_profiles). What is new:
- the adapter's bottom is a socket (80.0 H8) with a captive AS568-235 FKM O-ring in a female (rod-type) gland,
  and a pin band with three hardened Ø6 pins pressed in radially;
- the pot's top is a turned spigot ring (spigot 80.0 f7, the pot's 72.9 bore straight through), with a shoulder
  and a band the collar turns on, welded to B''s 3 in tube and end cap;
- the collar turns 45 deg on the band, under the shoulder. Its wall rises round the adapter's pin band and has
  three helical slots open at the top. Turning it draws the spigot 7 mm through the O-ring, then the pins drop
  1 mm into a notch. A circlip under the collar lets it pull the pot back out the same way.
- the lid has the same socket, O-ring and pins, so the collar locks it the same way.

Why the pins are on the adapter (first layout, 2026-12-23): with the slots in a skirt hanging from the adapter,
everything inside the skirt had to drop below its bottom edge before the pot could slide out, 58 mm in all, and
the pot hangs only 26 mm above the floor. With the slots in the collar, the pot only has to drop until the
spigot leaves the socket and the collar's top passes below the pins: 15.5 mm below seated, of which the twist
gives 6; the path uses 18.5 (DROP), and cad_r.py checks it.
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import params as P  # noqa: E402

G = P.JOINT.ring_thk / 2          # 2.0: the cup's KF face is at z = -G
Z_KF_FACE = -G

# ------------------------------------------------------------------------------------------- the adapter
AD = dict(
    bore=P.B["adapter_bore"],     # 50.0 at the KF face, as B'
    z_neck=Z_KF_FACE - 23.0,      # -25.0: B''s neck (KF clamp and the top thermocouple)
    neck_od=P.JOINT.hub_od,       # 58.6
    pin_band_od=100.0,            # the band the pins are pressed into (4 in bar: 101.6); a 45 deg shoulder runs out
                                  # to it from the neck, and its bottom edge has a 1 x 45 deg chamfer
    band_chamfer=1.0,
    inner_d=71.9,                 # the bore just above the socket floor: 1.0 under the pot's 72.9, so the 1 mm seat
                                  # gap below it is shadowed (a downward step, nothing facing up for metal to catch)
    z_floor=-42.0,                # the socket floor: the stop the spigot's top comes up to
    sock_d=80.0,                  # socket bore, H8 (+0.046 / 0)
    # O-ring: AS568-235 FKM (78.97 ID x 3.53), in a female (rod-type) gland per Parker ORD 5700 Design Table 4-2
    # (static radial, -2xx: gland depth 0.111-0.113 in, 16-23 % squeeze, groove 0.187 in wide without a backup
    # ring). On the 80.0 spigot it stretches 1.3 %; the groove root is 80.0 + 2 x 2.80 = 85.6 (+0.05 / 0), so its
    # 86.03 OD is 0.5 % compressed round the groove, and the squeeze stays 16.8-22.5 % over the tolerances.
    oring_id=78.97, oring_cs=3.53, groove_root_d=85.6, groove_w=4.75,
    z_groove_top=-47.2,           # groove from z -47.2 to -51.95: the spigot's band covers it, seated or not
    z_mouth=-55.0,                # the socket bore ends here, with a 30 deg x 2.0 mm lead-in below it
    mouth_chamfer=2.0,
    pin_d=6.0, pin_r_tip=55.0, pin_depth=5.0, z_pin=-53.0, n_pins=3,   # pins stop 0.5 inside the collar OD
)
AD["z_mouth_end"] = AD["z_mouth"] - AD["mouth_chamfer"] / math.tan(math.radians(30.0))   # -58.46
AD["z_bottom"] = round(AD["z_mouth_end"], 2) - 0.04                                       # -58.5
PIN_ANGLES = [90.0, 210.0, 330.0]  # deg from +x; 90 is straight back, away from the operator

# -------------------------------------------------------------------------------------------- the pot
POT = dict(
    bore=72.9,                    # the 3 in tube's bore, straight through the spigot ring
    spig_d=80.0,                  # f7 (-0.030 / -0.060), turned, Ra 0.4 um on the band
    nose_dr=1.0, nose_deg=20.0,   # lead-in on the spigot's top outer edge: 1.0 mm radial at 20 deg to the axis
                                  # (Parker: 15-20 deg; Trelleborg: at least 2.5 mm long at 20 deg for 3.53 mm)
    seat_gap=1.0,                 # seated: the spigot's top hangs this far under the socket floor (the pins in
                                  # their notches); under vacuum the pot rises this far onto the floor
    shoulder_gap=1.5,             # shoulder top to the adapter's bottom face, seated
    shoulder_od=92.0, shoulder_h=5.0,
    band_d=82.0, band_len=24.0,   # the collar turns on this band
    # a spiral retaining ring (two-turn, 302 stainless, for an 82 mm shaft: groove 79.3, 1.73 thick, about 4 mm
    # radial wall) under the collar's lip, so the collar pulls the pot down out of the O-ring when it unlocks, as
    # well as pushing it up when it locks. Not a DIN 471 circlip: its lugs stand about 9 mm proud of the 82 band
    # (100.3 mm spread to fit) and would foul the fingertips' ledge.
    # play 1.3: more than the notch's 1.0 dip, so when the pot has stayed up on the socket floor after a vacuum
    # cycle (the O-ring holds it there), the collar lifts out of its notch without moving the pot
    circlip=dict(d=82.0, s=1.73, groove_d=79.3, groove_w=1.85, od=87.3, play=1.3),
    lip_len=4.0,                  # weld lip to the 3 in tube (W2b), 76.2 x 72.9
    tube_od=76.2, tube_wall=1.65,
    body_len=210.0,               # KF face to the outside of the end cap, as B' (26 mm above the floor)
    cap_floor=8.0, cap_rim=12.0, cap_fillet=6.0,      # B''s end cap
)
POT["z_top"] = AD["z_floor"] - POT["seat_gap"]                          # -43.0 seated
POT["z_shoulder_top"] = AD["z_bottom"] - POT["shoulder_gap"]            # -60.0
POT["spig_len"] = POT["z_top"] - POT["z_shoulder_top"]                  # 17.0
POT["z_shoulder_bot"] = POT["z_shoulder_top"] - POT["shoulder_h"]       # -65.0
POT["z_band_bot"] = POT["z_shoulder_bot"] - POT["band_len"]             # -89.0
POT["z_ring_bot"] = POT["z_band_bot"] - POT["lip_len"]                  # -93.0: weld W2b
POT["z_bot"] = Z_KF_FACE - POT["body_len"]                              # -212.0
POT["z_inner_floor"] = POT["z_bot"] + POT["cap_floor"]                  # -204.0

# ------------------------------------------------------------------------------------------ the collar
COL = dict(
    lip_id=82.5, lip_h=12.0,      # turns on the 82.0 band, under the shoulder (bearing face bare or a MoS2 dry
                                  # film: a PTFE washer would insulate the pot from its ground path; handcalcs_r.py:
                                  # the pot turns only 2-3 deg with the collar)
    wall_id=101.0, wall_od=111.0,  # the wall rises round the adapter's pin band; the slots go through it
    top_chamfer=2.5,              # 45 deg on the wall's inner top edge: with the band's chamfer, catches +/- 3 mm
    slot_w=6.4,                   # pin + 0.4
    entry=2.0,                    # straight entry below the slot's mouth, then the helix
    lift=7.0,                     # the helix draws the pot up this far: the O-ring's whole engagement
    dip=POT["seat_gap"],          # the notch at the end: the collar drops 1.0 onto the pins
    notch_wall_deg=20.0,          # its wall: 3-6 N m to turn out of it vented with the pot hanging (the O-ring's
                                  # friction dominates; handcalcs_r.py), about 18 N m at the relief pressure
    pocket_extra=0.5,             # the pocket is this much taller than the pin, for tolerance
    twist_deg=45.0,               # home to locked
    dwell_deg=2.0,
    mouth_flare=2.0,              # each slot mouth flares +/- 2 mm: catches +/- 2 deg of collar angle
    notch_w=8.4, notch_h=4.0, n_notches=8,           # in the bottom face, every 45 deg: the fingertips' ribs
    mat="aluminum bronze C95400 (galling-resistant against stainless); Nitronic 60 also works",
)
COL["z_lip_top"] = POT["z_shoulder_bot"]                                # -65.0 (bears on the shoulder)
COL["z_bot"] = COL["z_lip_top"] - COL["lip_h"]                          # -77.0
# the pins sit 'depth' below the collar's top edge when seated: entry + pin radius + helix - notch
COL["seat_depth"] = AD["pin_d"] / 2 + COL["entry"] + COL["lift"] - COL["dip"]       # 11.0
COL["z_top"] = AD["z_pin"] + COL["seat_depth"]                         # -42.0
COL["h"] = COL["z_top"] - COL["z_bot"]                                  # 35.0

# ---------------------------------------------------------------------------------------------- the lid
LID = dict(top_t=14.0,            # socket floor (z -42, as the adapter's) to the lid's top (z -28)
           flange_d=125.0, flange_t=6.0,   # hangs by this flange in the lid station's fork, in front of the cone
           boss_d=16.0, boss_h=9.0,        # on the axis: the purge port, 1/8 NPT
           valve_d=20.0, valve_h=40.0,     # envelope of check valve R11 on the boss (check against the valve)
           # a notch in the flange's back edge (+y, over the 90 deg pin) that the fork's dowel sits in: 9.0 wide on a
           # 6 mm dowel holds the lid within +/-1.4 deg, inside the collar's +/-2 mm (+/-2.2 deg) mouth flare
           key_w=9.0, key_y0=57.0,
           port="1/8 NPT port on the axis with a check valve, for an argon purge after the lid goes on",
           mat="6061-T6, bare (no anodize, so it bonds to the pot through its pins and the collar)")
# the lid fork's plates: the lower one carries the flange (slot open toward the robot, -y); the top one sits 1 mm
# over the lid, so the lid can't ride up on the spigot while the pot is pushed in, with a slot for the port boss;
# a 6 mm dowel at the back keys the lid's notch
FORK = dict(plate_t=6.0, slot_w=101.0, w=180.0, depth=170.0, top_gap=1.0, top_slot_w=24.0,
            dowel_d=6.0, dowel_y=60.5, dowel_h=4.0)

# ------------------------------------------------------------------------------------ robot-side hardware
UR = dict(  # UR10e / UR12e (UR's DH table, as in byu-vcl ur_arm.py), m
    d1=0.1807, a2=-0.6127, a3=-0.57155, d4=0.17415, d5=0.11985, d6=0.11655,
    payload_kg=12.5, payload_kg_old=10.0, reach=1.300,
    torque_Nm=(330, 330, 150, 54, 54, 54),
    ft_range_N=100.0, ft_range_Nm=10.0,   # the flange's force/torque sensor's range, and
    ft_acc_Nm=0.5,                        # its torque accuracy (byu-vcl PR 578): hence the 9 N·m twist limit
)
GRIPPER = dict(  # Robotiq 2F-85 (byu-vcl's cell): 85 mm stroke, 20-235 N, 0.925 kg, 5 kg form-fit payload
    name="Robotiq 2F-85", stroke=85.0, mass=0.925, cam_mass=0.275, payload_formfit=5.0,
)
CHANGER = dict(name="tool changer (mechanical, WINGMAN class)", mass=0.26, h=30.0)
# custom fingertips on the 2F-85, which works at the top of its stroke (79 closed to 85 open between the pads).
# Each is an arm that reaches in front of the pot below the collar: a ledge under the collar's bottom face (inner
# edge 5.5 outside the pad, clear of the retaining ring), a rib that drops into one of the collar's notches, and a
# pad 1.4 mm off the tube that keeps the pot from swinging. The pot hangs on the ledges (form fit).
FINGERTIP = dict(closed_gap=79.0, open_gap=85.0, ledge_dr=5.5, arm_t=20.0, y_front=19.0, y_back=-45.0,
                 z_ledge_gap=0.05, z_pad_top=-96.0, z_bot=-122.0, rib_h=3.5, rib_w=7.6, rib_r=(46.0, 54.5),
                 engage_dz=4.5, mat="6061-T6")

# ---------------------------------------------------------------------------------- around the machine
# MACHINE and ROOM, which the arm study loads, are byu-vcl's refined model (2026-12-31): repowder_ref.py's pinned
# commit, converted to this frame by repowder_ref.machine_cad() and room_cad() when first used (see __getattr__ at
# the end). The Dec 24 estimates below are kept as MACHINE_DEC24 and ROOM_DEC24, for out/fixed_base.md's numbers
# and out/refined_compare.md. (They came from DAL PR 189's model and Gage's Dec 4 photos.)
MACHINE_DEC24 = dict(
    couplings=dict(r_in=62.0, x_extent=30.0, y_half=28.0, z_top=10.0, z_bot=-70.0),   # on the +x side
    chamber_front_y=-120.0, chamber_bot_z=176.0,       # the chamber's underside over the cone's frame (model)
    cabinet_front_y=165.0, cabinet_bot_z=P.Z_FLOOR + 175.0,
    rails_x=(-388.0, 326.0), rail_w=40.0, rails_z=(P.Z_FLOOR + 110.0, P.Z_FLOOR + 175.0), rails_y0=-150.0,
)
KF_CLAMP_WING_DEG = 180.0   # the KF clamp's wing nut turned to -x, away from the couplings (B''s procedure)

DROP = 18.5                 # after unlocking, the pot drops this far below its seated height before it slides out
PULL_OUT_Y = -260.0         # then it comes out toward the operator to here (M3: about 160 mm measured clear)

# ------------------------------------------------------------------------------- the fixed cell (CB 154)
# In CB 154 the UR10e is bolted down: no MiR250, nothing drives away (sgbaird, PR 647, 2026-12-24). The lid waits in
# a lid station right in front of the cone, raised so the arm's wrist passes under it while the gripper works at the
# cone (the wrist sits 240-360 mm in front of the pot and rises to about z +65). The pot slides out under it, rises
# into the lid and locks: open for about 450 mm of travel, 5-8 s, against 15-20 s for the old carry to a cart. Then the
# lidded pot slides out of the station toward the arm and goes to a two-nest pot stand by the pedestal: one nest for
# the full pot, one for the clean pot that goes back on. Positions in the machine frame (mm).
LID_STATION = dict(
    y=PULL_OUT_Y,          # the lid's axis: over the end of the pot's slide
    z=180.0,               # the lid's frame above the adapter's: its socket floor at z 138, its mouth at 121.5, the
                           # fork's lower plate from z 140 (75 mm over the wrist at the cone) up to the top plate at 167
    exit=170.0,            # the lidded pot slides this far out of the fork toward -y (the flange clears its front)
    lift=0.5,              # and is lifted this much first, so its flange rides free between the fork's plates
    approach=170.0,        # refit: the clean pot comes down this far in front of the station, then slides in under it
    post_x=-240.0,         # the station's post, left of the lane, clear of the wrist as it turns the collar at the cone
    post=(30.0, 40.0),     # its section (x, y)
    foot=(200.0, 200.0, 10.0),   # its foot plate on the floor, anchored (two concrete screws) or weighted
    short_slide=-125.0,    # if only ~160 mm is clear in front of the cone: slide this far, rise, then go forward
    short_rise=115.0,      # (the pot's bottom then rides 122 mm over the floor; the tool's wrist, ~75 mm over it at
                           # the cone, is what limits how tall a low obstacle may be)
    short_obstacle=(-190.0, 65.0),   # the 160 mm case's low obstacle in the CAD sweep: near edge y, height over the
                                     # floor (a guess, e.g. the hose loop on the floor; item 1 measures it)
)
LID_TOP_Z = AD["z_floor"] + LID["top_t"] + LID["boss_h"] + LID["valve_h"]   # +21: the check valve's top
POT_STAND = dict(          # two nests on one plate, 170 mm apart, bonded to the atomizer's bonding point
    pitch=170.0, plate=(400.0, 220.0, 12.0),
)

# The atomizer around the cone, for placing the base. Estimates, not measurements: DAL PR 189's whole-machine model
# (atomizer-viewport-cameras/cad/viz3d/model.py: AMAZEMET's 1000 x 800 x 1600 envelope, proportioned from the training
# videos; its cone is at its x = 288) and byu-vcl PR 318's refined model (vertical-lab/repowder/model.py,
# notes/repowder_refine.md). Converted as (x - 288, y, z - 238). That model's KF joint sits 56 mm higher than measured,
# so heights near the cone may be that much high. The measuring sheet's items 10-13 and F1-F7 measure them.
ROOM_DEC24 = dict(
    chamber=((-403.0, -120.0, 182.0), (62.0, 120.0, 892.0)),      # D-shaped: flat front at y -120, half-round right end
    cone_latches=[((-110.0, -150.0, 72.0), (-80.0, -105.0, 176.0)),  # the cone's two toggle latches on its front
                  ((80.0, -150.0, 72.0), (110.0, -105.0, 176.0))],
    furnace=dict(c=(-288.0, 0.0), r=135.0, z=(892.0, 1107.0), lid_top=1262.0),
    lid_hinge=dict(x=-445.0, z=1110.0, open_deg=105.0),          # hinged on the left; opens up and over to the left
    lid_knob=(-160.0, -15.0, 1225.0),                             # a ball on a stalk on the lid's right (two reads)
    latch=dict(pivot=(-138.0, 72.0, 1092.0), grip=(-128.0, 72.0, 975.0)),   # over-center lever on the furnace's right
    door=dict(x=-403.0, y=(-128.0, 128.0), z=(537.0, 877.0), hinge=(-423.0, 128.0), open_deg=100.0),   # left face
    door_knobs=[(-440.0, -128.0, 797.0), (-440.0, -128.0, 602.0)],  # the two swing bolts' star knobs, front edge
    stack=((-666.0, -60.0, 366.0), (-403.0, 60.0, 640.0)),        # the ultrasonic stack, riding on the door (45 deg)
    hmi=dict(c=(512.0, 40.0, 1212.0), w=400.0, h=263.0, turn_deg=-25.0),   # Weintek touchscreen on an arm, faces front
    cabinet=((-403.0, 165.0, -63.0), (342.0, 665.0, 1362.0)),     # the blue cabinet (and its frame) behind
    heat_exchanger=((392.0, 140.0, -238.0), (872.0, 700.0, 662.0)),   # schematic in the model
    vacuum_pump=((-1168.0, 120.0, -238.0), (-708.0, 340.0, 22.0)),    # schematic in the model
)
# Where people work, in plan (x0, y0, x1, y1): estimates for judging what a fixed base stands in
ZONES = dict(
    cup_by_hand=(-450.0, -1000.0, 450.0, -250.0),     # kneeling in front of the cone; the pot slides out toward you
    lid_and_window=(-550.0, -800.0, 100.0, -250.0),  # standing to watch the melt through the lid and to open it
    touchscreen=(250.0, -750.0, 750.0, -150.0),       # standing at the HMI
    door_and_stack=(-1000.0, -750.0, -403.0, 450.0),  # the door's swing with the stack on it, and a person there
)
TOOL_IN = -110.0        # the tool comes in along its axis from this far back (mm), open and 4.5 mm low
SLIDE_OUT = -260.0      # the pot slides out to here before it rises (85 mm clear of the chamber's front)

# The arm's pedestal: chosen by fixed_base_r.py (robot/out/fixed_base.md). The base flange's center, machine frame.
PEDESTAL = dict(base=(-450.0, -1050.0, P.Z_FLOOR + 400.0))   # fixed_base_r's pick: front left, 400 mm tall


def __getattr__(name):
    """MACHINE and ROOM: byu-vcl's refined model at repowder_ref.py's pin, in this frame (the floor at
    repowder_ref.z_floor_cad(), -244: the cone's face measured 246 up). Loaded on first use, so importing this module
    doesn't fetch anything."""
    if name in ("MACHINE", "ROOM"):
        import repowder_ref as RW
        globals()["MACHINE"], globals()["ROOM"] = RW.machine_cad(), RW.room_cad()
        return globals()[name]
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
