"""FT-1's wiring tables (issue 488): the cabinet's point-to-point wire list, its terminal strips, every multicore
cable's core map, the field cables with their routes, lengths and glands, and the cabinet's hole tables.

    python wiring/make_wiring.py          # writes wiring/out/*.csv and wiring/out/tables.md (no CadQuery needed)
    python wiring/positions.py            # (first, with CadQuery) refreshes out/positions.json from the FT-1 model

Sources and labels. Every number in the outputs carries one of: "model" (read from the FT-1 model through
out/positions.json), "source" (a maker's document, cited in the row or in README.md), or "estimate".

Conventions (README.md section 1):
- wire numbers name the node: every conductor on one node carries the same number, with a suffix for each piece;
- device designations follow ft_electrical's names (Q1-Q4, K1-K4, SSR1-2) and add G1-G6 for the supplies, A1 for the
  G9SE, A2 for the Pi node, A3-A5 for the door's controllers, KA1-KA8 for the Pi's output relays, U1-U8 for the MOS
  modules, U10.1-U10.10 for the opto inputs (channels of the BYU-built LTV-847 board), U11 for the USB-RS485 adapter,
  F1 for the heater bus's 20 A breaker (PR 500), F3-F6 for the small fuse terminals (audit 6 E5, E16, E17), D1 and D2
  for the +-15 V supplies' reverse diodes (E3), X1-X5 for the terminal strips, J1-J4 for the small junction boxes
  outside the cabinet;
- the cabinet frame is ft_electrical's: cab(u, v, w) -> world (437 + w, -180 + u, 140 + v); u runs from the hinge
  side, v up from the bottom, w out from the back.
"""
from __future__ import annotations

import csv
import json
import math
import pathlib

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE / "out"
POS = json.loads((OUT / "positions.json").read_text())

CAB = POS["cab"]
PX0, PY0, PW, PH = CAB["panel"]


def to_cab(x, y, z):
    """World (mm) -> cabinet frame (u, v, w)."""
    return (y - CAB["Y0"], z - CAB["Z"], x - CAB["X"])


def to_world(u, v, w):
    return (CAB["X"] + w, CAB["Y0"] + u, CAB["Z"] + v)


def bbox(prefix, index=None, count=None):
    """The union of the model parts whose name starts with prefix (world bbox); with index/count, that slot of a row
    of identical modules split evenly along the rail (world y)."""
    bs = [p["bb"] for p in POS["parts"] if p["name"].startswith(prefix)]
    if not bs:
        raise KeyError(prefix)
    b = [min(x[0] for x in bs), min(x[1] for x in bs), min(x[2] for x in bs),
         max(x[3] for x in bs), max(x[4] for x in bs), max(x[5] for x in bs)]
    if index is not None:
        w = (b[4] - b[1]) / count
        b[1], b[4] = b[1] + index * w, b[1] + (index + 1) * w
    return b


# ------------------------------------------------------------------------------------------------------------------
# 1. Devices in the cabinet: where their terminals are (panel u, v of the top and bottom terminal rows)
# ------------------------------------------------------------------------------------------------------------------
MODEL_DEV = {    # designation -> (model name prefix, index, count, what)
    "Q1": ("Q1 main breaker", None, None, "Eaton FAZ-C20-2-NA, 2-pole C20 (main)"),
    "Q2": ("Q2 breaker", None, None, "Eaton FAZ-C6-1-NA, C6 (the two HDR-150-15)"),
    "Q3": ("Q3 breaker", None, None, "Eaton FAZ-C6-1-NA, C6 (SDR-240-24 and HDR-60-5)"),
    "Q4": ("Q4 breaker", None, None, "Eaton FAZ-C10-1-NA, C10 (HRP-600-24)"),
    "G1": ("SDR-240-24, 24 V control supply", None, None, "Mean Well SDR-240-24, 24 V 10 A control supply"),
    "G2": ("HDR-150-15, the head's +15 V rail", None, None, "Mean Well HDR-150-15, the head's +15 V rail"),
    "G3": ("HDR-150-15, the head's -15 V rail", None, None, "Mean Well HDR-150-15, the head's -15 V rail"),
    "G4": ("HDR-60-5, 5 V for the Pi node", None, None, "Mean Well HDR-60-5, 5 V for the Pi"),
    "G5": ("HRP-600-24 heater supply", None, None, "Mean Well HRP-600-24, 24 V 27 A heater supply (side mount)"),
    "G6": ("DDR-30G-12", None, None, "Mean Well DDR-30G-12, 24 -> 12 V for the vibration motor"),
    "A1": ("Safety relay box: Omron G9SE-201", None, None, "Omron G9SE-201 safety relay"),
    "K3": ("K3, K4: PLC-RSC-24DC/21 relays", 0, 2, "Phoenix PLC-RSC-24DC/21 (2966171), 1 CO: RTC /STOP"),
    "K4": ("K3, K4: PLC-RSC-24DC/21 relays", 1, 2, "Phoenix PLC-RSC-24DC/21 (2966171), 1 CO: argon permit"),
    "A2": ("Pi node: Raspberry Pi 5, MCC 134, MCC 128", None, None, "Raspberry Pi 5 + MCC 128 + MCC 134"),
    "U11": ("USB-RS485 adapter", None, None, "Waveshare USB TO RS485 (the SOLOs' bus)"),
    "K1": ("K1 heater contactor", None, None, "WEG CWBS12-33-30C03, heater bus enable"),
    "K2": ("K2 heater contactor", None, None, "WEG CWBS12-33-30C03, heater limit (CN708)"),
    "SSR1": ("SSR zone 1: Crydom D1D20 on heat sink", None, None, "Crydom D1D20, plate heaters"),
    "SSR2": ("SSR zone 2: Crydom D1D20 on heat sink", None, None, "Crydom D1D20, block heaters"),
    "X1": ("Mains terminals, UT 4", None, None, "mains terminals: 8 x DN-T12-A (L, N) + 4 x DN-G10 (PE)"),
    "X2": ("DC distribution", None, None, "DC distribution: 16 x DN-T12-A"),
    "X3": ("Field terminals, DN-T12-A", None, None, "field terminals (power, valves, instruments): 48 x DN-T12-A"),
    "A3": ("SOLO SL4848-VR-D, zone 1 (plate) (door)", None, None, "AutomationDirect SOLO SL4848-VR-D, plate"),
    "A4": ("SOLO SL4848-VR-D, zone 2 (block) (door)", None, None, "AutomationDirect SOLO SL4848-VR-D, block"),
    "A5": ("CN708 limit controller (K2, latching) (door)", None, None, "DwyerOmega CN708 limit controller"),
}
for _i in range(8):
    MODEL_DEV[f"KA{_i + 1}"] = ("Pi output relays (8 x PLC-RSC-24DC/21)", _i, 8, "Phoenix PLC-RSC-24DC/21, 1 CO")
    MODEL_DEV[f"U{_i + 1}"] = ("Pi output interface: 8 x Weidm", _i, 8, "Weidmüller MOS 5VTTL/24VDC 0,1A (8937920000)")
for _i in range(10):     # the ten opto inputs take the drawn 16-ch board's 70 mm on rail B (README.md 2.2)
    MODEL_DEV[f"U10.{_i + 1}"] = ("16-channel opto input board", _i, 10, "BYU-built opto board (3 x Lite-On "
                                  "LTV-847, 12 channels): IN+/IN- in, C to the GPIO, E to Pi GND (io-list P-04)")

DOOR = {"A3", "A4", "A5"}
SIDE_TOP = {"A", "B"}        # which duct a device's top / bottom terminals open into, by rail


def model_box(d):
    pre, i, n, _ = MODEL_DEV[d]
    b = bbox(pre, i, n)
    u0, v0, w0 = to_cab(b[0], b[1], b[2])
    u1, v1, w1 = to_cab(b[3], b[4], b[5])
    return dict(u0=u0, u1=u1, v0=v0, v1=v1, door=d in DOOR)


def dev_box(d):
    if d in NEW_DEV:
        return NEW_DEV[d]
    b = model_box(d)
    if d in SHIFT_U:                              # rail A's supplies move +u for F1 (README.md 4.2)
        b["u0"] += SHIFT_U[d]
        b["u1"] += SHIFT_U[d]
    return b


# devices this design adds or moves (not in the model yet): panel boxes in the cabinet frame (README.md section 4)
RA, RB = POS["rails"]["A"], POS["rails"]["B"]
NEW_DEV = {}
SHIFT_U = {}     # model devices that only slide along their rail
LAYOUT = {}      # rail ends and margins, for README.md 4 and tables.md
FUSE_W = 6.2     # Phoenix UT 4-HESI (5X20), 3046032: 6.2 mm a terminal (audit 6 E4, from distributors' listings;
#                  check on the part before the rails are cut)
FUSE_END = 2.2   # Phoenix D-UT 2,5/10 end cover (3047028; estimate: 2.2 mm)
X3_FUSED = (1, 2, 3, 4, 9, 10, 11, 12)      # the heater fuse terminals in X3 (audit 6 E4): 5 A fast, one a heater


def _add_new():
    """The panel's layout after audit 6 E11 (README.md 4): F1 leaves rail C for rail A beside Q4, clear of the
    HRP-600; U11 leaves rail A for the door; rail C runs SSR1, SSR2, X3, F5, K1, K2 from the left, so K1's and K2's
    lower terminals sit over X2 instead of the heater supply; the small fuses go where a rail has room."""
    # rail A: F1 (Eaton FAZ-B20-1-NA-L-SP, one pole, 17.5 mm) beside Q4; the four supplies slide +u; F4 and F6 at the end
    q4 = model_box("Q4")
    uf = q4["u1"] + 1.0
    NEW_DEV["F1"] = dict(u0=uf, u1=uf + 17.7, v0=q4["v0"], v1=q4["v1"], door=False)
    for d in ("G1", "G2", "G3", "G4"):
        SHIFT_U[d] = 17.7 + 1.0
    u = dev_box("G4")["u1"] + 1.0
    for d in ("F4", "F6"):
        NEW_DEV[d] = dict(u0=u, u1=u + FUSE_W, v0=RA["v"] - 37.0, v1=RA["v"] + 37.0, door=False)
        u += FUSE_W
    u += FUSE_END
    LAYOUT["railA_end_clamp"] = (round(u, 1), round(u + 9.0, 1))
    LAYOUT["railA_free"] = round(RA["u1"] - (u + 9.0), 1)
    # U11, the USB-RS485 adapter, goes on the door under the SOLO plate, on a short DIN rail (estimate): the RS-485
    # pair to the SOLOs stays on the door, and only the USB lead and its 0 V cross the hinge
    b = bbox("USB-RS485 adapter")
    u11_w, u11_h = b[4] - b[1], b[5] - b[2]
    a3 = model_box("A3")
    NEW_DEV["U11"] = dict(u0=a3["u0"] + 2.0, u1=a3["u0"] + 2.0 + u11_w, v0=a3["v0"] - 30.0 - u11_h,
                          v1=a3["v0"] - 30.0, door=True)
    # rail B: X5 (the IDC40 breakout) right of the Pi node, then X4 (double level), F3 and the end clamp
    pi = bbox("Pi node: Raspberry Pi 5, MCC 134, MCC 128")
    u = to_cab(0, pi[4], 0)[0] + 1.0
    NEW_DEV["X5"] = dict(u0=u, u1=u + X5_W, v0=RB["v"] - 38.1, v1=RB["v"] + 38.1, door=False)
    u += X5_W + 1.0
    n4 = math.ceil(len(X4) / 2)
    NEW_DEV["X4"] = dict(u0=u, u1=u + n4 * X4_PITCH, v0=RB["v"] - 37.5, v1=RB["v"] + 37.5, door=False)
    NEW_DEV["X4"]["n"] = n4
    u += n4 * X4_PITCH + X4_END
    NEW_DEV["F3"] = dict(u0=u, u1=u + FUSE_W, v0=RB["v"] - 37.0, v1=RB["v"] + 37.0, door=False)
    u += FUSE_W + FUSE_END
    NEW_DEV["_railB_end"] = dict(u0=u, u1=u + 9.0, v0=0, v1=0, door=False)
    LAYOUT["railB_end_clamp"] = (round(u, 1), round(u + 9.0, 1))
    LAYOUT["railB_free"] = round(RB["u1"] - (u + 9.0), 1)
    # rail C: SSR1, SSR2 (front terminals: nothing to reach from below) over the heater supply, then X3 (eight of its
    # positions now fuse terminals, two end covers), F5 and its cover, K1, K2, F7 and its cover, the end clamp
    x3 = model_box("X3")
    pitch = (x3["u1"] - x3["u0"]) / 48
    u = model_box("K1")["u0"]
    for d in ("SSR1", "SSR2"):
        b = model_box(d)
        NEW_DEV[d] = dict(b, u0=u, u1=u + b["u1"] - b["u0"])
        u += b["u1"] - b["u0"] + 1.0
    x3w = (48 - len(X3_FUSED)) * pitch + len(X3_FUSED) * FUSE_W + 2 * FUSE_END
    NEW_DEV["X3"] = dict(x3, u0=u, u1=u + x3w)
    u += x3w
    NEW_DEV["F5"] = dict(u0=u, u1=u + FUSE_W, v0=x3["v0"] - 2.0, v1=x3["v1"] + 2.0, door=False)
    u += FUSE_W + FUSE_END + 1.0
    for d in ("K1", "K2"):
        b = model_box(d)
        NEW_DEV[d] = dict(b, u0=u, u1=u + b["u1"] - b["u0"])
        u += b["u1"] - b["u0"] + 1.0
    # F7 (decision 15, Sterling, Dec 31): K8's coil feed, 0.5 A slow, after K2 with its own end cover, so K1 and K2
    # keep their room over X2 (beside F5 it would put K2's pole 2 3.1 mm over the DDR-30G-12)
    NEW_DEV["F7"] = dict(u0=u, u1=u + FUSE_W, v0=x3["v0"] - 2.0, v1=x3["v1"] + 2.0, door=False)
    u += FUSE_W + FUSE_END
    under_f7 = [x["v1"] for _, x in (("G5", model_box("G5")), ("X2", model_box("X2")), ("G6", model_box("G6")))
                if x["u0"] <= (NEW_DEV["F7"]["u0"] + NEW_DEV["F7"]["u1"]) / 2 <= x["u1"]]
    LAYOUT["f7_room"] = round(NEW_DEV["F7"]["v0"] - max(under_f7), 1) if under_f7 else None
    LAYOUT["railC_end_clamp"] = (round(u, 1), round(u + 9.0, 1))
    LAYOUT["railC_free"] = round(POS["rails"]["C"]["u1"] - (u + 9.0), 1)
    # what lies under K1's and K2's poles (the HRP-600's top, X2's blocks, the DDR-30G-12): the room to bend a wire
    under = [("G5", model_box("G5")), ("X1", model_box("X1")), ("X2", model_box("X2")), ("G6", model_box("G6"))]
    hrp = POS["hrp600"]
    room = {}
    for d in ("K1", "K2"):
        b = NEW_DEV[d]
        for pole, f in ((1, 0.2), (2, 0.5), (3, 0.8)):          # the poles across the contactor (estimate)
            uc = b["u0"] + f * (b["u1"] - b["u0"])
            tops = [x["v1"] for _, x in under if x["u0"] <= uc <= x["u1"]]
            room[f"{d} pole {pole}"] = (round(uc, 1), round(b["v0"] - max(tops), 1) if tops else None)
    LAYOUT["contactor_room"] = room
    LAYOUT["x3_over_hrp"] = round(max(0.0, min(NEW_DEV["X3"]["u1"], hrp["u0"] + 233.5) - NEW_DEV["X3"]["u0"]), 1)
    LAYOUT["x3_room_over_hrp"] = round(NEW_DEV["X3"]["v0"] - model_box("G5")["v1"], 1)


