"""Electronics, controls and wiring of the fast-track machines, reconstructed from the makers' CAD, drawings and
photos (#352, PR 294's fast track).

ft_model.build() calls apply() once, at its end: apply() takes out the envelopes this subsystem replaces (the PC box,
the head's supply box, the safety box with its E-stop and key switch, the emission lamp, the 120 mm fan, the head
cables, the back-wall cable glands, the heater/TC cable and the lead terminal blocks) and puts in the reconstructed
parts from desktop-lpbf/cad/vendor/electronics, plus what the model didn't draw: the control cabinet on its stand
with its DIN rails, supplies, contactors, SSRs, relays, the Pi I/O node and the controllers on its door, and the
harnesses routed as cables with real connectors and bend radii. ENABLED = False gives the model as it was (the
"before" renders).

    python desktop-lpbf/fast-track/cad/ft_electrical.py check            # out/electrical.json, out/electrical.md
    xvfb-run -a python desktop-lpbf/fast-track/cad/ft_electrical.py render   # img/electrical/*.png (before/after)
    python desktop-lpbf/fast-track/cad/ft_electrical.py step              # out/electrical-ft-1.step (the subassembly)

World frame as ft_model (mm): origin at the powder plane's center, +X the recoat direction, +Y to the back, +Z up;
the bench top at P["bench_z"].
"""
from __future__ import annotations

import json
import math
import pathlib
import sys
import time

import cadquery as cq

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "cad"))
sys.path.insert(0, str(HERE))
from vendor.electronics import catalog as CAT  # noqa: E402
from vendor.electronics import computing as COMP  # noqa: E402
from vendor.electronics import connectors as CON  # noqa: E402
from vendor.electronics import din as DIN  # noqa: E402
from vendor.electronics import enclosures as ENC  # noqa: E402
from vendor.electronics import fan as FAN  # noqa: E402
from vendor.electronics import geom as G  # noqa: E402
from vendor.electronics import panel_devices as PD  # noqa: E402
from vendor.electronics import supplies as SUP  # noqa: E402

V = cq.Vector
IN = 25.4
ENABLED = True
OUT = HERE / "out"
IMG = HERE.parent / "img" / "electrical"

# The envelopes in ft_model.build() that apply() replaces: name prefix -> what replaces it.
REPLACES = {
    "PC with the RTC4": "the PC tower with the RTC4 card (C1, L5b)",
    "+-15 V supply for the head": "2 x HDR-150-15 on the cabinet's DIN rail (L6)",
    "Head cables and hoses": "the XY2-100 and +-15 V cables (L7, L6); the water and air hoses stay as drawn",
    "Safety relay box": "the interlock station (S1)",
    "E-stop": "the interlock station's E-stop (S1)",
    "Key switch": "the interlock station's key switch (S1)",
    "Emission lamp": "the stack light on the back right post (S1)",
    "120 mm fan blowing on the enclosure": "the fan, guard and bracket (E7)",
    "IP68 cable glands M16": "M16 glands at the same holes (H3)",
    "Heater and TC cable to the controller": "the heater/TC harness to the cabinet (H2)",
}


def _M():
    import ft_model as M  # noqa: PLC0415  (ft_model imports this module inside build(); no cycle at import time)
    return M


def hexcol(key):
    return G.COLORS.get(key, key if str(key).startswith("#") else "#888888")


# --------------------------------------------------------------------------------------------------
# Where things are (world mm). The cabinet stands on its own T-slot stand at the bench's right end, its door facing +x,
# above the PC; the PC stands under it with its front to the operator (-y) and its rear (the RTC4) to the back. Both
# keep clear of the parts other subsystems put there (the O2 analyzer at x 250-400, y 250-410; the HEPA at x 275-365,
# y -210 to -120; the digitizer at x 440-630, y -210 to -40; the station is ours, at the front edge).
# --------------------------------------------------------------------------------------------------
CABS = CAT.SPEC["cabinet"]
CW, CH, CD = CABS["W"], CABS["H"], CABS["D"]
CAB_X = 437.0            # the cabinet's back face (its mounting feet bolt to the stand's uprights there)
CAB_Y0 = -180.0          # its hinge-side edge; it spans y -180 to 429.6
CAB_Z = 140.0            # its bottom: above the PC (top at z 51.7) with room for the glands and the cables' bends
XD, ND = (0.0, 1.0, 0.0), (1.0, 0.0, 0.0)          # cabinet frame in the world: x (W) -> +y, y (H) -> +z, z (D) -> +x
STAND = dict(post=30.0, y=(-120.0, 369.6), x=(407.0, 437.0))   # uprights under the cabinet's feet
PC_X0, PC_Y0 = 470.0, -30.0      # the PC's left side (seen from its front) and its front face; it stands on the bench
STATION = dict(x_right=615.0, y_front=-352.0)       # the interlock station's right end and front face on the bench


def cab(u, v, w):
    """Cabinet frame (u across the door from the hinge side, v up, w out from the back face) -> world."""
    return (CAB_X + w, CAB_Y0 + u, CAB_Z + v)


def cab_dir(du, dv, dw):
    return (dw, du, dv)


