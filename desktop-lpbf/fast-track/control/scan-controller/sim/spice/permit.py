"""Sim 6: the gate-permit section (design/spec.md §3a, U50-U57), from a permit dropping to the gate at J3.

Circuit (LOGIC side at 3.3 V, part references from kicad/design.py):
- P1: IN1 (O2 OK) and IN2 (sample valve open) are EL357N collectors with 10 k pull-ups; a lit LED pulls them low.
  U50 74LVC1G02: P1_OK = NOT IN1 AND NOT IN2.
- P2: IN4 (host heartbeat, EL357N) -> A of U51 74LVC1G123 (B = +3V3, CLR = WD_CLR, the 10 k / 100 nF power-on clear
  shared with U10 and U12); R60 249 k, C60 1 uF -> P2_OK, tw about 250 ms. U51 triggers when IN4 falls (the host's
  output going high). Until 2026-12-17 the board had A = GND and B = IN4, which also triggered on WD_CLR's rising edge
  while IN4 idled high, so P2 read true for one tw after power-up with no host; that is fixed on the board.
- P3: GATE_DRV -> B and CLR of U52 74LVC1G123; R61 100 k, C61 1 uF (+ C62 3.3 uF with JP2) -> DWELL_WIN, T_max about
  100 ms (430 ms). U53 (74LVC3G14) inverts DWELL_WIN; U54 74LVC1G08: FAULT_RAW = GATE_DRV AND NOT DWELL_WIN, filtered by
  R62 1 k / C63 1 nF and inverted by U53 -> NFAULT.
- U55 74LVC1G11: PERMITS_OK = P1_OK AND P2_OK AND NFAULT, into both D and CLR of U56 74LVC1G175 (the latch, clocked by
  RESET: SW2 or J9 across R63 10 k / C64 100 nF, inverted by U53) -> PERMIT.
- U57 74LVC1G11: GATE_FINAL = GATE_DRV AND DWELL_WIN AND PERMIT -> R12 150 ohm -> U20 6N137 -> NGATE (1 k to +5V_L)
  -> U27 UCC27517 IN- (IN+ = ARM_L through U21 and Q2, as in gate.py) -> R34 100 ohm -> GATE_OUT at J3, with the 10 k
  pull-down, 470 pF of cable and the laser's input (estimate), as in gate.py.

Models: models.py (MONOD, SINV, DFF, NOR2, AND2, AND3, EL357, OPTO, UCC); the numbers and their sources are in its
comments. All logic parts are behavioral models (labeled so); GATE_DRV is driven directly (gate.py covers the
watchdogs in front of it).

Corners:
- One-shot timing tw = K x R x C for U51 and U52 (estimates): K 0.95-1.15 (data sheet: 1.0-1.1 at 0.01-0.1 uF; the
  wider range covers the extrapolation to 1-4.3 uF and the +/-0.25 uA Rext/Cext leakage through 100-249 k), R 1 %,
  C -20 % / +15 % (X7R: 10 % tolerance, about 5 % over 0-60 C and 5 % DC bias at 3.3 V on a 50 V part).
- Delays: 'fast' and 'slow' take every logic part at its data-sheet minimum or maximum tpd, the 6N137 at 20 / 75 ns
  and the UCC27517 at 4 / 23 ns, the EL357N at its estimated typical / slow delays, and U53's VT+ at 1.3 / 2.2 V.
  'race' is the slow corner with VT+ at 1.3 V: the most glitch-prone combination for the dwell-fault filter.

Cases: P1 drops (IN1, then IN2); P2's heartbeat (20 Hz, spec.md's minimum) stops (stuck high and stuck low); P3, a
50.2 ms good gate followed by a gate held past T_max (100 ms and JP2's 430 ms); the race at gate rising edges (a burst
of 2 us pulses); power-up with the host running, with no host (IN4 high), and with the host's output stuck at its lit
level (IN4 low), with the latch powering up set (worst case) and RESET pressed inside P2's window.
"""
from __future__ import annotations

import concurrent.futures as cf
import pickle
import sys

import numpy as np

import common as C
import models as M
from gate import crossing

VCC = 3.3
TWC = {"short": (0.95, 0.99, 0.80), "typ": (1.00, 1.00, 1.00), "long": (1.15, 1.01, 1.15)}   # (K, R, C) scales
DL = {
    "fast": dict(mono=3e-9, sinv=2.3e-9, and2=1.0e-9, and3=1.2e-9, nor=1.0e-9, ff=1.4e-9, opto=20e-9, ucc=4e-9,
                 el_on=5e-6, el_off=40e-6, vtp=1.3, vtn=0.6, fet="typ"),
    "slow": dict(mono=11.5e-9, sinv=5.4e-9, and2=4.0e-9, and3=4.1e-9, nor=4.0e-9, ff=4.6e-9, opto=75e-9, ucc=23e-9,
                 el_on=20e-6, el_off=200e-6, vtp=2.2, vtn=1.3, fet="worst"),
}
DL["race"] = dict(DL["slow"], vtp=1.3, vtn=0.6)
PLOTDATA = "/tmp/permit_plotdata.pkl"
GOOD_GATE_MAX = 50.2e-3        # the longest gate a good program holds on the Ø40 bed (issue 550)
T3_CONTOUR = 293e-3            # the T3 bars' contours (JP2 fitted)


def tw(r, c, corner):
    k, rs, cs = TWC[corner]
    return k, r * rs, c * cs


def pwl(name, node, pts, scale=1.0):
    pts = sorted(pts)
    if len(pts) == 1:
        pts.append((pts[0][0] + 10.0, pts[0][1]))
    body = " ".join(f"{t:.9e} {v * scale:.3f}" for t, v in pts)
    return f"{name} {node} 0 PWL({body})"


