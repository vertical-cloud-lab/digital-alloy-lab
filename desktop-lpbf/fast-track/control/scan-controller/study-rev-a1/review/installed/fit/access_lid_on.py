#!/usr/bin/env python3
"""Installed-fit review of the FT-1 scan controller (issue 551), check D: with the 1590D's lid on, what can a person
reach or see on the board? Writes access_lid_on.json and access_top_view.png next to this file.

    /tmp/cqenv/bin/python access_lid_on.py        # CadQuery 2.8 (Python 3.12), numpy, matplotlib; about 30 s

What it reads (nothing is written outside this folder and $FIT_SCRATCH, default /tmp/fitwork/D):
- ../../../../kicad/out/placement.json          part positions on the routed board (KiCad frame, mm)
- ../../../../kicad/out/scan-controller.step.zip the routed board's STEP: every part's solid, for heights and for
                                                 what blocks a line of sight
- ../../../../bring-up/CHECKLIST.md              which test points and LEDs the bench list names
- casting.json in this folder or at $FIT_CASTING, if check A wrote one with the same keys (the 1590D as measured
  from Hammond's drawing); otherwise the numbers in CASTING below.

Frames. KiCad: x right, y down, origin at the board's top-left corner. Box: origin at the box's outside bottom center,
+x along its length, connector wall at -y, +z up. box_x = x - 83.0; box_y = -55.12 + (100.0 - y); the board's bottom
is at z = 10.5 and its top at z = 12.1.

Line of sight. The board's parts are rasterized into a height map (0.2 mm cells, each solid's bounding box; the Pico
by the bounding box of each of its faces, since its model is one solid). A point is "visible" through the USB cutout
if a straight ray from it to some point of the cutout's outer rectangle passes the cutout's inner rectangle too and
stays above the height map all the way (its own part excluded). With the USB cable in, the plug's 11 x 8 mm overmold
is added as a block. "Reach" needs more than sight: a button is pressed and a pad is probed from above, so an opening
only counts if a tool can come down on the part at 30 degrees or more from the board.
"""
from __future__ import annotations

import json
import math
import os
import pathlib
import re
import zipfile

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
SC = HERE.parents[3]                                   # control/scan-controller
SCRATCH = pathlib.Path(os.environ.get("FIT_SCRATCH", "/tmp/fitwork/D"))
PLACEMENT = SC / "kicad" / "out" / "placement.json"
STEP_ZIP = SC / "kicad" / "out" / "scan-controller.step.zip"
CHECKLIST = SC / "bring-up" / "CHECKLIST.md"

Z_BOT, Z_TOP = 10.5, 12.1                              # board bottom and top, box frame
Z_STEP0 = 10.5                                         # box z = STEP z + 10.5 (the STEP's substrate starts at z = 0)
LIP_Z, LID_IN_Z, LID_TOP_Z = 50.1, 53.5, 56.0          # lid lip's lower edge, lid plate's inside face, lid's top
# (Hammond's drawing: the body is 52.0 tall, the lid's lip hangs 1.9 below the rim, its plate is 2.5 thick; the
# earlier enclosure model had 52.0 and 54.1)

# The 1590D as measured from the vector geometry of Hammond's dimensioned drawing
# (https://www.hammfg.com/files/parts/pdf/1590D.pdf); casting.json overrides these when it is there.
CASTING = dict(
    source="Hammond's dimensioned drawing 1590D.pdf: its dimensions and its vector geometry (long walls and bosses: "
           "the parent check's preliminary values; end walls: measured here from section B-B)",
    screws=[(-89.0, -55.0), (89.0, -55.0), (-89.0, 55.0), (89.0, 55.0), (0.0, -55.0), (0.0, 55.0)],
    boss_r_floor=4.94, boss_r_rim=3.22, floor_z=2.5, rim_z=54.1,
    in_half_w_floor=55.805, in_half_w_rim=57.50, out_half_w_rim=59.75, out_half_w_bottom=57.85,
    # end walls, from the drawing's side section (B-B): the inside face runs from 91.63 at the rim to 89.94 where the
    # floor fillet starts (89.87 carried down to the floor; the drawing's 178.86 "inside length" is the flat floor
    # between the fillets), the outside from 93.875 at the rim to 92.09 at z = 3.6 (91.96 carried down to z = 0)
    in_half_l_floor=89.87, in_half_l_rim=91.625, out_half_l_rim=93.875, out_half_l_bottom=91.96,
    lid_lip=(182.0, 111.24), lid_lip_wall=2.0, lid_plate=1.9,
)

USB = dict(y=29.38, z=14.3, w=12.0, h=9.0)             # the cutout in the right end wall (enclosure.json)
PLUG = dict(w=11.0, h=8.0)                             # micro-B overmold the enclosure README asks for (11 x 8 or less)
HOOD = dict(x0=1.3, x1=82.2, z0=4.0, z1=36.0, tab=10.0, depth=32.0, screws_x=(7.3, 41.75, 76.2), screw_z=41.0)
STUD = dict(x=-78.0, z=40.0)
LID_LABELS = [                                         # scan_enclosure.py build_box(): text, cap height, center (x, y)
    ("FT-1 SCAN CONTROLLER", 7.0, 0.0, 20.0),
    ("XY2-100   |   LASER GATE + 0-10 V   |   STATUS IN", 4.0, 0.0, 6.0),
    ("24 V DC, 4 W max", 4.0, 0.0, -6.0),
    ("BYU Vertical Cloud Lab  -  digital-alloy-lab issue 551", 3.2, 0.0, -20.0),
    ("CONNECTORS THIS SIDE", 3.2, 0.0, -44.0),
]

FUNCTION = {
    "SW2": "RESET button on the board: sets the gate-permit latch (needed after every power-up and every permit drop)",
    "J9": "2-pin header for a panel RESET button, in parallel with SW2",
    "JP1": "SERVICE shunt: the only state in which firmware may rewrite its limits (FW-8)",
    "JP2": "T_MAX shunt: dwell limit about 430 ms instead of about 100 ms",
    "J7": "AUX header: AUX1 layer marker, AUX2 LASERON copy, GND, GND (for the recorder; not fitted, DNP)",
    "J6": "2 x 5 header for the optional W5500 Ethernet module (not fitted, DNP)",
    "D4": "LED PWR (+5V), green", "D5": "LED GATE (GATE_FINAL, logic side), red", "D6": "LED ARMED (ARM), yellow",
    "D7": "LED HEAD (+3V3_H), green", "D8": "LED LASER (+5V_L), green", "D9": "LED GATE OUT (laser side), red",
    "D41": "LED IN1 (O2 OK input), green", "D42": "LED IN2 (sample valve input), green",
    "D43": "LED IN3 (SAFETY_OK input), green", "D60": "LED O2 + VALVE OK (permit P1), green",
    "D61": "LED HOST OK (permit P2), green", "D62": "LED PERMIT (latch), green",
}
PIN_PROBES = {"U56": "pin 6", "R67": "pin 1", "R51": "pin 2", "R52": "pin 2", "R53": "pin 2", "C60": "across",
              "C61": "across and pin 2", "U27": "pin 4"}          # CHECKLIST.md part B (unpowered, DMM)