def on_cab(item, u, v, w):
    return item.placed(cab(u, v, w), XD, ND)


# --------------------------------------------------------------------------------------------------
# Output: Items -> ft_model Parts (one Part per color, so the renders keep the colors; a device's own bodies may
# touch or nest, which JOINTS allows by its name)
# --------------------------------------------------------------------------------------------------
DEVICES = {}             # device name -> (pid, what) for the report
DEV_OF = {}              # part name -> device name: a device's own bodies touch and nest (a plug's hood and its
                         # jack screws, a supply's cover on its case); with_joints() lets those pairs be
CONTACTS = {}            # frozenset({part, part}) -> why: designed contacts between devices (a plug on its gland)


def with_joints(joint):
    """Wrap ft_checks.joint so it also accepts a device's own bodies and the contacts apply() registered."""
    def j(a, b):
        da = DEV_OF.get(a)
        if da is not None and da == DEV_OF.get(b):
            return "one bought part's own bodies (#352)"
        why = CONTACTS.get(frozenset((a, b)))
        return why or joint(a, b)
    return j


class Out:
    def __init__(self, M):
        self.M = M
        self.parts = []
        self.cables = []          # dict(name, route, plug_a, plug_b, spec)
        self.notes = []

    def item(self, it, name, pid, sub="electrical", group=""):
        by = {}
        for suffix, shape, ck in it.bodies:
            by.setdefault(ck, []).append((suffix, shape))
        for ck, lst in by.items():
            nm = name if len(by) == 1 else f"{name} [{', '.join(dict.fromkeys(s for s, _ in lst))}]"
            self.parts.append(self.M.Part(nm, G.comp([sh for _, sh in lst]), hexcol(ck), pid, sub, group))
            DEV_OF[nm] = name
        DEVICES.setdefault(name, (pid, it.label))
        return [p.name for p in self.parts if DEV_OF.get(p.name) == name]

    def contact(self, names_a, names_b, why):
        for a in ([names_a] if isinstance(names_a, str) else names_a):
            for b in ([names_b] if isinstance(names_b, str) else names_b):
                CONTACTS[frozenset((a, b))] = why

    def shape(self, shape, name, color, pid, sub="electrical", group=""):
        self.parts.append(self.M.Part(name, shape, hexcol(color), pid, sub, group))
        DEVICES.setdefault(name, (pid, name))
        return [name]


# --------------------------------------------------------------------------------------------------
# Cables: a connector (or gland) at each end and the cable between, routed through way points with the cable's bend
# radius. Each cable's spec: outside diameter, the minimum bend radius it allows when fixed (the maker's figure where
# read, else the common 7.5 x OD for shielded and 5 x OD for unshielded cable), its conductors, and the stock length
# it is cut from or bought at.
# --------------------------------------------------------------------------------------------------
CABLE = {
    "xy2": dict(what="XY2-100 cable, RTC4 SCAN HEAD (DB-25) to the head's DIGITAL IN (DB-25), shielded twisted pairs",
                d=8.5, r_min=64.0, stock=(2000, 3000, 5000), pid="L7", color="cable"),
    "pm15": dict(what="+-15 V cable, the cabinet's HDR-150-15 pair to the head's POWER IN (DB-9), 3 x 1.5 mm2 + shield",
                 d=8.0, r_min=60.0, stock=(3000, 5000), pid="L6", color="cable", awg_mm2=1.5),
    "laser": dict(what="Laser control cable, RTC4 LASER (DA-15) to the laser's control socket (DB-25), shielded",
                  d=7.5, r_min=56.0, stock=(2000, 3000, 5000), pid="L7", color="cable"),
    "interlock": dict(what="Laser interlock cable, the G9SE's outputs (13-14, 23-24) to the laser's INTERLOCK, "
                           "4 x 0.5 mm2 + shield", d=6.0, r_min=45.0, stock=(3000, 5000), pid="S1", color="cable_gray"),
    "station": dict(what="Interlock-station cable: E-stop (2 x NC + 1 NC to K1), key switch, RESET, lamp; "
                         "12 x 0.5 mm2, oil-resistant", d=9.0, r_min=45.0, stock=(2000, 3000), pid="S1",
                    color="cable_gray"),
    "stack": dict(what="Stack-light cable, 5 x 0.5 mm2 (red, amber, green, buzzer, 0 V)", d=6.0, r_min=30.0,
                  stock=(2000, 3000), pid="S1", color="cable_gray"),
    "heater": dict(what="Heater and thermocouple harness: 4 x 1.5 mm2 heater pairs + 2 type K pairs (shielded) in a "
                        "sleeve", d=11.0, r_min=66.0, stock=(3000, 5000), pid="H2", color="cable"),
    "fan": dict(what="Fan cable, 2 x 0.5 mm2", d=4.5, r_min=23.0, stock=(2000, 3000), pid="E7", color="cable"),
    "eth": dict(what="Ethernet, the PC to the Pi node (Cat 6 S/FTP patch cable)", d=6.0, r_min=24.0,
                stock=(2000, 3000), pid="C2", color="cable_blue"),
    "mains_pc": dict(what="Mains cord to the PC (IEC C13, 18 AWG)", d=7.6, r_min=38.0, stock=(1800, 3000), pid="C1",
                     color="cable"),
    "mains_cab": dict(what="Mains cord into the cabinet (14 AWG SJOOW, 3 conductors)", d=10.5, r_min=53.0,
                      stock=(3000,), pid="C6", color="cable"),
    "hose": dict(what="Head cooling-water and purge-air hoses, Ø6 x 4 PU (3)", d=6.0, r_min=30.0, stock=(3000, 5000),
                 pid="L7", color="hose_blue"),
}


