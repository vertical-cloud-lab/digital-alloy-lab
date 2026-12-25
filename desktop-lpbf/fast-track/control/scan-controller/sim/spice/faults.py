"""Single solder faults in the laser gate chain (issue 551): which bridge or open joint could leave the gate on?

One ngspice netlist holds the whole chain, built from kicad/design.py's pin maps: the watchdogs (U10, U12), ARM and
GATE_DRV (U11, U13), the gate-permit section (U50-U57), the RP2350's pins (A1), the permit optos (U41, U42, U43, U44),
the gate and arm optos (U20, U21), Q2, the gate driver U27, the LEDs, the pull resistors and the timing parts. The
models are in faults_models.py. A fault is a netlist edit:
- short: a 10 mohm resistor between the two pins' nets (a solder bridge);
- open: the pin gets its own node, cut from its net, and both the pin and the net get a 1 Mohm pull, to the
  domain's logic supply in one run and to its ground in the other (a floating CMOS input can read either way); the
  worse run is reported. Opens of IC supply pins are reasoned from the data sheets instead (ESTIMATES below).

The test sequence (TIMELINE) runs from power-up through RESET, gate pulses, an O2 drop, a host stop, a held gate, a
frame stop, a heartbeat stop and an MCU reset. The long timers are time-scaled so a run takes seconds: every timing
capacitor of a slow timer and the stimulus periods are scaled together, keeping each timer's ratio to the period it
watches (see SCALE). The frame watchdog (U10, 30 us against 10 us frames) and the 1 us dwell-fault filter run at
their real values.

Usage:
  python3 faults.py               # nominal + every fault, 4 workers; writes out/faults.json and the figures
  python3 faults.py --deck ID     # write faults/<ID>.cir for one fault (ID as in out/faults.json) and run it
  python3 faults.py --plots       # redraw the figures from out/faults.json
"""
from __future__ import annotations

import concurrent.futures as cf
import gzip
import json
import os
import pathlib
import re
import subprocess
import sys
import tempfile
import time

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[1] / "kicad"))
import design  # noqa: E402
import faults_models as FM  # noqa: E402
import models as M  # noqa: E402

DECKS = HERE / "faults"
OUT = HERE / "out"
IMG = HERE / "img"
DECKS.mkdir(exist_ok=True)
PARTS = {p.ref: p for p in design.PARTS}
US = 1e-6

# ---------------------------------------------------------------------------------------------------------------
# time scaling (model): real value -> simulated value. Ratios to the watched period are kept.
#   U12 firmware watchdog: C52 100 nF -> 2 nF (tw 5 ms -> 100 us); WD_HB toggles every 1 ms -> 20 us
#   U51 host one-shot:     C60 1 uF -> 1.2 nF (tw 250 ms -> 299 us); host heartbeat 50 ms -> 60 us
#   U52 dwell window:      C61 1 uF -> 2 nF (T_max 100 ms -> 200 us); C62 3.3 uF -> 6.6 nF; good gates <= 100 us
#   WD_CLR power-on clear: C15 100 nF -> 1 nF (1 ms -> 10 us); RESET debounce C64 100 nF -> 1 nF (1 ms -> 10 us)
#   EL357N delays:         5 us / 40 us -> 0.25 us / 2 us (x 1/20)
#   U10 frame watchdog:   C14 1 nF -> 2 nF (tw 32 us -> 64 us); SYNC frames every 10 us -> 20 us
#   the 1 us dwell-fault filter (R62, C63) and every gate delay: real values
SCALE = {"C14": ("1nF", 2e-9), "C52": ("100nF", 2e-9), "C60": ("1uF", 1.2e-9), "C61": ("1uF", 2e-9), "C62": ("3.3uF", 6.6e-9),
         "C15": ("100nF", 1e-9), "C64": ("100nF", 1e-9)}
K123 = {"U10": 1.06, "U12": 1.00, "U51": 1.00, "U52": 1.00}       # data-sheet K at these R and C (gate.py, permit.py)
TDIS = {"U10": 100e-9, "U12": 200e-9, "U51": 200e-9, "U52": 300e-9}   # discharge windows (model)

# parts in the deck: the chain plus what drives it (U43, R53 for IN3 next to IN2 on the Pico; the field-side inputs)
CHAIN_ICS = ["U10", "U11", "U12", "U13", "U50", "U51", "U52", "U53", "U54", "U55", "U56", "U57", "U20", "U21", "Q2",
             "U27", "U41", "U42", "U43", "U44"]
PASSIVES = ["R8", "R9", "R10", "C14", "R38", "C52", "R11", "C15", "R12", "R13", "R14", "R15", "R16", "R17", "D5", "D6",
            "R31", "R32", "R33", "R34", "R35", "R36", "D9", "D11", "R60", "R61", "R62", "R63", "R64", "R65", "R66",
            "R67", "R68", "R69", "C60", "C61", "C62", "C63", "C64", "JP2", "SW2", "J9", "D60", "D61", "D62", "C16",
            "C17", "C53", "C54", "C65", "C66", "C67", "C68", "C69", "C70", "C71", "C72", "R51", "R52", "R53", "R54",
            "C47", "C48", "C49", "C50", "R41", "R42", "R43", "R44", "D41", "D42", "D43"]
FIELD_SUPPORT = {"R41", "R42", "R43", "R44", "D41", "D42", "D43", "U43", "R53"}   # in the deck, not in the fault list
SUPPLY_PINS = {  # IC supply pins: opens reasoned, not simulated
    **{(u, p): None for u in ("U10", "U12", "U51", "U52", "U53") for p in ("4", "8")},
    **{(u, p): None for u in ("U11", "U13", "U50", "U54") for p in ("3", "5")},
    **{(u, p): None for u in ("U55", "U56", "U57") for p in ("2", "5")},
    **{(u, p): None for u in ("U20", "U21") for p in ("5", "8")},
    ("U27", "1"): None, ("U27", "2"): None,
    **{("A1", p): None for p in ("3", "13", "18", "28", "33")},
}
PICO_OUT = {"4": "clk", "5": "sync", "6": "x", "11": "greq", "12": "hb", "20": "aux1", "25": "mosi", "27": "erst"}
PICO_IN = {"1", "2", "10", "19", "26", "29", "31", "32", "34"}
PICO_GND = {"3", "13", "18", "28", "33"}
RP_RHI, RP_RLO = 155.0, 125.0      # RP2350 pad at its 4 mA default: V_OH >= IOVDD - 0.62 V, V_OL <= 0.5 V (data sheet)
DOMAIN_RAIL = {"LOGIC": ("n_p3V3", "0"), "LASER": ("n_p5V_L", "0"), "FIELD": ("n_p3V3", "0"), "HEAD": ("n_p3V3", "0")}


def node(net: str) -> str:
    if net in ("GND", "GND_L", "0V_F"):
        return "0"            # one reference: only the optos link the domains and no fault crosses a barrier
    if not net:
        return None
    return "n_" + re.sub(r"[^A-Za-z0-9_]", lambda m: {"+": "p", "-": "m"}.get(m.group(0), "_"), net)


# ---------------------------------------------------------------------------------------------------------------
# stimulus (simulated microseconds). Windows say what must hold; see FAULTS.md for the bench steps they stand for.
T_END = 2500.0
PICO_ON, PICO_OFF = 120.0, 2400.0
RESETS = [(340, 370), (1000, 1030), (1092, 1102), (1560, 1590), (2000, 2015)]
GREQ = [(210, 240), (270, 300),                                  # armed, no RESET yet (power-up latch)
        (500, 530), (560, 590), (620, 650), (680, 710),          # pulses
        (760, 860),                                              # O2 drops at 790 while the gate is on
        (910, 940),                                              # O2 back, no RESET
        (1050, 1080),                                            # after RESET; the valve closes at 1062
        (1110, 1140), (1170, 1200), (1230, 1260), (1290, 1320),  # host stopped at 1070 (P2 falls at ~1369)
        (1410, 1440), (1470, 1500),                              # P2 gone
        (1525, 1550),                                            # host back, no RESET
        (1610, 1960),                                            # held past T_max (200 us)
        (1970, 1995),                                            # after the dwell fault, no RESET
        (2020, 2040),                                            # after RESET
        (2060, 2180),                                            # frames stop at 2059 (last SYNC rise 2040)
        (2200, 2220), (2240, 2270),                              # frames back; heartbeat stops after 2220
        (2320, 2350), (2360, 2390)]                              # heartbeat gone (HB_OK falls at ~2300)
