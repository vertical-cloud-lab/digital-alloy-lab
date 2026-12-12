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
    xvfb-run -a python desktop-lpbf/fast-track/cad/ft_electrical.py parts    # img/electrical/parts-*.png (each part)
    python desktop-lpbf/fast-track/cad/ft_electrical.py step              # out/electrical-ft-1.step (the subassembly,
                                                                          # drawn models only)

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
from vendor.electronics import um72 as UM72  # noqa: E402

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
CAB_X = 437.0            # the cabinet's back face (its mounting feet bolt to the stand's uprights 5.46 mm behind it)
CAB_Y0 = -180.0          # its hinge-side edge; it spans y -180 to 429.6
CAB_Z = 140.0            # its bottom: above the PC (top at z 51.7) with room for the glands and the cables' bends
XD, ND = (0.0, 1.0, 0.0), (1.0, 0.0, 0.0)          # cabinet frame in the world: x (W) -> +y, y (H) -> +z, z (D) -> +x
FOOT_BACK = CABS["foot"][3] + CABS["foot"][4]     # #407: Saginaw's keyhole feet stand 5.46 mm behind the back (its STEP)
STAND = dict(post=30.0, y=(-103.8, 353.4), x=(CAB_X - FOOT_BACK - 30.0, CAB_X - FOOT_BACK))   # uprights under the feet
#                                                                                        (Saginaw: 76.2 in from each side)
# #408: the uprights alone let the cabinet tip forward (its center of mass is 91 mm in front of their axis, past the
# foot plates) and sway at 3.7 Hz. The braced table: two front legs (left of the digitizer stack, and right of the
# cables that drop off the bench's right edge), a cross-bar on them under the cabinet's front edge that the cabinet's
# bottom bolts to (2 x M6), a side rail from each upright to the front (the right one from a stub beside its upright,
# out to the right leg), and every foot plate bolted to the bench. No diagonals: the bench under the cabinet is the
# cables' and the monitoring stack's. Section centers as fast-track/analysis/fea/ft_cabinet.py TABLE (legs and bar there
# at x 617.5); its first mode is in out/fea/cabinet.md.
TABLE = dict(x_leg=615.0, x_bar=620.0, y=(-243.0, 415.0), z_bar=125.0, z_rail=95.0, bolts_y=(-60.0, 330.0),
             rail_y=(-103.8, 415.0), rail_spacer=6.35)
# #421: since #407 the uprights stand FOOT_BACK behind the cabinet's back, and Saginaw's lower feet hang 31.75 mm below
# its bottom (to z 108.25) on the uprights' front faces. The left rail, at z 80-110 from the left upright's front face,
# ran 1.75 mm into the left foot (ft_checks: 142.5 mm3). It starts on a 1/4 in. 6061 spacer instead (rail_spacer):
# the spacer, under the foot (its top 1.25 mm below the foot's edge), between the upright and the rail's end; the rail
# 1.27 mm in front of the foot. The right rail starts from a stub beside its upright, clear of its foot.
PC_X0, PC_Y0 = 470.0, -30.0      # the PC's left side (seen from its front) and its front face; it stands on the bench
STATION = dict(x_right=560.0, y_front=-352.0)       # the interlock station's right end and front face on the bench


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
        self.plugs = []           # dict(names, port, name, key): for the access check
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
    "laser": dict(what="Laser control cable, RTC4 LASER (DE-9) to the laser's control socket (DB-25), shielded",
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
    # #364: the Zaber supply's two cords. Both come with it, so they are checked against their own length with 5 %
    # slack and no ends to terminate (fixed=True). Neither length is published (Zaber's page, Wall's DTEA1170 data
    # sheet): 1.8 m each, est. (6 ft, the usual cord); measure on arrival
    "zaber48": dict(what="Zaber PS14S-48V37's 48 V cord, on from the X-VSR20A's terminal block (motion-powder draws its "
                         "first 0.25 m) to the supply's DC boot", d=5.0, r_min=25.0, stock=(1800,), pid="C5",
                    color="cable", fixed=True),
    "zaber_ac": dict(what="Zaber PS14S-48V37's AC cord, IEC C13 to NEMA 5-15P (18 AWG, supplied)", d=7.6, r_min=38.0,
                     stock=(1800,), pid="C5", color="cable", fixed=True),
    # #364 (child 7's hand-off 3): the patch thermocouples' extensions, an IM-K-F socket on each IM-K-M plug and a type
    # K extension cable on to the MCC 134 (ch0 the window ring, ch1 the beam tube). Twin twisted 7/0.2, PVC, Ø4.0 (est.;
    # the IM-K-F takes up to 4), bend 5 x OD; cut from a 10 m reel. The run inside the cabinet, gland to terminals
    # along its ducts, is added to each one's length (inside_mm)
    "tc_ext": dict(what="Type K extension cable, Labfacility XS-752-D: PFA twin twisted pair, 7/0.2, unscreened", d=4.0,
                   r_min=20.0, stock=(5000, 10000),         # d: the IM-K-FS's largest cable (the pair's OD unpublished)
                   pid="C7", color="#2e9e4f"),                     # IEC 60584-3's type K green
}
# the cables, plugs and hoses that end on the scan head (name prefixes): unplugged before it comes off
# (ft_head_service.GONE), as the base model's "Head cables" envelope was
HEAD_CABLES = (CABLE["xy2"]["what"], CABLE["pm15"]["what"], "XY2-100 plug at the head", "+-15 V plug at the head",
               "Head cooling water", "Head purge air hose")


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
# FT-1: + the stages' supply, two zones (H5), the HRP-600-24, the fan. FT-1V: as FT-1 with the Ø40 bed and the fan on
# the cube. #364: the Ø40 bed's heaters run from the HRP-600-24 too in FT-1 and FT-1V, where the Zaber supply and the
# fan share the branch (the LRS-350-24's power factor of 0.55 put the warm-up at 15.3 A, past the 15 A breaker; see
# write_md()). FT-0 keeps the LRS-350-24: 12.3 A at its peak.
# --------------------------------------------------------------------------------------------------
def contents(state, bed=None):
    i = ("S1", "S2", "FT-0", "FT-1", "FT-1V").index(state)
    heat = i >= 2
    c = dict(safety=i >= 1, heat=heat, pi=heat, zones=(2 if i >= 3 else 1) if heat else 0,
             heater_psu=("hrp600" if i >= 3 else "lrs350") if heat else None,
             bed=(("t3" if state == "FT-1" and (bed or "t3") == "t3" else "d40") if heat else None),
             zaber=i >= 3, fan=i >= 3)
    return c