def _plug_place(it, port, long_axis):
    """Place a plug Item (mating face at z = 0, body +z, x along its long axis) at a receptacle's port."""
    p, d = port
    return it.placed(p, long_axis, d)


def _ahead(port, dist):
    p, d = port
    return (p[0] + d[0] * dist, p[1] + d[1] * dist, p[2] + d[2] * dist)


def cable(out, key, a, b, way, name=None, ends=("", ""), free_end=None):
    """A cable from port a (point, outward direction) to port b through the way points; the first and last legs run
    straight out of the ports for at least the bend radius."""
    c = CABLE[key]
    r = c["r_min"]
    def along(port, q):                       # q lies straight out of the port: no lead point needed
        p, d = port
        v = V(*q) - V(*p)
        return v.Length > 1e-6 and abs(v.normalized().dot(V(*d)) - 1.0) < 1e-6
    way = list(way)
    pts = [a[0]] + ([] if way and along(a, way[0]) else [_ahead(a, r * 1.05)]) + way
    if b is not None:
        pts += ([] if way and along(b, way[-1]) else [_ahead(b, r * 1.05)]) + [b[0]]
    elif free_end is not None:
        pts.append(free_end)
    rt = G.route(pts, c["d"], r)
    nm = name or c["what"]
    out.shape(rt.shape, nm, c["color"], c["pid"])
    out.cables.append(dict(key=key, name=nm, length=rt.length, min_bend=rt.min_bend, r_min=r, d=c["d"],
                           stock=c["stock"], ends=ends, n_bends=len(rt.bends)))
    return rt


# --------------------------------------------------------------------------------------------------
# What each state has. S1: the laser, head and PC, the +-15 V pair in the cabinet. S2: + the box and the safety chain
# (station, G9SE, K3/K4, stack light). FT-0: + heat (one zone: SOLO, SSR, CN708, K1, K2, LRS-350-24) and the Pi node.
# FT-1: + the stages' supply, two zones (H5), the HRP-600-24 for the T3 bed (the LRS-350-24 for the d40 bed), the
# fan. FT-1V: as FT-1 with the Ø40 bed (LRS-350-24) and the fan on the cube.
# --------------------------------------------------------------------------------------------------
def contents(state, bed=None):
    i = ("S1", "S2", "FT-0", "FT-1", "FT-1V").index(state)
    heat = i >= 2
    c = dict(safety=i >= 1, heat=heat, pi=heat, zones=(2 if i >= 3 else 1) if heat else 0,
             heater_psu=(("hrp600" if (bed or "t3") == "t3" else "lrs350") if state == "FT-1" else "lrs350")
             if heat else None, zaber=i >= 3, fan=i >= 3)
    return c


def _head_ports(M, state):
    P = M.P
    L = M.levels(state)
    hb = L["head_bot"]
    ax, ay = P["axis_off"]
    HS = M.VEN.HS
    x0, y0 = ax - HS["obj_x"], ay - HS["side_neg"]
    z = hb + 156.0
    return dict(db9=((x0 + 22.5, y0 - 8.0, z), (0.0, -1.0, 0.0)), db25=((x0 + 68.5, y0 - 8.0, z), (0.0, -1.0, 0.0)),
                fit=[((x0 + 120.0 + 16.0 * k, y0 - 16.0, z), (0.0, -1.0, 0.0)) for k in range(3)], top=hb + HS["H"],
                hb=hb)


def _bb(parts, prefix):
    for p in parts:
        if p.name.startswith(prefix):
            return p.shape.BoundingBox()
    return None


# ------------------------------- the cabinet and its stand -------------------------------
GLANDS = {            # name -> (face, (u, w) on the bottom, thread): u across from the hinge side, w out from the back.
    # Three rows behind the PC (world y 275-345, clear of its rear at y 262.6 and of the stand's upright at 354.6)
    "pm15": ("bottom", (455.0, 48.0), "M20"),
    "block": ("bottom", (490.0, 48.0), "M20"),
    "heater": ("bottom", (525.0, 48.0), "M25"),
    "fan": ("bottom", (455.0, 100.0), "M16"),
    "interlock": ("bottom", (490.0, 100.0), "M16"),
    "stack": ("bottom", (525.0, 100.0), "M16"),
    "station": ("bottom", (455.0, 150.0), "M20"),
    "eth": ("bottom", (490.0, 150.0), "M20"),
    "mains": ("bottom", (525.0, 150.0), "M20"),
}