X5_W = 91.4      # the BYU-built GPIO breakout (2 x 20 header, screw terminals, pull-up pads) on a printed DIN carrier,
#                  cut to the Winford BRKG2X20-L-DIN's 3.6 in. along the rail (winford.com drawing; the Winford is the
#                  later option, bom-rows W33)
X4_PITCH = 5.2   # Phoenix UTTB 2,5 double-level block (3044636): 5.2 mm wide (source: Phoenix); 75 mm across the rail
#                  as drawn for the DN-D10 (estimate)
X4_END = 2.2     # Phoenix D-UTTB 2,5 end plate (3047455; estimate: 2.2 mm)

# ------------------------------------------------------------------------------------------------------------------
# 2. Terminal strips
# ------------------------------------------------------------------------------------------------------------------
# X1: mains, rail D (12 positions as drawn; PE every third). One L, N, PE group per breaker.
X1 = [
    ("1", "L in", "mains cord L (black) -> Q1:1"),
    ("2", "N in", "mains cord N (white) -> Q1:3"),
    ("3", "PE", "mains cord PE (green) -> PE (DN-G10 on the rail) -> panel PE stud"),
    ("4", "L2 (Q2)", "Q2:2 -> G2:L, G3:L"),
    ("5", "N", "Q1:4 -> N bus -> G2:N, G3:N"),
    ("6", "PE", "PE: G1:FG, the panel's PE stud"),
    ("7", "L3 (Q3)", "Q3:2 -> G1:L, G4:L"),
    ("8", "N", "N bus -> G1:N, G4:N"),
    ("9", "PE", "PE star point: the control 0 V from X2:8 and the head's 0 V from X2:12 (twin ferrule, one "
     "clamp); the heater supply's -V in 10 AWG (the other clamp; audit 6 E1, E3)"),
    ("10", "L4 (Q4)", "Q4:2 -> G5:L"),
    ("11", "N", "N bus -> G5:N"),
    ("12", "PE", "PE: G5:FG; shield bar"),
]
# X2: DC distribution, rail D (16 as drawn)
X2 = [
    ("1", "+24 V", "G1:+V in; bridged 1-4; the door loop's +24 V (A3, A5)"), ("2", "+24 V", "G6:Vin+, A1 (G9SE) A1"), ("3", "+24 V", "-> X3, X4 feeds"),
    ("4", "+24 V", "-> K1, K4 contacts; the MOS modules' 24 V side"),
    ("5", "0 V", "G1:-V in; bridged 5-8; K3, K4 coils"), ("6", "0 V", "G6:Vin-, A1 A2; K1's coil; the door's SOLO plate"), ("7", "0 V", "-> X3's 0 V group, X4:20; the instruments' 0 V from X3:39 (audit 6 S1)"),
    ("8", "0 V", "-> X1:9 PE bond; the MOS modules, the relay coils, U11's GND"),
    ("9", "+15 V", "G2:+V; bridged 9-10"), ("10", "+15 V", "pm15 cores 1-3 in one 1.5 mm2 ferrule (head POWER IN "
     "pins 4, 5, 9)"),
    ("11", "0 V head", "G2:-V and G3:+V (midpoint); bridged 11-12"), ("12", "0 V head", "pm15 cores 4-6 (pins 3, 7, "
     "8); the bond to PE at X1:9 (audit 6 E3)"),
    ("13", "-15 V", "G3:-V; bridged 13-14"), ("14", "-15 V", "pm15 cores 7-9 (pins 1, 2, 6)"),
    ("15", "+5 V", "G4:+V (MOS modules' 5 V side, LED trigger)"), ("16", "0 V Pi", "G4:-V (Pi GND)"),
]
# X3: field terminals, rail C (48 x DN-T12-A as drawn); field cores on the bottom, internal wires on top
X3 = [
    ("1", "HP+", "fuse terminal (UT 4-HESI, 5 A fast; audit 6 E4): plate heater + (harness core 1); feed side "
     "bridged 1-4 from SSR1:1 (12 AWG)"),
    ("2", "HP+", "fuse terminal, 5 A: plate heater + (core 3)"), ("3", "HP+", "fuse terminal, 5 A: plate heater + "
     "(core 5)"), ("4", "HP+", "fuse terminal, 5 A: plate heater + (core 7); end cover D-UT 2,5/10"),
    ("5", "HP-", "plate heater - (core 2), bridged 5-8; return to G5:-V (12 AWG)"),
    ("6", "HP-", "plate heater - (core 4)"), ("7", "HP-", "plate heater - (core 6)"), ("8", "HP-", "plate heater - (core 8)"),
    ("9", "HB+", "fuse terminal (UT 4-HESI, 5 A fast): block heater + (block cable core 1); feed side bridged 9-12 "
     "from SSR2:1 (12 AWG)"),
    ("10", "HB+", "fuse terminal, 5 A: block heater + (core 3)"), ("11", "HB+", "fuse terminal, 5 A: block heater + "
     "(core 5)"), ("12", "HB+", "fuse terminal, 5 A: block heater + (core 7); end cover D-UT 2,5/10"),
    ("13", "HB-", "block heater - (core 2), bridged 13-16; return to G5:-V (12 AWG)"),
    ("14", "HB-", "block heater - (core 4)"), ("15", "HB-", "block heater - (core 6)"), ("16", "HB-", "block heater - (core 8)"),
    ("17", "WAT", "water flow switch core 2 -> U10.7 WATER_OK"),
    ("18", "+24V-S", "+24 V for the door sign's interlock contact (door-sign core 3; option #412) <- X2:3"),
    ("19", "V1+", "G-01 argon main valve + <- KA1:14"), ("20", "V2+", "G-02 argon low-flow valve + <- KA2:14"),
    ("21", "V3+", "G-03 vent valve + <- KA3:14"), ("22", "V4+", "G-04 trace-cell valve + <- KA4:14"),
    ("23", "VIB+", "vibration motor (M3) <- KA5:11 (COM)"), ("24", "LED+", "LED drivers' trigger <- KA7:14 (+5 V)"),
    ("25", "0V", "G-01 -; bridged 25-30; one wire to X2:7"), ("26", "0V", "G-02 -; top: the opto board's input "
     "common"), ("27", "0V", "G-03 -"),
    ("28", "0V", "G-04 -"), ("29", "0V", "fan -; k8 core 2 (K8's coil 0 V, decision 15) in a twin ferrule"), ("30", "0V", "water core 3 (the booster's power relay: control -; audit 6 C4); top: the scan "
     "controller's 0 V (X4:32)"),
    ("31", "VIB-", "vibration motor return -> G6:Vout- (and KA5:12, the brake)"),
    ("32", "LED-", "LED drivers' trigger return -> X2:16 (Pi GND)"),
    ("33", "+24V", "fan +; bridged 33-38; one wire from X2:3"), ("34", "+24V", "stack light's gray lead (stack core 4; audit 6 E17); top: the feeds of F3 (the scan "
     "controller) and F5 (the room OX-6) (twin ferrule)"),
    ("35", "+24V", "exhaust OX-6 (G-06) +"), ("36", "+24V", "AO3000 (G-05) 29 (+)"),
    ("37", "+24V", "room OX-6 ALARM A (o2_room core 4; audit 6 E15)"), ("38", "+24V", "water core 1 (+24 V into the water string: the chiller's alarm contact, then the flow "
     "switch; audit 6 C4)"),
    ("39", "0V-AI", "room OX-6 - and its 4-20 mA - (o2_room cores 2 and 6, twin ferrule; audit 6 E16); bridged "
     "39-41; top: one wire to the MCC 128's AGND and one to X2:7 (audit 6 S1)"),
    ("40", "0V-AI", "exhaust OX-6 -"), ("41", "0V-AI", "AO3000 30 (-) and 13 (mA -)"),
    ("42", "AI-O2R", "room OX-6 4-20 mA -> MCC 128 CH2 (250 ohm shunt to AGND at the MCC 128)"),
    ("43", "AI-O2E", "exhaust OX-6 4-20 mA -> MCC 128 CH1 (250 ohm shunt)"),
    ("44", "AI-AO", "AO3000 12 (mA +) -> MCC 128 CH0 (250 ohm shunt)"),
    ("45", "O2R-K", "room OX-6 ALARM B (o2_room core 5; Arc = nC: closed while O2 is OK) -> K4:A1"),
    ("46", "K5+", "A1 X1 -> door-sign core 1 (K5 coil, option #412)"),
    ("47", "K5-", "door-sign core 2 (K5 coil return) -> 0 V"),
    ("48", "SIGN", "door-sign core 4 (the sign's interlock NO: SIGN_LIT, option #412) -> MCC 128 CH6 through a "
     "33k/10k divider (no GPIO; PR 669's pinode.py)"),
]
# X4: new, rail B: double-level feed-through terminals for the safety chain and the laser's signals.
X4 = [
    ("1", "CH1a", "A1 T11 -> station core 1"), ("2", "CH1b", "station core 2 + lid core 1"),
    ("3", "CH1c", "lid core 2 + J1 trunk core 1"), ("4", "CH1d", "J1 trunk core 2 -> A1 T12"),
    ("5", "CH2a", "A1 T21 -> station core 3"), ("6", "CH2b", "station core 4 + lid core 3"),
    ("7", "CH2c", "lid core 4 + J1 trunk core 3"), ("8", "CH2d", "J1 trunk core 4 -> A1 T22"),
    ("9", "NC3a", "+24 V -> station core 5 (E-stop NC3)"), ("10", "NC3b", "station core 6 -> KA6:11 (HEAT_EN)"),
    ("11", "RSTa", "A1 T31 -> station core 9 (RESET)"), ("12", "RSTb", "station core 10 -> A1 T32"),
    ("13", "KEYa", "station core 7 + laser core 5 (remote key)"), ("14", "KEYb", "station core 8 + laser core 6"),
    ("15", "STa", "station core 11 + laser core 7 (remote START)"), ("16", "STb", "station core 12 + laser core 8"),
    ("17", "RDY", "laser core 1 (Error/Ready) -> U10.4 LASER_READY"),
    ("18", "ARM", "laser core 2 (PS active) -> U10.2 LASER_PS_ACTIVE; field side: laser core 2 + stack amber core "
     "(twin ferrule)"),
    ("19", "EMI", "laser core 3 (emission ON) -> U10.3 LASER_EMISSION; field side: stack red core + station core 13 "
     "(EMISSION lamp +) (twin ferrule); internal side: laser core 3 + the opto wire (twin ferrule)"),
    ("20", "LCOM", "laser core 4 (common) + the 0 V feed from X2:7 (twin ferrule, internal side); field side: station "
     "core 14 (lamp -) (the stack's yellow now goes to 0 V through F6: audit 6 E17)"),
    ("21", "GRN", "KA8:14 (BEACON) -> stack green core"),
    ("22", "MON+", "+24 V (X2:3) + station core 15 (twin ferrule, internal side) -> lid core 5 + J1 trunk core 5 "
     "(twin ferrule, field side): the monitor contacts' common"),
    ("23", "LID", "lid core 6 (NO 33-34) -> U10.8 LID_CLOSED"),
    ("24", "BTMON", "J1 trunk core 6 (beam-tube switch NO): reserved for the supervisor run's per-contact input"),
    ("25", "ESMON", "station core 16 (E-stop NO block): reserved for the supervisor run"),
    ("26", "KYMON", "station core 17 (key switch's 4th contact, NO): reserved for the supervisor run (the XB5AG21 "
     "takes three blocks: open)"),
    # 27-32: the XY2-100 scan controller (issues 549, 551): its J4 STATUS IN and J1 24 V. With the RTC4 fallback, K3
    # and the k3_stop cable serve instead and these stay unwired.
    ("27", "SC_O2", "field side: ao3000 core 6 (the AO3000's alarm contact, +24 V when O2 is OK) + scan status core 1 "
     "(J4 IN1 O2_OK) (twin ferrule)"),
    ("28", "SC_TS", "X3:22 (V4+, TRACE_SAMPLE's coil) -> scan status core 2 (J4 IN2)"),
    ("29", "SC_SOK", "A1 X1 (SAFETY_OK) -> scan status core 3 (J4 IN3)"),
    ("30", "SC_HB", "the host heartbeat (a USB GPIO adapter on the Pi, issue 549's pick) -> scan status core 4 (J4 IN4)"),
    ("31", "SC24+", "+24 V from F3 (2 A; audit 6 E5) -> scan 24 V core 1 (J1 +24 V)"),
    ("32", "SC0V", "0 V from X3:30 -> scan 24 V core 2 (J1 0 V) + scan status core 5 (J4 0V_F) (twin ferrule)"),
]
# spare cores are not landed: left full length, insulated and coiled in the duct (cores.py)