# Parts the STEP has no solid for: PS1, PS2 (SIP-4, 11.6 x 6.0 x 10.16, the enclosure model's stand-in) and SW2
# (XKB TS-1187A-B-A-B, LCSC C318884: 5.1 x 5.1 mm body per JLC's listing; 1.5 mm tall is the series' usual height, est.)
NO_SOLID = {"PS1": 10.16, "PS2": 10.16, "SW2": 1.5}


def k2b(x, y):
    """KiCad x, y -> box x, y."""
    return x - 83.0, -55.12 + (100.0 - y)


def load_casting():
    c = dict(CASTING)
    for path in (HERE / "casting.json", pathlib.Path(os.environ.get("FIT_CASTING", "/nonexistent/casting.json"))):
        if path.exists():
            try:
                j = json.load(open(path))
                for k in c:
                    if k in j and k != "source":
                        c[k] = j[k]
                c["source"] = f"{path.name}: " + str(j.get("source", CASTING["source"]))
            except Exception as e:  # noqa: BLE001
                c["source"] += f" ({path.name} not read: {e.__class__.__name__})"
            break
    return c


def boss_r(c, z):
    """A lid-screw boss's radius at height z: a cone from the floor to the rim (drawing)."""
    f = min(max((z - c["floor_z"]) / (c["rim_z"] - c["floor_z"]), 0.0), 1.0)
    return c["boss_r_floor"] + f * (c["boss_r_rim"] - c["boss_r_floor"])


def wall(c, key_lo, key_hi, z, z_lo, z_hi):
    return c[key_lo] + (c[key_hi] - c[key_lo]) * (z - z_lo) / (z_hi - z_lo)


def in_half_w(c, z):
    return wall(c, "in_half_w_floor", "in_half_w_rim", z, c["floor_z"], c["rim_z"])


def out_half_w(c, z):
    return wall(c, "out_half_w_bottom", "out_half_w_rim", z, 0.0, c["rim_z"])


def in_half_l(c, z):
    return wall(c, "in_half_l_floor", "in_half_l_rim", z, c["floor_z"], c["rim_z"])


def out_half_l(c, z):
    return wall(c, "out_half_l_bottom", "out_half_l_rim", z, 0.0, c["rim_z"])


# ---------------------------------------------------------------------------------------------------------------------
# The routed board's solids
# ---------------------------------------------------------------------------------------------------------------------
def board_solids():
    """{name: [[xmin, ymin, zmin, xmax, ymax, zmax], ...]} in the STEP's frame (x = KiCad x, y = -KiCad y, z = 0 at
    the board's bottom), one box per solid; the Pico (one solid) by its faces. Cached in SCRATCH."""
    cache = SCRATCH / "board_solids.json"
    if cache.exists() and cache.stat().st_mtime > STEP_ZIP.stat().st_mtime:
        return json.load(open(cache))
    import cadquery as cq                                           # noqa: PLC0415
    step = SCRATCH / "step" / "scan-controller.step"
    if not step.exists() or step.stat().st_mtime < STEP_ZIP.stat().st_mtime:
        step.parent.mkdir(parents=True, exist_ok=True)
        with zipfile.ZipFile(STEP_ZIP) as zf:
            zf.extract("scan-controller.step", step.parent)
    asm = cq.Assembly.importStep(str(step))
    out = {}
    for ch in asm.children:
        s = ch.toCompound()
        if s is None:
            out[ch.name] = []
            continue
        shapes = s.Faces() if "Pico" in ch.name else s.Solids()
        rows = []
        for so in shapes:
            b = so.BoundingBox()
            rows.append([round(v, 3) for v in (b.xmin, b.ymin, b.zmin, b.xmax, b.ymax, b.zmax)])
        out[ch.name] = rows
    SCRATCH.mkdir(parents=True, exist_ok=True)
    json.dump(out, open(cache, "w"))
    return out


class HeightMap:
    """Top height (box z) of whatever stands on the board, on a 0.2 mm grid in KiCad x, y; and which part it is."""
    RES = 0.2

    def __init__(self, w=166.0, h=100.0):
        self.nx, self.ny = int(round(w / self.RES)), int(round(h / self.RES))
        self.z = np.full((self.ny, self.nx), Z_TOP)
        self.owner = np.zeros((self.ny, self.nx), dtype=np.int32)
        self.names = ["PCB"]

    def add(self, name, x0, y0, x1, y1, ztop):
        if name not in self.names:
            self.names.append(name)
        k = self.names.index(name)
        i0, i1 = max(int(math.floor(x0 / self.RES)), 0), min(int(math.ceil(x1 / self.RES)), self.nx)
        j0, j1 = max(int(math.floor(y0 / self.RES)), 0), min(int(math.ceil(y1 / self.RES)), self.ny)
        if i1 <= i0 or j1 <= j0:
            return
        blk = self.z[j0:j1, i0:i1]
        m = ztop > blk
        blk[m] = ztop
        self.owner[j0:j1, i0:i1][m] = k

    def sample(self, xk, yk):
        """Height and owner at KiCad x, y (arrays); off the board: -inf (nothing there)."""
        i = np.floor(xk / self.RES).astype(int)
        j = np.floor(yk / self.RES).astype(int)
        ok = (i >= 0) & (i < self.nx) & (j >= 0) & (j < self.ny)
        z = np.full(xk.shape, -np.inf)
        o = np.zeros(xk.shape, dtype=np.int32)
        z[ok] = self.z[j[ok], i[ok]]
        o[ok] = self.owner[j[ok], i[ok]]
        return z, o


def build_heightmap(solids, parts):
    hm = HeightMap()
    tops = {}
    for name, rows in solids.items():
        if name.startswith("=>"):                                  # the substrate and KiCad's copper
            continue
        for r in rows:
            if r[5] <= 1.7:                                         # below or at the board's top
                continue
            hm.add("A1" if "Pico" in name else name, r[0], -r[4], r[3], -r[1], r[5] + Z_STEP0)
        if rows:
            tops["A1" if "Pico" in name else name] = max(r[5] for r in rows) + Z_STEP0
    for ref, h in NO_SOLID.items():                                 # stand-ins at the courtyard's center
        bb = parts[ref]["bbox"]
        cx, cy = (bb[0] + bb[2]) / 2, (bb[1] + bb[3]) / 2
        if ref.startswith("PS"):
            w, d = (6.0, 11.6) if (bb[3] - bb[1]) > (bb[2] - bb[0]) else (11.6, 6.0)
        else:
            w, d = 5.1, 5.1
        hm.add(ref, cx - w / 2, cy - d / 2, cx + w / 2, cy + d / 2, Z_TOP + h)
        tops[ref] = Z_TOP + h
    return hm, tops


