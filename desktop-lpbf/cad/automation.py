"""Machine-side features for robot tending (issue #260, PR #266): what a UR12e (the UR10e, renamed) with a Robotiq 2F-85 on a
MiR250 needs on the desktop LPBF so that every tending job works. Called from one hook line at the end of lpbf_low.build():

    automation.add_features(add, sys.modules[__name__], module)

Sizes and the products each feature stands for are in desktop-lpbf/robot-tooling.csv and robot-ops.md; the jobs that use them are
simulated in analysis/robot/ops.py. Features that would change parts other sections draw (the module's joint, the plate's drawbar,
the liners' screw slots, the overflow path) are not drawn here: robot-ops.md lists them as patch requests.

Drawn here (every part tagged "automation"):
  1. a bar handle on the sliding laser-guard door (it had none);
  2. a drive on the chamber door's hinge axis, keyed into the left crank of the door's balance (lpbf_low section 8): a small
     pneumatic rotary actuator that opens the door to 95 deg and closes it, at a speed its flow controls set (the robot can pull
     the door open, but no arm path lifts it shut from 95 deg past the guard's frame: analysis/robot/ops.py). Since 2026-12-05
     the balance's springs and friction pack hold the door wherever it stops (decisions.md item 11), so the drive only moves it;
     the one-way damper that was the passive alternative is dropped;
  3. a compact air cylinder above each draw latch that throws the latch's lever, so the over-centre draw latches (3.56 kN
     rated, set to >= 0.4 kN) close and open without a hand; since 2026-11-23 the latches and their cylinders ride on brackets
     on the door's ears (lpbf_low section 8), so they move with the door;
  4. wing heads on the cover-slide drawer's two quarter-turn latch studs, so the gripper's fingers drive the wings and the
     wrist turns them 90 deg (no screwdriver, no grip-friction torque);
  5. a grip fin on the front end of the recoater's blade holder (the blade cartridge), for the plate fingers' lips;
  6. a pull tab on each side wall liner, for the plate fingers' lips (one part per liner): since 2026-11-25 a hanger whose grip plate
     stands 44 mm in from the sheet, inside the door opening's width (add_liner_tabs);
  7. two AprilTag (tag36h11) plates on the laser guard's front-left post, for the wrist camera's re-registration after each
     MiR250 docking and VLM move (byu-vcl PR 318 docks at AprilTag targets with the same D405 camera);
  8. a grip fin on the overflow bin (2026-12-06; on the jar in round 6): the module's I-section, 96 mm to its right, 52 mm further
     back (under the chamber's front edge) and 2 mm lower.
"""
from __future__ import annotations

import math


