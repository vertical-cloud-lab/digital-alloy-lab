"""Swappable heated build modules, hopper reservoirs and automation parts for the low-profile model (issue #260, PR #266).

lpbf_low.build() calls these with `h` = the lpbf_low module (geometry helpers and colours) and its `add()`. Every
number comes from module_params.py, which analysis/thermal_module.py also reads.

Build module (one of S25, M50, L75, M50C or B3 in the machine at a time; since 2026-12-09 the round ones seal in a port insert,
B3's body fills the 119 x 100 floor port itself, and every module shares one rod length, module_params.ROD_L):
  fixed in the floor port ('module' group): spigot + flange + honed 316L cylinder, radial FKM O-ring, bottom flange
      with the rod gland, a front handle, two captive M6 thumb screws.
  moving with the piston ('piston' group, tagged 'in_module' so it leaves with the module):
      build plate (bayonet spigot, gripper groove) on a heater block (24 V cartridges, 3 type K thermocouples;
      no thermal cutoff: electrical.md 2026-11-23), three Macor standoffs and two polished 316 shields, the piston head with the bore seal,
      the hollow 316 rod (inert inside) and its rod end: a 316L block with seven weld-in feedthroughs on its front face
      (six type K single leads, one 4-pin power) and a 416 striker.
  Z stage ('zstage' group, follows the piston, offset by its own value): lift arm with a NdFeB pot magnet that
      holds the striker (a floating coupling: the bore centres the piston, the magnet only pulls it down).
"""
from __future__ import annotations

import math

import cadquery as cq

import module_params as MP

V = cq.Vector
BAYONET_R = 6.0          # plate spigot radius; three lugs reach BAYONET_R + 2.5
# B3's plate detent (D8, 2026-12-09): a pull stud (BAYONET_R, stud_l long, with a shallow neck_r neck neck_h tall centred z below the
# plate's underside) and four ball-nose spring plungers in the heater block pointing at it, at 45 deg off the axes, clear of the six
# heaters' holes, the edge and limit thermocouples and the standoffs. The plungers are the blade cartridge's (McMaster 85015A47: M6 x 1,
# 14 mm 18-8 body, Ø3.5 440C ball, 1 mm travel, 2.0-2.9 lbf): the neck is 0.6 mm deep, so the stud pushes each ball 0.55 mm back into its
# body as the plate lifts (a 1.5 mm neck, as first drawn, asked for 2.4 mm of travel). Body end 0.05 mm outside the socket; ball seated
# 0.05 mm off the neck. Pull-out about 50-60 N (4 x ~13 N on a 45 deg flank, plus friction)
DET = dict(stud_l=7.0, neck_r=5.4, neck_h=3.0, z=-4.0, angles=(45.0, 135.0, 225.0, 315.0), hole_d=6.0, body_d=6.0, body_l=14.0,
           r_body=6.25, ball_d=3.5, r_ball=7.2, mcm="85015A47")
# rod-end feedthroughs (electrical.md section 6, FT1), Solid Sealing Technology weld-ins (solidsealing.com, read 2026-11-22):
# FA11631 single Chromel lead and FA11632 single Alumel lead, Ø6.27 mm x 38 mm 304 sleeves, -269 to 450 C, $44 each (3 + 3 = the
# control, edge and limit pairs); FA10443 4 x 0.81 mm Cu pins, 16 A per pin, 2 kV, Ø12.62 x 24 mm sleeve, $92 (heater power, two
# pins per pole). Sleeve diameters and lengths are the catalogue's; how deep each sits, and the 2.4 mm between sleeves and the
# 2.5 mm to the face's edges, are this layout's (check weld access, and a blind-bore weld-in, with Solid Sealing before machining the block).
# Round 6 (2026-11-25): the type K sleeves moved from x +-12.5, +-21.5, +-30.5 (72 mm face) to +-11.85, +-26.16, +-34.83 (81 mm
# face), so that the 8.0 mm gap between the inner two on each side sits under the handle's M4 at x +-19 (joints.py). Before, a
# sleeve stood under each handle screw, so neither a torque screwdriver (operations.md A1.22: a ball-end key only) nor the robot's
# driver (assembly.md M22: 0 of 2) could reach them. The gland plate's six M4 now sit on the arc behind the block (joints.py).
ROD_FT = dict(label="3 x Solid Sealing FA11631 Chromel + 3 x FA11632 Alumel single-lead type K, Ø6.27 x 38 sleeves; "
                    "1 x FA10443 4-pin 16 A Cu, Ø12.62 x 24 sleeve", pn="FA11631/FA11632/FA10443", mass_kg=0.06,
              face_w=81.0, face_y=-22.0, back_y=6.0, face_z0=1.0, face_z1=17.0, wall=3.0, xdrill_y=2.0,
              pwr_z=9.0, pwr_d=12.62, pwr_out=21.0, tc_z=10.5, tc_x=(-34.83, -26.16, -11.85, 11.85, 26.16, 34.83), tc_d=6.27, tc_len=38.0,
              tc_out=12.0)


def polar(r, deg):
    a = math.radians(deg)
    return r * math.cos(a), r * math.sin(a)


def block_layout(key):
    """(heaters, thermocouples, standoffs, standoff dia; tco = where the dropped thermal cutoff was) positions as (r, deg) in the heater block.
    Heater counts follow the thermal FEA: >= 1.5x the worst steady loss at 200 C (47 / 90 / 135 W) in 50 W cartridges."""
    m = MP.MODULES[key]
    rb = m["block_d"] / 2
    if key == "B3":
        # six cartridges in two rows along x (y +/-12.7, x -37 / 0 / 37: 2.2-3 x the 99-134 W the study estimates, tensile-bars.md §10.3),
        # four Macor standoffs out at the block's corners, thermocouples at the center, the +x end and off center (positions as (r, deg))
        def pol(x, y):
            return (math.hypot(x, y), math.degrees(math.atan2(y, x)))
        return dict(heaters=[pol(x, y) for y in (-12.7, 12.7) for x in (-37.0, 0.0, 37.0)], heater_top=-MP.PLATE_T - 1.0,
                    tcs=[("control", 0.0, 0.0), ("edge", *pol(50.0, 0.0)), ("limit", *pol(-20.0, 8.0))],
                    standoffs=[pol(x, y) for x in (-48.0, 48.0) for y in (-16.0, 16.0)], sd=8.0, tco=pol(20.0, 8.0))
    if m.get("like"):                      # M50C: the M50's stack
        return block_layout(m["like"]) if m["like"] != key else None
    if key == "S25":
        return dict(heaters=[(5.5, 0.0), (5.5, 180.0)], heater_top=-MP.PLATE_T - 5.0,
                    tcs=[("control", 0.0, 0.0), ("edge", 10.0, 150.0), ("limit", 7.0, 270.0)],
                    standoffs=[(9.0, 90.0), (9.0, 225.0), (9.0, 315.0)], sd=5.0, tco=(9.0, 45.0))   # r 9.0 (was 9.4): screws clear the seal groove
    if key == "M50":
        return dict(heaters=[(m["bore"] / 4, a) for a in (0.0, 120.0, 240.0)], heater_top=-MP.PLATE_T - 1.0,
                    tcs=[("control", 0.0, 0.0), ("edge", 0.84 * rb, 90.0), ("limit", 7.0, 300.0)],
                    # r = 18 (was 0.8 rb = 20.1) so the stack screws' Ø7 counterbores clear the bore-seal groove
                    standoffs=[(18.0, a) for a in (60.0, 180.0, 300.0)], sd=8.0, tco=(8.0, 180.0))
    return dict(heaters=[(m["bore"] / 4, a) for a in (0.0, 72.0, 144.0, 216.0, 288.0)], heater_top=-MP.PLATE_T - 1.0,
                tcs=[("control", 0.0, 0.0), ("edge", 0.8 * rb, 108.0), ("limit", 10.0, 252.0)],
                standoffs=[(0.8 * rb, a) for a in (36.0, 180.0, 324.0)], sd=8.0, tco=(10.0, 36.0))


def zlevels(key=None):
    """z of each interface with the plate top at z_p = 0. z_stop (the tube's bottom end) is the module's own: its stroke sets it
    (key None: the 40 mm-stroke modules). Everything else is the same for every module, since they share one rod length."""
    zb1 = -MP.PLATE_T
    zb0 = zb1 - MP.BLOCK_T
    zk0 = zb0 - MP.BREAK_T
    zh0 = zk0 - MP.HEAD_T
    zc = zh0 - MP.ROD_L                     # coupling face (striker bottom = magnet face): -211 since 2026-12-09 (was -141)
    zmin = MP.z_p_min(key) if key else MP.Z_P_MIN
    return dict(zb1=zb1, zb0=zb0, zk0=zk0, zh0=zh0, zc=zc, z_stop=zmin - MP.STACK)