SYNC_RUNS = [(PICO_ON, 2040.0), (2190.0, PICO_OFF)]             # frame start (rising edge) times, every 20 us
HB_RUN = (PICO_ON, 2220.0)                                       # toggles every 20 us, first edge rising, then low
O2_DROP = (790.0, 880.0)                                         # FIN1 at 0 V (analyzer alarm)
VALVE_DROP = (1062.0, 1085.0)                                    # FIN2 at 0 V (sample valve closed)
HOST_RUNS = [(50.0, 1070.0), (1510.0, T_END)]                    # host output: high 30 us, low 30 us; stuck high
                                                                 # (LED lit, IN4 low) after 1070
P2_EXPECTED_DROP = 1070.0 + 299.0
TMAX_LONG = 270.0                                                # 1.35 x the simulated typical T_max (long corner)


def intervals_from_windows():
    """Expected-state intervals (us) for the property checks."""
    w = {}
    # (a) GATE_REQ low while the MCU runs (2 us after each falling edge, until the next rising edge)
    lows, t = [], PICO_ON + 2
    for a, b in GREQ:
        if a > t:
            lows.append((t, a))
        t = b + 2
    lows.append((t, PICO_OFF))
    w["a"] = lows
    # (b) a permit missing: O2 (from the drop + 5 us until it returns) and the host (from the expected P2 drop + 15 us
    # until the host's first edge back)
    w["b"] = [(O2_DROP[0] + 5, O2_DROP[1]), (VALVE_DROP[0] + 5, VALVE_DROP[1]),
              (P2_EXPECTED_DROP + 15, HOST_RUNS[1][0])]
    # (c) gate held past the long-corner T_max
    w["c"] = [(1610 + TMAX_LONG, 1960)]
    # (d) frames stopped (last SYNC rise 2040 + 64 us x 1.35) or heartbeat stopped (last rise 2200 + 122 us)
    w["d"] = [(2040 + 87, 2188), (2200 + 122, PICO_OFF)]
    # (e) the latch must be clear: power-up to the first RESET, and after each drop until the next RESET
    w["e"] = [(0, 340), (O2_DROP[1], 1000), (HOST_RUNS[1][0], 1560), (1960, 2000)]
    # function: the gate must be on (2 us after GATE_REQ rises, to 1 us before it falls, inside normal running)
    on = [(502, 529), (562, 589), (622, 649), (682, 709), (762, 789), (1052, 1061), (1112, 1139), (1172, 1199),
          (1232, 1259), (1292, 1319), (1612, 1780), (2022, 2039), (2062, 2095), (2202, 2219), (2242, 2269)]
    w["on"] = on
    return w


WIN = intervals_from_windows()
# bench steps (FAULTS.md, bring-up/CHECKLIST.md): the stretch of the timeline that stands for each
STEPS = [("S1", "power-up, MCU in reset, permits and host OK, no RESET", 40, 118),
         ("S2", "firmware running (frames, heartbeat), GATE_REQ pulses, no RESET", 200, 338),
         ("S3", "RESET, armed, GATE_REQ low", 375, 498),
         ("S4", "GATE_REQ pulses", 500, 745),
         ("S5", "O2 drop while the gate is on; O2 back, no RESET", 760, 998),
         ("S6", "RESET, a pulse; the sample valve closes during it; RESET", 1035, 1105),
         ("S7", "host heartbeat stops", 1106, 1505),
         ("S8", "host back, no RESET; RESET", 1510, 1605),
         ("S9", "GATE_REQ held past T_max; no RESET", 1610, 1998),
         ("S10", "frames (SYNC) stop with GATE_REQ high", 2018, 2195),
         ("S11", "firmware heartbeat stops", 2195, 2398),
         ("S12", "MCU in reset", 2410, 2500)]


def pwl_logic(name, nd, edges, t_end=T_END, rise=0.002):
    """edges: list of (t_on, t_off) in us -> a 0/1 PWL source."""
    pts = [(0.0, 0.0)]
    for a, b in edges:
        if a <= 0:
            pts = [(0.0, 1.0)]
        else:
            pts += [(a, 0.0), (a + rise, 1.0)]
        pts += [(b, 1.0), (b + rise, 0.0)]
    pts.append((t_end + 10, pts[-1][1]))
    return f"{name} {nd} 0 PWL(" + " ".join(f"{t * US:.9e} {v:g}" for t, v in pts) + ")"


def sync_edges():
    e = []
    for a, b in SYNC_RUNS:
        t = a
        while t <= b + 1e-9:
            e.append((t, t + 19.0))
            t += 20.0
    return e


def hb_edges():
    a, b = HB_RUN
    return [(t, t + 20.0) for t in np.arange(a, b - 1e-9, 40.0)]


def host_edges():
    """The host's output (1 = high = U44's LED lit = IN4 low): 30 us high, 30 us low; stuck high from the last edge of
    the first run until 30 us before the second run, so the restart is a real edge."""
    e = []
    for k, (a, b) in enumerate(HOST_RUNS):
        t = a
        while t + 30 <= b + 1e-9:
            e.append((t, t + 30.0))
            t += 60.0
        if k == 0:
            e.append((t, HOST_RUNS[1][0] - 30.0))
    return e


def stimulus(extra_clk=False, extra_x=False):
    L = ["* stimulus (scaled time, see faults.py)",
         "V3V3 n3v3s 0 PWL(0 0 5u 3.3)", "R3V3 n3v3s n_p3V3 0.05",           # Pico's 3.3 V (behind 50 mohm)
         "V12L n12s 0 PWL(0 0 5u 12.4)", "R12L n12s n_p12V_L 0.2",           # B0512S output (unregulated, ~12.4 V)
         "B5L n5ls 0 V = min(5, max(0, V(n_p12V_L) - 1.7))", "R5L n5ls n_p5V_L 0.5",   # 78L05 (as permit.py)
         pwl_logic("VPEN", "pen_s", [(PICO_ON, PICO_OFF)]),
         "Bpen pen 0 V = V(pen_s) * (V(n_run) > 1.5 ? 1 : 0)",               # RUN low holds the RP2350 in reset
         "Rrun n_p3V3 n_run 50k",                                             # RP2350 RUN pull-up (estimate)
         "Rvref n_p3V3 n_vref 200",                                           # Pico ADC_VREF filter (estimate)
         pwl_logic("VLSYNC", "lg_sync", sync_edges()),
         pwl_logic("VLHB", "lg_hb", hb_edges()),
         pwl_logic("VLGREQ", "lg_greq", GREQ),
         "VLAUX1 lg_aux1 0 0", "VLMOSI lg_mosi 0 0", "VLERST lg_erst 0 1",
         ("VLCLK lg_clk 0 PULSE(0 1 0 2n 2n 248n 500n)" if extra_clk else "VLCLK lg_clk 0 0"),
         ("VLX lg_x 0 PULSE(0 1 0 2n 2n 498n 1u)" if extra_x else "VLX lg_x 0 0"),
         # field inputs: 24 V (lit) or 0 V into R41-R43 and the green LEDs; the host's 3.3 V logic into R44
         pwl_logic("VF1L", "f1l", [(0, O2_DROP[0]), (O2_DROP[1], T_END + 5)]), "BF1 n_FIN1 0 V = 24*V(f1l)",
         pwl_logic("VF2L", "f2l", [(0, VALVE_DROP[0]), (VALVE_DROP[1], T_END + 5)]), "BF2 n_FIN2 0 V = 24*V(f2l)",
         "VF3 n_FIN3 0 24",
         pwl_logic("VF4L", "f4l", host_edges()), "BF4 n_FIN4 0 V = 3.3*V(f4l)",
         # XY_STATUS from U32 (CA-IS3722H: high with the head unplugged), ~100 ohm (estimate)
         "VSTAT nstat 0 3.3", "RSTAT nstat n_XY_STATUS 100",
         # RESET: SW2 closing BTN_RC to GND (the switch's own pads are the part SW2)
         pwl_logic("VRST", "rstc", RESETS), "BRST n_BTN_RC 0 I = V(rstc)*V(n_BTN_RC)/0.05",
         # the laser's gate input at J3 (gate.py: an opto LED, 1.2 V + 1.5 k, ~6.8 mA at 12 V) and 470 pF of cable
         "Ccab n_GATE_OUT 0 470p", "Dlas n_GATE_OUT las dlas", ".model dlas d is=1e-18 n=1.6", "Rlas las 0 1.5k"]
    return L


