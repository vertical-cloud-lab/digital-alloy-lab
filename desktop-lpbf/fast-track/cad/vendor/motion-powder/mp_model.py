"""Motion and powder handling at high fidelity (#349, FT-1 high-fidelity reconstruction 2 of 6).

ft_model.build() draws the stages, the piston and bed, and the recoater; at its end it hands the part list to
upgrade(), which swaps this subsystem's envelopes for the real parts, keeping each part's name (the checks find parts
by name) and adding the parts the envelopes left out (connectors, plugs, cables, seals, leads):

  stages     the Zaber X-LSM150B / X-LSM100B and X-VSR20A rebuilt from Zaber's STEP (mp_zaber), with the knob, the M8
             receptacles, the terminal block and the LED as their own parts; the daisy chain's plugs and cables.
  recoater   the made parts from fab/parts.py (bent-sheet hopper, cord clamp, arm, carriage bracket, stage shield), the
             silicone cord, the QFF-130DHVZ-12290 vibration motor from its drawing, and its cable's rolling loop.
  piston/bed the made parts from fab/parts.py (well blocks, heater plates, substrates, rod, gland, rod-end block,
             bracket plate and riser, overflow cups, Ø25 sleeve), the cartridge heaters with their leads, the gland's
             AS568-112 rod seals and -030/-031 face seals, the Macor standoffs at the rod's real 5/16 in.

FT_MP_HIFI=0 in the environment turns it off (the "before" renders). Every swap is logged in LOG (part, what changed,
bounding boxes before and after) for FIDELITY.md and the stills.
"""
from __future__ import annotations

import functools
import math
import os
import pathlib
import sys

import cadquery as cq

HERE = pathlib.Path(__file__).resolve().parent
CAD = HERE.parent.parent
FAB = CAD.parent / "fab"
for p_ in (str(HERE), str(FAB)):
    if p_ not in sys.path:
        sys.path.insert(0, p_)
import mp_zaber as Z  # noqa: E402

V = cq.Vector
ENABLED = os.environ.get("FT_MP_HIFI", "1") != "0"
LEADS_ON = os.environ.get("FT_LEADS_HIFI", "1") != "0"     # #363 child 8: the block's leads as wires (mp_leads)
LOG: list[dict] = []
LAST_CTX: dict = {}                # the last upgrade()'s numbers (cable bends, hopper report), for mp_checks

# the recoater cordset leaves the X-LSM150B's "prev" receptacle through a right-angle plug pointing up (a straight
# plug ends 0.4 mm past the back wall); its fixed bends need 5 x 4.5 = 22.5 mm, so it is led up and into an M16 gland
# in the back wall at this x, z (world; ft_model cuts and draws the gland here)
M8_GLAND_XZ = (-125.4, 40.0)       # a 2-hole insert: the cordset 2.4 mm to its left, the vibration motor's cable right
R_FIXED = 25.0                     # the M8 cordset's bends (>= 5 x 4.5 mm)
# FT-1V: the cordset and the motor cable share the cube's KF-25 electrical feedthrough 1 (Accu-Glass 9C-K25, x -88)
# with the well block's TC lead (mp_leads; the 8 heater wires go to feedthrough 2, x +32): 4 + 2 + 2 of its 9 pins. The
# two cables reach the plate's bore at these (dx, dz) from its center, and run on, square to the plug for the last
# 10 mm, to its vacuum-side plug's face (mp_leads.cube_plugs: 40 mm on, in the KF-25 port's bore) at CUBE_PLUG_AT,
# inside its Ø15.2 beside the TC lead (+4.0, +3.0): edges at r 5.6 and 5.5, 3.6 mm and more apart
CUBE_FT_OFFSETS = dict(m8=(-6.0, 0.0), motor=(-3.0, -6.0))
CUBE_PLUG_AT = dict(m8=(-3.0, 1.5), motor=(0.5, -4.0))
# the vibration motor's cable: Kabeltronik PURtronic Highflex 2 x 0.14 mm2 (212021400), Ø3.0 PUR over TPE-E cores,
# bend radius 6 x OD fixed and 10 x OD moving, -20 to +80 C moving (Kabeltronik's data sheet via Conrad 486521, read
# 2026-12-10). 0.14 mm2 at 128 ohm/km: the motor's 450 mA drops 0.07 V over 0.6 m and back
MOTOR_CABLE_D = 3.0
MOTOR_CABLE_R = dict(fixed=6.0, moving=10.0)       # least bend radius, x OD
# the recoater's screws: (thread, head, length under the head, what it clamps (mm), thread it goes into (mm), where).
# Lengths chosen so each ends inside its thread (mp_checks.screw_checks); #349 found the first choices bottomed out.
SCREWS = dict(
    clamp=("M2", "button", 3.0, 0.79, None, "wall A (0.79) into the cord clamp's M2 (MK-08c: thread 3; MK-28c: 2.5)"),
    arm_hopper=("M3", "button", 6.0, 0.79, 6.0, "the hopper's end wall (0.79) into the arm's M3 (thread 6)"),
    arm_bracket=("M3", "shcs", 10.0, 8.0 - 3.4, 6.0, "the arm's c'bore floor (8 - 3.4) into the bracket's M3 (thread 6)"),
    bracket=("M3", "shcs", 6.0, 6.0 - 3.4, 3.7, "the foot's c'bore floor (6 - 3.4) into the carriage's top plate, 3.7 "
             "thick on a solid block (Zaber drawing X-LSM-E: 3.7; STEP: no hole in the block under the taps)"),
)
SEAL_COLOR = "#1b1b1b"

# designed contacts of the parts added here (ft_checks.JOINTS takes these)
JOINTS = [
    ("knob, M8 receptacles, terminal block, LED", "Zaber X-", "knob and connectors in the controller housing"),
    ("Recoater M8 cordset plug", "Recoater M8 data and power cable", "the cable leaves the plug"),
    ("X-VSR20A chain plug", "Zaber X-VSR20A", "plug on the stage's 'next' receptacle"),
    ("X-VSR20A chain plug", "Recoater M8 cordset outside", "the cordset ends in the plug"),
    ("X-VSR20A power plug", "Zaber X-VSR20A", "plug in the stage's terminal block"),
    ("X-VSR20A M8 cable", "Zaber X-VSR20A", "X-USBDC on the stage's 'prev' receptacle"),
    ("Recoater M8 cordset outside", "IP68 cable glands", "cable through the gland"),
    ("Hopper rivets", "Hopper, ", "rivets through A's end walls and B's flanges"),
    ("Cord-clamp screws", "Cord clamp", "M2 in the clamp's taps (hole positions: mp_checks)"),
    ("Cord-clamp screws", "Hopper, ", "through wall A from inside"),
    ("Arm screws", "Carriage bracket and arm", "M3 in the arm's and bracket's taps (hole positions: mp_checks)"),
    ("Arm screws", "Hopper, ", "through the end wall from inside"),
    ("Bracket screws to the carriage", "X-LSM carriage", "M3 in the carriage's taps (hole positions: mp_checks)"),
    ("Bracket screws to the carriage", "Carriage bracket and arm", "heads in the foot's c'bores"),
    ("Vibration motor weight, swept", "Vibration motor, QFF", "the weight's own sweep"),
    ("Vibration motor saddle", "Vibration motor, QFF", "motor on its saddle, in its ties"),
    ("Vibration motor saddle", "Carriage bracket and arm", "saddle and ties on the arm"),
    ("Vibration motor, QFF", "Carriage bracket and arm", "ties round the arm"),
    ("Vibration motor cable", "Vibration motor, QFF", "leads soldered to the tabs"),
    ("Vibration motor cable", "IP68 cable glands", "cable through the gland's 2-hole insert"),
    ("Vibration motor cable", "KF-25 ports", "cable on the feedthrough"),
    ("heaters: leads", "heaters,", "leads leave the cartridges"),
    ("heater: leads", "heater,", "leads leave the cartridge"),
    ("heaters: leads", "Well-block heater and TC leads", "leads join the bundle"),
    ("Well-block heater and TC leads", "Well-block heater and TC leads", "the bundle's own wires, splices and clamp"),
    ("Well-block heater and TC leads", "Well-block thermocouple", "the probe's sheath runs on out of its hole"),
    ("heaters: leads", "Well block", "leads leave the heater holes"),
    ("heaters: leads", "Heater plate", "leads in the plate's lead grooves"),
    ("heater: leads", "Heater plate", "leads in the plate's lead grooves"),
    ("heaters: leads", "Piston rod", "leads down the rod's bore"),
    ("heater: leads", "Piston rod", "leads down the rod's bore"),
    ("heaters: leads", "Potted lead plug", "leads into the potted plug"),
    ("heater: leads", "Potted lead plug", "leads into the potted plug"),
    ("Plate thermocouple's lead", "Plate thermocouple", "the lead leaves the probe's end"),
    ("Plate thermocouple's lead", "Heater plate", "lead in the plate's TC groove"),
    ("Plate thermocouple's lead", "Piston rod", "lead into and down the rod's bore"),
    ("Plate thermocouple's lead", "Potted lead plug", "lead into the potted plug"),
    ("Gland O-rings", "Rod gland plate", "seals in their grooves"),
    ("Gland O-rings", "Piston rod", "rod seals on the rod"),
    ("Gland O-rings", "Saginaw", "face seal squeezed against the floor"),
    ("Gland O-rings", "Cube bottom plate", "face seal squeezed against the floor"),
]