def _head_ports(M, state):
    """The hurrySCAN 25's sockets and push-ins where lo_parts.hurryscan25() draws them (SCANLAB's drawing and the
    listing photos; #364, child 2's hand-off 7, was the -y face at hb + 156): DIGITAL_IN (DB-25) over POWER IN (DE-9)
    on the entrance face, long axes vertical, facing -x; on the top face, the two WATER elbows' outlets (+x) and the
    AIR push-in's mouth (+z)."""
    hb = M.levels(state)["head_bot"]
    ax, ay = M.P["axis_off"]
    w = lambda pd: ((pd[0][0] + ax, pd[0][1] + ay, pd[0][2] + hb), pd[1])     # noqa: E731
    pr = {k: w(v) for k, v in M.LO.hurryscan25_ports().items()}
    return dict(db9=pr["de9"], db25=pr["db25"], fit=[pr["water_in"], pr["water_out"], pr["air"]],
                top=hb + M.VEN.HS["H"], hb=hb)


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
    # #364: the patch thermocouples' extensions (MCC 134 ch0, ch1), at the front: the cables come from the machine's
    # top at world y 0-45, so they rise straight in over the PC (inside, under the heater supply, to the ducts)
    "tc_ch0": ("bottom", (190.0, 48.0), "M16"),
    "tc_ch1": ("bottom", (215.0, 48.0), "M16"),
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
        door_dev.append(("cn708", 440.0, 404.0, "CN708 limit controller (K2, latching)"))
    cuts = ENC.door_cutouts(dz, [(u, v, *CAT.SPEC[k]["cutout"]) for k, u, v, _ in door_dev])
    cabi.bodies = [(n, sh.cut(G.comp(cuts)) if (n == "door" and cuts) else sh, col) for n, sh, col in cabi.bodies]
    cab_names = out.item(on_cab(cabi, 0, 0, 0), "Control cabinet, 24 x 24 x 8 in wall-mount steel enclosure, back panel",
                         "C6")
    for k, u, v, nm in door_dev:
        dev = PD.din_1_16_controller(key=k)
        dn = out.item(on_cab(dev, u, v, dz), f"{nm} (door)", "H5" if "zone 2" in nm else "H2")
        out.contact(dn, cab_names, "in its door cutout, its brackets on the door's inner face")

    # ---- the back panel: ducts, rails, devices (rail frame: x along the rail, y up, z out of the panel) ----
    px0, py0, pw, ph = cabi.meta["panel"]
    duct = DIN.wire_duct
    # #407: the panel's flange nuts (Ø18.9, at its corners) stand on its face, so the top duct starts 32 mm in and the
    # vertical one stops 32 mm short of each end
    out.item(on_cab(duct(pw - 72.0), px0 + 32.0, py0 + ph - 20.0, pt), "Wiring duct, top", "C6")
    out.item(on_cab(duct(pw - 40.0), px0, 385.0, pt), "Wiring duct, between rails A and B", "C6")
    out.item(on_cab(duct(pw - 40.0), px0, 226.0, pt), "Wiring duct, between rails B and C", "C6")
    vd = duct(ph - 64.0)                            # the vertical duct on the right, where the field cables come up
    vd = vd.placed((px0 + pw - 20.0, py0 + 32.0, 0.0), (0, 1, 0), (0, 0, 1))
    out.item(on_cab(vd, 0, 0, pt), "Wiring duct, vertical (field cables)", "C6")
    rails = dict(A=466.0, B=305.0, C=158.0, D=72.0)
    rail_x = dict(A=(px0 + 6.0, px0 + pw - 46.0), B=(px0 + 6.0, px0 + pw - 46.0), C=(px0 + 6.0, px0 + pw - 46.0),
                  D=(px0 + 282.0, px0 + pw - 38.0))
    rail_names = {}
    # #408 (analysis/fea/ft_cabinet.py, out/fea/cabinet.md): rail A is the deep TS35 x 15 (1.5 mm) for the SDR-240's
    # 1 kg on its 58 mm arm (on the 7.5 mm rail its base yielded at the screws in the cushioned crate's shock, and its
    # first mode was 38 Hz, near the fan's 48 Hz); rail C, with the contactors and SSRs, is screwed at every other
    # slot (50 mm; K1's mode was 55 Hz at 100 mm); the others every fourth (100 mm). M6 x 12 pan heads (ISO 7045,
    # 3.6 mm high) on DIN 125 washers (12 mm, 1.6 mm), as AutomationDirect's rail sheet suggests for its slotted rails:
    # the washer bears 2.85 mm each side of the 6.3 mm slot, where an M4's 9 mm washer bears 1.35 mm.
    rail_h = dict(A=15.0, B=DIN.RAIL_H, C=DIN.RAIL_H, D=DIN.RAIL_H)
    rail_dz = {r: h_ - DIN.RAIL_H for r, h_ in rail_h.items()}
    screw_every = dict(A=100.0, B=100.0, C=50.0, D=100.0)
    for r, y in rails.items():
        x0, x1 = rail_x[r]
        deep = rail_h[r] > DIN.RAIL_H
        rl = DIN.din_rail(x1 - x0, h=rail_h[r], t=1.5) if deep else DIN.din_rail(x1 - x0)
        rail_names[r] = out.item(on_cab(rl, x0, y, pt), f"DIN rail {r}", "C6")
        tb = rl.meta["t"]
        n_ = int(round(screw_every[r] / 25.0))
        heads = [G.cyl(6.0, cab(x0 + xs, y, pt + tb), (1, 0, 0), 5.2) for xs in rl.meta["slots"][::n_]]
        sn = out.shape(G.comp(heads), f"DIN rail {r} screws (#408): M6 x 12 pan heads and DIN 125 washers, every "
                       f"{screw_every[r]:.0f} mm", "#3b3f44", "C6")
        out.contact(sn, rail_names[r], "the rail's screws, in its slots")
        out.contact(sn, cab_names, "the rail's screws into the back panel's tapped holes")

    def row(r, items):
        x0, x1 = rail_x[r]
        x = x0 + 2.0
        es = DIN.end_stop(0.0)
        nm = out.item(on_cab(es, x, rails[r], pt + rail_dz[r]), f"End clamp, rail {r} left", "C6")
        out.contact(nm, rail_names[r], "clipped on its DIN rail (the maker's clip wraps the rail's flanges)")
        x += es.meta["w"] + 1.0
        for it, nm, pid in items:
            w = it.meta.get("w", it.bbox().xlen)
            placed = on_cab(it, x, rails[r], pt + rail_dz[r])
            names = out.item(placed, nm, pid)
            if "mcc134_terminals" in placed.ports:          # #364: where the thermocouple extensions land
                out.pi_terminals = placed.ports["mcc134_terminals"][0]
            out.contact(names, rail_names[r], "clipped on its DIN rail (the maker's clip wraps the rail's flanges)")
            x += w + 1.0
        nm = out.item(on_cab(DIN.end_stop(0.0), x, rails[r], pt + rail_dz[r]), f"End clamp, rail {r} right", "C6")
        out.contact(nm, rail_names[r], "clipped on its DIN rail (the maker's clip wraps the rail's flanges)")
        if x + es.meta["w"] > x1 + 0.1:
            out.notes.append(f"rail {r} is full: {x + es.meta['w'] - x0:.0f} mm on {x1 - x0:.0f}")
        return x + es.meta["w"] - x0

    A = [(DIN.from_spec("breaker_2p", "Q1 main breaker, Eaton FAZ-C20-2-NA"), "Q1 main breaker, 2-pole 20 A", "C6"),
         (DIN.from_spec("breaker_1p"), "Q2 breaker, +-15 V supplies (FAZ-C6-1-NA)", "C6"),
         (DIN.from_spec("breaker_1p"), "Q3 breaker, 24 V control supply (FAZ-C6-1-NA)", "C6")]
    if c["heat"]:
        A.append((DIN.from_spec("breaker_1p"), "Q4 breaker, heater supply (FAZ-C10-1-NA)", "H2"))
    if c["safety"] or c["heat"]:
        A.append((SUP.din_supply("sdr240"), "SDR-240-24, 24 V control supply", "C5"))
    A += [(DIN.from_spec("hdr150_15"), "HDR-150-15, the head's +15 V rail", "L6"),      # not "+-15 V supply": the
          (DIN.from_spec("hdr150_15"), "HDR-150-15, the head's -15 V rail", "L6")]      # video moves that with the head
    if c["pi"]:
        A.append((DIN.from_spec("hdr60_5"), "HDR-60-5, 5 V for the Pi node", "C2"))
    used = {"A": row("A", A)}
    B = []
    if c["safety"]:
        B += [(DIN.from_spec("g9se"), "Safety relay box: Omron G9SE-201", "S1"),
              (DIN.relay_module(2), "K3, K4: PLC-RSC-24DC/21 relays", "C4")]
    if c["pi"]:
        B += [(DIN.relay_module(8), "Pi output relays (8 x PLC-RSC-24DC/21)", "C3"),
              (DIN.mos_ttl(8), "Pi output interface: 8 x Weidmüller MOS 5VTTL/24VDC 0,1A (8937920000)", "C3"),
              (UM72.opto16(), "16-channel opto input board: eletechsup 24DIA16_R on a Phoenix UM 72 carrier", "C3"),
              (COMP.pi_node(), "Pi node: Raspberry Pi 5, MCC 134, MCC 128", "C2"),
              (COMP.din_board("rs485"), "USB-RS485 adapter", "C3")]
    if B:
        used["B"] = row("B", B)
    C = []
    if c["heat"]:
        C += [(DIN.weg_contactor(), "K1 heater contactor (E-stop, HEAT_EN)", "H2"),
              (DIN.weg_contactor(), "K2 heater contactor (CN708 limit)", "H2"),
              (DIN.ssr_heatsink(), "SSR zone 1: Crydom D1D20 on heat sink", "H2")]
        if c["zones"] > 1:
            C.append((DIN.ssr_heatsink(), "SSR zone 2: Crydom D1D20 on heat sink", "H5"))
    nt = 12 + (16 if c["safety"] else 0) + (20 if c["heat"] else 0)
    C.append((DIN.terminal_block(nt, label=f"Field terminals, {nt} x DN-T12-A"), "Field terminals, DN-T12-A", "C6"))
    used["C"] = row("C", C)
    D_ = [(DIN.terminal_block(12, label="Mains terminals L, N (DN-T12-A) and PE (DN-G10)", pe_every=3),
           "Mains terminals, UT 4", "C6"),
          (DIN.terminal_block(16, label="24 V and +-15 V distribution (DN-T12-A)", pe_every=0), "DC distribution", "C6")]
    if c["zaber"]:
        D_.append((DIN.from_spec("ddr30_12"), "DDR-30G-12, 12 V for the hopper's vibration motor (M3)", "C5"))
    used["D"] = row("D", D_)
    # the heater supply, side-mounted on the panel under rail C (its 24 V bus feeds K1, K2 and the SSRs)
    if c["heater_psu"]:
        hp = SUP.enclosed_supply(c["heater_psu"])
        sp = CAT.SPEC[c["heater_psu"]]
        # side mount: the supply's x along the panel's u, its height up the panel, its width out from the panel
        hp = hp.placed((px0 + 41.2, py0 + 6.0, sp["W"]), (1, 0, 0), (0, 1, 0))   # AC block clear of the stud nut
        nm = ("HRP-600-24 heater supply (24 V 27 A)" if c["heater_psu"] == "hrp600"
              else "LRS-350-24 heater supply (24 V 14.6 A)")
        # the LRS-350 sits 2 mm out, on its shelf's upright leg (#408)
        hn = out.item(on_cab(hp, 0, 0, pt + (2.0 if c["heater_psu"] == "lrs350" else 0.0)), nm,
                      "H2b" if c["heater_psu"] == "hrp600" else "H2")
        out.contact(hn, cab_names, "screwed to the back panel by its side M4 holes")
        if c["heater_psu"] == "lrs350":
            # #408: the LRS-350's side holes are one row (2 x M4, 150 apart, 12.5 up its 30 mm side), so it hung off
            # the panel by a hinge line (first mode 37.6 Hz; SF 1.35 in the cushioned 2M4 shock). The fix: a bent 2 mm
            # 5052 shelf. Its leg under the supply is screwed up into the supply's four bottom-face holes ("4-M4
            # L=3mm", 150 x 50); its upright leg lies between the supply's side wall and the panel (the two side M4
            # clamp all three) and runs up past the supply to two more M4 into the panel. The top face keeps its fan
            # and label clear. FEA: analysis/fea/ft_cabinet.py SUPPLY_SHELF (59.9 Hz, SF 2.9).
            u0, v_bot = px0 + 41.2, py0 + 6.0
            v_top = v_bot + sp["H"]
            P_ = lambda pu, pv, pw: cab(pu, pv, pt + pw)                                   # noqa: E731
            a0, a1 = P_(u0 + 10.0, v_bot - 2.0, 0.0), P_(u0 + 205.0, v_bot, 97.0)          # the leg under the supply
            b0, b1 = P_(u0 + 10.0, v_bot - 2.0, 0.0), P_(u0 + 205.0, v_top + 30.0, 2.0)    # the upright leg
            ang = G.fuse([G.box(min(a0[0], a1[0]), max(a0[0], a1[0]), min(a0[1], a1[1]), max(a0[1], a1[1]),
                                min(a0[2], a1[2]), max(a0[2], a1[2])),
                          G.box(min(b0[0], b1[0]), max(b0[0], b1[0]), min(b0[1], b1[1]), max(b0[1], b1[1]),
                                min(b0[2], b1[2]), max(b0[2], b1[2]))])
            # pan heads: four under the shelf (up into the supply), two on the upright leg above the supply
            heads = [G.cyl(3.5, P_(u0 + du, v_bot - 4.5, dw), "z", 2.5) for du in (32.5, 182.5) for dw in (34.5, 84.5)]
            heads += [G.cyl(3.5, P_(u0 + du, v_top + 18.0, 2.0), "x", 2.5) for du in (40.0, 175.0)]
            an = out.shape(ang, "LRS-350 shelf (#408): 2 mm 5052, bent, under the supply and behind it", "#b9c0c7",
                           "H2c")
            out.shape(G.comp(heads), "LRS-350 shelf's M4 screws (4 up into the supply, 2 into the panel)", "#3b3f44",
                      "H2c")
            out.contact(an, hn, "the shelf's leg under the supply, screwed up into its 4 bottom-face M4 holes; the "
                                "upright leg clamped under its side wall by its 2 side M4")
            out.contact(an, cab_names, "the shelf's upright leg on the back panel: the supply's 2 side M4 and 2 more "
                                       "above the supply")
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


# #409: the cabinet's center of mass (x 513, #408's inventory) stood 46 mm in front of the drawn 6 mm foot plates (x <=
# 467), with nothing holding them down, so the stand tipped forward under its own weight. Each upright now stands on a
# 1/2 in. 6061 base plate (OSH Cut), on an M8 flat head into its end bore, a gusseted 30-4336 bracket on its back face
# (-x), which takes the cabinet's forward overturning, and a 30-4302 on each side face. The plate runs back from just
# in front of the upright (x 439, 2 mm short of the PicoScope under the cabinet) to x 310, and three M8 through-bolts
# behind the upright (one on the plate's centre line, two beside the back bracket) hold it to the bench top (fender
# washers and nylon-insert nuts under the top): a bolted heel, so the overturning moment is carried by the bolts'
# tension and the toe's bearing, not by the plate's reach. B9. The back upright's plate has its corner at x 310 on its
# -y side chamfered 25 mm, clear of FT-1V's exhaust HEPA cradle (x <= 313, y <= 326 on the bench).
STAND_PLATE = dict(t=12.7, x=(310.0, 439.0), w=90.0, bolts=((322.0, 0.0), (372.0, -28.0), (372.0, 28.0)), chamfer=25.0)
# #408 x #409 (the merge): the table's legs on the 606987BL. #408 drew its legs and their 60 x 60 x 6 foot plates
# (2 x M6 into the top) inside the old bench's corner (x <= 630, y <= 430). The 72 x 36 in. bench runs on to x 962.8 and
# y 554.4, so each leg now stands on a B9 foot like the uprights': the same 1/2 in. plate turned end for end, its heel
# toward +x into the bench that used to be off the edge (x 592.5-721.5), the leg's M8 flat head into its end bore, a
# gusseted 30-4336 on the leg's front face, a 30-4302 on its side faces, and three M8 through-bolts (fender washers
# and nylon-insert nuts under the top). The left leg's plate is notched (x < 632, y > -212) and has no bracket on its
# inner face, 1.7 mm clear of the PicoScope (MON8, y >= -210.3). The interlock-station cable, which ran along the old
# bench's edge at x 635.5, now runs past the plates' heels (STATION_X).
def _leg_plate(xc, yc, notch=None, sides=(-1, 1)):
    xu = (STAND["x"][0] + STAND["x"][1]) / 2           # the uprights' axis: their plate turned end for end about it
    sp = STAND_PLATE
    x0, x1 = xc - (sp["x"][1] - xu), xc + (xu - sp["x"][0])
    bolts = [(xc + (xu - bx), yc + dy) for bx, dy in sp["bolts"]]
    return dict(plate=(x0, x1, yc - sp["w"] / 2, yc + sp["w"] / 2), bolts=bolts, back=(1, 0), notch=notch, sides=sides)


LEG_PLATE = dict(legs=(_leg_plate(615.0, -243.0, notch=(None, 632.0, -212.0, None), sides=(-1,)),
                       _leg_plate(615.0, 415.0)))
STATION_X = 735.0        # the interlock-station cable's run along y: 9 mm past the leg plates' heels (x 721.5)


