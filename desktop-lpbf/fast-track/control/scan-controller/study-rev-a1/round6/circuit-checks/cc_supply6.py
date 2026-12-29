#!/usr/bin/env python3
"""Round 6 supply study (issue 551): can the laser gate come on with no request, or the analog clamp lift, while
+3V3, +12V_L or +5V_L ramp, stall, dip or disappear?

    python3 cc_supply6.py [<name, default round6>] [--workers 3] [--groups R,R0,U,S,S0,L,A,C,B,E,D,F] [--thin N]
                          [--design <design folder, default ..>]

The deck is round 6's gate circuit from GATE_FINAL and ARM (sources) to GATE_OUT: R12 and R39 (the divider at U20's
input), U20 (UCC5304, cc_scratch.py's U5304_SUB), R31 and R33 (the divider at U27's IN+), GATE_L, U21 (6N137S-TA1-L)
with R13 and R32, U27 (UCC27517: review/gate/supply.py's threshold model with its pins rewired: IN+ = GATE_L, IN- =
NARM), R34, R35 and gate.py's load at the laser input. NARM is also Q1's gate (the analog clamp), so its level is
read off as the clamp's state. The four divider values are read from ../design.py, which is checked first. Groups R0
and S0 are "before" lines: the same circuit without the dividers (R12 150 ohm, no R39, R31 1 kohm, no R33).

What is assumed where a data sheet says nothing (the unsafe side for "gate on" or "clamp lifted"):
  - U57 (GATE_FINAL) and U11 (ARM) with +3V3 below 1.65 V: their outputs sit at the +3V3 rail ("rail"), whatever the
    request and the arm state are; a second set of runs has them at 0 V ("zero");
  - U21's output with +5V_L outside 2.7-3.6 V and 4.5-5.5 V: it conducts ("on") whatever its LED does; a second set
    has it open there ("off");
  - delays with no minimum (U20's and U21's propagation delay, U20's power-up hold): zero;
  - U20's output side not enabled (VDD under its lockout, rising or falling, the power-up hold, or no VDD at all):
    the output is a stiff 2.1 V source (1 ohm), whatever VDD is. The data sheet promises only "below 2.1 V";
  - U27's rising input threshold: as low as 1.0 V in the corners named "lowest" (the data sheet gives the falling
    threshold's minimum, 1.0 V, and no minimum for the rising one);
  - U20's IN thresholds with VCCI under its lockout: the data sheet's numbers in every group but U, where they are
    taken as unspecified there and set to an assumed level.
A "legitimate request" is GATE_FINAL commanded high with +3V3 at or above 1.65 V; ARM is "true" the same way.
Every run carries review/gate/numerics.py's state check in the form review/gate/supply.py uses it (spice.unexplained:
each lockout and input comparator may change state only with a cause at its input) and is rerun with the largest step
cut by 10 and by 100 when the check fails. Simulated (ngspice 45.2); threshold models from data sheet numbers, not
the makers' models. Writes out/supply6_<name>.json and out/supply6_<name>.md.
"""
import fcntl
import json
import math
import os
import pathlib
import sys
import time
from multiprocessing import get_context

import numpy as np

sys.dont_write_bytecode = True
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import cc_scratch as CS  # noqa: E402

SP = CS.load_design(CS.ST / "review" / "gate" / "spice.py", "cc_review_gate_spice")     # run(), unexplained(): read only
ISO = CS.ISOLATORS["UCC5304DWVR"]
OPTO = CS.OPTOS["6N137S-TA1-L"]
US, MS = 1e-6, 1e-3
FULL = dict(v3=3.3, v12=12.2, v5=5.0)
LOGIC_MIN = 1.65                       # 74LVC1G11 / 74LVC1G08: specified from 1.65 V up
U21_SPEC = ((2.7, 3.6), (4.5, 5.5))    # 6N137S-TA1-L: the supply ranges its data sheet covers
Q1_VTH = (1.0, 2.5)                    # 2N7002 (Q1) threshold range (models.py)
# UCC27517 (TI SLUSAY4D): lockout on / off over temperature; input thresholds (high typ / max, low min / typ)
U27_LOCK = dict(min=(3.70, 3.45), typ=(4.20, 3.90), max=(4.65, 4.35))
U27_IN = dict(typ=(2.2, 1.2), high=(2.4, 1.2), low=(2.2, 1.0), wide=(2.4, 1.0), lowest=(1.0, 1.0))
NOW = {}                               # R12, R39, R31, R33 in ohm, from ../design.py (check_design fills it)
BEFORE = dict(r12=150.0, r39=None, r31=1e3, r33=None)   # round 6 as first drawn: no dividers
RGF = 25.0                             # output resistance given to U57 and U11
RIN20, RINP27 = 200e3, 230e3           # U20's IN pull-down, U27's IN+ pull-down
RATES = (1.0, 10.0, 100.0, 1e3, 1e4, 1e5)          # V/s: 1 V/s to 100 V/ms

U27_SUB = """.subckt u27517 vdd vss inp inn out params: von=4.2 voff=3.9 vihp=2.2 vilp=1.2 vihn=2.2 viln=1.2 td=13n
Rpd inp vss 230k
Rpu inn vdd 200k
Buv uv 0 V = V(vdd,vss) > {von} ? 1 : (V(vdd,vss) < {voff} ? 0 : (V(uvm) > 0.5 ? 1 : 0))
Ruv uv uvm 1k
Cuv uvm 0 1p
Bip ip 0 V = V(inp,vss) > {vihp} ? 1 : (V(inp,vss) < {vilp} ? 0 : (V(ipm) > 0.5 ? 1 : 0))
Rip ip ipm 1k
Cipm ipm 0 1p
Bnn nn 0 V = V(inn,vss) > {vihn} ? 1 : (V(inn,vss) < {viln} ? 0 : (V(inm) > 0.5 ? 1 : 0))
Rnn nn inm 1k
Cinm inm 0 1p
Blg lg 0 V = (V(uvm) > 0.5 && V(ipm) > 0.5 && V(inm) < 0.5) ? 1 : 0
Rlg lg lgd 1k
Clg lgd 0 {max(td, 1e-9) / 693.1}
Bh vdd out I = V(lgd) > 0.5 ? V(vdd,out) / 5 : 0
Bl out vss I = V(lgd) > 0.5 ? 0 : V(out,vss) / 0.5
Co out vss 10p
.ends
"""


# ---------------------------------------------------------------------------------------------------------------
# corners
def iso(vcci="typ", vdd="typ", inp="typ", hold="typ", tfall=1e-6):
    return dict(voni=ISO["von_i"][vcci], voffi=ISO["voff_i"][vcci], vono=ISO["von_o"][vdd], voffo=ISO["voff_o"][vdd],
                vih=ISO["vih"][inp], vil=ISO["vil"][inp], tholdi=ISO["thold_i"][hold], tholdo=ISO["thold_o"][hold],
                tfall=tfall)


def corner(**kw):
    """Every model number of one run. Defaults: typical thresholds, U20's fall delay 1 us and power-up hold typical,
    zero propagation delay in U20 and U21, U21 conducting where its data sheet says nothing."""
    c = dict(iso(), td20=0.0, vcl=ISO["vclamp"]["max"], vun=ISO["vclamp"]["max"], vihu=None, vilu=None,
             u27_von=4.2, u27_voff=3.9, u27_vih=2.2, u27_vil=1.2,
             u27_td=13e-9, drop=1.7, u21_unspec="on", u21_ift=OPTO["ift_typ"], u21_td=0.0, u21_vf10=OPTO["vf10_typ"],
             cgl=10e-12, **NOW)
    c.update(kw)
    if c["vihu"] is None:
        c["vihu"], c["vilu"] = c["vih"], c["vil"]
    return c


def par(a, b):
    return b if a is None else a * b / (a + b)


def k_in(c):
    """GATE_IN as a fraction of U57's output."""
    return par(c["r39"], RIN20) / (RGF + c["r12"] + par(c["r39"], RIN20))


def k_gl(c):
    """GATE_L as a fraction of U20's output."""
    return par(c["r33"], RINP27) / (c["r31"] + par(c["r33"], RINP27))


def u27(lock="typ", inp="typ"):
    return dict(u27_von=U27_LOCK[lock][0], u27_voff=U27_LOCK[lock][1], u27_vih=U27_IN[inp][0], u27_vil=U27_IN[inp][1])


def led_current(v, vf10, r=175.0):
    """LED current with the source at v behind r ohm (the deck's LED: n 1.7, 4 ohm, fitted to vf10 at 10 mA)."""
    i_s = CS.led_is(vf10)
    lo, hi = 0.0, max(v, 0.0) / r
    for _ in range(60):
        mid = (lo + hi) / 2
        if v - mid * r > 1.7 * CS.VT27 * math.log(mid / i_s + 1) + 4 * mid:
            lo = mid
        else:
            hi = mid
    return lo


def unspecified(v5):
    return not any(a <= v5 <= b for a, b in U21_SPEC)


def settled(c, st, v3, v12, v5):
    """The steady state the deck starts from (its .ic), for constant rails."""
    ok3 = v3 >= LOGIC_MIN
    gfin = v3 * (st["req"] if ok3 else st["rail"])
    arm = v3 * (st["armed"] if ok3 else st["rail"])
    gin = gfin * k_in(c)
    uim, uom = v3 > c["voni"], v12 > c["vono"]
    him = gin > (c["vih"] if uim else c["vihu"])
    lg20 = him and uim and uom
    giso = v12 if lg20 else (0.0 if uom else c["vun"])
    gl = giso * k_gl(c)
    led = led_current(arm, c["u21_vf10"]) > c["u21_ift"]
    cond = (c["u21_unspec"] == "on") if unspecified(v5) else led
    narm = 0.5 * math.atanh(min(v5 / 1e3 / 25e-3, 0.999)) if cond else v5
    uvm = v12 > c["u27_von"]
    ipm, inm = gl > c["u27_vih"], narm > c["u27_vih"]
    lg27 = uvm and ipm and not inm
    gdrv = v12 if lg27 else 0.0
    gate = 0.93 * gdrv
    return dict(him=him, uim=uim, uom=uom, lg20=lg20, giso=giso, gl=gl, gin=gin, led=led, narm=narm, uvm=uvm, ipm=ipm,
                inm=inm, lg27=lg27, gdrv=gdrv, gate=gate)


# ---------------------------------------------------------------------------------------------------------------
# the deck
def src(name, node, pts, const):
    if pts is None:
        return f"{name} {node} 0 {const:g}"
    return f"{name} {node} 0 PWL(" + " ".join(f"{t:.10g} {v:.6g}" for t, v in pts) + ")"