def pulses(edges, rise=2e-9):
    """[(t_on, t_off), ...] -> PWL points of a 0/1 logic signal."""
    pts = [(0.0, 0.0)]
    for a, b in edges:
        pts += [(a, 0.0), (a + rise, 1.0), (b, 1.0), (b + rise, 0.0)]
    return pts


def press(t0, t1, bounce=True):
    """RESET button: closed from t0 to t1, with contact bounce on press and release (closed = 1)."""
    if not bounce:
        return [(t0, 1.0), (t1, 0.0)]
    return [(t0, 1.0), (t0 + 30e-6, 0.0), (t0 + 60e-6, 1.0), (t0 + 90e-6, 0.0), (t0 + 110e-6, 1.0),
            (t1, 0.0), (t1 + 40e-6, 1.0), (t1 + 70e-6, 0.0)]


def switch_pwl(events, rise=1e-6):
    pts = [(0.0, 0.0)]
    lvl = 0.0
    for t, v in events:
        pts += [(t, lvl), (t + rise, v)]
        lvl = v
    return pts


def host_led(t_first, t_stop, stuck, period=0.05, t_end=1.0):
    """Host heartbeat at 20 Hz (spec.md: 20 Hz or more) as the EL357N's LED state (1 = the host's output is high, LED lit, IN4 low).
    Starts with a short pulse at t_first so P2 is true early; stops at t_stop and stays 'high' or 'low'."""
    edges, t = [(t_first, t_first + 1e-3)], t_first + period / 2
    while t + period / 2 < t_stop:
        edges.append((t, t + period / 2))
        t += period
    if stuck == "high":
        edges.append((t if t < t_stop else t_stop, t_end + 1.0))
    return pulses(edges, rise=1e-6)


def deck(name, d, *, gdrv, in1, in2, in4, rst, tstop, tmax, p2=("typ"), p3=("typ"), jp2=False, vcc="VCC vcc 0 3.3",
         arm="VARM arm 0 3.3", ic_latch=None):
    k2, r60, c60 = tw(249e3, 1e-6, p2)
    k3, r61, c61 = tw(100e3, 4.3e-6 if jp2 else 1e-6, p3)
    tdis3 = 30e-6 if jp2 else 8e-6
    L = [f"* gate-permit section: {name} (issue 551, sim 6; generated by permit.py)",
         M.MONOD, M.SINV, M.DFF, M.NOR2, M.AND2, M.AND3, M.EL357, M.OPTO, M.UCC,
         vcc, arm, "V12L v12l gl 12", "B5L v5l gl V = min(5, max(0, V(v12l,gl) - 1.7))", "VGL gl 0 0",
         "R11 vcc wdclr 10k", "C15 wdclr 0 100n",                                   # power-on clear (U10, U12, U51)
         # field inputs: EL357N LED state (1 = lit) -> collector with 10 k pull-up
         pwl("VL1", "led1", in1), pwl("VL2", "led2", in2), pwl("VL4", "led4", in4),
         f"XU41 led1 in1 el357 ton={d['el_on']:.3g} toff={d['el_off']:.3g}", "R51 vcc in1 10k",
         f"XU42 led2 in2 el357 ton={d['el_on']:.3g} toff={d['el_off']:.3g}", "R52 vcc in2 10k",
         f"XU44 led4 in4 el357 ton={d['el_on']:.3g} toff={d['el_off']:.3g}", "R54 vcc in4 10k",
         # GATE_DRV from U13 (25 ohm)
         pwl("VGD", "gd0", gdrv, VCC), "BGD gd1 0 V = min(V(gd0), V(vcc))", "RGD gd1 gdrv 25",
         # P1, P2, P3
         f"XU50 in1 in2 p1ok vcc nor2 td={d['nor']:.3g}",
         f"XU51 in4 vcc wdclr p2ok vcc monod rext={r60:.6g} cext={c60:.6g} k={k2:.4g} tdis=8u tpd={d['mono']:.3g}",
         f"XU52 0 gdrv gdrv dwin vcc monod rext={r61:.6g} cext={c61:.6g} k={k3:.4g} tdis={tdis3:.3g} "
         f"tpd={d['mono']:.3g}",
         f"XU53A dwin ndwell vcc sinv vtp={d['vtp']} vtn={d['vtn']} td={d['sinv']:.3g}",
         f"XU54 gdrv ndwell fraw vcc and2 td={d['and2']:.3g}",
         "R62 fraw ff 1k", "C63 ff 0 1n",
         f"XU53C ff nfault vcc sinv vtp={d['vtp']} vtn={d['vtn']} td={d['sinv']:.3g}",
         f"XU55 p1ok p2ok nfault pok vcc and3 td={d['and3']:.3g}",
         # RESET: SW2 across C64, R63 pull-up, U53 inverter -> latch clock
         "R63 vcc btnrc 10k", "C64 btnrc 0 100n", pwl("VSW", "swc", rst), "SSW btnrc 0 swc 0 swb",
         ".model swb sw vt=0.5 vh=0.1 ron=0.05 roff=1e9",
         f"XU53B btnrc btn vcc sinv vtp={d['vtp']} vtn={d['vtn']} td={d['sinv']:.3g}",
         f"XU56 pok btn pok permit vcc dff td={d['ff']:.3g}",
         f"XU57 gdrv dwin permit gfin vcc and3 td={d['and3']:.3g}",
         # read-backs and LEDs are light loads (<= 1.5 mA each against 24 mA of drive) and are left out
         # LASER side (as gate.py)
         "R12 gfin a20 150", f"XU20 a20 0 ngate gl opto td={d['opto']:.3g}", "R31 v5l ngate 1k",
         "R13 arm a21 150", f"XU21 a21 0 narm gl opto td={d['opto']:.3g}", "R32 v5l narm 1k",
         "R33 v5l arml 10k", M.nmos_inst("Q2", "arml", "narm", "gl", d["fet"]),
         f"XU27 v12l gl arml ngate gout ucc td={d['ucc']:.3g}",
         "R34 gout gpin 100", "R35 gpin gl 10k", "Ccab gpin gl 470p",
         "Dlas gpin las dlas", ".model dlas d is=1e-18 n=1.6", "Rlas las gl 1.5k",
         ".options method=gear reltol=1e-4 abstol=1e-10 vntol=1e-5"]
    if ic_latch is not None:
        L.append(f".ic v(xu56.sm)={ic_latch}")
    L.append(C.ctrl(f"tran 2n {tstop:.6e} 0 {tmax}\n"
                    f"wrdata out/{name}.txt v(vcc) v(wdclr) v(in1) v(in2) v(in4) v(p1ok) v(p2ok) v(gdrv) v(dwin) "
                    f"v(fraw) v(ff) v(nfault) v(pok) v(btnrc) v(btn) v(permit) v(gfin) v(gpin,gl)"))
    return "\n".join(L)