def _b9_foot(M, out_lists, xc, yc, zb, plate, bolts, back, sides=(-1, 1), cut=None, notch=None):
    """One B9 foot (#409): a 1/2 in. 6061 plate under a 30 mm post at (xc, yc), the post's M8 flat head up into its end
    bore, a gusseted 30-4336 on the post's face toward the plate's heel (`back`, a unit vector in x or y), a 30-4302 on
    each face beside it, and M8 x 80 through-bolts at `bolts` (world x, y) with fender washers and nylon-insert nuts
    under the bench top. `plate` is the plate's (x0, x1, y0, y1); `sides` the faces across the heel that take a
    30-4302 (-1, +1); `cut` an extra solid cut from it (a corner); `notch` a box (x0, x1, y0, y1; None: past the
    plate's edge) cut from it."""
    t = STAND_PLATE["t"]
    zt_bot = zb - M.FIX.BENCH["top_t"]
    feet, bolt_l, under, brk, scr, nut = out_lists
    p = STAND["post"]
    pl = G.box(plate[0], plate[1], plate[2], plate[3], zb, zb + t)
    pl = pl.cut(G.cyl(4.5, (xc, yc, zb - 1.0), (0, 0, 1), t + 2.0)).cut(
        cq.Solid.makeCone(8.5, 4.5, 4.0, cq.Vector(xc, yc, zb - 0.01), cq.Vector(0, 0, 1)))
    if cut is not None:
        pl = pl.cut(cut)
    if notch is not None:
        nx0, nx1, ny0, ny1 = (v if v is not None else d for v, d in zip(notch, (plate[0] - 1, plate[1] + 1,
                                                                              plate[2] - 1, plate[3] + 1)))
        pl = pl.cut(G.box(nx0, nx1, ny0, ny1, zb - 1.0, zb + t + 1.0))
    for bx, by in bolts:
        pl = pl.cut(G.cyl(4.5, (bx, by, zb - 1.0), (0, 0, 1), t + 2.0))
        bolt_l.append(G.cyl(6.5, (bx, by, zb + t), (0, 0, 1), 5.3).fuse(
            G.cyl(4.0, (bx, by, zt_bot - 14.0), (0, 0, 1), t + M.FIX.BENCH["top_t"] + 14.0)))
        under.append(G.cyl(16.0, (bx, by, zt_bot - 2.0), (0, 0, 1), 2.0).fuse(
            G.cyl(6.5, (bx, by, zt_bot - 10.0), (0, 0, 1), 8.0)))
    feet.append(pl)
    bx_, by_ = back
    side = (abs(by_), abs(bx_))                          # a unit vector across the heel
    faces = [((xc + bx_ * p / 2, yc + by_ * p / 2, zb + t), (bx_, by_, 0), "30-4336")]
    faces += [((xc + s_ * side[0] * p / 2, yc + s_ * side[1] * p / 2, zb + t), (s_ * side[0], s_ * side[1], 0),
               "30-4302") for s_ in sides]
    for at, nrm, kind in faces:
        b_, s_, n_ = M.EFT.bracket(at, (0, 0, 1), nrm, kind)
        brk.append(b_)
        scr += list(s_)
        nut += list(n_[0::2])                         # the post's leg's T-nuts (the plate's leg is tapped)
    scr.append(cq.Solid.makeCone(8.0, 4.0, 4.0, cq.Vector(xc, yc, zb + 0.2), cq.Vector(0, 0, 1)).fuse(
        cq.Solid.makeCylinder(4.0, 25.0, cq.Vector(xc, yc, zb + 0.2))))


def stand(out, M, zb):
    """The cabinet's stand: two 30 mm T-slot uprights under its mounting feet and tie bars behind it, braced into a
    table (#408, TABLE): two front legs, a cross-bar under the cabinet's front edge that the cabinet bolts to, side
    rails (no diagonals). Every post stands on a B9 foot (#409): a 1/2 in. plate through-bolted to the bench."""
    p = STAND["post"]
    x0, x1 = STAND["x"]
    ztop = CAB_Z + CH + 30.0
    sp = STAND_PLATE
    t = sp["t"]
    tslot = getattr(M, "tslot30", None)

    def bar(p0, axis, L):
        return tslot(p0, axis, L) if tslot else G.box(*(  # the 30 mm section as a plain box
            (p0[0], p0[0] + L) if axis == "x" else (p0[0] - p / 2, p0[0] + p / 2)),
            *((p0[1], p0[1] + L) if axis == "y" else (p0[1] - p / 2, p0[1] + p / 2)),
            *((p0[2], p0[2] + L) if axis == "z" else (p0[2] - p / 2, p0[2] + p / 2)))

    xc = (x0 + x1) / 2
    up, ties = [], []
    lists = ([], [], [], [], [], [])                  # plates, bolts, under the top, brackets, screws, T-nuts
    for yc in STAND["y"]:
        up.append(bar((xc, yc, zb + t), "z", ztop - zb - t))
        cut = None
        if yc > 0:                                        # the back plate: the corner by FT-1V's HEPA cradle
            xa, ya, c_ = sp["x"][0], yc - sp["w"] / 2, sp["chamfer"]
            cut = (cq.Workplane("XY").polyline([(xa - 1.0, ya - 1.0), (xa + c_ + 1.0, ya - 1.0), (xa - 1.0, ya + c_ + 1.0)])
                   .close().extrude(t + 2.0).translate((0, 0, zb - 1.0)).val())
        _b9_foot(M, lists, xc, yc, zb, (sp["x"][0], sp["x"][1], yc - sp["w"] / 2, yc + sp["w"] / 2),
                 [(bx, yc + dy) for bx, dy in sp["bolts"]], (-1, 0), cut=cut)
    for z in (CAB_Z + 40.0, CAB_Z + CH - 40.0):          # behind the cabinet, clear of the cables under it
        ties.append(G.box(x0, x1, STAND["y"][0] + p / 2, STAND["y"][1] - p / 2, z - p / 2, z + p / 2))
    out.shape(G.comp(up), "Cabinet stand: two 30 mm T-slot uprights", "#c3c9cf", "C6", "bench")
    out.shape(G.comp(ties), "Cabinet stand: tie bars", "#c3c9cf", "C6", "bench")
    # ---- #408: the table, its legs on B9 feet (#409, LEG_PLATE) ----
    T = TABLE
    xl, xb, (yl, yr) = T["x_leg"], T["x_bar"], T["y"]
    legs, rails = [], []
    for yc, lp in zip((yl, yr), LEG_PLATE["legs"]):
        legs.append(bar((xl, yc, zb + t), "z", T["z_bar"] - p / 2 - zb - t))   # plate to under the bar
        _b9_foot(M, lists, xl, yc, zb, lp["plate"], lp["bolts"], lp["back"], sides=lp["sides"], notch=lp["notch"])
    # the cross-bar over both legs, its top at the cabinet's bottom
    xbar = bar((xb, yl - p / 2, T["z_bar"]), "y", (yr + p / 2) - (yl - p / 2))
    # side rails under it: the left from the left upright's front face to under the bar; the right from a stub beside
    # the right upright (out to the right leg's line) to the right leg's back face
    ry_l, ry_r = T["rail_y"]
    xs = x1 + T["rail_spacer"]                            # the left rail's back end, on its spacer under the foot
    rails.append(bar((xs, ry_l, T["z_rail"]), "x", (xb + p / 2) - xs))
    spacer = G.box(x1, xs, ry_l - p / 2, ry_l + p / 2, T["z_rail"] - p / 2, CAB_Z - CABS["foot"][2] - 1.25)
    yr0 = STAND["y"][1]
    rails.append(bar(((x0 + x1) / 2, yr0 + p / 2, T["z_rail"]), "y", (ry_r + p / 2) - (yr0 + p / 2)))
    rails.append(bar((x1, ry_r, T["z_rail"]), "x", (xl - p / 2) - x1))
    # the cabinet's two M6 through its bottom into the cross-bar's slot (drop-in T-nuts): their heads inside
    cbolts = [G.cyl(5.0, (xb, by, CAB_Z + CABS["t"]), "z", 4.0) for by in T["bolts_y"]]
    out.shape(G.comp(legs), "Cabinet table (#408): two 30 mm T-slot front legs", "#c3c9cf", "C6b", "bench")
    out.shape(xbar, "Cabinet table (#408): cross-bar under the cabinet's front edge", "#c3c9cf", "C6b", "bench")
    out.shape(G.comp(rails), "Cabinet table (#408): side rails and the right rail's stub", "#c3c9cf", "C6b", "bench")
    out.shape(spacer, "Cabinet table (#408): 1/4 in. spacer between the left upright and the left rail, under the "
              "cabinet's foot (#421)", "#8e979f", "C6b", "bench")
    out.shape(G.comp(cbolts), "Cabinet table (#408): the cabinet's 2 x M6 into the cross-bar", "#3b3f44", "C6b", "bench")
    feet, bolts, under, brk, scr, nut = lists
    out.shape(G.comp(feet), "Cabinet stand base plates: 1/2 in. 6061-T651, 129 x 90 (4: under the uprights and the "
              "table's legs) (B9)", "#8e979f", "B9", "bench")
    out.shape(G.comp(bolts), f"Cabinet stand base plate through-bolts: {len(bolts)} x M8 x 80 hex, class 8.8 (B9)",
              "#4a4f55", "B9", "bench")
    out.shape(G.comp(under), "Cabinet stand bolts under the bench top: fender washers and nylon-insert nuts (B9)",
              "#4a4f55", "B9", "bench")
    out.shape(G.comp(brk), f"Cabinet stand brackets on the base plates: 80/20 30-4302 ({len(brk) - 4}), 30-4336 (4) "
              "(B9)", "#c3c9cf", "B9", "bench")
    out.shape(G.comp(scr), f"Cabinet stand screws: M8 x 25 flat heads (4), bracket M6 button heads ({len(scr) - 4}) "
              "(B9)", "#4a4f55", "B9", "bench")
    out.shape(G.comp(nut), f"Cabinet stand bracket T-nuts: 80/20 13117 ({len(nut)}) (B9)", "#4a4f55", "B9", "bench")


# ------------------------------- the PC with the RTC4 -------------------------------
def pc(out, zb):
    """The tower on the bench under the cabinet, front to -y, rear (and the RTC4's bracket) to +y. Returns its ports."""
    tw = COMP.pc_tower("pc")
    s = CAT.SPEC["pc"]
    card = COMP.rtc4_card("rtc4")
    zc = s["slot_z0"] + s["card_slot"] * 20.32
    # card frame -> PC frame: card y -> -y (its bracket's outside face against the rear panel's inside, card_y), card
    # z -> -x (away from the motherboard on the right wall), card x -> -z. Its lowest edge sits at card_x, 7.90 from
    # the motherboard's face as the PCI Express CEM seats it (dell_tower.py)
    cp = card.placed((tw.meta["card_x"], tw.meta["card_y"], zc + card.meta["xc"]), (0, 0, -1), (-1, 0, 0))
    org = (PC_X0, PC_Y0, zb)
    tw_w = tw.translated(org)
    cp_w = cp.translated(org)
    tn = out.item(tw_w, "PC with the RTC4: tower (Dell Pro Tower QCT1250)", "C1", "bench")
    cn = out.item(cp_w, "PC with the RTC4: SCANLAB RTC4 PCIe board", "L5b", "bench")
    out.contact(tn, cn, "the RTC4's bracket in its slot, screwed to the case")
    ports = dict(tw_w.ports)
    ports.update({f"rtc4_{k}": v for k, v in cp_w.ports.items()})
    return ports


# ------------------------------- the interlock station -------------------------------
def station(out, zb):
    """The interlock station on the bench's front right: an IDEC FB3W-413Z box on its back, cover up, its 200 mm
    length along world x. From the right: the E-stop on its yellow background label, the key switch, RESET and the
    EMISSION ON lamp, at IDEC's 36 mm centers, each turned so its contact blocks lie across the box (IDEC: on 36 mm
    centers the blocks fit one way only); the M20 gland in the right end's knockout. Box frame (idec.fb_box): y along
    the length -> world +x, x across -> world -y, z up."""
    from vendor.electronics import idec as IDEC                              # noqa: PLC0415
    s = CAT.SPEC["station_box"]
    bx = IDEC.fb_box(label_under=3)
    L, W = s["L"], s["W"]
    org = (STATION["x_right"] - L / 2, STATION["y_front"] + W / 2, zb)
    xd, nd = (0, -1, 0), (0, 0, 1)
    box_names = out.item(bx.placed(org, xd, nd), "Safety relay box: interlock station, IDEC FB3W-413Z", "S1", "safety")
    top = s["H"]
    devs = [(PD.pilot_light("red"), "EMISSION ON lamp (red), IDEC HW1P-1FQD-R-24V"),
            (PD.push_button("blue"), "RESET push button (blue), IDEC HW1B-M1F10-S"),
            (PD.key_switch(), "Key switch, 2 position, IDEC HW1K-2PB11"),
            (PD.estop(), "E-stop, 40 mm mushroom (3 NC), IDEC XW1E-BV403M-R")]
    for y, (it, nm) in zip(bx.meta["holes_y"], devs):
        names = out.item(it.placed((org[0] + y, org[1], org[2] + top), (1, 0, 0), (0, 0, 1)), nm, "S1", "safety")
        out.contact(names, box_names, "22 mm operator in its cover hole, its locking ring on the cover's back")
    g = CON.cable_gland("M20", (5.0, 13.0), wall_t=s["wall"])
    gp = g.placed((org[0] + L / 2, org[1], org[2] + s["ko_z"]), (0, 1, 0), (1, 0, 0))
    out.contact(out.item(gp, "Station gland M20 (right end's knockout)", "S1", "safety"), box_names,
                "gland in the knockout, its nut inside")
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
def stack(out, M, state, parts=None):
    """The stack light (PATLITE LR4, direct mount) on a 3 mm aluminum plate bolted to the back-right post's top (where
    the model had its emission lamp), set out behind the post so its cable drops straight down past it."""
    xc, yc = M.P["deck_c"]
    x = xc + 260.0
    y = yc + M.P["rail_dy"]
    z_top = M.P["lens_ffl"] + M.P["dz_cube"] + 90.0 + 15.0 + 10.0
    up = _bb(parts or [], "Gantry uprights")
    if up is not None:                 # #363's merge: #362's posts stand 20 mm taller; the plate sits on their top
        z_top = up.zmax
    xs, ys = x + 45.0, y                            # the light's axis, 45 out from the post's center (+x), clear
    plate = G.box(x - 15.0, xs + 25.0, y - 25.0, y + 25.0, z_top, z_top + 3.0)   # of the cables rising behind it
    sp = CAT.SPEC["stack_light"]
    holes = [G.cyl(2.0, (xs + dx, ys + dy, z_top - 1.0), "z", 5.0) for dx, dy in sp["studs"]]
    holes.append(G.cyl(6.0, (xs, ys, z_top - 1.0), "z", 5.0))
    holes += [G.cyl(3.3, (x, y, z_top - 1.0), "z", 5.0)]                   # the M6 into the post's core
    it = PD.stack_light()
    pl = it.placed((xs, ys, z_top + 3.0), (1, 0, 0), (0, 0, 1))
    names = out.item(pl, "Emission lamp: PATLITE LR4-302WJNW-RYG (red EMISSION, amber ARMED, green READY)", "S1",
                     "safety")
    out.shape(G.cut_all(plate, holes), "Emission lamp: stack-light plate, 3 mm 6061 (this model)", "#c3c9cf", "S1",
              "safety")
    out.contact(names, "Emission lamp: stack-light plate, 3 mm 6061 (this model)", "the light's studs through its plate")
    return dict(cable=pl.ports["cable"], z_top=z_top, x=xs, y=ys)