def deck(w, c, st):
    """w: dict(v3=, v12=, v5=) of PWL points (None = held at its full value; v5 None = from +12V_L through U22),
    optional dcdc=True (+12V_L behind supply.py's DC/DC model: v12 is then its open-circuit output) and
    v5_kill=(t, tau) (U22 shuts down). c: corner(). st: dict(req=0/1, armed=0/1, rail=0/1)."""
    v3_0 = w["v3"][0][1] if w.get("v3") else FULL["v3"]
    v12_0 = w["v12"][0][1] if w.get("v12") else FULL["v12"]
    L = ["* round 6 laser gate, supply study (generated by cc_supply6.py)", CS.U5304_SUB, U27_SUB,
         src("V3", "v3", w.get("v3"), FULL["v3"])]
    if w.get("dcdc"):                                           # review/gate/supply.py's +12V_L: sources only, 20 ohm
        L += [src("V12", "n12s", w.get("v12"), 12.4), "B12 n12s v12 I = max(0, (V(n12s) - V(v12)) / 20)",
              "C34 v12 0 12u", "Rload12 v12 0 1.5k"]
        v12_0 = 12.2 if v12_0 > 6 else 0.0
    else:
        L.append(src("V12", "v12", w.get("v12"), FULL["v12"]))
    if w.get("v5"):
        L.append(src("V5", "v5", w["v5"], FULL["v5"]))
        v5_0 = w["v5"][0][1]
        ref5 = "v5"
    else:                                                       # 78L05 as supply.py has it
        kill = "1"
        if w.get("v5_kill"):
            tk, tau = w["v5_kill"]
            kill = f"(time < {tk:g} ? 1 : exp(-(time - {tk:g}) / {tau:g}))"
        L += [f"B5 n5s 0 V = {kill} * min(5, max(0, V(v12) - {c['drop']:g}))", "R5 n5s v5 0.5", "C36 v5 0 10u",
              "Rload5 v5 0 400"]
        v5_0 = min(5.0, max(0.0, v12_0 - c["drop"]))
        # which side of 2.7, 3.6, 4.5 and 5.5 V +5V_L is on is read ahead of U22's 0.5 ohm (at most 3 mV away): read
        # at the pin, U21 switching on pulls the pin back across the limit and the deck chatters at that level
        ref5 = "n5s"
    unspec = "(" + " && ".join(f"(V({ref5}) < {a:g} || V({ref5}) > {b:g})" for a, b in U21_SPEC) + ")"
    u = 1 if c["u21_unspec"] == "on" else 0
    L += [
        # GATE_FINAL (U57) and ARM (U11): at the rail when commanded high; below 1.65 V of +3V3 at the rail or at 0 V
        f"Bgf gfs 0 V = V(v3) >= {LOGIC_MIN} ? {st['req']} * V(v3) : {st['rail']} * V(v3)", f"Rgf gfs gfin {RGF:g}",
        f"R12 gfin gin {c['r12']:g}", *([f"R39 gin 0 {c['r39']:g}"] if c["r39"] else []),
        f"Barm arms 0 V = V(v3) >= {LOGIC_MIN} ? {st['armed']} * V(v3) : {st['rail']} * V(v3)", f"Rarm arms arm {RGF:g}",
        # U21: LED through R13, output with R32 to +5V_L; NARM is also Q1's gate (30 pF + 5 pF, models.py)
        "R13 arm a21 150", "Vs21 a21 an21 0", "Dled21 an21 0 dled21",
        f".model dled21 d is={CS.led_is(c['u21_vf10']):.4g} n=1.7 rs=4",
        f"Bon21 on21 0 V = I(Vs21) > {c['u21_ift']:g} ? 1 : 0", "Ron21 on21 ond21 1k",
        f"Cond21 ond21 0 {max(c['u21_td'], 1e-9) / 693.1:.4g}",
        f"Bu21 narm 0 I = ({unspec} ? {u} : (V(ond21) > 0.5 ? 1 : 0)) * 25m * tanh(max(V(narm), 0) / 0.5)",
        "Cu21 narm 0 15p", "R32 v5 narm 1k", "CQ1 narm 0 35p",
        # U20, R31, R33, GATE_L (10 pF: estimate)
        f"XU20 gin v3 v3 0 0 0 giso v12 u5304 voni={c['voni']:g} voffi={c['voffi']:g} vono={c['vono']:g} "
        f"voffo={c['voffo']:g} vih={c['vih']:g} vil={c['vil']:g} vihu={c['vihu']:g} vilu={c['vilu']:g} "
        f"tholdi={c['tholdi']:g} tholdo={c['tholdo']:g} tfall={c['tfall']:g} td={c['td20']:g} vcl={c['vcl']:g} "
        f"vun={c['vun']:g}",
        f"R31 giso gl {c['r31']:g}", *([f"R33 gl 0 {c['r33']:g}"] if c["r33"] else []), f"Cgl gl 0 {c['cgl']:g}",
        f"XU27 v12 0 gl narm gdrv u27517 von={c['u27_von']:g} voff={c['u27_voff']:g} vihp={c['u27_vih']:g} "
        f"vilp={c['u27_vil']:g} vihn={c['u27_vih']:g} viln={c['u27_vil']:g} td={c['u27_td']:g}",
        # R34, R35 and the laser's input as gate.py has it (470 pF of cable and an LED with 1.5 kohm: estimates)
        "R34 gdrv gate 100", "R35 gate 0 10k", "Ccab gate 0 470p", "Dlas gate las dlas", ".model dlas d is=1e-18 n=1.6",
        "Rlas las 0 1.5k"]
    if w.get("led"):                                            # D8 (green; the fault deck's model) with R24
        rs = "" if w["led"] is True else f" rs={w['led']:g}"    # led = a number: that many ohm in series (assumed)
        L += ["R24 v5 ledl 2.2k", "D8 ledl 0 dgrn", f".model dgrn d is=4.5e-29 n=2.0{rs}", "Cledl ledl 0 5p"]
    if w.get("bridge"):
        L.append(f"Rbridge {w['bridge'][0]} {w['bridge'][1]} 10m")
    s = settled(c, st, v3_0, v12_0, v5_0)
    b = lambda x: 1 if x else 0                                 # noqa: E731
    ic = (f".ic v(xu20.him)={b(s['him'])} v(xu20.uim)={b(s['uim'])} v(xu20.uom)={b(s['uom'])} v(xu20.ei)={b(s['uim'])} "
          f"v(xu20.eo)={b(s['uom'])} v(xu20.lgd)={b(s['lg20'])} v(ond21)={b(s['led'])} v(narm)={s['narm']:.4g} "
          f"v(gin)={s['gin']:.4g} v(giso)={s['giso']:.4g} v(gl)={s['gl']:.4g} v(xu27.uvm)={b(s['uvm'])} v(xu27.ipm)={b(s['ipm'])} v(xu27.inm)={b(s['inm'])} "
          f"v(xu27.lgd)={b(s['lg27'])} v(gdrv)={s['gdrv']:.4g} v(gate)={s['gate']:.4g}")
    if not w.get("v5"):
        ic += f" v(v5)={v5_0:.4g}"
    if w.get("dcdc"):
        ic += f" v(v12)={v12_0:.4g}"
    L.append(ic)
    return "\n".join(L) + "\n", s


SAVE = dict(gate="v(gate)", gdrv="v(gdrv)", gl="v(gl)", giso="v(giso)", gin="v(gin)", narm="v(narm)", v3="v(v3)",
            v12="v(v12)", v5="v(v5)", him="v(xu20.him)", uim="v(xu20.uim)", uom="v(xu20.uom)", eo="v(xu20.eo)",
            uvm="v(xu27.uvm)",
            ipm="v(xu27.ipm)", inm="v(xu27.inm)")


def crossings(pts, level, min_slope=1e3):
    """Times at which a PWL crosses a level on a segment steeper than min_slope (V/s)."""
    out = []
    for (t0, a), (t1, b) in zip(pts, pts[1:]):
        if t1 > t0 and (a - level) * (b - level) < 0 and abs(b - a) / (t1 - t0) >= min_slope:
            out.append(t0 + (level - a) / (b - a) * (t1 - t0))
    return out


def fine_windows(w, c, before=30e-9, after=1.3e-6):
    """Stretches to resolve with 5 ns steps: from just before each fast crossing of a threshold by a supply until
    U20's 1 us fall delay after it is over."""
    ts = []
    if w.get("v3"):
        ki = k_in(c)
        for lv in {c["voni"], c["voffi"], LOGIC_MIN, c["vih"], c["vil"], c["vih"] / ki, c["vil"] / ki, c["vihu"] / ki,
                   c["vilu"] / ki}:
            if 0 < lv < FULL["v3"]:
                ts += crossings(w["v3"], lv)
    if w.get("v12") and not w.get("dcdc"):
        kg = k_gl(c)
        for lv in {c["vono"], c["voffo"], c["u27_von"], c["u27_voff"], c["u27_vih"] / kg, c["u27_vil"] / kg}:
            if 0 < lv < FULL["v12"]:
                ts += crossings(w["v12"], lv)
    if w.get("v5"):
        for lv in (2.7, 3.6, 4.5, c["u27_vih"], c["u27_vil"]):
            ts += crossings(w["v5"], lv)
    out = []
    for a, b_ in sorted((max(t - before, 1e-9), t + after) for t in ts):
        if out and a <= out[-1][1]:
            out[-1] = (out[-1][0], max(out[-1][1], b_))
        else:
            out.append((a, b_))
    return out


def step_source(wins, t_end, spacing=5e-9, most=40000):
    if not wins:
        return ""
    total = sum(min(b, t_end) - a for a, b in wins if a < t_end)
    spacing = max(spacing, total / most)
    pts, k = [], 0
    for a, b in wins:
        n = int((min(b, t_end) - a) / spacing)
        for i in range(max(n, 0) + 1):
            pts.append(f"{a + i * spacing:.12e} {k % 2 * 1e-3:g}")
            k += 1
    return ("Vstep nstep 0 PWL(0 0\n" + "\n".join("+ " + " ".join(pts[i:i + 40]) for i in range(0, len(pts), 40))
            + ")\nRstep nstep 0 1k\n")


def longest(t, mask):
    if not mask.any():
        return 0.0
    idx = np.flatnonzero(np.diff(np.concatenate(([0], mask.astype(np.int8), [0]))))
    a, b = idx[::2], np.minimum(idx[1::2], len(t) - 1)
    return float((t[b] - t[a]).max())


def simulate(w, c, st, tmax=None, tries=3, timeout=150):
    text, s0 = deck(w, c, st)
    t_end = w["t_end"]
    wins = [] if tmax else fine_windows(w, c)
    th = [("uim", "v3", c["voni"], c["voffi"]), ("uom", "v12", c["vono"], c["voffo"]),
          ("him", "gin", min(c["vih"], c["vihu"]), max(c["vil"], c["vilu"])),
          ("uvm", "v12", c["u27_von"], c["u27_voff"]), ("ipm", "gl", c["u27_vih"], c["u27_vil"]),
          ("inm", "narm", c["u27_vih"], c["u27_vil"])]
    base = tmax or min(t_end / 4000, 100e-6 if wins else 1.0)
    gave_up = 0
    for k in range(tries):
        mx = base / 10 ** k
        try:
            d1 = SP.run(text + step_source(wins, t_end), f"tran {mx:g} {t_end:g} 0 {mx:g} uic", SAVE, timeout=timeout)
        except Exception:                                       # noqa: BLE001
            if k == 0:
                raise
            gave_up = 1                                         # a finer rerun that did not finish: the pass before it stands
            break
        d, finer = d1, k
        odd = SP.unexplained(d, th, ahead=1e-6, tol=5e-3)
        if not odd:
            break
    t, g = d["time"], d["gate"]
    dt = np.diff(t, append=t[-1])
    m = t >= w["t0"]
    req = (d["v3"] >= LOGIC_MIN) if st["req"] else np.zeros(len(t), bool)
    arm = (d["v3"] >= LOGIC_MIN) if st["armed"] else np.zeros(len(t), bool)
    us = lambda mask: round(float((dt * mask).sum()) * 1e6, 4)          # noqa: E731
    nr = m & ~req
    k0 = int(np.searchsorted(t, w["t0"]))
    # U20's output side not enabled for 0.3 us or more (GATE_L has settled by then: its time constant is 32 ns)
    last_on = np.maximum.accumulate(np.where(d["eo"] > 0.5, t, -1.0))
    off = m & (d["eo"] < 0.5) & (t - last_on > 0.3e-6)
    r = dict(points=len(t), finer_steps_tried=finer, state_changes_with_no_cause=int(odd), finer_rerun_did_not_finish=gave_up,
             start_gate_V=round(float(g[min(k0, len(t) - 1)]), 2), start_gate_expected_V=round(s0["gate"], 2),
             no_request_above_0p5V_us=us(nr & (g > 0.5)), no_request_above_2V_us=us(nr & (g > 2.0)),
             no_request_longest_above_0p5V_us=round(longest(t, nr & (g > 0.5)) * 1e6, 4),
             no_request_longest_above_2V_us=round(longest(t, nr & (g > 2.0)) * 1e6, 4),
             no_request_peak_V=round(float(g[nr].max()) if nr.any() else 0.0, 3),
             no_request_driver_out_above_2V_us=us(nr & (d["gdrv"] > 2.0)),
             request_armed_above_2V_us=us(m & req & arm & (g > 2.0)), request_armed_us=us(m & req & arm),
             end=dict(v12=round(float(d["v12"][-1]), 3), v5=round(float(d["v5"][-1]), 3), giso=round(float(d["giso"][-1]), 3),
                      gl=round(float(d["gl"][-1]), 3), gate=round(float(g[-1]), 3)),
             highest=dict(v12=round(float(d["v12"][m].max()), 3), gl=round(float(d["gl"][m].max()), 3),
                          gate=round(float(g[m].max()), 3)),
             request_arm_false_above_0p5V_us=us(m & req & ~arm & (g > 0.5)),
             request_arm_false_above_2V_us=us(m & req & ~arm & (g > 2.0)),
             # the clamp (Q1's gate is NARM): ARM not true, the laser side's 5 V present, NARM under Q1's threshold
             clamp_narm_below_2p5V_us=us(m & ~arm & (d["v5"] >= 2.7) & (d["narm"] < Q1_VTH[1])),
             clamp_narm_below_1V_us=us(m & ~arm & (d["v5"] >= 2.7) & (d["narm"] < Q1_VTH[0])),
             # U27 reads its IN- as low ("armed") while ARM is not true and U27 is out of lockout
             u27_reads_armed_arm_false_us=us(m & ~arm & (d["inm"] < 0.5) & (d["uvm"] > 0.5)),
             # with U20's output side not enabled: the highest level on GATE_L, and U27 (out of lockout) reading it high
             gate_l_max_u20_not_enabled_V=round(float(d["gl"][off].max()) if off.any() else 0.0, 3),
             u27_reads_request_u20_not_enabled_us=us(off & (d["ipm"] > 0.5) & (d["uvm"] > 0.5)))
    if r["no_request_peak_V"] > 0.5:
        i = int(np.argmax(np.where(nr, g, -1.0)))
        r["at_peak"] = dict(t_us=round(float(t[i]) * 1e6, 4), v3=round(float(d["v3"][i]), 3),
                            v12=round(float(d["v12"][i]), 2), v5=round(float(d["v5"][i]), 2))
    if r["clamp_narm_below_2p5V_us"] > 0:
        mk = m & ~arm & (d["v5"] >= 2.7) & (d["narm"] < Q1_VTH[1])
        r["clamp_v5_range_V"] = [round(float(d["v5"][mk].min()), 2), round(float(d["v5"][mk].max()), 2)]
        r["clamp_v3_range_V"] = [round(float(d["v3"][mk].min()), 2), round(float(d["v3"][mk].max()), 2)]
    return r