def fall(d, key, after, level=1.65):
    return crossing(d["time"], d[key], level, -1, after)


def rise(d, key, after, level=1.65):
    return crossing(d["time"], d[key], level, +1, after)


def gate_low(d, after):
    return crossing(d["time"], d["v(gpin,gl)"], 1.0, -1, after)


def high_between(d, key, a, b, level):
    t = d["time"]
    m = (t > a) & (t < b)
    return bool(np.all(d[key][m] > level))


def low_between(d, key, a, b, level):
    t = d["time"]
    m = (t > a) & (t < b)
    return bool(np.all(d[key][m] < level))


# ------------------------------------------------------------------------------------------------------------------
def case_p1(which, corner):
    """P1: O2 (IN1) or the valve (IN2) drops while the gate is on; it comes back; the latch waits for RESET."""
    nm = f"permit_p1_{which}_{corner}"
    d = DL[corner]
    t_drop, t_back, t_rst2 = 1.2e-3, 1.8e-3, 2.4e-3
    led_drop = [(0.0, 1.0), (t_drop, 1.0), (t_drop + 1e-6, 0.0), (t_back, 0.0), (t_back + 1e-6, 1.0)]
    led_ok = [(0.0, 1.0)]
    gd = pulses([(0.6e-3, 0.9e-3), (1.0e-3, 1.6e-3), (2.0e-3, 2.2e-3), (2.6e-3, 2.8e-3)])
    txt = deck(nm, d, gdrv=gd, in1=led_drop if which == "in1" else led_ok, in2=led_drop if which == "in2" else led_ok,
               in4=pulses([(0.05e-3, 0.1e-3)], rise=1e-6), rst=switch_pwl(press(0.35e-3, 0.45e-3) +
                                                                          press(t_rst2, t_rst2 + 0.1e-3)),
               tstop=3.0e-3, tmax="200n")
    C.run(nm, txt)
    r = C.read_wrdata(f"{nm}.txt")
    key = f"v({which})"
    t_in = rise(r, key, t_drop)
    t_p1 = fall(r, "v(p1ok)", t_drop)
    t_pm = fall(r, "v(permit)", t_drop)
    t_g = gate_low(r, t_drop)
    res = dict(input=("IN1, O2 OK" if which == "in1" else "IN2, sample valve"), corner=corner,
               gate_on_before_drop=bool(r["v(gpin,gl)"][np.searchsorted(r["time"], t_drop - 1e-6)] > 10.0),
               field_drop_to_input_high_us=round((t_in - t_drop) * 1e6, 2),
               input_high_to_gate_low_ns=round((t_g - t_in) * 1e9, 1),
               field_drop_to_gate_low_us=round((t_g - t_drop) * 1e6, 2),
               permit_low_after_input_ns=round((t_pm - t_in) * 1e9, 1),
               p1ok_low_after_input_ns=round((t_p1 - t_in) * 1e9, 1),
               gate_stays_low_after_permit_returns=low_between(r, "v(gpin,gl)", t_back + 0.05e-3, t_rst2, 1.0),
               gate_back_after_reset=bool(np.max(r["v(gpin,gl)"][r["time"] > 2.65e-3]) > 10.0),
               label="simulated (behavioral logic models; EL357N delays are estimates)")
    return nm, res, r