# ---------------------------------------------------------------------------------------------------------------------
# Line of sight through the USB cutout
# ---------------------------------------------------------------------------------------------------------------------
def usb_sight(hm, c, xk, yk, z, own, cable_in, tool_r=0.0):
    """Fraction of the cutout's outer rectangle from which the point (KiCad xk, yk at box height z) can be seen, the
    elevation range of the clear rays (degrees above the board plane), and the part that blocks most of the rest."""
    x_in, x_out = in_half_l(c, USB["z"]), out_half_l(c, USB["z"])
    ys = np.arange(USB["y"] - USB["w"] / 2 + 0.25, USB["y"] + USB["w"] / 2, 0.5)
    zs = np.arange(USB["z"] - USB["h"] / 2 + 0.25, USB["z"] + USB["h"] / 2, 0.5)
    Y, Z = np.meshgrid(ys, zs)
    A = np.c_[np.full(Y.size, x_out), Y.ravel(), Z.ravel()]         # aperture points, box frame
    xb, yb = k2b(xk, yk)
    T = np.array([xb, yb, z + 0.05])
    n = int(np.hypot(*(A[:, :2] - T[:2]).T).max() / 0.2) + 2
    t = np.linspace(0.0, 1.0, n)[None, :, None]
    P = T[None, None, :] + t * (A[:, None, :] - T[None, None, :])  # rays x steps x 3
    px, py, pz = P[..., 0], P[..., 1], P[..., 2]
    kx, ky = px + 83.0, 100.0 - (py + 55.12)
    h, o = hm.sample(kx, ky)
    own_k = [hm.names.index(r) for r in own if r in hm.names]
    mine = np.isin(o, own_k) if own_k else np.zeros(o.shape, bool)
    near = np.hypot(px - T[0], py - T[1]) < 0.6                     # the first 0.6 mm: the point's own surface
    hit = (pz - tool_r < h) & ~mine & ~near
    # the wall: the ray must be inside the cutout wherever it is in the wall's thickness
    in_wall = (px >= x_in) & (px <= x_out)
    outside = (np.abs(py - USB["y"]) > USB["w"] / 2 - tool_r) | (np.abs(pz - USB["z"]) > USB["h"] / 2 - tool_r)
    wall_hit = in_wall & outside
    plug_hit = np.zeros_like(hit)
    if cable_in:                                                    # overmold from the receptacle's face outward
        zc = Z_TOP + 2.4                                            # receptacle axis (STEP: shell 13.4 to 15.5)
        plug_hit = (px >= 83.0) & (np.abs(py - USB["y"]) <= PLUG["w"] / 2) & (np.abs(pz - zc) <= PLUG["h"] / 2)
    blocked = hit.any(1) | wall_hit.any(1) | plug_hit.any(1)
    clear = ~blocked
    dist = np.hypot(A[:, 0] - T[0], A[:, 1] - T[1])
    elev = np.degrees(np.arctan2(A[:, 2] - T[2], dist))
    blockers = {}
    first = np.argmax(hit, axis=1)
    for i in np.nonzero(hit.any(1))[0]:
        nm = hm.names[o[i, first[i]]]
        blockers[nm] = blockers.get(nm, 0) + 1
    top = sorted(blockers.items(), key=lambda kv: -kv[1])[:2]
    return dict(fraction=round(float(clear.mean()), 3),
                elevation_deg=[round(float(elev[clear].min()), 1), round(float(elev[clear].max()), 1)] if clear.any()
                else None,
                best_elevation_any_ray_deg=round(float(elev.max()), 1),
                blocked_mostly_by=[k for k, _ in top],
                distance_to_cutout_mm=round(float(dist.min()), 1))


# ---------------------------------------------------------------------------------------------------------------------
# Shielding cost of extra holes: the fields model's own rule (sim/fields/shielding.py: SE = 20 log10(lambda / 2L)
# per opening, openings added in amplitude)
# ---------------------------------------------------------------------------------------------------------------------
def se_with_holes(se0_db, f_hz, holes_mm):
    amp = 10 ** (-se0_db / 20)
    for L in holes_mm:
        lam = 299792458.0 / f_hz
        amp += 10 ** (-max(0.0, 20 * math.log10(lam / (2 * L / 1000.0))) / 20)
    return round(-20 * math.log10(amp), 1)


def label_boxes():
    """Lid label rectangles (est.: 0.62 x cap height per character, DejaVu Sans Bold)."""
    out = []
    for txt, size, x, y in LID_LABELS:
        w = 0.62 * size * len(txt)
        out.append(dict(text=txt, x=[round(x - w / 2, 1), round(x + w / 2, 1)], y=[y - size / 2, y + size / 2]))
    return out


def lid_hole_check(c, x, y, r):
    """A hole of radius r in the lid at box x, y: clearances to the lid's lip, the bosses and the labels (mm)."""
    lx, ly = c["lid_lip"][0] / 2 - c["lid_lip_wall"], c["lid_lip"][1] / 2 - c["lid_lip_wall"]
    lip = min(lx - abs(x), ly - abs(y)) - r
    boss = min(math.hypot(x - sx, y - sy) for sx, sy in c["screws"]) - (boss_r(c, c["rim_z"]) + 0.5 + c["lid_lip_wall"]) - r
    lab = None
    for b in label_boxes():
        dx = max(b["x"][0] - x, 0.0, x - b["x"][1])
        dy = max(b["y"][0] - y, 0.0, y - b["y"][1])
        d = math.hypot(dx, dy) - r
        if lab is None or d < lab[0]:
            lab = (d, b["text"])
    return dict(to_lid_lip_mm=round(lip, 1), to_boss_mm=round(boss, 1), to_nearest_label_mm=round(lab[0], 1),
                nearest_label=lab[1], ok=bool(lip > 1.0 and boss > 1.0 and lab[0] > 0.5))