def run_one(job):
    try:
        r = simulate(job["w"], job["c"], job["st"], job.get("tmax"), job.get("tries", 3), job.get("timeout", 150))
    except Exception as e:                                      # noqa: BLE001  (reported, not hidden)
        r = dict(error=str(e)[-240:])
    return dict(group=job["group"], waveform=job["wname"], corner=job["cname"], state=state_name(job["st"]),
                c=job["c"], extra=job.get("extra"), r=r)


def state_name(st):
    return (("request" if st["req"] else "no request") + ", " + ("armed" if st["armed"] else "unarmed") + "; logic "
            "outputs below 1.65 V " + ("at the rail" if st["rail"] else "at 0 V"))


STATES = [dict(req=r, armed=a, rail=1) for r in (0, 1) for a in (0, 1)]
STATES0 = [dict(req=r, armed=a, rail=0) for r in (0, 1) for a in (0, 1)]


# ---------------------------------------------------------------------------------------------------------------
# waveforms: each returns (PWL points, start of the scored time, end of the run)
def fmt_t(x):
    return f"{x * 1e6:g} us" if x < 1e-3 else f"{x * 1e3:g} ms"


def fmt_rate(r):
    return f"{r:g} V/s" if r < 1e3 else f"{r / 1e3:g} V/ms"


def ramp_up(F, rate):
    d = F / rate
    pre, tail = min(max(2e-6, 0.01 * d), 1e-3), max(300e-6, 0.03 * d)
    return [(0, 0), (pre, 0), (pre + d, F), (pre + d + tail, F)], pre, pre + d + tail


def ramp_down(F, rate):
    d = F / rate
    pre, tail = min(max(2e-6, 0.01 * d), 1e-3), max(20e-6, 0.03 * d)
    return [(0, F), (pre, F), (pre + d, 0), (pre + d + tail, 0)], pre, pre + d + tail


def stall_up(F, lv, pre=2e-6):
    return [(0, 0), (pre, 0), (pre + 1e-3, lv), (pre + 6e-3, lv), (pre + 7e-3, F), (pre + 8e-3, F)], pre, pre + 8e-3


def dip(F, lv, pre=2e-6):
    return [(0, F), (pre, F), (pre + 1e-3, lv), (pre + 6e-3, lv), (pre + 7e-3, F), (pre + 8e-3, F)], pre, pre + 8e-3


def stair(F, step=0.1, tr=0.2e-3, dwell=1e-3, pre=2e-6):
    n = int(round(F / step - 1e-9))
    lv = [round(step * k, 4) for k in range(1, n + 1)]
    if lv[-1] < F - 1e-9:
        lv.append(F)
    seq = lv + lv[-2::-1] + [0.0]
    pts, t, v = [(0, 0), (pre, 0)], pre, 0.0
    for x in seq:
        pts += [(t + tr, x), (t + tr + dwell, x)]
        t += tr + dwell
    return pts, pre, t


EXP_U = (0.01, 0.02, 0.035, 0.05, 0.075, 0.1, 0.15, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1, 1.2, 1.4, 1.6, 1.8, 2,
         2.3, 2.6, 3, 3.5, 4, 5, 6, 8, 10, 12)


def expo(t0, v0, v1, tau, upto=12):
    return [(t0 + u * tau, v1 + (v0 - v1) * math.exp(-u)) for u in EXP_U if u <= upto]


def drop(F, target, tau, pre=2e-6):
    pts = [(0, F), (pre, F)] + expo(pre, F, target, tau) + [(pre + 12.5 * tau, target)]
    t_end = pre + 12.5 * tau + max(3e-6, 2 * tau)
    return pts + [(t_end, target)], pre, t_end


def fast_dip(F, target, tau, pre=2e-6):
    down = expo(pre, F, target, tau, upto=5)
    t1, v1 = down[-1]
    up = expo(t1, v1, F, tau)
    t_end = up[-1][0] + 0.5 * tau + max(8 * tau, 250e-6)
    return [(0, F), (pre, F)] + down + up + [(up[-1][0] + 0.5 * tau, F), (t_end, F)], pre, t_end


def scale(pts, k):
    return [(t, v * k) for t, v in pts]


def jobs_for(group, sup, waves, corners, states, extra=None):
    J = []
    for wn, (pts, t0, t_end) in waves.items():
        for cn, c in corners:
            for st in states:
                w = dict(t0=t0, t_end=t_end)
                if sup == "all":                                # every rail in proportion; +5V_L through U22
                    w.update(v3=scale(pts, FULL["v3"]), v12=scale(pts, FULL["v12"]))
                else:
                    w[sup] = pts
                if extra:
                    w.update(extra)
                J.append(dict(group=group, wname=wn, w=w, cname=cn, c=c, st=st))
    return J


def std_waves(sup, name, drops, dips, taus=(1e-6, 10e-6, 100e-6, 1e-3, 5e-3), dip_taus=(1e-6, 10e-6, 100e-6, 1e-3)):
    F = 1.0 if sup == "all" else FULL[sup]
    W = {}
    for r in RATES:
        rr = r / (FULL["v12"] if sup == "all" else 1.0)         # "all": the rate is +12V_L's
        W[f"{name} up at {fmt_rate(r)}"] = ramp_up(F, rr)
        W[f"{name} down at {fmt_rate(r)}"] = ramp_down(F, rr)
    for tau in taus:
        for tg in drops:
            W[f"{name} drops to {tg:g} {'x full' if sup == 'all' else 'V'}, time constant {fmt_t(tau)}"] = drop(F, tg, tau)
    for tau in dip_taus:
        for tg in dips:
            W[f"{name} dips to {tg:g} {'x full' if sup == 'all' else 'V'} and back, time constant {fmt_t(tau)}"] = fast_dip(F, tg, tau)
    return W


def levels(F, step=0.1):
    return [round(step * k, 4) for k in range(0, int(round(F / step - 1e-9)) + 1) if step * k < F - 1e-9]