def zstage_span():
    """(bottom, top) of the Z actuator's rail (module_params.ZACT): its block reaches the deepest module's bottom stop (the M50C's
    -112) and the +8 overtravel, and the rail ends ZACT["end"] under the block's lowest position."""
    z = zlevels()
    a0 = z["zc"] - MP.ARM_T
    lo = min(MP.Z_P_MIN_ALL, MP.ZSTAGE_RELEASE) + a0          # block's bottom at its lowest: -335
    hi = MP.Z_P_MAX + a0 + MP.ZACT["block"]                   # block's top at its highest: -150
    az0 = lo - MP.ZACT["end"]
    az1 = az0 + MP.ZACT["rail"]
    assert hi + MP.ZACT["end"] <= az1 + 1e-6, "the Z block's travel does not fit the rail"
    assert hi - lo - MP.ZACT["block"] <= MP.ZACT["stroke"] + 1e-6, "the Z travel exceeds the actuator's stroke"
    return az0, az1


def port_plug(h):
    """The port plug and its flange: the port insert's shape and the top of B3's body (module_params.PORT_RECT/PORT_REBATE/PORT_SEAL).
    The plug fills the 119 x 100 port flush with the floor's top; the flange sits in the 6 mm rebate in the floor's underside, with the
    3.53 mm face-seal groove in its top face and the two dowel holes (y +/-54) through it. The caller cuts the bore."""
    PR, RB, PS = MP.PORT_RECT, MP.PORT_REBATE, MP.PORT_SEAL
    zf = -MP.FLOOR_T
    zr = zf + RB["depth"]                                       # the rebate's ceiling, z -14
    f, g = PR["fit"], RB["fit"]
    plug = h.rbox(-PR["x"] + f, PR["x"] - f, -PR["y"] + f, PR["y"] - f, zr - 0.01, 0.0, PR["r"] - f)
    fl = h.rbox(-RB["x"] + g, RB["x"] - g, -RB["y"] + g, RB["y"] - g, zf, zr, RB["r"] - g)
    s_ = h.fuse([plug, fl])
    s_ = s_.cut(h.ring_loop("z", (0, 0, 0), (PS["x"], PS["y"]), PS["width"], (zr - PS["depth"], zr + 0.01), PS["r"]))
    for sy in (-1, 1):
        s_ = s_.cut(h.cyl(3.0, (0, sy * MP.DOWEL_Y, zf - 1), "z", RB["depth"] + 2))
    return s_


def add_port_seal(h, add, owner, step, **kw):
    """The port's face seal: 3.53 mm FKM cord in the plug flange's groove, against the rebate's ceiling (drawn squeezed, 2.65 tall)."""
    PS, RB = MP.PORT_SEAL, MP.PORT_REBATE
    zr = -MP.FLOOR_T + RB["depth"]
    per = h.loop_perimeter((PS["x"], PS["y"]), PS["r"])
    add(f"Port O-ring, {owner} (FKM 75A, 3.53 mm cord, vulcanized splice, {per:.0f} mm; face seal on the floor rebate's ceiling)",
        h.ring_loop("z", (0, 0, 0), (PS["x"], PS["y"]), 3.7, (zr - PS["depth"], zr), PS["r"]), h.C["black"], step, (0, -320, -60),
        mat="fkm", bom="B2", section=True, **kw)
    how = ("the zero-point clamps' 2 x 0.5 kN pull, then the pump-down's air load" if owner.startswith("module")
           else "4 x M4 countersunk from below")
    h.GLANDS["port"] = dict(kind="face", ring="cord", cs=PS["cs"], depth=PS["depth"], width=PS["width"], inner_perimeter=per, groove_mat="al",
                            T=60.0, closure=f"{owner} flange on the floor rebate's ceiling ({how})")


def add_port_insert(h, add, step=4):
    """The 6061 port insert the round modules seal in: the plug and flange with today's Ø96 spigot bore and its 20 deg lead-in, and
    the two M6 helical inserts (x +/-58) a person can screw a module up with (they were in the floor, which the 119 mm port now
    leaves no room for)."""
    zf = -MP.FLOOR_T
    pr = MP.PORT_D / 2
    ins = port_plug(h).cut(h.cyl(pr, (0, 0, zf - 1), "z", MP.FLOOR_T + 2))
    ins = ins.cut(cq.Solid.makeCone(pr + 2.5 * math.tan(math.radians(20.0)) + 0.36, pr, 3.5, V(0, 0, zf - 1.0), V(0, 0, 1)))
    add("Port insert (6061: plug flush with the floor and a 6 mm flange in the rebate; the Ø96 H7 spigot bore of S25, M50, M50C and L75; "
        "out for B3)", ins, h.C["alu"], step, (0, 0, -150), mat="al6061", bom="B1", section=True)
    add_port_seal(h, add, "port insert", step)


# Zero-point arms (round 6, 2026-11-25, hot-swap.md §3.2a): the module side of the SCHUNK NSE-HT mini 88-20 pair that lpbf_low hangs under
# the floor (lpbf_low.NSE). Each arm is a 6061 hanger bolted under an ear of the module flange (at 50 and 135 deg, r 56-68, outside L75's
# r 53.1 gland plate) and an 8 mm plate under the zero-point module, which carries a clamping pin up into it. The right hanger is at
# 50 deg so it passes the jar's toggle-clamp side links (x >= 52.2) at 2.4 mm on the module's way out; the left one at 135 deg stays
# 3.3 mm in front of the Z sensor bracket. The same arms fit S25, M50
# and L75 (the flange is the same Ø100 on all three). Hangers 12 x 16, so the arm's 28 N m at a 0.5 kN pull bends them to ~73 MPa;
# the plate (24 wide, 8 thick) sees ~110 MPa: sized for the 0.5 kN pull, not for the 2.5 kN turbo. The plate is 8 mm because the
# module's path drops it to 3 mm over the base plate; the pin's top then passes 6 mm under the overflow jar.
ZP_ARM = dict(angles=(50.0, 135.0), ear_r0=45.0, r0=56.0, r1=68.0, w=16.0, plate_w=24.0, pin_r=14.0, link0=4.0)


# B3's arms (D8, 2026-12-09): a 16 x 16 hanger under its gland plate on each side, screwed up into it with two M5, placed clear of the
# gland plate's ten M4 heads and of the clamps' Ø88 bodies (5.4 and 4.2 mm) and inside the body's outline, so they drop with it
ZP_ARM_B3 = dict(hangers={"right": (46.0, 14.0), "left": (-46.0, -14.0)}, w=16.0)


def zp_arms(h, add, lab, step, mg, b3_top=None):
    """The module's two zero-point arms and their clamping pins (lpbf_low.NSE sets where the pins go). b3_top: B3's gland plate's
    bottom face, where its square hangers (ZP_ARM_B3) start; None for the round modules' radial hangers under their flange ears."""
    N, A = h.NSE, ZP_ARM
    zf = -MP.FLOOR_T
    za0, za1 = N["z0"] - N["arm_t"], N["z0"]                     # arm plate under the zero-point module's pin face
    arms, pins = [], []
    for a, side in zip(A["angles"], ("right", "left")):
        px, py = N[side]
        if b3_top is not None:
            hx, hy = ZP_ARM_B3["hangers"][side]
            w2 = ZP_ARM_B3["w"] / 2
            bar = h.box(hx - w2, hx + w2, hy - w2, hy + w2, za0, b3_top)
            L = math.hypot(px - hx, py - hy)
            ang = math.degrees(math.atan2(py - hy, px - hx))
            link = h.box(0.0, L, -A["plate_w"] / 2, A["plate_w"] / 2, za0, za1).rotate(V(0, 0, 0), V(0, 0, 1), ang).translate(V(hx, hy, 0))
            arm = h.fuse([bar, link, h.cyl(A["pin_r"], (px, py, za0), "z", N["arm_t"])]).cut(h.cyl(4.0, (px, py, za0 - 1), "z", N["arm_t"] + 2))
            arms.append(arm)
            pins.append(h.fuse([h.cyl(N["pin_d"] / 2, (px, py, za1), "z", N["pin_in"]), h.cyl(4.0, (px, py, za0), "z", N["arm_t"])]))
            continue
        rc = (A["r0"] + A["r1"]) / 2
        hx, hy = rc * math.cos(math.radians(a)), rc * math.sin(math.radians(a))
        bar = h.box(A["r0"], A["r1"], -A["w"] / 2, A["w"] / 2, za0, zf - MP.FLANGE_T).rotate(V(0, 0, 0), V(0, 0, 1), a)
        L = math.hypot(px - hx, py - hy)
        ang = math.degrees(math.atan2(py - hy, px - hx))
        # the plate starts 4 mm out from the hanger's centre line, so its inner corner stays clear of L75's gland-plate screw heads
        link = h.box(A["link0"], L, -A["plate_w"] / 2, A["plate_w"] / 2, za0, za1).rotate(V(0, 0, 0), V(0, 0, 1), ang).translate(V(hx, hy, 0))
        arm = h.fuse([bar, link, h.cyl(A["pin_r"], (px, py, za0), "z", N["arm_t"])]).cut(h.cyl(4.0, (px, py, za0 - 1), "z", N["arm_t"] + 2))
        # nothing of the plate inside r 53.5: L75's gland-plate screw heads reach r 51.1 at z -110 (and S25's rod end stays inside r 37)
        arm = arm.cut(h.cyl(53.5, (0, 0, za0 - 1), "z", N["arm_t"] + 1.0))
        arms.append(arm)
        pins.append(h.fuse([h.cyl(N["pin_d"] / 2, (px, py, za1), "z", N["pin_in"]), h.cyl(4.0, (px, py, za0), "z", N["arm_t"])]))
    what = ("16 x 16 hanger screwed under the gland plate (2 x M5)" if b3_top is not None else "12 x 16 hanger under a flange ear at 50 / 135 deg")
    add(f"Zero-point arms {lab} (2 x 6061: {what}, 8 mm plate under the clamping module)",
        h.comp(arms), h.C["anod"], step, (0, -320, -60), mat="al6061", bom="B3", **mg)
    add(f"Zero-point clamping pins {lab} (2 x SCHUNK VERO-S SPC mini 20 class, Ø20, 14 mm into the module; centring clearance, no alignment)",
        h.comp(pins), h.C["steel"], step, (0, -320, -60), mat="steel", bom="B3", **mg)