def main():
    c = load_casting()
    pl = json.load(open(PLACEMENT))
    parts = {r["ref"]: r for r in pl["parts"]}
    solids = board_solids()
    hm, tops = build_heightmap(solids, parts)
    chk = CHECKLIST.read_text()
    chk_tp = sorted(set(re.findall(r"\bTP\d+\b", chk)), key=lambda s: int(s[2:]))
    chk_led = sorted(set(re.findall(r"\bD\d+\b", chk)), key=lambda s: int(s[1:]))

    items = []

    def add(ref, name, kind, xk, yk, ztop, needs, own=None, note=None, height_basis="routed board's STEP"):
        xb, yb = k2b(xk, yk)
        out = usb_sight(hm, c, xk, yk, ztop, own or [ref], cable_in=False)
        cin = usb_sight(hm, c, xk, yk, ztop, own or [ref], cable_in=True)
        # reach: a tool has to come down on the part; through the cutout the steepest ray any geometry allows
        steep = out["best_elevation_any_ray_deg"]
        reach = bool(out["fraction"] > 0 and out["elevation_deg"] and out["elevation_deg"][1] >= 30.0)
        it = dict(ref=ref, name=name, kind=kind, needs=needs, kicad_xy=[round(xk, 2), round(yk, 2)],
                  box_xy=[round(xb, 2), round(yb, 2)], top_z=round(ztop, 2), height_above_board=round(ztop - Z_TOP, 2),
                  height_basis=height_basis, below_lid_lip_mm=round(LIP_Z - ztop, 1),
                  below_lid_inside_mm=round(LID_IN_Z - ztop, 1),
                  in_checklist=bool(ref in chk_tp or ref in chk_led or ref in PIN_PROBES or kind == "button"),
                  usb_cutout_cable_out=out, usb_cutout_cable_in=cin,
                  visible_lid_on_cable_out=bool(out["fraction"] > 0), visible_lid_on_cable_in=bool(cin["fraction"] > 0),
                  reachable_lid_on=reach,
                  why_not_reachable=None if reach else (
                      "no opening above it; through the USB cutout the steepest straight line to it is %.0f degrees "
                      "above the board, so a tool can only graze it" % steep if steep >= 0 else
                      "no opening above it; its top stands above the USB cutout, which only shows it from below"))
        if note:
            it["note"] = note
        items.append(it)

    # buttons, jumpers, headers
    bb = parts["SW2"]["bbox"]
    add("SW2", FUNCTION["SW2"], "button", parts["SW2"]["x"], parts["SW2"]["y"], tops["SW2"], "press down",
        height_basis="est.: no solid in the STEP; TS-1187A, about 1.5 mm")
    # the Pico: BOOTSEL button, LED and USB receptacle from its model's faces (STEP frame, found by size and place)
    pico = [r for r in solids[[n for n in solids if "Pico" in n][0]]]
    def face(zmin, w, d, tol=0.15):
        for r in pico:
            if abs((r[3] - r[0]) - w) < tol and abs((r[4] - r[1]) - d) < tol and r[5] - r[2] < 0.01 and r[5] > zmin:
                return r
        return None
    f_btn, f_led, f_usb = face(4.9, 2.40, 1.25), face(3.1, 0.80, 1.00), face(4.9, 5.06, 6.65)
    if f_btn:
        add("A1 BOOTSEL", "Pico 2 BOOTSEL button: held at power-up or reset to load firmware over USB", "button",
            (f_btn[0] + f_btn[3]) / 2, -(f_btn[1] + f_btn[4]) / 2, f_btn[5] + Z_STEP0, "press down, held while the "
            "Pico powers up or resets", own=["A1"], note="Position from KiCad's Raspberry Pi Pico model (the Pico 2 "
            "has the same outline, button, LED and USB positions); the rest of the Pico still blocks rays",
            height_basis="routed board's STEP (KiCad library model RaspberryPi_Pico)")
        items[-1]["usb_cutout_cable_out"] = usb_sight_pico(hm, c, f_btn, False)
        items[-1]["usb_cutout_cable_in"] = usb_sight_pico(hm, c, f_btn, True)
    if f_led:
        add("A1 LED", "Pico 2's own LED (GP25), green", "LED", (f_led[0] + f_led[3]) / 2, -(f_led[1] + f_led[4]) / 2,
            f_led[5] + Z_STEP0, "see", own=["A1"], height_basis="routed board's STEP (KiCad library model "
            "RaspberryPi_Pico)")
        items[-1]["usb_cutout_cable_out"] = usb_sight_pico(hm, c, f_led, False)
        items[-1]["usb_cutout_cable_in"] = usb_sight_pico(hm, c, f_led, True)
    for it in items:
        if it["ref"].startswith("A1 "):
            it["visible_lid_on_cable_out"] = bool(it["usb_cutout_cable_out"]["fraction"] > 0)
            it["visible_lid_on_cable_in"] = bool(it["usb_cutout_cable_in"]["fraction"] > 0)
            e = it["usb_cutout_cable_out"]["elevation_deg"]
            it["reachable_lid_on"] = bool(e and e[1] >= 30.0)
            it["why_not_reachable"] = ("no opening above it; through the USB cutout (cable out) the steepest clear "
                                       "line to it is %.0f degrees above the board, and the plug fills the cutout "
                                       "when the cable is in" % (e[1] if e else 0.0))
    for ref in ("J9", "JP1", "JP2", "J7", "J6"):
        r = parts[ref]
        rows = solids.get(ref) or []
        if rows:
            cx = sum((q[0] + q[3]) / 2 for q in rows) / len(rows)
            cy = -sum((q[1] + q[4]) / 2 for q in rows) / len(rows)
            zt = tops[ref]
            basis = "routed board's STEP"
        else:                                                     # J6, J7: DNP in design.py, so no solid
            b = r["bbox"]
            cx, cy, zt, basis = (b[0] + b[2]) / 2, (b[1] + b[3]) / 2, Z_TOP, "bare pads: not fitted (DNP), no solid"
        add(ref, FUNCTION[ref], "jumper" if ref.startswith("JP") else "header", cx, cy, zt,
            "fit or pull a shunt from above" if ref.startswith("JP") else "plug a lead on from above", height_basis=basis)
    for ref in sorted((r for r in parts if r in FUNCTION and r.startswith("D")), key=lambda s: int(s[1:])):
        r = parts[ref]
        add(ref, FUNCTION[ref], "LED", r["x"], r["y"], tops.get(ref, Z_TOP + 0.8), "see")
    for ref in sorted((r for r in parts if re.fullmatch(r"TP\d+", r)), key=lambda s: int(s[2:])):
        r = parts[ref]
        add(ref, "test point " + r["value"], "test point", r["x"], r["y"], Z_TOP, "probe from above",
            height_basis="a 1.5 mm pad on the board's top (no solid)")
    for ref, pin in PIN_PROBES.items():
        r = parts[ref]
        add(ref, f"{r['value']}: probed at {pin} (CHECKLIST.md part B, unpowered)", "pin probe", r["x"], r["y"],
            tops.get(ref, Z_TOP + 0.5), "probe from above")

    for it in items:
        cin, cout = it["usb_cutout_cable_in"], it["usb_cutout_cable_out"]
        it["sight_usb_cutout_cable_out"] = it.pop("visible_lid_on_cable_out")
        it["sight_usb_cutout_cable_in_slits_only"] = it.pop("visible_lid_on_cable_in")
        # in service the cable is in: what is left is 0.5 mm beside and 0.3 mm above the overmold, which shows nothing
        it["visible_in_service_lid_on"] = bool(cin["fraction"] >= 0.10)
        it["status"] = ("reachable" if it["reachable_lid_on"] else "visible" if it["visible_in_service_lid_on"]
                        else "sight line through the USB cutout, cable unplugged" if it["sight_usb_cutout_cable_out"]
                        else "neither")

    # ---- options -----------------------------------------------------------------------------------------------
    j9 = next(i for i in items if i["ref"] == "J9")
    opts = dict(reset_button=reset_button_options(c, hm, j9), lid_holes=lid_hole_options(c, items),
                shielding=shielding_notes(items))

    n_tp = sum(1 for i in items if i["kind"] == "test point")
    summary = dict(
        items=len(items),
        reachable_lid_on=[i["ref"] for i in items if i["reachable_lid_on"]],
        visible_in_service_lid_on=[i["ref"] for i in items if i["visible_in_service_lid_on"]],
        sight_through_slits_around_the_plug=[i["ref"] for i in items if i["sight_usb_cutout_cable_in_slits_only"]],
        sight_usb_cutout_cable_out=[i["ref"] for i in items if i["sight_usb_cutout_cable_out"]],
        sight_usb_cutout_cable_out_elevation_deg=[
            min(i["usb_cutout_cable_out"]["elevation_deg"][0] for i in items if i["sight_usb_cutout_cable_out"]),
            max(i["usb_cutout_cable_out"]["elevation_deg"][1] for i in items if i["sight_usb_cutout_cable_out"])],
        parts_top_below_lid_lip_mm=[min(i["below_lid_lip_mm"] for i in items), max(i["below_lid_lip_mm"] for i in items)],
        test_points=n_tp, checklist_test_points=chk_tp, checklist_leds=chk_led,
        answer="With the lid on, nothing on the board can be probed, no button can be pressed and no jumper can be "
               "changed. The enclosure has no panel RESET button, so the permit latch cannot be set and the laser "
               "gate stays off after every power-up.")
    actions = [
        dict(action="Press RESET to set the permit latch (after every power-up and every permit drop)", lid_on=False,
             why="SW2 is on the board under the lid; J9, the header for a panel button, has nothing wired to it: the "
                 "enclosure has no hole for a button and its BOM has none. Firmware cannot do it (spec 3a: the RP2350 "
                 "reads PERMIT, never drives it).", fix="BOX: a panel push button wired to J9"),
        dict(action="Hold BOOTSEL to load firmware", lid_on=False,
             why="The button is on the Pico, 13.3 mm in from its USB end; the USB cutout shows it only with the cable "
                 "out, at 7 degrees or less above the board, and the plug fills the cutout when the cable is in.",
             fix="neither, if the firmware accepts a reboot-to-BOOTSEL request over USB (the docs do not say); "
                 "otherwise six lid screws"),
        dict(action="Fit or pull the JP1 SERVICE shunt, change JP2 T_MAX", lid_on=False,
             why="2.54 mm headers under the lid, tops 31.4 mm below the lid's lip",
             fix="neither: opening the box to enter service mode is the intent of FW-8"),
        dict(action="Connect a recorder to J7 AUX (layer marker, LASERON copy)", lid_on=False,
             why="J7 is not fitted (DNP); once it is, the box has no opening for its lead",
             fix="BOX, when the recorder is fitted"),
        dict(action="Read the 12 status LEDs", lid_on=False,
             why="All are top-emitting 0603 parts 38.8 mm below the lid's lip; the only opening is filled by the USB plug",
             fix="neither if the host shows PERMIT, HOST_OK, ARM, IN1-IN4 and LASER_PG from the Pico's read-backs "
                 "(GP0, GP20, GP14, GP22/26/27/28, GP12); BOX for light pipes"),
        dict(action="Probe the test points (bring-up/CHECKLIST.md)", lid_on=False,
             why="Pads on the board's top, 39.9 mm below the lid's lip, no opening above them",
             fix="neither: the checklist is a bench procedure, done with the lid off"),
        dict(action="Plug and unplug the USB cable, the DB-25 and the three terminals", lid_on=True,
             why="USB and DB-25 from outside; the terminals after the hood's three screws (check C)", fix=""),
    ]
    out = dict(
        what="Installed-fit review, check D: access to the scan controller board with the Hammond 1590D's lid on",
        service_actions=actions,
        frames="KiCad x, y (mm); box x = x - 83.0, box y = -55.12 + (100.0 - y); board top at z = 12.1; lid lip at "
               "z = 50.1, lid inside face at z = 53.5",
        sources=dict(positions="kicad/out/placement.json (routed board)",
                     heights="kicad/out/scan-controller.step.zip (KiCad library models on the routed board)",
                     checklist="bring-up/CHECKLIST.md", casting=c["source"],
                     openings="enclosure/out/enclosure.json (the earlier model's cutouts)"),
        casting_used={k: v for k, v in c.items() if k != "source"},
        closed_box_openings=[
            dict(name="USB cutout", wall="right end (+x)", y=USB["y"], z=USB["z"], size=[USB["w"], USB["h"]],
                 wall_x=[round(in_half_l(c, USB["z"]), 2), round(out_half_l(c, USB["z"]), 2)],
                 state="open around the plug: 0.5 mm a side and above an 11 x 8 overmold; fully open with the cable out"),
            dict(name="DB-25 D cutout", wall="front (-y)", state="filled by J2's shell and the mated plug"),
            dict(name="LASER, STATUS IN, 24 V cutouts", wall="front (-y)",
                 state="filled by the plugs and covered by the hood; they open onto the headers' backs only"),
            dict(name="Ethernet knockout", wall="left end (-x)", state="engraved outline, not drilled"),
            dict(name="lid", state="no opening; held by six 6-32 screws"),
        ],
        summary=summary, items=items, options=opts)
    json.dump(out, open(HERE / "access_lid_on.json", "w"), indent=1)
    print(json.dumps(summary, indent=1))
    print(json.dumps(opts["reset_button"], indent=1)[:3000])
    figure(c, parts, items, opts)