# --------------------------------------------------------------------------------------------------
# helpers
# --------------------------------------------------------------------------------------------------
def _bb(s):
    b = s.BoundingBox()
    return [round(v, 2) for v in (b.xmin, b.xmax, b.ymin, b.ymax, b.zmin, b.zmax)]


class _Parts:
    """The part list with swap/add by name (ft_model.Part records)."""

    def __init__(self, parts, M, state):
        self.parts, self.M, self.state = parts, M, state

    def find(self, start, pid=None):
        for p in self.parts:
            if p.name.startswith(start) and (pid is None or p.pid == pid):
                return p
        return None

    def swap(self, start, shape, why, pid=None, name=None, color=None, opacity=None):
        p = self.find(start, pid)
        if p is None or shape is None:
            return None
        LOG.append(dict(state=self.state, part=p.name, new_name=name or p.name, why=why, before=_bb(p.shape),
                        after=_bb(shape)))
        p.shape = shape
        if name:
            p.name = name
        if color:
            p.color = color
        if opacity is not None:
            p.opacity = opacity
        return p

    def drop(self, start, why, pid=None):
        p = self.find(start, pid)
        if p is not None:
            LOG.append(dict(state=self.state, part=p.name, new_name="(removed)", why=why, before=_bb(p.shape), after=None))
            self.parts.remove(p)

    def add(self, name, shape, color, pid="", sub="", group="", opacity=1.0, why=""):
        if shape is None:
            return
        self.parts.append(self.M.Part(name, shape, color, pid, sub, group, opacity))
        LOG.append(dict(state=self.state, part="(new)", new_name=name, why=why, before=None, after=_bb(shape)))


def _comp(shapes):
    return cq.Compound.makeCompound([s for s in shapes if s is not None])


@functools.lru_cache(maxsize=None)
def _fab(fn, *args):
    """A fab/parts.py piece list (cached): fn name -> [Piece]."""
    import parts as F  # fab/parts.py
    r = getattr(F, fn)(*args)
    return r if isinstance(r, list) else [r]


def _piece(fn, pid, *args):
    for pc in _fab(fn, *args):
        if pc.pid == pid:
            return pc
    raise KeyError(f"{fn}{args}: no {pid}")


# --------------------------------------------------------------------------------------------------
# entry point
# --------------------------------------------------------------------------------------------------
def upgrade(parts, state, pz, hx, piston, monitoring, bed):
    if not ENABLED:
        return parts
    M = sys.modules["ft_model"]
    R = _Parts(parts, M, state)
    ctx = _context(M, state, pz, hx, piston, bed)
    if ctx["has_cassette"]:
        _bed(R, ctx)
    if ctx["has_stages"]:
        _stages(R, ctx)
        _recoater(R, ctx)
        _piston(R, ctx)
    LAST_CTX.clear()
    LAST_CTX.update(ctx)
    return R.parts


def _context(M, state, pz, hx, piston, bed):
    P, L = M.P, M.levels(state)
    i_state = M.STATES.index(state)
    c = dict(state=state, pz=pz, hx=hx, piston=piston, bed=bed, P=P, L=L, M=M,
             has_box=state in ("S2", "FT-0", "FT-1"), has_cassette=i_state >= M.STATES.index("FT-0"),
             has_stages=state in ("FT-1", "FT-1V"), cube=state == "FT-1V")
    c["zbed"] = L["dz"]
    c["zt"] = c["zbed"] + pz
    if bed == "t3":
        c["hp_z0"] = c["zt"] - M.T3["sub_t"] - M.T3["hp_t"]
    else:
        c["hp_z0"] = c["zt"] - P["sub_t"] - P["hp_t"]
    c["rod_bot"] = c["hp_z0"] - L["rod_vis"]
    c["plat_top"] = c["rod_bot"] - P["rod_end_z"]
    c["s"] = pz - P["pz_bot"]
    c["vsr_base"] = c["plat_top"] - P["vs_h"] - c["s"]
    c["zb"] = P["bench_z"]
    c["y1"], c["t"] = 195.5, P["box_t"]
    return c