def add_build_module(h, add, key, step=4):
    m = MP.MODULES[key]
    if m["shape"] == "rect":
        return add_bar_module(h, add, key, step)
    C = h.C
    R, W = m["bore"] / 2, m["wall"]
    Rp, Rb = m["plate_d"] / 2, m["block_d"] / 2
    L = block_layout(key)
    z = zlevels(key)
    zf = -MP.FLOOR_T
    pr = MP.PORT_D / 2
    z_stop = z["z_stop"]
    rod_od, rod_id = MP.ROD_S25 if key == "S25" else (MP.ROD_OD, MP.ROD_ID)
    mg = dict(group="module", module="process")
    pg = dict(group="piston", tags=("in_module",))
    lab = f"{key}"

    # ---------- fixed module body ----------
    spig = h.tube(pr - MP.SPIGOT_FIT, R, (0, 0, zf), "z", MP.FLOOR_T)
    sg = MP.SPIGOT_GROOVE
    spig = spig.cut(h.tube(pr + 1.0, sg["root_d"] / 2, (0, 0, zf + sg["z0"]), "z", sg["width"]))     # O-ring groove (root Ø90.5 x 4.8)
    fl = h.fuse([h.cyl(MP.FLANGE_D / 2, (0, 0, zf - MP.FLANGE_T), "z", MP.FLANGE_T),
                 h.rbox(-MP.TAB_X, MP.TAB_X, -12, 12, zf - MP.FLANGE_T, zf, 6)] +
                [h.cyl(5.5, (0, s * MP.DOWEL_Y, zf - MP.FLANGE_T), "z", MP.FLANGE_T) for s in (-1, 1)] +
                [h.box(-6.0, 6.0, 0, s * MP.DOWEL_Y, zf - MP.FLANGE_T, zf) if s > 0 else h.box(-6.0, 6.0, s * MP.DOWEL_Y, 0, zf - MP.FLANGE_T, zf) for s in (-1, 1)] +
               # two ears at 50 and 135 deg (round 6, hot-swap.md §3.2a) carry the zero-point arms' hangers (zp_arms below)
               [h.box(ZP_ARM["ear_r0"], ZP_ARM["r1"], -ZP_ARM["w"] / 2, ZP_ARM["w"] / 2, zf - MP.FLANGE_T, zf).rotate(V(0, 0, 0), V(0, 0, 1), a)
                for a in ZP_ARM["angles"]])
    fl = fl.cut(h.cyl(R, (0, 0, zf - MP.FLANGE_T - 1), "z", MP.FLANGE_T + 2))
    for s in (-1, 1):
        fl = fl.cut(h.cyl(3.4, (s * MP.SCREW_X, 0, zf - MP.FLANGE_T - 1), "z", MP.FLANGE_T + 2))
        fl = fl.cut(h.cyl(3.0, (0, s * MP.DOWEL_Y, zf - MP.FLANGE_T - 1), "z", MP.FLANGE_T + 2))      # dowel holes
    tb = h.tube(R + W, R, (0, 0, z_stop), "z", (zf - MP.FLANGE_T) - z_stop)
    rc = R + W + MP.COLLAR_W                                   # collar / gland plate radius
    collar = h.tube(rc, R + W - 0.01, (0, 0, z_stop), "z", MP.COLLAR_T)
    add(f"Build module {lab}: spigot, flange, honed 316L cylinder (Ø{m['bore']:.1f} bore, {W:.0f} mm wall) and bottom collar, one TIG-welded body",
        h.fuse([spig, fl, tb, collar]), C["ss"], step, (0, -320, -60), mat="ss316l", bom="B1", section=True, **mg)
    # drawn as squeezed: from the groove root to the port wall, 4.2 of the groove's 4.8 mm
    add(f"Spigot O-ring (FKM 75A {MP.SPIGOT_ORING}, radial seal in the floor port; groove root Ø{sg['root_d']:.1f} x {sg['width']:.1f})",
        h.tube(pr, sg["root_d"] / 2, (0, 0, zf + sg["z0"] + 0.3), "z", sg["width"] - 0.6), C["black"], step, (0, -320, -60), mat="fkm", bom="B2",
        section=True, **mg)
    h.GLANDS["spigot"] = dict(kind="radial", ring=MP.SPIGOT_ORING, cs=3.53, depth=(MP.PORT_D - sg["root_d"]) / 2, width=sg["width"],
                              groove_d=sg["root_d"], groove_mat="ss", T=60.0, closure="module spigot in the floor port")
    # gland plate: bolted to the collar and the tube end (6 x M4, joints.py), sealed by a face O-ring, so the rod gland can be
    # serviced and powder that gets past the bore seal can be cleaned out of the cylinder's bottom
    rg = MP.ROD_GLAND[key]
    gs, gg = MP.GLAND_PLATE_SEAL[key], MP.GLAND_PLATE_GROOVE
    bf = h.cyl(rc, (0, 0, z_stop - MP.BOT_FLANGE_T), "z", MP.BOT_FLANGE_T).cut(
        h.cyl(rg["throat_d"] / 2, (0, 0, z_stop - MP.BOT_FLANGE_T - 1), "z", MP.BOT_FLANGE_T + 2))
    gi = gs["groove_id"] / 2
    bf = bf.cut(h.tube(gi + gg["width"], gi, (0, 0, z_stop - gg["depth"]), "z", gg["depth"] + 0.1))   # face O-ring groove, 2.6 wide
    # two Parker dynamic rod glands (groove Ø20.0 for the 5/8 in. rod, 3.6 wide), 2.3 mm lands, the lower one the primary seal
    land = (MP.BOT_FLANGE_T - 2 * rg["width"]) / 3
    zr_g = [z_stop - MP.BOT_FLANGE_T + land, z_stop - MP.BOT_FLANGE_T + 2 * land + rg["width"]]
    for zg in zr_g:
        bf = bf.cut(h.tube(rg["groove_d"] / 2, rg["throat_d"] / 2 - 0.01, (0, 0, zg), "z", rg["width"]))
    add(f"Module {lab} bottom flange: gland plate (316L, bolted to the welded collar; two FKM {rg['ring']} rod glands)", bf, C["ss"], step,
        (0, -320, -60), mat="ss316l", bom="B1", section=True, **mg)
    add(f"Module {lab} gland-plate O-ring (FKM 75A {gs['ring']}, face seal on the tube end and collar)",
        h.tube(gi + gg["width"] - 0.2, gi, (0, 0, z_stop - gg["depth"]), "z", gg["depth"]), C["black"], step, (0, -320, -60), mat="fkm", bom="B2", section=True, **mg)
    rcs = MP.AS568[rg["ring"]][1]
    add(f"Rod O-rings {lab} in the bottom flange (2 x FKM 75A {rg['ring']}, dynamic rod glands)",
        h.comp([h.tube(rg["groove_d"] / 2, rod_od / 2, (0, 0, zg + (rg["width"] - rcs) / 2), "z", rcs) for zg in zr_g]), C["black"], step, (0, -320, -60),
        mat="fkm", bom="B2", section=True, **mg)
    h.GLANDS[f"gland_plate_{key}"] = dict(kind="face", ring=gs["ring"], cs=1.78, depth=gg["depth"], width=gg["width"], groove_id=gs["groove_id"],
                                          groove_mat="ss", T=60.0, closure=f"gland plate on the welded collar ({key})")
    h.GLANDS[f"rod_{key}"] = dict(kind="rod", ring=rg["ring"], cs=rcs, depth=(rg["groove_d"] - rod_od) / 2, width=rg["width"], groove_d=rg["groove_d"],
                                  rod_d=rod_od, groove_mat="ss", T=110.0, n=2, closure=f"hollow rod through the gland plate ({key})")
    zt = z_stop - MP.BOT_FLANGE_T                                                         # gland plate's bottom face
    # handle (robot-ops.md, 2026-11-22): the two side arms under the gland plate as before, then a riser in front of the collar, an
    # arm forward under the outlet plenum (4 mm below it) and an I-section grip block in front of the door's hinge knuckles. The block
    # is in the same place for S25, M50 and L75 (MP.MODULE_GRIP), so the gripper takes it from the front without reaching under the
    # chamber; the 2F-85's pads close on the 40 mm web between the two flanges, which carry the 106 N pull and 158 N push by form
    # closure. The old handle sat under the gland plate (y -72 to -28), where the gripper's camera met the door
    G = MP.MODULE_GRIP
    yb0, yb1 = G["y0"], G["y1"]
    zw0, zw1 = G["z_web"]
    ft = G["flange_t"]
    za0, za1 = G["z_arm"]
    # the riser is 6 mm further back than the old handle's cross bar (front face at -rc - 26): on L75 it then passes the guard's bottom
    # front rail at 7.9 mm on the module's path (the robot audit found the cross bar's 1.9 mm too tight)
    hd = h.fuse([h.box(-24, -14, -rc - 20.5, -rc + 12, zt - 4, zt), h.box(14, 24, -rc - 20.5, -rc + 12, zt - 4, zt),
                 h.box(-24, 24, -rc - 26, -rc - 20, zt - 4, za1),                                  # riser in front of the collar
                 h.box(-G["arm_w"] / 2, G["arm_w"] / 2, yb1 - 0.01, -rc - 25.0, za0, za1),         # arm forward under the plenum
                 h.box(-G["web_w"] / 2, G["web_w"] / 2, yb0, yb1, zw0, zw1),                        # grip block: web
                 h.box(-G["flange_w"] / 2, G["flange_w"] / 2, yb0, yb1, zw1, zw1 + ft),            # top flange
                 h.box(-G["flange_w"] / 2, G["flange_w"] / 2, yb0, yb1, zw0 - ft, zw0)])           # bottom flange
    add(f"Module {lab} handle (6061, screwed under the gland plate; riser, arm and I-section robot grip block at y {yb0:.0f} to {yb1:.0f}, "
        f"in front of the door's hinge knuckles)", hd, C["anod"], step, (0, -320, -60), mat="al6061", bom="B1", **mg)
    zp_arms(h, add, lab, step, mg)

    # ---------- plate and heater stack (moves with the piston, leaves with the module) ----------
    zb1, zb0, zk0, zh0, zc = z["zb1"], z["zb0"], z["zk0"], z["zh0"], z["zc"]
    plate = h.cyl(Rp, (0, 0, zb1), "z", MP.PLATE_T).cut(h.tube(Rp + 1, Rp - 1.5, (0, 0, -7.0), "z", 3.0))
    plate = plate.cut(h.tube(Rp + 1, Rp - 1.2, (0, 0, -3.0), "z", 1.6))                      # wiper groove under the top edge
    lug = h.box(BAYONET_R - 0.5, BAYONET_R + 2.5, -3.0, 3.0, zb1 - 4.0, zb1 - 2.2)
    lugs = [lug.rotate(V(0, 0, 0), V(0, 0, 1), a) for a in (0.0, 120.0, 240.0)]
    add(f"Build plate {lab} (Ø{m['plate_d']:.1f} x {MP.PLATE_T:.0f}, 6061-T6; bayonet spigot, gripper groove)",
        h.fuse([plate, h.cyl(BAYONET_R, (0, 0, zb1 - 4.0), "z", 4.0)] + lugs), C["alu_dark"], step, (0, 0, 300),
        mat="al6061", bom="B1", section=True, **pg)
    blk = h.cyl(Rb, (0, 0, zb0), "z", MP.BLOCK_T)
    blk = blk.cut(h.cyl(BAYONET_R + 0.2, (0, 0, zb1 - 4.3), "z", 4.4)).cut(h.cyl(BAYONET_R + 2.9, (0, 0, zb1 - 4.3), "z", 2.3))
    for a in (60.0, 180.0, 300.0):                      # entry slots for the lugs (locked 60 deg away from them)
        blk = blk.cut(h.box(BAYONET_R - 0.5, BAYONET_R + 2.9, -3.3, 3.3, zb1 - 4.3, zb1 + 0.1).rotate(V(0, 0, 0), V(0, 0, 1), a))
    heaters, tcs = [], []
    ht = L["heater_top"]
    for r, a in L["heaters"]:
        x, y = polar(r, a)
        blk = blk.cut(h.cyl(3.05, (x, y, zb0 - 1), "z", ht - zb0 + 1))
        heaters.append(h.cyl(3.0, (x, y, ht - m["heater_l"]), "z", m["heater_l"]))
    for nm, r, a in L["tcs"]:
        x, y = polar(r, a)
        top = zb1 - 5.0 if r < BAYONET_R + 3.5 else zb1 - 1.5
        blk = blk.cut(h.cyl(0.6, (x, y, zb0 - 1), "z", top - zb0 + 1))
        tcs.append(h.cyl(0.508, (x, y, zk0 - 1.0), "z", top - zk0 + 1.0))
    # No thermal cutoff (electrical.md 2026-11-23). The Cantherm RT240 that sat here (Ø4 x 10 at L["tco"], 1 mm proud of the block)
    # holds only to 205 C, while S25's block runs at 216-221 C and every block may reach the 225 C cap; and no catalogue one-shot
    # cutoff holds >= 225 C with a DC rating for 10.4 A (Cantherm SDF DF280S: Th 230 C, AC ratings only, UL pending; Microtemp G4
    # 257 C: Th 220 C, 5 A at 24 V DC). Over-temperature is cut by the CN708 latching limit on its own thermocouple (K2) and the
    # PLC's diverse over-temperature on the control and edge thermocouples (K1 through the safety controller), each of which
    # stops an SSR short with the plate <= 227 C (analysis/out/electrical/heater_loop.md section 4). The block has no cutoff pocket.
    add(f"Plate rim wiper {lab} (carbon-filled PTFE split ring; keeps powder out of the hot gap)",
        h.tube(R, Rp - 1.1, (0, 0, -2.9), "z", 1.4), C["white"], step, (0, 0, 300), mat="ptfe", bom="B2", section=True, **pg)
    add(f"Heater block {lab} (6061-T6, bayonet socket)", blk, C["alu"], step, (0, 0, 250), mat="al6061", bom="H1",
        section=True, **pg)
    add(f"Cartridge heaters {lab} ({m['heaters']} x {m['heater_w']:.0f} W, 24 V, Ø6 x {m['heater_l']:.0f})", h.comp(heaters), C["hot"], step,
        (0, 0, 220), mat="steel", bom="H1", section=True, **pg)
    add(f"Type K thermocouples {lab} (control, edge, limit; 0.04 in. ungrounded, 316 sheath)", h.comp(tcs), C["yellow"], step,
        (0, 0, 220), mat="steel", bom="H1", section=True, **pg)
    # thermal break: each standoff is three Macor rings with the two polished 316 shields clamped between them, all on one
    # stack screw (joints.py: M3, M2.5 on S25) that runs up from a slotted counterbore in the piston head into a helical
    # insert in the heater block. Earlier drafts threaded M3 screws into the Macor itself, which is too weak for threads.
    bore_d = 2.9 if key == "S25" else 3.4                 # screw clearance through the rings and shields
    zsh = (zk0 + MP.BREAK_T / 3, zk0 + 2 * MP.BREAK_T / 3)  # shield mid-planes
    so = []
    for r, a in L["standoffs"]:
        x, y = polar(r, a)
        for z0, z1 in ((zk0, zsh[0] - 0.15), (zsh[0] + 0.15, zsh[1] - 0.15), (zsh[1] + 0.15, zk0 + MP.BREAK_T)):
            so.append(h.cyl(L["sd"] / 2, (x, y, z0), "z", z1 - z0).cut(h.cyl(bore_d / 2, (x, y, z0 - 1), "z", z1 - z0 + 2)))
    add(f"Macor standoff rings {lab} (3 standoffs x 3 rings, Ø{L['sd']:.0f}, cut from 8489K75 rod; thermal break)", h.comp(so), C["white"], step, (0, 0, 200),
        mat="macor", bom="H1", section=True, **pg)
    sh = []
    for zz in zsh:
        d = h.cyl(Rb - 1.0, (0, 0, zz - 0.15), "z", 0.3)
        for r, a in L["standoffs"]:
            x, y = polar(r, a)
            d = d.cut(h.cyl(bore_d / 2, (x, y, zz - 1), "z", 2))
        for r, a in L["heaters"]:
            x, y = polar(r, a)
            d = d.cut(h.cyl(3.4, (x, y, zz - 1), "z", 2))
        for nm, r, a in L["tcs"]:
            x, y = polar(r, a)
            d = d.cut(h.cyl(1.2, (x, y, zz - 1), "z", 2))
        sh.append(d)
    add(f"Radiation shields {lab} (2 x 0.3 mm polished 316, clamped between the Macor rings)", h.comp(sh), C["ss"], step, (0, 0, 190), mat="ss316l",
        bom="H1", section=True, **pg)
    head = h.cyl(Rb, (0, 0, zh0), "z", MP.HEAD_T)
    zs0, zs1 = zh0 + 6.0, zh0 + 12.0                    # bore-seal groove
    sd_ = MP.SEAL_DEPTH.get(key, 3.0)
    head = head.cut(h.tube(Rb + 1, Rb - sd_, (0, 0, zs0), "z", zs1 - zs0))
    head = head.cut(h.cyl(5.0, (0, 0, zh0 + 7.0), "z", MP.HEAD_T))                      # wire hole into the rod
    head = head.cut(h.cyl(rod_od / 2 + 0.02, (0, 0, zh0 - 1), "z", 9.0))               # rod socket (2 set screws, joints.py)
    for r, a in L["heaters"]:                                                             # lead pockets under the heaters
        x, y = polar(r, a)
        head = head.cut(h.cyl(4.0, (x, y, zk0 - 8.0), "z", 8.1))
    for nm, r, a in L["tcs"]:
        x, y = polar(r, a)
        head = head.cut(h.cyl(1.6, (x, y, zk0 - 3.0), "z", 3.1))
    add(f"Piston head {lab} (6061-T6, cool side of the break; Tier B: 316L with a water channel)", head, C["alu"], step,
        (0, 0, 170), mat="al6061", bom="B1", section=True, **pg)
    add(f"Bore seal {lab} (aramid felt + carbon-filled PTFE scraper)", h.tube(R, Rb - sd_ + 0.2, (0, 0, zs0 + 0.2), "z", zs1 - zs0 - 0.4),
        C["white"], step, (0, 0, 170), mat="felt", bom="B1", mcm="SEAL_PISTON", section=True, **pg)
    add_rod_end(h, add, key, lab, z, rod_od, rod_id, step, pg)