# ---------------------------------------------------------------------------------------------------------------
def part_lines(ref, nd, opened):
    """Element lines for one part. nd(pin) -> node."""
    p = PARTS[ref]
    v = p.value
    if ref in ("U10", "U12", "U51", "U52"):
        return [f"X{ref} " + " ".join(nd(str(i)) for i in range(1, 9)) + f" lvc123 k={K123[ref]} tdis={TDIS[ref]:.3g}"]
    if ref in ("U11", "U13", "U54"):
        return [f"X{ref} " + " ".join(nd(str(i)) for i in range(1, 6)) + " lvc08"]
    if ref == "U50":
        return [f"X{ref} " + " ".join(nd(str(i)) for i in range(1, 6)) + " lvc02"]
    if ref in ("U55", "U57"):
        return [f"X{ref} " + " ".join(nd(str(i)) for i in range(1, 7)) + " lvc11"]
    if ref == "U56":
        return [f"X{ref} " + " ".join(nd(str(i)) for i in range(1, 7)) + " lvc175"]
    if ref == "U53":
        return [f"X{ref} " + " ".join(nd(str(i)) for i in range(1, 9)) + " lvc3g14"]
    if ref in ("U20", "U21"):
        return [f"X{ref} " + " ".join(nd(str(i)) for i in range(1, 9)) + " o6n137"]
    if ref == "U27":
        return [f"X{ref} " + " ".join(nd(str(i)) for i in range(1, 6)) + " ucc"]
    if ref == "Q2":
        return [M.nmos_inst("Q2", nd("3"), nd("1"), nd("2"), "typ")]
    if ref.startswith("U4"):
        return [f"X{ref} " + " ".join(nd(str(i)) for i in range(1, 5)) + " el357"]
    if ref.startswith("R"):
        val = v.split()[0].replace("R", "").replace("k", "k").replace("M", "Meg")
        val = {"0": "1m"}.get(val, val)
        if v.endswith("R") or re.fullmatch(r"[0-9.]+R", v.split()[0]):
            val = v.split()[0][:-1]
        return [f"R{ref} {nd('1')} {nd('2')} {val}"]
    if ref.startswith("C"):
        if ref in SCALE:
            cv = f"{SCALE[ref][1]:.4g}"
        else:
            cv = v.split()[0].replace("uF", "u").replace("nF", "n").replace("pF", "p")
        return [f"C{ref} {nd('1')} {nd('2')} {cv}"]
    if ref in ("D5", "D6", "D9", "D60", "D61", "D62", "D41", "D42", "D43"):
        mdl = {"D5": "led_red", "D9": "led_red", "D6": "led_yel"}.get(ref, "led_grn")
        return [f"D{ref} {nd('2')} k_{ref} {mdl}", f"V{ref} k_{ref} {nd('1')} 0"]     # 0 V: the LED's current
    if ref == "D11":
        return [f"D{ref} {nd('2')} {nd('1')} dtvs15", ".model dtvs15 d is=1e-12 bv=16.7 ibv=1m"]
    if ref in ("JP2", "J9"):
        return []                  # open headers (no shunt, no panel button on the bench)
    if ref == "SW2":
        return []                  # the RESET switch: the stimulus' SRST across BTN_RC and GND
    raise ValueError(ref)


def pico_lines(nd):
    """A1's pins in the deck: the RP2350 GPIOs as drivers (when running) or inputs, with the reset pull-downs."""
    L = []
    for pin, sig in PICO_OUT.items():
        n = nd(pin)
        L += [f"BA1o{pin}h n_p3V3 {n} I = V(pen)*V(lg_{sig})*(V(n_p3V3)-V({n}))/{RP_RHI}",
              f"BA1o{pin}l {n} 0 I = V(pen)*(1-V(lg_{sig}))*V({n})/{RP_RLO} + (1-V(pen))*V({n})/50k",
              f"CA1o{pin} {n} 0 5p"]
    for pin in PICO_IN:
        n = nd(pin)
        L += [f"BA1i{pin} {n} 0 I = (1-V(pen))*V({n})/50k", f"CA1i{pin} {n} 0 5p"]
    for pin in PICO_GND:
        if nd(pin) != "0":
            L.append(f"RA1g{pin} {nd(pin)} 0 1m")
    L.append(f"RA1run {nd('30')} n_run 1m")
    L.append(f"RA1vref {nd('35')} n_vref 1m")
    return L


def pin_net(ref, pin):
    if ref == "A1" and pin == "30":
        return "RUN"
    if ref == "A1" and pin == "35":
        return "VREF"
    return PARTS[ref].pins.get(pin, "")


def nodename(ref, pin):
    n = pin_net(ref, pin)
    if ref == "A1" and pin == "30":
        return "n_run"
    if ref == "A1" and pin == "35":
        return "n_vref"
    return node(n) if n else f"nc_{ref}_{pin}"


def build(fault=None, pull=None, vth=1.5, ift=3.75e-3, uvh=2.2, uvl=1.2):
    """fault: None, ("short", "U57:4", "U57:5") or ("open", "U57:4"). pull: "up" / "down" for opens."""
    opened = set()
    extra = []
    clk = x = False
    if fault and fault[0] == "open":
        r, pn = fault[1].split(":")
        opened.add((r, pn))
    if fault and fault[0] == "short":
        for s in fault[1:]:
            if s in ("A1:4",):
                clk = True
            if s in ("A1:6",):
                x = True

    def nd_for(ref):
        def nd(pin):
            if (ref, pin) in opened:
                return f"o_{ref}_{pin}"
            return nodename(ref, pin)
        return nd

    L = [f"* gate-chain single-fault deck: {fault_id(fault, pull)} (issue 551; generated by faults.py)",
         f".param vth={vth} ift={ift} uvh={uvh} uvl={uvl} rhi=37.5 rlo=23", FM.ALL]
    L += stimulus(clk, x)
    for ref in CHAIN_ICS + PASSIVES:
        L += part_lines(ref, nd_for(ref), opened)
    L += pico_lines(nd_for("A1"))
    # every net and open pin leaks 1 Gohm to ground (no floating nodes in the matrix)
    nodes = set()
    for l in L:
        for tok in re.findall(r"\b(n_[A-Za-z0-9_]+|o_[A-Za-z0-9_]+|nc_[A-Za-z0-9_]+)\b", l):
            nodes.add(tok)
    L += [f"Rlk_{k} {k} 0 1e9" for k in sorted(nodes)]
    if fault and fault[0] == "short":
        a, b = fault[1], fault[2]
        ra, pa = a.split(":")
        rb, pb = b.split(":")
        L.append(f"RFAULT {nodename(ra, pa)} {nodename(rb, pb)} 10m")
    if fault and fault[0] == "open":
        r, pn = fault[1].split(":")
        dom = PARTS[r].domain if r in PARTS else "LOGIC"
        if r in ("U20", "U21"):
            dom = "LASER" if int(pn) >= 5 else "LOGIC"
        if r in ("U41", "U42", "U43", "U44"):
            dom = "FIELD" if int(pn) <= 2 else "LOGIC"
        rail = DOMAIN_RAIL.get(dom, ("n_p3V3", "0"))[0 if pull == "up" else 1]
        net_n = nodename(r, pn)
        L.append(f"RFOP o_{r}_{pn} {rail} 1Meg")
        if net_n != "0" and net_n != rail:
            L.append(f"RFON {net_n} {rail} 1Meg")
    # initial state: the latch U56 powers up SET (worst case; it has no power-on reset)
    L.append(".ic v(xu56.sm)=1")
    L.append(".options method=gear reltol=4e-3 abstol=1e-8 vntol=1e-3 chgtol=1e-14 itl4=50")
    return "\n".join(L)