def usb_sight_pico(hm, c, f, cable_in):
    """Sight to a feature on the Pico itself: the Pico's other features block, the feature's own cells do not."""
    xk, yk, z = (f[0] + f[3]) / 2, -(f[1] + f[4]) / 2, f[5] + Z_STEP0
    hm2 = HeightMap.__new__(HeightMap)
    hm2.nx, hm2.ny, hm2.names = hm.nx, hm.ny, hm.names + ["_self"]
    hm2.z, hm2.owner = hm.z, hm.owner.copy()
    i0, i1 = int(math.floor((f[0] - 0.3) / hm.RES)), int(math.ceil((f[3] + 0.3) / hm.RES))
    j0, j1 = int(math.floor((-f[4] - 0.3) / hm.RES)), int(math.ceil((-f[1] + 0.3) / hm.RES))
    hm2.owner[j0:j1, i0:i1] = len(hm2.names) - 1
    return usb_sight(hm2, c, xk, yk, z, ["_self"], cable_in)


def reset_button_options(c, hm, j9):
    """Where a panel RESET button wired to J9 fits. Button sizes are typical catalog values (est.): a 12 mm metal
    momentary push button (12.2 mm hole, 14 mm AF nut = 16.2 across corners, about 20 mm behind the panel with its
    solder lugs) and a 7 mm miniature one (7.2 mm hole, 10 mm AF nut = 11.5 across corners, about 17 mm behind)."""
    sizes = [dict(name="12 mm momentary push button", hole_d=12.2, nut_across_corners=16.2, behind_panel=20.0, body_d=12.0),
             dict(name="7 mm miniature momentary push button", hole_d=7.2, nut_across_corners=11.5, behind_panel=17.0,
                  body_d=9.5)]
    out = []
    jx, jy = j9["box_xy"]
    cands = [dict(where="rear long wall (+y; it faces the machine's front at P3, the connectors face the back)", wall="+y",
                  u=jx, z=38.0),
             dict(where="right end wall (+x), beside the USB cutout", wall="+x", u=0.0, z=38.0),
             dict(where="lid, between the title and the rear edge", wall="lid", u=jx, v=36.0)]
    for cd in cands:
        for s in sizes:
            r_nut = s["nut_across_corners"] / 2
            d = dict(where=cd["where"], button=s["name"], hole_d_mm=s["hole_d"], behind_panel_mm=s["behind_panel"])
            if cd["wall"] == "+y":
                x, z = cd["u"], cd["z"]
                y_in, y_out = in_half_w(c, z), out_half_w(c, z)
                d.update(hole_center_box=[round(x, 1), round(y_out, 2), z], wall_thickness_mm=round(y_out - y_in, 2))
                boss = min(abs(x - sx) for sx, sy in c["screws"] if sy > 0) - (boss_r(c, z) + 3.0) - r_nut
                # the body reaches from the wall's inside behind_panel inward; what stands under it on the board?
                xk0, xk1 = x - s["body_d"] / 2 + 83.0, x + s["body_d"] / 2 + 83.0
                yk0, yk1 = 100.0 - (y_in + 55.12), 100.0 - (y_in - s["behind_panel"] + 55.12)
                under = hm.z[max(int(yk0 / hm.RES), 0):max(int(yk1 / hm.RES), 0) + 1,
                             int(xk0 / hm.RES):int(xk1 / hm.RES) + 1]
                top_under = float(under.max()) if under.size else Z_TOP
                d.update(to_boss_fillet_mm=round(boss, 1), nut_to_lid_lip_mm=round(LIP_Z - (z + r_nut), 1),
                         body_over_tallest_part_mm=round((z - s["body_d"] / 2) - top_under, 1),
                         tallest_part_under_z=round(top_under, 1),
                         lead_to_J9_mm=round(math.hypot(y_in - s["behind_panel"] - jy, z - j9["top_z"]) + 40, 0),
                         ok=bool(boss > 2 and LIP_Z - (z + r_nut) > 2 and (z - s["body_d"] / 2) - top_under > 3))
            elif cd["wall"] == "+x":
                y, z = cd["u"], cd["z"]
                x_in, x_out = in_half_l(c, z), out_half_l(c, z)
                d.update(hole_center_box=[round(x_out, 2), round(y, 1), z], wall_thickness_mm=round(x_out - x_in, 2))
                boss = min(abs(y - sy) for sx, sy in c["screws"] if sx > 0) - (boss_r(c, z) + 3.0) - r_nut
                xk0, xk1 = x_in - s["behind_panel"] + 83.0, min(x_in + 83.0, 166.0)
                yk0, yk1 = 100.0 - (y + s["body_d"] / 2 + 55.12), 100.0 - (y - s["body_d"] / 2 + 55.12)
                under = hm.z[int(yk0 / hm.RES):int(yk1 / hm.RES) + 1, int(xk0 / hm.RES):int(xk1 / hm.RES) + 1]
                top_under = float(under.max()) if under.size else Z_TOP
                usb_label = math.hypot(max(abs(y - USB["y"]) - 5.0, 0), max(z - (USB["z"] + 11.0), 0)) - r_nut
                d.update(to_boss_fillet_mm=round(boss, 1), nut_to_lid_lip_mm=round(LIP_Z - (z + r_nut), 1),
                         body_over_tallest_part_mm=round((z - s["body_d"] / 2) - top_under, 1),
                         tallest_part_under_z=round(top_under, 1), to_usb_label_mm=round(usb_label, 1),
                         lead_to_J9_mm=round(math.hypot(x_in - s["behind_panel"] - jx, y - jy) + 40, 0),
                         ok=bool(boss > 2 and LIP_Z - (z + r_nut) > 2 and (z - s["body_d"] / 2) - top_under > 3))
            else:
                x, y = cd["u"], cd["v"]
                chk = lid_hole_check(c, x, y, r_nut)
                xk0, xk1 = x - s["body_d"] / 2 + 83.0, x + s["body_d"] / 2 + 83.0
                yk0, yk1 = 100.0 - (y + s["body_d"] / 2 + 55.12), 100.0 - (y - s["body_d"] / 2 + 55.12)
                under = hm.z[max(int(yk0 / hm.RES), 0):int(yk1 / hm.RES) + 1, int(xk0 / hm.RES):int(xk1 / hm.RES) + 1]
                top_under = float(under.max()) if under.size else Z_TOP
                d.update(hole_center_box=[round(x, 1), round(y, 1), LID_TOP_Z], lid_plate_mm=c["lid_plate"], **chk,
                         body_bottom_z=round(LID_IN_Z - s["behind_panel"], 1),
                         body_over_tallest_part_mm=round(LID_IN_Z - s["behind_panel"] - top_under, 1),
                         lead_to_J9_mm=round(math.hypot(x - jx, y - jy) + (LID_IN_Z - j9["top_z"]) + 60, 0),
                         note="the lead ties the lid to the board: it needs a plug at J9 and slack to lay the lid aside")
                d["ok"] = bool(chk["ok"] and d["body_over_tallest_part_mm"] > 3)
            out.append(d)
    return out