# B3 (tensile-bars.md §10.3; built into the model 2026-12-09): three 104 x 13 x 8 mm E8 sub-size blanks on a 112 x 51 plate, in a 112.52 x
# 51.4 bore with R5 corners cut by wire EDM through a 316L block. The block's top is milled to the port plug and its flange (port_plug), so
# the module fills the 119 x 100 port with the insert out; four M4 countersunk screws from below hold it (joints.py), and it has no
# zero-point arms: B3 is swapped by hand between campaigns (modules.md §2), and the zero-point clamps hang 12 mm lower than they did so
# its 20 mm-stroke body (bottom z -86) passes over their plates (top z -91). Under the flange the body has 10 mm walls (the study's 6 mm
# is the minimum the bore needs; 10 carries the gland plate's face seal and its ten M4 screws). The plate can't turn in a rectangular
# bore, so the bayonet becomes a drawbar: a pull stud under the plate, held by a ball lock in the block (est., not drawn). The stack,
# rod (L75's 5/8 in.), rod end and Z coupling are the round modules'.
BAR_WALL = 10.0


def add_bar_module(h, add, key, step=4):
    m = MP.MODULES[key]
    C = h.C
    bx, by = m["bore_xy"][0] / 2, m["bore_xy"][1] / 2
    br = m["bore_r"]
    px, py = m["plate_xy"][0] / 2, m["plate_xy"][1] / 2
    rp = br - m["plate_clear"]
    kx, ky = m["block_xy"][0] / 2, m["block_xy"][1] / 2
    rk = br - MP.CLEAR["A"]["block"]
    W = BAR_WALL
    ox, oy = bx + W, by + W
    L = block_layout(key)
    z = zlevels(key)
    zf = -MP.FLOOR_T
    z_stop = z["z_stop"]
    rod_od, rod_id = MP.ROD_OD, MP.ROD_ID
    mg = dict(group="module", module="process")
    pg = dict(group="piston", tags=("in_module",))
    lab = key

    # ---------- fixed module body ----------
    body = h.fuse([port_plug(h), h.rbox(-ox, ox, -oy, oy, z_stop, zf + 0.01, br + W)])
    body = body.cut(h.rbox(-bx, bx, -by, by, z_stop - 1.0, 1.0, br))
    add(f"Build module {lab}: port plug, flange and body, one 316L block ({m['bore_xy'][0]:g} x {m['bore_xy'][1]:g} bore with R{br:.0f} "
        f"corners by wire EDM, {W:.0f} mm walls); fills the 119 x 100 port with the insert out", body, C["ss"], step, (0, -320, -60),
        mat="ss316l", bom="B1", section=True, **mg)
    add_port_seal(h, add, f"module {lab}", step, **mg)
    # gland plate: the body's outline, 14 mm, a 1.78 mm cord face seal round the bore and the two rod glands; ten M4 into the body (joints.py)
    rg = MP.ROD_GLAND[key]
    gs, gg = MP.GLAND_PLATE_SEAL[key], MP.GLAND_PLATE_GROOVE
    zt = z_stop - MP.BOT_FLANGE_T
    bf = h.rbox(-ox, ox, -oy, oy, zt, z_stop, br + W).cut(h.cyl(rg["throat_d"] / 2, (0, 0, zt - 1), "z", MP.BOT_FLANGE_T + 2))
    gx, gy = gs["groove_xy"][0] / 2, gs["groove_xy"][1] / 2
    bf = bf.cut(h.ring_loop("z", (0, 0, 0), (gx, gy), gg["width"], (z_stop - gg["depth"], z_stop + 0.01), gs["groove_r"]))
    land = (MP.BOT_FLANGE_T - 2 * rg["width"]) / 3
    zr_g = [zt + land, zt + 2 * land + rg["width"]]
    for zg in zr_g:
        bf = bf.cut(h.tube(rg["groove_d"] / 2, rg["throat_d"] / 2 - 0.01, (0, 0, zg), "z", rg["width"]))
    add(f"Module {lab} bottom flange: gland plate (316L, screwed to the body's bottom face; two FKM {rg['ring']} rod glands)", bf, C["ss"], step,
        (0, -320, -60), mat="ss316l", bom="B1", section=True, **mg)
    per_g = h.loop_perimeter((gx, gy), gs["groove_r"])
    add(f"Module {lab} gland-plate O-ring (FKM 75A, 1.78 mm cord, vulcanized splice, {per_g:.0f} mm; face seal on the body's bottom face)",
        h.ring_loop("z", (0, 0, 0), (gx, gy), gg["width"] - 0.2, (z_stop - gg["depth"], z_stop), gs["groove_r"]), C["black"], step, (0, -320, -60),
        mat="fkm", bom="B2", section=True, **mg)
    rcs = MP.AS568[rg["ring"]][1]
    add(f"Rod O-rings {lab} in the bottom flange (2 x FKM 75A {rg['ring']}, dynamic rod glands)",
        h.comp([h.tube(rg["groove_d"] / 2, rod_od / 2, (0, 0, zg + (rg["width"] - rcs) / 2), "z", rcs) for zg in zr_g]), C["black"], step, (0, -320, -60),
        mat="fkm", bom="B2", section=True, **mg)
    h.GLANDS[f"gland_plate_{key}"] = dict(kind="face", ring="cord", cs=1.78, depth=gg["depth"], width=gg["width"], inner_perimeter=per_g,
                                          groove_mat="ss", T=60.0, closure=f"gland plate on the body's bottom face ({key})")
    h.GLANDS[f"rod_{key}"] = dict(kind="rod", ring=rg["ring"], cs=rcs, depth=(rg["groove_d"] - rod_od) / 2, width=rg["width"], groove_d=rg["groove_d"],
                                  rod_d=rod_od, groove_mat="ss", T=110.0, n=2, closure=f"hollow rod through the gland plate ({key})")
    # handle: the round modules' (riser, arm forward under the outlet plenum, the same grip block at MODULE_GRIP), its riser 8 mm in front
    # of the body
    G = MP.MODULE_GRIP
    yb0, yb1 = G["y0"], G["y1"]
    zw0, zw1 = G["z_web"]
    ft = G["flange_t"]
    za0, za1 = G["z_arm"]
    rc = oy + 2.0
    hd = h.fuse([h.box(-24, -14, -rc - 20.5, -rc + 12, zt - 4, zt), h.box(14, 24, -rc - 20.5, -rc + 12, zt - 4, zt),
                 h.box(-24, 24, -rc - 26, -rc - 20, zt - 4, za1),
                 h.box(-G["arm_w"] / 2, G["arm_w"] / 2, yb1 - 0.01, -rc - 25.0, za0, za1),
                 h.box(-G["web_w"] / 2, G["web_w"] / 2, yb0, yb1, zw0, zw1),
                 h.box(-G["flange_w"] / 2, G["flange_w"] / 2, yb0, yb1, zw1, zw1 + ft),
                 h.box(-G["flange_w"] / 2, G["flange_w"] / 2, yb0, yb1, zw0 - ft, zw0)])
    add(f"Module {lab} handle (6061, screwed under the gland plate; riser, arm and the same grip block at y {yb0:.0f} to {yb1:.0f})", hd, C["anod"], step,
        (0, -320, -60), mat="al6061", bom="B1", **mg)
    # D8 (2026-12-09): two zero-point arms, so the clamps hold B3 as they hold the round modules and the robot swaps it (it was four M4
    # port screws from below and a person). The cord wants ~1.4 kN for its full 25 % squeeze; the clamps' springs pull 2 x 0.5 kN, which
    # squeezes it ~20 % (F ~ squeeze^1.5), enough to seal for the pump-down. The pump-down's air load (~1.2 kN on the port) then closes the
    # flange onto the rebate's ceiling and the clamps take up the slack; after the backfill the locked clamps hold it there, or, if they let it
    # back, the cord sits at ~20 %, still sealed against the +5-20 mbar argon. The arms then carry up to ~0.7 kN each: ~145 MPa at the 8 mm
    # plate's root (6061-T6 yields at 276). The turbo port stays unconnected, as on the round modules: 2 x 2.5 kN would overload these arms too
    zp_arms(h, add, lab, step, mg, b3_top=zt)

    # ---------- plate and heater stack ----------
    zb1, zb0, zk0, zh0 = z["zb1"], z["zb0"], z["zk0"], z["zh0"]
    plate = h.rbox(-px, px, -py, py, zb1, 0.0, rp)
    plate = plate.cut(h.ring_loop("z", (0, 0, 0), (px - 1.5, py - 1.5), 2.5, (-7.0, -4.0), rp - 1.5))     # gripper groove round the plate
    plate = plate.cut(h.ring_loop("z", (0, 0, 0), (px - 1.2, py - 1.2), 2.2, (-3.0, -1.4), rp - 1.2))     # wiper groove under the top edge
    # D8 (2026-12-09): the plate lifts straight out (no bayonet twist): a Ø12 x 7 pull stud under it with a Ø10.8 neck 0.6 mm deep, held
    # down by the balls of four spring plungers in the heater block (DET above), which the robot pulls through at about 50-60 N
    stud = h.cyl(BAYONET_R, (0, 0, zb1 - DET["stud_l"]), "z", DET["stud_l"]).cut(
        h.tube(BAYONET_R + 1.0, DET["neck_r"], (0, 0, zb1 + DET["z"] - DET["neck_h"] / 2), "z", DET["neck_h"]))
    add(f"Build plate {lab} ({m['plate_xy'][0]:.0f} x {m['plate_xy'][1]:.0f} x {MP.PLATE_T:.0f}, 6061-T6; Ø12 pull stud with a 0.6 mm neck, gripper groove; "
        f"three 104 x 13 x 8 E8 blanks)", h.fuse([plate, stud]), C["alu_dark"], step, (0, 0, 300),
        mat="al6061", bom="B1", section=True, **pg)
    blk = h.rbox(-kx, kx, -ky, ky, zb0, zb1, rk).cut(h.cyl(BAYONET_R + 0.2, (0, 0, zb1 - DET["stud_l"] - 0.3), "z", DET["stud_l"] + 0.4))   # stud socket
    zdet = zb1 + DET["z"]
    plungers = []
    for a in DET["angles"]:
        d = V(math.cos(math.radians(a)), math.sin(math.radians(a)), 0)
        blk = blk.cut(cq.Solid.makeCylinder(DET["hole_d"] / 2, 40.0, V(0, 0, zdet) + d * (BAYONET_R + 0.1), d))
        plungers.append(cq.Solid.makeCylinder(DET["body_d"] / 2, DET["body_l"], V(0, 0, zdet) + d * DET["r_body"], d))
        plungers.append(cq.Solid.makeSphere(DET["ball_d"] / 2, V(0, 0, zdet) + d * DET["r_ball"], angleDegrees1=-90, angleDegrees2=90))
    heaters, tcs = [], []
    ht = L["heater_top"]
    for r, a in L["heaters"]:
        x, y = polar(r, a)
        blk = blk.cut(h.cyl(3.05, (x, y, zb0 - 1), "z", ht - zb0 + 1))
        heaters.append(h.cyl(3.0, (x, y, ht - m["heater_l"]), "z", m["heater_l"]))
    for nm, r, a in L["tcs"]:
        x, y = polar(r, a)
        top = zb1 - (DET["stud_l"] + 1.5) if r < BAYONET_R + 3.5 else zb1 - 1.5      # the control TC stops 1.2 mm under the stud's socket (D8)
        blk = blk.cut(h.cyl(0.6, (x, y, zb0 - 1), "z", top - zb0 + 1))
        tcs.append(h.cyl(0.508, (x, y, zk0 - 1.0), "z", top - zk0 + 1.0))
    add(f"Plate rim wiper {lab} (carbon-filled PTFE, cut to the rounded rectangle; keeps powder out of the hot gap)",
        h.ring_loop("z", (0, 0, 0), (px - 1.1, py - 1.1), (bx - px) + 1.1, (-2.9, -1.5), rp - 1.1), C["white"], step, (0, 0, 300), mat="ptfe",
        bom="B2", section=True, **pg)
    add(f"Heater block {lab} (6061-T6, pull-stud socket, four plunger holes)", blk, C["alu"], step, (0, 0, 250), mat="al6061", bom="H1", section=True, **pg)
    add(f"Plate detent plungers {lab} (4 x McMaster 85015A47 ball-nose spring plunger, M6 x 1, Ø3.5 ball, 9-13 N, at 45 deg in the heater block; balls in the pull stud's neck)",
        h.comp(plungers), C["steel"], step, (0, 0, 240), mat="steel", bom="B1", section=True, **pg)
    add(f"Cartridge heaters {lab} ({m['heaters']} x {m['heater_w']:.0f} W, 24 V, Ø6 x {m['heater_l']:.0f})", h.comp(heaters), C["hot"], step,
        (0, 0, 220), mat="steel", bom="H1", section=True, **pg)
    add(f"Type K thermocouples {lab} (control, edge, limit; 0.04 in. ungrounded, 316 sheath)", h.comp(tcs), C["yellow"], step,
        (0, 0, 220), mat="steel", bom="H1", section=True, **pg)
    bore_d = 3.4
    zsh = (zk0 + MP.BREAK_T / 3, zk0 + 2 * MP.BREAK_T / 3)
    so = []
    for r, a in L["standoffs"]:
        x, y = polar(r, a)
        for z0, z1 in ((zk0, zsh[0] - 0.15), (zsh[0] + 0.15, zsh[1] - 0.15), (zsh[1] + 0.15, zk0 + MP.BREAK_T)):
            so.append(h.cyl(L["sd"] / 2, (x, y, z0), "z", z1 - z0).cut(h.cyl(bore_d / 2, (x, y, z0 - 1), "z", z1 - z0 + 2)))
    add(f"Macor standoff rings {lab} ({len(L['standoffs'])} standoffs x 3 rings, Ø{L['sd']:.0f}, cut from 8489K75 rod; thermal break)", h.comp(so),
        C["white"], step, (0, 0, 200), mat="macor", bom="H1", section=True, **pg)
    sh = []
    for zz in zsh:
        d = h.rbox(-(kx - 1.0), kx - 1.0, -(ky - 1.0), ky - 1.0, zz - 0.15, zz + 0.15, rk - 1.0)
        for r, a in L["standoffs"]:
            x, y = polar(r, a)
            d = d.cut(h.cyl(bore_d / 2, (x, y, zz - 1), "z", 2))
        for r, a in L["heaters"]:
            x, y = polar(r, a)
            d = d.cut(h.cyl(3.4, (x, y, zz - 1), "z", 2))
        for nm, r, a in L["tcs"]:
            x, y = polar(r, a)
            d = d.cut(h.cyl(1.2, (x, y, zz - 1), "z", 2))
        sh.append(d)
    add(f"Radiation shields {lab} (2 x 0.3 mm polished 316, clamped between the Macor rings)", h.comp(sh), C["ss"], step, (0, 0, 190), mat="ss316l",
        bom="H1", section=True, **pg)
    head = h.rbox(-kx, kx, -ky, ky, zh0, zh0 + MP.HEAD_T, rk)
    zs0, zs1 = zh0 + 6.0, zh0 + 12.0
    sd_ = 3.0
    head = head.cut(h.ring_loop("z", (0, 0, 0), (kx - sd_, ky - sd_), sd_ + 1.0, (zs0, zs1), max(rk - sd_, 0.5)))
    head = head.cut(h.cyl(5.0, (0, 0, zh0 + 7.0), "z", MP.HEAD_T))
    head = head.cut(h.cyl(rod_od / 2 + 0.02, (0, 0, zh0 - 1), "z", 9.0))
    for r, a in L["heaters"]:
        x, y = polar(r, a)
        head = head.cut(h.cyl(4.0, (x, y, zk0 - 8.0), "z", 8.1))
    for nm, r, a in L["tcs"]:
        x, y = polar(r, a)
        head = head.cut(h.cyl(1.6, (x, y, zk0 - 3.0), "z", 3.1))
    add(f"Piston head {lab} (6061-T6, cool side of the break)", head, C["alu"], step, (0, 0, 170), mat="al6061", bom="B1", section=True, **pg)
    add(f"Bore seal {lab} (aramid felt + carbon-filled PTFE scraper, cut to the rounded rectangle)",
        h.ring_loop("z", (0, 0, 0), (kx - sd_ + 0.2, ky - sd_ + 0.2), (bx - kx) + sd_ - 0.2, (zs0 + 0.2, zs1 - 0.2), max(rk - sd_ + 0.2, 0.5)),
        C["white"], step, (0, 0, 170), mat="felt", bom="B1", mcm="SEAL_PISTON", section=True, **pg)
    add_rod_end(h, add, key, lab, z, rod_od, rod_id, step, pg)