# --------------------------------------------------------------------------------------------------
# stages
# --------------------------------------------------------------------------------------------------
def _stages(R, c):
    M, P, L = c["M"], c["P"], c["L"]
    C = M.C
    rc = M.rc_of(c["state"])
    model = rc["stage"]
    z0 = L["deck_top"]
    Tr = V(rc["x0"], rc["y"], z0)
    m1 = "M1d" if model.startswith("X-LSM150") else "M1c"
    st = Z.x_lsm(model, c["hx"] - rc["x0"])
    R.swap(f"Zaber {model} recoater stage", st["body"].translate(Tr), "rebuilt from Zaber's STEP (channel, end caps, "
           "motor, controller housing, screws): three-view hulls with the round holes", pid=m1)
    R.swap("X-LSM carriage", st["carriage"].translate(Tr), "rebuilt from Zaber's STEP", pid=m1)
    R.add(f"Zaber {model} knob, M8 receptacles, terminal block, LED", st["hardware"].translate(Tr), C["black"], m1,
          "recoater", why="from Zaber's STEP; the old box had none")
    pr = Z.ports(model)
    W = lambda p_: V(*p_) + Tr  # noqa: E731
    # the chain cordset: right-angle female plug on "M8 male (prev)", cable up and into the back-wall gland (box) or
    # to the back plate's KF-25 feedthrough (cube)
    prev = pr["M8 male (prev)"]
    plug, start, e = Z.m8_angled(W(prev["root"]), prev["axis"], (0, 0, 1))
    R.add("Recoater M8 cordset plug, right-angle female (Murrelektronik 7000-08101)", plug, C["black"], "M1e",
          "recoater", why="the straight plug's back ends 0.4 mm past the back wall")
    d = Z.M8_ANGLED["cable_d"]
    if c["has_box"]:
        gx, gz = M8_GLAND_XZ
        yw = c["y1"]
        x_, y_ = start.x, start.y
        # up 8, an S toward -y (9.3 mm) to leave room for the last bend, up, then 90 deg into the gland along +y
        xg = gx - 2.4                            # the cordset's hole in the gland's 2-hole insert
        pts = [start, V(x_, y_, start.z + 8.0), V(x_, y_ - 9.3, start.z + 28.0), V(xg, y_ - 9.3, gz),
               V(xg, yw + c["t"] + 22.0, gz)]
        if abs(xg - x_) > 0.05:
            raise ValueError(f"M8 gland hole x {xg} is not over the plug's exit x {x_:.2f}")
    else:
        yc = P["deck_c"][1]
        fx, fy, fz = -88.0, yc + P["cube_in"] / 2 - 4, L["cube_c"] - 60
        fx += CUBE_FT_OFFSETS["m8"][0]
        # up, then straight for the feedthrough on the back plate, the last 8 mm square to it, and on into its plug
        import mp_leads as ML
        px, py, pz_ = ML.cube_plugs(c)[0]
        qx, qz = px + CUBE_PLUG_AT["m8"][0], pz_ + CUBE_PLUG_AT["m8"][1]
        pts = [start, V(start.x, start.y, fz), V(fx, fy - 8.0, fz), V(fx, fy, fz), V(qx, py - 10.0, qz), V(qx, py, qz)]
    cab, rmin, length = Z.cable(pts, d, R_FIXED)
    c["m8_cable"] = dict(rmin=rmin, length=length, need=5 * d)
    R.swap("Recoater M8 data and power cable", cab, f"real plug and bends: least bend radius {rmin:.1f} mm "
           f"(fixed: 5 x {d} = {5 * d:.1f}), {length:.0f} mm inside", name="Recoater M8 data and power cable, "
           "Ø4.5 PUR (Murrelektronik 7000-08101)", pid=m1)


def _vsr_world(c):
    """X-VSR20A local -> world: turned 180 deg about z (housing to +y), base on vsr_base."""
    base = c["vsr_base"]
    return lambda s: s.rotate(V(0, 0, 0), V(0, 0, 1), 180).translate(V(0, 0, base))


def _piston(R, c):
    M = c["M"]
    C = M.C
    if c["piston"] != "zaber":
        return
    w = _vsr_world(c)
    v = Z.x_vsr20a(c["s"])
    R.swap("Rod-end block", _piece("mk15_clamp", "MK-15c").solid.translate(V(0, 0, c["plat_top"])), "fab's block (MK-15c)")
    zb, h = c["zb"], 15.0
    R.swap("Piston-stage bracket plate and riser", _comp([_piece("mk15_plate", "MK-15a").solid.translate(V(0, 0, zb + 2 * h)),
                                                       _piece("mk15_riser", "MK-15b").solid.translate(V(0, 0, zb + 2 * h + 10))]),
           "fab's plate (MK-15a) and riser (MK-15b)")
    R.swap("Zaber X-VSR20A-E01 piston stage", w(v["body"]), "rebuilt from Zaber's STEP", pid="M2")
    R.swap("X-VSR20A platform", w(v["platform"]), "rebuilt from Zaber's STEP", pid="M2")
    R.add("Zaber X-VSR20A knob, M8 receptacles, terminal block, LED", w(v["hardware"]), C["black"], "M2", "drive",
          why="from Zaber's STEP")
    base = c["vsr_base"]
    pr = Z.ports("X-VSR20A-E01")

    def W(p_):
        return V(-p_[0], -p_[1], p_[2] + base)

    def Wd(a):
        return V(-a[0], -a[1], a[2])
    # X-USBDC on "M8 male (prev)": its M8 female plug (the X-DC02's), cable down to the bench and on to the PC
    prev, nxt, tb = pr["M8 male (prev)"], pr["M8 female (next)"], pr["power terminal block"]
    pl, ex, a = Z.m8_plug(W(prev["root"]), Wd(prev["axis"]), female=True, seat=1.0)
    zb = c["zb"]
    # over the bracket plate and the back base rail (y <= 193.3), then down to the bench behind it and away from the
    # frame, beside the 48 V cable (15.6 apart: the two once ran parallel 1.7 apart and crossed, 1255 mm3)
    # #363's merge: the USB cable runs +x toward the PC and the 48 V cable -x toward the PS14S (now on the bench's
    # front-left corner), 15 mm apart in y; toward +y (60, 150) both ran into #351's AO 3000 (x -140 to 20, y 255 on)
    y_dn, y_dn_p = 222.0, 237.0
    away, away_p = V(45.0, 0.0, 0.0), V(-45.0, 0.0, 0.0)
    usb, r_u, _ = Z.cable([ex, V(ex.x, y_dn, ex.z), V(ex.x, y_dn, zb + 2.25), V(ex.x, y_dn, zb + 2.25) + away],
                          Z.M8_PLUG["cable_d"], R_FIXED)
    # the chain cordset from the box arrives on "M8 female (next)" through a field-wireable M8 male plug
    fp, ex2, a2 = Z.m8_field_male(W(nxt["root"]), Wd(nxt["axis"]), seat=1.0)
    c["vsr_next_exit"] = (ex2, a2)
    # the 48 V supply's 2-pin plug in the terminal block, drawn as a Phoenix MSTB 2,5/ 2-ST-5,08 (Z.MSTB_PLUG: 18.3
    # along the wires, 10.16 across, 15 high, M3 screws on top); cable to the bench
    t0 = W(tb["mouth"])
    pl_, pw_w, ph_ = Z.MSTB_PLUG
    tbp = cq.Solid.makeBox(pw_w, pl_, ph_, V(t0.x - pw_w / 2, t0.y, t0.z - ph_ / 2))
    pw_, r_p, _ = Z.cable([V(t0.x, t0.y + pl_, t0.z), V(t0.x, y_dn_p, t0.z), V(t0.x, y_dn_p, zb + 2.5),
                           V(t0.x, y_dn_p, zb + 2.5) + away_p], 5.0, 25.0)
    c["vsr_cables"] = dict(usb_rmin=round(r_u, 1), power_rmin=round(r_p, 1))
    R.swap("X-VSR20A M8 cable", _comp([pl, usb]), "the old cable left the knob; now the X-USBDC's plug on the "
           f"'prev' receptacle, its cable to the PC (least bend {r_u:.1f} mm)",
           name="X-VSR20A M8 cable: X-USBDC to the PC", pid="M2")
    R.add("X-VSR20A power plug and 48 V cable (PS14S-48V37)", _comp([tbp, pw_]), C["cable"], "M2", "drive",
          why="power into the chain's first device")
    R.add("X-VSR20A chain plug: field-wireable M8 male (Murrelektronik 7000-08611) on the recoater cordset", fp,
          C["black"], "M1e", "drive", why="the cordset from the box ends here")
    _outside_cordset(R, c)