def cabinet(out, c, door_open_deg=0.0):
    """The cabinet with its back-panel layout for the state's contents; returns the field ports (world) by name."""
    s = CABS
    gl = [(f, (u, w), th) for f, (u, w), th in GLANDS.values()]
    cabi = ENC.wall_cabinet(door_open_deg=door_open_deg, glands=gl)
    pt = cabi.meta["panel_top"]
    dz = cabi.meta["door_z"]
    # the door's devices: two SOLO PIDs and the CN708 limit controller over the HDR supplies (their bodies clear them)
    door_dev = []
    if c["heat"]:
        door_dev = [("solo", 300.0, 404.0, "SOLO SL4848-VR-D, zone 1 (plate)")]
        if c["zones"] > 1:
            door_dev.append(("solo", 365.0, 404.0, "SOLO SL4848-VR-D, zone 2 (block)"))
        door_dev.append(("cn708", 430.0, 404.0, "CN708 limit controller (K2, latching)"))
    cuts = ENC.door_cutouts(dz, [(u, v, *CAT.SPEC[k]["cutout"]) for k, u, v, _ in door_dev])
    cabi.bodies = [(n, sh.cut(G.comp(cuts)) if (n == "door" and cuts) else sh, col) for n, sh, col in cabi.bodies]
    out.item(on_cab(cabi, 0, 0, 0), "Control cabinet, 24 x 24 x 8 in wall-mount steel enclosure, back panel", "C6")
    for k, u, v, nm in door_dev:
        dev = PD.din_1_16_controller(key=k)
        out.item(on_cab(dev, u, v, dz), f"{nm} (door)", "H5" if "zone 2" in nm else "H2")

    # ---- the back panel: ducts, rails, devices (rail frame: x along the rail, y up, z out of the panel) ----
    px0, py0, pw, ph = cabi.meta["panel"]
    duct = DIN.wire_duct
    out.item(on_cab(duct(pw - 40.0), px0, py0 + ph - 20.0, pt), "Wiring duct, top", "C6")
    out.item(on_cab(duct(pw - 40.0), px0, 380.0, pt), "Wiring duct, between rails A and B", "C6")
    out.item(on_cab(duct(pw - 40.0), px0, 232.0, pt), "Wiring duct, between rails B and C", "C6")
    vd = duct(ph)                                   # the vertical duct on the right, where the field cables come up
    vd = vd.placed((px0 + pw - 20.0, py0, 0.0), (0, 1, 0), (0, 0, 1))
    out.item(on_cab(vd, 0, 0, pt), "Wiring duct, vertical (field cables)", "C6")
    rails = dict(A=466.0, B=305.0, C=158.0, D=72.0)
    rail_x = dict(A=(px0 + 6.0, px0 + pw - 46.0), B=(px0 + 6.0, px0 + pw - 46.0), C=(px0 + 6.0, px0 + pw - 46.0),
                  D=(px0 + 240.0, px0 + pw - 46.0))
    for r, y in rails.items():
        x0, x1 = rail_x[r]
        out.item(on_cab(DIN.din_rail(x1 - x0), x0, y, pt), f"DIN rail {r}", "C6")

    def row(r, items):
        x0, x1 = rail_x[r]
        x = x0 + 2.0
        es = DIN.end_stop(0.0)
        out.item(on_cab(es, x, rails[r], pt), f"End clamp, rail {r} left", "C6")
        x += 9.5 + 1.0
        for it, nm, pid in items:
            w = it.meta.get("w", it.bbox().xlen)
            out.item(on_cab(it, x, rails[r], pt), nm, pid)
            x += w + 1.0
        out.item(on_cab(DIN.end_stop(0.0), x, rails[r], pt), f"End clamp, rail {r} right", "C6")
        if x + 9.5 > x1 + 0.1:
            out.notes.append(f"rail {r} is full: {x + 9.5 - x0:.0f} mm on {x1 - x0:.0f}")
        return x + 9.5 - x0

    A = [(DIN.from_spec("breaker_2p", "Q1 main breaker, 2-pole 15 A"), "Q1 main breaker, 2-pole", "C6"),
         (DIN.from_spec("breaker_1p"), "Q2 breaker, +-15 V supplies", "C6"),
         (DIN.from_spec("breaker_1p"), "Q3 breaker, 24 V control supply", "C6")]
    if c["heat"]:
        A.append((DIN.from_spec("breaker_1p"), "Q4 breaker, heater supply", "H2"))
    if c["safety"] or c["heat"]:
        A.append((SUP.din_supply("sdr240"), "SDR-240-24, 24 V control supply", "C5"))
    A += [(DIN.from_spec("hdr150_15"), "+-15 V supply for the head: HDR-150-15, + rail", "L6"),
          (DIN.from_spec("hdr150_15"), "+-15 V supply for the head: HDR-150-15, - rail", "L6")]
    if c["pi"]:
        A.append((DIN.from_spec("hdr60_5"), "HDR-60-5, 5 V for the Pi node", "C2"))
    used = {"A": row("A", A)}
    B = []
    if c["safety"]:
        B += [(DIN.from_spec("g9se"), "Safety relay box: Omron G9SE-201", "S1"),
              (DIN.relay_module(2), "K3, K4: PLC-RSC-24DC/21 relays", "C4")]
    if c["pi"]:
        B += [(DIN.relay_module(8), "Pi output relays (8 x PLC-RSC-24DC/21)", "C3"),
              (COMP.din_board("uln8"), "ULN2803A relay-interface board", "C3"),
              (COMP.din_board("opto16"), "16-channel opto input board", "C3"),
              (COMP.pi_node(), "Pi node: Raspberry Pi 5, MCC 134, MCC 128", "C2"),
              (COMP.din_board("rs485"), "USB-RS485 adapter", "C3")]
    if B:
        used["B"] = row("B", B)
    C = []
    if c["heat"]:
        C += [(DIN.from_spec("contactor"), "K1 heater contactor (E-stop, HEAT_EN)", "H2"),
              (DIN.from_spec("contactor"), "K2 heater contactor (CN708 limit)", "H2"),
              (DIN.ssr_heatsink(), "SSR zone 1: Crydom D1D20 on heat sink", "H2")]
        if c["zones"] > 1:
            C.append((DIN.ssr_heatsink(), "SSR zone 2: Crydom D1D20 on heat sink", "H5"))
    nt = 12 + (16 if c["safety"] else 0) + (20 if c["heat"] else 0)
    C.append((DIN.terminal_block(nt, label=f"Field terminals, {nt} x UT 2.5"), "Field terminals, UT 2.5", "C6"))
    used["C"] = row("C", C)
    D_ = [(DIN.terminal_block(12, pitch=6.2, label="Mains terminals L, N, PE (UT 4)", pe_every=3),
           "Mains terminals, UT 4", "C6"),
          (DIN.terminal_block(16, label="24 V and +-15 V distribution (UT 2.5)", pe_every=0), "DC distribution", "C6")]
    used["D"] = row("D", D_)
    # the heater supply, side-mounted on the panel under rail C (its 24 V bus feeds K1, K2 and the SSRs)
    if c["heater_psu"]:
        hp = SUP.enclosed_supply(c["heater_psu"])
        sp = CAT.SPEC[c["heater_psu"]]
        # side mount: the supply's x along the panel's u, its height up the panel, its width out from the panel
        hp = hp.placed((px0 + 8.0, py0 + 6.0, sp["W"]), (1, 0, 0), (0, 1, 0))
        nm = ("HRP-600-24 heater supply (24 V 27 A)" if c["heater_psu"] == "hrp600"
              else "LRS-350-24 heater supply (24 V 14.6 A)")
        out.item(on_cab(hp, 0, 0, pt), nm, "H2b" if c["heater_psu"] == "hrp600" else "H2")
    # field ports: the glands' outer ends (world), pointing down out of the cabinet
    ports = {}
    for name, (face, (u, w), th) in GLANDS.items():
        g = CON.cable_gland(th, wall_t=s["t"])
        # bottom face: the gland's z (out of the wall) -> cabinet -v
        gp = g.placed((u, 0.0, w), (1, 0, 0), (0, -1, 0))
        out.item(on_cab(gp, 0, 0, 0), f"Cabinet gland {th}, {name}", "C6")
        ports[name] = (cab(u, -g.meta["h"], w), cab_dir(0, -1, 0))
    out.notes.append("cabinet rails used: " + ", ".join(f"{k} {v:.0f} mm" for k, v in used.items()))
    return ports