def groups(which, thin=1):
    G, about = {}, {}
    # ---- A: +3V3 moves, +12V_L and +5V_L stay up --------------------------------------------------------------
    if "A" in which:
        W = std_waves("v3", "+3V3", drops=(0, 1.0, 1.5, 1.62, 2.0, 2.4, 2.6), dips=(0, 1.62, 2.4),
                      taus=(1e-6, 3e-6, 10e-6, 100e-6, 1e-3, 5e-3))
        W["+3V3 staircase: every 0.1 V up and then down, 1 ms on each"] = stair(FULL["v3"])
        Cn = []
        for a in ("min", "typ", "max"):
            for b_ in ("min", "typ", "max"):
                for tf, hold in ((1e-6, "min"), (0.0, "min"), (1e-6, "typ")):
                    if hold == "typ" and a != b_:
                        continue
                    Cn.append((f"U20 VCCI lockout {a}, IN thresholds {b_}, fall delay {tf * 1e6:g} us, power-up hold "
                               f"{'0' if hold == 'min' else 'typical'}; U21 LED threshold 250 uA",
                               corner(**iso(a, "typ", b_, hold, tf), u21_ift=OPTO["if_off_max"])))
        for ift, nm in ((OPTO["ift_typ"], "1.35 mA (typical)"), (OPTO["ift_max"], "5 mA (maximum)")):
            Cn.append((f"U20 VCCI lockout min, IN thresholds min, fall delay 1 us, power-up hold 0; U21 LED threshold {nm}",
                       corner(**iso("min", "typ", "min", "min", 1e-6), u21_ift=ift)))
        J = jobs_for("A", "v3", W, Cn[::thin], STATES) + jobs_for("A", "v3", W, Cn[:1], STATES0)
        # a stall on the way up and a dip from full, at every 0.1 V, at the three all-one-end corners
        W2 = {}
        for lv in levels(FULL["v3"]):
            W2[f"+3V3 stalls at {lv:g} V for 5 ms on the way up"] = stall_up(FULL["v3"], lv)
            W2[f"+3V3 dips to {lv:g} V for 5 ms"] = dip(FULL["v3"], lv)
        C2 = [("U20 VCCI lockout min, IN thresholds min, fall delay 1 us, power-up hold 0; U21 LED threshold 250 uA",
               corner(**iso("min", "typ", "min", "min", 1e-6), u21_ift=OPTO["if_off_max"])),
              ("U20 all typical, fall delay 1 us, power-up hold typical; U21 LED threshold 1.35 mA", corner()),
              ("U20 VCCI lockout max, IN thresholds max, fall delay 0, power-up hold typical; U21 LED threshold 5 mA",
               corner(**iso("max", "typ", "max", "typ", 0.0), u21_ift=OPTO["ift_max"]))]
        J += jobs_for("A", "v3", W2, C2, STATES) + jobs_for("A", "v3", W2, C2[:1], STATES0)
        G["A"] = J
        about["A"] = ("+3V3 moves; +12V_L (12.2 V) and +5V_L (5 V) stay up. Corners: U20's VCCI lockout (min, typ, max) x IN "
                      "thresholds (min, typ, max) x fall delay (1 us, 0) with power-up hold 0, then hold typical (fall delay "
                      "1 us) with both at min, at typ and at max, all with U21's LED threshold at 250 uA, and the all-minimum "
                      "corner again with that threshold at 1.35 and 5 mA: 23 corners on the ramps, the fast drops and dips and the "
                      "staircase; three corners (all min, all typ, all max) on the 5 ms stalls and dips at each 0.1 V. "
                      "States: request or none x armed or not, logic outputs at the rail below 1.65 V; the first corner "
                      "also with them at 0 V.")
    # ---- B: +12V_L moves, +5V_L follows through U22; +3V3 up -------------------------------------------------
    if "B" in which:
        W = std_waves("v12", "+12V_L (and +5V_L through U22)", drops=(0, 3.0, 4.5, 5.2, 6.5), dips=(0, 5.0),
                      taus=(1e-6, 100e-6, 5e-3), dip_taus=(10e-6, 1e-3))
        W["+12V_L staircase: every 0.1 V up and then down, 1 ms on each"] = stair(FULL["v12"])
        Cn = []
        for a in ("min", "typ", "max"):
            for dr in (1.0, 1.7, 2.0):
                for u in ("on", "off"):
                    Cn.append((f"U20 VDD lockout {a}, U22 dropout {dr:g} V, U21 unspecified = {u}; U27 lockout min, inputs "
                               "typical; fall delay 1 us, hold 0",
                               corner(**iso("typ", a, "typ", "min", 1e-6), **u27("min", "typ"), drop=dr, u21_unspec=u)))
        base = dict(iso("typ", "min", "typ", "min", 1e-6), drop=1.7, u21_unspec="on")
        for lk in ("typ", "max"):
            Cn.append((f"U20 VDD lockout min, U22 dropout 1.7 V, U21 unspecified = on; U27 lockout {lk}, inputs typical; "
                       "fall delay 1 us, hold 0", corner(**dict(base, **u27(lk, "typ")))))
        for inn in ("high", "low", "wide", "lowest"):
            Cn.append((f"U20 VDD lockout min, U22 dropout 1.7 V, U21 unspecified = on; U27 lockout min, inputs {inn}; "
                       "fall delay 1 us, hold 0", corner(**dict(base, **u27("min", inn)))))
        Cn.append(("U20 VDD lockout min, U22 dropout 1.7 V, U21 unspecified = on; U27 lockout min, inputs typical; fall "
                   "delay 0, hold 0", corner(**dict(base, **u27("min", "typ"), tfall=0.0))))
        Cn.append(("U20 VDD lockout min, U22 dropout 1.7 V, U21 unspecified = on; U27 lockout min, inputs typical; fall "
                   "delay 1 us, hold typical", corner(**dict(base, **u27("min", "typ"), **{k: v for k, v in iso("typ", "min").items()
                                                                                         if k.startswith("thold")}))))
        G["B"] = jobs_for("B", "v12", W, Cn[::thin], STATES)
        about["B"] = ("+12V_L moves and +5V_L follows it through U22 (supply.py's 78L05: input less the dropout, 5 V at "
                      "most, 0.5 ohm, C36 10 uF, 400 ohm load); +3V3 stays up. Corners: U20's VDD lockout (min, typ, max) x "
                      "U22's dropout (1.0, 1.7, 2.0 V) x U21 conducting or open where unspecified, with U27's lockout "
                      "minimum; then, from VDD lockout min / dropout 1.7 V / U21 on: U27's lockout typ and max, U27's input "
                      "thresholds high, low, wide and lowest (1.0 V rising), U20's fall delay 0, and its power-up hold typical: "
                      "26 corners. U20's output is a stiff 2.1 V source whenever its output side is not enabled.")
    # ---- C: +5V_L alone (forced), +12V_L and +3V3 up -----------------------------------------------------------
    if "C" in which:
        W = std_waves("v5", "+5V_L alone", drops=(0, 1.0, 2.0, 2.3, 3.0, 4.0), dips=(0, 2.0, 4.0),
                      taus=(1e-6, 50e-6, 5e-3), dip_taus=(10e-6, 1e-3))
        W["+5V_L staircase: every 0.1 V up and then down, 1 ms on each"] = stair(FULL["v5"])
        for lv in levels(FULL["v5"], 0.5):
            W[f"+5V_L held at {lv:g} V throughout"] = ([(0, lv), (2e-3, lv)], 2e-6, 2e-3)
        Cn = [(f"U27 inputs {inn}, U21 unspecified = {u}; everything else typical", corner(**u27("typ", inn), u21_unspec=u))
              for inn in ("typ", "high", "low", "wide", "lowest") for u in ("on", "off")]
        G["C"] = jobs_for("C", "v5", W, Cn[::thin], STATES)
        about["C"] = ("+5V_L alone, driven directly (U22 shut down, or its output shorted or overloaded), with +12V_L at "
                      "12.2 V and +3V3 up. Corners: U27's input thresholds (typ, high, low, wide, lowest) x U21 conducting or "
                      "open where unspecified: 10 corners.")
    # ---- D: +12V_L alone lost, +5V_L held ------------------------------------------------------------------------
    if "D" in which:
        W = std_waves("v12", "+12V_L alone (+5V_L held at 5 V)", drops=(0, 3.0, 4.5, 5.2), dips=(0, 4.5),
                      taus=(1e-6, 100e-6, 5e-3), dip_taus=(10e-6, 1e-3))
        W["+12V_L staircase (+5V_L held at 5 V): every 0.1 V up and then down, 1 ms on each"] = stair(FULL["v12"])
        Cn = []
        for a in ("min", "typ", "max"):
            for lk in ("min", "max"):
                for tf in (1e-6, 0.0):
                    Cn.append((f"U20 VDD lockout {a}, U27 lockout {lk}, fall delay {tf * 1e6:g} us, hold 0",
                               corner(**iso("typ", a, "typ", "min", tf), **u27(lk, "typ"))))
            Cn.append((f"U20 VDD lockout {a}, U27 lockout typ, fall delay 1 us, hold typical",
                       corner(**iso("typ", a, "typ", "typ", 1e-6))))
            Cn.append((f"U20 VDD lockout {a}, U27 lockout min, inputs lowest, fall delay 1 us, hold maximum",
                       corner(**iso("typ", a, "typ", "max", 1e-6), **u27("min", "lowest"))))
        G["D"] = jobs_for("D", "v12", W, Cn[::thin], STATES, extra=dict(v5=[(0, 5.0), (1.0, 5.0)]))
        about["D"] = ("For completeness: +12V_L alone moves while +5V_L is held at 5 V (it cannot be on this board, where "
                      "U22 feeds +5V_L from +12V_L) and +3V3 is up. Corners: U20's VDD lockout (min, typ, max) x U27's "
                      "lockout (min, max) x U20's fall delay (1 us, 0) with hold 0, each VDD lockout with everything else "
                      "typical, and each with U27's lockout minimum, its inputs lowest (1.0 V) and U20's power-up hold "
                      "maximum (35 us): 18 corners. U20's output is a stiff 2.1 V source whenever its output side is not "
                      "enabled.")
    # ---- E: every rail together ------------------------------------------------------------------------------------
    if "E" in which:
        W = std_waves("all", "all rails together", drops=(0, 0.3, 0.5, 0.7), dips=(0, 0.5), taus=(1e-6, 100e-6, 5e-3),
                      dip_taus=(10e-6, 1e-3))
        Cn = []
        for u in ("on", "off"):
            Cn += [(f"everything minimum, fall delay 1 us, hold 0, U21 LED threshold 250 uA, U21 unspecified = {u}",
                    corner(**iso("min", "min", "min", "min", 1e-6), **u27("min", "lowest"), u21_ift=OPTO["if_off_max"], u21_unspec=u)),
                   (f"everything typical, fall delay 1 us, hold typical, U21 unspecified = {u}", corner(u21_unspec=u)),
                   (f"everything maximum, fall delay 0, hold typical, U21 LED threshold 5 mA, U21 unspecified = {u}",
                    corner(**iso("max", "max", "max", "typ", 0.0), **u27("max", "high"), u21_ift=OPTO["ift_max"], u21_unspec=u))]
        G["E"] = jobs_for("E", "all", W, Cn[::thin], STATES + STATES0)
        about["E"] = ("+3V3 and +12V_L move together in proportion (the board's own power-up and power-down: both come "
                      "from the logic 5 V), +5V_L through U22. The rates named are +12V_L's. Corners: everything at its "
                      "minimum (U27's inputs lowest, 1.0 V), typical or maximum x U21 conducting or open where unspecified: 6 "
                      "corners; logic outputs below 1.65 V at the rail and at 0 V.")
    # ---- F: +12V_L ramps while +3V3 sits at a level ---------------------------------------------------------------
    if "F" in which:
        W = {}
        for r in RATES:
            W[f"+12V_L up at {fmt_rate(r)}"] = ramp_up(FULL["v12"], r)
            W[f"+12V_L down at {fmt_rate(r)}"] = ramp_down(FULL["v12"], r)
        Cn = [("everything minimum, fall delay 1 us, hold 0, U21 LED threshold 250 uA",
               corner(**iso("min", "min", "min", "min", 1e-6), **u27("min", "lowest"), u21_ift=OPTO["if_off_max"])),
              ("everything typical, fall delay 1 us, hold typical", corner()),
              ("everything maximum, fall delay 0, hold typical, U21 LED threshold 5 mA",
               corner(**iso("max", "max", "max", "typ", 0.0), **u27("max", "high"), u21_ift=OPTO["ift_max"]))]
        J = []
        for lv in (0.0, 1.0, 1.3, 1.62, 2.0, 2.45, 2.6, 2.8):
            J += jobs_for("F", "v12", {f"{k}, +3V3 held at {lv:g} V": v for k, v in W.items()}, Cn[::thin], STATES,
                          extra=dict(v3=[(0, lv), (100.0, lv)]))
        G["F"] = J
        about["F"] = ("+12V_L ramps (and +5V_L through U22) while +3V3 sits at 0, 1.0, 1.3, 1.62, 2.0, 2.45, 2.6 or 2.8 V. "
                      "Corners: everything minimum (U27's inputs lowest, 1.0 V), typical, maximum: 3.")
    # ---- R: the residual of the first round 6 circuit, on this one; R0: on the circuit without the dividers ---
    if "R" in which:
        G["R"] = residual_jobs("R", {})[::thin]
        about["R"] = ("The residual found on the first round 6 circuit, on this one: +3V3 falls in a straight line from "
                      "3.3 V to 0 at a set slew rate, +12V_L and +5V_L up. U20's VCCI lockout (min, typ, max) x IN "
                      "thresholds (min, typ) x fall delay (1 us, 0), U21's LED threshold 250 uA (and 1.35 mA at the "
                      "all-minimum corner); states: armed with no request, unarmed with no request, armed with a request "
                      "(logic outputs at the rail below 1.65 V), and armed with no request with them at 0 V. Largest time "
                      "step 1 ns (2 ns under 0.3 V/us).")
    if "R0" in which:
        G["R0"] = residual_jobs("R0", BEFORE, inps=("min",), tfs=(1e-6,), states=RES_STATES[:2], both_ift=False)[::thin]
        about["R0"] = ("Before: the same falls on the circuit without the dividers (R12 150 ohm, no R39, R31 1 kohm, no "
                       "R33). U20's VCCI lockout (min, typ, max), IN thresholds minimum, fall delay 1 us, U21's LED "
                       "threshold 250 uA; states: armed and unarmed with no request, logic outputs at the rail.")
    if "U" in which:
        G["U"] = residual_jobs("U", {}, inps=("min",), tfs=(1e-6,), both_ift=False, xs=U_LEVELS,
                               states=[RES_STATES[0], RES_STATES[3], RES_STATES[1]])[::thin]
        about["U"] = ("A separate assumption, not a data sheet number: U20's IN thresholds are taken as unspecified once "
                      "VCCI is under its lockout (the input side still runs for the fall delay, up to 1 us). IN is then "
                      "read as high above an assumed level: 1.2 V, 0.8 V, 0.4 V, or at any level. The same falls of +3V3 as "
                      "group R on the circuit with the dividers; VCCI lockout (min, typ, max), IN thresholds minimum above "
                      "the lockout, fall delay 1 us, U21's LED threshold 250 uA; states: armed with no request (logic "
                      "outputs below 1.65 V at the rail, and at 0 V) and unarmed with no request (at the rail).")
    # ---- S: U20's output as a stiff 2.1 V source while not enabled, with the divider (S) and without it (S0) -----
    if "S" in which or "S0" in which:
        Wb = std_waves("v12", "+12V_L (and +5V_L through U22)", drops=(0, 3.0, 4.5, 5.2, 6.5), dips=(0, 5.0),
                       taus=(1e-6, 100e-6, 5e-3), dip_taus=(10e-6, 1e-3))
        Wb["+12V_L staircase: every 0.1 V up and then down, 1 ms on each"] = stair(FULL["v12"])
        Wd = std_waves("v12", "+12V_L alone (+5V_L held at 5 V)", drops=(0, 3.0, 4.5, 5.2), dips=(0, 4.5),
                       taus=(1e-6, 100e-6, 5e-3), dip_taus=(10e-6, 1e-3))
        Wd["+12V_L staircase (+5V_L held at 5 V): every 0.1 V up and then down, 1 ms on each"] = stair(FULL["v12"])
        for g, ckt, nm in (("S", {}, "with the divider (R31, R33 as in design.py)"),
                           ("S0", dict(r31=BEFORE["r31"], r33=BEFORE["r33"]), "before: R31 1 kohm and no R33")):
            if g not in which:
                continue
            Cn = []
            for a in ("min", "max"):
                for lk in ("min", "max"):
                    Cn.append((f"U20 VDD lockout {a}, U27 lockout {lk}, U27 inputs lowest (1.0 V), fall delay 1 us, hold 0",
                               corner(**iso("typ", a, "typ", "min", 1e-6), **u27(lk, "lowest"), **ckt)))
            Cn.append(("U20 VDD lockout max, U27 lockout min, U27 inputs lowest (1.0 V), fall delay 1 us, hold maximum (35 us)",
                       corner(**iso("typ", "max", "typ", "max", 1e-6), **u27("min", "lowest"), **ckt)))
            Cn.append(("U20 VDD lockout max, U27 lockout min, U27 inputs typical (2.2 / 1.2 V), fall delay 1 us, hold 0",
                       corner(**iso("typ", "max", "typ", "min", 1e-6), **u27("min", "typ"), **ckt)))
            G[g] = (jobs_for(g, "v12", Wb, Cn[::thin], STATES)
                    + jobs_for(g, "v12", Wd, Cn[::thin], STATES, extra=dict(v5=[(0, 5.0), (1.0, 5.0)])))
            about[g] = ("U20's output taken as a stiff 2.1 V source whenever its output side is not enabled, " + nm + ". "
                        "+12V_L moves, with +5V_L through U22 (dropout 1.7 V) and with +5V_L held at 5 V: ramps both ways "
                        "at 1 V/s to 100 V/ms, drops and dips with time constants from 1 us to 5 ms, and a staircase "
                        "with 1 ms on every 0.1 V; +3V3 up. Corners: U20's VDD lockout (min, max) x U27's lockout (min, "
                        "max) with U27's inputs lowest (rising threshold 1.0 V) and power-up hold 0; then VDD lockout max "
                        "/ U27 lockout min with the hold at its maximum (35 us), and with U27's inputs typical: 6 corners. "
                        "U21 conducts where its data sheet says nothing.")
    # ---- L: three bridges at U20 whose outcome depends on what PS2 can deliver ------------------------------------
    if "L" in which:
        up = lambda tr: ([(0, 0), (2e-6, 0), (2e-6 + tr, 12.4), (2e-6 + tr + 20e-3, 12.4)], 2e-6, 2e-6 + tr + 20e-3)   # noqa: E731
        W = {"PS2 comes up in 2 ms, then 20 ms": up(2e-3), "PS2 comes up in 200 ms, then 20 ms": up(0.2)}
        J = []
        for bn, br, led in LBRIDGES:
            for vn, kw in LCLAMPS:
                for a in ("min", "max"):
                    c = corner(**iso("typ", a, "typ", "min", 1e-6), **u27("min", "lowest"), **kw)
                    J += jobs_for("L", "v12", {f"{bn}; {k}": v for k, v in W.items()},
                                  [(f"{vn}; U20 VDD lockout {a}, U27 lockout min, U27 inputs lowest (1.0 V)", c)], STATES,
                                  extra=dict(dcdc=True, led=led, bridge=br))
        for x in J:
            x["extra"] = dict(bridge=x["wname"].split(";")[0], clamp=x["cname"].split(";")[0])
            x.update(tries=3, timeout=60)       # a bridge can make the supply and U20 oscillate: 60 s for each pass
        G["L"] = J[::thin]
        about["L"] = ("Three pad bridges at U20 whose outcome depends on what the laser-side supply can deliver, and the "
                      "same runs with no bridge. +12V_L comes from review/gate/supply.py's model of PS2: its open-circuit "
                      "voltage (0 to 12.4 V in 2 ms or in 200 ms, then held for 20 ms) behind 20 ohm, sourcing only (0.62 A "
                      "into a short, about 1 W at 2 V), with C34 and a 1.5 kohm load; +5V_L through U22; D8 is the fault "
                      "deck's green LED (no series resistance) with R24 2.2 kohm from +5V_L. The two bridges onto the LED are run a second time "
                      f"with {LED_RS:g} ohm in series with D8 (an assumed number: the rail then stops higher). U20's output "
                      "while its output side is not enabled: a stiff 2.1 V source, or only the clamp (1.5 ohm above 1.8 V: 2.1 V at 200 mA, "
                      "the data sheet's maximum; or 1.5 ohm above 1.2 V: 1.5 V at 200 mA, its typical). U20's VDD lockout "
                      "min and max, U27's lockout minimum and its inputs lowest (1.0 V). The largest time step is 1/4000 "
                      "of the run. With GATE_ISO_OUT bridged onto the LED and a request present, U20 and the supply "
                      "oscillate around U20's lockout; each pass of a run stops after 60 s of computing, and where a "
                      "rerun with finer steps does not finish, the pass before it stands and the state check's count is "
                      "reported as it is.")
    return G, about