def _outside_cordset(R, c):
    """The recoater cordset outside the box: from the back-wall gland down and round to the X-VSR20A's 'next'
    receptacle (box); in the cube the feedthrough's outside lead is not drawn."""
    if not c["has_box"] or "vsr_next_exit" not in c:
        return
    M = c["M"]
    gx, gz = M8_GLAND_XZ
    yo = c["y1"] + c["t"] + 22.0                    # past the gland's dome nut
    ex, a = c["vsr_next_exit"]
    y_far = yo + 30.0
    xg = gx - 2.4
    pts = [V(xg, yo, gz), V(xg, y_far, gz), V(xg, y_far, ex.z), V(ex.x, y_far, ex.z), ex]
    cab, rmin, length = Z.cable(pts, Z.M8_ANGLED["cable_d"], R_FIXED)
    c["m8_out"] = dict(rmin=rmin, length=length)
    R.add("Recoater M8 cordset outside the box, to the X-VSR20A", cab, M.C["cable"], "M1e", "drive",
          why=f"least bend {rmin:.1f} mm, {length:.0f} mm")


# --------------------------------------------------------------------------------------------------
# recoater
# --------------------------------------------------------------------------------------------------
def _recoater(R, c):
    import mp_parts as MPT
    import mp_sheet as SH
    M, P, L = c["M"], c["P"], c["L"]
    C = M.C
    T3 = M.T3
    rc = M.rc_of(c["state"])
    yr, z0 = rc["y"], L["deck_top"]
    dy = yr - M.RC150["y"]                       # the fab brackets are drawn for FT-1's X-LSM150B (y 106)
    hx, zbed, bed = c["hx"], c["zbed"], c["bed"]
    kind = "t3" if bed == "t3" else "d40"
    f = SH.fold(kind, fix=True)
    d = f["dims"]
    hl, hw, hh, mk = d["hl"], d["hw"], d["hh"], d["pid"]
    ha = d.get("h_arm", hh)                      # #492: MK-08's walls rise to hh (60); the arm, its screws and the
    #                                              motor stay keyed to h_arm (35, the rim until then)
    hy = T3["c"][1] if kind == "t3" else 0.0
    Th = V(hx, hy, zbed)                         # hopper frame -> world
    c["hopper_report"] = f["report"]
    c["hopper_report_as_drawn"] = SH.fold(kind, fix=False)["report"]
    R.swap("Hopper, ", _comp([f["A"], f["B"]]).translate(Th), "fab's flat patterns folded at r = t (K 0.44): wall A with "
           "both end walls and the V's trapezoids, wall B with rivet flanges; holes for the rivets, arm and clamp screws",
           pid=mk, name=f"Hopper, {hl:g} x {hw:g}: bent 0.79 mm 304, walls A and B ({mk}a/b)")
    n_riv = len(f["rivets"].Solids())            # 4; MK-08 6 since #492 (a third pair under its 60 mm rim)
    R.add(f"Hopper rivets, {n_riv} x 3/32 in. blind ({mk})", f["rivets"].translate(Th), C["ss_dark"], mk, "recoater",
          "recoater", why=f"fab: {n_riv} x 3/32 in. 304 blind rivets join B's flanges to A's end walls")
    # cord clamp and its 2 x M2 button heads from inside the hopper
    if kind == "t3":
        clamp = _piece("mk28", "MK-28c").solid
        zcs, ycs = d["vz"] + 6.0, (-20.0, 20.0)
    else:
        clamp = _piece("mk08_clamp", "MK-08c").solid.rotate(V(0, 0, 0), V(0, 0, 1), 180).translate(V(-hl / 2, 0, 0))
        zcs, ycs = 6.0 + 3.0, (-12.0, 12.0)         # fab: MK-08a's holes and MK-08c's taps (#349: +-15 -> +-12)
    R.swap("Cord clamp", clamp.translate(Th), "fab's clamp", pid=mk)
    Lc = SCREWS["clamp"][2]
    scr = [MPT.screw("button", "M2", (hx - hl / 2 + SH.T, hy + yy, zbed + zcs), (-1, 0, 0), Lc) for yy in ycs]
    R.add(f"Cord-clamp screws, 2 x M2 x {Lc:g} button head ({mk})", _comp(scr), C["ss_dark"], mk, "recoater", "recoater",
          why="fab: through wall A from inside the hopper (#349: M2 x 3; fab's x 4 and x 5 bottomed out)")
    # arm (shortened by the end wall's 0.79: fab's arm starts at the end wall's inside face) and its screws
    if kind == "t3":
        arm = _piece("mk28", "MK-28d").solid
    else:
        arm = _piece("mk08_arm", "MK-08d" if not c["cube"] else "MK-08f", "box" if not c["cube"] else "cube").solid
    y_end = hy + f["y_end_out"]                  # A's +y end wall, outside face
    arm = arm.translate(V(hx, 0, zbed + ha - 8.0))
    ab = arm.BoundingBox()
    c["arm_overlap"] = round(y_end - ab.ymin, 2)            # 0 since #349 shortened fab's arms by the end wall's t
    if c["arm_overlap"] > 0.01:
        arm = arm.cut(cq.Solid.makeBox(40, y_end - ab.ymin + 1.0, 20, V(hx - 20, ab.ymin - 1.0, ab.zmin - 5)))
    br = (_piece("mk28", "MK-28e") if kind == "t3" else _piece("mk08_bracket", "MK-08e")).solid
    br = br.translate(V(hx, dy, zbed))
    R.swap("Carriage bracket and arm", _comp([br, arm]), f"fab's bracket ({mk}e) and arm ({mk}d), the arm from the "
           "hopper's end wall's outside face (fab's first arms started at its inside face: 0.79 into the wall)", pid=mk)
    La, Lb = SCREWS["arm_hopper"][2], SCREWS["arm_bracket"][2]
    arm_scr = [MPT.screw("button", "M3", (hx + x_, y_end - SH.T, zbed + z_), (0, 1, 0), La) for x_, z_ in f["screws_A"]]
    y1a = yr - 14.0
    arm_scr.append(MPT.screw("shcs", "M3", (hx, y1a - 4.0, zbed + ha - 3.4), (0, 0, -1), Lb))   # fab's c'bore 3.4
    R.add(f"Arm screws: 2 x M3 x {La:g} button (hopper), M3 x {Lb:g} (bracket) ({mk})", _comp(arm_scr), C["ss_dark"], mk,
          "recoater", "recoater", why="fab hole tables; lengths to end inside the taps' threads (mp_checks)")
    # the bracket's 4 x M3 into the carriage: the fab's c'bores against the carriage's taps in Zaber's STEP
    import ft_vendor as VEN
    pat = VEN.LSM150["car_m3"]
    rows = (5.0, 15.0) if kind == "t3" else (-5.0, 15.0)
    car = [(x, yr + y) for (x, y) in pat if abs(x) == 15.0 and y in rows]
    car_top = z0 + P["rc_h"]
    Lk = SCREWS["bracket"][2]
    bsc = [MPT.screw("shcs", "M3", (hx + x, y, car_top + 6.0 - 0.4 - 3.0), (0, 0, -1), Lk) for x, y in car]
    R.add(f"Bracket screws to the carriage, 4 x M3 x {Lk:g} ({mk})", _comp(bsc), C["ss_dark"], mk, "recoater", "recoater",
          why="fab: c'bored, heads 0.4 under the foot's top; x 6 at most: the carriage's top plate is 3.7 thick on a "
              "solid block (x 10 would bottom on it 3.7 short)")
    c["bracket_holes"] = [(hx + x, y) for x, y in car]
    # stage shield
    sh = _piece("mk12", "MK-12" if not c["cube"] else "MK-12b", "box" if not c["cube"] else "cube").solid
    R.swap("Stage shield (MK-12)", sh.translate(V(0, 0, z0)), "fab's shield")
    # vibration motor on a 4 mm saddle (the weight's R9 would hit the arm's top: the flats give only 7.7 under the
    # axis), held by two 304 cable ties; the weight end toward the hopper
    arm_top = zbed + ha
    sad_h = 4.0
    q = MPT.QFF
    zc = arm_top + sad_h + q["flat"] / 2
    yc0 = y_end + 9.0                            # the can's front face: the weight 1.3 clear of the end wall
    mot = MPT.qff_motor()
    place = lambda s_: MPT._place(s_, (hx, yc0, zc), (0, 1, 0))  # noqa: E731
    saddle = cq.Solid.makeBox(16.0, q["can_L"], sad_h, V(hx - 8.0, yc0, arm_top))
    ties = []
    for yy in (yc0 + 5.0, yc0 + q["can_L"] - 9.6):
        outer = cq.Solid.makeBox(2 * (q["can_d"] / 2 + 0.3), 4.6, (zc + q["flat"] / 2 + 0.3) - (arm_top - 8.0 - 0.3),
                                 V(hx - q["can_d"] / 2 - 0.3, yy, arm_top - 8.0 - 0.3))
        inner = cq.Solid.makeBox(q["can_d"], 4.8, (zc + q["flat"] / 2) - (arm_top - 8.0),
                                 V(hx - q["can_d"] / 2, yy - 0.1, arm_top - 8.0))
        tie = outer.cut(inner).fuse(cq.Solid.makeBox(4.0, 4.6, 4.0, V(hx + q["can_d"] / 2 + 0.3, yy, arm_top - 6.0)))
        ties.append(tie)
    R.swap("Vibration motor", place(mot["body"]).fuse(place(mot["weight"])), "QFF-130DHVZ-12290 from its outline "
           "drawing (was a Ø10 x 22 cylinder): Ø20.4 can with 15.4 flats, 25 long, R9 x 7.2 half-disc weight",
           name="Vibration motor, QFF-130DHVZ-12290 (12 V, 11000 rpm)", pid="M3")
    R.add("Vibration motor saddle, 4 mm, and 2 x 304 cable ties (M3)", _comp([saddle] + ties), C["ss_dark"], "M3",
          "recoater", "recoater", why="the weight's R9 clears the arm by 2.7 on the saddle (it would cut 1.3 into it)")
    R.add("Vibration motor weight, swept disc Ø18 x 7.2 (clearance)", place(mot["swept"]), C["ss"], "M3", "recoater",
          "recoater", opacity=0.25, why="what the spinning weight needs")
    c["motor"] = dict(term=V(hx, yc0 + q["can_L"] + q["tail"], zc), zc=zc, arm_top=arm_top, y_end=y_end, yc0=yc0)
    _motor_cable(R, c, yr, z0)