# ------------------------------- the harnesses -------------------------------
def harnesses(out, M, state, parts, c, gl, pcp, head, stk, stn, fanp):
    """Every cable outside the cabinet, routed past the parts already on the bench (see the module's notes)."""
    zb = M.P["bench_z"]

    def plug(kind, port, axis, key, name, pid, hw=None):
        """A plug on a receptacle port; returns its cable-exit port."""
        if kind in ("A", "B", "E"):
            it = CON.dsub_plug(kind, cable_d=CABLE[key]["d"], hw=hw)
        elif kind == "rj45":
            it = CON.rj45_plug(CABLE[key]["d"])
        elif kind == "c13":
            it = CON.iec_c13_plug(CABLE[key]["d"])
        else:
            raise ValueError(kind)
        pl = _plug_place(it, port, axis)
        out.plugs.append(dict(names=out.item(pl, name, pid), port=port, name=name, key=key))
        return pl.ports["cable"]

    # #364: the head's sockets face -x on its entrance face, in a column at y -0.9 (DIGITAL_IN over POWER IN), and its
    # push-ins stand on its top face (child 2's hand-off 7). Both cables leave their plugs along -x, rise beside the
    # input stack (clear of the collimator, the fiber's drop and MON4's cage) and run back over the gantry at the
    # heights they had, then down behind the back-right post as before. The head's keep-out takes the plugs and hoses.
    ko = next((p.name for p in parts if p.name.startswith("Keep-out: the head's mating plugs")), None)
    # -- the XY2-100 cable: RTC4 SCAN HEAD -> up behind the back-right post -> back over the gantry -> down beside
    #    the input stack -> in along +x to DIGITAL_IN
    a = plug("B", pcp["rtc4_scan_head"], (1, 0, 0), "xy2", "XY2-100 plug at the RTC4 (DB-25)", "L7")
    b = plug("B", head["db25"], (0, 0, 1), "xy2", "XY2-100 plug at the head (DB-25)", "L7")
    if ko:
        out.contact(out.plugs[-1]["names"], ko, "the plug on DIGITAL_IN, in the head's keep-out for it")
    yb, zh = b[0][1], b[0][2]
    xh = b[0][0] - CABLE["xy2"]["r_min"] - 2.0            # the riser: the bend out of the plug at its full radius
    ztop = head["top"] + 113.0
    cable(out, "xy2", a, b, [(a[0][0], 420.0, a[0][2]), (a[0][0], 420.0, 20.0), (244.0, 420.0, 20.0),
                             (244.0, 224.0, 20.0), (244.0, 224.0, ztop), (xh, 224.0, ztop), (xh, yb, ztop),
                             (xh, yb, zh)], ends=("RTC4 SCAN HEAD", "head DIGITAL IN"))
    # -- the +-15 V cable: cabinet -> up behind the post -> back over the gantry -> down beside the input stack ->
    #    in along +x under the head plate's top flange (its 9 mm bridge over the plug's slot) to POWER IN
    b = plug("E", head["db9"], (0, 0, 1), "pm15", "+-15 V plug at the head (DB-9)", "L6")
    if ko:
        out.contact(out.plugs[-1]["names"], ko, "the plug on POWER IN, in the head's keep-out for it")
    z9 = b[0][2]
    x9 = b[0][0] - 115.0                   # straight out past the flange's -x edge (#364: 23 mm further, with head_flange
                                           # 60 -> 83), then up at R 60
    g = gl["pm15"][0]
    cable(out, "pm15", gl["pm15"], b, [(g[0], g[1], 50.0), (260.0, 212.0, 50.0),     # #363: at z 50, over the exhaust
                                       (260.0, 212.0, ztop + 15.0), (x9, 212.0, ztop + 15.0),   # tee (FT-1V's to 33.6)
                                       (x9, yb, ztop + 15.0), (x9, yb, z9)],
          ends=("cabinet, HDR-150-15 pair", "head POWER IN"))
    # -- the head's hoses (#364): off the push-ins over the head's top along +x, forward past the front beam's right
    #    end, down past the right front post, under the bench to the chiller and the air supply. Nested: the hose
    #    farthest +y turns farthest +x, so none crosses another; the air hose rises 32 mm first and runs above the two
    for k, f in enumerate(head["fit"]):
        (px, py, pz), d = f
        xk, yk = 298.0 - 9.0 * k, -263.0
        r = CABLE["hose"]["r_min"]
        zr = pz + r + 2.0 if d[2] > 0.5 else pz          # the air push-in faces up
        way = ([(px, py, zr)] if d[2] > 0.5 else []) + [(xk, py, zr), (xk, yk, zr), (xk, yk, -150.0),
                                                         (xk, -385.0, -150.0)]
        nm = f"Head {('cooling water in', 'cooling water out', 'purge air')[k]} hose, Ø6 PU (L7)"
        cable(out, "hose", f, None, way, name=nm, free_end=(xk, -385.0, zb - 60.0))
        if ko:
            out.contact(nm, ko, "the hose on its push-in, in the head's keep-out for it")
    # -- laser control: RTC4 LASER (DE-9) -> the laser's control socket (DB-25, front panel, position est.)
    a = plug("E", pcp["rtc4_laser"], (1, 0, 0), "laser", "Laser control plug at the RTC4 (DE-9, slim hood)", "L7",
             hw=30.8)
    out.contact(out.plugs[-1]["names"], [n for p in out.plugs if "XY2-100 plug at the RTC4" in p["name"]
                                         for n in p["names"]],
                "the RTC4's two D-sub hoods side by side on its bracket (a slim DE-9 hood, 30.8 wide, is needed)")
    lz = zb + 112.6
    lport = ((-350.0, 290.0, lz), (1.0, 0.0, 0.0))
    b = plug("B", lport, (0, 1, 0), "laser", "Laser control plug at the laser (DB-25, socket position est.)", "L7")
    cable(out, "laser", a, b, [(a[0][0], 445.0, a[0][2]), (380.0, 445.0, -100.0), (-220.0, 445.0, -100.0),
                               (-220.0, 290.0, lz)], ends=("RTC4 LASER", "laser control"))
    # -- the PC's mains cord, off the bench's back edge to the outlet (#409: the 36 in. bench's back edge is at
    #    y 554.4, so both cords drop 25 mm behind it; they dropped at y 450-455 behind the 790 mm slab)
    y_drop = M.FIX.BENCH["y0"] + M.FIX.BENCH["D"] + 25.0
    a = plug("c13", pcp["iec"], (1, 0, 0), "mains_pc", "PC mains plug (IEC C13)", "C1")
    cable(out, "mains_pc", a, None, [(a[0][0], y_drop, a[0][2])], free_end=(a[0][0], y_drop, zb - 80.0),
          ends=("PC inlet", "wall outlet"))
    # -- the cabinet's mains cord
    # (#408: straight out along +y at the gland's x, behind the table's right leg; #409: on to 25 mm behind the
    #  606987BL's back edge, y_drop, and down to the outlet)
    gm = gl["mains"][0]
    cable(out, "mains_cab", gl["mains"], None, [(gm[0], gm[1], 40.0), (gm[0], y_drop, 40.0)],
          free_end=(gm[0], y_drop, zb - 80.0), ends=("cabinet Q1", "wall outlet"))
    if c["pi"]:
        a = plug("rj45", pcp["eth"], (1, 0, 0), "eth", "Ethernet plug at the PC", "C2")
        g = gl["eth"][0]
        cable(out, "eth", a, gl["eth"], [(a[0][0], a[0][1] + 36.0, a[0][2]), (g[0], g[1], 40.0)],
              ends=("PC Ethernet", "Pi node"))
    if c["safety"]:
        # out of the station's right end, back along the bench past the table's leg plates (STATION_X; #408 x #409:
        # it ran along the old bench's edge at x 635.5, where the left leg's foot now is), up behind the right leg's
        # plate and across to the gland under the rails, room for both 45 mm bends
        so = stn["out"][0]
        xr = max(so[0] + CABLE["station"]["r_min"] * 1.05, STATION_X)
        cable(out, "station", stn["out"], gl["station"], [(xr, so[1], so[2]), (xr, 375.0, so[2]), (xr, 375.0, 60.0),
                                                          (gl["station"][0][0], gl["station"][0][1], 60.0)],
              ends=("interlock station", "cabinet terminals"))
        sp = stk["cable"][0]
        g = gl["stack"][0]
        cable(out, "stack", stk["cable"], gl["stack"], [(sp[0], sp[1], 40.0), (345.0, sp[1], 40.0),     # #363: past
                                                        (345.0, sp[1], -100.0), (g[0], g[1], -100.0)],  # exhaust line 1
              ends=("stack light", "cabinet terminals"))
        ip = ((-350.0, 345.0, lz), (1.0, 0.0, 0.0))
        b = plug("E", ip, (0, 1, 0), "interlock", "Laser INTERLOCK plug (DB-9 est.; the EOS unit's connector is to "
                 "be mapped on arrival)", "S1")
        g = gl["interlock"][0]
        # #363's merge: at z -60 as before, under the cables at the cabinet's glands (above it, it crossed the
        # well-block cable's riser at (485, 310)), then up over #351's AO 3000 and its handle at z 25, under nothing
        cable(out, "interlock", gl["interlock"], b, [(g[0], g[1], -60.0), (120.0, g[1], -60.0), (30.0, g[1], 25.0),
                                                     (-200.0, g[1], 25.0), (-200.0, 345.0, lz)],
              ends=("G9SE 13-14, 23-24", "laser"))
    if c["heat"]:
        tb = _bb(parts, "Lead terminal block")
        if tb is not None:
            zc = (tb.zmin + tb.zmax) / 2
            st = (((tb.xmin + tb.xmax) / 2, tb.ymin, zc), (0.0, -1.0, 0.0))
            g = gl["heater"][0]
            # out under the box's front rail, along the bench front to past the base frame's right posts (the
            # bend's corner clears them), back past the HEPA and up behind the PC to the cabinet
            y1 = min(-113.0, st[0][1] - 67.0)       # the first turn square (FT-0's block sits 6 further forward:
            cable(out, "heater", st, gl["heater"], [(st[0][0], y1, zc),       # turning back it bent at 64 of 66 mm)
                                                    (st[0][0] + 80.0, y1, -235.0),
                                                    (350.0, -113.0, -235.0), (350.0, 230.0, -235.0),   # #363: x 350,
                                                    (350.0, 230.0, -75.0), (g[0], g[1], -75.0)],      # past the HEPA
                                                    # (FT-1V's sits 15 mm further +x: its bail clips to x 336)
                  ends=("lead terminal block", "cabinet: SSRs, MCC 134, SOLO"))
            tbn = next(p.name for p in parts if p.name.startswith("Lead terminal block"))
            out.contact(CABLE["heater"]["what"], tbn, "the harness's plug in the lead terminal block: on the rod-end "
                        "block it rides the stage's 20 mm stroke on the harness's slack (5 %, about 59 mm)")
        gb = _bb(parts, "IP68 cable glands M16")
        if gb is not None and state in ("FT-0", "FT-1"):
            gx = M.P["lead_x"]
            st = out.wb_port if getattr(out, "wb_port", None) else ((gx, gb.ymax + 11.0, -10.0), (0.0, 1.0, 0.0))
            g = gl["block"][0]
            # #363's merge: turn along the AO 3000's front edge (its handle from y 300), climb over the PTFE sample
            # line and the exhaust tee, and rise into the cabinet's gland (each bend at the cable's 66 mm)
            cable(out, "heater", st, gl["block"], [(gx, 290.5, -10.0), (130.0, 290.5, -10.0), (240.0, 290.5, 35.0),
                                                   (g[0], g[1], 35.0)],
                  name="Well-block heater and TC cable, back-wall gland to the cabinet (H2)",
                  ends=("back-wall gland", "cabinet"))
    if fanp is not None:
        f = fanp["leads"]
        g = gl["fan"][0]
        cable(out, "fan", f, gl["fan"], [(f[0][0] + 60.0, f[0][1] + 40.0, f[0][2]),     # #363: level, then up to
                                         (f[0][0] + 60.0, f[0][1] + 40.0, 45.0),        # z 45, over the exhaust
                                         (g[0], g[1], 45.0)],                           # tee and the PTFE line
              ends=("fan", "cabinet 24 V"))
    brick = getattr(out, "brick", None)
    if brick is not None:
        zaber_cords(out, parts, brick, zb)
    tc_extensions(out, parts, gl)