# ------------------------------------------------------------------------------------------------------------------
# 3. The wire list. (node, from, to, size, color, function). Sizes: 14 AWG mains, 12 AWG heater bus, 18 AWG 24 V
#    control, 22 AWG Pi logic (README.md section 1.2). Colors: NFPA 79 / UL 508A practice for US panels.
# ------------------------------------------------------------------------------------------------------------------
AC_L, AC_N, PE, DCP, DC0, EXT, LOG = ("black", "white", "green/yellow", "blue", "white/blue", "orange", "violet")
W = []


RETIRED = {"406-3", "630-1"}      # wire numbers dropped by audit 6 (E1, E2): never reused


def w(node, a, b, size, color, func, note="", new=False):
    """new=True: a wire added to a node that was already numbered; it takes the node's next free number, so the wires
    numbered before keep theirs."""
    W.append(dict(node=str(node), a=a, b=b, size=size, color=color, func=func, note=note, new=new))


# --- 100: mains (EN 60204-1 / NFPA 79: 14 AWG MTW, 15 A branch)
w(100, "X1:1", "Q1:1", "14 AWG", AC_L, "L in, to the main breaker")
w(101, "X1:2", "Q1:3", "14 AWG", AC_N, "N in, to the main breaker")
w(102, "Q1:2", "Q2:1", "14 AWG", AC_L, "L after Q1, to the branch breakers")
w(102, "Q2:1", "Q3:1", "14 AWG", AC_L, "L link (twin ferrule at Q2:1)")
w(102, "Q3:1", "Q4:1", "14 AWG", AC_L, "L link (twin ferrule at Q3:1)")
w(103, "Q1:4", "X1:5", "14 AWG", AC_N, "N after Q1, to the N terminals")
w(103, "X1:5", "X1:8", "14 AWG", AC_N, "N link")
w(103, "X1:8", "X1:11", "14 AWG", AC_N, "N link")
w(104, "Q2:2", "X1:4", "14 AWG", AC_L, "L2: the head's supplies")
w(104, "X1:4", "G2:L", "14 AWG", AC_L, "+15 V supply's L (twin ferrule at X1:4)")
w(104, "X1:4", "G3:L", "14 AWG", AC_L, "-15 V supply's L")
w(103, "X1:5", "G2:N", "14 AWG", AC_N, "+15 V supply's N (twin ferrule at X1:5)")
w(103, "X1:5", "G3:N", "14 AWG", AC_N, "-15 V supply's N")
w(105, "Q3:2", "X1:7", "14 AWG", AC_L, "L3: control supplies")
w(105, "X1:7", "G1:L", "14 AWG", AC_L, "24 V control supply's L (twin ferrule at X1:7)")
w(105, "X1:7", "G4:L", "14 AWG", AC_L, "Pi 5 V supply's L")
w(103, "X1:8", "G1:N", "14 AWG", AC_N, "24 V control supply's N (twin ferrule at X1:8)")
w(103, "X1:8", "G4:N", "14 AWG", AC_N, "Pi 5 V supply's N")
w(106, "Q4:2", "X1:10", "14 AWG", AC_L, "L4: heater supply")
w(106, "X1:10", "G5:L", "14 AWG", AC_L, "heater supply's L")
w(103, "X1:11", "G5:N", "14 AWG", AC_N, "heater supply's N")
# --- PE (4.0015's bonds; the HDR supplies are Class II: no FG terminal, README.md 2.1)
w("PE", "X1:3", "panel PE stud", "10 AWG", PE, "PE: the cord's earth to the back panel's stud (ring lug); 10 AWG "
  "since it carries a heater fault from the bonds below to X1:9 (audit 6 E1, E8)")
w("PE", "X1:6", "G1:FG", "14 AWG", PE, "PE: 24 V control supply")
w("PE", "X1:12", "G5:FG", "14 AWG", PE, "PE: heater supply")
w("PE", "panel PE stud", "door PE stud", "14 AWG", PE, "bond: door (braid or G/Y with ring lugs)")
w("PE", "panel PE stud", "body PE stud", "14 AWG", PE, "bond: cabinet body")
w("PE", "X1:12", "shield bar", "14 AWG", PE, "PE: the field cables' shield bar (README.md 3.4)")
# 10 AWG bonds from the panel's PE studs to the machine (audit 6 E8, E1; the Jan 4 list's E1-PE: LAPP 4160700 G/Y
# UL1015, ring lugs for M6 and M5, M6 external-tooth washers). The frame is anodized: a serrated T-nut or a star
# washer under each lug. They leave the cabinet through the M25 gland 'pe_bonds' (a multi-hole insert); lengths to
# measure on the machine (the scan box's strap: about 1.4 m, audit 7)
w("PE", "panel PE stud", "panel PE stud 2", "10 AWG", PE, "link: the PE stud (E1) to the bond stud (E2)")
for _to, _what in (("gantry frame (bond point)", "the aluminum frame: a serrated T-nut in a slot, star washer"),
                   ("process box (bond bolt)", "the Wiegmann box: a bond bolt, and a braid across its hinge"),
                   ("laser earth stud", "the laser's own earth stud"),
                   ("chiller (earth point)", "the chiller's chassis earth"),
                   ("head mount (bond point)", "the scan head's mount"),
                   ("scan box earth stud", "the scan controller's 1590D: the Jan 4 list's R6-EARTH strap, M5 hardware")):
    w("PE", "panel PE stud 2", _to, "10 AWG", PE, f"bond: {_what} (audit 6 E8)", "length: measure on the machine")
# --- 200: 24 V control power
w(200, "G1:+V", "X2:1", "14 AWG", DCP, "+24 V from the control supply (sized for its 10 A)")
w(201, "G1:-V", "X2:5", "14 AWG", DC0, "0 V from the control supply")
w(201, "X2:8", "X1:9", "14 AWG", PE, "0 V bonded to PE at one point (earthed control circuit, EN 60204-1 9.4.3); "
  "14 AWG (audit 6 E1): the heater supply now has its own bond (406-4), so no heater fault returns this way",
  "twin ferrule (2 x 2.5 mm2) with the head's 0 V bond at X1:9")
w(200, "X2:2", "A1:A1", "18 AWG", DCP, "G9SE supply +")
w(201, "X2:6", "A1:A2", "18 AWG", DC0, "G9SE supply 0 V")
w(200, "A1:A1", "A1:T33", "18 AWG", DCP, "T33 to +24 V: manual-reset mode (G9SE data sheet p. 11)")
w(200, "X2:2", "G6:Vin+", "18 AWG", DCP, "12 V converter in +")
w(201, "X2:6", "G6:Vin-", "18 AWG", DC0, "12 V converter in -")
w(200, "X2:3", "X3:33", "18 AWG", DCP, "+24 V to the field group (X3 33-38)")
w(201, "X2:7", "X3:25", "18 AWG", DC0, "0 V to the field group (X3 25-30)")
w(201, "X2:7", "X4:20", "18 AWG", DC0, "0 V to the laser common (X4:20, twin ferrule with laser core 4)")
w(201, "X3:39", "X2:7", "18 AWG", DC0, "the instruments' 0 V (X3 39-41, the MCC 128's AGND through 709) to the control "
  "0 V: one wire, so the Pi's ground and the 4-20 mA loops share the 24 V supply's 0 V (audit 6 S1)", new=True)
w(200, "X2:3", "X4:22", "18 AWG", DCP, "+24 V to the monitor contacts' common (X4:22)")
w(200, "X2:3", "X4:9", "18 AWG", DCP, "+24 V to the E-stop's NC3 (K1's coil circuit)")
w(200, "X2:4", "K4:11", "18 AWG", DCP, "+24 V to K4's contact (argon permit)")
w(200, "K4:11", "KA3:11", "18 AWG", DCP, "+24 V link to the VENT relay's COM")
w(200, "KA3:11", "KA4:11", "18 AWG", DCP, "+24 V link to the TRACE_SAMPLE relay's COM")
w(200, "KA4:11", "KA8:11", "18 AWG", DCP, "+24 V link to the BEACON relay's COM")
w(200, "X2:4", "K1:13", "18 AWG", DCP, "+24 V to K1's aux NO (K1_ON)")
w(200, "K1:13", "K2:13", "18 AWG", DCP, "+24 V link to K2's aux NO (LIMIT_OK)")
w(200, "X2:4", "U1:+24V", "18 AWG", DCP, "+24 V to the MOS modules' output side (bridged U1-U8)")
w(201, "X2:8", "U1:0V", "18 AWG", DC0, "0 V to the MOS modules' output side (bridged U1-U8)")
w(201, "X2:8", "KA1:A2", "18 AWG", DC0, "0 V to the relay coils' A2 (bridged KA1-KA8, K3, K4)")
w(201, "X2:6", "K1:A2", "18 AWG", DC0, "0 V to K1's coil")
w(201, "K1:A2", "K2:A2", "18 AWG", DC0, "0 V link to K2's coil")
w(201, "X3:26", "U10.1:IN-", "18 AWG", DC0, "0 V from the field group's top (X3:26) to the opto board's input "
  "common (one terminal for all 12 channels)")
# --- 210: the door's controllers (through the hinge loop)
w(200, "X2:1", "A3:12", "18 AWG", DCP, "SOLO plate: power + (door loop)")
w(201, "X2:6", "A3:11", "18 AWG", DC0, "SOLO plate: power 0 V (door loop)")
w(200, "A3:12", "A4:12", "18 AWG", DCP, "SOLO block: power + (on the door)")
w(201, "A3:11", "A4:11", "18 AWG", DC0, "SOLO block: power 0 V (on the door)")
w(200, "A4:12", "A5:7", "18 AWG", DCP, "CN708: power (24 VAC/VDC, no polarity)")
w(201, "A4:11", "A5:8", "18 AWG", DC0, "CN708: power")
w(200, "X2:1", "A5:10", "18 AWG", DCP, "CN708 relay COM (door loop)")
w(212, "A5:11", "K2:A1", "18 AWG", DCP, "CN708 relay NO -> K2 coil (c3 = No: energized while OK, drops in alarm or "
  "on power loss; manual M4628 p. 2)")
w(213, "A3:2", "SSR1:3", "18 AWG", "red", "SOLO plate OUT1 + (voltage pulse, 14 V) -> SSR1 control + (door loop)")
w(214, "A3:1", "SSR1:4", "18 AWG", "black", "SOLO plate OUT1 - -> SSR1 control -")
w(215, "A4:2", "SSR2:3", "18 AWG", "red", "SOLO block OUT1 + -> SSR2 control +")
w(216, "A4:1", "SSR2:4", "18 AWG", "black", "SOLO block OUT1 - -> SSR2 control -")
w(217, "U11:A+", "A3:10", "Belden 3105A pair", "pair", "RS-485 DATA+ to the SOLO plate (address 1)")
w(218, "U11:B-", "A3:9", "Belden 3105A pair", "pair", "RS-485 DATA- to the SOLO plate")
w(217, "A3:10", "A4:10", "Belden 3105A pair", "pair", "RS-485 DATA+ on to the SOLO block (address 2)")
w(218, "A3:9", "A4:9", "Belden 3105A pair", "pair", "RS-485 DATA-; 120 ohm across A4 9-10 (the bus's far end)")
w(219, "U11:GND", "X2:8", "18 AWG", DC0, "RS-485 reference: the adapter's GND to 0 V, in the door loop (the adapter "
  "is on the door now: audit 6 E11); the pair's shield drain to U11:GND at this end only")
w("USB", "U11:USB", "A2:USB-A", "USB A-A cable (the adapter's own)", "cable", "the SOLOs' bus adapter (on the door) "
  "to a Pi USB port: through the door loop and the A-B duct", "length to check against the adapter's lead; a USB "
  "extension if it is short")
# thermocouples: both legs named, with their colors (audit 6 E18). The harness and the block cable use the US code
# (ASTM E230 / ANSI MC96.1: + yellow, - red); the Labfacility extensions use IEC 60584-3 (+ green, - white). Warm each
# probe by hand before the heaters are connected and see its own reading rise (BENCH-TESTS.md)
for _tc, _src, _to, _pair, _what in (("TC-P", "harness TC-P", "A3", "harness pair 1", "plate TC (PID) straight to "
                                      "the SOLO plate: no copper terminal in the loop"),
                                     ("TC-B", "block cable TC", "A4", "block cable pair", "block TC straight to the "
                                      "SOLO block")):
    w(_tc, f"{_src} + (yellow)", f"{_to}:4", f"type K, {_pair}, + leg", "yellow", f"{_what}: + (chromel)",
      "SOLO input + on 4, - on 5: check on the SOLO's terminal drawing")
    w(_tc, f"{_src} - (red)", f"{_to}:5", f"type K, {_pair}, - leg", "red", f"{_what}: - (alumel; red is minus in "
      "the US code)")
w("TC-L", "harness TC-L + (yellow)", "A5:1", "type K, harness pair 2, + leg", "yellow", "plate TC (limit) straight to "
  "the CN708: + (chromel)", "CN708 input + on 1, - on 2: check on its terminal drawing")
w("TC-L", "harness TC-L - (red)", "A5:2", "type K, harness pair 2, - leg", "red", "plate TC (limit): - (alumel)")
# --- 300: safety (G9SE). The chain's series links between cables are made in X4 (two cores a terminal).
w(301, "A1:T11", "X4:1", "18 AWG", DCP, "safety input 1 source: out to the station")
w(304, "X4:4", "A1:T12", "18 AWG", DCP, "safety input 1 return, from J1 (beam tube, temperature switches)")
w(305, "A1:T21", "X4:5", "18 AWG", DCP, "safety input 2 source")
w(308, "X4:8", "A1:T22", "18 AWG", DCP, "safety input 2 return")
w(311, "A1:T31", "X4:11", "18 AWG", DCP, "reset/feedback: out to the RESET button")
w(312, "X4:12", "A1:T32", "18 AWG", DCP, "reset: back from the RESET button (no contactor feedback on the laser path)")
w(310, "X4:10", "KA6:11", "18 AWG", DCP, "E-stop NC3 -> HEAT_EN relay COM")
w(320, "KA6:14", "K1:A1", "18 AWG", DCP, "HEAT_EN relay NO -> K1 coil")
w(330, "A1:X1", "K3:A1", "18 AWG", DCP, "G9SE aux output (PNP) -> K3 coil")
w(330, "K3:A1", "U10.1:IN+", "18 AWG", DCP, "-> opto SAFETY_OK")
w(330, "U10.1:IN+", "X3:46", "18 AWG", DCP, "-> door-sign relay K5 (option #412)")
w(200, "X2:3", "X3:18", "18 AWG", DCP, "+24 V for the door sign's interlock contact (option #412)")
w(201, "X3:47", "X3:25", "18 AWG", DC0, "K5 coil return to the 0 V field group (option #412)")
w(201, "X2:5", "K3:A2", "18 AWG", DC0, "K3 coil 0 V (bridged with KA1-KA8 A2)")
w(331, "K3:11", "k3stop core 1", "Belden 8723 pair 1", "pair", "K3 COM -> RTC4 LASER pin 9 (/STOP)")
w(332, "K3:12", "k3stop core 2", "Belden 8723 pair 1", "pair", "K3 NC -> RTC4 LASER pin 5 (GND): closed when the chain "
  "is open, so the card stops its list (hw/rtc4.py)")