def motor_loop(hx, c, yr, z0):
    """The vibration motor's cable for a hopper position hx: from the motor's tabs along the arm, down the upright's
    back, a rolling loop (U on the +x side, R = 10 x OD) lying on the stage shield, the fixed end up and back to the
    M8 gland (box: 2-hole insert) or the cube's feedthrough. Returns (path waypoints, dict of the loop's numbers)."""
    M, P, L = c["M"], c["P"], c["L"]
    rc = M.rc_of(c["state"])
    x_lo, x_hi = rc["x0"] - rc["travel"] / 2, rc["x0"] + rc["travel"] / 2
    D_ = MOTOR_CABLE_D
    Rl = MOTOR_CABLE_R["moving"] * D_
    Rs = MOTOR_CABLE_R["fixed"] * D_
    yl = max(yr - 9.0, c["motor"]["term"].y + 2 * Rs + 1.0)      # the loop's plane: behind the upright, over the
    #                                            shield, and far enough behind the motor's tabs for a fixed bend
    z_shield = z0 + 29.9 + 0.0                   # MK-12's top (fab: 29.9 over the deck)
    z_low = z_shield + D_ / 2 + 0.2
    z_up = z_low + 2 * Rl
    x_f = x_lo - 10.0                            # the fixed clamp, left of the bracket's leftmost position
    gap = Rs + 5.0                               # the U's tangent x at least this far right of the bracket's corner
    lc = (x_hi + gap) * 2 - x_f - x_hi           # legs' sum less the U: the U's tangent at x_hi + gap when hx = x_hi
    x_u = (x_f + hx + lc) / 2                    # a rolling loop's U moves at half the carriage's speed
    m = c["motor"]
    t0 = m["term"]
    if c["has_box"]:
        gx, gz = M8_GLAND_XZ
        tgt = [V(x_f, yl, gz), V(x_f, 160.0, gz), V(gx + 2.4, 160.0, gz), V(gx + 2.4, c["y1"] + c["t"] + 22.0, gz)]
    else:
        yc = P["deck_c"][1]
        fx, fy, fz = -88.0, yc + P["cube_in"] / 2 - 4, L["cube_c"] - 60
        fx, fz = fx + CUBE_FT_OFFSETS["motor"][0], fz + CUBE_FT_OFFSETS["motor"][1]
        import mp_leads as ML                    # #363 integration: the end runs on into feedthrough 1's plug
        px, py, pz_ = ML.cube_plugs(c)[0]
        qx, qz = px + CUBE_PLUG_AT["motor"][0], pz_ + CUBE_PLUG_AT["motor"][1]
        tgt = [V(x_f, yl, fz), V(x_f, fy - 60.0, fz), V(fx, fy - 15.0, fz), V(fx, fy, fz), V(qx, py - 10.0, qz),
               V(qx, py, qz)]
    if t0.z - z_up < 2 * Rs:                     # too little drop for two fixed bends: the upper leg at the tabs' z
        z_up = t0.z
        Rl = (z_up - z_low) / 2
        pts = [t0, V(hx, yl, z_up), V(x_u + Rl, yl, z_up), V(x_u + Rl, yl, z_low), V(x_f, yl, z_low)] + tgt
        iu = 1
    else:                                        # from the tabs back over the upright, down its back to the upper leg
        pts = [t0, V(hx, yl, t0.z), V(hx, yl, z_up), V(x_u + Rl, yl, z_up), V(x_u + Rl, yl, z_low),
               V(x_f, yl, z_low)] + tgt
        iu = 2
    radii = [Rs] * (len(pts) - 2)
    radii[iu] = radii[iu + 1] = Rl               # the U
    info = dict(R_loop=Rl, need=MOTOR_CABLE_R["moving"] * D_, need_fixed=Rs, x_u=x_u, x_f=x_f, z_low=z_low, z_up=z_up,
                yl=yl, lc=lc, radii=radii)
    return pts, info


def _motor_cable(R, c, yr, z0):
    M = c["M"]
    pts, info = motor_loop(c["hx"], c, yr, z0)
    cab, rmin, length = Z.cable(pts, MOTOR_CABLE_D, info["radii"])
    _, used = Z.bent_path(pts, info["radii"])
    iu = info["radii"].index(info["R_loop"])
    info.update(rmin=rmin, length=length, r_loop_used=min(used[iu], used[iu + 1]))
    c["motor_cable"] = info
    # group "recoater": ft_checks.recoater_sweep rebuilds it at each hopper position (its loop rolls; the rigid fcl
    # sweep leaves it out)
    R.add("Vibration motor cable, Kabeltronik PURtronic Highflex 2 x 0.14 mm2, rolling loop (M3)", cab, M.C["cable"], "M3",
          "recoater", "recoater", why=f"loop R {info['R_loop']:.0f} (10 x OD), least bend {rmin:.1f}, {length:.0f} mm")


# --------------------------------------------------------------------------------------------------
# piston and bed
# --------------------------------------------------------------------------------------------------
def _solids_of(shape):
    try:
        return list(shape.Solids())
    except Exception:  # noqa: BLE001
        return [shape]