def stand(out, M, zb):
    """The cabinet's stand: two 30 mm T-slot uprights under its mounting feet, tie bars behind it, foot plates."""
    p = STAND["post"]
    x0, x1 = STAND["x"]
    ztop = CAB_Z + CH + 30.0
    up, ties, feet = [], [], []
    for yc in STAND["y"]:
        up.append(M.tslot((x0 + p / 2, yc, zb + 6.0), "z", ztop - zb - 6.0) if hasattr(M, "tslot") else
                  G.box(x0, x1, yc - p / 2, yc + p / 2, zb + 6.0, ztop))
        feet.append(G.box(x0 - 30.0, x1, yc - 30.0, yc + 30.0, zb, zb + 6.0) if yc < 0 else
                    G.box(x0, x1 + 30.0, yc - 30.0, yc + 30.0, zb, zb + 6.0))
    for z in (CAB_Z + 40.0, CAB_Z + CH - 40.0):          # behind the cabinet, clear of the cables under it
        ties.append(G.box(x0, x1, STAND["y"][0] + p / 2, STAND["y"][1] - p / 2, z - p / 2, z + p / 2))
    out.shape(G.comp(up), "Cabinet stand: two 30 mm T-slot uprights", "#c3c9cf", "C6", "bench")
    out.shape(G.comp(ties), "Cabinet stand: tie bars", "#c3c9cf", "C6", "bench")
    out.shape(G.comp(feet), "Cabinet stand: foot plates", "#8e979f", "C6", "bench")