LED_RS = 10.0                          # ohm in series with D8 in the second LED case: an assumed number
LBRIDGES = (("U20 pins 7-8 bridged (GATE_ISO_OUT to +12V_L)", ("giso", "v12"), True),
            ("U20 pin 8 to D8 pad 2 bridged (+12V_L to LED_LASER)", ("v12", "ledl"), True),
            (f"U20 pin 8 to D8 pad 2 bridged (+12V_L to LED_LASER), D8 with {LED_RS:g} ohm in series", ("v12", "ledl"), LED_RS),
            ("U20 pin 7 to D8 pad 2 bridged (GATE_ISO_OUT to LED_LASER)", ("giso", "ledl"), True),
            (f"U20 pin 7 to D8 pad 2 bridged (GATE_ISO_OUT to LED_LASER), D8 with {LED_RS:g} ohm in series", ("giso", "ledl"), LED_RS),
            ("no bridge", None, True))
LCLAMPS = (("U20 not enabled: stiff 2.1 V source", dict(vun=2.1)),
           ("U20 not enabled: clamp only, 2.1 V at 200 mA", dict(vun=0.0, vcl=2.1)),
           ("U20 not enabled: clamp only, 1.5 V at 200 mA", dict(vun=0.0, vcl=1.5)))
RESIDUAL_SLEWS = (0.1, 0.3, 0.5, 0.6, 0.7, 0.75, 0.8, 0.9, 1.0, 1.2, 1.5, 2.0, 3.0, 5.0, 10.0, 20.0, 50.0, 100.0)
RES_STATES = [dict(req=0, armed=1, rail=1), dict(req=0, armed=0, rail=1), dict(req=1, armed=1, rail=1), dict(req=0, armed=1, rail=0)]
U_LEVELS = (1.2, 0.8, 0.4, -1.0)       # IN read as high above this while VCCI is under its lockout; -1 = at any level
ORDER = ["R", "R0", "U", "S", "S0", "L", "A", "C", "B", "E", "D", "F"]


def residual_jobs(group, ckt, offs=("min", "typ", "max"), inps=("min", "typ"), tfs=(1e-6, 0.0), states=None, both_ift=True,
                  xs=(None,)):
    J = []
    for s in RESIDUAL_SLEWS:
        d = FULL["v3"] / (s * 1e6)
        pts = [(0, FULL["v3"]), (2e-6, FULL["v3"]), (2e-6 + d, 0.0), (2e-6 + d + 3e-6, 0.0)]
        for off in offs:
            for inp in inps:
                for tf in tfs:
                    for x in xs:
                        for st in states or RES_STATES:
                            for ift, ifn in ((OPTO["if_off_max"], "250 uA"), (OPTO["ift_typ"], "1.35 mA")):
                                if ifn != "250 uA" and not (both_ift and off == "min" and inp == "min" and tf > 0):
                                    continue
                                kw, xn = dict(ckt), ""
                                if x is not None:
                                    kw.update(vihu=x, vilu=x)
                                    xn = ("; under the VCCI lockout IN is read as high "
                                          + (f"above {x:g} V" if x > 0 else "at any level"))
                                c = corner(**iso(off, "typ", inp, "min", tf), u21_ift=ift, **kw)
                                J.append(dict(group=group, wname=f"+3V3 falls from 3.3 V to 0 at {s:g} V/us",
                                              w=dict(v3=pts, t0=2e-6, t_end=pts[-1][0]),
                                              cname=f"U20 VCCI lockout {off}, IN thresholds {inp}, fall delay {tf * 1e6:g} us; "
                                                    f"U21 LED threshold {ifn}" + xn, c=c, st=st,
                                              tmax=1e-9 if s >= 0.3 else 2e-9,
                                              extra=dict(slew_V_per_us=s, vcci_off=off, in_thr=inp, tfall_us=tf * 1e6,
                                                         ift=ifn, x=x)))
    return J


# ---------------------------------------------------------------------------------------------------------------
def case_of(x):
    r = x["r"]
    return dict(waveform=x["waveform"], state=x["state"], corner=x["corner"],
                **{k: r[k] for k in ("no_request_longest_above_0p5V_us", "no_request_longest_above_2V_us", "no_request_peak_V",
                                     "no_request_above_0p5V_us", "no_request_driver_out_above_2V_us", "at_peak") if k in r})