def _heaters(R, c, start, pid_note, block_c, lead_out, plate=None, routed=False):
    """Swap a heater part (cylinders) for KT-CP0013 cartridges with their leads. Block heaters: the open end is the one
    away from the block's center, leads straight out `lead_out` mm. Plate heaters (vertical, from below): leads down
    into the plate's lead groove and along it to the rod (plate = (socket x, y, groove z, rod_bot + plug_l))."""
    import mp_parts as MPT
    p = R.find(start)
    if p is None:
        return None
    sheaths, leads, exits = [], [], []
    for sol in _solids_of(p.shape):
        b = sol.BoundingBox()
        ext = [(b.xlen, 0), (b.ylen, 1), (b.zlen, 2)]
        L_, k = max(ext)
        cen = [(b.xmin + b.xmax) / 2, (b.ymin + b.ymax) / 2, (b.zmin + b.zmax) / 2]
        lo, hi = list(cen), list(cen)
        lo[k] = (b.xmin, b.ymin, b.zmin)[k]
        hi[k] = (b.xmax, b.ymax, b.zmax)[k]
        if plate is None:                        # the open end away from the block's center
            d_lo = abs(lo[k] - block_c[k])
            d_hi = abs(hi[k] - block_c[k])
            closed, open_ = (lo, hi) if d_hi > d_lo else (hi, lo)
        else:                                    # plate heaters: the open end down
            closed, open_ = hi, lo
        ax = [0.0, 0.0, 0.0]
        ax[k] = 1.0 if open_[k] > closed[k] else -1.0
        s_, l_, end = MPT.heater(tuple(closed), tuple(ax), L=L_, lead=lead_out if plate is None else 0.6)
        sheaths.append(s_)
        if plate is None and routed:                 # mp_leads draws these leads whole, to their splices
            exits.append((tuple(open_), tuple(ax)))
        elif plate is None:
            leads.append(l_)
        else:
            exits.append(tuple(open_))
    R.swap(start, _comp(sheaths), f"{pid_note}: Ø6 x 20 sheaths", name=p.name)
    if routed:
        return exits
    if plate is not None:                            # #363 integration: two leads a cartridge, at their sizes
        tcp = R.find("Plate thermocouple")
        tco = None
        if tcp is not None:
            tb = tcp.shape.BoundingBox()
            tco = ((tb.xmin + tb.xmax) / 2, (tb.ymin + tb.ymax) / 2, tb.zmin)
        sol, tc_sol, rep = _plate_leads(c, exits, plate, tco)
        c.setdefault("plate_leads", {})[c["bed"]] = rep
        R.add(f"{p.name.split(',')[0]}: leads (KT-CP0013: 2 each, Ø3.08 sleeve over the first 41 mm, Ø1.86 braid), "
              f"along the grooves and down the rod to the potted plug", _comp(sol), "#d9c9a3", "H1", p.sub, p.group,
              why="the cartridges' own leads at child 8's photo-fit sizes, side by side in the plate's lead grooves")
        if tc_sol is not None:
            R.add("Plate thermocouple's lead, TT-K-24 duplex, down the rod to the potted plug (MON6)", tc_sol,
                  c["M"].C["mon"], "MON6", "monitoring", "piston", why="the plate TC's lead, as the block TC's")
        return exits
    R.add(f"{p.name.split(',')[0]}: leads (2 x Ø1.3 PTFE each, 215 mm)", _comp(leads), "#d9c9a3", "H1", p.sub, p.group,
          why="the cartridges' own leads; block heaters' run on in the lead bundle")
    return exits


# the plate heaters' leads (#363 integration, child 8's hand-off 3): each KT-CP0013's two leads leave its open end side
# by side, LAT off the groove's center line (sleeves 3.5 apart in the 7.0 groove, 0.21 from each wall), turn toward the
# rod at CREASE (the sleeve's own radius and a little: a sharp bend, against 6 x D), run along the groove, in through
# the rod's wall and turn down its bore (DOWN_R) to the potted plug's top. In the bore the leads lie round a ring in the
# order they arrive (so the runs along the grooves don't cross), GAP between neighbors. The plate TC's lead (TT-K-24,
# flat 2.36 x 1.42) goes the same way from its probe's end (the probe's transition is not drawn: not chosen, H3).
PLATE_LEAD = dict(lat=1.75, crease=1.6, down_r=3.0, gap=0.1, tc_lead=(2.36, 1.42))