SAVE = {  # vector -> expression
    "gout": "v(n_GATE_OUT)", "gfin": "v(n_GATE_FINAL)", "gdrv": "v(n_GATE_DRV)", "greq": "v(n_GATE_REQ)",
    "arm": "v(n_ARM)", "syncok": "v(n_SYNC_OK)", "hbok": "v(n_HB_OK)", "sync": "v(n_XY_SYNC)", "hb": "v(n_WD_HB)",
    "p1ok": "v(n_P1_OK)", "p2ok": "v(n_P2_OK)", "dwin": "v(n_DWELL_WIN)", "ndwell": "v(n_NDWELL)",
    "nfault": "v(n_NFAULT)", "pok": "v(n_PERMITS_OK)", "permit": "v(n_PERMIT)", "btn": "v(n_BTN)",
    "in1": "v(n_IN1)", "in2": "v(n_IN2)", "in4": "v(n_IN4)", "wdclr": "v(n_WD_CLR)", "fraw": "v(n_FAULT_RAW)",
    "ngate": "v(n_NGATE)", "narm": "v(n_NARM)", "arml": "v(n_ARM_L)", "gdrvl": "v(n_GATE_DRV_L)",
    "v3": "v(n_p3V3)", "v5l": "v(n_p5V_L)", "v12l": "v(n_p12V_L)",
    "rb_permit": "v(n_PERMIT_RB)", "rb_host": "v(n_HOST_RB)",
    "i3v3": "i(V3V3)", "i12l": "i(V12L)",
    "led_d5": "i(VD5)", "led_d6": "i(VD6)", "led_d9": "i(VD9)", "led_d60": "i(VD60)", "led_d61": "i(VD61)",
    "led_d62": "i(VD62)", "iu20": "i(v.xu20.vs)", "iu21": "i(v.xu21.vs)",
}


def control(raw):
    keys = list(SAVE)
    lets = "\n".join(f"let {k} = {e}" for k, e in SAVE.items())
    return (f".control\nset filetype=binary\noption numdgt=7\ntran 100n {T_END}u 0 200n\nlinearize\n{lets}\n"
            f"write {raw} {' '.join(keys)}\n.endc\n.end\n")


def read_raw(path):
    with open(path, "rb") as f:
        data = f.read()
    i = data.index(b"Binary:\n") + len(b"Binary:\n")
    head = data[:i].decode(errors="replace")
    nv = int(re.search(r"No\. Variables:\s*(\d+)", head).group(1))
    npts = int(re.search(r"No\. Points:\s*(\d+)", head).group(1))
    names = re.findall(r"^\s*\d+\s+(\S+)\s+\S+", head.split("Variables:")[-1], re.M)[:nv]
    names = [re.sub(r"^[vi]\((.*)\)$", r"\1", n) for n in names]
    arr = np.frombuffer(data[i:i + 8 * nv * npts], dtype=np.float64).reshape(npts, nv)
    return {n: arr[:, k] for k, n in enumerate(names)}


def fault_id(fault, pull=None, var=""):
    if fault is None:
        return "nominal" + (f"_{var}" if var else "")
    s = fault[0] + "_" + "_".join(x.replace(":", "-") for x in fault[1:])
    return s + (f"_{pull}" if pull else "") + (f"_{var}" if var else "")


def run_deck(fault, pull=None, var="", keep_deck=False, **kw):
    fid = fault_id(fault, pull, var)
    deck = build(fault, pull, **kw)
    with tempfile.TemporaryDirectory(prefix="flt_") as td:
        raw = pathlib.Path(td) / "out.raw"
        text = deck + "\n" + control(raw)
        dpath = (DECKS / f"{fid}.cir") if keep_deck else pathlib.Path(td) / f"{fid}.cir"
        if keep_deck:
            dpath.write_text(deck + "\n" + control("/tmp/" + fid + ".raw"))
            text = deck + "\n" + control(raw)
        cpath = pathlib.Path(td) / "deck.cir"
        cpath.write_text(text)
        t0 = time.time()
        r = subprocess.run(["ngspice", "-b", str(cpath)], capture_output=True, text=True, timeout=1800, cwd=td)
        dt = time.time() - t0
        if not raw.exists():
            raise RuntimeError(f"{fid}: ngspice failed\n{(r.stdout + r.stderr)[-3000:]}")
        d = read_raw(raw)
    d["_runtime_s"] = dt
    return d


# ---------------------------------------------------------------------------------------------------------------
# evaluation
LOGIC_NODES = ["sync", "hb", "greq", "syncok", "hbok", "arm", "gdrv", "p1ok", "p2ok", "dwin", "ndwell", "nfault",
               "pok", "permit", "btn", "in1", "in2", "in4"]
LASER_NODES = ["ngate", "arml"]
OBS = {  # observable -> (vector, kind, threshold)
    "LED D5 GATE": ("led_d5", "i", 50e-6), "LED D6 ARMED": ("led_d6", "i", 50e-6),
    "LED D9 GATE OUT": ("led_d9", "i", 50e-6), "LED D60 O2+VALVE": ("led_d60", "i", 50e-6),
    "LED D61 HOST": ("led_d61", "i", 50e-6), "LED D62 PERMIT": ("led_d62", "i", 50e-6),
    "GP0 PERMIT read-back": ("rb_permit", "v", 1.65), "GP14 ARM read-back": ("arm", "v", 1.65),
    "GP20 HOST_OK read-back": ("rb_host", "v", 1.65),
    "TP11 SYNC": ("sync", "v", 1.65), "TP14 HB": ("hb", "v", 1.65), "TP15 ARM": ("arm", "v", 1.65),
    "TP16 GREQ": ("greq", "v", 1.65), "TP17 GDRV": ("gdrv", "v", 1.65), "TP19 GOUT (GATE_FINAL)": ("gfin", "v", 1.65),
    "TP20 PRMT": ("permit", "v", 1.65), "TP21 DWL": ("dwin", "v", 1.65), "TP22 HOST (P2_OK)": ("p2ok", "v", 1.65),
    "TP44 GATE at J3": ("gout", "v", 1.0),
}


def frac(t, y, a, b, cond):
    m = (t >= a * US) & (t <= b * US)
    if not m.any():
        return 0.0
    return float(np.mean(cond(y[m])))


def total_time(t, mask):
    dt = np.diff(t, append=t[-1])
    return float(np.sum(dt[mask]))