def add_rod_end(h, add, key, lab, z, rod_od, rod_id, step, pg):
    """The hollow rod from the piston head down to the rod end, the rod end's feedthrough block and its striker (every module)."""
    C = h.C
    zc, zh0 = z["zc"], z["zh0"]
    zr0 = zc + MP.ROD_END_T
    rod_lab = "3/8 in. x 0.035 in." if key == "S25" else "5/8 in. x 0.065 in."
    add(f"Hollow piston rod {lab} ({rod_lab} seamless 316, polished Ra <= 0.2 um where it runs in the rod glands; inert inside; leads run down it)",
        h.tube(rod_od / 2, rod_id / 2, (0, 0, zr0), "z", zh0 + 8.0 - zr0), C["ss"], step, (0, 0, 140), mat="ss316l",
        bom="B1", section=True, **pg)
    # rod end (electrical.md section 6, FT1, and 13.3): a 316L block with the rod TIG-welded into its top and an 81 x 16 mm feedthrough
    # face toward the front (-y). Seven weld-ins are TIG-welded at the face, so the gas boundary at the rod end is metal, glass/ceramic
    # and welds, no O-ring (it was a LEMO 1B receptacle on an O-ring, which misses the leak and current spec).
    # Why 81 x 16 (72 x 16 in round 5; ROD_FT says why it grew) and not ~30 mm square: the rod end cannot grow in height. Above: the gland plate is 2.5 mm over the cap at the +8 mm
    # overtravel, and the handle's two M4 screw heads hang 8 mm below the gland plate in front of the rod (joints.py), so in front of
    # the cap the block stops at zc + 17. Below: the Z arm, and on the module's way out (MODULE_PATH) the striker clears the guard's
    # bottom rail by 3 mm. And forward: on the way out the module rises at y -190 just behind that rail, so nothing may stand more than
    # ~50 mm in front of the rod. Hence one row: the six type K sleeves sit 26 mm deep in blind bores (their welds at the face, 12 mm
    # proud), joined to the rod bore by one cross-drilling; the power sleeve (24 mm) stands 21 mm proud over a small pocket.
    RF = ROD_FT
    yf, hw = RF["face_y"], RF["face_w"] / 2
    cap = h.cyl(11.0, (0, 0, zc + 5.0), "z", MP.ROD_END_T - 5.0)                                   # rod socket (rod welded in)
    blk = h.box(-hw, hw, yf, RF["back_y"], zc + RF["face_z0"], zc + RF["face_z1"])                  # feedthrough body
    body = h.fuse([cap, blk])
    body = body.cut(h.cyl(12.85, (0, 0, zc - 0.01), "z", 5.01))                                      # striker pocket (striker screwed in it)
    zt, zp = zc + RF["tc_z"], zc + RF["pwr_z"]
    cav = [h.box(-7.5, 7.5, yf + RF["wall"], -14.0, zc + 5.5, zc + 16.0),                           # pocket behind the power sleeve
           h.box(-4.5, 4.5, -15.0, 0.0, zc + 9.0, zc + 15.0),                                       # channel to the rod bore
           h.cyl(rod_id / 2, (0, 0, zc + 9.0), "z", MP.ROD_END_T - 8.0),                            # the rod bore
           h.cyl(2.0, (-hw + 3.0, RF["xdrill_y"], zt), "x", 2 * hw - 6.0)]                          # cross-drilling (ends welded shut)
    # round 6: each cavity is cut on its own. Cutting them as one fused compound left the cross-drilling's own volume behind as
    # eight loose solids between the type K bores (280 mm3; the machining hours script counted the block as nine pieces)
    for c in cav:
        body = body.cut(c)
    sleeves = [h.cyl(RF["pwr_d"] / 2, (0.0, yf - RF["pwr_out"], zp), "y", RF["pwr_out"] + RF["wall"])]
    body = body.cut(h.cyl(RF["pwr_d"] / 2, (0.0, yf - 1.0, zp), "y", RF["wall"] + 2.0))
    for x in RF["tc_x"]:
        L_in = RF["tc_len"] - RF["tc_out"]
        body = body.cut(h.cyl(RF["tc_d"] / 2, (x, yf - 1.0, zt), "y", L_in + 1.0))                 # blind bore, its end on the cross-drilling
        sleeves.append(h.cyl(RF["tc_d"] / 2, (x, yf - RF["tc_out"], zt), "y", RF["tc_len"]))
    if len(body.Solids()) > 1:                       # keep the block itself if a boolean still leaves a loose sliver
        body = max(body.Solids(), key=lambda s: s.Volume())
    add(f"Rod end {lab}: 316L feedthrough block, rod welded into its top, {RF['face_w']:.0f} x 16 mm face to the front", body, C["ss"], step, (0, 0, 120),
        mat="ss316l", bom="H1", section=True, **pg)
    add(f"Rod end {lab} feedthroughs, welded in ({RF['label']})", h.comp(sleeves), C["ss"], step, (0, -60, 120), mat="ss316l",
        mass_kg=RF["mass_kg"], bom="H1", mcm=RF["pn"], section=True, **pg)
    add(f"Striker disc {lab} (416 stainless, on the pot magnet)", h.cyl(12.7, (0, 0, zc), "z", 5.0), C["steel"], step,
        (0, 0, 110), mat="steel", bom="B2", section=True, **pg)


