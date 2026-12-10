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
LOG: list[dict] = []

# the recoater cordset leaves the X-LSM150B's "prev" receptacle through a right-angle plug pointing up (a straight
# plug ends 0.4 mm past the back wall); its fixed bends need 5 x 4.5 = 22.5 mm, so it is led up and into a gland in
# the back wall at this x, z (world; ft_model draws the gland here)
M8_GLAND_XZ = (-127.8, 40.0)
R_FIXED = 25.0                     # the M8 cordset's bends (>= 5 x 4.5 mm)
MOTOR_CABLE_D = 3.0                # the vibration motor's 2-core cable (2 x 0.25 mm2 high-flex PUR, est.)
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
        pts = [start, V(x_, y_, start.z + 8.0), V(x_, y_ - 9.3, start.z + 28.0), V(gx, y_ - 9.3, gz),
               V(gx, yw + c["t"] + 22.0, gz)]
        if abs(gx - x_) > 0.05:
            raise ValueError(f"M8 gland x {gx} is not over the plug's exit x {x_:.2f}")
    else:
        yc = P["deck_c"][1]
        fx, fy, fz = -88.0, yc + P["cube_in"] / 2 - 4, L["cube_c"] - 60
        pts = [start, V(start.x, start.y, start.z + 6.0), V(start.x, start.y, fz), V(start.x, fy - 35, fz), V(fx, fy - 8, fz),
               V(fx, fy, fz)]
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
    # over the bracket plate and the back base rail (y <= 193.3), then down to the bench behind it
    y_dn = 222.0
    usb, r_u, _ = Z.cable([ex, V(ex.x, y_dn, ex.z), V(ex.x, y_dn, zb + 2.25), V(ex.x + 150.0, y_dn + 60.0, zb + 2.25)],
                          Z.M8_PLUG["cable_d"], R_FIXED)
    # the chain cordset from the box arrives on "M8 female (next)" through a field-wireable M8 male plug
    fp, ex2, a2 = Z.m8_plug(W(nxt["root"]), Wd(nxt["axis"]), female=False, seat=1.0)
    c["vsr_next_exit"] = (ex2, a2)
    # the 48 V supply's 2-pin plug in the terminal block (5.0 mm pitch, est. 10 x 12 x 15), cable to the bench
    t0 = W(tb["mouth"])
    tbp = cq.Solid.makeBox(10.2, 15.0, 12.0, V(t0.x - 5.1, t0.y, t0.z - 6.0))
    pw_, r_p, _ = Z.cable([V(t0.x, t0.y + 15.0, t0.z), V(t0.x, y_dn + 8.0, t0.z), V(t0.x, y_dn + 8.0, zb + 2.5),
                           V(t0.x + 150.0, y_dn + 68.0, zb + 2.5)], 5.0, 25.0)
    R.swap("X-VSR20A M8 cable", _comp([pl, usb]), "the old cable left the knob; now the X-USBDC's plug on the "
           f"'prev' receptacle, its cable to the PC (least bend {r_u:.1f} mm)",
           name="X-VSR20A M8 cable: X-USBDC to the PC", pid="M2")
    R.add("X-VSR20A power plug and 48 V cable (PS14S-48V37)", _comp([tbp, pw_]), C["cable"], "M2", "drive",
          why="power into the chain's first device")
    R.add("X-VSR20A chain plug: field-wireable M8 male on the recoater cordset", fp, C["black"], "M1e", "drive",
          why="the cordset from the box ends here")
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
    pts = [V(gx, yo, gz), V(gx, y_far, gz), V(gx, y_far, ex.z), V(ex.x, y_far, ex.z), ex]
    cab, rmin, length = Z.cable(pts, Z.M8_ANGLED["cable_d"], R_FIXED)
    c["m8_out"] = dict(rmin=rmin, length=length)
    R.add("Recoater M8 cordset outside the box, to the X-VSR20A", cab, M.C["cable"], "M1e", "drive",
          why=f"least bend {rmin:.1f} mm, {length:.0f} mm")


# --------------------------------------------------------------------------------------------------
# recoater
# --------------------------------------------------------------------------------------------------
def _recoater(R, c):
    pass


# --------------------------------------------------------------------------------------------------
# piston and bed
# --------------------------------------------------------------------------------------------------
def _bed(R, c):
    pass