# ------------------------------- the PC with the RTC4 -------------------------------
def pc(out, zb):
    """The tower on the bench under the cabinet, front to -y, rear (and the RTC4's bracket) to +y. Returns its ports."""
    tw = COMP.pc_tower("pc")
    s = CAT.SPEC["pc"]
    card = COMP.rtc4_card("rtc4")
    zc = s["slot_z0"] + s["card_slot"] * 20.32
    # card frame -> PC frame: card y -> -y (its bracket's outer face flush with the rear at y = D), card z -> -x (away
    # from the motherboard on the right wall), card x -> -z
    cp = card.placed((tw.meta["mb_x"], s["D"], zc + card.meta["xc"]), (0, 0, -1), (-1, 0, 0))
    org = (PC_X0, PC_Y0, zb)
    tw_w = tw.translated(org)
    cp_w = cp.translated(org)
    out.item(tw_w, "PC with the RTC4: tower (Dell OptiPlex Tower class)", "C1", "bench")
    out.item(cp_w, "PC with the RTC4: SCANLAB RTC4 PCIe board", "L5b", "bench")
    ports = dict(tw_w.ports)
    ports.update({f"rtc4_{k}": v for k, v in cp_w.ports.items()})
    return ports


# ------------------------------- the interlock station -------------------------------
def station(out, zb):
    """The push-button box at the bench's front right: E-stop, key switch, RESET, the EMISSION lamp, and its gland
    in the lid at the right end. Box frame: x across (80), y along (280), the lid's top at z = H; placed with its y
    to world -x (its y = 0 end at the right)."""
    s = dict(CAT.SPEC["station_box"])
    s.pop("gland", None)
    holes = [(40.0, 236.0), (40.0, 172.0), (40.0, 114.0), (40.0, 64.0), (40.0, 22.0)]   # the last: the gland
    bx = ENC.pushbutton_box(spec=s, holes=holes)
    org = (STATION["x_right"], STATION["y_front"], zb)
    xd, nd = (0, 1, 0), (0, 0, 1)                    # box x -> world +y, box y -> world -x
    box_names = out.item(bx.placed(org, xd, nd), "Safety relay box: interlock station enclosure (yellow, 4 x 22 mm)",
                         "S1", "safety")
    top = s["H"]
    devs = [(PD.estop(), "E-stop, 40 mm mushroom (3 NC)"), (PD.key_switch(), "Key switch, 2 position (3 NO)"),
            (PD.push_button("blue"), "RESET push button (blue)"), (PD.pilot_light("red"), "EMISSION ON lamp (red)")]
    for (hx, hy), (it, nm) in zip(holes, devs):
        names = out.item(it.placed((org[0] - hy, org[1] + hx, org[2] + top), xd, nd), nm, "S1", "safety")
        out.contact(names, box_names, "22 mm operator in its lid hole, nut inside")
    hx, hy = holes[-1]
    g = CON.cable_gland("M20", (5.0, 13.0), wall_t=s["lid_t"])
    gp = g.placed((org[0] - hy, org[1] + hx, org[2] + top), xd, nd)
    out.contact(out.item(gp, "Station gland M20 (lid)", "S1", "safety"), box_names, "gland in its lid hole")
    return dict(out=gp.ports["out"])


# ------------------------------- the fan (E7) -------------------------------
def fan(out, M, state, parts):
    """The 120 mm fan with its finger guard and bent bracket, blowing on the box's back wall (FT-1) or the cube's
    back plate (FT-1V), 25 mm off it so the air spreads over the wall."""
    so = 25.0
    f = FAN.fan120()
    gd = FAN.fan_guard(z0=0.0, face=-1)
    br = FAN.fan_bracket(stand_off=so)
    fs = CAT.SPEC["fan"]
    depth = fs["depth"]
    if state == "FT-1":
        bb = _bb(parts, "Saginaw")
        y_wall = bb.ymax if bb else 197.4
        cx, cz = 10.0, 20.0
    else:
        F = M.P["cube_frame"]
        xc, yc = M.P["deck_c"]
        y_wall = yc + F / 2 + M.P["cube_plate_t"] - M.P["cube_boss"]
        cx, cz = xc, M.levels(state)["cube_c"] + 55.0
    y_in = y_wall + so + 2.0 + depth
    org, xd, nd = (cx, y_in, cz), (1, 0, 0), (0, -1, 0)
    out.item(f.placed(org, xd, nd), "120 mm fan blowing on the enclosure (E7)", "E7", "enclosure")
    out.item(gd.placed(org, xd, nd), "120 mm fan blowing on the enclosure: finger guard", "E7", "enclosure")
    out.item(br.placed((cx, y_in - depth, cz), xd, nd), "120 mm fan blowing on the enclosure: bracket", "E7",
             "enclosure")
    return dict(leads=((cx + fs["frame"] / 2 + 2.0, y_in - depth / 2, cz - fs["frame"] / 2 + 10.0), (1.0, 0.0, 0.0)))


# ------------------------------- the stack light -------------------------------
def stack(out, M, state):
    """The stack light on the back-right post's top (where the model had its emission lamp)."""
    xc, yc = M.P["deck_c"]
    x = xc + 260.0
    y = yc + M.P["rail_dy"]
    L = M.levels(state)
    z_top = M.P["lens_ffl"] + M.P["dz_cube"] + 90.0 + 15.0 + 10.0
    it = PD.stack_light()
    pl = it.placed((x, y, z_top), (1, 0, 0), (0, 0, 1))
    out.item(pl, "Emission lamp: stack light (red EMISSION, amber ARMED, green READY)", "S1", "safety")
    return dict(cable=((x, y + 22.0, z_top + 4.0), (0.0, 1.0, 0.0)), z_top=z_top, x=x, y=y)