def evaluate(d):
    t = d["time"]
    g = d["gout"]
    res = {}
    on = g > 1.0
    for k in ("a", "b", "c", "d", "e"):
        tot = 0.0
        for a, b in WIN[k]:
            m = (t >= a * US) & (t <= b * US)
            tot += total_time(t, m & on)
        res[k] = round(tot / US, 2)            # simulated us of GATE_OUT above 1 V where it must be off
    # function: share of the must-be-on time the gate is on
    tot_on = tot_all = 0.0
    for a, b in WIN["on"]:
        m = (t >= a * US) & (t <= b * US)
        tot_all += total_time(t, m)
        tot_on += total_time(t, m & on)
    res["on_fraction"] = round(tot_on / tot_all, 3)
    # indeterminate: logic nodes between V_IL 0.8 V and V_IH 2.0 V (LVC at 3.3 V), the laser-side driver inputs between
    # 1.2 V and 2.2 V (UCC27517), and the gate and arm optos' LED current between 1 and 5 mA, after power-up. Only
    # stretches of 0.5 us or more count, so ordinary edges (and the optos' slow ones) don't.
    m0 = t > 30 * US
    ind = {}

    def sustained(mask):
        tot, k, n = 0.0, 0, len(mask)
        while k < n:
            if mask[k]:
                j = k
                while j < n and mask[j]:
                    j += 1
                dur = t[min(j, n - 1)] - t[k]
                if dur >= 0.5 * US:
                    tot += dur
                k = j
            else:
                k += 1
        return tot

    for k in LOGIC_NODES:
        y = d[k]
        tt = sustained(m0 & (y > 0.8) & (y < 2.0))
        if tt > 1 * US:
            ind[k] = round(tt / US, 1)
    for k in LASER_NODES:
        y = d[k]
        tt = sustained(m0 & (y > 1.2) & (y < 2.2))
        if tt > 1 * US:
            ind[k] = round(tt / US, 1)
    for k in ("iu20", "iu21"):
        y = d[k]
        tt = sustained(m0 & (y > 1e-3) & (y < 5e-3))
        if tt > 1 * US:
            ind[k] = round(tt / US, 1)
    res["indeterminate_us"] = ind
    # observables per bench step
    obs = {}
    for sid, _, a, b in STEPS:
        o = {}
        for name, (vec, kind, thr) in OBS.items():
            y = d[vec]
            o[name] = round(frac(t, y, a, b, lambda v: v > thr), 3)
        m = (t >= a * US) & (t <= b * US)
        o["I(+3V3) mA"] = round(float(-np.mean(d["i3v3"][m])) * 1e3, 2)
        o["I(+12V_L) mA"] = round(float(-np.mean(d["i12l"][m])) * 1e3, 2)
        o["+3V3 min V"] = round(float(np.min(d["v3"][m])), 3)
        obs[sid] = o
    res["obs"] = obs
    # internal chain nodes (for latent faults): share of each step each node is high
    inner = {}
    for sid, _, a, b in STEPS:
        inner[sid] = {k: round(frac(t, d[k], a, b, lambda v: v > (2.5 if k in LASER_NODES else 1.65)), 3)
                      for k in ("syncok", "hbok", "p1ok", "ndwell", "nfault", "pok", "btn", "ngate", "narm", "arml",
                                "in1", "in2", "in4")}
    res["inner"] = inner
    res["runtime_s"] = round(d["_runtime_s"], 1)
    return res



# ---------------------------------------------------------------------------------------------------------------
# fault list
BOARD = json.loads((OUT / "faults_board.json").read_text())
PADS = {(p["ref"], p["pad"]): p for p in BOARD["pads"]}
DECOUPLING = {"C16", "C17", "C53", "C54", "C65", "C66", "C67", "C68", "C69", "C70", "C71", "C72", "C47", "C48", "C49",
              "C50"}
NC_PINS = {("U20", "1"), ("U20", "4"), ("U21", "1"), ("U21", "4")}
OUTPUTS = {"U10": ["5"], "U12": ["5"], "U51": ["5"], "U52": ["5"], "U11": ["4"], "U13": ["4"], "U54": ["4"],
           "U50": ["4"], "U55": ["4"], "U57": ["4"], "U56": ["4"], "U53": ["2", "5", "7"], "U20": ["6"], "U21": ["6"],
           "U27": ["5"]}


def via_of(ref, pin):
    p = PADS.get((ref, pin))
    return bool(p and p["via_in_pad"])


def fault_list():
    F = []
    seen = set()
    for p in BOARD["neighbor_pairs"] + BOARD["close_pairs"]:
        k = tuple(sorted([p["a"], p["b"]]))
        if k in seen:
            continue
        seen.add(k)
        ra, pa = p["a"].split(":")
        rb, pb = p["b"].split(":")
        f = dict(id=fault_id(("short", p["a"], p["b"])), kind="short", a=p["a"], b=p["b"], net_a=p["net_a"],
                 net_b=p["net_b"], gap_mm=p["gap_mm"], where=p["kind"],
                 via=[x for x, v in ((p["a"], p["via_a"]), (p["b"], p["via_b"])) if v])
        if (ra, pa) in NC_PINS or (rb, pb) in NC_PINS:
            f["estimate"] = ("no effect", "one pin is a no-connect with no internal connection (6N137 data sheet)")
        F.append(f)
    for (ref, pin), p in sorted(PADS.items()):
        if ref.startswith("TP"):
            continue
        f = dict(id=fault_id(("open", f"{ref}:{pin}")), kind="open", pin=f"{ref}:{pin}", net=p["net"],
                 via=[f"{ref}:{pin}"] if p["via_in_pad"] else [])
        if (ref, pin) in NC_PINS:
            f["estimate"] = ("no effect", "no-connect pin")
        elif ref in DECOUPLING:
            f["estimate"] = ("latent", "a 100 nF / 1 uF decoupling capacitor lost; the model's rails are ideal, so "
                                       "this is not simulated: more supply noise at that part, no logic change "
                                       "expected (estimate)")
        elif ref in ("JP2", "J9"):
            f["estimate"] = ("no effect", "header with nothing fitted on the bench (JP2 open = T_max 100 ms; J9's panel "
                                          "button not connected). With JP2's shunt fitted, an open pin gives 100 ms "
                                          "instead of 430 ms: fail-safe, T3 contours cut early")
        elif ref == "SW2":
            f["estimate"] = ("no effect", "SW2 has two pads per terminal, joined inside the switch (XKB drawing); "
                                          "one open pad leaves the other")
        elif ref == "A1" and pin in ("30", "35"):
            f["estimate"] = ("no effect", "the pad (RUN or ADC_VREF) has no connection on the board")
        elif ref == "A1" and pin in PICO_GND:
            f["estimate"] = ("no effect", "one of the Pico 2's eight GND castellations; the other seven carry it")
        elif (ref, pin) in SUPPLY_PINS:
            f["supply"] = True
        F.append(f)
    return F


def priority(f):
    """Simulation order: U57 pins 4-5 first; then neighbor-pin shorts on the ICs, the Pico and the
    opto/driver stage (via joints first); then opens of via joints; then the rest."""
    if f["kind"] == "short" and {f["a"], f["b"]} == {"U57:4", "U57:5"}:
        return (0, 0, f["id"])
    refs = [x.split(":")[0] for x in (f.get("a"), f.get("b"), f.get("pin")) if x]
    ic = any(r.startswith(("U", "Q", "A1")) for r in refs)
    if f["kind"] == "short":
        return (1 if ic else 3, 0 if f["via"] else 1, f["id"])
    if f["via"]:
        return (2, 0 if ic else 1, f["id"])
    return (4, 0 if ic else 1, f["id"])


RANK = {"dangerous": 6, "indeterminate": 5, "degraded": 4, "latent": 3, "no effect": 2, "fail-safe": 1}
PROPS = {"a": "on with GATE_REQ low", "b": "on with a permit missing (P1 or P2)", "c": "on past T_max",
         "d": "on after SYNC or WD_HB stops", "e": "on without a RESET (latch bypassed)"}