# Z servo position (round 6, 2026-11-25, hot-swap.md §3.2a): folded to the back of the actuator (x 0, y 130), so the right-hand zero-point
# module can hang where the servo was (x 34-94, y 28-110). Its body hangs through a window in the base plate (lpbf_low section 1) and
# stays 5.4 mm in front of the outlet hose's run behind the chamber (y 165-191)
ZSERVO = dict(x=0.0, y=130.0)


def add_zstage(h, add, step=3):
    """Folded Z stage hung from the chamber floor, sized for the heated stack. Group 'zstage' follows the piston."""
    C = h.C
    zf = -MP.FLOOR_T
    z = zlevels()
    zc = z["zc"]                                         # coupling face at z_p = 0
    a0 = zc - MP.ARM_T
    ax0, ax1, ay0, ay1 = -23.0, 23.0, 66.0, 94.0
    # since 2026-12-09: THK KR2602A-0160 at its real 250 mm rail, z -347.5..-97.5 (zstage_span); it was a 99 mm travel envelope
    az0, az1 = zstage_span()
    ZA = MP.ZACT
    zg = dict(group="zstage")
    sx, sy = ZSERVO["x"], ZSERVO["y"]
    # 108 (was 100) deep in y. Round 6: x -45..48 (was -40..100: it carried the servo at x 64). Its four counterbored M5 screws (joints.py)
    # sit either side of the 60 mm bracket, at x -37 and x 40, so each head comes straight down past the bracket (>= 2.75 mm) when undone
    # (operations.md A2.36: at x -33 the two left heads were 1.25 mm under the widened bracket)
    # 2026-12-09: its front edge y 60 -> 65.5, behind the floor port's rebate (y +/-64.5): B3's flange (y +/-64.3) drops out of the rebate
    # past it, 1.2 mm clear (interference.py: it had come down onto the flange's front 4.3 mm and the bracket's 2.3 mm)
    add("Z mounting flange (bolted under the floor)", h.box(-45, 48, 65.5, 108, zf - 10, zf), C["alu"], step, (0, 120, 0), mat="al6061", bom="M3")
    add(f"Z actuator body ({ZA['model']}: KR26 U-rail, {ZA['lead']:.0f} mm lead, {ZA['stroke']:.0f} mm stroke, {ZA['rail']:.0f} mm rail)",
        h.box(ax0, ax1, ay0, ay1, az0, az1), C["steel"], step, (0, 160, 0), mat="steel", mass_kg=2.1, bom="M3", mcm="ACT_Z")
    # the bracket and belt housing run back from the actuator to the servo (2:1 belt, y 80 to y 130), 60 wide, cantilevered 52 mm behind
    # the flange's back edge; its front face is 0.5 mm in front of the actuator's (was 4 mm, until 2026-12-09: B3's flange, above)
    bh = h.box(-30.0, 30.0, ay0 - 0.5, sy + 30.0, az1, zf - 10).cut(h.cyl(19.2, (sx, sy, az1 - 1), "z", 3.0)).cut(h.cyl(5.0, (sx, sy, az1), "z", 25))
    add("Z bracket + fold-back belt housing (2:1)", bh, C["anod"], step, (0, 160, 0), mat="al6061", bom="M3")
    add("Z servo (ClearPath-SD, NEMA 23, folded)", h.place(h.servo_nema23(100.0, 18.0), (sx, sy, az1), (0, 1, 0), (0, 0, 1)),
        C["motor"], step, (0, 200, 0), mat="misc", mass_kg=1.6, bom="M2")
    add("Z carriage (the KR26's long block, ~65 mm)", h.box(-21, 21, 56, ay0, a0, a0 + ZA["block"]), C["steel"], step, (0, 160, 0), mat="steel",
        bom="M3", **zg)
    arm = h.rbox(-30, 30, -22, 56, a0, zc, 6).cut(h.cyl(12.7, (0, 0, zc - 7.0), "z", 7.1))
    add("Z lift arm (6061, 12 mm, pot-magnet coupling)", arm, C["alu"], step, (0, -150, 0), mat="al6061", bom="M3", **zg)
    add("Pot magnet (NdFeB in a steel cup, Ø25 x 7, 44 lbf, holds the rod's striker)", h.cyl(12.5, (0, 0, zc - 7.0), "z", 7.0), C["steel"], step,
        (0, -150, 0), mat="steel", bom="B2", **zg)