def zaber_cords(out, parts, brick, zb):
    """#364 (child 5's hand-off): the PS14S-48V37's two cords. The 48 V cord: motion-powder draws it from the X-VSR20A's
    terminal block down to the bench and 45 mm on along -x (y 237), and it goes on from there on the bench: along the
    back of the base frame, forward past its left end (between it and the laser), behind the brick and into its DC
    boot from +x. The AC cord: out of the C13 along -x, in front of the gas panel, off the bench's front edge and down
    to the outlet under the bench (not drawn; no outlet strip or mains entry is drawn on the bench)."""
    pw = next((p for p in parts if p.name.startswith("X-VSR20A power plug and 48 V cable")), None)
    dc, ac = brick.ports["dc"], brick.ports["ac"]
    if pw is not None:
        bb = pw.shape.BoundingBox()
        r48 = CABLE["zaber48"]["d"] / 2
        e = (bb.xmin, bb.ymax - r48, bb.zmin + r48)                     # its end, the cable lying on the bench
        # motion-powder's part: its MSTB plug (18.3 x 10.16 x 15, mp_zaber.MSTB_PLUG) and the cord from it
        mp_len = (pw.shape.Volume() - 18.3 * 10.16 * 15.0) / (math.pi * r48 ** 2)
        xl = -346.0                    # x -320.5 is the base frame's left foot, -372.4 the laser's right side
        yf = -230.0                    # behind the brick (to y -287), in front of the front posts' feet (from -183.3)
        xr = dc[0][0] + 49.0
        cable(out, "zaber48", (e, (-1.0, 0.0, 0.0)), dc,
                   [(xl, e[1], e[2]), (xl, yf, e[2]), (xr, yf, e[2]), (xr, dc[0][1], dc[0][2])],
                   name="Zaber 48 V cord, on from motion-powder's part to the PS14S-48V37's DC boot (C5)",
                   ends=("X-VSR20A terminal block (motion-powder's part)", "PS14S-48V37 DC boot"))
        out.cables[-1]["extra"] = mp_len
        out.cables[-1]["extra_what"] = f"motion-powder's first {mp_len:.0f} mm, from the terminal block"
        out.contact("Zaber 48 V cord, on from motion-powder's part to the PS14S-48V37's DC boot (C5)", pw.name,
                    "one cord: this part goes on from motion-powder's end")
        out.contact("Zaber 48 V cord, on from motion-powder's part to the PS14S-48V37's DC boot (C5)",
                    [n for n in DEV_OF if DEV_OF[n] == "Zaber PS14S-48V37 supply (C5)"], "the cord leaves its DC boot")
    xa = ac[0][0] - CABLE["zaber_ac"]["r_min"] - 3.0
    cable(out, "zaber_ac", ac, None, [(xa, ac[0][1], ac[0][2]), (xa, -400.0, ac[0][2])],
          name="Zaber AC cord, IEC C13 to NEMA 5-15P (C5)", free_end=(xa, -400.0, zb - 100.0),
          ends=("PS14S-48V37 C14 inlet", "outlet under the bench"))
    out.contact("Zaber AC cord, IEC C13 to NEMA 5-15P (C5)",
                [n for n in DEV_OF if DEV_OF[n] == "Zaber PS14S-48V37 supply (C5)"], "the cord leaves its C13 plug")


def tc_extensions(out, parts, gl):
    """#364 (child 7's hand-off 3): an IM-K-F socket on each patch thermocouple's IM-K-M plug, and a type K extension
    cable from each to the MCC 134 (ch0 the window ring's patch, ch1 the beam tube's). The plugs lie on the surface the
    window ring sits on, pins +x (mon_parts.patch_leads); each socket takes the pins, and its cable runs on +x along
    that surface past the box's edge, down at x 200 to z 90 and over the PC into its gland in the cabinet's bottom
    face."""
    tp = next((p for p in parts if p.name.startswith("Surface thermocouples' miniature plugs")), None)
    if tp is None:
        return
    sols = sorted(tp.shape.Solids(), key=lambda s: s.BoundingBox().center.y)
    groups = []                                                  # the two plugs, by y (25 apart)
    for s in sols:
        b = s.BoundingBox()
        if groups and abs(b.center.y - groups[-1][-1].BoundingBox().center.y) < 12.0:
            groups[-1].append(s)
        else:
            groups.append([s])
    pin_out = 10.1                                               # mon_parts.PLUG["pin"][0]: the pins past the body
    pi_term = out.pi_terminals if getattr(out, "pi_terminals", None) else None
    for k, (grp, ch) in enumerate(zip(groups, ("ch0", "ch1"))):  # the window ring's plug sits at the lower y
        bb = G.comp(grp).BoundingBox()
        face = (bb.xmax - pin_out, (bb.ymin + bb.ymax) / 2, (bb.zmin + bb.zmax) / 2)
        it = CON.mini_tc_socket()
        pl = it.placed(face, (0, 1, 0), (1, 0, 0))
        what = ("window ring" if ch == "ch0" else "beam tube")
        nm = f"Thermocouple socket, Labfacility IM-K-F, on the {what} patch's plug (MCC 134 {ch})"
        out.plugs.append(dict(names=out.item(pl, nm, "C7"), port=(face, (1.0, 0.0, 0.0)), name=nm,   # pulled off +x;
                              key="tc_ext"))                     # the IM-K-M under the face is its receptacle
        out.contact(out.plugs[-1]["names"], tp.name, "the socket on the plug's flat pins (slotted for them)")
        a = pl.ports["cable"]
        g = gl[f"tc_{ch}"]
        # down at x 200, between the box's +x wall (175.2) and the gantry's right diagonal (x 217-247; it falls toward
        # +y, to z 146 at y 33), and on at z 90: under the diagonal and the stand's tie bars (z 165), over the PC
        x1, zl = 200.0, 90.0
        cn = f"Type K extension cable, {what} patch to the MCC 134 {ch} (C7)"
        cable(out, "tc_ext", a, g, [(x1, a[0][1], a[0][2]), (x1, a[0][1], zl), (g[0][0], g[0][1], zl)], name=cn,
              ends=(f"IM-K-F on the {what} patch", f"MCC 134 {ch}"))
        if pi_term is not None:                # inside: up from the gland, along the ducts to the HAT's terminals
            out.cables[-1]["extra"] = sum(abs(p - q) for p, q in zip(g[0], pi_term))
            out.cables[-1]["extra_what"] = "inside the cabinet, gland to the MCC 134's terminals along the ducts"
        out.contact(cn, out.plugs[-1]["names"], "the cable leaves its socket")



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
        stk = stack(out, M, state, parts)
        stn = station(out, zb)
    fanp = fan(out, M, state, parts) if c["fan"] else None
    gb = _bb(parts, "IP68 cable glands M16")
    if gb is not None:
        L = M.levels(state)
        for gx, gz, what in ((-120.0, L["deck_top"] + 20.0, "spare"), (M.P["lead_x"], -10.0, "well-block leads")):
            th, cl = ("M20", (6.0, 13.0)) if what == "well-block leads" else ("M16", (4.0, 8.0))
            g = CON.cable_gland(th, cl, wall_t=M.P["box_t"]).placed((gx, gb.ymin, gz), (1, 0, 0), (0, 1, 0))
            out.item(g, f"IP68 cable glands {th}, back wall ({what})", "H3", "enclosure")
            if what == "well-block leads":
                out.wb_port = g.ports["out"]
    if c["zaber"]:
        br = SUP.desktop_brick("ps14s")
        # on the bench's front-left corner (#363's merge: behind the box's left end it stood in the AO 3000 and G-04,
        # which #351 put there), its DC cord along the base frame to the X-VSR20A's terminal block (est. place)
        out.brick = br.placed((-310.0, -352.0, zb), (1, 0, 0), (0, 0, 1))
        out.item(out.brick, "Zaber PS14S-48V37 supply (C5)", "C5", "bench")
    harnesses(out, M, state, parts, c, gl, pcp, head, stk, stn, fanp)
    LAST[state] = dict(cables=out.cables, notes=out.notes, contents=c)
    PLUGS[state] = out.plugs
    return keep + out.parts


# --------------------------------------------------------------------------------------------------
# Checks (#352): the power budget of every supply and of the mains branch, the cabinet's heat, each cable's length
# against the stock it is cut from or bought at, its bend radius against the maker's rule, the +-15 V drop at the head,
# and room to pull each plug.
# --------------------------------------------------------------------------------------------------
# supplies: rated output W, efficiency at the load (data sheet, 115 VAC), power factor at 115 VAC
SUPPLY = {
    "SDR-240-24": dict(V=24.0, A=10.0, eta=0.91, pf=0.99, src="Mean Well SDR-240 data sheet; 22.6 W loss at full load"),
    "HRP-600-24": dict(V=24.0, A=27.0, eta=0.85, pf=0.99, src="Mean Well HRP-600 data sheet and test report (115 VAC)"),
    "LRS-350-24": dict(V=24.0, A=14.6, eta=0.88, pf=0.55, src="Mean Well LRS-350 data sheet: 6.8 A at 115 VAC full load"),
    "HDR-150-15": dict(V=15.0, A=9.5, eta=0.89, pf=0.55, src="Mean Well HDR-150 data sheet (no PFC)"),
    "HDR-60-5": dict(V=5.0, A=6.5, eta=0.87, pf=0.5, src="Mean Well HDR-60 data sheet (no PFC)"),
    "DDR-30G-12": dict(V=12.0, A=2.5, eta=0.86, pf=None, src="Mean Well DDR-30 data sheet: from the 24 V bus"),
}
# DC loads: (supply, what, A, source). Currents are each part's maximum unless noted.
LOADS = [
    ("SDR-240-24", "G9SE-201 safety relay", 0.10, "Omron data sheet: 2.4 W max (est. from the series)", "safety"),
    ("SDR-240-24", "K3, K4 PLC-RSC relays (coils)", 2 * 0.009, "Phoenix 2966171: 9 mA at 24 V", "safety"),
    ("SDR-240-24", "PATLITE LR4, 3 tiers lit", 3 * 0.045, "PATLITE LR4 spec: 45 mA max per tier", "safety"),
    ("SDR-240-24", "EMISSION ON lamp (station)", 0.02, "22 mm LED pilot light, est.", "safety"),
    ("SDR-240-24", "K1, K2 contactor coils", 2 * 0.25, "WEG CWBS12 24 VDC coil, about 6 W (est.)", "heat"),
    ("SDR-240-24", "SOLO controllers (each 5 VA)", 0.21, "AutomationDirect SL4848-VR-D: 5 VA", "heat"),
    ("SDR-240-24", "CN708 (4 VA)", 0.17, "DwyerOmega CN700: 4 VA", "heat"),
    ("SDR-240-24", "SSR inputs", 0.03, "Crydom 1-DC: about 15 mA each", "heat"),
    ("SDR-240-24", "8 Pi output relays (coils)", 8 * 0.009, "Phoenix 2966171: 9 mA at 24 V", "pi"),
    ("SDR-240-24", "24DIA16 opto inputs", 0.20, "eletechsup: 16 x 8-20 mA inputs + board (est.)", "pi"),
    ("SDR-240-24", "ebm-papst 4414 F fan", 0.31, "ebm-papst 4414 F data sheet: 7.4 W", "fan"),
    ("SDR-240-24", "DDR-30G-12 input (vibration motor at full load)", 1.50, "Mean Well DDR-30: 1.5 A at 24 V", "zaber"),
    ("HDR-150-15", "scan head, one rail (peak)", 6.0, "hurrySCAN 20/30 data sheet: +-(15 + 1.5) V at up to 6 A", "always"),
    ("HDR-60-5", "Pi 5 with USB devices", 4.0, "Raspberry Pi: 5 A supply, 1.6 A to USB; 0.8 A typical bare", "pi"),
    ("HDR-60-5", "MCC 134 + MCC 128", 0.16, "MCC data sheets: 24 + 135 mA max", "pi"),
    ("HDR-60-5", "8 x MOS 5VTTL/24VDC, 5 V auxiliary supply", 8 * 0.009, "Weidmüller 8937920000: 9 mA max each",
     "pi"),
    ("DDR-30G-12", "hopper vibration motor (M3)", 1.0, "est.: no motor chosen yet", "zaber"),
]
HEATERS = {"d40": (6, 50.0), "t3": (8, 50.0)}     # by bed: cartridges and W each (parts.csv H1: 24 V 50 W)
HELD_W = {                # the heaters' load once the bed is at temperature (the warm-up runs them all on for 10-15 min)
    "t3": (86.8, "analysis/out/fea/thermal_t3.md: 24.1 + 62.7 W at the end of the first hour, as drawn"),
    "d40": (56.8, "analysis/out/fea/thermal.md: 56.8 W total, steady"),
}
PSU_NAME = {"hrp600": "HRP-600-24", "lrs350": "LRS-350-24"}
MAINS_V = 115.0
PC_A = 3.0              # Dell QCT1250, 180 W supply: 3 A max input (owner's manual)
ZABER_A = 2.5           # PS14S-48V37 (EDAC EA11701S): input current <= 2.5 A, the EA1170 series' max (Wall
                        # Industries' DTEA1170 data sheet), like the PC's nameplate maximum (was 1.9, est.)