def lid_hole_options(c, items):
    """A lid hole straight above each LED (3.2 mm, for a 3 mm light pipe) and each checklist test point (11 mm: an
    ordinary multimeter probe's shaft, est., has to pass, because the pad is 44 mm below the lid's top)."""
    out = dict(light_pipe=dict(hole_d_mm=3.2, rod_len_mm=None, holes=[]), probe=dict(hole_d_mm=11.0, holes=[]))
    for it in items:
        if it["kind"] == "LED" and not it["ref"].startswith("A1"):
            x, y = it["box_xy"]
            out["light_pipe"]["holes"].append(dict(ref=it["ref"], name=it["name"], lid_xy=[x, y],
                                                   **lid_hole_check(c, x, y, 1.6)))
            out["light_pipe"]["rod_len_mm"] = round(LID_TOP_Z - it["top_z"] - 1.0, 1)   # 1 mm above the LED, flush on top
        if it["kind"] == "test point" and it["in_checklist"]:
            x, y = it["box_xy"]
            out["probe"]["holes"].append(dict(ref=it["ref"], name=it["name"], lid_xy=[x, y],
                                              depth_to_pad_mm=round(LID_TOP_Z - it["top_z"], 1),
                                              **lid_hole_check(c, x, y, 5.5)))
    hs = out["probe"]["holes"]
    close = []
    for i in range(len(hs)):
        for j in range(i + 1, len(hs)):
            d = math.hypot(hs[i]["lid_xy"][0] - hs[j]["lid_xy"][0], hs[i]["lid_xy"][1] - hs[j]["lid_xy"][1])
            if d < 11.0 + 2.0:
                close.append([hs[i]["ref"], hs[j]["ref"], round(d, 1)])
    out["probe"]["pairs_closer_than_13_mm"] = close
    return out