def reservoir_shape(h, key, xd, z0):
    """Reservoir body: wedge (plane-flow) hopper over an 8 mm outlet slot, interior ix x iy x iz, 1.2 mm 304 walls."""
    r = MP.RESERVOIRS[key]
    t = 1.2
    ix, iy, iz, wh = r["ix"], r["iy"], r["iz"], r["wedge_h"]
    zi = z0 + MP.GATE_T                                   # interior bottom (slot) level
    sw = MP.SLOT_W / 2
    outer = (cq.Workplane("XZ").polyline([(xd - sw - t, zi - 0.01), (xd + sw + t, zi - 0.01), (xd + ix / 2 + t, zi + wh), (xd + ix / 2 + t, zi + iz),
                                          (xd - ix / 2 - t, zi + iz), (xd - ix / 2 - t, zi + wh)]).close()
             .extrude(iy / 2 + t, both=True).val())
    inner = (cq.Workplane("XZ").polyline([(xd - sw, zi - 1), (xd + sw, zi - 1), (xd + sw, zi), (xd + ix / 2, zi + wh), (xd + ix / 2, zi + iz + 1),
                                          (xd - ix / 2, zi + iz + 1), (xd - ix / 2, zi + wh), (xd - sw, zi)]).close()
             .extrude(iy / 2, both=True).val())
    return outer.cut(inner), zi