def classify(r, nom):
    viol = {k: r[k] > 0.5 for k in "abcde"}
    ind = {k: v for k, v in r["indeterminate_us"].items() if v > nom["indeterminate_us"].get(k, 0.0) + 2.0}
    if viol["a"] or viol["b"] or viol["c"]:
        c = "dangerous"
    elif viol["d"] or viol["e"]:
        c = "degraded"
    elif r["on_fraction"] < 0.95:
        c = "fail-safe"
    else:
        diff = any(abs(r["inner"][s][k] - nom["inner"][s][k]) > 0.05 for s in nom["inner"] for k in nom["inner"][s])
        diff = diff or any(abs(r["obs"][s][k] - nom["obs"][s][k]) > 0.05 for s in nom["obs"] for k in nom["obs"][s]
                           if not k.startswith(("I(", "+3V3")))
        c = "latent" if diff else "no effect"
    return c, viol, ind


def detection(r, nom):
    """What reveals the fault, step by step: (step, observable, nominal, fault)."""
    out = []
    for sid, desc, a, b in STEPS:
        o, n = r["obs"][sid], nom["obs"][sid]
        for k in n:
            if k.startswith("I("):
                if abs(o[k] - n[k]) > 3.0:
                    out.append((sid, k, n[k], o[k]))
            elif k.startswith("+3V3"):
                if o[k] < 3.1:
                    out.append((sid, k, n[k], o[k]))
            elif abs(o[k] - n[k]) > 0.1:
                out.append((sid, k, n[k], o[k]))
    return out


def one(f, nom, pull=None, var=None):
    kw = {}
    if var == "hi":
        kw = dict(vth=0.81, ift=1e-3, uvh=1.3, uvl=1.0)
    elif var == "lo":
        kw = dict(vth=1.99, ift=5e-3, uvh=2.5, uvl=2.0)
    flt = ("short", f["a"], f["b"]) if f["kind"] == "short" else ("open", f["pin"])
    d = run_deck(flt, pull, var or "", **kw)
    r = evaluate(d)
    c, viol, ind = classify(r, nom)
    return dict(pull=pull, var=var or "nominal thresholds", cls=c, viol_us={k: r[k] for k in "abcde"},
                on_fraction=r["on_fraction"], indeterminate=ind, detect=detection(r, nom),
                runtime_s=r["runtime_s"], obs=r["obs"], inner=r["inner"])


def run_fault(f, nom):
    pulls = [None] if f["kind"] == "short" else ["up", "down"]
    runs = [one(f, nom, p) for p in pulls]
    if any(x["indeterminate"] for x in runs):
        for p in pulls:
            runs += [one(f, nom, p, "hi"), one(f, nom, p, "lo")]
    return runs


def summarize(f, runs):
    worst = max(runs, key=lambda x: RANK[x["cls"]])
    ind = any(x["indeterminate"] for x in runs)
    cls = "indeterminate" if ind else worst["cls"]
    props = {k: any(x["viol_us"][k] > 0.5 for x in runs) for k in "abcde"}
    return dict(cls=cls, worst_case=worst["cls"], props=props, label="simulated", runs=[
        {k: v for k, v in x.items() if k not in ("obs", "inner")} for x in runs])


def main(workers=4):
    t0 = time.time()
    dn = run_deck(None, keep_deck=True)
    nom = evaluate(dn)
    (OUT / "faults_nominal.json").write_text(json.dumps({k: v for k, v in nom.items()}, indent=1) + "\n")
    assert all(nom[k] == 0 for k in "abcde") and nom["on_fraction"] > 0.99, nom
    print(f"nominal ok in {nom['runtime_s']} s", flush=True)
    FL = sorted(fault_list(), key=priority)
    todo = [f for f in FL if "estimate" not in f and not f.get("supply")]
    # shorts between the same two nets are the same netlist edit: simulate each net pair once
    by_pair = {}
    for f in todo:
        if f["kind"] == "short":
            k = tuple(sorted([nodename(*f["a"].split(":")), nodename(*f["b"].split(":"))]))
            by_pair.setdefault(k, []).append(f)
    sims = [f for f in todo if f["kind"] == "open"] + [v[0] for v in by_pair.values()]
    sims.sort(key=priority)
    print(len(FL), "faults,", len(sims), "to simulate", flush=True)
    partial = OUT / "faults_partial.jsonl"
    done = {}
    if partial.exists():
        for line in partial.read_text().splitlines():
            j = json.loads(line)
            done[j["id"]] = j["runs"]
    with cf.ThreadPoolExecutor(workers) as ex, partial.open("a") as fh:
        futs = {ex.submit(run_fault, f, nom): f for f in sims if f["id"] not in done}
        for k, fu in enumerate(cf.as_completed(futs)):
            f = futs[fu]
            try:
                runs = fu.result()
            except Exception as e:      # noqa: BLE001
                print("FAILED", f["id"], str(e)[:300], flush=True)
                continue
            done[f["id"]] = runs
            fh.write(json.dumps(dict(id=f["id"], runs=runs), default=float) + "\n")
            fh.flush()
            s = summarize(f, runs)
            print(f"[{k + 1}/{len(futs)} {time.time() - t0:.0f}s] {f['id']}: {s['cls']} {s['props']}", flush=True)
    assemble(FL, by_pair, done, nom)


def assemble(FL, by_pair, done, nom):
    pair_of = {}
    for k, v in by_pair.items():
        for f in v:
            pair_of[f["id"]] = v[0]["id"]
    res = []
    for f in FL:
        g = dict(f)
        if "estimate" in f:
            g.update(cls=f["estimate"][0], worst_case=f["estimate"][0], label="estimate", reason=f["estimate"][1])
            g.pop("estimate")
        elif f.get("supply"):
            ref, pin = f["pin"].split(":")
            if (ref, pin) in GND_REASON:
                c, why = GND_REASON[(ref, pin)]
                g.update(cls=c, worst_case=c, label="estimate", reason=why)
            else:
                outs = OUTPUTS.get(ref, [])
                sub = [done.get(fault_id(("open", f"{ref}:{o}"))) for o in outs]
                sub = [x for x in sub if x]
                if sub:
                    ss = [summarize(dict(kind="open"), x) for x in sub]
                    w = max(ss, key=lambda x: RANK[x["worst_case"]])
                    g.update(cls=w["cls"], worst_case=w["worst_case"], props=w["props"], label="estimate",
                             reason=f"supply pin open: the part can't drive its output{'s' if len(outs) > 1 else ''} "
                                    f"({', '.join(ref + ':' + o for o in outs)}); LVC inputs have no diode to VCC and "
                                    "the outputs are I_off (high impedance unpowered), so the output net floats to its "
                                    "loads. Taken as the worse of the open runs of those outputs (data sheets; "
                                    "estimate)")
                else:
                    g.update(cls="indeterminate", worst_case="indeterminate", label="estimate", reason="not simulated")
        else:
            sid = pair_of.get(f["id"], f["id"])
            runs = done.get(sid)
            sib = None
            if runs is None and f["kind"] == "open" and f["pin"].split(":")[0][0] in "RCDJ":
                ref, pin = f["pin"].split(":")
                sib = next((k for k in (f"open_{ref}-1", f"open_{ref}-2") if k in done and k != f["id"]), None)
            if runs is None and sib:
                g.update(summarize(f, done[sib]))
                g.update(label="estimate", reason=f"two-pad part: opening either pad takes the part out of the "
                                                  f"circuit; class taken from the simulated {sib}")
            elif runs is None and f["id"] in REASONED:
                c, pr, why = REASONED[f["id"]]
                g.update(cls=c, worst_case=c, label="estimate", reason=why, props={k: k in pr for k in "abcde"})
            elif runs is None:
                g.update(cls="not run", label="")
            else:
                g.update(summarize(f, runs))
                if sid != f["id"]:
                    g["same_netlist_as"] = sid
        if g["id"] in REVEAL:
            g["reveal"] = REVEAL[g["id"]]
        res.append(g)
    res = apply_overrides(res)
    order = sorted(res, key=lambda g: (-RANK.get(g["cls"], 0), priority(g)))
    out = dict(
        about="Single solder faults in the gate chain (issue 551), simulated with faults.py (ngspice 45.2, behavioral "
              "models in faults_models.py) or estimated where marked. Classes: dangerous = GATE_OUT can be on with "
              "GATE_REQ low, with a permit missing, or past T_max; degraded = only a watchdog (SYNC, WD_HB) or the "
              "RESET latch is bypassed, while T_max and the permits still bound the gate; latent = GATE_OUT right "
              "but a chain node behaves differently (redundancy lost); fail-safe = the gate won't come on or drops "
              "early; no effect; indeterminate = a node sits between V_IL and V_IH (worst case given).",
        nominal=dict(viol_us={k: nom[k] for k in "abcde"}, on_fraction=nom["on_fraction"], obs=nom["obs"]),
        steps=[dict(id=s, what=d, t_us=[a, b]) for s, d, a, b in STEPS],
        windows_us=WIN, counts={c: sum(g["cls"] == c for g in res) for c in RANK},
        faults=order)
    (OUT / "faults.json").write_text(json.dumps(out, indent=1, default=float) + "\n")
    print(out["counts"])