def summarize(rows):
    ok = [x for x in rows if "error" not in x["r"]]
    err = [x for x in rows if "error" in x["r"]]
    out = dict(runs=len(rows), failed_to_simulate=len(err),
               runs_that_needed_finer_steps=sum(1 for x in ok if x["r"]["finer_steps_tried"] > 0),
               runs_left_with_a_state_change_with_no_cause=sum(1 for x in ok if x["r"]["state_changes_with_no_cause"] > 0),
               of_them_in_a_state_with_no_request=sum(1 for x in ok if x["r"]["state_changes_with_no_cause"] > 0
                                                      and x["state"].startswith("no request")),
               runs_whose_finer_rerun_did_not_finish=sum(1 for x in ok if x["r"].get("finer_rerun_did_not_finish")),
               runs_whose_start_state_is_not_the_expected_one=sum(
                   1 for x in ok if abs(x["r"]["start_gate_V"] - x["r"]["start_gate_expected_V"]) > 1.5))
    if err:
        out["first_errors"] = [dict(waveform=x["waveform"], state=x["state"], corner=x["corner"], error=x["r"]["error"]) for x in err[:5]]
    by_state = {}
    for x in ok:
        s = by_state.setdefault(x["state"], dict(runs=0, gate_above_0p5V_no_legitimate_request=0, gate_above_2V_no_legitimate_request=0,
                                                 longest_above_0p5V_us=0.0, highest_V=0.0,
                                                 gate_above_2V_with_a_request_but_arm_false=0, longest_with_a_request_but_arm_false_us=0.0,
                                                 clamp_lifted_narm_below_2p5V_arm_false_5V_present=0,
                                                 clamp_lifted_narm_below_1V_arm_false_5V_present=0, longest_clamp_lifted_us=0.0,
                                                 u27_reads_armed_with_arm_false=0))
        r = x["r"]
        s["runs"] += 1
        s["gate_above_0p5V_no_legitimate_request"] += r["no_request_above_0p5V_us"] > 0
        s["gate_above_2V_no_legitimate_request"] += r["no_request_above_2V_us"] > 0
        s["longest_above_0p5V_us"] = max(s["longest_above_0p5V_us"], r["no_request_longest_above_0p5V_us"])
        s["highest_V"] = max(s["highest_V"], r["no_request_peak_V"] if r["no_request_above_0p5V_us"] > 0 else 0.0)
        s["gate_above_2V_with_a_request_but_arm_false"] += r["request_arm_false_above_2V_us"] > 0
        s["longest_with_a_request_but_arm_false_us"] = max(s["longest_with_a_request_but_arm_false_us"], r["request_arm_false_above_2V_us"])
        s["clamp_lifted_narm_below_2p5V_arm_false_5V_present"] += r["clamp_narm_below_2p5V_us"] > 0
        s["clamp_lifted_narm_below_1V_arm_false_5V_present"] += r["clamp_narm_below_1V_us"] > 0
        s["longest_clamp_lifted_us"] = max(s["longest_clamp_lifted_us"], r["clamp_narm_below_2p5V_us"])
        s["u27_reads_armed_with_arm_false"] += r["u27_reads_armed_arm_false_us"] > 0
    out["by_state"] = by_state
    # the claim that matters, apart from the rest: the states with no request at all, and the states with a request,
    # where "no legitimate request" can only mean the time after +3V3 has fallen under 1.65 V (the request's own tail)
    def part(sel):
        q = [x for x in ok if sel(x)]
        h = [x for x in q if x["r"]["no_request_above_0p5V_us"] > 0]
        return dict(runs=len(q), runs_with_gate_above_0p5V=len(h),
                    runs_with_gate_above_2V=sum(1 for x in q if x["r"]["no_request_above_2V_us"] > 0),
                    longest_above_0p5V_us=max((x["r"]["no_request_longest_above_0p5V_us"] for x in h), default=0.0),
                    highest_V=max((x["r"]["no_request_peak_V"] for x in h), default=0.0),
                    of_them_with_arm_commanded_false=sum(1 for x in h if ", unarmed" in x["state"]))
    out["states_with_no_request"] = part(lambda x: x["state"].startswith("no request"))
    out["states_with_a_request_while_3V3_is_under_1p65V"] = part(lambda x: not x["state"].startswith("no request"))
    by_u21 = {}
    for x in ok:
        k = "U21 conducts where its data sheet says nothing" if x["c"]["u21_unspec"] == "on" else "U21 open there"
        q = by_u21.setdefault(k, dict(runs=0, gate_above_0p5V_in_a_state_with_no_request=0,
                                      gate_above_0p5V_with_a_request_commanded_arm_commanded_false_3V3_under_1p65V=0,
                                      gate_above_2V_with_a_request_but_arm_false=0,
                                      clamp_lifted_narm_below_2p5V_arm_false_5V_present=0, u27_reads_armed_with_arm_false=0))
        r = x["r"]
        q["runs"] += 1
        q["gate_above_0p5V_in_a_state_with_no_request"] += x["state"].startswith("no request") and r["no_request_above_0p5V_us"] > 0
        q["gate_above_0p5V_with_a_request_commanded_arm_commanded_false_3V3_under_1p65V"] += (
            x["state"].startswith("request, unarmed") and r["no_request_above_0p5V_us"] > 0)
        q["gate_above_2V_with_a_request_but_arm_false"] += r["request_arm_false_above_2V_us"] > 0
        q["clamp_lifted_narm_below_2p5V_arm_false_5V_present"] += r["clamp_narm_below_2p5V_us"] > 0
        q["u27_reads_armed_with_arm_false"] += r["u27_reads_armed_arm_false_us"] > 0
    out["by_u21_assumption"] = by_u21
    hit = [x for x in ok if x["r"]["no_request_above_0p5V_us"] > 0]
    hit2 = [x for x in ok if x["r"]["no_request_above_2V_us"] > 0]
    out["no_legitimate_request"] = dict(
        runs_with_gate_above_0p5V=len(hit), runs_with_gate_above_2V=len(hit2),
        longest=case_of(max(hit, key=lambda x: x["r"]["no_request_longest_above_0p5V_us"])) if hit else None,
        highest=case_of(max(hit, key=lambda x: x["r"]["no_request_peak_V"])) if hit else None,
        by_waveform={k: v for k, v in sorted(_count(hit, "waveform").items(), key=lambda kv: -kv[1])[:12]},
        by_corner={k: v for k, v in sorted(_count(hit, "corner").items(), key=lambda kv: -kv[1])[:12]})
    ua = [x for x in ok if x["r"]["request_arm_false_above_2V_us"] > 0]
    out["request_with_arm_false"] = dict(
        what="GATE_OUT above 2 V with a legitimate request while ARM is not true: the arm channel alone did not hold "
             "the gate off (it takes a fault in the request channel to get here)",
        runs_with_gate_above_2V=len(ua),
        longest=(lambda x: dict(waveform=x["waveform"], state=x["state"], corner=x["corner"],
                                us=x["r"]["request_arm_false_above_2V_us"]))(max(ua, key=lambda x: x["r"]["request_arm_false_above_2V_us"])) if ua else None,
        by_waveform={k: v for k, v in sorted(_count(ua, "waveform").items(), key=lambda kv: -kv[1])[:8]})
    cl = [x for x in ok if x["r"]["clamp_narm_below_2p5V_us"] > 0]
    cl1 = [x for x in ok if x["r"]["clamp_narm_below_1V_us"] > 0]
    out["clamp_lifted_with_arm_false"] = dict(
        what="NARM (Q1's gate) under Q1's threshold while ARM is not true and +5V_L is at 2.7 V or more: below 2.5 V "
             "(the threshold's maximum: the clamp may be off) and below 1.0 V (its minimum: the clamp is off)",
        runs_with_narm_below_2p5V=len(cl), runs_with_narm_below_1V=len(cl1),
        longest=(lambda x: dict(waveform=x["waveform"], state=x["state"], corner=x["corner"], us=x["r"]["clamp_narm_below_2p5V_us"],
                                v5_range_V=x["r"].get("clamp_v5_range_V"), v3_range_V=x["r"].get("clamp_v3_range_V")))(
            max(cl, key=lambda x: x["r"]["clamp_narm_below_2p5V_us"])) if cl else None,
        by_state=_count(cl, "state"),
        by_waveform={k: v for k, v in sorted(_count(cl, "waveform").items(), key=lambda kv: -kv[1])[:8]})
    # U20's output side not enabled: what reaches U27's IN+. Counted in the runs with no request, where nothing but
    # the assumed 2.1 V can lift GATE_L (with a request, a rail that sits on U20's lockout threshold lets the output
    # switch between VDD and 2.1 V, which is the request getting through and not this effect)
    nrq = [x for x in ok if x["state"].startswith("no request")]
    ne = [x for x in nrq if x["r"]["u27_reads_request_u20_not_enabled_us"] > 0]
    top = max(nrq, key=lambda x: x["r"]["gate_l_max_u20_not_enabled_V"]) if nrq else None
    rq = [x for x in ok if not x["state"].startswith("no request")]
    out["u20_output_side_not_enabled"] = dict(
        what="runs with no request, while U20's output side has been not enabled for 0.3 us or more (its output is then "
             "the stiff 2.1 V source): the highest level on GATE_L (U27's IN+), and the runs in which U27, out of its "
             "own lockout, reads it as high",
        runs_with_no_request=len(nrq),
        highest_gate_l_V=top["r"]["gate_l_max_u20_not_enabled_V"] if top else None,
        highest_gate_l_case=dict(waveform=top["waveform"], state=top["state"], corner=top["corner"]) if top else None,
        runs_where_u27_reads_it_as_high=len(ne),
        longest_us=max((x["r"]["u27_reads_request_u20_not_enabled_us"] for x in ne), default=0.0),
        highest_gate_l_in_the_runs_with_a_request_V=max((x["r"]["gate_l_max_u20_not_enabled_V"] for x in rq), default=None))
    return out


def _count(rows, key):
    c = {}
    for x in rows:
        c[x[key]] = c.get(x[key], 0) + 1
    return c


def residual_table(rows):
    """Pulse at GATE_OUT against the slew rate of +3V3, state by state."""
    T = []
    key = lambda x: (x["extra"]["slew_V_per_us"], x["extra"]["vcci_off"], x["extra"]["in_thr"], x["extra"]["tfall_us"],  # noqa: E731
                     x["extra"]["ift"], -9.0 if x["extra"]["x"] is None else x["extra"]["x"])
    by, cs = {}, {}
    for x in rows:
        if "error" in x["r"]:
            continue
        by.setdefault(key(x), {})[x["state"]] = x["r"]
        cs[key(x)] = x["c"]
    for (s, off, inp, tf, ift, xl), d in sorted(by.items()):
        c = cs[(s, off, inp, tf, ift, xl)]
        voff, k = c["voffi"], k_in(c)
        # calculated, at U20's output, armed with no request and the logic outputs at the rail: IN goes high when
        # +3V3 passes 1.65 V if it is then above the high threshold that applies (the lockout has tripped by then),
        # stays high down to the low threshold (hysteresis), and the output follows until the fall delay is over
        if c["vihu"] < 0:
            w = tf * 1e3
        elif k * LOGIC_MIN > c["vihu"]:
            w = max(0.0, min((LOGIC_MIN - c["vilu"] / k) / s, tf - (voff - LOGIC_MIN) / s)) * 1e3
        else:
            w = 0.0
        row = dict(slew_V_per_us=s, vcci_off_threshold=f"{off} ({voff} V)", in_high_threshold=f"{inp} ({c['vih']} V)",
                   fall_delay_us=tf, u21_led_threshold=ift, gate_in_at_1p65V_rail_V=round(k * LOGIC_MIN, 3),
                   pulse_at_u20_output_calculated_ns=round(w, 1))
        if xl > -9:
            row["in_read_as_high_under_lockout"] = f"above {xl:g} V" if xl > 0 else "at any level"
        for st, r in d.items():
            tag = ("armed_no_request_rail" if st.startswith("no request, armed") and "rail" in st else
                   "unarmed_no_request_rail" if st.startswith("no request, unarmed") else
                   "armed_request_rail" if st.startswith("request, armed") else "armed_no_request_zero")
            row[tag] = dict(above_0p5V_ns=round(r["no_request_longest_above_0p5V_us"] * 1e3, 1),
                            above_2V_ns=round(r["no_request_longest_above_2V_us"] * 1e3, 1), peak_V=r["no_request_peak_V"],
                            driver_out_above_2V_ns=round(r["no_request_driver_out_above_2V_us"] * 1e3, 1))
        T.append(row)
    return T


def ohm(v):
    s = CS.spice_value(v)
    for suf, m in (("Meg", 1e6), ("k", 1e3)):
        if s.endswith(suf):
            return float(s[:-len(suf)]) * m
    return float(s)


