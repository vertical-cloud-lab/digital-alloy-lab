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
spigot leaves the socket and the collar's top passes below the pins: 17.5 mm (cad_r.py checks it).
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
    body_od=94.0,                 # the socket body
    pin_band_od=100.0,            # the band the pins are pressed into (4 in bar: 101.6)
    z_floor=-42.0,                # the socket floor: the stop the spigot's top comes up to
    sock_d=80.0,                  # socket bore, H8 (+0.046 / 0)
    # O-ring: AS568-235 FKM (78.97 ID x 3.53), in a female (rod-type) gland per Parker ORD 5700 Design Table 4-2
    # (static radial, -2xx: gland depth 0.111-0.113 in, 16-23 % squeeze, groove 0.187 in wide without a backup
    # ring). On the 80.0 spigot it stretches 1.3 %; the groove root is 80.0 + 2 x 2.85 = 85.7, so its 86.03 OD
    # is 0.4 % compressed round the groove.
    oring_id=78.97, oring_cs=3.53, groove_root_d=85.7, groove_w=4.75,
    z_groove_top=-47.2,           # groove from z -47.2 to -51.95: the spigot's band covers it, seated or not
    z_mouth=-55.0,                # the socket bore ends here, with a 30 deg x 2.0 mm lead-in below it
    mouth_chamfer=2.0,
    z_band_top=-48.0,             # the pin band, from here down to the adapter's bottom face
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
    # DIN 471 external circlip 82 x 2.5 under the collar's lip (groove 78.5 dia, 2.65 wide), so the collar
    # pulls the pot down out of the O-ring when it unlocks, as well as pushing it up when it locks
    circlip=dict(d=82.0, s=2.5, groove_d=78.5, groove_w=2.65, od=87.6, play=0.3),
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
    lip_id=82.5, lip_h=12.0,      # turns on the 82.0 band, under the shoulder (bearing face: PTFE-filled
                                  # washer or dry film; see handcalcs_r.py for why the pot body doesn't turn)
    wall_id=101.0, wall_od=111.0,  # the wall rises round the adapter's pin band; the slots go through it
    slot_w=6.4,                   # pin + 0.4
    entry=2.0,                    # straight entry below the slot's mouth, then the helix
    lift=7.0,                     # the helix draws the pot up this far: the O-ring's whole engagement
    dip=POT["seat_gap"],          # the notch at the end: the collar drops 1.0 onto the pins
    notch_wall_deg=45.0,          # its wall, 45 deg: about 3.4 N m to turn out of it vented, 9 N m at +0.15 bar
    pocket_extra=1.5,             # the pocket is this much taller than the pin's travel, so the pins sit
                                  # free whether pressure pushes the pot down or vacuum pulls it up
    twist_deg=45.0,               # home to locked
    dwell_deg=2.0,
    mouth_flare=2.0,              # each slot mouth flares +/- 2 mm: catches +/- 2 deg of collar angle
    notch_w=8.4, notch_h=4.0, n_notches=8,           # in the bottom face, every 45 deg: the fingertips' ribs
    plunger_r=43.0,               # spring plunger in the lip's top face; dimples in the shoulder at 0 and 45 deg
    mat="aluminum bronze C95400 (galling-resistant against stainless); Nitronic 60 also works",
)
COL["z_lip_top"] = POT["z_shoulder_bot"]                                # -65.0 (bears on the shoulder)
COL["z_bot"] = COL["z_lip_top"] - COL["lip_h"]                          # -77.0
# the pins sit 'depth' below the collar's top edge when seated: entry + pin radius + helix - notch
COL["seat_depth"] = AD["pin_d"] / 2 + COL["entry"] + COL["lift"] - COL["dip"]       # 11.0
COL["z_top"] = AD["z_pin"] + COL["seat_depth"]                         # -42.0
COL["h"] = COL["z_top"] - COL["z_bot"]                                  # 35.0

# ---------------------------------------------------------------------------------------------- the lid
LID = dict(top_t=8.0, port="1/8 NPT boss for a check valve (argon backfill)", mat="6061-T6, hard anodized",
           knob_d=40.0, knob_h=25.0)

# ------------------------------------------------------------------------------------ robot-side hardware
UR = dict(  # UR10e / UR12e (UR's DH table, as in byu-vcl ur_arm.py), m
    d1=0.1807, a2=-0.6127, a3=-0.57155, d4=0.17415, d5=0.11985, d6=0.11655,
    payload_kg=12.5, payload_kg_old=10.0, reach=1.300,
    torque_Nm=(330, 330, 150, 54, 54, 54),
    ft_range_N=100.0, ft_range_Nm=10.0,
)
GRIPPER = dict(  # Robotiq 2F-85 (byu-vcl's cell): 85 mm stroke, 20-235 N, 0.925 kg, 5 kg form-fit payload
    name="Robotiq 2F-85", stroke=85.0, mass=0.925, cam_mass=0.275, payload_formfit=5.0,
)
CHANGER = dict(name="tool changer (mechanical, WINGMAN class)", mass=0.26, h=30.0)
FINGERTIP = dict(w=30.0, depth=38.0, h=14.0, rib_h=3.5, rib_w=7.6, mat="6061-T6", closed_gap=79.0, open_gap=85.0)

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