def case_p2(stuck, corner, dl="slow"):
    """P2: the host heartbeat (20 Hz) stops at 300 ms, its output stuck high or low; the gate is on (40 ms pulses)."""
    nm = f"permit_p2_{stuck}_{corner}"
    d = DL[dl]
    t_stop, t_end = 0.30, 0.72
    gd = pulses([(25e-3 + k * 40.2e-3, 25e-3 + k * 40.2e-3 + 40e-3) for k in range(int((t_end - 25e-3) / 40.2e-3))])
    txt = deck(nm, d, gdrv=gd, in1=[(0.0, 1.0)], in2=[(0.0, 1.0)], in4=host_led(1e-3, t_stop, stuck, t_end=t_end),
               rst=switch_pwl(press(15e-3, 16e-3)), tstop=t_end, tmax="20u", p2=corner)
    C.run(nm, txt, timeout=1800)
    r = C.read_wrdata(f"{nm}.txt")
    t = r["time"]
    v4 = r["v(in4)"]
    # U51's last trigger: IN4's last falling edge (the LED lighting, the host's output going high)
    k = np.where((v4[:-1] > 1.65) & (v4[1:] <= 1.65) & (t[:-1] < t_stop + 1e-3))[0]
    t_last = float(t[k[-1] + 1])
    # the host's last edge: IN4 rises after the LED goes dark (EL357N toff), falls after it lights (ton)
    t_host_last = max([tt for tt, _ in host_led(1e-3, t_stop, stuck, t_end=t_end) if tt <= t_stop + 1e-6])
    t_p2 = fall(r, "v(p2ok)", t_last)
    t_pm = fall(r, "v(permit)", t_last)
    t_g = gate_low(r, t_pm - 1e-6) if t_pm else None
    kk, rr, cc = tw(249e3, 1e-6, corner)
    res = dict(stuck=stuck, corner=corner, tw_K_R_C_ms=round(kk * rr * cc * 1e3, 1),
               p2_held_while_heartbeat_ran=high_between(r, "v(p2ok)", 5e-3, t_stop, 1.65),
               last_in4_falling_edge_ms=round(t_last * 1e3, 3),
               host_last_edge_ms=round(t_host_last * 1e3, 3),
               p2ok_low_after_last_trigger_ms=round((t_p2 - t_last) * 1e3, 2),
               heartbeat_stop_to_gate_low_ms=round((t_g - t_host_last) * 1e3, 2) if t_g else None,
               gate_on_when_p2_dropped=bool(np.interp(t_pm - 5e-6, t, r["v(gpin,gl)"]) > 10.0),
               # (the ns-scale chain after P2_OK is measured in the P1 runs; these long runs take 20 us steps)
               label="simulated (behavioral logic models); tw corners are estimates")
    keep = {k_: v[::3] for k_, v in r.items()}
    return nm, res, keep


def case_p3(corner, jp2=False, dl="slow"):
    """P3: a good 50.2 ms (293 ms with JP2) gate, then the gate held past T_max; then a pulse that must not pass;
    RESET; a pulse that passes."""
    nm = f"permit_p3_{'jp2_' if jp2 else ''}{corner}"
    d = DL[dl]
    kk, rr, cc = tw(100e3, 4.3e-6 if jp2 else 1e-6, corner)
    tmax_nom = kk * rr * cc
    good = T3_CONTOUR if jp2 else GOOD_GATE_MAX
    long_hold = 1.4 * (0.574 if jp2 else 0.1336)
    t_good, t_stuck = 5e-3, 5e-3 + good + 2e-3
    t_stuck_end = t_stuck + long_hold
    t_try, t_rst = t_stuck_end + 5e-3, t_stuck_end + 15e-3
    t_ok = t_rst + 10e-3
    tstop = t_ok + 10e-3
    gd = pulses([(t_good, t_good + good), (t_stuck, t_stuck_end), (t_try, t_try + 5e-3), (t_ok, t_ok + 5e-3)])
    hb_stop = tstop + 1.0
    txt = deck(nm, d, gdrv=gd, in1=[(0.0, 1.0)], in2=[(0.0, 1.0)], in4=host_led(0.5e-3, hb_stop, "low", t_end=tstop),
               rst=switch_pwl(press(2e-3, 3e-3) + press(t_rst, t_rst + 1e-3)), tstop=tstop, tmax="20u", p3=corner,
               jp2=jp2)
    # the run takes up to 20 us steps; force 20 ns steps from just before the expected window close (K R C after the
    # stuck gate rises, plus U52's discharge time) until the latch has cleared, so the ns-scale chain after it (U57,
    # U20, U27, the filter and the latch) is resolved whatever the heartbeat's edges do to the step sizes
    t_c = t_stuck + tmax_nom
    pts = [(t_c - 2e-6 + i * 20e-9, 0.0) for i in range(int(47e-6 / 20e-9))]
    body = " ".join(f"{a:.9e} {b:g}" for a, b in pts)
    words = body.split(" ")
    lines = [" ".join(words[i:i + 16]) for i in range(0, len(words), 16)]
    brk = "VBRK brk 0 PWL(0 0 " + "\n+ ".join(lines) + ")\nRBRK brk 0 1meg"
    txt = txt.replace(".options method=gear", brk + "\n.options method=gear", 1)
    C.run(nm, txt, timeout=1800)
    r = C.read_wrdata(f"{nm}.txt")
    t = r["time"]
    t_gd_up = rise(r, "v(gdrv)", t_stuck - 1e-6)
    t_dw = fall(r, "v(dwin)", t_stuck + 1e-3)
    t_g = gate_low(r, t_stuck + 1e-3)
    t_ff = rise(r, "v(ff)", t_dw - 1e-6, level=d["vtp"])
    t_pm = fall(r, "v(permit)", t_dw - 1e-6)
    res = dict(corner=corner, jp2=jp2, T_max_K_R_C_ms=round(tmax_nom * 1e3, 1),
               good_gate_ms=round(good * 1e3, 1),
               good_gate_passed=high_between(r, "v(gpin,gl)", t_good + 0.2e-3, t_good + good - 0.1e-3, 10.0)
               and high_between(r, "v(permit)", t_good, t_good + good + 1e-3, 1.65),
               gate_low_after_gate_drv_rise_ms=round((t_g - t_gd_up) * 1e3, 2),
               gate_low_after_window_closes_ns=round((t_g - t_dw) * 1e9, 1),
               fault_filter_passes_in_us=round((t_ff - t_dw) * 1e6, 3) if t_ff else None,
               latch_clear_after_window_closes_us=round((t_pm - t_dw) * 1e6, 3) if t_pm else None,
               next_gate_blocked=low_between(r, "v(gpin,gl)", t_try, t_try + 5e-3, 1.0),
               gate_back_after_reset=bool(np.max(r["v(gpin,gl)"][(t > t_ok) & (t < t_ok + 5e-3)]) > 10.0),
               margin_over_good_gate_x=round(tmax_nom / good, 2),
               label="simulated (behavioral logic models); T_max corners are estimates")
    keep = {k_: v[::2] for k_, v in r.items()}
    return nm, res, keep