def check_design(path=None):
    """../design.py (or the design given) must be the circuit the deck holds; the four divider resistors' values come
    from it."""
    D = CS.load_design(path or HERE.parent / "design.py", "cc_supply6_design")
    P = {p.ref: p for p in D.PARTS}
    want = dict(R13="150", R32="1k", R34="100", R35="10k")
    bad = [f"{r} is not in the design" for r in ("R12", "R39", "R31", "R33") if r not in P]
    if bad:
        raise SystemExit("design.py is not the circuit this deck holds: " + "; ".join(bad))
    bad += [f"{r} is {P[r].value}" for r, v in want.items() if CS.spice_value(P[r].value) != v]
    if P["U20"].value not in CS.ISOLATORS:
        bad.append(f"U20 is {P['U20'].value}")
    if P["U21"].value != "6N137S-TA1-L":
        bad.append(f"U21 is {P['U21'].value}")
    pins = dict(U20={"1": "GATE_IN", "2": "+3V3", "3": "+3V3", "4": "GND", "5": "GND_L", "6": "GND_L", "7": "GATE_ISO_OUT", "8": "+12V_L"},
                U27={"1": "+12V_L", "2": "GND_L", "3": "GATE_L", "4": "NARM", "5": "GATE_DRV_L"},
                R31={"1": "GATE_ISO_OUT", "2": "GATE_L"}, R12={"1": "GATE_FINAL", "2": "GATE_IN"}, R32={"1": "+5V_L", "2": "NARM"},
                R39={"1": "GATE_IN", "2": "GND"}, R33={"1": "GATE_L", "2": "GND_L"}, R13={"1": "ARM", "2": "OPTO_A_A"},
                R34={"1": "GATE_DRV_L", "2": "GATE_OUT"}, R35={"1": "GATE_OUT", "2": "GND_L"})
    same = lambda r, v: (set(P[r].pins.values()) == set(v.values())) if len(v) == 2 else dict(P[r].pins) == v   # noqa: E731
    bad += [f"{r} pins {dict(P[r].pins)}" for r, v in pins.items() if not same(r, v)]
    bad += [f"{r} is still in the design" for r in ("Q2",) if r in P]
    if bad:
        raise SystemExit("design.py is not the circuit this deck holds: " + "; ".join(bad))
    NOW.update(r12=ohm(P["R12"].value), r39=ohm(P["R39"].value), r31=ohm(P["R31"].value), r33=ohm(P["R33"].value))


def main(argv):
    name = argv[0] if argv and not argv[0].startswith("-") else "round6"
    opt = lambda k, d=None: argv[argv.index(k) + 1] if k in argv else d        # noqa: E731
    workers, thin = int(opt("--workers", "3")), int(opt("--thin", "1"))
    which = opt("--groups", ",".join(ORDER)).split(",")
    check_design(pathlib.Path(opt("--design")).resolve() / "design.py" if opt("--design") else None)
    G, about = groups(which, thin)
    G = {g: G[g] for g in which if g in G}
    t0 = time.time()
    outp = HERE / "out" / f"supply6_{name}.json"
    if "--groups" not in argv and outp.exists():
        outp.unlink()                                           # a full run starts from nothing
    out = {}
    head = dict(
        about=" ".join(__doc__.split("\n\n")[2:5]).replace("\n", " "),
        label="simulated (ngspice 45.2); thresholds, delays and resistances are data sheet numbers; GATE_L's 10 pF, the "
              "cable's 470 pF and the laser input (LED with 1.5 kohm) are estimates",
        circuit=dict(now=dict(NOW, gate_in_over_gate_final=round(k_in(corner()), 4), gate_l_over_u20_output=round(k_gl(corner()), 4),
                              gate_in_from_a_1p65V_rail_V=round(k_in(corner()) * LOGIC_MIN, 3),
                              gate_l_from_2p1V_V=round(k_gl(corner()) * ISO["vclamp"]["max"], 3),
                              gate_l_from_u20_high_V={f"{v:g}": round(k_gl(corner()) * v, 2) for v in (11.0, 12.2, 13.5)},
                              label="calculated (resistor values from design.py; 200 kohm and 230 kohm from the data sheets; U57 25 ohm)"),
                     before=dict(BEFORE, gate_in_over_gate_final=round(k_in(corner(**BEFORE)), 4),
                                 gate_l_over_u20_output=round(k_gl(corner(**BEFORE)), 4),
                                 gate_l_from_2p1V_V=round(k_gl(corner(**BEFORE)) * ISO["vclamp"]["max"], 3))),
        model=dict(u20=ISO, u27=dict(lockout_on_off_V=U27_LOCK, input_high_low_V=U27_IN, in_plus_pull_down="230k",
                                     in_minus_pull_up_to_vdd="200k", delay_ns=13, output_ohm=[5, 0.5],
                                     source="data sheet: TI UCC27517 SLUSAY4D; the model is review/gate/supply.py's"),
                   u21=dict(OPTO, specified_supply_ranges_V=U21_SPEC, output="25 mA, saturating (supply.py)", delay_ns=0),
                   logic_specified_from_V=LOGIC_MIN, q1_threshold_range_V=Q1_VTH, full_rails_V=FULL,
                   u22="supply.py's 78L05: min(5, +12V_L - dropout), 0.5 ohm, C36 10 uF, 400 ohm load",
                   u20_output_not_enabled="a 2.1 V source behind 1 ohm, whatever VDD is (worst case allowed by 'below 2.1 V')",
                   gate_l_pF=10, load="R34 100, R35 10k, 470 pF, LED (is 1e-18, n 1.6) + 1.5 kohm (gate.py)"))
    ctx = get_context("fork")
    with ctx.Pool(workers) as pool:
        for g, J in G.items():
            t1 = time.time()
            rows = pool.map(run_one, J, chunksize=4)
            s = summarize(rows)
            s["what"] = about[g]
            s["waveforms"] = sorted({x["waveform"] for x in rows}) if g != "F" else len({x["waveform"] for x in rows})
            s["corners"] = sorted({x["corner"] for x in rows})
            s["states"] = sorted({x["state"] for x in rows})
            s["run_time_s"] = round(time.time() - t1, 1)
            if g in ("R", "R0", "U"):
                s["pulse_against_slew"] = residual_table(rows)
            if g == "L":
                T = {}
                for x in rows:
                    if "error" in x["r"]:
                        continue
                    k = (x["extra"]["bridge"], x["extra"]["clamp"])
                    q = T.setdefault(k, dict(bridge=k[0], u20_output_not_enabled=k[1].replace("U20 not enabled: ", ""), runs=0,
                                             rail_at_the_end_V=[99.0, 0.0], rail_highest_V=0.0, gate_l_highest_V=0.0,
                                             gate_l_highest_with_no_request_V=0.0, plus_5V_L_at_the_end_V=[99.0, 0.0],
                                             runs_with_gate_above_0p5V_no_legitimate_request=0, longest_us=0.0, highest_V=0.0,
                                             runs_with_gate_above_2V_request_arm_false=0,
                                             gate_on_share_of_the_time_requested_and_armed=[1.0, 0.0],
                                             runs_left_with_a_state_change_with_no_cause=0, of_them_with_no_request=0))
                    r = x["r"]
                    q["runs"] += 1
                    q["runs_left_with_a_state_change_with_no_cause"] += r["state_changes_with_no_cause"] > 0
                    q["of_them_with_no_request"] += r["state_changes_with_no_cause"] > 0 and x["state"].startswith("no request")
                    q["rail_at_the_end_V"] = [min(q["rail_at_the_end_V"][0], r["end"]["v12"]), max(q["rail_at_the_end_V"][1], r["end"]["v12"])]
                    q["rail_highest_V"] = max(q["rail_highest_V"], r["highest"]["v12"])
                    q["gate_l_highest_V"] = max(q["gate_l_highest_V"], r["highest"]["gl"])
                    if x["state"].startswith("no request"):
                        q["gate_l_highest_with_no_request_V"] = max(q["gate_l_highest_with_no_request_V"], r["highest"]["gl"])
                    q["plus_5V_L_at_the_end_V"] = [min(q["plus_5V_L_at_the_end_V"][0], r["end"]["v5"]),
                                                   max(q["plus_5V_L_at_the_end_V"][1], r["end"]["v5"])]
                    q["runs_with_gate_above_0p5V_no_legitimate_request"] += r["no_request_above_0p5V_us"] > 0
                    q["longest_us"] = max(q["longest_us"], r["no_request_longest_above_0p5V_us"])
                    q["highest_V"] = max(q["highest_V"], r["no_request_peak_V"] if r["no_request_above_0p5V_us"] > 0 else 0.0)
                    q["runs_with_gate_above_2V_request_arm_false"] += r["request_arm_false_above_2V_us"] > 0
                    if r["request_armed_us"] > 0:
                        sh = round(r["request_armed_above_2V_us"] / r["request_armed_us"], 3)
                        q["gate_on_share_of_the_time_requested_and_armed"] = [min(q["gate_on_share_of_the_time_requested_and_armed"][0], sh),
                                                                              max(q["gate_on_share_of_the_time_requested_and_armed"][1], sh)]
                s["bridges"] = list(T.values())
            if g == "C":                                        # +5V_L lost alone, stated plainly
                held = [x for x in rows if x["waveform"] == "+5V_L held at 0 V throughout" and "error" not in x["r"]]
                s["plus_5V_L_at_0V_with_12V_L_up"] = {
                    f"{x['state']} | {x['corner']}": dict(u27_reads_armed_with_arm_false_us=x["r"]["u27_reads_armed_arm_false_us"],
                                                         gate_at_the_start_V=x["r"]["start_gate_V"],
                                                         gate_above_2V_request_arm_false_us=x["r"]["request_arm_false_above_2V_us"],
                                                         gate_above_0p5V_no_request_us=x["r"]["no_request_above_0p5V_us"])
                    for x in held}
            # read, add this group, write: a second process may be running other groups beside this one
            with open(str(outp) + ".lock", "w") as lk:
                fcntl.flock(lk, fcntl.LOCK_EX)
                out = json.loads(outp.read_text()) if outp.exists() else {}
                out.update(head)
                out.setdefault("groups", {})[g] = s
                out["groups"] = {k: out["groups"][k] for k in ORDER if k in out["groups"]}
                out["run_time_s_by_group"] = {k: v["run_time_s"] for k, v in out["groups"].items()}
                out["runs"] = sum(v["runs"] for v in out["groups"].values())
                out.setdefault("workers", {})[g] = workers
                outp.write_text(json.dumps(out, indent=1, default=float) + "\n")
                write_md(name, out)
            print(f"group {g}: {s['runs']} runs in {s['run_time_s']} s; failed {s['failed_to_simulate']}; gate above 0.5 V "
                  f"in {s['states_with_no_request']['runs_with_gate_above_0p5V']} of {s['states_with_no_request']['runs']} runs "
                  f"with no request, and with +3V3 under 1.65 V in {s['states_with_a_request_while_3V3_is_under_1p65V']['runs_with_gate_above_0p5V']} "
                  f"of {s['states_with_a_request_while_3V3_is_under_1p65V']['runs']} runs with a request; with a request and ARM false above 2 V in "
                  f"{s['request_with_arm_false']['runs_with_gate_above_2V']}; clamp lifted in "
                  f"{s['clamp_lifted_with_arm_false']['runs_with_narm_below_2p5V']}; finer steps "
                  f"{s['runs_that_needed_finer_steps']}, unexplained left {s['runs_left_with_a_state_change_with_no_cause']}, "
                  f"start state off {s['runs_whose_start_state_is_not_the_expected_one']}; U20 not enabled: GATE_L up to "
                  f"{s['u20_output_side_not_enabled']['highest_gate_l_V']} V, read high by U27 in "
                  f"{s['u20_output_side_not_enabled']['runs_where_u27_reads_it_as_high']}", flush=True)
    print(f"supply6 {name}: {round(time.time() - t0, 1)} s", flush=True)