def add_features(add, M, module):
    """Add the robot-tending features to the model being built. `add` is lpbf_low.build()'s own add(); M is lpbf_low."""
    P, C = M.P, M.C
    box, cyl, fuse, comp, tube = M.box, M.cyl, M.fuse, M.comp, M.tube
    cx, cy, ix, iy = P["cx"], P["cy"], P["ix"], P["iy"]
    lz0 = P["lid_z0"]
    tag = ("automation",)

    # ---------------------------------------------------------------- 1. guard-door handle
    # the door's front face is at y = gy0 - 1.5 - 6 = -272.5; the bar sits 46 mm in front of it at the door's left end, clear of
    # the door rails (z -300..-292 and 358.1..366.1 since the 140 mm rise), of the door's carriages and stiffeners (z <= -274 and
    # >= 338; the carriages at the same end of the door since 2026-12-16, the stiffeners from x -205) and of the guard-lock switch
    # (z >= 246.1) in every position of its 515 mm travel
    gy0 = -265.0
    yf = gy0 - 1.5 - 6.0
    hx, hz0, hz1 = -312.0, 40.0, 170.0
    so = [cyl(5.0, (hx, yf, z), "-y", 40.0) for z in (hz0 + 10.0, hz1 - 10.0)]
    bar = cyl(6.0, (hx, yf - 46.0, hz0), "z", hz1 - hz0)
    add("Guard-door handle for the robot (Ø12 x 130 bar on two Ø10 standoffs, 6061)", comp(so + [bar]), C["anod"], 12, (0, -260, 0),
        group="gdoor", mat="al6061", bom="RA1", tags=tag)

    # ---------------------------------------------------------------- 2. door drive
    hy, hz = M.DOOR_HINGE
    # a pneumatic rotary actuator outboard of the chamber's left side face, coaxial with the hinge; a Ø6 shaft runs in from it, through
    # the left balance spring's arbor, into the hub of the left balance crank on the door's end face (lpbf_low section 8). Shaft and crank
    # hub turn with the door about their own axis, so they sweep nothing. Its bracket is a 4 mm plate behind it, flanged onto the
    # chamber's left side face, below the left latch actuator (z <= 4). Since 2026-12-05 (decisions.md item 11) the door is balanced by
    # two torsion springs and held by a 1.1 N m friction pack (analysis/door/door_hold.py), so the drive does not hold the door: it moves
    # it against the friction (at most about 1.4 N m needed, so 0.6 MPa at the actuator; 1.8 N m at 0.5 MPa, 2.2 at 0.6).
    # The one-way damper it replaced (McMaster 6597K124) would only slow a falling door.
    dmp = box(-200.0, -158.0, hy - 23.5, hy + 23.5, hz - 23.5, hz + 23.5)
    add("Door drive: pneumatic rotary actuator on the hinge axis, SMC CRQ2 size 20 class (1.8 N m at 0.5 MPa, supplied at 0.6 MPa; stroke set to 95 deg, "
        "meter-out flow controls; envelope 47 x 47 x 42 mm)",
        dmp, C["black"], 8, (-120, -240, 0), mat="misc", mass_kg=0.3, bom="RA2", tags=tag)
    seat = box(-158.0, -155.2, hy - 18.0, hy + 18.0, hz - 18.0, hz + 18.0).cut(cyl(4.0, (-159.0, hy, hz), "x", 5.0))
    add("Door balance spring seat, left (6061, 2.8 mm plate screwed to the door drive's face; the left spring's fixed end and its cover in it)", seat,
        C["alu_dark"], 8, (-120, -240, 0), mat="al6061", bom="G1", tags=tag)
    bracket = fuse([box(-200.0, -156.0, hy + 23.5, hy + 27.5, -32.0, 4.0), box(-160.0, -156.0, hy + 27.5, -80.0, -18.0, 4.0)])
    add("Door drive bracket (6061, 4 mm, flanged onto the chamber's left side face)", bracket, C["alu_dark"], 8, (-120, -240, 0), mat="al6061",
        bom="RA2", tags=tag)
    shaft = cyl(3.0, (-158.0, hy, hz), "x", 34.0)
    add("Door drive shaft (Ø6 D-shaft keyed into the left balance crank's hub)", shaft, C["steel"], 8, (0, -240, 0),
        group="door", mat="steel", bom="RA2", tags=tag)

    # ---------------------------------------------------------------- 3. latch actuators
    # since 2026-11-23 the latches sit on brackets on the door's ears, pointing forward (lpbf_low section 8: the right one was behind the
    # front-right optics post). A Ø20 compact cylinder rides on each bracket's outer face above its latch (latch z 31.8..76.2, x 146..177.75;
    # cylinder z 78..98, x 146..166), its rod forward toward the lever at the latch's front end (y -207). They move with the door
    # (group "door"), on a coiled air line; inboard of the post (x >= 180) and clear of the door drive (z <= 11.5) in every door position.
    ex_ = M.LATCH_POS["bracket_x"][1]
    dy0 = -cy - 15.0
    acts = []
    for sx in (-1, 1):
        xc_ = sx * (ex_ + 10.0)
        body = cyl(10.0, (xc_, dy0 - 4.0, 88.0), "-y", 46.0)
        rod = cyl(4.0, (xc_, dy0 - 50.0, 88.0), "-y", 10.0)
        foot = box(min(sx * ex_, sx * (ex_ + 20.0)), max(sx * ex_, sx * (ex_ + 20.0)), dy0 - 10.0, dy0 - 4.0, 78.0, 98.0)
        acts.append(fuse([body, rod, foot]))
    add("Draw-latch actuators: 2 x Ø20 compact air cylinders (SMC CJ2/CQ2 class, 157 N at 0.5 MPa) that throw the latch levers",
        comp(acts), C["blue"], 8, (0, -240, 0), group="door", mat="misc", mass_kg=2 * 0.12, bom="RA3", tags=tag)

    # ---------------------------------------------------------------- 4. drawer wing heads
    # the quarter-turn studs' heads are Ø14 x 3.5 at x = +/-51, y -122.5..-119, z = lz0 + 8; a wing 26 x 4 x 9 mm in front of
    # each head (drawn horizontal, the unlocked position the robot sees first)
    x_qt, z_qt, yh = 51.0, lz0 + 8.0, -cy - 8.0 - 3.5
    for sx, side in ((-1, "left"), (1, "right")):
        wing = box(sx * x_qt - 13.0, sx * x_qt + 13.0, yh - 9.0, yh, z_qt - 2.0, z_qt + 2.0)
        add(f"Drawer latch wing head, {side} (26 mm wing on the quarter-turn stud: the robot turns it 90 deg)", wing, C["ss"], 7, (0, -200, 0),
            group="drawer", mat="ss304", mass_kg=0.005, bom="RA4", tags=tag)

    # ---------------------------------------------------------------- 5. blade-cartridge fin
    # the holder spans x xc-9..xc+9 (xc = park -106), y -53..61, z 3..34: a 4 mm fin on its front end, z 18..34, reaching 20 mm
    # forward, so the lips grip it without the blades' tips reaching the holder; its front face (y -73) stays 22 mm inside the
    # chamber's front wall (y -95)
    xc = P["x_park"]
    fin = box(xc - 2.0, xc + 2.0, -P["dose_y"] - 3.0 - 20.0, -P["dose_y"] - 3.0, 18.0, 34.0)
    add("Blade-cartridge grip fin (6061, 4 mm, on the holder's front end)", fin, C["anod"], 6, (0, 0, 220), group="recoater", mat="al6061",
        bom="RA5", tags=tag)

    # ---------------------------------------------------------------- 6. liner pull tabs
    add_liner_tabs(add, M)

    # ---------------------------------------------------------------- 7. fiducials
    # tag36h11 on 56 x 56 x 2 mm anodised plates on the front face of the guard's front-left post (x -420..-400, y -265), left of the
    # sliding door's travel (x >= -330) and 2 mm right of the rack's side panel (x <= -430)
    tags_ = [box(-428.0, -372.0, gy0 - 3.5, gy0 - 1.5, z, z + 56.0) for z in (-60.0, 200.0)]
    add("AprilTag plates (2 x tag36h11, 56 mm, on the guard's front-left post: wrist-camera re-registration)", comp(tags_), C["white"], 12,
        (0, -200, 0), mat="al6061", mass_kg=0.02, bom="RA7", tags=tag)

    # ---------------------------------------------------------------- 8. overflow-bin grip fin (2026-12-06; the jar's fin until then)
    # The bin (lpbf_low.BIN) leaves to the front on its two cam shafts, so its grip block is an I-section like the module's
    # (MODULE_GRIP), smaller: a 24 mm web between 30 mm flanges, 30 mm deep, on a stub from the bin's front wall. Unlike the
    # module's and the jar's it is under the chamber's front edge (y -104..-74, z -108..-68): out at y -156..-126 it would stand in
    # front of the cam shafts' cranks and in the path of the module's right-hand zero-point pin (lpbf_low.BIN, which also says
    # why its web is 30 mm, why it is left of the bin's center and why it is as high as the outlet plenum allows). The cranks
    # sweep down to z -70.5 at y -168..-108, in front of it. Named "Overflow bin ..." and in the bin's motion group, so it leaves
    # with the bin.
    G = M.BIN["grip"]
    xcb = G["xc"]
    yb0 = M.BIN["y0"] - M.BIN["wall"]                                      # the bin's front wall, outside
    (zw0, zw1), (za0, za1), ft = G["z_web"], G["z_arm"], G["flange_t"]
    arm = box(G["arm_x"][0], G["arm_x"][1], G["y1"] - 0.01, yb0 + 0.01, za0, za1)
    web = box(xcb - G["web_w"] / 2, xcb + G["web_w"] / 2, G["y0"], G["y1"], zw0, zw1)
    fl_ = [box(xcb - G["flange_w"] / 2, xcb + G["flange_w"] / 2, G["y0"], G["y1"], z0, z0 + ft) for z0 in (zw0 - ft, zw1)]
    add(f"Overflow bin grip fin (6061: a 12 x 12 stub from the bin's front wall to an I-section grip block at y {G['y0']:.0f} to {G['y1']:.0f}, "
        f"z {zw0 - ft:.0f} to {zw1 + ft:.0f}, for the 2F-85)", fuse([arm, web] + fl_), C["anod"], 4, (0, 0, -260), group="bin", mat="al6061", bom="M4", tags=tag)