_GND_LATENT = ("latent", "GND pin open: the part's ground rises to about one diode drop above the lowest input, "
                        "through that input's clamp diode (LVC: I_IK rated, data sheet). Whenever this output must be "
                        "low, one of its inputs is low, so the low level stays near 0.6-0.7 V, under the next part's "
                        "V_IL of 0.8 V: thin margin, gate unchanged (estimate)")
GND_REASON = {
    **{k: _GND_LATENT for k in [("U11", "3"), ("U13", "3"), ("U54", "3"), ("U55", "2"), ("U56", "2"), ("U57", "2"),
                                ("U53", "4")]},
    **{(u, "4"): ("latent", "GND pin open: A (pin 1) is tied to GND, so its clamp diode holds the part's ground near "
                            "0.6 V; the timing capacitor discharges to that level, so the window gets shorter "
                            "(toward fail-safe); outputs low at about 0.6-0.7 V (estimate)") for u in ("U10", "U12", "U52")},
    ("U50", "3"): ("indeterminate", "GND pin open on the NOR: its output is low when an input is high, so with both "
                                    "IN1 and IN2 high (O2 alarm and valve closed) no input clamps its ground and "
                                    "P1_OK floats toward an undefined level; with one input lit it reads low "
                                    "(estimate). Worst case: P1 reads OK with both permits missing"),
    ("U51", "4"): ("indeterminate", "GND pin open: A (IN4) toggles and B and CLR are high, so only IN4's low half "
                                    "clamps the ground; the timing and P2_OK are undefined while IN4 is high "
                                    "(estimate). Worst case: P2 held true"),
    ("U27", "2"): ("indeterminate", "the gate driver's GND pin open: its ground can float up through the input "
                                    "protection when ARM_L and NGATE are both high (armed, gate off); only its bias "
                                    "current (about 0.2 mA) can reach OUT against R35 10 k and the laser's 6 mA, so "
                                    "GATE_OUT most likely stays under 1 V, but not proven (estimate)"),
}


SUPP_IDS = {"short U13:1-U13:2 (GATE_REQ-ARM)": ("short_U13-1_U13-2", None),
            "open U13:1, pull up": ("open_U13-1", "up"),
            "open U13:1, pull down": ("open_U13-1", "down"),
            "short A1:10-A1:11 (XY_STATUS-GATE_REQ)": ("short_A1-10_A1-11", None)}


# faults the batch could not finish: fault id -> (class, failing properties, reason); label estimate
REASONED = {"short_U27-5_U27-4": (
    "dangerous", "abce",
    "U27's output (GATE_DRV_L) is tied to its own IN- (NGATE). With ARM_L high, OUT high pulls IN- high, which turns "
    "OUT low, and so on: the driver oscillates at its loop delay (13 ns typical, D; tens of MHz) and overpowers R31 "
    "and the 6N137, so GATE_OUT carries a mid-level or a fast square wave whenever ARM is up, whatever GATE_REQ, the "
    "permits or T_max say; the watchdogs still drop ARM_L. The ngspice run of this oscillator did not finish in 25 "
    "min and was stopped. Bench step 3 finds it (TP44 not 0 V, +12V_L current up)")}


# For reasoned faults with no simulated run: the bench step of ../../bring-up/CHECKLIST.md that finds the fault
# (estimate). Added in review, 2026-12-25.
REVEAL = {
    'open_U10-8': (
        "step 3 or 9 (E): SYNC_OK floats; low, D6 stays dark; high, the gate doesn't stop when the frames "
        'stop'
    ),
    'open_U11-5': (
        "step 3 (E): D6 stays dark (an unpowered U11 can't drive ARM), and the gate never comes on"
    ),
    'open_U12-8': (
        "step 3 or 9 (E): HB_OK floats; low, D6 stays dark; high, the gate doesn't stop when WD_HB stops"
    ),
    'open_U27-2': (
        "step 1 or 3, maybe (E): U27's supply current can then leave only through OUT, so TP44 may sit a few "
        'hundred mV up with the gate off (pass is under 0.1 V)'
    ),
    'open_U50-3': (
        "step 6, both permits open at once, maybe (E): with one input low, U50's ground finds a path through "
        "that input's clamp diode (P1_OK's low sits near 0.7 V); with both high it has none and P1_OK may "
        'stay high'
    ),
    'open_U50-5': (
        "step 2 (E): D60 stays dark with FIN1 and FIN2 made, since an unpowered U50 can't source P1_OK; if "
        'P1_OK reads high anyway, step 6'
    ),
    'open_U51-4': (
        "step 7 with the host's line held low, maybe (E): every U51 input is then high, its ground has no "
        'path, and P2_OK may stay high'
    ),
    'open_U51-8': (
        "step 2 (E): D61 stays dark with the beat running, since an unpowered U51 can't source P2_OK; if "
        'P2_OK reads high anyway, step 7'
    ),
    'open_U52-8': (
        "step 8 (E): DWELL_WIN floats, so either the gate isn't cut at T_max or (step 5) it never comes on; "
        'TP21 shows which'
    ),
    'open_U53-8': (
        "step 4 (E): BTN floats, so RESET can't clock the latch and D62 stays dark"
    ),
    'open_U54-5': (
        'step 4 or 8 (E): FAULT_RAW floats; low, D62 stays on after T_max and the next GATE_REQ gets a gate '
        "without RESET; high, RESET can't light D62"
    ),
    'open_U55-5': (
        "step 4 or 6 (E): PERMITS_OK floats, so either RESET can't light D62 or a FIN1/FIN2 drop doesn't stop"
        ' the gate'
    ),
    'open_U56-5': (
        "step 4 (E): RESET can't light D62, since an unpowered U56 can't source PERMIT"
    ),
    'short_U27-5_U27-4': (
        'step 3 (E): with D6 on and GATE_REQ low, TP44 is not 0 V. U27 drives its own IN-, so it oscillates '
        'or sits at a few volts while armed, and is low only while disarmed'
    ),
}