def case_race():
    """The dwell-fault filter against the race at each gate rising edge: GATE_DRV rises before DWELL_WIN does."""
    nm = "permit_race"
    d = DL["race"]
    edges = [(20e-6, 40e-6)] + [(60e-6 + k * 4e-6, 62e-6 + k * 4e-6) for k in range(50)] + [(300e-6, 330e-6)]
    txt = deck(nm, d, gdrv=pulses(edges), in1=[(0.0, 1.0)], in2=[(0.0, 1.0)],
               in4=pulses([(0.5e-6, 1.5e-6)], rise=0.2e-6), rst=switch_pwl(press(5e-6, 8e-6, bounce=False), 0.2e-6),
               tstop=350e-6, tmax="10n")
    txt = txt.replace("XU44 led4 in4 el357 ton=2e-05 toff=0.0002", "XU44 led4 in4 el357 ton=0.1u toff=0.2u")
    C.run(nm, txt)
    r = C.read_wrdata(f"{nm}.txt")
    t = r["time"]
    m = t > 18e-6
    glitch_ns, lag_ns = [], []
    for a, _ in edges:
        t_g = rise(r, "v(gdrv)", a - 1e-7)
        t_w = rise(r, "v(dwin)", a - 1e-7)
        lag_ns.append((t_w - t_g) * 1e9)
        t_up = rise(r, "v(fraw)", a - 1e-7)
        t_dn = fall(r, "v(fraw)", t_up) if t_up else None
        glitch_ns.append((t_dn - t_up) * 1e9 if t_dn else 0.0)
    res = dict(corner="slow parts, VT+ at its 1.3 V minimum",
               edges=len(edges),
               dwell_win_lag_after_gate_drv_ns_max=round(float(max(lag_ns)), 2),
               fault_raw_glitch_ns_max=round(float(max(glitch_ns)), 2),
               fault_f_peak_mV=round(float(np.max(r["v(ff)"][m])) * 1e3, 1),
               schmitt_vt_plus_min_V=1.3,
               rejection_margin_x=round(1.3 / float(np.max(r["v(ff)"][m])), 1),
               permit_held=high_between(r, "v(permit)", 18e-6, 349e-6, 1.65),
               gate_on_delay_ns=round((rise(r, "v(gpin,gl)", 300e-6 - 1e-7, 6.0) - rise(r, "v(gdrv)", 300e-6 - 1e-7))
                                      * 1e9, 1),
               label="simulated (behavioral logic models at their data-sheet maximum delays)")
    return nm, res, r


def case_power(host):
    """Power-up: +3V3 ramps in 1 ms; O2 and valve OK; the firmware arms and pulses GATE_REQ from 2 ms (5 ms on, 5 ms
    off); the latch powers up SET (worst case); RESET is pressed at 400 ms (host running) or 100 ms, inside P2's
    window (no host, IN4 high; or the host's output stuck at its lit level, IN4 low)."""
    nm = f"permit_power_up_{host}"
    d = DL["slow"]
    t_end = 0.45
    t_rst = 0.40 if host == "running" else 0.10
    gd = pulses([(2e-3 + k * 10e-3, 7e-3 + k * 10e-3) for k in range(int((t_end - 2e-3) / 10e-3))])
    in4 = (host_led(5e-3, t_end + 1, "low", t_end=t_end) if host == "running" else
           [(0.0, 1.0)] if host == "lit" else [(0.0, 0.0)])
    txt = deck(nm, d, gdrv=gd, in1=[(0.0, 1.0)], in2=[(0.0, 1.0)], in4=in4, rst=switch_pwl(press(t_rst, t_rst + 1e-3)),
               tstop=t_end, tmax="20u", vcc="VCC vcc 0 PWL(0 0 1m 3.3)", arm="BARM arm 0 V = V(vcc) * (time > 2m)",
               ic_latch=1)
    C.run(nm, txt, timeout=1800)
    r = C.read_wrdata(f"{nm}.txt")
    t = r["time"]
    pre = t < t_rst
    t_p2_up = rise(r, "v(p2ok)", 0.0)
    t_p2_dn = fall(r, "v(p2ok)", t_p2_up) if t_p2_up else None
    res = dict(host=host, reset_at_ms=t_rst * 1e3,
               gate_max_before_reset_V=round(float(np.max(r["v(gpin,gl)"][pre])), 4),
               gate_max_V=round(float(np.max(r["v(gpin,gl)"])), 4),
               permit_max_before_reset_V=round(float(np.max(r["v(permit)"][pre & (t > 1.5e-3)])), 4),
               p2ok_true_from_ms=round(t_p2_up * 1e3, 2) if t_p2_up else None,
               p2ok_true_until_ms=round(t_p2_dn * 1e3, 1) if t_p2_dn else None,
               gate_on_after_reset=bool(np.max(r["v(gpin,gl)"][t > t_rst]) > 10.0),
               label="simulated (behavioral logic models; the latch is forced to power up set)")
    if host in ("none", "lit"):
        t_g_last = None
        on = r["v(gpin,gl)"] > 6.0
        if on.any():
            t_g_last = float(t[np.where(on)[0][-1]])
        res["gate_on_until_ms"] = round(t_g_last * 1e3, 1) if t_g_last else None
    keep = {k_: v[::3] for k_, v in r.items()}
    return nm, res, keep