# hanger pull tab of each side liner (2026-11-25, round 6): the grip plate's inner face |x| and its y and z spans; the web's y and z
# spans (it runs from the liner in to the grip plate); the foot welded to the liner; sheet thickness
LINER_TAB = dict(x_in=93.4, t=2.0, plate_y=(-88.0, -58.0), plate_z=(70.0, 98.0), web_y=(-70.0, -58.0), web_z=(96.0, 98.0),
                 foot_z=(86.0, 98.0), grasp=(-76.0, 76.0))


def add_liner_tabs(add, M):
    """A pull tab on each side wall liner, one part per liner, so each comes out with its own liner (operations.md M3, robot-ops.md
    liner jobs). The liner is 0.5 mm 316L at x = +/-(ix - 0.6 .. ix - 0.1), y -70.5..85.5, z 16..104 (since 2026-11-23).

    Round 6 (2026-11-25): the round-5 tab (a 2 mm plate 12 mm off the liner on two standoffs, x +/-125.4..127.4) could not be taken by
    the robot. It sat 15 mm outboard of the door opening's side (x +/-110), and its standoffs filled the gap between the tab and the
    liner where the outer blade has to go. Straight in, the plate fingers' blades cut 3 mm into the opening's side. At the ~40 deg yaw
    that clears the side, the blade tips run into the liner and the wall.

    It is now a hanger, the same on both sides. A 12 mm web (z 96..98) runs from a foot spot-welded to the liner's front end in to a
    grip plate at x +/-(93.4..95.4), inside the opening's width (+/-110). The grip plate hangs down to z 70 and reaches forward to
    y -88, in front of the dose chute (x -96..-84, |y| <= 50, down to z 37), which stands where a left grip plate further back would
    be. The plate fingers come straight in along +y with their lips on the grip plate at y -76, z 76 (blade tips at y -59, 9 mm in front
    of the chute; blade tops at z 84.8, under the opening's top at z 100). The outer blade runs in the 44 mm between the grip plate and
    the liner, 2.6 mm inside the opening's side when open to 10 mm. When the liner slides 21 mm forward the grip plate's front (y -109)
    enters the door opening below its top, and lowered 6 mm the whole tab passes under it. 316L, 2 mm, about 20 g a side."""
    P, C = M.P, M.C
    box, fuse = M.box, M.fuse
    ix = P["ix"]
    T = LINER_TAB
    t = T["t"]
    for sx, side in ((-1, "left"), (1, "right")):
        xl = sx * (ix - 0.6)                         # the liner's inner face
        xg0, xg1 = sx * T["x_in"], sx * (T["x_in"] + t)
        web = box(min(xl, xg1), max(xl, xg1), *T["web_y"], *T["web_z"])
        plate = box(min(xg0, xg1), max(xg0, xg1), *T["plate_y"], *T["plate_z"])
        foot = box(min(xl, xl - sx * t), max(xl, xl - sx * t), *T["web_y"], *T["foot_z"])     # spot-welded to the liner
        add(f"Liner pull tab, {side} (316L, 2 mm hanger: a web from the {side} side liner in to a grip plate 44 mm off it, inside the door "
            "opening's width; spot-welded)", fuse([web, plate, foot]), C["ss"], 5, (sx * 60, 0, 160),
            mat="ss316l", mass_kg=0.02, bom="RA6", tags=("automation",))