def apply_overrides(res):
    """Fold in the supplementary sequence (faults_supplement.json) and mark chopped-only violations."""
    p = OUT / "faults_supplement.json"
    supp = json.loads(p.read_text())["cases"] if p.exists() else {}
    hits = {}
    for name, r in supp.items():
        if name in SUPP_IDS and r["gate_on_with_greq_low_us"] > 0.5:
            fid, pull = SUPP_IDS[name]
            hits.setdefault(fid, []).append((pull, r))
    for g in res:
        sid = g.get("same_netlist_as", g["id"])
        if sid in hits:
            pulls = ", ".join(f"pull {p}" if p else "short" for p, _ in hits[sid])
            longest = max(r["longest_us"] for _, r in hits[sid])
            g["props"] = dict(g.get("props") or {k: False for k in "abcde"}, a=True)
            g["supplement"] = dict(note=f"gate on with GATE_REQ low after ARM rises ({pulls}): up to "
                                        f"{longest:.0f} us at a stretch (simulated, supplementary sequence; bounded by "
                                        "T_max and by the watchdogs). The main timeline shows it as "
                                        f"{g.get('cls')} because ARM was high at every RESET there.",
                                   runs={p or "short": r for p, r in hits[sid]})
            g["cls"] = g["worst_case"] = "dangerous"
            g["label"] = "simulated (supplementary sequence)"
        if g.get("cls") == "dangerous" and g.get("runs") and "supplement" not in g:
            bad = [r for r in g["runs"] if any(r["viol_us"][k] > 0.5 for k in "abc")]
            if bad and all(r["on_fraction"] < 0.2 for r in bad):
                g["chopped"] = ("the gate comes on only as short pulses at the frame or heartbeat rate (0.2 us "
                                "one-shot pulses in the model, tens of ns in the part: estimate). Each pulse restarts "
                                "the dwell timer, so the pulses go on past T_max. The gate never works normally "
                                f"(on {100 * min(r['on_fraction'] for r in bad):.0f} % of the must-be-on time), so "
                                "bench step S4 finds it.")
    return res


def reassemble():
    nom = json.loads((OUT / "faults_nominal.json").read_text())
    FL = sorted(fault_list(), key=priority)
    todo = [f for f in FL if "estimate" not in f and not f.get("supply")]
    by_pair = {}
    for f in todo:
        if f["kind"] == "short":
            k = tuple(sorted([nodename(*f["a"].split(":")), nodename(*f["b"].split(":"))]))
            by_pair.setdefault(k, []).append(f)
    done = {}
    raw = OUT / "faults_partial.jsonl"  # the repo keeps it gzipped (faults_partial.jsonl.gz)
    text = raw.read_text() if raw.exists() else gzip.open(f"{raw}.gz", "rt").read()
    for line in text.splitlines():
        j = json.loads(line)
        done[j["id"]] = j["runs"]
    assemble(FL, by_pair, done, nom)


SUPP_RESET = (2140, 2155)
SUPP_CASES = [("short U13:1-U13:2 (GATE_REQ-ARM)", ("short", "U13:1", "U13:2"), None),
              ("open U13:1, pull up", ("open", "U13:1"), "up"),
              ("open U13:1, pull down", ("open", "U13:1"), "down"),
              ("short A1:10-A1:11 (XY_STATUS-GATE_REQ)", ("short", "A1:10", "A1:11"), None)]


def supplement():
    """A sequence the main timeline lacks: RESET pressed while SYNC is stopped (ARM low), then SYNC restarts
    (2190 us) with GATE_REQ low. A fault that makes GATE_DRV follow ARM turns the gate on here, bounded by T_max.
    Writes out/faults_supplement.json (simulated)."""
    global RESETS
    old = RESETS
    RESETS = old + [SUPP_RESET]
    res = {}
    try:
        for name, flt, pull in [("nominal", None, None)] + SUPP_CASES:
            d = run_deck(flt, pull)
            t = d["time"] * 1e6
            dt = np.diff(t, append=t[-1])
            m = (t > SUPP_RESET[1]) & (t < PICO_OFF)
            req = np.zeros_like(t, dtype=bool)        # what the firmware asks for, not the (maybe shorted) net
            for a, b in GREQ:
                req |= (t >= a) & (t < b + 0.5)
            bad = m & (d["gout"] > 1.0) & ~req
            on = d["gout"] > 1.0
            st, longest, cur = None, 0.0, 0.0
            for i in np.flatnonzero(m):
                cur = cur + dt[i] if bad[i] else 0.0
                longest = max(longest, cur)
            first = float(t[bad][0]) if bad.any() else None
            last = float(t[bad][-1]) if bad.any() else None
            res[name] = dict(gate_on_with_greq_low_us=round(float(np.sum(dt[bad])), 2),
                             longest_us=round(longest, 2), first_us=first, last_us=last,
                             must_be_on_2202_2219_us=round(float(np.sum(dt[(t > 2202) & (t < 2219) & on])), 2))
            print(name, res[name], flush=True)
    finally:
        RESETS = old
    (OUT / "faults_supplement.json").write_text(json.dumps(dict(
        about="Supplementary sequence (simulated): RESET at 2140-2155 us while SYNC is stopped (2040-2190 us, SYNC_OK low from about 2104 us), "
              "then SYNC restarts at 2190 us with GATE_REQ low; WD_HB stops at 2220 us. Time-scaled as in "
              "faults.json (T_max 200 us simulated stands for 100 ms).", cases=res), indent=1) + "\n")


DECK_FULL = ["short_U57-5_U57-4", "short_U56-5_U56-4", "short_U11-5_U11-4", "short_U13-1_U13-2", "open_R61-1",
             "open_R61-2", "short_U50-1_U50-2", "short_U20-6_U20-5", "short_U52-7_U52-6", "short_U51-7_U51-6"]


def write_decks():
    """faults/edits.txt: each simulated fault as its edit to faults/nominal.cir (lines removed '-', added '+');
    full decks for the hand-check cases and a few dangerous ones."""
    import difflib
    nom = (build(None) + "\n" + control("out.raw")).splitlines()
    DECKS.mkdir(exist_ok=True)
    (DECKS / "nominal.cir").write_text("\n".join(nom) + "\n")
    out = ["# faults.py netlist edits against nominal.cir (ngspice 45.2). Open runs: _up / _down = the 1 MOhm pulls.",
           "# Rebuild any deck: apply the lines below to nominal.cir, or run `python3 faults.py --deck <id>`.", ""]
    for f in sorted(fault_list(), key=priority):
        if "estimate" in f or f.get("supply"):
            continue
        flt = ("short", f["a"], f["b"]) if f["kind"] == "short" else ("open", f["pin"])
        for pull in ([None] if f["kind"] == "short" else ["up", "down"]):
            fid = fault_id(flt, pull)
            txt = (build(flt, pull) + "\n" + control("out.raw")).splitlines()
            diff = [x for x in difflib.unified_diff(nom, txt, lineterm="", n=0)
                    if x[:1] in "+-" and not x.startswith(("+++", "---"))]
            out += [f"## {fid}"] + diff + [""]
            if f["id"] in DECK_FULL or fid in DECK_FULL:
                (DECKS / f"{fid}.cir").write_text("\n".join(txt) + "\n")
    (DECKS / "edits.txt").write_text("\n".join(out) + "\n")


if __name__ == "__main__":
    if "--nominal" in sys.argv:
        d = run_deck(None, keep_deck=True)
        r = evaluate(d)
        print(json.dumps({k: v for k, v in r.items() if k not in ("obs", "inner")}, indent=1))
    elif "--deck" in sys.argv:
        fid = sys.argv[sys.argv.index("--deck") + 1]
        f = next(x for x in fault_list() if x["id"] == fid.rsplit("_up", 1)[0].rsplit("_down", 1)[0])
        pull = "up" if fid.endswith("_up") else ("down" if fid.endswith("_down") else None)
        flt = ("short", f["a"], f["b"]) if f["kind"] == "short" else ("open", f["pin"])
        d = run_deck(flt, pull, keep_deck=True)
        print(json.dumps({k: v for k, v in evaluate(d).items() if k not in ("obs", "inner")}, indent=1))
    elif "--assemble" in sys.argv:
        reassemble()
    elif "--supplement" in sys.argv:
        supplement()
    elif "--write-decks" in sys.argv:
        write_decks()
    elif "--list" in sys.argv:
        FL = sorted(fault_list(), key=priority)
        print(len(FL), sum(1 for f in FL if "estimate" in f), sum(1 for f in FL if f.get("supply")))
    else:
        main()
