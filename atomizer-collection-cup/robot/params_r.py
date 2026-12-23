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
           flange_d=125.0, flange_t=6.0,   # hangs by this flange in the lid fork on the robot's cart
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
# (estimates from DAL PR 189's model and Gage's Dec 4 photos; README.md lists them to be measured)
MACHINE = dict(
    couplings=dict(r_in=62.0, x_extent=30.0, y_half=28.0, z_top=10.0, z_bot=-70.0),   # on the +x side
    chamber_front_y=-120.0, chamber_bot_z=176.0,       # the chamber's underside over the cone's frame (model)
    cabinet_front_y=165.0, cabinet_bot_z=P.Z_FLOOR + 175.0,
    rails_x=(-388.0, 326.0), rail_w=40.0, rails_z=(P.Z_FLOOR + 110.0, P.Z_FLOOR + 175.0), rails_y0=-150.0,
)
KF_CLAMP_WING_DEG = 180.0   # the KF clamp's wing nut turned to -x, away from the couplings (B''s procedure)

DROP = 18.5                 # after unlocking, the pot drops this far below its seated height before it slides out
PULL_OUT_Y = -260.0         # then it comes out toward the operator to here (M3: about 160 mm measured clear)

# ------------------------------------------------------------------------------------- the robot's cart
# byu-vcl's cell: a UR10e on a MiR250 (800 x 580) with a cabinet, the arm's base 800 mm above the floor. Parked
# side-on in front of the machine; the lid fork is on a bracket at its side. Positions in the machine
# frame (mm). The base has to sit about 900 mm behind the pot's axis: from 800 mm up, the elbow only clears the
# chamber's front (elbow up) and the cart (not elbow down) from there (ur_reach_r.py). The lid fork's frame is the
# lid's (the adapter's) frame, square to the machine like the adapter.
CART = dict(
    x=(-400.0, 400.0), y_front=-780.0, depth=580.0, top_z=P.Z_FLOOR + 800.0,
    base=(0.0, -900.0, P.Z_FLOOR + 800.0), base_r=95.0,
    fork=(430.0, -860.0, P.Z_FLOOR + 800.0 + 268.0),       # on a bracket off the cart's right side; the lidded
                                                            # pot hangs in it while the cart moves (spring gate)
)
TOOL_IN = -110.0        # the tool comes in along its axis from this far back (mm), open and 4.5 mm low
SLIDE_OUT = -260.0      # the pot slides out to here before it rises (85 mm clear of the chamber's front)