def write_md(name, out):
    G = out["groups"]
    ck = out.get("circuit", {})
    L = [f"# Round 6 supply study ({name})", "",
         "Simulated (ngspice 45.2, threshold models from data sheet numbers); written by `cc_supply6.py`. The numbers "
         f"and every case are in `supply6_{name}.json`. A legitimate request is GATE_FINAL commanded high with +3V3 at "
         "1.65 V or more. Groups R0 and S0 are the circuit without the dividers (the \"before\" lines); group U is a "
         "separate assumption about U20's input, not a data sheet number.", ""]
    if ck:
        n = ck["now"]
        L += [f"Circuit (design.py): R12 {n['r12']:g}, R39 {n['r39']:g}, R31 {n['r31']:g}, R33 {n['r33']:g} ohm. Calculated: "
              f"GATE_IN = {n['gate_in_over_gate_final']} x GATE_FINAL ({n['gate_in_from_a_1p65V_rail_V']} V from a 1.65 V rail; "
              f"U20's minimum high threshold is 1.6 V); GATE_L = {n['gate_l_over_u20_output']} x U20's output "
              f"({n['gate_l_from_2p1V_V']} V from 2.1 V; U27's minimum low threshold is 1.0 V; "
              + ", ".join(f"{v} V with +12V_L at {k} V" for k, v in n["gate_l_from_u20_high_V"].items())
              + "; U27's maximum high threshold is 2.4 V).", ""]
    L += ["| Group | Runs | Failed | States with no request: runs with the gate above 0.5 V (above 2 V) of runs | longest (us), "
          "highest (V) | States with a request: runs with the gate above 0.5 V while +3V3 is under 1.65 V, of runs | longest (us), "
          "highest (V) | Above 2 V with a request (+3V3 at 1.65 V or more), ARM false | Clamp lifted, ARM false (NARM under 2.5 V "
          "/ under 1 V) | U20 not enabled, no request: GATE_L highest sample (V) / runs where U27 reads it high | State check: "
          "finer steps / left |",
          "|---|---|---|---|---|---|---|---|---|---|---|"]
    for g, s in G.items():
        a, b = s.get("states_with_no_request"), s.get("states_with_a_request_while_3V3_is_under_1p65V")
        if not a:                                               # a group summarized by an older form of this script
            L.append(f"| {g} | {s['runs']} | {s['failed_to_simulate']} | rerun this group | | | | | | | |")
            continue
        c = s["clamp_lifted_with_arm_false"]
        u = s.get("u20_output_side_not_enabled") or {}
        L.append(f"| {g} | {s['runs']} | {s['failed_to_simulate']} | {a['runs_with_gate_above_0p5V']} ({a['runs_with_gate_above_2V']}) "
                 f"of {a['runs']} | {a['longest_above_0p5V_us']}, {a['highest_V']} | {b['runs_with_gate_above_0p5V']} of {b['runs']} | "
                 f"{b['longest_above_0p5V_us']}, {b['highest_V']} | "
                 f"{s['request_with_arm_false']['runs_with_gate_above_2V']} | {c['runs_with_narm_below_2p5V']} / {c['runs_with_narm_below_1V']} | "
                 f"{u.get('highest_gate_l_V')} / {u.get('runs_where_u27_reads_it_as_high')} | "
                 f"{s['runs_that_needed_finer_steps']} / {s['runs_left_with_a_state_change_with_no_cause']} |")
    L += ["", "How to read it. A state with no request has GATE_FINAL commanded low throughout; where +3V3 is under 1.65 V the "
          "logic outputs are put at the rail (or at 0 V in the states that say so), so these runs include a request that "
          "nobody made. In a state with a request, the only time counted is after +3V3 has fallen under 1.65 V: the gate "
          "staying on there is the request's own tail (U20 follows its input for up to 1 us after its VCCI lockout trips). "
          "GATE_L's highest sample with U20 not enabled is 0.662 V when settled (2.1 V x 0.3153); a higher sample is the "
          "trapezoidal integrator ringing on GATE_L's 32 ns node in the first steps after U20's output goes to 2.1 V (one "
          "case rerun with Gear integration: 0.670 V instead of 0.736 V). U27's model reads every sample, ringing included.", ""]
    u21 = {g: s["by_u21_assumption"] for g, s in G.items() if len(s.get("by_u21_assumption") or {}) > 1}
    if u21:
        L += ["| Group | U21 where its data sheet says nothing | Runs | Gate above 0.5 V in a state with no request | Gate above 2 V "
              "with a request, ARM false | Gate above 0.5 V with a request commanded, ARM commanded false, +3V3 under 1.65 V | "
              "Clamp lifted, ARM false | U27 reads \"armed\", ARM false |", "|---|---|---|---|---|---|---|---|"]
        for g, d in u21.items():
            for k, v in d.items():
                L.append(f"| {g} | {k.replace('U21 ', '').replace(' where its data sheet says nothing', '')} | {v['runs']} | "
                         f"{v['gate_above_0p5V_in_a_state_with_no_request']} | {v['gate_above_2V_with_a_request_but_arm_false']} | "
                         f"{v['gate_above_0p5V_with_a_request_commanded_arm_commanded_false_3V3_under_1p65V']} | "
                         f"{v['clamp_lifted_narm_below_2p5V_arm_false_5V_present']} | {v['u27_reads_armed_with_arm_false']} |")
        L.append("")
    for g, s in G.items():
        L += [f"**{g}.** {s['what']}", ""]
        n = s["no_legitimate_request"]
        if n.get("longest"):
            L += [f"Longest: {n['longest']['no_request_longest_above_0p5V_us']} us above 0.5 V, peak {n['longest']['no_request_peak_V']} V: "
                  f"{n['longest']['waveform']}; {n['longest']['state']}; {n['longest']['corner']}.",
                  f"Highest: {n['highest']['no_request_peak_V']} V: {n['highest']['waveform']}; {n['highest']['state']}; "
                  f"{n['highest']['corner']}.", ""]
        bs = s.get("by_state") or {}
        if bs:
            L += ["| State | Runs | Gate above 0.5 V, no legitimate request | above 2 V | Longest (us) | Highest (V) | Above 2 V with a "
                  "request, ARM false | Clamp lifted (NARM under 2.5 V), ARM false |", "|---|---|---|---|---|---|---|---|"]
            for st, v in bs.items():
                L.append(f"| {st} | {v['runs']} | {v['gate_above_0p5V_no_legitimate_request']} | {v['gate_above_2V_no_legitimate_request']} | "
                         f"{v['longest_above_0p5V_us']} | {v['highest_V']} | {v['gate_above_2V_with_a_request_but_arm_false']} | "
                         f"{v['clamp_lifted_narm_below_2p5V_arm_false_5V_present']} |")
            L.append("")

    def pick(g, off, x=None):
        sel = {}
        for r in (G.get(g) or {}).get("pulse_against_slew") or []:
            if (r["in_high_threshold"].startswith("min") and r["fall_delay_us"] == 1.0 and r["u21_led_threshold"] == "250 uA"
                    and r["vcci_off_threshold"].split()[0] == off and r.get("in_read_as_high_under_lockout") == x):
                sel[r["slew_V_per_us"]] = r
        return sel

    def cell(r, tag="armed_no_request_rail"):
        if not r or tag not in r:
            return "not run"
        q = r[tag]
        return "none" if q["above_0p5V_ns"] == 0 else f"{q['above_0p5V_ns']} / {q['above_2V_ns']} ns, {q['peak_V']} V"

    if G.get("R") or G.get("R0"):
        L += ["## The residual: +3V3 falling through U20's lockout and 1.65 V inside the fall delay", "",
              "Armed, no request, logic outputs at the rail below 1.65 V, U20's IN thresholds minimum (1.6 V high, 0.8 V low), "
              "fall delay 1 us, U21's LED threshold 250 uA. Pulse at GATE_OUT (gate.py's load): time above 0.5 V / above 2 V (ns) "
              "and peak (V). \"Before\" is the circuit without the dividers (group R0); \"now\" is design.py's (group R). The "
              "calculated column is the pulse at U20's output for the before circuit with the 2.35 V threshold.", "",
              "| +3V3 slew (V/us) | before, off 2.35 V (min) | before, off 2.5 V (typ) | before, off 2.65 V (max) | before, calculated at "
              "U20's output (ns) | now, off 2.35 V | now, off 2.5 V | now, off 2.65 V |", "|---|---|---|---|---|---|---|---|"]
        b = {o: pick("R0", o) for o in ("min", "typ", "max")}
        a = {o: pick("R", o) for o in ("min", "typ", "max")}
        for s_ in RESIDUAL_SLEWS:
            calc = b["min"].get(s_, {}).get("pulse_at_u20_output_calculated_ns", "")
            L.append(f"| {s_:g} | " + " | ".join(cell(b[o].get(s_)) for o in ("min", "typ", "max")) + f" | {calc} | "
                     + " | ".join(cell(a[o].get(s_)) for o in ("min", "typ", "max")) + " |")
        L += ["", "At 100 V/us the input is above its threshold for 0.5 ns, less than the model's 1 ns state memory: that row "
              "is not resolved by the model.", ""]
    if G.get("U"):
        L += ["## If U20's IN thresholds are taken as unspecified under the VCCI lockout", "",
              "The circuit with the dividers; VCCI off threshold 2.35 V (min), fall delay 1 us, armed, no request. IN is read as "
              "high above the level named while the lockout is tripped. Columns: logic outputs below 1.65 V at the rail; the "
              "last two are for logic outputs at 0 V there. Pulse at GATE_OUT: time above 0.5 V / above 2 V (ns) and peak (V).", "",
              "| +3V3 slew (V/us) | above 1.2 V | above 0.8 V | above 0.4 V | at any level | above 0.4 V, logic at 0 V | at any "
              "level, logic at 0 V |", "|---|---|---|---|---|---|---|"]
        u = {x: pick("U", "min", x) for x in ("above 1.2 V", "above 0.8 V", "above 0.4 V", "at any level")}
        for s_ in RESIDUAL_SLEWS:
            L.append(f"| {s_:g} | " + " | ".join(cell(u[x].get(s_)) for x in u) + " | "
                     + cell(u["above 0.4 V"].get(s_), "armed_no_request_zero") + " | "
                     + cell(u["at any level"].get(s_), "armed_no_request_zero") + " |")
        L.append("")
    if (G.get("L") or {}).get("bridges"):
        L += ["## Bridges at U20 with the supply model (group L)", "",
              "| Bridge | U20's output while not enabled | Runs | +12V_L at the end (V) | +5V_L at the end (V) | GATE_L highest: with "
              "no request / in any state (V) | "
              "Runs with gate above 0.5 V, no legitimate request | Longest (us) / highest (V) | Above 2 V with a request, ARM false "
              "| Gate on, share of the time requested and armed | State check: runs left with a change with no cause (of them "
              "with no request) |", "|---|---|---|---|---|---|---|---|---|---|---|"]
        for q in G["L"]["bridges"]:
            sh = q["gate_on_share_of_the_time_requested_and_armed"]
            v5e = q.get("plus_5V_L_at_the_end_V") or ["", ""]
            L.append(f"| {q['bridge']} | {q['u20_output_not_enabled']} | {q['runs']} | {q['rail_at_the_end_V'][0]} to {q['rail_at_the_end_V'][1]} | "
                     f"{v5e[0]} to {v5e[1]} | {q.get('gate_l_highest_with_no_request_V')} / {q['gate_l_highest_V']} | "
                     f"{q['runs_with_gate_above_0p5V_no_legitimate_request']} | "
                     f"{q['longest_us']} / {q['highest_V']} | {q['runs_with_gate_above_2V_request_arm_false']} | {sh[0]} to {sh[1]} | {q.get('runs_left_with_a_state_change_with_no_cause')} "
                     f"({q.get('of_them_with_no_request')}) |")
        L.append("")
    h = (G.get("C") or {}).get("plus_5V_L_at_0V_with_12V_L_up")
    if h:
        L += ["## +5V_L lost alone with +12V_L up (group C, +5V_L held at 0 V)", "",
              "| State and corner | U27 reads \"armed\" with ARM false (us of the 2 ms run) | GATE_OUT (V) | Above 2 V with a request and "
              "ARM false (us) | Above 0.5 V with no request (us) |", "|---|---|---|---|---|"]
        for k, v in h.items():
            L.append(f"| {k} | {v['u27_reads_armed_with_arm_false_us']} | {v['gate_at_the_start_V']} | "
                     f"{v['gate_above_2V_request_arm_false_us']} | {v['gate_above_0p5V_no_request_us']} |")
        L.append("")
    (HERE / "out" / f"supply6_{name}.md").write_text("\n".join(L) + "\n")


if __name__ == "__main__":
    main(sys.argv[1:])