# ------------------------------- the harnesses -------------------------------
def harnesses(out, M, state, parts, c, gl, pcp, head, stk, stn, fanp):
    """Every cable outside the cabinet, routed past the parts already on the bench (see the module's notes)."""
    zb = M.P["bench_z"]

    def plug(kind, port, axis, key, name, pid):
        """A plug on a receptacle port; returns its cable-exit port."""
        if kind in ("A", "B", "E"):
            it = CON.dsub_plug(kind, cable_d=CABLE[key]["d"])
        elif kind == "rj45":
            it = CON.rj45_plug(CABLE[key]["d"])
        elif kind == "c13":
            it = CON.iec_c13_plug(CABLE[key]["d"])
        else:
            raise ValueError(kind)
        pl = _plug_place(it, port, axis)
        out.item(pl, name, pid)
        return pl.ports["cable"]

    # -- the XY2-100 cable: RTC4 SCAN HEAD -> up behind the back-right post -> over the head -> DIGITAL IN
    a = plug("B", pcp["rtc4_scan_head"], (1, 0, 0), "xy2", "XY2-100 plug at the RTC4 (DB-25)", "L7")
    b = plug("B", head["db25"], (1, 0, 0), "xy2", "XY2-100 plug at the head (DB-25)", "L7")
    xh, zh = head["db25"][0][0], head["db25"][0][2]
    ztop = head["top"] + 113.0
    cable(out, "xy2", a, b, [(a[0][0], 420.0, a[0][2]), (a[0][0], 420.0, 20.0), (244.0, 420.0, 20.0),
                             (244.0, 224.0, 20.0), (244.0, 224.0, ztop), (xh, 224.0, ztop), (xh, -295.0, ztop),
                             (xh, -295.0, zh)], ends=("RTC4 SCAN HEAD", "head DIGITAL IN"))
    # -- the +-15 V cable: cabinet -> up behind the post -> over the head -> POWER IN
    b = plug("E", head["db9"], (1, 0, 0), "pm15", "+-15 V plug at the head (DB-9)", "L6")
    x9 = head["db9"][0][0]
    g = gl["pm15"][0]
    cable(out, "pm15", gl["pm15"], b, [(g[0], g[1], -30.0), (330.0, g[1], -30.0), (260.0, 212.0, 60.0),
                                       (260.0, 212.0, ztop + 15.0), (x9, 212.0, ztop + 15.0),
                                       (x9, -310.0, ztop + 15.0), (x9, -310.0, zh)],
          ends=("cabinet, HDR-150-15 pair", "head POWER IN"))
    # -- the head's hoses: forward, along the front beam to the right, down past the right front post, under the
    #    bench to the chiller and the air supply
    for k, f in enumerate(head["fit"]):
        xk, yk = 280.0 + 9.0 * k, -263.0 + 9.0 * k          # the outer hose turns last: no crossings
        cable(out, "hose", f, None, [(f[0][0], yk, f[0][2]), (xk, yk, f[0][2]), (xk, yk, -150.0),
                                     (xk, -385.0, -150.0)],
              name=f"Head {('cooling water in', 'cooling water out', 'purge air')[k]} hose, Ø6 PU (L7)",
              free_end=(xk, -385.0, zb - 60.0))
    # -- laser control: RTC4 LASER (DA-15) -> the laser's control socket (DB-25, front panel, position est.)
    a = plug("A", pcp["rtc4_laser"], (1, 0, 0), "laser", "Laser control plug at the RTC4 (DA-15)", "L7")
    lz = zb + 112.6
    lport = ((-350.0, 290.0, lz), (1.0, 0.0, 0.0))
    b = plug("B", lport, (0, 1, 0), "laser", "Laser control plug at the laser (DB-25, socket position est.)", "L7")
    cable(out, "laser", a, b, [(a[0][0], 400.0, a[0][2]), (380.0, 400.0, -100.0), (-220.0, 400.0, -100.0),
                               (-220.0, 290.0, lz)], ends=("RTC4 LASER", "laser control"))
    # -- the PC's mains cord, off the bench's back edge to the outlet
    a = plug("c13", pcp["iec"], (1, 0, 0), "mains_pc", "PC mains plug (IEC C13)", "C1")
    cable(out, "mains_pc", a, None, [(a[0][0], 450.0, a[0][2])], free_end=(a[0][0], 450.0, zb - 80.0),
          ends=("PC inlet", "wall outlet"))
    # -- the cabinet's mains cord
    cable(out, "mains_cab", gl["mains"], None, [(gl["mains"][0][0], gl["mains"][0][1], 40.0),
                                                (625.0, 455.0, 40.0)],
          free_end=(625.0, 455.0, zb - 80.0), ends=("cabinet Q1", "wall outlet"))
    if c["pi"]:
        a = plug("rj45", pcp["eth"], (1, 0, 0), "eth", "Ethernet plug at the PC", "C2")
        g = gl["eth"][0]
        cable(out, "eth", a, gl["eth"], [(a[0][0], a[0][1] + 36.0, a[0][2]), (g[0], g[1], 40.0)],
              ends=("PC Ethernet", "Pi node"))
    if c["safety"]:
        cable(out, "station", stn["out"], gl["station"], [(stn["out"][0][0], stn["out"][0][1], 70.0),
                                                          (gl["station"][0][0], gl["station"][0][1], 70.0)],
              ends=("interlock station", "cabinet terminals"))
        sp = stk["cable"][0]
        g = gl["stack"][0]
        cable(out, "stack", stk["cable"], gl["stack"], [(sp[0], 266.0, sp[2]), (sp[0], 266.0, -100.0),
                                                        (g[0], g[1], -100.0)],
              ends=("stack light", "cabinet terminals"))
        ip = ((-350.0, 345.0, lz), (1.0, 0.0, 0.0))
        b = plug("E", ip, (0, 1, 0), "interlock", "Laser INTERLOCK plug (DB-9 est.; the EOS unit's connector is to "
                 "be mapped on arrival)", "S1")
        g = gl["interlock"][0]
        cable(out, "interlock", gl["interlock"], b, [(g[0], g[1], -60.0), (-180.0, g[1], -60.0),
                                                     (-180.0, 345.0, lz)], ends=("G9SE 13-14, 23-24", "laser"))
    if c["heat"]:
        tb = _bb(parts, "Lead terminal block")
        if tb is not None:
            zc = (tb.zmin + tb.zmax) / 2
            st = (((tb.xmin + tb.xmax) / 2, tb.ymin, zc), (0.0, -1.0, 0.0))
            g = gl["heater"][0]
            # out under the box's front rail, along the bench front to past the base frame's right posts (the
            # bend's corner clears them), back past the HEPA and up behind the PC to the cabinet
            cable(out, "heater", st, gl["heater"], [(st[0][0], -113.0, zc), (st[0][0] + 80.0, -113.0, -235.0),
                                                    (305.0, -113.0, -235.0), (305.0, 230.0, -235.0),
                                                    (305.0, 230.0, -75.0), (g[0], g[1], -75.0)],
                  ends=("lead terminal block", "cabinet: SSRs, MCC 134, SOLO"))
        gb = _bb(parts, "IP68 cable glands M16")
        if gb is not None and state in ("FT-0", "FT-1"):
            gx = M.P["lead_x"]
            st = ((gx, gb.ymax + 21.0 - 10.0, -10.0), (0.0, 1.0, 0.0))
            g = gl["block"][0]
            cable(out, "heater", st, gl["block"], [(gx, g[1], -10.0), (g[0], g[1], -10.0)],
                  name="Well-block heater and TC cable, back-wall gland to the cabinet (H2)",
                  ends=("back-wall gland", "cabinet"))
    if fanp is not None:
        f = fanp["leads"]
        g = gl["fan"][0]
        cable(out, "fan", f, gl["fan"], [(f[0][0] + 60.0, f[0][1] + 40.0, -40.0), (g[0], g[1], -40.0)],
              ends=("fan", "cabinet 24 V"))