def shielding_notes(items):
    """What extra holes cost, by the fields model's own rule, on top of its as-built numbers (sim/fields/README.md,
    'Shielding effectiveness, plane wave': 51.7 dB at 2 MHz, 17.7 dB at 100 MHz, lid on its 6 screws)."""
    base = {"2 MHz": (2e6, 51.7), "100 MHz": (1e8, 17.7)}
    n_led = sum(1 for i in items if i["kind"] == "LED" and not i["ref"].startswith("A1"))
    n_tp = sum(1 for i in items if i["kind"] == "test point" and i["in_checklist"])
    out = dict(rule="sim/fields/shielding.py: SE = 20 log10(lambda / 2L) per opening, openings added in amplitude",
               baseline_db={k: v[1] for k, v in base.items()}, cases={})
    for name, holes in (("one 12.2 mm RESET button hole, open (a metal button closes most of it)", [12.2]),
                        ("one 7.2 mm RESET button hole, open", [7.2]),
                        (f"{n_led} light-pipe holes of 3.2 mm", [3.2] * n_led),
                        ("3 light-pipe holes of 3.2 mm (PERMIT, GATE, PWR)", [3.2] * 3),
                        (f"{n_tp} probe holes of 11 mm over the checklist's test points", [11.0] * n_tp),
                        ("a 60 x 40 mm window in the lid, no mesh", [60.0])):
        out["cases"][name] = {k: se_with_holes(v[1], v[0], holes) for k, v in base.items()}
    out["lid_off"] = ("Not modeled. sim/fields/README.md has the box with its lid on and no box at all; a box with "
                      "its lid off lies between. No box (section 'Induced noise at P3'): worst margins 11 dB (0-10 V "
                      "stage input, 28 mV), 35 dB (heartbeat), 38 dB (logic-side gate), 40 dB (laser-side gate), "
                      "44 dB (watchdog RC), the rest 62 dB or more; magnetic pickup 88 dB or more under. In the "
                      "1590D: 32 dB or more (0-10 V stage input, 2.5 mV), every other net 55 dB or more.")
    return out