COPPER = 0.0121         # ohm/m for 1.5 mm2 (the +-15 V cable's cores)
CAB_AREA = 2 * (24 * IN * 24 * IN + 2 * 24 * IN * 8 * IN) / 1e6      # m2, the cabinet's six faces (free on its stand)
K_STEEL = 5.5           # W/m2K, painted steel enclosure (IEC 60890's usual figure)
LAPP = {"xy2": 6, "pm15": 6, "laser": 6, "interlock": 6, "heater": 6, "station": 4, "stack": 4, "fan": 4, "eth": 4,
        "mains_pc": 4, "mains_cab": 4, "hose": 4, "zaber48": 4, "zaber_ac": 4, "tc_ext": 4}
# x OD, fixed installation (LAPP OELFLEX 110 / 110 CY; TIA)


def power_budget(c):
    flags = dict(always=True, safety=c["safety"], heat=c["heat"], pi=c["pi"], fan=c["fan"], zaber=c["zaber"])
    sup = {}
    for name, what, amps, src, flag in LOADS:
        if not flags[flag]:
            continue
        sup.setdefault(name, []).append(dict(what=what, A=round(amps, 3), src=src))
    if c["heat"]:
        n, w = HEATERS[c["bed"]]
        name = PSU_NAME[c["heater_psu"]]
        sup.setdefault(name, []).append(dict(what=f"{n} cartridge heaters, 24 V 50 W (all on)", A=round(n * w / 24.0, 2),
                                             src="parts.csv H1"))
    rows, ac, heat = [], [], 0.0
    for name, loads in sup.items():
        s = SUPPLY[name]
        n_units = 2 if name == "HDR-150-15" else 1
        amps = sum(x["A"] for x in loads)
        pout = amps * s["V"]
        pin = pout / s["eta"]
        rows.append(dict(supply=name, units=n_units, V=s["V"], rated_A=s["A"], load_A=round(amps, 2),
                         use=round(amps / s["A"], 2), loss_W=round(n_units * (pin - pout), 1), loads=loads,
                         src=s["src"]))
        heat += n_units * (pin - pout)
        if s["pf"]:                                     # the DC-DC converter draws from the 24 V bus instead
            ac.append((name, n_units * pin / (MAINS_V * s["pf"])))
    # the cabinet's other heat: SSRs (3.2 W at 9 A each), contactor coils, relays, the Pi, breakers and terminals
    other = (3.2 * c["zones"] if c["heat"] else 0) + (12.0 if c["heat"] else 0) + (10.0 if c["pi"] else 0) + 5.0
    heat += other
    mains = sum(a for _, a in ac) + PC_A + (ZABER_A if c["zaber"] else 0.0)
    dT = heat / (K_STEEL * CAB_AREA)
    held = heat                 # E2: with the heaters at their held load, the heater supply's loss and the SSRs' scale
    held_src, held_mains = "", mains
    if c["heat"]:
        n, w = HEATERS[c["bed"]]
        hw, held_src = HELD_W[c["bed"]]
        s = SUPPLY[PSU_NAME[c["heater_psu"]]]
        held -= (n * w - hw) * (1 / s["eta"] - 1) + 3.2 * c["zones"] * (1 - hw / (n * w))
        held_mains -= (n * w - hw) / s["eta"] / (MAINS_V * s["pf"])
    return dict(supplies=rows, mains_A=round(mains, 1), mains_parts=[(n, round(a, 2)) for n, a in ac] +
                [("PC (180 W supply, max input)", PC_A)] + ([("Zaber PS14S-48V37", ZABER_A)] if c["zaber"] else []),
                cabinet_W=round(heat, 0), cabinet_dT_K=round(dT, 1), other_W=round(other, 1),
                held_W=round(held, 0), held_dT_K=round(held / (K_STEEL * CAB_AREA), 1), held_src=held_src,
                held_mains_A=round(held_mains, 1))


def cable_table(state):
    rows = []
    for c in LAST[state]["cables"]:
        spec = CABLE[c["key"]]
        extra = c.get("extra", 0.0)                        # #364: a part drawn elsewhere, or the run inside the cabinet
        # 5 % slack and 150 mm at each end to terminate; a cord bought made up (fixed) needs only the slack
        need = (c["length"] + extra) * 1.05 + (0.0 if spec.get("fixed") else 300.0)
        stock = next((s for s in spec["stock"] if s >= need), None)
        lapp = LAPP.get(c["key"], 4) * c["d"]
        rows.append(dict(key=c["key"], name=c["name"], route_mm=round(c["length"]), need_mm=round(need),
                         extra_mm=round(extra), extra_what=c.get("extra_what", ""), fixed=bool(spec.get("fixed")),
                         stock_mm=stock, min_bend=round(c["min_bend"], 1), design_r=c["r_min"], maker_r=round(lapp, 1),
                         ok=bool(stock) and c["min_bend"] >= c["r_min"] - 0.05))
    return rows


ACCESS_NOTES = {   # why a plug the check flags is still usable, and what would clear it
    # "+-15 V plug at the head (DB-9)": cleared in #364's resume. It had 7.6 mm before MK-09's 9 mm bridge over the
    # POWER IN slot; the top flange is now 83 deep (head_flange, was 60), so the bridge sits 30.6 mm past the plug,
    # and a notch in the flange clears MK-22b. A 90-degree hood could not work: the XY2-100 plug sits 4.1 mm above the
    # flange over the same socket column, the rail 12.5 mm below, and the gussets 2.4 and 11.2 mm to either side.
}


def access(parts, plugs, clear=30.0):
    """Each plug's hood swept `clear` mm along its withdrawal direction: what else is in that space?"""
    import ft_checks as K                                                   # noqa: PLC0415
    cab = {c["name"] for st in LAST.values() for c in st["cables"]}
    rows = []
    for pg in plugs:
        own = set(pg["names"])
        shp = G.comp([p.shape for p in parts if p.name in own])
        bb = shp.BoundingBox()
        d = pg["port"][1]
        lo = [min(v, v + clear * k) for v, k in zip((bb.xmin, bb.ymin, bb.zmin), d)]
        hi = [max(v, v + clear * k) for v, k in zip((bb.xmax, bb.ymax, bb.zmax), d)]
        for k in range(3):          # 0.5 in across the pull: a neighbor touching the hood's side (the RTC4's two hoods,
            if abs(d[k]) < 1e-6:    # side by side on its bracket) doesn't stop it coming straight off
                lo[k], hi[k] = lo[k] + 0.5, hi[k] - 0.5
        env = G.box(lo[0], hi[0], lo[1], hi[1], lo[2], hi[2])
        pt = pg["port"][0]
        hits = []
        for p in parts:
            if p.name in own or p.name in cab:
                continue
            pb = p.shape.BoundingBox()
            if not (pb.xmin < hi[0] and pb.xmax > lo[0] and pb.ymin < hi[1] and pb.ymax > lo[1] and pb.zmin < hi[2]
                    and pb.zmax > lo[2]):
                continue
            if pb.xmin - 2 <= pt[0] <= pb.xmax + 2 and pb.ymin - 2 <= pt[1] <= pb.ymax + 2 and \
                    pb.zmin - 2 <= pt[2] <= pb.zmax + 2:
                continue                                                    # the receptacle's own device
            v = K.common_volume(env, p.shape)
            if v > 1.0:
                hits.append((p.name, round(v)))
        rows.append(dict(plug=pg["name"], clear_mm=clear, blocked_by=hits))
    return rows


def check():
    import ft_model as M                                                    # noqa: PLC0415
    OUT.mkdir(exist_ok=True)
    res = dict(states={}, notes=[])
    runs = [(s, None) for s in M.STATES] + [("FT-1", "d40")]
    for st, bed in runs:
        key = st if bed is None else f"{st} (bed {bed})"
        t0 = time.time()
        parts = M.build(st, bed=bed)
        L = LAST[st]
        c = L["contents"]
        pb = power_budget(c)
        cab = cable_table(st)
        plugs = PLUGS.get(st, [])
        acc = access(parts, plugs)
        pm = [r for r in cab if r["key"] == "pm15"]
        drop = [dict(cable=r["name"], m=round(r["need_mm"] / 1000, 2),
                     dV=round(6.0 * 2 * COPPER * r["need_mm"] / 1000, 2)) for r in pm]
        res["states"][key] = dict(contents=c, power=pb, cables=cab, access=acc, pm15_drop=drop, notes=L["notes"],
                                  devices=len({DEV_OF.get(p.name) for p in parts if DEV_OF.get(p.name)}))
        print(f"{key}: mains {pb['mains_A']} A, cabinet {pb['cabinet_W']:.0f} W (+{pb['cabinet_dT_K']} K), "
              f"{sum(not r['ok'] for r in cab)} cable issues, {sum(bool(a['blocked_by']) for a in acc)} plugs "
              f"blocked ({time.time() - t0:.0f} s)", flush=True)
    (OUT / "electrical.json").write_text(json.dumps(res, indent=1, default=str))
    write_md(res)
    print("wrote out/electrical.json, out/electrical.md")