def _plate_leads(c, opens, plate, tc=None):
    """The leads of the plate cartridges whose open ends are `opens` (x, y, z: the end's center, leads leaving down),
    and of the plate TC whose probe ends at `tc`, to the rod's plug. plate = (rod axis x, y, groove z, plug top z).
    Returns (heater lead solids, the TC lead's solid or None, report)."""
    import mp_leads as ML
    import numpy as np
    P = c["P"]
    sx, sy, _, z_rod = plate
    ri = P["rod_od"] / 2 - P["rod_wall"]
    K = ML.KT
    q = PLATE_LEAD
    leads = []                                   # (name, start, arrival angle, radius in the bore, kind, reach)
    for k, o in enumerate(opens):
        H = np.array(o, float)
        d = np.array([sx - H[0], sy - H[1], 0.0])
        L = float(np.linalg.norm(d))
        u = d / L if L > 1.0 else np.array([1.0, 0.0, 0.0])        # toward the rod's axis (Ø25: on it)
        v = np.array([-u[1], u[0], 0.0])
        for j in (1.0, -1.0):
            S = H + j * q["lat"] * v
            # the sleeve reaches the bore if the lead's run to it is shorter than the sleeve
            r_in = K["sleeve_d"] / 2 if L - 1.2 < K["sleeve_l"] else K["braid_d"] / 2
            leads.append((f"heater {k} lead {int(j > 0)}", S, math.atan2(S[1] - sy, S[0] - sx), r_in, "heater", L,
                          u, j * q["lat"] * v))
    if tc is not None:
        H = np.array(tc, float)
        L = float(np.hypot(sx - H[0], sy - H[1]))
        leads.append(("TC", H, math.atan2(H[1] - sy, H[0] - sx), q["tc_lead"][0] / 2, "tc", L, None, None))
    # the places in the bore: a ring, each lead at its arrival angle, pushed apart until neighbors clear by GAP (so the
    # runs along the grooves don't cross); over the bore already (Ø25), straight down beside each other
    spots = {}
    ring = [i for i, it in enumerate(leads) if it[5] > ri - 0.79]
    trim = False
    if ring:
        ring.sort(key=lambda i: leads[i][2])

        def needs(rr):
            rho_ = ri - max(rr[i] for i in ring) - q["gap"]
            return rho_, [2 * math.asin(min(1.0, (rr[a] + rr[b] + q["gap"]) / (2 * rho_)))
                          for a, b in zip(ring, ring[1:] + ring[:1])]
        rr = {i: leads[i][3] for i in ring}
        rho, need = needs(rr)
        if len(ring) > 1 and sum(need) > 2 * math.pi:      # T3: 8 sleeves don't go round the Ø10.9 bore, so the
            trim = True                                   # sleeves are cut back where the leads reach the rod
            rr = {i: (K["braid_d"] / 2 if leads[i][4] == "heater" else leads[i][3]) for i in ring}
            rho, need = needs(rr)
        rep_w = (f"the {len(ring)} leads don't fit round the bore at r {rho:.2f}"
                 if len(ring) > 1 and sum(need) > 2 * math.pi else None)
        ang = [leads[i][2] for i in ring]
        ang = [ang[0] + (a_ - ang[0]) % (2 * math.pi) for a_ in ang]     # unwrapped, in order
        for _ in range(20000 if len(ring) > 1 else 0):                   # push neighbors apart, in order
            worst = 0.0
            for k in range(len(ring)):
                k2 = (k + 1) % len(ring)
                gap = ang[k2] - ang[k] + (2 * math.pi if k2 == 0 else 0.0)
                if gap < need[k] + 1e-4:
                    dlt = (need[k] + 2e-4 - gap) / 2
                    ang[k] -= dlt
                    ang[k2] += dlt
                    worst = max(worst, need[k] - gap)
            if worst <= 0.0:
                break
        for i, a_ in zip(ring, ang):
            spots[i] = np.array([sx + rho * math.cos(a_), sy + rho * math.sin(a_), 0.0])
    else:
        rep_w = None
    for i, it in enumerate(leads):
        if i not in spots:                       # over the bore: the heater's leads as they leave it, the TC inward
            S = it[1]
            g = np.array([S[0], S[1], 0.0])
            if it[4] == "tc" and it[5] + it[3] > ri - q["gap"]:
                g[:2] = np.array([sx, sy]) + (S[:2] - np.array([sx, sy])) * (ri - it[3] - q["gap"]) / it[5]
            spots[i] = g
    sol, tc_sol, rep = [], None, dict(leads=[], warnings=[])
    if rep_w:
        rep["warnings"].append(rep_w)
    for i, (name, S, _, r_in, kind, L, u, lat) in enumerate(leads):
        g = spots[i]
        s_w = None
        if i in ring and trim and kind == "heater":   # T3: side by side along the groove to the rod, the sleeve
            zh = S[2] - q["crease"]                   # cut there, then in to its place in the bore
            r_w = P["rod_od"] / 2 + K["sleeve_d"] / 2 + 0.5
            W = np.array([sx, sy, zh]) - u * r_w + lat
            pts = [tuple(S), (S[0], S[1], zh), tuple(W), (g[0], g[1], zh), (g[0], g[1], z_rod)]
            Pth = ML._bent(pts, [q["crease"], 2.0, q["down_r"]], 0.5)
            s_w = float(ML._arc(Pth)[int(np.argmin(np.linalg.norm(Pth - W, axis=1)))]) - 1.0
        elif i in ring:                           # out of the end, along the groove, in through the rod's wall, down
            zh = S[2] - q["crease"]
            pts = [tuple(S), (S[0], S[1], zh), (g[0], g[1], zh), (g[0], g[1], z_rod)]
            Pth = ML._bent(pts, [q["crease"], q["down_r"]], 0.5)
        elif np.hypot(g[0] - S[0], g[1] - S[1]) > 0.05:     # over the rod's bore already (Ø25): down, eased in
            pts = [tuple(S), (S[0], S[1], S[2] - 2.0), (g[0], g[1], S[2] - 14.0), (g[0], g[1], z_rod)]
            Pth = ML._bent(pts, [20.0, 20.0], 0.5)
        else:                                     # straight down
            Pth = ML._resample(np.array([S, (g[0], g[1], z_rod)]), 0.5)
        length = float(ML._arc(Pth)[-1])
        if kind == "heater":
            s_sl = K["sleeve_l"] if s_w is None else min(K["sleeve_l"], s_w)   # T3: cut back at the rod
            sol += [ML._sweep(ML._cut(Pth, 0.0, s_sl), K["sleeve_d"]),
                    ML._sweep(ML._cut(Pth, s_sl, length), K["braid_d"])]
            spare = K["lead"] - K["pin"] - length
            if spare < 0:
                rep["warnings"].append(f"{name}: needs {length:.0f} mm of its {K['lead'] - K['pin']:.1f}")
        else:
            tc_sol = ML._sweep(Pth, ("slot",) + q["tc_lead"])
            spare = None
        rep["leads"].append(dict(lead=name, mm=round(length, 1), spare_mm=None if spare is None else round(spare, 1),
                                 in_bore=[round(float(g[0]), 2), round(float(g[1]), 2)], r_in_bore=round(r_in, 2),
                                 r_min=round(ML._min_radius(ML._resample(Pth, 0.5)), 2)))
    rep["crease"] = q["crease"]
    rep["sleeves_cut_at_rod"] = trim
    return [s for s in sol if s is not None], tc_sol, rep


def _standoffs(R, c, start, fn, pid):
    """Macor standoffs at the model's positions, at fab's size (5/16 in. rod: Ø7.94, the model drew Ø6.35)"""
    p = R.find(start)
    if p is None:
        return
    so = _piece(fn, pid).solid
    out = []
    for sol in _solids_of(p.shape):
        b = sol.BoundingBox()
        out.append(so.translate(V((b.xmin + b.xmax) / 2, (b.ymin + b.ymax) / 2, b.zmin)))
    R.swap(start, _comp(out), f"fab's standoff ({pid}): Ø{so.BoundingBox().xlen:.2f} x {so.BoundingBox().zlen:.1f}")


def _leads(R, c, exits):
    """#363 child 8: the block's heater leads, splices, extensions, its thermocouple and the loop clamp, as wires
    (mp_leads), in place of ft_model's Ø6 bundle"""
    import mp_leads as ML
    if not LEADS_ON:
        return
    env = R.find("Well-block heater and TC leads")
    if env is None:
        return
    blk = R.find("Well block")
    b = blk.shape.BoundingBox() if blk is not None else None
    boxes = [(b.xmin, b.xmax, b.ymin, b.ymax, b.zmin, b.zmax)] if b is not None else []
    tcp = R.find("Well-block thermocouple")
    tc_start = None
    if tcp is not None:
        tb = tcp.shape.BoundingBox()
        tc_start = ((tb.xmin, (tb.ymin + tb.ymax) / 2, (tb.zmin + tb.zmax) / 2), (-1.0, 0.0, 0.0), tb.xlen)
    if os.environ.get("FT_LEADS_DUMP"):                    # the inputs, for mp_leads' own quick tests
        import pickle
        keep = dict(cube=c["cube"], bed=c["bed"], state=c["state"], L={k: c["L"][k] for k in ("deck_top", "cube_c") if k in c["L"]},
                    P={k: c["P"][k] for k in ("deck_c", "cube_in", "cube_plate_t") if k in c["P"]})
        with open(os.path.join(os.environ["FT_LEADS_DUMP"], f"{c['state']}_{c['bed']}_{c.get('piston')}.pkl"), "wb") as f:
            pickle.dump((keep, list(exits or []), tc_start, boxes), f)
    out, rep = ML.build(c, list(exits or []), tc_start, boxes)
    to = "the cube's feedthrough 2" if c["cube"] else "the back-wall gland"
    to_tc = "the cube's feedthrough 1" if c["cube"] else to
    if out["ext"]:
        R.add(f"Well-block heaters: leads (KT-CP0013, 215 mm: Ø3.08 sleeve over the first 41 mm, Ø1.86 braid), to "
              f"their splices", _comp(out["leads"]), "#d9c9a3", "H1", "cassette",
              why="the cartridges' own leads, photo-fit sizes, cut where their splices go")
        R.swap("Well-block heater and TC leads", _comp(out["ext"] + out["splices"]),
               f"8 wires on staggered splices, to {to}", name=f"Well-block heater and TC leads: 8 x M16878/4 18 AWG "
               f"extensions on BS18-C splices, laced, to {to}", color=c["M"].C["cable"])
    else:
        R.drop("Well-block heater and TC leads", "no block heaters in this state: the TC's own lead goes to the gland")
    if out["tc"]:
        R.add(f"Well-block heater and TC leads: block TC KMTXL-062U-6, sheath (bent), transition, spring, TT-K-24 lead "
              f"to {to_tc}", _comp(out["tc"]), c["M"].C["mon"], "MON6", "cassette",
              why="the probe beyond its hole: JMTSS drawing")
    R.add("Well-block heater and TC leads: AS21919WCH05 loop clamp on an M4 x 35 standoff from the deck",
          _comp(out["clip"]), c["M"].C["ss"], "H3", "cassette", why="strain relief where the bundle turns to " + to)
    ML.LAST[c["state"] + ("/" + c["bed"] if c["bed"] else "")] = rep