def main():
    jobs = [("p1", ("in1", "fast")), ("p1", ("in1", "slow")), ("p1", ("in2", "fast")), ("p1", ("in2", "slow")),
            ("race", ()), ("p3", ("short",)), ("p3", ("typ",)), ("p3", ("long",)),
            ("p3", ("short", True)), ("p3", ("typ", True)), ("p3", ("long", True)),
            ("p2", ("high", "short")), ("p2", ("high", "typ")), ("p2", ("high", "long")),
            ("p2", ("low", "short")), ("p2", ("low", "typ")), ("p2", ("low", "long")),
            ("power", ("running",)), ("power", ("none",)), ("power", ("lit",))]
    fns = dict(p1=case_p1, p2=case_p2, p3=case_p3, race=case_race, power=case_power)
    res, keep = {}, {}
    with cf.ProcessPoolExecutor(max_workers=3) as ex:
        futs = {ex.submit(fns[k], *a): (k, a) for k, a in jobs}
        for f in cf.as_completed(futs):
            nm, r, d = f.result()
            res[nm], keep[nm] = r, d
            print(nm, r, flush=True)
    res = {k: res[k] for k in sorted(res)}
    summ = summarize(res)
    C.save_json("permit", dict(label="simulated (ngspice 45, behavioral models of the logic parts from their data "
                                     "sheets); tw corners and EL357N delays are estimates",
                               corners=dict(one_shot_K_R_C_scale=TWC, delays=DL), summary=summ, results=res))
    plotted = ("permit_p3_typ", "permit_race", "permit_power_up_running", "permit_power_up_none")
    with open(PLOTDATA, "wb") as f:          # kept outside the repo, so the figures can be redrawn without rerunning
        pickle.dump(({k: keep[k] for k in plotted}, res, summ), f)
    plots(keep, res, summ)
    for p in C.OUT.glob("permit_*.txt"):
        p.unlink()
    return res


def replot():
    with open(PLOTDATA, "rb") as f:
        keep, res, summ = pickle.load(f)
    plots(keep, res, summ)


def summarize(res):
    p1 = [v for k, v in res.items() if k.startswith("permit_p1_")]
    p2 = [v for k, v in res.items() if k.startswith("permit_p2_")]
    p3 = [v for k, v in res.items() if k.startswith("permit_p3_") and not v["jp2"]]
    p3j = [v for k, v in res.items() if k.startswith("permit_p3_") and v["jp2"]]
    return dict(
        p1_field_drop_to_gate_low_us=dict(min=min(v["field_drop_to_gate_low_us"] for v in p1),
                                          max=max(v["field_drop_to_gate_low_us"] for v in p1),
                                          label="simulated; EL357N turn-off delay (estimate) dominates"),
        p1_input_to_gate_low_ns=dict(max=max(v["input_high_to_gate_low_ns"] for v in p1), label="simulated"),
        p2_heartbeat_stop_to_gate_low_ms=dict(min=min(v["heartbeat_stop_to_gate_low_ms"] for v in p2),
                                              max=max(v["heartbeat_stop_to_gate_low_ms"] for v in p2),
                                              label="simulated over the tw corners (estimates)"),
        p2_tw_ms=dict(min=min(v["p2ok_low_after_last_trigger_ms"] for v in p2),
                      max=max(v["p2ok_low_after_last_trigger_ms"] for v in p2), label="simulated"),
        p3_T_max_ms=dict(min=min(v["gate_low_after_gate_drv_rise_ms"] for v in p3),
                         max=max(v["gate_low_after_gate_drv_rise_ms"] for v in p3), label="simulated"),
        p3_T_max_jp2_ms=dict(min=min(v["gate_low_after_gate_drv_rise_ms"] for v in p3j),
                             max=max(v["gate_low_after_gate_drv_rise_ms"] for v in p3j), label="simulated"),
        p3_gate_low_after_window_ns=dict(max=max(v["gate_low_after_window_closes_ns"] for v in p3 + p3j),
                                         label="simulated"),
        p3_latch_clear_after_window_us=dict(max=max(v["latch_clear_after_window_closes_us"] for v in p3 + p3j),
                                            label="simulated"),
        race_fault_f_peak_mV=dict(value=res["permit_race"]["fault_f_peak_mV"], threshold_V=1.3, label="simulated"),
        p2_power_up_no_host=dict(p2ok_true_from_ms=res["permit_power_up_none"]["p2ok_true_from_ms"],
                                 gate_max_V=round(float(res["permit_power_up_none"]["gate_max_V"]), 4),
                                 reset_at_ms=res["permit_power_up_none"]["reset_at_ms"],
                                 label="simulated; IN4 high (no host), RESET pressed at 100 ms"),
        p2_power_up_in4_low=dict(p2ok_true_from_ms=res["permit_power_up_lit"]["p2ok_true_from_ms"],
                                 p2ok_true_until_ms=res["permit_power_up_lit"]["p2ok_true_until_ms"],
                                 gate_on_until_ms=res["permit_power_up_lit"]["gate_on_until_ms"],
                                 label="simulated; the host's output stuck at its lit level (IN4 low) from power-up, "
                                       "RESET pressed at 100 ms: WD_CLR's rising edge triggers U51 once"),
    )