w(341, "A1:13", "interlock core 1", "interlock cable", "cable", "safety output 1 -> laser interlock channel 1 (pins open "
  "on arrival)")
w(342, "A1:14", "interlock core 2", "interlock cable", "cable", "safety output 1 return")
w(343, "A1:23", "interlock core 3", "interlock cable", "cable", "safety output 2 -> laser interlock channel 2")
w(344, "A1:24", "interlock core 4", "interlock cable", "cable", "safety output 2 return")
w(201, "X2:5", "K4:A2", "18 AWG", DC0, "K4 coil 0 V")
w(345, "X3:45", "K4:A1", "18 AWG", DCP, "room OX-6 alarm relay (closed = O2 OK) -> K4 coil")
# (the room OX-6's ALARM A, X3:37, takes its +24 V from the bridged 33-38 group: no wire of its own)
w(200, "X3:34", "F5:1", "18 AWG", DCP, "+24 V to F5 (0.5 A slow), the room OX-6's feed (audit 6 E16; or "
  "S-O2-SUPPLY's own supply, decision open)", new=True)
# the stack light's power leads (audit 6 E17): gray on core 4 to +24 V at X3:34 (field side), yellow on core 5 to 0 V
# through F6 (1 A slow); with the gray open, PATLITE gives 0.7 A of inrush through the signal lines
w(201, "G1:-V", "F6:1", "18 AWG", DC0, "0 V (G1's second -V screw) -> F6 (1 A slow): the stack light's yellow lead", new=True)
# the water string (audit 6 C4; cooling-cold.md): +24 V, the chiller's alarm contact (closed while healthy), a tap to
# the booster pump's power relay's control input, the flow switch, WATER_OK. J4 is a small box at the flow switch; its
# leads come off the reels' spare lengths (H62023-1, A3092004-1). A push button across the chiller's contact is C2's
# first cure. Lengths: measure on the machine
w(200, "J4:1", "chiller alarm contact (a)", "2-core lead, 20 AWG (spare reel)", "lead", "C4 run 1: +24 V (water core "
  "1) out to the chiller's alarm contact", "the C2 push button goes across the contact, at J4", new=True)
w(640, "chiller alarm contact (b)", "J4:2", "2-core lead, 20 AWG (spare reel)", "lead", "C4 run 1: back from the "
  "contact: +24 V while the chiller is healthy")
w(640, "J4:2", "booster power relay: control +", "2-core lead, 20 AWG (spare reel)", "lead", "C4 run 2: the tap to "
  "the power relay's control input: the booster runs only while the chiller is healthy")
w(201, "booster power relay: control -", "J4:3", "2-core lead, 20 AWG (spare reel)", "lead", "C4 run 3: the relay's "
  "control return, to 0 V on water core 3 (X3:30)", new=True)
w(640, "J4:2", "flow switch C", "20 AWG (in J4)", "lead", "on to the flow switch; its NO comes back on water core 2 "
  "(X3:17, WATER_OK)")
w(230, "K4:14", "KA1:11", "18 AWG", DCP, "argon permit (K4 NO) -> ARGON relay COM")
w(230, "KA1:11", "KA2:11", "18 AWG", DCP, "argon permit -> ARGON_LOW relay COM")
w(230, "KA2:11", "U10.6:IN+", "18 AWG", DCP, "argon permit -> opto ROOM_O2_OK (replaces io-list G-08's second NO: "
  "K4 is drawn with one CO)")
# --- 400: heater power, as PR 500 install/power.md section 1 draws it (audit 6 E4): 10 AWG from the supply to F1 (a
#     20 A B-curve breaker), one pole of K1 and of K2 a zone, the bus on each SSR's terminal 2 and the heaters on its
#     terminal 1 (E14: the Crydom D1D20's output is 1 (-) and 2 (+), its input 3 (+) and 4 (-)), and a 5 A fuse a
#     heater (X3:1-4, 9-12). Both zone leads go bare under F1's load clamp (E10: no ferrules in the breakers)
w(400, "G5:+V", "F1:1", "10 AWG", "red", "heater supply + -> F1 line (20 A B-curve, FAZ-B20-1-NA-L-SP)", "PR 500 asks "
  "for under 0.3 m: with F1 on rail A it is longer (the length column). UL 1015, 105 C (the Jan 4 list's "
  "A8-A494-4-PR-500 since Dec 31: SAB 31671187 red), 18 C over the 87 C audit 6 models in a duct at the supply's 36.5 A "
  "limit (elec_conductor_protection.py)")
w(401, "F1:2", "K1:1", "12 AWG", "red", "F1 load -> K1 pole 1 line (zone 1, plate)", "bare, with 401-2, under F1's load "
  "clamp")
w(401, "F1:2", "K1:3", "12 AWG", "red", "F1 load -> K1 pole 2 line (zone 2, block)")
w(402, "K1:2", "K2:1", "12 AWG", "red", "K1 pole 1 load -> K2 pole 1 line (zone 1)")
w(407, "K1:4", "K2:3", "12 AWG", "red", "K1 pole 2 load -> K2 pole 2 line (zone 2)")
w(403, "K2:2", "SSR1:2", "12 AWG", "red", "zone 1 bus -> SSR1 output terminal 2 (+)")
w(408, "K2:4", "SSR2:2", "12 AWG", "red", "zone 2 bus -> SSR2 output terminal 2 (+)")
w(404, "SSR1:1", "X3:1", "12 AWG", "red", "SSR1 output terminal 1 (-, switched) -> the plate heaters' fuses (X3 1-4, "
  "feed side bridged)")
w(405, "SSR2:1", "X3:9", "12 AWG", "red", "SSR2 output terminal 1 -> the block heaters' fuses (X3 9-12)")
w(406, "X3:5", "G5:-V", "12 AWG", "black", "plate heaters - (X3 5-8 bridged) -> heater supply -V (first screw)")
w(406, "X3:13", "G5:-V", "12 AWG", "black", "block heaters - (X3 13-16 bridged) -> heater supply -V (second screw)")
# 406-3 (G5:-V -> X2:7 in 18 AWG) is gone (audit 6 E1): the heater supply's minus is bonded straight to PE instead
w(406, "G5:-V", "X1:9", "10 AWG", PE, "heater supply -V (third screw) bonded straight to PE: a heater shorted to its "
  "sheath returns through the 10 AWG bonds and this wire, not through the control 0 V (audit 6 E1)",
  "X1:9's second clamp; 201-2 and the head's bond share the first")
# --- 500: the Pi's outputs: GPIO (X5) -> MOS module -> relay coil -> field
OUTS = [(1, 17, "ARGON"), (2, 27, "ARGON_LOW"), (3, 22, "VENT"), (4, 23, "TRACE_SAMPLE"), (5, 24, "VIBRATOR"),
        (6, 25, "HEAT_EN"), (7, 4, "LEDS"), (8, 18, "BEACON")]
PIN_OF = {2: 3, 3: 5, 4: 7, 14: 8, 15: 10, 17: 11, 18: 12, 27: 13, 22: 15, 23: 16, 24: 18, 25: 22, 7: 26, 5: 29,
          6: 31, 19: 35, 16: 36, 20: 38, 21: 40}
for k, g, nm in OUTS:
    w(500 + k, f"X5:{PIN_OF[g]}", f"U{k}:IN+", "22 AWG", LOG, f"GPIO {g} ({nm}) -> MOS module {k} input")
    w(510 + k, f"U{k}:OUT", f"KA{k}:A1", "18 AWG", DCP, f"MOS module {k} output -> relay KA{k} coil ({nm})")
w("GND", "X5:6", "U1:IN-", "22 AWG", "black", "Pi GND -> MOS modules' input common (bridged U1-U8)")
w(206, "X2:15", "U1:5V", "22 AWG", "red", "+5 V to the MOS modules' 5 V side (bridged; Weidmüller 8937920000, 9 mA "
  "each)", "terminal names to check on the module (README.md 2.3)")
w(521, "KA1:14", "X3:19", "18 AWG", DCP, "ARGON -> G-01")
w(522, "KA2:14", "X3:20", "18 AWG", DCP, "ARGON_LOW -> G-02")
w(523, "KA3:14", "X3:21", "18 AWG", DCP, "VENT -> G-03")
w(524, "KA4:14", "X3:22", "18 AWG", DCP, "TRACE_SAMPLE -> G-04")
w(525, "KA5:11", "X3:23", "18 AWG", DCP, "VIBRATOR COM -> motor (released: COM-NC shorts it, the brake)")
w(526, "G6:Vout+", "KA5:14", "18 AWG", "red", "+12 V on the VIBRATOR relay's NO")
w(527, "G6:Vout-", "KA5:12", "18 AWG", "black", "12 V return on the relay's NC (the brake, io-list G-09)")
w(527, "G6:Vout-", "X3:31", "18 AWG", "black", "12 V return -> motor's other lead (twin ferrule at G6)")
w(528, "F4:2", "KA7:11", "22 AWG", "red", "+5 V, fused, on the LEDS relay's COM (the LEDD1B trigger is TTL; README.md "
  "3.6)", "F4 keeps a short in the trigger cable from taking the Pi's 5 V down")
w(529, "KA7:14", "X3:24", "22 AWG", "red", "LEDS -> the drivers' trigger")
w(206, "X2:16", "X3:32", "22 AWG", "black", "trigger return (Pi GND)")
w(530, "KA8:14", "X4:21", "18 AWG", DCP, "BEACON -> stack green (SAFE TO OPEN)")
# --- 600: inputs: field / panel -> opto -> GPIO (X5)
# GPIO 16 and 20 belong to the MCC 128 (reset, IRQ): LASER_EMISSION moves to GPIO 5 and LIMIT_OK to GPIO 6, and
# SIGN_LIT leaves the GPIO for the MCC 128's CH6 (audit 6 E2; PR 669's control/ftctl/hw/pinode.py)
INS = [(1, 14, "SAFETY_OK", "A1:X1 (wired above)"), (2, 15, "LASER_PS_ACTIVE", "X4:18"), (3, 5, "LASER_EMISSION", "X4:19"),
       (4, 19, "LASER_READY", "X4:17"), (5, 6, "LIMIT_OK", "K2:14"), (6, 21, "ROOM_O2_OK", "argon permit (wired above)"),
       (7, 2, "WATER_OK", "X3:17"), (8, 3, "LID_CLOSED", "X4:23"), (9, 7, "K1_ON", "K1:14")]
for k, g, nm, src in INS:
    if not src.endswith("(wired above)"):
        w(600 + k, src, f"U10.{k}:IN+", "18 AWG", EXT if src in ("X4:17", "X4:18", "X4:19") else DCP,
          f"{nm} -> opto {k} input +", "orange: the laser's own 24 V, live with the cabinet off" if src in
          ("X4:17", "X4:18", "X4:19") else "")
    w(620 + k, f"U10.{k}:C", f"X5:{PIN_OF[g]}", "22 AWG", LOG, f"opto {k} collector -> GPIO {g} {nm} (pulled low "
      "when the input is on; ftctl reads it active-low, pull_up=True)")
w("GND", "X5:9", "U10.1:E", "22 AWG", "black", "Pi GND -> the opto board's emitter common (one terminal)")
# pull-ups: the Pi's own ~50 kOhm pull-up gives only ~50-66 uA, too weak against noise on a 0.3 m lead, so each input
# gets 10 kOhm to 3.3 V (0.33 mA) on the breakout's solder pads; the LTV-847 sinks 2.4 mA at its 50 % minimum CTR with
# 4.9 mA in (source: Lite-On data sheet; estimate for the input current). GPIO 2 and 3 already have the Pi's
# 1.8 kOhm pull-ups (README.md 2.2)
for k, g, nm, src in INS:
    if g in (2, 3):
        continue
    w("PU", f"X5:{PIN_OF[g]}", "X5:1", "10 kOhm 0.25 W resistor", "-", f"pull-up: GPIO {g} ({nm}) to 3.3 V",
      "on X5's pads (3 a pin at 0.1 in.); the resistors' far legs on a bare bus wire to pin 1's pads")
# SIGN_LIT (option #412) on the MCC 128's CH6: 24 V through 33 kOhm, 10 kOhm CH6 to AGND -> 5.6 V when lit (PR 669)
w(610, "X3:48", "A2:MCC128 CH6", "22 AWG", "white", "SIGN_LIT (the door sign's interlock NO, option #412) -> MCC 128 "
  "CH6 through a 33 kOhm resistor in series at the MCC end (no GPIO: PR 669's pinode.py)", "X5:36 and X5:38 (GPIO 16, "
  "20) stay empty: the MCC 128's")
w("R", "A2:MCC128 CH6", "A2:MCC128 AGND", "10 kOhm 0.25 W resistor", "-", "SIGN_LIT divider's lower leg (CH6 to AGND)")
# --- 700: analog and thermocouples (MCC 128, MCC 134)
w(701, "X3:44", "A2:MCC128 CH0", "22 AWG twisted with 709", "white", "AO3000 4-20 mA -> 1-5 V on a 250 ohm 0.1 % shunt "
  "(CH0-AGND)")