def figure(c, parts, items, opts):
    import matplotlib                                                # noqa: PLC0415
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt                                  # noqa: PLC0415
    from matplotlib.patches import Circle, Polygon, Rectangle       # noqa: PLC0415

    fig, ax = plt.subplots(figsize=(15, 10.2))
    zb = Z_TOP
    # the casting at the board's height: outside, inside, bosses
    ow, ol = out_half_w(c, zb), out_half_l(c, zb)
    iw, il = in_half_w(c, zb), in_half_l(c, zb)
    ax.add_patch(Rectangle((-ol, -ow), 2 * ol, 2 * ow, fc="#c3c7cc", ec="#555", lw=1.2, zorder=1))
    ax.add_patch(Rectangle((-il, -iw), 2 * il, 2 * iw, fc="white", ec="#555", lw=1.0, zorder=2))
    outer = Rectangle((-ol, -ow), 2 * ol, 2 * ow, transform=ax.transData)
    for sx, sy in c["screws"]:
        b = Circle((sx, sy), boss_r(c, zb), fc="#c3c7cc", ec="#555", lw=1.0, zorder=3)
        ax.add_patch(b)
        b.set_clip_path(outer)
        ax.add_patch(Circle((sx, sy), 1.35, fc="white", ec="#555", lw=0.6, zorder=4))
    # the board with its notch
    th = np.linspace(0, math.pi, 40)
    nx, ny = k2b(83.0, 100.2)
    pts = [k2b(0, 0), k2b(166, 0), k2b(166, 100)]
    pts += [(nx + 6.0 * math.cos(t), ny + 6.0 * math.sin(t)) for t in th if ny + 6.0 * math.sin(t) >= k2b(0, 100)[1]]
    pts += [k2b(0, 100)]
    ax.add_patch(Polygon(pts, closed=True, fc="#dcebd9", ec="#2f6b3a", lw=1.2, zorder=5))
    # big parts for orientation
    for ref, col in (("A1", "#9fc5a8"), ("J2", "#b8bcc2"), ("J3", "#8fca8f"), ("J4", "#8fca8f"), ("J1", "#8fca8f"),
                     ("C1", "#d6c6a0"), ("PS1", "#999"), ("PS2", "#999")):
        b = parts[ref]["bbox"]
        (x0, y1), (x1, y0) = k2b(b[0], b[1]), k2b(b[2], b[3])
        ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, fc=col, ec="#666", lw=0.6, alpha=0.6, zorder=6))
        ax.text(x0 + (x1 - x0) * (0.2 if ref == "A1" else 0.5), (y0 + y1) / 2,
                {"A1": "Pico 2", "J2": "J2 DB-25", "J3": "J3 LASER", "J4": "J4 STATUS IN", "J1": "J1 24 V"}.get(ref, ref),
                ha="center", va="center", fontsize=7, color="#333", zorder=7)
    # hood and cutouts
    ax.add_patch(Rectangle((HOOD["x0"], -ow - HOOD["depth"]), HOOD["x1"] - HOOD["x0"], HOOD["depth"], fc="#e9e9e9",
                           ec="#777", lw=1.0, ls="--", zorder=1))
    ax.text((HOOD["x0"] + HOOD["x1"]) / 2, -ow - HOOD["depth"] / 2, "hood over J3, J4, J1\n(three M16 glands)", ha="center",
            va="center", fontsize=8, color="#555")
    ax.add_patch(Rectangle((il, USB["y"] - USB["w"] / 2), ol - il, USB["w"], fc="#ffd27f", ec="#b36b00", lw=1.0, zorder=8))
    ax.annotate("USB cutout 12 x 9\n(the only opening\nwith the lid on)", (ol, USB["y"]), (ol + 5, USB["y"] + 12),
                fontsize=8, color="#8a5200", arrowprops=dict(arrowstyle="-", color="#b36b00"), va="center")
    col = {"neither": "#c62828", "sight line through the USB cutout, cable unplugged": "#ef8f00",
           "visible": "#2e7d32", "reachable": "#1565c0"}
    mk = {"button": "s", "jumper": "D", "header": "P", "LED": "*", "test point": "o", "pin probe": "x"}
    off = {"TP17": (1.2, -3.4), "TP12": (-3.0, -3.6), "TP13": (-9.5, 1.6), "TP43": (1.5, -3.4), "D43": (1.2, -3.6),
           "D62": (-7.5, 1.6), "D5": (1.4, -3.2), "TP3": (1.2, -3.6), "A1 BOOTSEL": (-13.5, -3.4), "J9": (-5.0, 1.6),
           "SW2": (-6.0, -4.2), "JP2": (-7.0, -2.6), "J7": (-4.5, 1.4)}
    for st, cc in col.items():                                      # legend: color = status
        ax.plot([], [], "o", ms=8, mfc=cc, mec="k", mew=0.5, ls="", label={
            "neither": "no opening reaches it or shows it",
            "sight line through the USB cutout, cable unplugged":
                "a sight line through the USB cutout, cable unplugged,\nat 17 degrees or less above the board (no reach)",
            "visible": "visible in service, lid on (none)", "reachable": "reachable with the lid on (none)"}[st])
    for kind, m in mk.items():                                      # legend: marker = kind
        ax.plot([], [], m, ms=8 if kind in ("button", "LED") else 6, mfc="#bbb", mec="k", mew=0.5, color="#555", ls="",
                label={"pin probe": "part pin probed in CHECKLIST.md part B"}.get(kind, kind))
    for it in items:
        st = it["status"]
        x, y = it["box_xy"]
        ax.plot([x], [y], mk[it["kind"]], ms=9 if it["kind"] in ("button", "LED") else 6, mfc=col[st], mec="k",
                mew=0.5, color=col[st], zorder=10)
        if it["kind"] != "pin probe":
            short = it["ref"].replace("A1 ", "Pico ")
            if it["kind"] == "test point":
                short += " " + it["name"].split()[-1]
            if it["ref"] == "SW2":
                short = "SW2 RESET"
            dx, dy = off.get(it["ref"], (1.2, 1.4))
            ax.annotate(short, (x, y), (x + dx, y + dy), fontsize=6.2, color="#111", zorder=11)
    # proposed RESET button positions
    for d in opts["reset_button"]:
        if not d["button"].startswith("12"):
            continue
        hx, hy, hz = d["hole_center_box"]
        if "lid" in d["where"]:
            ax.add_patch(Circle((hx, hy), 8.1, fc="none", ec="#6a1b9a", lw=1.6, ls=":", zorder=12))
            ax.annotate("option: RESET button in the lid\n(12.2 mm hole; the lead ties the lid)", (hx - 7, hy + 3), (hx - 62, hy + 12), fontsize=8,
                        color="#6a1b9a", arrowprops=dict(arrowstyle="->", color="#6a1b9a"), zorder=12)
        elif d["where"].startswith("rear"):
            ax.add_patch(Rectangle((hx - 6.1, iw - d["behind_panel_mm"]), 12.2, d["behind_panel_mm"] + (ow - iw) + 4, fc="#ce93d8",
                                   ec="#6a1b9a", lw=1.4, alpha=0.75, zorder=12))
            ax.annotate("proposed: panel RESET button on J9\n12.2 mm hole in the rear wall, z = 38\n(20 mm behind the "
                        "panel, above every part)", (hx, ow + 3), (hx - 62, ow + 9), fontsize=8.5, color="#6a1b9a",
                        arrowprops=dict(arrowstyle="->", color="#6a1b9a"), zorder=12)
        else:
            ax.add_patch(Rectangle((il - d["behind_panel_mm"], hy - 6.1), d["behind_panel_mm"] + (ol - il) + 4, 12.2, fc="#ce93d8",
                                   ec="#6a1b9a", lw=1.0, alpha=0.4, zorder=12))
            ax.annotate("alternative: right end wall, z = 38", (ol + 3, hy), (ol + 5, hy - 12), fontsize=8, color="#6a1b9a",
                        arrowprops=dict(arrowstyle="->", color="#6a1b9a"), zorder=12)
    n = len(items)
    ax.text(-100, -93.5, "Lid on: 0 of %d items can be reached or read. The parts' tops are %.0f to %.0f mm below the "
            "lid's lip.\nRESET (SW2) is under the lid and J9 has no panel button, so the permit latch cannot be set."
            % (n, min(i["below_lid_lip_mm"] for i in items), max(i["below_lid_lip_mm"] for i in items)),
            fontsize=9.5, color="#7f1d1d", va="bottom", bbox=dict(fc="#fff3f3", ec="#c62828", lw=0.8))
    ax.set_xlim(-102, 132)
    ax.set_ylim(-96, 84)
    ax.set_aspect("equal")
    ax.set_xlabel("box x, mm (right end wall with the USB cutout at +x)")
    ax.set_ylabel("box y, mm (connector wall at -y)")
    ax.set_title("FT-1 scan controller in the Hammond 1590D, top view at the board's height:\nwhat the closed box lets a "
                 "person reach or see (lid on, six screws)", fontsize=12)
    ax.legend(loc="upper right", fontsize=7.6, ncol=2, framealpha=0.95)
    ax.grid(True, lw=0.3, color="#ddd", zorder=0)
    fig.tight_layout()
    fig.savefig(HERE / "access_top_view.png", dpi=150)
    plt.close(fig)


if __name__ == "__main__":
    main()