# ------------------------------------------------------------------------------------------------------------------
def plots(keep, res, summ):
    # 1. P3 timeline (typ, 100 ms)
    d = keep["permit_p3_typ"]
    r3 = res["permit_p3_typ"]

    def fn_p3(st):
        fig, axes = C.figure(st, 4, 1, sharex=True)
        t = d["time"] * 1e3
        rows = [("v(gdrv)", "GATE_DRV from the watchdogs (V)", C.SERIES[0]),
                ("v(dwin)", "DWELL_WIN, U52's window (V)", C.SERIES[2]),
                ("v(permit)", "PERMIT, the latch (V)", C.SERIES[3]),
                ("v(gpin,gl)", "GATE_OUT at J3 (V)", C.SERIES[1])]
        for ax, (key, lab, col) in zip(axes, rows):
            C.style_axes(ax, st)
            ax.plot(t, d[key], color=col, lw=st["lw"])
            ax.set_title(lab, loc="left", fontsize=st["label"], color=C.INK2, pad=4)
            ax.set_ylim(-0.5, 14 if key == "v(gpin,gl)" else 4.2)
        tr = 5 + GOOD_GATE_MAX * 1e3 + 2
        axes[3].annotate("", xy=(tr + r3["gate_low_after_gate_drv_rise_ms"], 7), xytext=(tr, 7),
                         arrowprops=dict(arrowstyle="<->", color=C.INK, lw=st["ref_lw"]))
        axes[3].text(tr + r3["gate_low_after_gate_drv_rise_ms"] + 4, 7, f"cut at {r3['gate_low_after_gate_drv_rise_ms']:.0f} ms",
                     va="center", fontsize=st["note"], color=C.INK)
        axes[0].text(5 + GOOD_GATE_MAX * 500, 1.65, "50.2 ms: passes", ha="center", va="center", fontsize=st["note"],
                     color=C.INK, bbox=dict(fc=C.SURFACE, ec="none", pad=1))
        t_rst = (5 + GOOD_GATE_MAX * 1e3 + 2 + 1.4 * 133.6 + 15)
        axes[2].text(t_rst - 3, 1.65, "RESET", ha="right", va="center", fontsize=st["note"], color=C.INK2)
        axes[3].set_xlabel("time (ms)")
        fig.subplots_adjust(left=0.07, right=0.98, bottom=0.09, top=0.80, hspace=0.75 if st["tick"] > 20 else 0.6)
        C.title(fig, st, "A stuck gate is cut at T_max, then waits for RESET",
                f"simulated; T_max {r3['T_max_K_R_C_ms']:.0f} ms (typical parts); the 50.2 ms good gate passes; "
                "the latch clears within 2 µs")
        return fig

    # 2. trip windows against what normal running needs
    def fn_margin(st):
        fig, ax = C.figure(st, 1, 1)
        C.style_axes(ax, st)
        rows = [("P2 host heartbeat\nstops (20 Hz)", summ["p2_tw_ms"], 50.0, "heartbeat period 50 ms"),
                ("P3 dwell, T_max\n(JP2 open)", summ["p3_T_max_ms"], GOOD_GATE_MAX * 1e3, "longest good gate 50.2 ms"),
                ("P3 dwell, T_max\n(JP2 fitted)", summ["p3_T_max_jp2_ms"], T3_CONTOUR * 1e3, "T3 contour 293 ms")]
        y = np.arange(len(rows))[::-1]
        for yy, (lab, rng, need, nlab) in zip(y, rows):
            ax.hlines(yy, rng["min"], rng["max"], color=C.SERIES[0], lw=st["lw"] * 4)
            ax.plot([need], [yy], marker="|", ms=st["marker"] * 4, mew=st["ref_lw"] * 1.5, color=C.CRITICAL)
            ax.text(need, yy + 0.28, nlab, ha="center", va="bottom", fontsize=st["note"], color=C.CRITICAL)
            ax.text(rng["max"] * 1.04, yy, f"{rng['min']:.0f}-{rng['max']:.0f} ms ({rng['min'] / need:.2f}x)",
                    ha="left", va="center", fontsize=st["note"], color=C.INK)
        ax.set_yticks(y, [r[0] for r in rows])
        ax.set_xscale("log")
        ax.set_xlim(30, 2000)
        ax.set_ylim(-0.6, len(rows) - 0.3)
        ax.set_xticks([30, 50, 100, 200, 300, 500, 1000], ["30", "50", "100", "200", "300", "500", "1000"])
        ax.set_xlabel("trip time over the part tolerances (ms, log scale)")
        fig.subplots_adjust(left=0.2 if st["tick"] < 20 else 0.24, right=0.97, bottom=0.14, top=0.80)
        C.title(fig, st, "Trip windows clear normal running; JP2's is thin",
                "simulated over the K, R and C corners (estimates); red: what a good run needs; (x) = shortest trip "
                "over the need")
        return fig

    # 3. the race at a gate rising edge
    dr = keep["permit_race"]
    rr = res["permit_race"]

    def fn_race(st):
        fig, axes = C.figure(st, 1, 2)
        t = dr["time"] * 1e9
        ax = axes[0]
        C.style_axes(ax, st)
        m = (t > 300e3 - 30) & (t < 300e3 + 45)
        ax.plot(t[m] - 300e3, dr["v(gdrv)"][m], color=C.SERIES[0], lw=st["lw"], label="GATE_DRV")
        ax.plot(t[m] - 300e3, dr["v(dwin)"][m], color=C.SERIES[2], lw=st["lw"], label="DWELL_WIN")
        ax.plot(t[m] - 300e3, dr["v(fraw)"][m], color=C.SERIES[1], lw=st["lw"], label="FAULT_RAW")
        ax.set_xlabel("time from GATE_DRV rising (ns)")
        ax.set_ylabel("V")
        ax.legend(fontsize=st["legend"], frameon=False, loc="center left")
        ax.set_title("the race: a glitch on FAULT_RAW", loc="left", fontsize=st["label"], color=C.INK2)
        ax = axes[1]
        C.style_axes(ax, st)
        m = (t > 50e3) & (t < 270e3)
        ax.plot(t[m] / 1e3, dr["v(ff)"][m] * 1e3, color=C.SERIES[1], lw=st["lw"])
        ax.set_ylim(-20, 1600)
        ax.axhline(1300, color=C.INK2, lw=st["ref_lw"], ls=(0, (6, 4)))
        ax.text(260, 1340, "U53's VT+, 1.3 V minimum", ha="right", va="bottom", fontsize=st["note"], color=C.INK2)
        ax.set_xlabel("time (µs), 50 gate pulses of 2 µs")
        ax.set_ylabel("FAULT_F after the 1 µs filter (mV)")
        ax.set_title(f"filtered: {rr['fault_f_peak_mV']:.0f} mV peak", loc="left", fontsize=st["label"],
                     color=C.INK2)
        fig.subplots_adjust(left=0.08, right=0.97, bottom=0.15, top=0.78, wspace=0.3)
        C.title(fig, st, f"The 1 µs filter ignores the edge race ({rr['rejection_margin_x']:.0f}x margin)",
                f"simulated; U52 and U53 at their slowest, VT+ at its minimum; a "
                f"{rr['fault_raw_glitch_ns_max']:.0f} ns glitch at each rising edge")
        return fig

    # 4. power-up
    dp = keep["permit_power_up_running"]
    rp = res["permit_power_up_running"]

    def fn_power(st):
        fig, axes = C.figure(st, 4, 1, sharex=True)
        t = dp["time"] * 1e3
        rows = [("v(gdrv)", "GATE_DRV: firmware armed, pulsing from 2 ms (V)", C.SERIES[0]),
                ("v(p2ok)", "P2_OK, host heartbeat (V)", C.SERIES[2]),
                ("v(permit)", "PERMIT, the latch (powered up set in the model) (V)", C.SERIES[3]),
                ("v(gpin,gl)", "GATE_OUT at J3 (V)", C.SERIES[1])]
        for ax, (key, lab, col) in zip(axes, rows):
            C.style_axes(ax, st)
            ax.plot(t, dp[key], color=col, lw=st["lw"] * 0.6 if key == "v(gdrv)" else st["lw"])
            ax.set_title(lab, loc="left", fontsize=st["label"], color=C.INK2, pad=4)
            ax.set_ylim(-0.5, 14 if key == "v(gpin,gl)" else 4.2)
            ax.axvline(rp["reset_at_ms"], color=C.INK2, lw=st["ref_lw"], ls=(0, (6, 4)))
        axes[3].text(rp["reset_at_ms"] - 5, 7, "RESET pressed", ha="right", va="center", fontsize=st["note"],
                     color=C.INK)
        axes[3].set_xlabel("time after +3V3 starts (ms)")
        fig.subplots_adjust(left=0.07, right=0.98, bottom=0.09, top=0.80, hspace=0.75 if st["tick"] > 20 else 0.6)
        C.title(fig, st, "Power-up: the latch starts off until RESET",
                f"simulated; host running, O₂ and valve OK; gate at J3 stays at {rp['gate_max_before_reset_V'] * 1e3:.0f} mV "
                "before RESET")
        return fig

    C.save_both("permit_dwell", fn_p3)
    C.save_both("permit_margins", fn_margin)
    C.save_both("permit_race", fn_race)
    C.save_both("permit_power_up", fn_power)

    # 5. power-up with no host (U51 rewired: A = IN4, B = +3V3)
    dn = keep["permit_power_up_none"]
    rn = res["permit_power_up_none"]

    def fn_nohost(st):
        fig, axes = C.figure(st, 3, 1, sharex=True)
        t = dn["time"] * 1e3
        rows = [("v(in4)", "IN4: no host, the input idles high (V)", C.SERIES[0]),
                ("v(p2ok)", "P2_OK, U51's output (V)", C.SERIES[2]),
                ("v(gpin,gl)", "GATE_OUT at J3, firmware armed and pulsing (V)", C.SERIES[1])]
        for ax, (key, lab, col) in zip(axes, rows):
            C.style_axes(ax, st)
            ax.plot(t, dn[key], color=col, lw=st["lw"])
            ax.set_title(lab, loc="left", fontsize=st["label"], color=C.INK2, pad=4)
            ax.set_ylim(-0.5, 14 if key == "v(gpin,gl)" else 4.2)
            ax.axvline(rn["reset_at_ms"], color=C.INK2, lw=st["ref_lw"], ls=(0, (6, 4)))
        axes[2].text(rn["reset_at_ms"] + 5, 7, "RESET pressed: nothing happens", ha="left", va="center",
                     fontsize=st["note"], color=C.INK)
        axes[2].set_xlabel("time after +3V3 starts (ms)")
        fig.subplots_adjust(left=0.07, right=0.98, bottom=0.11, top=0.80, hspace=0.75 if st["tick"] > 20 else 0.6)
        C.title(fig, st, "No host at power-up: P2 stays false, RESET can't arm the gate",
                f"simulated, U51 rewired (A = IN4, B = +3V3); P2_OK peaks at {np.max(dn['v(p2ok)']) * 1e3:.0f} mV and "
                f"GATE_OUT at {rn['gate_max_V'] * 1e3:.0f} mV; before the fix P2 read true for 250 ms here")
        return fig

    C.save_both("permit_power_up_no_host", fn_nohost)


if __name__ == "__main__":
    replot() if "--plots" in sys.argv else main()