w(702, "X3:43", "A2:MCC128 CH1", "22 AWG twisted with 709", "white", "exhaust OX-6 4-20 mA (shunt CH1-AGND)")
w(703, "X3:42", "A2:MCC128 CH2", "22 AWG twisted with 709", "white", "room OX-6 4-20 mA (shunt CH2-AGND)")
w(709, "X3:39", "A2:MCC128 AGND", "22 AWG", "black", "the instruments' 0 V to AGND: the shunts' reference (one wire)")
for _tc, _ch, _what in (("TC0", 0, "window ring (gland tc_ch0)"), ("TC1", 1, "beam tube (gland tc_ch1)"),
                        ("TC2", 2, "box air, MON6 probe (gland tc_ch2)"), ("TC3", 3, "stage body (gland tc_ch3)")):
    w(_tc, f"{_what.split(' (')[0]} extension + (green)", f"A2:MCC134 CH{_ch}H", "type K extension, + leg", "green",
      f"{_what} -> MCC 134 ch{_ch} H: + (IEC 60584-3: green is plus)")
    w(_tc, f"{_what.split(' (')[0]} extension - (white)", f"A2:MCC134 CH{_ch}L", "type K extension, - leg", "white",
      f"{_what} -> MCC 134 ch{_ch} L: - (white is minus in the IEC code)")
# --- 900: +-15 V and 5 V
w(900, "G2:+V", "X2:9", "14 AWG", "red", "+15 V")
w(901, "G2:-V", "X2:11", "14 AWG", "black", "+15 V supply's - = the midpoint (0 V head)")
w(901, "G3:+V", "X2:11", "14 AWG", "black", "-15 V supply's + = the midpoint (twin ferrule at X2:11)")
w(902, "G3:-V", "X2:13", "14 AWG", "violet", "-15 V")
w(901, "X2:12", "X1:9", "14 AWG", PE, "the head's 0 V (the +-15 V midpoint) bonded to PE at the star point (audit 6 E3; "
  "waits on decision 13)", "twin ferrule (2 x 2.5 mm2) with 201-2 at X1:9")
# reverse diodes across each supply's output (audit 6 E3): a 15SQ045-class Schottky, cathode to +V, on the second
# +V and -V screws, so neither supply is driven backward if the other starts first or one rail shorts
w("D1", "G2:+V", "G2:-V", "15SQ045 diode (D1), cathode to +V", "-", "reverse diode across the +15 V supply")
w("D2", "G3:+V", "G3:-V", "15SQ045 diode (D2), cathode to +V", "-", "reverse diode across the -15 V supply")
w(205, "G4:+V", "A2:USB-C +", "16 AWG", "red", "Pi 5 V through a USB-C power pigtail (5 A; README.md 3.7)")
w(206, "G4:-V", "A2:USB-C -", "16 AWG", "black", "Pi 0 V")
w(205, "G4:+V", "X2:15", "18 AWG", "red", "+5 V to X2:15 (twin ferrule at G4:+V)")
w(205, "X2:15", "F4:1", "22 AWG", "red", "+5 V to F4 (0.5 A fast; audit 6 E5), on rail A beside G4: 528-1 is the fused "
  "piece", new=True)
w(206, "G4:-V", "X2:16", "18 AWG", "black", "Pi GND to X2:16 (twin ferrule at G4:-V)")
w(206, "X2:16", "A2:MCC128 AGND", "18 AWG", "black", "Pi GND = AGND: tied to the instruments' 0 V through 709 and "
  "to the control 0 V at X2", "the single 0 V / PE bond is X2:8 -> X1:9")
# --- 850: the XY2-100 scan controller's STATUS IN and 24 V (issues 549, 551; README.md 3.8)
w(524, "X3:22", "X4:28", "18 AWG", DCP, "TRACE_SAMPLE coil sense -> the scan controller's IN2")
w(330, "A1:X1", "X4:29", "18 AWG", DCP, "SAFETY_OK -> the scan controller's IN3 (one more load on X1: about 5 mA, "
  "estimate)")
w(851, "(USB GPIO adapter, issue 549)", "X4:30", "22 AWG", LOG, "host heartbeat (>= 20 Hz) -> the scan controller's IN4",
  "the adapter is issue 549's choice: open")
w(200, "X3:34", "F3:1", "18 AWG", DCP, "+24 V from the field group's top (X3:34, twin ferrule with F5's feed) -> F3 "
  "(2 A fast, the Jan 4 list's R6-FUSE; audit 6 E5)")
w(852, "F3:2", "X4:31", "18 AWG", DCP, "+24 V, fused, -> the scan controller's J1 (X4:31)")
w(201, "X3:30", "X4:32", "18 AWG", DC0, "0 V from the field group's spare (X3:30) -> the scan controller's J1 and "
  "J4 0V_F")
# --- reserved for the supervisor run (an input per safety contact; README.md 2.4)
for i, (term, what) in enumerate((("X4:24", "beam-tube switch NO 33-34 (BEAM_TUBE_IN)"),
                                  ("X4:25", "E-stop NO block (ESTOP_OK)"), ("X4:26", "key switch KEY_ON (open: station core 17)"),
                                  ("(none)", "spare: lid switch is already on LID_CLOSED"),
                                  ("(none)", "spare"), ("(none)", "spare"))):
    w(810 + i, term, "(input chosen by the supervisor run)", "18 AWG", DCP, f"reserved: {what}",
      "no GPIO is left: an RS-485 input module on the SOLOs' bus (address 3) is the likely home (README.md 2.4)")
# decision 15 (Sterling, Dec 31): K8, the stages' contactor, in the stages box beside the Zaber supply (cores.py "k8",
# "box48", "piston24"). The Jan 4 list called it K3, a name the RTC /STOP relay already has here. Rail B has 0.8 mm
# free, so the k8 cable lands on F7's lower clamp (rail C) and on X3:29's 0 V, not on new X4 terminals. K8 seals in
# through its pole 3 and is picked up by STAGES ON in the box's lid, so turning the E-stop out doesn't power the stages
w(310, "X4:10", "F7:1", "18 AWG", DCP, "E-stop NC3 -> F7 (0.5 A slow), K8's coil feed (decision 15); twin ferrule at "
  "X4:10's internal side. Taken before HEAT_EN, so only the E-stop drops K8, never the program", new=True)


# ------------------------------------------------------------------------------------------------------------------
# 4. Lengths of the panel wires: along the ducts (Manhattan), 75 mm a drop, 100 mm slack (estimate)
# ------------------------------------------------------------------------------------------------------------------
DUCT_V = dict(top=POS["ducts"]["top"]["v"], ab=POS["ducts"]["ab"]["v"], bc=POS["ducts"]["bc"]["v"], cd=105.0)
VD_U = POS["ducts"]["vertical"]["u"]
LOOP = 250.0      # the door's hinge loop (estimate: spiral wrap across the hinge with the door at 110 degrees)


# which face of a device each terminal is on (top / bottom), from the makers' drawings where read (README.md 2):
# breakers: line on top; supplies on rail A: AC in below, DC out on top (estimate); the G9SE: A1-X1 rows on top,
# 13/14 and 23/24 at the bottom (Omron G9SE data sheet p. 12); PLC-RSC bases: coil (A1, A2) below, contact (11, 12,
# 14) on top (estimate); MOS modules: 5 V input side on top, 24 V output side below (estimate); opto inputs: field
# side below, GPIO side on top; X4: field side on top, internal below; X3: field side below, internal on top.
def side(dev, t):
    t0 = t.split()[0] if t else ""
    if dev.startswith("Q"):
        return "top" if t0 in ("1", "3") else "bottom"
    if dev in ("G1", "G2", "G3", "G4"):
        return "bottom" if t0 in ("L", "N", "FG") else "top"
    if dev == "A1":
        return "bottom" if t0 in ("13", "14", "23", "24") else "top"
    if dev.startswith("KA") or dev in ("K3", "K4"):
        return "bottom" if t0 in ("A1", "A2") else "top"
    if dev.startswith("U10."):
        return "bottom" if t0 in ("IN+", "IN-") else "top"
    if dev == "U11":
        return "top" if t0 == "USB" else "bottom"
    if dev.startswith("U"):
        return "top" if t0.startswith("IN") or t0 == "5V" else "bottom"
    if dev == "X4":
        return "top"            # the field side; internal wires use the lower face (see panel_len)
    if dev == "X3":
        return "top"            # internal side (field cores come in below)
    if dev in ("K1", "K2"):
        return "bottom" if t0 in ("2", "4", "6") else "top"
    if dev.startswith("F"):
        return "top" if t0 == "1" else "bottom"      # F1 like Q4: line on top; fuse terminals: feed on top
    return "top"


DUCT_OF = dict(A=dict(top="top", bottom="ab"), B=dict(top="ab", bottom="bc"), C=dict(top="bc", bottom="cd"),
               D=dict(top="cd", bottom="cd"))


def anchor(term, field=False):
    """A terminal reference -> (u, v, duct, door)."""
    dev, _, t = term.partition(":")
    if dev == "panel PE stud":
        return (PX0 + 20.0, PY0 + 20.0, "cd", False)
    if dev == "panel PE stud 2":
        return (PX0 + 15.0, PY0 + 60.0, "cd", False)
    if dev in ("body PE stud", "shield bar"):
        return (CAB_W - 20.0, 30.0, "cd", False)
    if dev == "door PE stud":
        return (20.0, 300.0, "hinge", False)
    if dev not in MODEL_DEV and dev not in NEW_DEV:
        return None
    b = dev_box(dev)
    uc = (b["u0"] + b["u1"]) / 2
    if dev in ("X1", "X2", "X3", "X4") and t.split()[0].isdigit():
        n = dict(X1=12, X2=16, X3=48, X4=NEW_DEV["X4"]["n"])[dev]
        k = int(t.split()[0]) - 1
        if dev == "X4":
            k //= 2
        uc = b["u0"] + (k + 0.5) * (b["u1"] - b["u0"]) / n
    if b["door"]:
        return (uc, (b["v0"] + b["v1"]) / 2, "door", True)
    vc = (b["v0"] + b["v1"]) / 2
    rail = "A" if vc > 430 else "B" if vc > 240 else "C" if vc > 110 else "D"
    sd = side(dev, t)
    if dev == "X4":
        sd = "top" if field else "bottom"
    if dev == "X3":
        sd = "bottom" if field else "top"
    return (uc, b["v1"] if sd == "top" else b["v0"], DUCT_OF[rail][sd], False)


LEFT_U = PX0 + 4.0       # wires may also cross between the A-B and B-C ducts (and up to the top duct) at the panel's
                         # left edge, beside the rails' end clamps (estimate)


def duct_path(ua, da, ub, db):
    """Length along the ducts between (ua on duct da) and (ub on duct db)."""
    if da == db:
        return abs(ua - ub)
    right = (VD_U - ua) + (VD_U - ub) + abs(DUCT_V[da] - DUCT_V[db])
    if "cd" in (da, db):
        return right
    left = (ua - LEFT_U) + (ub - LEFT_U) + abs(DUCT_V[da] - DUCT_V[db])
    return min(right, left)


def panel_len(a, b):
    pa, pb = anchor(a), anchor(b)
    if pa is None or pb is None:
        return None
    if a.startswith("door PE") or b.startswith("door PE"):
        return 400.0                     # a braid across the hinge (estimate)
    (ua, va, da, door_a), (ub, vb, db, door_b) = pa, pb
    if door_a and door_b:
        return round(abs(ua - ub) + abs(va - vb) + 150.0, -1)
    if door_a or door_b:                 # along the door to the hinge, the loop, then the A-B duct from its left end
        (ud, vd, _, _), (uo, vo, do, _) = (pa, pb) if door_a else (pb, pa)
        L = ud + LOOP + abs(vd - DUCT_V["ab"]) + abs(DUCT_V[do] - vo) + duct_path(PX0, "ab", uo, do)
        return round(L + 150.0, -1)
    L = abs(DUCT_V[da] - va) + abs(DUCT_V[db] - vb) + duct_path(ua, da, ub, db)
    return round(L + 150.0 + 100.0, -1)


# ------------------------------------------------------------------------------------------------------------------
# 5. Field cables: route (world way points, Manhattan), the run inside the cabinet, need, stock, gland
# ------------------------------------------------------------------------------------------------------------------
def poly(pts):
    return sum(math.dist(p, q) for p, q in zip(pts, pts[1:]))


def gl_world(g):
    gd = GLANDS[g]
    if gd["face"] == "bottom":
        return to_world(gd["u"], -25.0, gd["w"])           # the gland's outer end, 25 below the bottom (est.)
    return to_world(CAB_W + 25.0, gd["v"], gd["w"])        # right face (+y)


CAB_W = 609.6      # the cabinet's width along u (24 in.)
GLANDS = {k: dict(v) for k, v in POS["glands"].items()}
for g in GLANDS.values():
    g.setdefault("status", "drawn")
# new glands (this design): the right side face (+y), 2-4 rows, inside they open into the vertical duct's foot
NEW_GLANDS = [
    ("laser_status", "right", 45.0, 45.0, "M20"), ("j1_trunk", "right", 45.0, 85.0, "M20"),
    ("o2_room", "right", 45.0, 125.0, "M20"), ("lid", "right", 45.0, 165.0, "M20"),
    ("ao3000", "right", 90.0, 45.0, "M20"), ("o2_exh", "right", 90.0, 80.0, "M16"),
    ("water", "right", 90.0, 115.0, "M16"), ("valve_g01", "right", 90.0, 150.0, "M16"),
    ("valve_g02", "right", 135.0, 45.0, "M16"), ("valve_g03", "right", 135.0, 80.0, "M16"),
    ("valve_g04", "right", 135.0, 115.0, "M16"), ("vibrator", "right", 135.0, 150.0, "M16"),
    ("led_trig", "right", 180.0, 45.0, "M16"), ("k3_stop", "right", 180.0, 80.0, "M16"),
    ("tc_ch2", "right", 180.0, 115.0, "M16"), ("tc_ch3", "right", 180.0, 150.0, "M16"),
    ("door_sign", "right", 225.0, 45.0, "M16"), ("scan_status", "right", 225.0, 80.0, "M20"),
    ("scan_24v", "right", 225.0, 115.0, "M16"), ("pe_bonds", "right", 225.0, 150.0, "M25"),
    ("k8", "right", 270.0, 45.0, "M16"),
    ("camera", "bottom", None, None, "M32"),
]
for name, face, v, wv, th in NEW_GLANDS:
    if face == "bottom":
        GLANDS[name] = dict(face="bottom", u=575.0, w=100.0, thread=th, status="new")
    else:
        GLANDS[name] = dict(face="right", v=v, w=wv, thread=th, status="new")