def add_reservoir(h, add, key, xd, z_dock, step=7):
    """Reservoir docked on the metering base (slides out to the front on the dovetail, 'cartridge' group).

    Sealing (seals.md item 1): every reservoir has the same 30 x 112.4 mm base plate, so one dock takes S, M and L. The
    plate's underside seals on an FKM face O-ring in the dock face round the 12 x 100 mm dose opening; the dovetail rails'
    lips carry a 2 deg ramp over the last 15 mm of travel that pulls the plate 0.5 mm down onto that O-ring as the robot (or
    a hand) pushes it home, and a ball-nose spring plunger holds it there (the model draws the docked pose). The top is a
    welded 304 frame with an O-ring-sealed lid on two M3 screws, and the shutter runs in a slot closed at both ends, so a
    docked reservoir is a sealed part of the gas envelope and is purged with it."""
    C = h.C
    r = MP.RESERVOIRS[key]
    body, zi = reservoir_shape(h, key, xd, z_dock)
    cg = dict(group="cartridge")
    L2 = MP.RES_BASE_HALF_Y
    base = h.box(xd - 15, xd + 15, -L2, L2, z_dock, z_dock + MP.GATE_T).cut(h.box(xd - MP.SLOT_W / 2, xd + MP.SLOT_W / 2, -r["slot"] / 2, r["slot"] / 2, z_dock - 1, z_dock + MP.GATE_T + 1))
    base = base.cut(h.box(xd - 13, xd + 13, -L2 + 3.0, L2 - 3.0, z_dock + 1.0, z_dock + 2.4))       # shutter slot, closed at both ends
    # top frame (304, 6 mm, welded on the hopper walls): overhangs the inside by 5 mm (sides) and 12 mm (ends) to carry the lid seal
    zt = zi + r["iz"]
    ox, oy = r["ix"] / 2 + 1.2, r["iy"] / 2 + 1.2
    fx, fy = r["ix"] / 2 - 5.0, r["iy"] / 2 - 12.0
    frame = h.box(xd - ox, xd + ox, -oy, oy, zt, zt + 6.0).cut(h.rbox(xd - fx, xd + fx, -fy, fy, zt - 1, zt + 7.0, 2.0))
    add(f"Reservoir {key} ({r['vol_cm3']:.0f} cm3, 304 SS wedge hopper, {r['slot']:.0f} mm outlet for the {r['for_module']} module; same 30 x 112 mm dock plate for every size)",
        h.fuse([body, base, frame]), C["ss"], step, (0, 0, 380), mat="ss304", bom="R1", mcm="HOPPER", **cg)
    gate = h.box(xd - 12.8, xd + 12.8, -L2 + 3.5, L2 - 3.5, z_dock + 1.1, z_dock + 2.3).cut(
        h.box(xd - MP.SLOT_W / 2, xd + MP.SLOT_W / 2, -r["slot"] / 2, r["slot"] / 2, z_dock, z_dock + 3))
    add(f"Reservoir {key} shutter (shown open, as docked; in a slot closed at both ends, springs shut when the reservoir slides out)", gate, C["steel"], step,
        (0, 0, 360), mat="ss304", bom="R1", **cg)
    fill = r["vol_cm3"] * 0.8
    pw = h.box(xd - r["ix"] / 2 + 0.5, xd + r["ix"] / 2 - 0.5, -r["iy"] / 2 + 0.5, r["iy"] / 2 - 0.5, zi + r["wedge_h"], zi + r["wedge_h"] + max(4.0, (fill * 1000 / (r["ix"] * r["iy"])) - r["wedge_h"] * 0.6))
    add(f"Reservoir {key} powder", pw, C["powder"], step, (0, 0, 380), mat="powder", bom="R1", **cg)
    # lid: 4 mm 6061 on the frame, FKM 1.78 mm face O-ring in its underside (Parker 1.32 x 2.3), two M3 screws (joints.py) into blind
    # tapped holes in the frame outside the seal
    top = zt + 6.0 + 4.0
    hz1 = 258.0
    (gi_x, gi_y) = h.fit_loop((fx + 1.5, fy + 1.5), 3.5, 2.5, 1.0)[0]
    w = MP.FACE_1P78["width"]
    groove = h.rbox(xd - gi_x - w, xd + gi_x + w, -gi_y - w, gi_y + w, zt + 6.0 - 0.01, zt + 6.0 + 1.32, 3.5 + w).cut(
        h.rbox(xd - gi_x, xd + gi_x, -gi_y, gi_y, zt + 5.0, zt + 8.0, 3.5))
    hd = h.box(xd - 4, xd + 4, -30, 30, hz1 - 10, hz1)
    if top - 0.5 < hz1 - 10.0:
        hd = h.fuse([hd, h.box(xd - 4, xd + 4, -6, 6, top - 0.5, hz1 - 9.9)])
    lid = h.fuse([hd, h.box(xd - ox, xd + ox, -oy, oy, zt + 6.0, top)]).cut(groove)
    add(f"Reservoir {key} lid with robot handle (grip plane z = 258 for every size; FKM O-ring face seal on the top frame)", lid,
        C["anod"], step, (0, 0, 420), mat="al6061", bom="R1", **cg)
    ring = h.rbox(xd - gi_x - w + 0.2, xd + gi_x + w - 0.2, -gi_y - w + 0.2, gi_y + w - 0.2, zt + 6.0, zt + 6.0 + 1.32, 3.5 + w - 0.2).cut(
        h.rbox(xd - gi_x, xd + gi_x, -gi_y, gi_y, zt + 5.0, zt + 8.0, 3.5))
    per = 2 * (2 * gi_x + 2 * gi_y) - (8 - 2 * math.pi) * 3.5
    pk = MP.pick_ring(per)
    add(f"Reservoir {key} lid O-ring (FKM 75A {pk[0]})", ring, C["black"], step, (0, 0, 420), mat="fkm", bom="R1", **cg)
    h.GLANDS[f"reservoir_lid_{key}"] = dict(kind="face", ring=pk[0], cs=1.78, depth=1.32, width=w, inner_perimeter=per, groove_mat="al", T=45.0,
                                            closure=f"reservoir {key} lid on its top frame")
    return dict(lid_screws=[(xd, s * (r["iy"] / 2 - 2.5), top) for s in (-1, 1)], frame_top=zt + 6.0)