# ------------------------------- the hook -------------------------------
LAST = {}                 # the last apply()'s cables and notes, by state (for check())


def apply(parts, state, bed=None, piston="zaber", monitoring=True, lid_open=False):
    """ft_model.build()'s hook: the parts with this subsystem's envelopes replaced by the reconstructed parts."""
    if not ENABLED:
        return parts
    M = _M()
    zb = M.P["bench_z"]
    c = contents(state, bed if state == "FT-1" else None)
    keep = [p for p in parts if not p.name.startswith(tuple(REPLACES))]
    out = Out(M)
    gl = cabinet(out, c)
    stand(out, M, zb)
    pcp = pc(out, zb)
    head = _head_ports(M, state)
    stk = stn = None
    if c["safety"]:
        stk = stack(out, M, state)
        stn = station(out, zb)
    fanp = fan(out, M, state, parts) if c["fan"] else None
    gb = _bb(parts, "IP68 cable glands M16")
    if gb is not None:
        L = M.levels(state)
        for gx, gz, what in ((-120.0, L["deck_top"] + 20.0, "spare"), (M.P["lead_x"], -10.0, "well-block leads")):
            g = CON.cable_gland("M16", (4.0, 8.0), wall_t=M.P["box_t"])
            out.item(g.placed((gx, gb.ymin, gz), (1, 0, 0), (0, 1, 0)), f"IP68 cable glands M16, back wall ({what})",
                     "H3", "enclosure")
    if c["zaber"]:
        br = SUP.desktop_brick("ps14s")
        # on the bench behind the box's left end, its DC cord to the X-VSR20A's M8 cable (est. place)
        out.item(br.placed((-250.0, 330.0, zb), (1, 0, 0), (0, 0, 1)), "Zaber PS14S-48V37 supply (C5)", "C5", "bench")
    harnesses(out, M, state, parts, c, gl, pcp, head, stk, stn, fanp)
    LAST[state] = dict(cables=out.cables, notes=out.notes, contents=c)
    return keep + out.parts