# (key, name, cable part, OD mm, shielded, gland, cabinet end (terminal ref for the inside run), far end, way points
#  from the far end to the gland (world), stock lengths, status, notes)
LZ = -272.6 + 112.6            # the laser's control sockets' height (ft_electrical lz)
BENCH = -272.6
FIELD = []


def fc(key, name, cable, od, shield, gland, inside_to, far, way, stock, status="new", notes="", fixed=False,
       inside=None):
    FIELD.append(dict(key=key, name=name, cable=cable, od=od, shield=shield, gland=gland, inside_to=inside_to,
                      far=far, way=way, stock=stock, status=status, notes=notes, fixed=fixed, inside=inside))


def g_(name):
    return gl_world(name)


def via_right_face(far_pts, gname, y_out=470.0):
    """Way points that bring a cable from a bench-level run up behind the cabinet's right face into gland gname."""
    gx, gy, gz = g_(gname)
    return far_pts + [(gx, y_out, far_pts[-1][2]), (gx, y_out, gz), (gx, gy, gz)]


STOCK_M = (1000, 2000, 3000, 5000, 7500, 10000)
# the drawn cables' stock lengths (ft_electrical.CABLE)
DRAWN_STOCK = dict(xy2=(2000, 3000, 5000), pm15=(3000, 5000), laser=(2000, 3000, 5000), interlock=(3000, 5000),
                   station=(2000, 3000), stack=(2000, 3000), heater=(3000, 5000), fan=(2000, 3000), eth=(2000, 3000),
                   mains_pc=(1800, 3000), mains_cab=(3000,), hose=(3000, 5000), zaber48=(1800,), zaber_ac=(1800,),
                   tc_ext=(5000, 10000))
# the drawn cables (ft_electrical): their routes are the model's; here they get the run inside the cabinet
DRAWN = {c["name"]: c for c in POS["cables"]}


def drawn(key_name, gland, inside_to, notes="", part="(as drawn)"):
    c = next(v for k, v in DRAWN.items() if k.startswith(key_name))
    FIELD.append(dict(key=c["key"], name=c["name"], cable=part, od=None, shield=None, gland=gland,
                      inside_to=inside_to, far=None, way=None, stock=None, status="drawn", notes=notes,
                      fixed=c["fixed"], route=c["route_mm"], extra=c["extra_mm"], drawn_need=c["need_mm"],
                      drawn_stock=c["stock_mm"]))


def build_field():
    drawn("Interlock-station cable", "station", "X4:1",
          "now 18 x 0.5 mm2 (17 + G/Y), not 12 x 0.5: 14 cores used, 3 for the supervisor run's monitor contacts "
          "(cores.py; README section 3); AutomationDirect L602018-1, one 24 ft reel with the J1 trunk and the lid")
    drawn("Stack-light cable", "stack", "X4:21")
    drawn("Laser interlock cable", "interlock", "A1:13", "lands on the G9SE's 13-14, 23-24 directly; the laser end is "
          "open until the 2015 laser arrives")
    drawn("Heater and thermocouple harness", "heater", "X3:1", "its two type K pairs run on to the door (SOLO plate, "
          "CN708): add the door loop to their length")
    drawn("Well-block heater and TC cable", "block", "X3:9", "its type K pair runs on to the SOLO block on the door")
    drawn("Fan cable", "fan", "X3:29")
    drawn("+-15 V cable", "pm15", "X2:10", "AutomationDirect A3092012-1 (LUTZE Silflex, 12 x 20 AWG, overall shield; "
          "the Jan 4 list's cable, audit 6 E3) in place of the drawn 3 x 1.5 mm2: three cores a rail, by pin "
          "(cores.py pm15); the capacitor box (E3-CAPBOX, C15-CAPS) at the head's end",
          part="AutomationDirect A3092012-1 (12 x 20 AWG, overall shield)")
    drawn("Ethernet, the PC to the Pi node", "eth", "A2:ETH", "a patch cord: only the slack counts")
    drawn("Mains cord into the cabinet", "mains", "X1:1")
    for ch, nm in (("ch0", "window ring"), ("ch1", "beam tube")):
        drawn(f"Type K extension cable, {nm}", f"tc_{ch}", "A2:MCC134", "inside run already in the model's need")
    # --- the new cables
    ls = (-350.0, 300.0, LZ)                        # the laser's control socket (position est.; pins open on arrival)
    fc("laser_status", "Laser status and remote cable: Error/Ready, PS active, emission ON, common; remote key; remote "
       "START", "AutomationDirect A3092012-1 (LUTZE Silflex, 12 x 20 AWG, overall shield; one reel)", 11.4, True, "laser_status", "X4:17",
       "laser control socket (connector and pins open until the 2015 laser arrives)",
       [ls, (-200.0, 300.0, LZ), (-200.0, 300.0, 25.0), (30.0, 300.0, 25.0), (120.0, 300.0, -60.0),
        (430.0, 300.0, -60.0), (430.0, 470.0, -60.0)], STOCK_M,
       notes="beside the interlock cable as far as x 430, then behind the cabinet to its right face")
    fc("j1_trunk", "Gantry safety trunk: J1 (beam-tube switch, four temperature switches) to the cabinet",
       "AutomationDirect L602018-1 (Lapp OLFLEX 190, 18 x 20 AWG incl. G/Y; the station's reel)", 12.4, False, "j1_trunk", "X4:3",
       "J1 junction box on the gantry beside the beam-tube switch (position est.)",
       [(140.0, -30.0, 300.0), (240.0, -30.0, 300.0), (240.0, 212.0, 300.0), (260.0, 212.0, 300.0),
        (260.0, 212.0, 50.0), (260.0, 470.0, 50.0)], STOCK_M,
       notes="down the back-right post with the +-15 V cable")
    lid = bbox("Lid interlock: Omron D4NS-2CF")      # the model's name; bought as the D4NS-4CF (M20 entry)
    fc("lid", "Lid switch cable: D4NS NC1, NC2 to the chain, NO to LID_CLOSED",
       "AutomationDirect L602018-1 (Lapp OLFLEX 190, 18 x 20 AWG incl. G/Y; the station's reel)", 12.4, False, "lid", "X4:2", "lid switch D4NS, conduit entry (model)",
       [((lid[0] + lid[3]) / 2, (lid[1] + lid[4]) / 2, lid[2]), (200.0, -122.0, lid[2]), (200.0, -122.0, -235.0),
        (350.0, -122.0, -235.0), (350.0, 230.0, -235.0), (350.0, 230.0, -75.0), (350.0, 470.0, -75.0)], STOCK_M,
       notes="with the heater harness along the bench front and up behind the PC")
    g01 = bbox("Gas panel: argon main valve G-01, 24 VDC NC, DIN plug (McMaster 8077K237): din plug")
    o2r = bbox("Room O2 monitor G-07, on the gas panel's face (Macurco OX-6): box 4x4")
    gp_run = [(-380.0, -300.0, -200.0), (-380.0, -300.0, -260.0), (430.0, -300.0, -260.0), (430.0, 470.0, -260.0)]
    fc("valve_g01", "Valve cable G-01 (argon main, DIN plug)", "AutomationDirect H11131603-1 (SJOOW 16/3; one reel)", 8.6, False,
       "valve_g01", "X3:19", "G-01's DIN 43650-A plug (model)",
       [(g01[3], (g01[1] + g01[4]) / 2, (g01[2] + g01[5]) / 2), (-380.0, -220.0, 160.0), (-380.0, -300.0, 160.0)]
       + gp_run, STOCK_M, notes="down the gas panel's right edge, along the bench's front under the base frame, "
       "back past the PC to the cabinet (shared with G-02, G-03 and the room OX-6)")
    j2 = (-470.0, -305.0, -100.0)                   # J2 on the gas panel's back face (position est.)
    for k, (nm, ref) in enumerate((("G-02 (argon low flow)", "Gas panel: argon low-flow valve G-02"),
                                   ("G-03 (vent)", "Gas panel: vent valve G-03"))):
        fc(f"valve_g0{k + 2}", f"Valve cable {nm}: from J2 on the gas panel", "AutomationDirect H11131603-1 (SJOOW 16/3; one reel)", 8.6, False, f"valve_g0{k + 2}", f"X3:{20 + k}", "J2 junction box on the gas panel (the "
           "coil's 18 in. leads come to it in liquid-tight conduit)", [j2, (-380.0, -305.0, -100.0)] + gp_run, STOCK_M)
    g04 = bbox("Trace-cell isolation valve G-04, 24 VDC NC (ASCO 8262G022): conduit hub")
    fc("valve_g04", "Valve cable G-04 (trace-cell isolation): from J3 at the valve", "AutomationDirect H11131603-1 (SJOOW 16/3; one reel)", 8.6, False, "valve_g04", "X3:22", "J3 junction box on G-04's conduit hub (model hub)",
       [((g04[0] + g04[3]) / 2, g04[4], (g04[2] + g04[5]) / 2), (-205.0, 470.0, -175.0), (430.0, 470.0, -175.0)],
       STOCK_M, notes="along the bench's back behind the analyzer and the exhaust line")
    fc("o2_room", "Room O2 monitor G-07 (OX-6): 24 V, 4-20 mA, alarm relay", "AutomationDirect A3092012-1 (LUTZE Silflex, 12 x 20 AWG, overall shield; one reel)", 11.4, True, "o2_room", "X3:42", "OX-6's 4 x 4 box on the gas panel's face (model)",
       [((o2r[0] + o2r[3]) / 2, o2r[4], o2r[2]), (-380.0, -300.0, o2r[2])] + gp_run, STOCK_M)
    o2e = bbox("Exhaust percent O2 transmitter G-06, facing the HEPA's discharge (Macurco OX-6): box 4x4")
    fc("o2_exh", "Exhaust O2 transmitter G-06 (OX-6): 24 V, 4-20 mA", "AutomationDirect A3092004-1 (LUTZE Silflex, 4 x 20 AWG, overall shield; with G6)",
       8.0, True, "o2_exh", "X3:43", "OX-6's 4 x 4 box on its stand by the HEPA (model)",
       [((o2e[0] + o2e[3]) / 2, o2e[4], o2e[5]), ((o2e[0] + o2e[3]) / 2, 400.0, o2e[5]), (430.0, 400.0, o2e[5]),
        (430.0, 470.0, o2e[5])], STOCK_M, status="later (G6)")
    ao = bbox("Trace O2 analyzer, Alpha Omega Series 3000 bench-top (G5): cord grips")
    fc("ao3000", "Trace O2 analyzer G-05 (AO3000): 24 V (29, 30), 4-20 mA (12, 13)", "AutomationDirect A3092012-1 (LUTZE Silflex, 12 x 20 AWG, overall shield; one reel)", 11.4, True, "ao3000", "X3:44", "AO3000's rear cord grips (model)",
       [((ao[0] + ao[3]) / 2, ao[4], (ao[2] + ao[5]) / 2), ((ao[0] + ao[3]) / 2, 470.0, (ao[2] + ao[5]) / 2),
        (430.0, 470.0, (ao[2] + ao[5]) / 2)], STOCK_M)
    fc("water", "Head cooling-water flow switch (H-03), in the return hose", "AutomationDirect A3092004-1 (LUTZE Silflex, 4 x 20 AWG, overall shield; B0423's reel)", 8.0, True, "water", "X3:17", "flow switch in the return hose at the bench's front right (est.)",
       [(290.0, -300.0, -150.0), (350.0, -300.0, -150.0), (350.0, 230.0, -150.0), (350.0, 230.0, -75.0),
        (350.0, 470.0, -75.0)], STOCK_M, notes="the flow switch itself is not chosen (io-list H-03)")
    vb = bbox("Vibration motor cable, Kabeltronik PURtronic Highflex 2 x 0.14 mm2, rolling loop (M3)")
    fc("vibrator", "Vibration motor (M3) cable, on from the box's back-wall gland", "Kabeltronik PURtronic Highflex "
       "2 x 0.14 mm2 (as drawn inside the box)", 4.0, False, "vibrator", "X3:23", "box back wall's spare M16 gland "
       "(model: the drawn cable ends here)",
       [((vb[0] + 10.0), vb[4], 30.0), ((vb[0] + 10.0), 290.5, -10.0), (130.0, 290.5, -10.0), (240.0, 290.5, 35.0),
        (240.0, 470.0, 35.0)], STOCK_M, notes="one length from the motor: order the drawn rolling-loop part plus this "
       "run; 0.75 A over 2 x ~2.5 m of 0.14 mm2 drops ~0.5 V (estimate)")
    led = bbox("LED drivers: Thorlabs LEDD1B (2), for MON2 and MON3")
    fc("led_trig", "LED drivers' trigger (LEDS relay, +5 V TTL) to the two LEDD1B MOD IN jacks",
       "LAPP OELFLEX CLASSIC 110 CY 2X0.75 (1135802)", 7.4, True, "led_trig", "X3:24",
       "a BNC tee at the drivers, then two RG58 jumpers to MOD IN (model: drivers on the bench front)",
       [((led[0] + led[3]) / 2, led[4], led[5]), (350.0, led[4], led[5]), (350.0, 230.0, -150.0),
        (350.0, 470.0, -150.0)], STOCK_M, status="later (MON2, MON3)")
    pc_rtc = (583.0, 330.0, BENCH + 31.0)            # A6: the RTC breakout box behind the PC (position est.)
    fc("k3_stop", "K3 to the RTC4's /STOP: one shielded pair to the RTC breakout box (A6)", "Belden 8723 (2 pairs "
       "22 AWG, foil)", 4.1, True, "k3_stop", "K3:11", "A6, the RTC breakout box behind the PC (est.)",
       [pc_rtc, (583.0, 470.0, pc_rtc[2])], STOCK_M, status="fallback (RTC4)",
       notes="only with the RTC4 fallback (issue 551); bom-rows W36")
    sc = (560.0, 300.0, BENCH + 60.0)              # the scan controller's 1590D at P3 on the bench (issue 551; est.)
    fc("scan_status", "Scan controller STATUS IN (J4): IN1 O2_OK, IN2 TRACE_SAMPLE, IN3 SAFETY_OK, IN4 heartbeat, 0V_F",
       "AutomationDirect A3092012-1 (LUTZE Silflex, 12 x 20 AWG, overall shield; one reel)", 11.4, True, "scan_status",
       "X4:27", "the scan controller's J4 (Hammond 1590D at P3; position est.)",
       [sc, (560.0, 470.0, sc[2])], STOCK_M, notes="room for issue 551's board; the RTC4 fallback uses k3_stop instead")
    fc("scan_24v", "Scan controller 24 V in (J1)", "AutomationDirect H62023-1 (Helukabel, 5 x 20 AWG; the stack "
       "light's reel, B0424)", 8.1, False, "scan_24v", "X4:31", "the scan controller's J1 (P3; position est.)",
       [sc, (560.0, 470.0, sc[2])], STOCK_M)
    bx = bbox("Box-air thermocouple, 1/16 in. sheathed type K probe (MON6)")
    fc("tc_ch2", "Type K extension, box-air probe to the MCC 134 ch2", "Labfacility XS-752-D (as C7)", 4.0, False,
       "tc_ch2", "A2:MCC134", "box-air probe's cold end behind the back wall (model) + IM-K-F socket",
       [((bx[0] + bx[3]) / 2, bx[4], bx[5]), (240.0, bx[4], 35.0), (240.0, 470.0, 35.0)], (5000, 10000),
       status="later (MON6)")
    zs = bbox("Zaber X-VSR20A knob, M8 receptacles, terminal block, LED")
    fc("tc_ch3", "Type K extension, stage-body patch to the MCC 134 ch3 (patch not drawn: position est.)",
       "Labfacility XS-752-D (as C7)", 4.0, False, "tc_ch3", "A2:MCC134", "a patch TC on the vertical stage (est.)",
       [((zs[0] + zs[3]) / 2, zs[4], zs[5]), (240.0, 290.5, -150.0), (240.0, 470.0, -150.0)], (5000, 10000),
       status="later (MON)")
    fc("door_sign", "Door-sign cable (option #412): K5 coil from G9SE X1, SIGN_LIT back", "LAPP OELFLEX CLASSIC 110 "
       "5G0.5 (1119005)", 6.4, False, "door_sign", "X3:48", "the door-sign box by the strip doors (room layout: "
       "measure)", None, (5000, 7500, 10000), status="option", notes="length set by the room: measure before "
       "ordering")
    fc("k8", "K8 coil cable (decision 15): the E-stop's NC3 out to the stages' contactor in the stages box",
       "Lapp OLFLEX 190, 4 x 20 AWG (3 + G/Y), AutomationDirect L602004-1 (the Jan 4 list's D15-K8-CABLE)", 7.4, False,
       "k8",
       "F7:2", "the stages box beside the Zaber PS14S on the bench (measure)", None, (2000, 3000, 5000),
       status="new (decision 15)", notes="length set by where the PS14S sits: measure before cutting. Core 1 feeds "
       "K8's coil through STAGES ON or K8's seal-in, and STAGES_ON's contact; core 3 is spare (STAGES_ON goes to the "
       "Teensy board on the piston cable)")
    cam = bbox("Layer camera: Raspberry Pi HQ Camera, CS mount (MON1)")
    fc("camera", "Layer camera link: CSI-2 over HDMI (an extension pair at each end)", "HDMI cable, 2 m class, CL2 "
       "(est.)", 7.0, True, "camera", "A2:CAM0", "the HQ camera on its post (model)",
       [((cam[0] + cam[3]) / 2, cam[4], cam[5]), (-128.0, 212.0, cam[5]), (260.0, 212.0, cam[5]),
        (260.0, 212.0, 50.0), (537.0, 212.0, 50.0)], (2000, 3000, 5000),
       status="later (MON1)", notes="a ribbon would need ~2.5 m: too long for CSI-2 on FPC; the HDMI plug passes the M32 gland's body before "
       "its seal goes on (README 3.7)")