def write_md(res):
    L = ["# Electrical checks (#352)", "",
         "Written by `python desktop-lpbf/fast-track/cad/ft_electrical.py check`. Currents at 115 VAC. The mains "
         "branch adds the PC's maximum input and the Zaber supply's; the laser has its own cord and is not counted. "
         "Cabinet temperature rise: its heat over 5.5 W/m2K on its six faces (IEC 60890's usual figure for painted "
         "steel, with no fan).", ""]
    for key, r in res["states"].items():
        p = r["power"]
        L += [f"## {key}", "",
              f"Mains: **{p['mains_A']} A** at 115 VAC ({', '.join(f'{n} {a} A' for n, a in p['mains_parts'])})" +
              (f", {p['held_mains_A']} A with the heaters held" if p.get("held_src") else "") +
              (" (over 12 A, the 80 % continuous limit of a 15 A branch: see the note at the end)"
               if p["mains_A"] > 12.0 else "") + ". "
              f"Cabinet: {p['cabinet_W']:.0f} W, **+{p['cabinet_dT_K']} K** over the room with every supply at "
              "the loads below" +
              (f" (every heater on, as in the warm-up); {p['held_W']:.0f} W, **+{p['held_dT_K']} K** with the "
               f"heaters at their held load ({p['held_src']})." if p.get("held_src") else "."), "",
              "| Supply | Units | Load | Rated | Use | Loss in the cabinet |", "|---|---|---|---|---|---|"]
        for s in p["supplies"]:
            L.append(f"| {s['supply']} | {s['units']} | {s['load_A']} A | {s['rated_A']} A | {s['use']:.0%} | "
                     f"{s['loss_W']} W |")
        L += ["", "| Cable | Route | Needed (+5 %, +2 x 150) | Stock | Min bend drawn | Design radius | Maker's rule |",
              "|---|---|---|---|---|---|---|"]
        for c in r["cables"]:
            flag = "" if c["ok"] else " **(check)**"
            L.append(f"| {c['name'][:70]}{flag} | {c['route_mm']} | {c['need_mm']} | "
                     f"{c['stock_mm'] or 'none long enough'} | {c['min_bend']} | {c['design_r']} | {c['maker_r']} |")
        notes = [c for c in r["cables"] if c.get("extra_mm") or c.get("fixed")]
        if notes:
            L += [""] + [f"- {c['name'][:70]}: " + ", ".join(
                ([f"{c['extra_mm']} mm more counted ({c['extra_what']})"] if c.get("extra_mm") else []) +
                (["a made-up cord: 5 % slack, no ends to terminate"] if c.get("fixed") else [])) + "."
                for c in notes]
        if r["pm15_drop"]:
            d = r["pm15_drop"][0]
            L += ["", f"+-15 V at 6 A over {d['m']} m of 1.5 mm2: **{d['dV']} V** drop each way (set the HDR-150-15s "
                      "up by that much; they adjust 13.5 to 18 V)."]
        blocked = [a for a in r["access"] if a["blocked_by"]]
        L += ["", f"Plugs with {r['access'][0]['clear_mm'] if r['access'] else 30:.0f} mm free to pull them: "
                  f"{len(r['access']) - len(blocked)} of {len(r['access'])}."]
        for a in blocked:
            L.append(f"- {a['plug']}: " + ", ".join(f"{n} ({v} mm3)" for n, v in a["blocked_by"]))
            if a["plug"] in ACCESS_NOTES:
                L.append(f"  {ACCESS_NOTES[a['plug']]}")
        L.append("")
    pk = {k: r["power"] for k, r in res["states"].items()}
    lrs, hrp = SUPPLY["LRS-350-24"], SUPPLY["HRP-600-24"]
    n, w = HEATERS["d40"]
    save = n * w / lrs["eta"] / (MAINS_V * lrs["pf"]) - n * w / hrp["eta"] / (MAINS_V * hrp["pf"])
    top = max(p["mains_A"] for p in pk.values())
    held = max(p.get("held_mains_A", p["mains_A"]) for p in pk.values())
    ok = top < 15.0 and held < 12.0
    L += ["## Mains: the 15 A branch (#364: the HRP-600-24 for the Ø40 bed too)", "",
          "With the LRS-350-24 on the Ø40 bed, FT-1V and FT-1 with the Ø40 bed peaked at 15.3 A in the warm-up (every "
          "heater on, the PC and the Zaber supply at their nameplate maximum input), past the 15 A breaker. The two ways "
          "out were a 20 A branch (NEMA 5-20) or the HRP-600-24 for the Ø40 bed as well. The HRP-600-24's power factor "
          f"is 0.99 against the LRS-350-24's 0.55 (it has no PFC), so it draws {save:.1f} A less for the same "
          f"{n * w:.0f} W. **Chosen: the HRP-600-24 in FT-1 (either bed) and FT-1V.** With it, every state's warm-up "
          f"peak is {'under' if top < 15.0 else 'not under'} 15 A (at most {top} A) and its held load "
          f"{'under' if held < 12.0 else 'not under'} 12 A (at most {held} A), 80 % of the breaker, NEC 210.20(A)'s "
          "limit for a continuous load (3 h or more; the warm-up lasts 10-15 min). "
          + ("So the machine stays on any standard 15 A, 120 V outlet (NEMA 5-15) with no facilities work at the bench, "
             "which a 20 A branch would need." if ok else "So a 20 A branch is still needed."), "",
          "| State | Heater supply | Warm-up peak | Held |", "|---|---|---|---|"]
    for k, r in res["states"].items():
        p, c = r["power"], r["contents"]
        L.append(f"| {k} | {PSU_NAME.get(c.get('heater_psu'), 'none')} | {p['mains_A']} A | "
                 f"{p.get('held_mains_A', p['mains_A'])} A |")
    L += ["", "FT-0 keeps the LRS-350-24: it has neither the Zaber supply nor the fan, and peaks at "
              f"{pk.get('FT-0', {}).get('mains_A', '?')} A. The HRP-600-24 is the one FT-1's T3 bed already has, at the same "
              "place on the back panel (side-mounted under rail C), so the cabinet's layout doesn't change.", ""]
    (OUT / "electrical.md").write_text("\n".join(L))


PLUGS = {}


# --------------------------------------------------------------------------------------------------
# Renders: each replaced part before (the envelope, ENABLED = False) and after, from the same camera, the rest of the
# machine faint behind; and the new parts (the cabinet open, the station, the PC's rear) after only.
# --------------------------------------------------------------------------------------------------
VIEWS = [   # (file, title, before: name prefixes, after: name prefixes, view direction from the focus)
    ("pc", "PC with the RTC4", ("PC with the RTC4",),
     ("PC with the RTC4", "XY2-100 plug at the RTC4", "Laser control plug at the RTC4", "Ethernet plug at the PC",
      "PC mains"), (0.9, 1.4, 0.7)),
    ("pm15", "The head's +-15 V supply: a box on the head plate before, two HDR-150-15 in the cabinet after",
     ("+-15 V supply for the head",), ("HDR-150-15, the head's", "+-15 V plug at the head", "+-15 V cable"),
     (-0.8, -1.4, 0.9)),
    ("station", "Interlock station: E-stop, key switch, RESET, EMISSION ON", ("Safety relay box", "E-stop", "Key switch"),
     ("Safety relay box: interlock", "E-stop", "Key switch", "RESET", "EMISSION ON", "Interlock-station", "Station gland"),
     (-0.6, -1.5, 1.2)),
    ("lamp", "Emission lamp: a red dome before, a PATLITE LR4 stack light on its plate after", ("Emission lamp",),
     ("Emission lamp",), (1.2, -1.3, 0.5)),
    ("fan", "120 mm fan: an ebm-papst 4414 F with its LZ30-4 guard and bracket (E7)", ("120 mm fan",),
     ("120 mm fan",), (0.6, 1.5, 0.5)),
    ("cables", "The head's cables: XY2-100, +-15 V, laser control, the hoses", ("Head cables and hoses",),
     ("XY2-100", "+-15 V cable", "+-15 V plug", "Head cooling", "Head purge", "Laser control"), (-1.0, -1.2, 0.9)),
    ("heater", "Heater and thermocouple harness, and the back-wall glands", ("Heater and TC cable", "IP68 cable glands"),
     ("Heater and thermocouple", "Well-block heater", "IP68 cable glands"), (1.0, 1.2, 0.6)),
]


def _sel(parts, prefixes):
    return [p for p in parts if p.name.startswith(tuple(prefixes))]


def _shot(R, parts, focus, dirn, size=(900, 700), faint=0.08, box=None):
    import numpy as np                                                      # noqa: PLC0415
    pl = R.plotter(size)
    fnames = {p.name for p in focus}
    R.add_parts(pl, [p for p in parts if p.name in fnames])
    ctx = [p for p in parts if p.name not in fnames]
    for p in ctx:
        m = R.tess(p.shape, 0.8, 0.5)
        if m is not None:
            pl.add_mesh(m, color=(0.78, 0.80, 0.83), opacity=faint, smooth_shading=True)
    lo, hi = np.array(box[0]), np.array(box[1])
    c = (lo + hi) / 2
    r = max(np.linalg.norm(hi - lo) / 2, 60.0)
    d = np.array(dirn, float)
    d /= np.linalg.norm(d)
    dist = r / np.tan(np.radians(30) / 2) * 1.1
    R.cam(pl, dict(pos=tuple(c + d * dist), focal=tuple(c), view_angle=30))
    return R.shot(pl)


def render(state="FT-1", only=None):
    """Before/after views (only: a set of names from VIEWS, "cabinet", "overview"; all by default)."""
    import numpy as np                                                      # noqa: PLC0415
    from PIL import Image                                                   # noqa: PLC0415

    import ft_model as M                                                    # noqa: PLC0415
    import ft_render as R                                                   # noqa: PLC0415
    global ENABLED
    IMG.mkdir(parents=True, exist_ok=True)
    ENABLED = False
    before = M.build(state)
    ENABLED = True
    after = M.build(state)
    made = []
    sfx = "" if state == "FT-1" else f"-{state.lower()}"         # FT-1's views keep the plain names

    def bbox_of(ps):
        bb = [p.shape.BoundingBox() for p in ps]
        return ((min(b.xmin for b in bb), min(b.ymin for b in bb), min(b.zmin for b in bb)),
                (max(b.xmax for b in bb), max(b.ymax for b in bb), max(b.zmax for b in bb)))

    want = (lambda n: only is None or n in only)
    for fn, title, bp, ap, dirn in VIEWS:
        if not want(fn):
            continue
        fb, fa = _sel(before, bp), _sel(after, ap)
        if not fa:
            continue
        box = bbox_of(fb + fa)
        ib = _shot(R, before, fb, dirn, box=box) if fb else None
        ia = _shot(R, after, fa, dirn, box=box)
        if ib is None:
            ib = np.full_like(ia, 247)
        b = Image.fromarray(R.caption(ib, "Before: the envelope", ""))
        a = Image.fromarray(R.caption(ia, "After: the parts as they are", ""))
        out = Image.new("RGB", (a.width + b.width, a.height), "white")
        out.paste(b, (0, 0))
        out.paste(a, (b.width, 0))
        Image.fromarray(R.caption(np.asarray(out), title, f"{state}; the rest of the machine faint")).save(
            IMG / f"{fn}{sfx}.png")
        made.append(fn + sfx)
        print("wrote", fn, flush=True)
    if want("cabinet"):
        # the new parts: the cabinet open, from the front; the cabinet's rails close up
        cab = _sel(after, ("Control cabinet",))[0].shape.BoundingBox()
        inside = [p for p in after if not p.name.startswith("Control cabinet") and
                  cab.xmin - 1 <= p.shape.BoundingBox().center.x <= cab.xmax + 1 and
                  cab.ymin - 1 <= p.shape.BoundingBox().center.y <= cab.ymax + 1 and
                  cab.zmin - 1 <= p.shape.BoundingBox().center.z <= cab.zmax + 1]
        door = [p for p in inside if "(door)" in p.name]
        panel = [p for p in inside if p not in door]
        box = ((cab.xmin, cab.ymin, cab.zmin), (cab.xmax, cab.ymax, cab.zmax))
        img = _shot(R, [p for p in after if not p.name.startswith("Control cabinet")], panel, (1.0, 0.0, 0.05),
                    size=(1200, 1100), faint=0.0, box=box)
        im = Image.fromarray(R.caption(img, "The control cabinet's back panel (door and body hidden)",
                       "rails A-D top to bottom: breakers and supplies; safety relay, relays, Pi node; contactors, SSRs, "
                       "terminals; mains and DC terminals, DDR-30G-12; the heater supply bottom left"))
        im.save(IMG / f"cabinet-panel{sfx}.png")
        made.append("cabinet-panel" + sfx)
        whole = _sel(after, ("Control cabinet", "Cabinet stand", "Cabinet gland")) + inside
        img = _shot(R, after, whole, (1.3, -1.0, 0.6), size=(1200, 900), box=bbox_of(whole))
        Image.fromarray(R.caption(img, "The control cabinet on its stand, beside the PC",
                                  "Saginaw SCE-24H2408LP; glands in its bottom face")).save(IMG / f"cabinet{sfx}.png")
        made.append("cabinet" + sfx)
        # E1: the cabinet exploded along its panel's normal (+x): the rails, the ducts, the devices, the door's controllers
        import dataclasses                                                      # noqa: PLC0415
        lift = [("(door)", 330.0), ("DIN rail", 60.0), ("Wiring duct", 110.0)]
        exp = [dataclasses.replace(p, shape=p.shape.translate(cq.Vector(
            next((d for k, d in lift if (k in p.name if k == "(door)" else p.name.startswith(k))), 190.0), 0.0, 0.0)))
            for p in inside if not p.name.startswith("Cabinet gland")]
        shell = _sel(after, ("Control cabinet", "Cabinet gland"))
        img = _shot(R, shell + exp, exp, (0.8, -1.0, 0.45), size=(1400, 1000), faint=0.10, box=bbox_of(shell + exp))
        Image.fromarray(R.caption(img, "The control cabinet exploded along its panel's normal (E1)",
                                  "the back panel (body faint); the DIN rails +60 mm; the ducts +110; the devices +190; "
                                  "the door's controllers +330")).save(IMG / f"cabinet-exploded{sfx}.png")
        made.append("cabinet-exploded" + sfx)
    if want("overview"):
        # the whole machine, the electrical parts in color and the rest faint
        elec = [p for p in after if p.name in DEV_OF or p.name in DEVICES or
                any(p.name == c["name"] for c in LAST[state]["cables"])]
        img = _shot(R, after, elec, (-1.2, -1.5, 0.9), size=(1500, 1000), faint=0.12, box=bbox_of(after))
        Image.fromarray(R.caption(img, f"{state}: the electrical parts and harnesses",
                                  "the rest of the machine faint")).save(IMG / f"overview-{state.lower()}.png")
        made.append(f"overview-{state.lower()}")
    return made