def _bed(R, c):
    import mp_parts as MPT
    import parts as F
    M, P, L = c["M"], c["P"], c["L"]
    C = M.C
    T3 = M.T3
    zbed, zt, hp_z0, bed = c["zbed"], c["zt"], c["hp_z0"], c["bed"]
    floor = L["floor_top"]
    zb0 = zbed - P["well"][2]
    if bed == "t3":
        R.swap("Well block 136", _piece("mk24", "MK-24").solid.translate(V(0, 0, zb0)), "fab's block (MK-24)")
        R.swap("Heater plate 112", _piece("mk25", "MK-25").solid.translate(V(0, 0, hp_z0)), "fab's plate (MK-25)")
        R.swap("Substrate 112", _piece("mk26", "MK-26").solid.translate(V(0, 0, zt - T3["sub_t"])), "fab's substrate")
        R.swap("Overflow cup, T3", _piece("mk30", "MK-30").solid.translate(V(0, 0, floor)), "fab's cup (MK-30)")
        _standoffs(R, c, "Macor standoffs under the T3 well block", "mk24", "MK-24s")
        cx, cy = T3["c"]
        ex = _heaters(R, c, "Well-block heaters, 4 x", "KT-CP0013", (cx, cy, zb0 + 20), 25.0, routed=LEADS_ON)
        _leads(R, c, ex)
        gz = hp_z0 + P["lead_groove"][1] / 2
        _heaters(R, c, "Plate heaters, 4 x", "KT-CP0013", None, 0, plate=(0.0, 0.0, gz, c["rod_bot"] + P["plug_l"]))
    else:
        R.swap("Well block, Ø40.00", _piece("mk03", "MK-03").solid.translate(V(0, 0, zb0)), "fab's block (MK-03)")
        R.swap("Overflow cup (MK-16)", _piece("mk16", "MK-16").solid.translate(V(0, 0, floor)), "fab's cup (MK-16)")
        _standoffs(R, c, "Macor standoffs under the well block", "mk03", "MK-03s")
        ex = _heaters(R, c, "Well-block heaters, 4 x", "KT-CP0013", (0, 0, zb0 + 20), 25.0, routed=LEADS_ON)
        _leads(R, c, ex)
        gz = hp_z0 + P["lead_groove"][1] / 2
        if bed == "d25":
            R.swap("Ø25 sleeve", _piece("mk29", "MK-29a").solid.translate(V(0, 0, zbed - 44.0)), "fab's sleeve (MK-29a)")
            R.swap("Substrate disc Ø24.8", _piece("mk29", "MK-29b").solid.translate(V(0, 0, zt - P["sub_t"])),
                   "fab's disc (MK-29b)")
            R.swap("Heater plate Ø24.8", _piece("mk29", "MK-29c").solid.translate(V(0, 0, hp_z0)), "fab's plate (MK-29c)")
            _heaters(R, c, "Plate heater, 1 x", "KT-CP0013", None, 0, plate=(0.0, 0.0, gz, c["rod_bot"] + P["plug_l"]))
        else:
            R.swap("Substrate disc Ø39.8", _piece("mk05", "MK-05").solid.translate(V(0, 0, zt - P["sub_t"])),
                   "fab's disc (MK-05)")
            R.swap("Heater plate Ø39.8", _piece("mk04", "MK-04").solid.translate(V(0, 0, hp_z0)), "fab's plate (MK-04)")
            _heaters(R, c, "Plate heaters, 2 x", "KT-CP0013", None, 0, plate=(0.0, 0.0, gz, c["rod_bot"] + P["plug_l"]))
    # the rod (fab: z 0 at its bottom end) and the gland with its seals
    which = "cube" if c["cube"] else "box"
    rod = _piece("mk06", {"d40": "MK-06" + ("a" if which == "box" else "b"), "t3": "MK-06c", "d25": "MK-06d"}[bed],
                 which, bed).solid
    if bed == "t3":
        # #364: fab draws the T3's rod with its dimple at 0 deg; MK-25's set screw comes in from the front (-y, 270 deg),
        # so turned 270 deg its notches sit under the plate's five lead grooves (unturned they were 270 deg off)
        rod = rod.rotate(V(0, 0, 0), V(0, 0, 1), 270.0)
    rp = R.find("Piston rod")
    if rp is not None:
        rb = rp.shape.BoundingBox()
        c["rod_len"] = dict(model=round(rb.zlen, 2), fab=round(rod.BoundingBox().zlen, 2))
        R.swap("Piston rod", rod.translate(V(0, 0, rb.zmin)), f"fab's rod: {rod.BoundingBox().zlen:.1f} long (the model's "
               f"{rb.zlen:.1f})")
    g0 = L["under"] - P["gland_t"]
    R.swap("Rod gland plate", _piece("mk07", "MK-07").solid.translate(V(0, 0, g0)), "fab's gland: Parker rod grooves, "
           "face groove, c'bores")
    gdia, gw = F.gland_dims()
    t_ = P["gland_t"]
    land = (t_ - 2 * gw) / 3
    rr = P["rod_od"] / 2
    seals = []
    for k in range(2):
        zc_ = g0 + land + k * (gw + land) + gw / 2
        tube_r = (gdia / 2 - rr) / 2 * 0.98
        seals.append(cq.Solid.makeTorus(rr + tube_r + 0.01, tube_r, V(0, 0, zc_), V(0, 0, 1)))
    oid, w = F.AS568["-031"]
    gi = F.mm(oid) * F.FACE_ID_FACTOR / 2
    go = gi + F.mm(sum(F.GLANDS["face_070"]["G"]) / 2)
    gd = F.mm(sum(F.GLANDS["face_070"]["L"]) / 2)
    face = cq.Solid.makeCylinder(go - 0.15, gd - 0.05, V(0, 0, L["under"] - gd + 0.05), V(0, 0, 1)).cut(
        cq.Solid.makeCylinder(gi + 0.15, gd, V(0, 0, L["under"] - gd), V(0, 0, 1)))
    seals.append(face)
    R.add("Gland O-rings: 2 x AS568-112 rod seals, AS568-031 face seal (squeezed) (MK-07)", _comp(seals), SEAL_COLOR,
          "MK-07", "drive", why="Parker ORD 5700 glands (fab)")
    if c["state"] == "FT-0":
        R.swap("FT-0 lead terminal bracket", _piece("mk17_bracket", "MK-17b").solid.translate(V(0, 0, L["gland_bot"])),
               "fab's bent-sheet bracket (MK-17b)")
        pc_ = R.find("FT-0 rod collar")
        if pc_ is not None:
            b_ = pc_.shape.BoundingBox()
            R.swap("FT-0 rod collar", MPT.clamp_collar((0.0, 0.0, b_.zmin)), "Ruland CL-8-A (1/2 in. bore, Ø28.6 x 10.3, "
                   "#8-32 screw) for the model's Ø30 x 10 split collar; fab named MCL-8-A, Ruland's 8 mm collar")
    c["gland_z0"] = g0