def inside_len(gland, term):
    """Gland -> terminal along the cabinet's ducts (mm, Manhattan)."""
    gd = GLANDS[gland]
    pa = anchor(term, field=True) if term.split(":")[0] in MODEL_DEV or term.split(":")[0] in NEW_DEV else None
    if pa is None:
        pa = (300.0, 330.0, "ab", False)            # the Pi's terminals (MCC 134/128, Ethernet)
    ut, vt, dt, _ = pa
    if gd["face"] == "bottom":
        ug, vg = gd["u"], 0.0
        L = abs(VD_U - ug) + 40.0
    else:
        ug, vg = CAB_W, gd["v"]
        L = (CAB_W - VD_U)
    L += abs(DUCT_V[dt] - vg) + abs(VD_U - ut) + abs(DUCT_V[dt] - vt)
    return round(L)


def field_rows():
    rows = []
    for c in FIELD:
        g = c["gland"]
        if c["status"] == "drawn":
            route = c["route"]
            extra_model = c["extra"]
            ins = 0 if extra_model else inside_len(g, c["inside_to"])
            ins_cnt = 0 if c["fixed"] else ins
            need = round((route + extra_model + ins_cnt) * 1.05 + (0 if c["fixed"] else 300))
            st = next((s for s in DRAWN_STOCK[c["key"]] if s >= need), None)
            rows.append(dict(key=c["key"], cable=c["name"], part=c["cable"], od_mm="", gland=g,
                             thread=GLANDS[g]["thread"], gland_status=GLANDS[g]["status"], far_end="(as drawn)",
                             route_mm=route, inside_mm=ins, need_mm=need, stock_mm=st,
                             drawn_need_mm=c["drawn_need"], drawn_stock_mm=c["drawn_stock"],
                             change=("stock " + str(c["drawn_stock"]) + " -> " + str(st)) if st != c["drawn_stock"]
                             else "", basis="route: model; inside run: model (ducts); rule as ft_electrical",
                             status="drawn", notes=c["notes"]))
            continue
        if c["way"] is None:
            route = None
        else:
            pts = list(c["way"]) + [g_(g)]
            route = round(poly(pts))
        ins = inside_len(g, c["inside_to"])
        need = None if route is None else round((route + ins) * 1.05 + 300)
        st = None if need is None else next((s for s in c["stock"] if s >= need), None)
        rows.append(dict(key=c["key"], cable=c["name"], part=c["cable"], od_mm=c["od"], gland=g,
                         thread=GLANDS[g]["thread"], gland_status=GLANDS[g]["status"], far_end=c["far"],
                         route_mm=route, inside_mm=ins, need_mm=need, stock_mm=st, drawn_need_mm="",
                         drawn_stock_mm="", change="new", basis="route: model way points + estimate; rule as "
                         "ft_electrical (x 1.05 + 300)", status=c["status"], notes=c["notes"]))
    return rows


# off-cabinet cables (no gland): the scope's six signals, the laser's serial line, the photodiode's supply
OFFCAB = []


def oc(key, name, part, a, b, way, stock, notes="", status="new", fixed=False):
    route = round(poly([a] + list(way) + [b])) if way is not None else None
    need = None if route is None else round(route * 1.05 + (0 if fixed else 0))
    st = None if need is None else next((s for s in stock if s >= need), None)
    OFFCAB.append(dict(key=key, cable=name, part=part, route_mm=route, need_mm=need, stock_mm=st, status=status,
                       notes=notes))


def build_offcab():
    sc = bbox("Digitizer: PicoScope 4824A (MON8)")
    xs = lambda ch: sc[0] + 20.0 + "ABCDEFGH".index(ch) * 21.0          # noqa: E731  BNCs across the front (est.)
    ys, zs = sc[1] - 15.0, sc[2] + 19.0                                  # in front of the scope's front face
    pd = bbox("Photodiode branch detector: Thorlabs PDA36A2")
    oc("scope_A", "Scope A: photodiode PDA36A2 BNC -> PicoScope ch A", "RG58 C/U, BNC male both ends (3 m class)",
       ((pd[0] + pd[3]) / 2, pd[4], (pd[2] + pd[5]) / 2), (xs("A"), ys, zs),
       [(-275.0, 212.0, 560.0), (260.0, 212.0, 560.0), (260.0, 212.0, -250.0), (430.0, 212.0, -250.0),
        (430.0, ys, -250.0)], (1000, 2000, 3000, 5000), notes="over the gantry and down the back-right post with "
       "the head's cables, round the scope's side to its front")
    ae = bbox("AE cable to the decoupler, RG58C/U (MON5)")
    oc("scope_B", "Scope B: AE decoupler output -> PicoScope ch B", "RG58 C/U, BNC male both ends (0.5 m class)",
       (420.0, -150.0, BENCH + 20.0), (xs("B"), ys, zs), [(420.0, ys, BENCH + 20.0)], (500, 1000, 2000),
       notes="the decoupler sits on the bench by the scope; the drawn RG58 from the sensor reaches it (its route: "
       f"from z {ae[2]:.0f} at x {ae[0]:.0f} down to the bench and on to x 420, about "
       f"{abs(ae[2] - BENCH) + abs(420 - ae[0]) + 100:.0f} mm, est.)")
    rtc = (583.0, 330.0, BENCH + 15.0)
    oc("scope_C", "Scope C: LASERON copy, A6 breakout -> PicoScope ch C", "RG58 C/U, BNC male both ends (1 m class)",
       rtc, (xs("C"), ys, zs), [(430.0, 330.0, BENCH + 15.0), (430.0, ys, BENCH + 15.0)], (1000, 2000, 3000))
    oc("scope_D", "Scope D: layer marker (RTC4 EXTENSION 1 bit 0), A6 -> PicoScope ch D", "RG58 C/U, BNC male both "
       "ends (1 m class)", rtc, (xs("D"), ys, zs), [(430.0, 330.0, BENCH + 15.0), (430.0, ys, BENCH + 15.0)],
       (1000, 2000, 3000), notes="EXTENSION 1 is the RTC4's 16-bit digital port: a ribbon from it into A6")
    oc("scope_E", "Scope E: laser power monitor (pins 13/14) -> PicoScope ch E", "RG58 C/U, BNC male both ends "
       "(3 m class) + a BNC-to-wire adapter at the laser's connector", (-350.0, 300.0, LZ), (xs("E"), ys, zs),
       [(-200.0, 300.0, LZ), (-200.0, 300.0, BENCH + 15.0), (430.0, 300.0, BENCH + 15.0), (430.0, ys, BENCH + 15.0)],
       (1000, 2000, 3000, 5000), notes="laser end open until the 2015 laser arrives")
    oc("scope_F", "Scope F: BUSY OUT (RTC5 only; the RTC4 has none) -> PicoScope ch F", "RG58 C/U, BNC male both ends "
       "(1 m class)", rtc, (xs("F"), ys, zs), [(430.0, 330.0, BENCH + 15.0), (430.0, ys, BENCH + 15.0)],
       (1000, 2000, 3000), status="RTC5 only", notes="not fitted with the RTC4 (hw/rtc4.py: no BUSY OUT)")
    oc("laser_serial", "Laser RS-232: PC USB -> FTDI USB-RS232 adapter (DB9 M) -> straight DB9 M-F extension -> "
       "laser RS-232 (57,600 8N1)", "USB-RS232 adapter, FTDI chip, 1.8 m + DB9 M-F straight extension, 2 m class",
       (560.0, 270.0, -150.0), (-350.0, 300.0, LZ), [(430.0, 300.0, -150.0), (-200.0, 300.0, -150.0)],
       (1800, 3600), notes="laser end: the standard YLR puts Tx/Rx/common on pins 5/6/7 of its control connector; "
       "the EOS unit's port is open until it arrives")
    oc("pd_supply", "Photodiode +-12 V: Thorlabs LDS12B's own cord to the PDA36A2", "LDS12B (supplied cord; length "
       "to check on arrival)", ((pd[0] + pd[3]) / 2, pd[1], pd[5]), (-330.0, -300.0, BENCH + 30.0),
       [(-330.0, (pd[1] + pd[4]) / 2, pd[5]), (-330.0, -300.0, pd[5])], (1800,), fixed=True,
       notes="down the gantry's left front post to the supply on the bench; check the cord's length")
    oc("permit_reset", "PERMIT RESET (decision 11): the small box beside the station -> the scan controller's box "
       "(R6-RESET-OPTO across J9)", "2 x 22 AWG, shielded (R6-RESET-CABLE; about 3 m)", (0.0, 0.0, 0.0),
       (0.0, 0.0, 0.0), None, (3000, 5000), status="new (decision 11)", notes="route not modeled: measure from the "
       "station to the controller's box. The button's +24 V and 0 V come from the station next door (cores.py "
       "'permit_reset'), so two cores carry the pressed signal and its return, and the lamp needs no third")
    oc("piston24", "Piston cable (decision 15): the stages box (T5, T6, T9) -> the CL42T's P4 and the Teensy "
       "board's STAGES_ON input", "Lapp OLFLEX 190, 4 x 18 AWG (3 + G/Y), 7.9 mm, AutomationDirect L601804-1 (the Jan 4 "
       "list's D15-K8-PISTON-CABLE, 20 ft: about 3 m)",
       (0.0, 0.0, 0.0), (0.0, 0.0, 0.0), None, (3000, 5000), status="new (decision 15)", notes="route not modeled: "
       "measure from the box beside the PS14S to where the CL42T and the Teensy board are mounted. Core 1 is the "
       "piston's +24 V after F8 and K8 pole 2, core 2 its 0 V from G6, core 3 STAGES_ON from K8's aux NO (cores.py "
       "'piston24')")
    oc("ae_supply", "AE decoupler's 28 V supply (Vallen DCPL2 class: 28-30 VDC, 70 mA)", "wall adapter, 28 V (not "
       "chosen)", (420.0, -150.0, BENCH + 20.0), (420.0, -300.0, BENCH), [], (1800,), status="not chosen",
       notes="io-list P-08: no supply is listed for the decoupler")


FERRULE = {"10 AWG": "6 mm2", "14 AWG": "2.5 mm2", "12 AWG": "4 mm2", "16 AWG": "1.5 mm2", "18 AWG": "1.0 mm2",
           "22 AWG": "0.34 mm2"}