# Every reconstructed part alone, as the repo draws it (the makers' files absent) and, where the maker's CAD is
# cached, as the maker's file: (file stem, label, builder, grade with the maker's file, grade as committed)
def _library():
    from vendor.electronics import idec as IDEC                              # noqa: PLC0415
    return [
        ("cabinet", "Saginaw SCE-24H2408LP cabinet, door open", lambda: ENC.wall_cabinet(door_open_deg=100.0), "B", "B"),
        ("pc", "Dell Pro Tower QCT1250", lambda: COMP.pc_tower("pc"), "B/C", "B/C"),
        ("rtc4", "SCANLAB RTC4 PCIe", lambda: COMP.rtc4_card("rtc4"), "B/C", "B/C"),
        ("hrp600", "Mean Well HRP-600-24", lambda: SUP.enclosed_supply("hrp600"), "A", "B"),
        ("lrs350", "Mean Well LRS-350-24", lambda: SUP.enclosed_supply("lrs350"), "A", "B"),
        ("sdr240", "Mean Well SDR-240-24", lambda: SUP.din_supply("sdr240"), "A", "B"),
        ("hdr150", "Mean Well HDR-150-15", lambda: DIN.from_spec("hdr150_15"), "A", "B"),
        ("hdr60", "Mean Well HDR-60-5", lambda: DIN.from_spec("hdr60_5"), "A", "B"),
        ("ddr30", "Mean Well DDR-30G-12", lambda: DIN.from_spec("ddr30_12"), "A", "B"),
        ("ps14s", "Zaber PS14S-48V37 (EDAC EA11701S housing)", lambda: SUP.desktop_brick("ps14s"), "B", "B"),
        ("q1", "Eaton FAZ-C20-2-NA (Q1)", lambda: DIN.from_spec("breaker_2p"), "A", "B"),
        ("q2", "Eaton FAZ 1-pole (Q2-Q4)", lambda: DIN.from_spec("breaker_1p"), "B", "B"),
        ("g9se", "Omron G9SE-201", lambda: DIN.from_spec("g9se"), "B", "B"),
        ("relays", "Phoenix PLC-RSC-24DC/21 x 2, PLC-ATP BK end plates", lambda: DIN.relay_module(2), "B", "B"),
        ("mos", "Weidmüller MOS 5VTTL/24VDC x 8", lambda: DIN.mos_ttl(8), "B", "B"),
        ("contactor", "WEG CWBS12-33-30C03", lambda: DIN.weg_contactor(), "A", "B"),
        ("ssr", "Crydom D1D20 on HS201DR", lambda: DIN.ssr_heatsink(), "B", "B"),
        ("terms", "DN-T12-A and DN-G10 terminals", lambda: DIN.terminal_block(8, pe_every=4), "A", "B"),
        ("endstop", "DN-EB35 end bracket", lambda: DIN.end_stop(0.0), "A", "B"),
        ("rail", "DN-R35S1 DIN rail, 150 mm", lambda: DIN.din_rail(150.0), "B", "B"),
        ("duct", "Panduit G1X2LG6 duct, 150 mm", lambda: DIN.wire_duct(150.0), "B", "B"),
        ("pi", "Pi 5 + MCC 134 + MCC 128 on a Winford plate", lambda: COMP.pi_node(), "A/B", "B"),
        ("opto16", "eletechsup 24DIA16_R on a Phoenix UM 72 carrier", lambda: UM72.opto16(), "B", "B"),
        ("rs485", "Waveshare USB TO RS485 on a carrier", lambda: COMP.din_board("rs485"), "B", "B"),
        ("solo", "AutomationDirect SOLO SL4848-VR-D", lambda: PD.din_1_16_controller(key="solo"), "A", "B"),
        ("cn708", "DwyerOmega CN708", lambda: PD.din_1_16_controller(key="cn708"), "B", "B"),
        ("station", "IDEC FB3W-413Z", lambda: IDEC.fb_box(label_under=3), "B", "B"),
        ("estop", "IDEC XW1E-BV403M-R", lambda: IDEC.estop(), "A", "B"),
        ("key", "IDEC HW1K-2PB11", lambda: IDEC.key_switch(), "A", "B"),
        ("reset", "IDEC HW1B-M1F10-S", lambda: IDEC.push_button("blue"), "A", "B"),
        ("lamp", "IDEC HW1P-1FQD-R-24V", lambda: IDEC.pilot_light("red"), "A", "B"),
        ("stack", "PATLITE LR4-302WJNW-RYG", lambda: PD.stack_light(), "B", "B"),
        ("fan", "ebm-papst 4414 F", lambda: FAN.fan120(), "A", "B"),
        ("guard", "ebm-papst LZ30-4 guard", lambda: FAN.fan_guard(), "B", "B"),
        ("db25", "HARTING DB-25 hood, plug", lambda: CON.dsub_plug("B", cable_d=8.5), "B", "B"),
        ("de9", "HARTING DE-9 hood, plug", lambda: CON.dsub_plug("E", cable_d=7.5), "B", "B"),
        ("c13", "IEC C13 plug", lambda: CON.iec_c13_plug(), "B", "B"),
        ("rj45", "RJ45 plug", lambda: CON.rj45_plug(), "A", "A"),
        ("gland", "HUMMEL HSK-K M20 gland", lambda: CON.cable_gland("M20", (6.0, 12.0), wall_t=2.0), "B", "B"),
        ("imkf", "Labfacility IM-K-FS socket, type K", lambda: CON.mini_tc_socket(), "B", "B"),
    ]


def render_parts(cols=8, tile=(330, 300)):
    """img/electrical/parts-drawn.png (every part as the repo draws it, no makers' files) and parts-maker.png (the
    same with the makers' files from the cache, where there are any)."""
    import numpy as np                                                      # noqa: PLC0415
    from PIL import Image, ImageDraw, ImageFont                             # noqa: PLC0415

    import ft_model as M                                                    # noqa: PLC0415
    import ft_render as R                                                   # noqa: PLC0415
    from vendor.electronics import vendor_cad as VC                         # noqa: PLC0415
    IMG.mkdir(parents=True, exist_ok=True)
    lib = _library()
    made = []
    f1, f2 = ImageFont.truetype(R.FONT, 12), ImageFont.truetype(R.FONT, 11)
    for mode in ("drawn", "maker"):
        VC.ENABLED = mode == "maker"
        VC._MEM.clear()
        tiles = []
        for stem, label, fn, g_a, g_b in lib:
            it = fn()
            parts = [M.Part(f"{stem} {k}", sh, hexcol(c), "", "electrical", "") for k, (_, sh, c) in enumerate(it.bodies)]
            pl = R.plotter(tile)
            R.add_parts(pl, parts)
            bb = it.bbox()
            lo, hi = np.array((bb.xmin, bb.ymin, bb.zmin)), np.array((bb.xmax, bb.ymax, bb.zmax))
            c = (lo + hi) / 2
            r = max(np.linalg.norm(hi - lo) / 2, 10.0)
            d = np.array((1.0, -1.3, 0.9))
            d /= np.linalg.norm(d)
            R.cam(pl, dict(pos=tuple(c + d * r / np.tan(np.radians(30) / 2) * 1.05), focal=tuple(c), view_angle=30))
            img = Image.fromarray(R.shot(pl))
            src = it.meta.get("source") if mode == "maker" else None
            g = (g_a if src else g_b) if mode == "maker" else g_b
            dr = ImageDraw.Draw(img)
            dr.rectangle((0, tile[1] - 40, tile[0], tile[1]), fill=(38, 50, 66))
            dr.text((8, tile[1] - 37), label[:44], fill=(255, 255, 255), font=f1)   # DejaVu: the default bitmap font
            dr.text((8, tile[1] - 19), f"grade {g}" + (" (the maker's file)" if src else ""), fill=(190, 205, 220),
                    font=f2)                                                        # has no ü (Weidmüller)
            tiles.append(img)
            print(mode, stem, flush=True)
        rows = (len(tiles) + cols - 1) // cols
        sheet = Image.new("RGB", (cols * tile[0], rows * tile[1]), "white")
        for k, t in enumerate(tiles):
            sheet.paste(t, ((k % cols) * tile[0], (k // cols) * tile[1]))
        title = ("Every electrical part as the repo draws it (no makers' files)" if mode == "drawn" else
                 "The same parts with the makers' own CAD from the local cache (grade A where there is one)")
        Image.fromarray(R.caption(np.asarray(sheet), title, "desktop-lpbf/cad/vendor/electronics; grades as in "
                                  "FIDELITY.md")).save(IMG / f"parts-{mode}.png")
        made.append(f"parts-{mode}")
    VC.ENABLED = True
    VC._MEM.clear()
    return made


def step(state="FT-1"):
    """The state's electrical subassembly as one STEP, each part named and colored as in the model. It is built from
    the drawn models with the makers' cache switched off, because the makers' files may not be passed on: a STEP
    exported with them in would carry their solids (as would ft_model.py's own out/ft-*.step on a machine with the
    cache; build those with DAL_VENDOR_CAD=0 before committing them)."""
    import ft_model as M                                                    # noqa: PLC0415
    from vendor.electronics import vendor_cad as VC                         # noqa: PLC0415
    VC.ENABLED = False
    VC._MEM.clear()
    parts = M.build(state)
    cab = {c["name"] for c in LAST[state]["cables"]}
    mine = [p for p in parts if p.name in DEV_OF or p.name in cab or p.name in DEVICES]
    assert not any("[maker CAD]" in p.name for p in mine)
    OUT.mkdir(exist_ok=True)
    path = OUT / f"electrical-{state.lower()}.step"
    M.to_assembly(mine, f"electrical_{state.replace('-', '_')}").export(str(path))
    print(f"{state}: {len(mine)} electrical parts -> {path.relative_to(HERE.parents[2])} "
          f"({path.stat().st_size / 1e6:.1f} MB)")


# #408: the LRS-350 shelf's flat pattern, for SendCutSend (H2c). The shelf as cabinet() draws it, in its own frame:
# s along the supply (0 at u0 + 10), the leg under the supply 97 out from the panel, the upright leg 62 up from the
# under-leg's bottom face; every hole an M4 clearance (4.5). Cut file only: outline and holes, as fab/parts.py's
# export_dxf; the bend is given in SHELF_FLAT["bend"] and the parts list.
SHELF = dict(t=2.03, L=195.0, under=97.0, up=62.0, hole=4.5, r=2.03, k=0.44,      # 0.080 in. 5052-H32
             under_holes=[(s_, w_) for s_ in (22.5, 172.5) for w_ in (34.5, 84.5)],  # up into the supply's bottom
             up_holes=[(22.5, 14.5), (172.5, 14.5), (30.0, 50.0), (165.0, 50.0)])   # its side M4; M4 into the panel


def shelf_flat():
    """The shelf's flat pattern: outline, holes (x, y, d) and the bend line, y from the under-leg's free edge."""
    t, r, k = SHELF["t"], SHELF["r"], SHELF["k"]
    ba = math.pi / 2 * (r + k * t)                     # 90 deg bend allowance
    a = SHELF["under"] - (t + r)                       # the under-leg's flat part
    b = SHELF["up"] - (t + r)                          # the upright leg's flat part
    holes = [(s_, SHELF["under"] - w_, SHELF["hole"]) for s_, w_ in SHELF["under_holes"]]
    holes += [(s_, a + ba + (h_ - (t + r)), SHELF["hole"]) for s_, h_ in SHELF["up_holes"]]
    W = SHELF["L"]
    return dict(outline=[(0.0, 0.0), (W, 0.0), (W, a + ba + b), (0.0, a + ba + b)], holes=holes,
                bend=dict(y=a + ba / 2, angle=90.0, inside_r=r, k=k, allowance=round(ba, 3)), size=(W, a + ba + b))


def shelf_dxf(path=None):
    """Write the shelf's cut file (outline and holes, mm) to out/H2c-shelf.dxf."""
    import ezdxf
    f = shelf_flat()
    path = path or OUT / "H2c-shelf.dxf"
    doc = ezdxf.new("R2010")
    doc.units = ezdxf.units.MM
    msp = doc.modelspace()
    msp.add_lwpolyline(f["outline"], close=True)
    for x, y, d in f["holes"]:
        msp.add_circle((x, y), d / 2)
    doc.saveas(str(path))
    print(f"wrote {path}: {f['size'][0]:.1f} x {f['size'][1]:.2f} mm flat, {len(f['holes'])} holes, bend at y "
          f"{f['bend']['y']:.2f} (90 deg, inside R {f['bend']['inside_r']:g}, K {f['bend']['k']:g})")
    return path


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else "check"
    if cmd == "check":
        check()
    elif cmd == "render":                # render [STATE ...] [--only fan,overview,...]
        args = sys.argv[2:]
        only = None
        if "--only" in args:
            k = args.index("--only")
            only, args = set(args[k + 1].split(",")), args[:k] + args[k + 2:]
        for st in (args or ["FT-1"]):
            render(st, only)
    elif cmd == "parts":
        render_parts()
    elif cmd == "step":
        for st in (sys.argv[2:] or ["FT-1"]):
            step(st)
    elif cmd == "shelf-dxf":
        shelf_dxf()
    else:
        raise SystemExit(f"unknown command {cmd} (check, render, parts, step, shelf-dxf)")


if __name__ == "__main__":
    sys.modules["ft_electrical"] = sys.modules["__main__"]    # ft_model imports this module by name: one copy, one
    main()                                                    # ENABLED, one LAST