BREAKERS = ("Q1", "Q2", "Q3", "Q4", "F1")     # Eaton FAZ: bare stranded wire in the clamps, no ferrules (audit 6 E10)


def ferrule_of(r):
    f = FERRULE.get(r["size"].split(" twisted")[0], "")
    bare = [e for e in (r["a"], r["b"]) if e.split(":")[0] in BREAKERS]
    if not f or not bare:
        return f
    if len(bare) == 2:
        return "none: bare in both breakers (E10)"
    return f"{f}; none at {bare[0]} (bare, E10)"


def write_csv(path, rows, fields=None):
    fields = fields or list(rows[0].keys())
    with open(path, "w", newline="") as f:
        wr = csv.DictWriter(f, fieldnames=fields, lineterminator="\n")
        wr.writeheader()
        for r in rows:
            wr.writerow({k: ("" if r.get(k) is None else r.get(k)) for k in fields})


# ------------------------------------------------------------------------------------------------------------------
# 6. Hole tables: the back panel (from the panel's lower-left corner, as the shop lays it out) and the cabinet body
# ------------------------------------------------------------------------------------------------------------------
TAP = {"M6": "M6 x 1.0 tap, drill 5.0 mm", "M4": "M4 x 0.7 tap, drill 3.3 mm", "M5": "M5 x 0.8 tap, drill 4.2 mm"}
GLAND_HOLE = {"M16": 16.5, "M20": 20.5, "M25": 25.5, "M32": 32.5}   # clearance holes for the glands' metric threads
                                                                     # (the 4.0007 beat's 16.5/20.5/25.5: source)


def back_panel_holes():
    rows = []
    n = 0
    for r, rd in POS["rails"].items():
        for u in rd["u"]:
            n += 1
            rows.append(dict(id=f"R{n}", x_mm=round(u - PX0, 1), y_mm=round(rd["v"] - PY0, 1), feature=TAP["M6"],
                             what=f"DIN rail {r} screw (M6 x 12 pan + DIN 125 washer)", basis="model (positions.json)"))
    k = 0
    for d in ("top", "ab", "bc"):
        dd = POS["ducts"][d]
        for i in range(4):
            k += 1
            u = dd["u0"] + 40.0 + i * (dd["u1"] - dd["u0"] - 80.0) / 3
            rows.append(dict(id=f"D{k}", x_mm=round(u - PX0, 1), y_mm=round(dd["v"] - PY0, 1), feature=TAP["M4"],
                             what=f"wiring duct '{d}' (M4 x 8 pan + washer through the duct's floor)",
                             basis="estimate: 4 a run, 40 mm in from the ends, on the duct's center line"))
    vd = POS["ducts"]["vertical"]
    for i in range(4):
        k += 1
        v = vd["v0"] + 40.0 + i * (vd["v1"] - vd["v0"] - 80.0) / 3
        rows.append(dict(id=f"D{k}", x_mm=round(vd["u"] - PX0, 1), y_mm=round(v - PY0, 1), feature=TAP["M4"],
                         what="wiring duct 'vertical' (M4 x 8 pan + washer)", basis="estimate, as above"))
    h = POS["hrp600"]
    for i, (hx, hz) in enumerate(h["holes_side"]):
        rows.append(dict(id=f"H{i + 1}", x_mm=round(h["u0"] + hx - PX0, 1), y_mm=round(h["v0"] + hz - PY0, 1),
                         feature="Ø4.5 through, deburred both sides", what="HRP-600-24 side mount: M4 x 6 pan from "
                         "behind the panel into the supply's side (check the side holes' depth on Mean Well's "
                         "drawing before choosing the length)", basis="model (Mean Well's side-hole pattern)"))
    rows.append(dict(id="E1", x_mm=20.0, y_mm=20.0, feature=TAP["M5"], what="PE stud: M5 x 20 stainless screw "
                     "from behind, locked with a nut, star washers under each ring lug", basis="estimate (position "
                     "clear of rail D's left end and the duct)"))
    rows.append(dict(id="E2", x_mm=15.0, y_mm=60.0, feature="Ø6.5 through, paint off both faces", what="bond stud: "
                     "M6 x 30 stainless screw from behind, nut-locked, external-tooth washers (the Jan 4 list's "
                     "E1-PE): the six 10 AWG bonds and the link from E1 (audit 6 E8)", basis="estimate: above E1, "
                     "9 mm clear of the heater supply's end (u 69) and below rail C's end clamp"))
    return rows


def body_holes():
    """The cabinet body's gland holes: the bottom (u across from the hinge side, w out from the back) and the new
    right-side holes (v up from the bottom, w out from the back), all from the outside."""
    rows = []
    for g, gd in sorted(GLANDS.items(), key=lambda kv: (kv[1]["face"], kv[1].get("v", 0) or 0, kv[1].get("u", 0) or 0,
                                                         kv[1]["w"])):
        th = gd["thread"]
        if gd["face"] == "bottom":
            pos = dict(face="bottom", a_mm=round(gd["u"], 1), b_mm=round(gd["w"], 1),
                       axes="a: from the hinge-side wall's outside; b: from the back's outside")
        else:
            pos = dict(face="right side", a_mm=round(gd["v"], 1), b_mm=round(gd["w"], 1),
                       axes="a: up from the bottom's outside; b: from the back's outside")
        rows.append(dict(gland=g, thread=th, hole_mm=GLAND_HOLE[th], **pos, status=gd["status"],
                         basis="model (ft_electrical.GLANDS)" if gd["status"] == "drawn" else "this design "
                         "(make_wiring.NEW_GLANDS): 40-45 mm pitch, clear of the door's return and the stand"))
    return rows


def write_cores():
    from cores import CORES, PR510_DELTA
    rows = []
    for key, c in CORES.items():
        for core, cab, far, sig, note in c["rows"]:
            rows.append(dict(cable=key, core=core, cabinet_end=cab, far_end=far, signal=sig, note=note))
    write_csv(OUT / "core-maps.csv", rows)
    return CORES, PR510_DELTA


def md_table(rows, cols, heads=None):
    heads = heads or cols
    out = ["| " + " | ".join(heads) + " |", "|" + "|".join("---" for _ in cols) + "|"]
    for r in rows:
        out.append("| " + " | ".join(str("" if r.get(c) is None else r.get(c)).replace("|", "/") for c in cols) + " |")
    return out


def write_tables(rows, terms, fr, bp, bh, cores, delta):
    L = ["<!-- generated by make_wiring.py: edit the script, not this file -->", "# FT-1 wiring tables (issue 488)",
         "", "Every table here is generated from `make_wiring.py`, `cores.py` and the FT-1 model's positions "
         "(`out/positions.json`). Labels: *model* = read from the FT-1 model; *source* = a maker's document; "
         "*estimate* = a judgment. Lengths in mm.", ""]
    L += ["## 1. Terminal strips", ""]
    for st in ("X1", "X2", "X3", "X4"):
        L += [f"### {st}", ""] + md_table([t for t in terms if t["strip"] == st], ["pos", "level", "label", "use"]
                                           if st == "X4" else ["pos", "label", "use"]) + [""]
    L += ["## 2. Core maps", "", "The laser's end of every laser cable is **open until the 2015 laser arrives**: "
          "the 24-pin generation's pins are shown only to orient the reader.", ""]
    for key, c in cores.items():
        L += [f"### {key}: {c['cable']}", "", f"Cabinet end: {c['ends'][0]}. Far end: {c['ends'][1]}.", ""]
        L += md_table([dict(core=a, cab=b, far=d, sig=e, note=f) for a, b, d, e, f in c["rows"]],
                      ["core", "cab", "far", "sig", "note"], ["core", "cabinet end", "far end", "signal", "note"])
        L += [""]
    L += ["### With PR 510 (the supervisor run's per-contact inputs)", ""]
    L += md_table([dict(a=a, b=b, c=c_, d=d) for a, b, c_, d in delta], ["a", "b", "c", "d"],
                  ["what", "as written here", "with PR 510", "why"]) + [""]
    L += ["## 3. Field cables: route, length, gland", "", "Need = (route + the run inside the cabinet) x 1.05 + 300 "
          "(two 150 mm ends), ft_electrical's rule; stock = the next cut length up. Routes: model way points; the "
          "inside run: along the ducts (model).", ""]
    L += md_table(fr, ["key", "part", "od_mm", "gland", "thread", "gland_status", "route_mm", "inside_mm", "need_mm",
                       "stock_mm", "change"]) + [""]
    L += ["Off-cabinet cables (no gland):", ""]
    L += md_table(OFFCAB, ["key", "cable", "part", "route_mm", "need_mm", "stock_mm", "status", "notes"]) + [""]
    L += ["## 4. Back panel hole table", "", "From the panel's lower-left corner, seen from the front (the "
          "component side), x to the right, y up. The panel is the Saginaw SCE-24P24 (1/8 in. steel; its outline "
          f"{PW:.1f} x {PH:.1f} in this model).", ""]
    L += md_table(bp, ["id", "x_mm", "y_mm", "feature", "what", "basis"]) + [""]
    L += ["## 5. Cabinet body: gland holes", "", "Seen from outside. Hole sizes: the metric thread's clearance "
          "(M16 16.5, M20 20.5, M25 25.5, M32 32.5 mm). Punch, deburr, and fit each gland's locknut inside.", ""]
    L += md_table(bh, ["gland", "thread", "hole_mm", "face", "a_mm", "b_mm", "status", "basis"]) + [""]
    L += ["## 6. Wire list", "", f"{len(rows)} wires; the full list with every function and note is "
          "[`wire-list.csv`](wire-list.csv). Length = along the ducts + 150 mm of ends + 100 mm slack "
          "(estimate).", ""]
    L += md_table(rows, ["wire", "from", "to", "size", "color", "ferrule", "length_mm"]) + [""]
    cuts = hookup_cuts(rows)
    write_csv(OUT / "hookup-cuts.csv", cuts)
    L += ["## 7. Hookup wire from PSC stock: cut lengths", "", "The panel's hookup wire (12-22 AWG) comes from PSC "
          "stock at no cost (issue 488's Dec 17 follow-up), so this sizes cut lengths, not spools: the wire list's "
          "lengths summed by size and color, plus 20% for routing and mistakes (estimate), rounded up to the meter. "
          "The field cables' reels are in section 3. The 16 AWG pair is the Pi's 5 V feed: if the USB-C pigtail's own "
          "lead reaches G4, it isn't cut from stock.", ""]
    L += md_table(cuts, ["size", "color", "wires", "sum_m", "cut_m"]) + [""]
    (OUT / "tables.md").write_text("\n".join(L) + "\n")


def hookup_cuts(rows):
    """The wire list's plain hookup wire (12-22 AWG, not cables, pairs or resistors) by size and color."""
    tot, n = {}, {}
    for r in rows:
        size = r["size"].split(" twisted")[0]
        if not (size.endswith("AWG") and size.split()[0] in ("12", "14", "16", "18", "22")):
            continue
        k = (size, r["color"])
        tot[k] = tot.get(k, 0.0) + float(r["length_mm"] or 0)
        n[k] = n.get(k, 0) + 1
    out = [dict(size=k[0], color=k[1], wires=n[k], sum_m=round(tot[k] / 1000, 1),
                cut_m=math.ceil(tot[k] * 1.2 / 1000)) for k in sorted(tot, key=lambda k: (int(k[0].split()[0]), k[1]))]
    out.append(dict(size="all", color="", wires=sum(n.values()), sum_m=round(sum(tot.values()) / 1000, 1),
                    cut_m=sum(r["cut_m"] for r in out)))
    return out


def main():
    _add_new()
    build_field()
    build_offcab()
    # wire list with lengths and wire numbers
    seq = {}
    ids = {}
    for r in [r for r in W if not r["new"]] + [r for r in W if r["new"]]:
        seq[r["node"]] = seq.get(r["node"], 0) + 1
        while f"{r['node']}-{seq[r['node']]}" in RETIRED:          # a dropped number is never reused
            seq[r["node"]] += 1
        ids[id(r)] = f"{r['node']}-{seq[r['node']]}"
    rows = []
    for r in W:
        L = None if ("resistor" in r["size"] or "diode" in r["size"]) else panel_len(r["a"], r["b"])
        rows.append(dict(wire=ids[id(r)], node=r["node"], from_=r["a"], to=r["b"],
                         size=r["size"], color=r["color"],
                         ferrule=ferrule_of(r),
                         length_mm=L if L else "", function=r["func"], note=r["note"]))
    for r in rows:
        r["from"] = r.pop("from_")
    write_csv(OUT / "wire-list.csv", rows, ["wire", "node", "from", "to", "size", "color", "ferrule", "length_mm",
                                            "function", "note"])
    terms = [dict(strip="X1", pos=p, label=l, use=u) for p, l, u in X1] + \
            [dict(strip="X2", pos=p, label=l, use=u) for p, l, u in X2] + \
            [dict(strip="X3", pos=p, label=l, use=u) for p, l, u in X3] + \
            [dict(strip="X4", pos=p, label=l, use=u, level=("upper" if int(p) % 2 else "lower")) for p, l, u in X4]
    write_csv(OUT / "terminals.csv", terms, ["strip", "pos", "level", "label", "use"])
    fr = field_rows()
    write_csv(OUT / "field-cables.csv", fr)
    write_csv(OUT / "off-cabinet-cables.csv", OFFCAB)
    bp, bh = back_panel_holes(), body_holes()
    write_csv(OUT / "holes-back-panel.csv", bp)
    write_csv(OUT / "holes-cabinet-body.csv", bh)
    cores, delta = write_cores()
    write_tables(rows, terms, fr, bp, bh, cores, delta)
    return rows, terms, fr


if __name__ == "__main__":
    rows, terms, fr = main()
    print(len(rows), "wires;", len(terms), "terminals;", len(fr), "field cables;", len(OFFCAB), "off-cabinet")
    for r in fr:
        print(f"{r['key']:13s} {str(r['route_mm']):>5s} +{str(r['inside_mm']):>4s} -> need {str(r['need_mm']):>5s} "
              f"stock {str(r['stock_mm']):>5s} {r['change']}")
    for r in OFFCAB:
        print(f"{r['key']:13s} {str(r['route_mm']):>5s} need {str(r['need_mm']):>5s} stock {str(r['stock_mm'])}")
