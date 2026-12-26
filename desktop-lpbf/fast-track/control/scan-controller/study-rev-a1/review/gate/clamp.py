"""Round 3's 0-10 V clamp delay (R72 100k, C76 100 nF, D12 B5819W on Q1's gate) and what it does to channel B.

A standalone ngspice deck of the laser side as circuit_a1.py has it: U20 and U21 (6N137 open-collector outputs, here
with a current limit, which faults_models.py's 20 ohm switch does not have), R31, R32, R33 (1 k), Q2, U27, R34, R35,
the laser's gate input, and the analog chain DAC -> R26/C43 -> Q1 clamp -> OPA197 (gain 4) -> R29 -> AOUT.

Cases: one gate pulse after a pause (C76 charged), short pulses after a pause, and power-up (loss of the supply with
the gate on is in stop.py). Every number printed is simulated with the stated model values; none is measured.

  python3 clamp.py            # all cases -> out/clamp.json and a table on stdout
"""
import json, pathlib, sys
import numpy as np
import spice
from spice import cross

HERE = pathlib.Path(__file__).resolve().parent
US, MS = 1e-6, 1e-3
U27 = [("hpm", "arml", 2.2, 1.2), ("hnm", "ngate", 2.2, 1.2), ("uvm", "v12", 4.2, 3.9)]    # state, input, thresholds
CHECK = dict(runs=0, runs_with_a_state_change_with_no_cause=0, runs_with_a_change_ahead_of_its_cause=0, longest_lead_ns=0.0)


def run(deck_text, tran, save, **kw):
    """spice.run, with U27's three comparators checked: each change of state needs a cause at its input (numerics.py).
    A change that comes up to 1 us ahead of its cause is counted apart, with the longest lead: it moves an edge by
    that much and loses no state."""
    d = spice.run(deck_text, tran, dict(save, **{e[0]: f"v({e[0]})" for e in U27}), **kw)
    none, early, lead = spice.state_changes(d, U27)
    CHECK["runs"] += 1
    CHECK["runs_with_a_state_change_with_no_cause"] += bool(none)
    CHECK["runs_with_a_change_ahead_of_its_cause"] += bool(early)
    CHECK["longest_lead_ns"] = max(CHECK["longest_lead_ns"], round(lead * 1e9, 1))
    return d


def pwl(name, node, edges, t_end, v=1.0, tr=20e-9):
    pts = [(0.0, 0.0)]
    for a, b in edges:
        pts += [(a, 0.0), (a + tr, v), (b, v), (b + tr, 0.0)]
    pts.append((t_end, 0.0))
    return f"{name} {node} 0 PWL(" + " ".join(f"{t:.9e} {x:g}" for t, x in pts) + ")"


def deck(edges, t_end, ilim=25e-3, vth1=1.8, vth2=1.8, is12=1e-6, r72="100k", c76="100n", r33="1k", supply="dc",
         dac=2.5, dump="d12", c76_to="0", rails_off_at=None):
    """edges: (on, off) times of both channels' opto LEDs. supply: 'dc', or 'up' (ramp at t=0 over 2 ms)."""
    kp = 1.0 / (2.6 * (5.0 - 1.8))
    v12 = "V12 n12s 0 12.4" if supply == "dc" else "V12 n12s 0 PWL(0 0 2m 12.4)"
    if rails_off_at is not None:      # the board's 24 V is cut: the B0512S stops (its output then falls through the loads)
        v12 = f"V12 n12s 0 PWL(0 12.4 {rails_off_at} 12.4 {rails_off_at + 2e-4} 0)"
    if dump == "d12":                 # as circuit_a1.py: D12 from CLAMP_G (anode) to NARM (cathode)
        dump_lines = ["D12 clampg narm dsch", f".model dsch d is={is12} n=1.05 rs=0.1 cjo=110p vj=0.4 m=0.5"]
    else:                             # candidate: a 2N7002 in D12's place, gate on ARM_L, drain on CLAMP_G, source on GND_L
        dump_lines = [f"MQ3 clampg arml 0 0 mq3", f".model mq3 nmos level=1 vto={vth2} kp={kp:.4f}", "CQ3gs arml 0 30p", "CQ3gd arml clampg 5p"]
    L = [f"* round 3 laser side: clamp delay (review/gate/clamp.py)",
         v12, "R12 n12s v12 20", "C34 v12 0 12u",                     # B0512S (unregulated; about 20 ohm, estimate)
         "B5 n5s 0 V = min(5, max(0, V(v12) - 1.7))", "R5 n5s v5 0.5", "C36 v5 0 10u", "Rload5 v5 0 400",
         pwl("Vlg", "lg", edges, t_end), "Rlg lg lgd 1k", "Clg lgd 0 50p",        # 6N137 delay ~50 ns
         # U21 (channel B) and U20 (channel A) outputs: on = sinks up to ilim, 20 ohm in saturation; needs VCC > 4 V
         "Vsu21 narm nu21 0", f"Bu21 nu21 0 I = (V(v5) > 4 ? 1 : 0) * V(lgd) * {ilim} * tanh(max(V(narm), 0) / ({ilim} * 20))",
         "Cu21 narm 0 15p", "R32 v5 narm 1k",
         f"Bu20 ngate 0 I = (V(v5) > 4 ? 1 : 0) * V(lgd) * {ilim} * tanh(max(V(ngate), 0) / ({ilim} * 20))",
         "Cu20 ngate 0 15p", "R31 v5 ngate 1k",
         # clamp network
         f"R72 narm clampg {r72}", f"C76 clampg {c76_to} {c76}", *dump_lines,
         # Q2 and U27's IN+
         f"MQ2 arml narm 0 0 mq2", f".model mq2 nmos level=1 vto={vth2} kp={kp:.4f}", "CQ2gs narm 0 30p",
         "CQ2gd narm arml 5p", f"R33 v5 arml {r33}", "Carml arml 0 10p",
         # U27 (as faults_models.py UCC, TTL thresholds 2.2 / 1.2 V, UVLO 4.2 / 3.9 V, 13 ns)
         "Rpd arml 0 200k", "Rpu ngate v12 200k",
         "Bhp hp 0 V = V(arml) > 2.2 ? 1 : (V(arml) < 1.2 ? 0 : (V(hpm) > 0.5 ? 1 : 0))", "Rhp hp hpm 1k", "Chp hpm 0 1p",
         "Bhn hn 0 V = V(ngate) > 2.2 ? 1 : (V(ngate) < 1.2 ? 0 : (V(hnm) > 0.5 ? 1 : 0))", "Rhn hn hnm 1k", "Chn hnm 0 1p",
         "Buv uv 0 V = V(v12) > 4.2 ? 1 : (V(v12) < 3.9 ? 0 : (V(uvm) > 0.5 ? 1 : 0))", "Ruv uv uvm 1k", "Cuv uvm 0 1p",
         "Blg2 lgc 0 V = (V(uvm) > 0.5 && V(hpm) > 0.5 && V(hnm) < 0.5) ? 1 : 0", "Rlgc lgc lgcd 1k", "Clgc lgcd 0 13p",
         "Bh v12 gdrv I = V(lgcd) * (V(v12) - V(gdrv)) / 2", "Bl gdrv 0 I = (1 - V(lgcd)) * V(gdrv) / 1", "Cgd gdrv 0 10p",
         "R34 gdrv gout 100", "R35 gout 0 10k", "Ccab gout 0 470p", "Dlas gout las dlas", ".model dlas d is=1e-18 n=1.6",
         "Rlas las 0 1.5k",
         # analog chain: DAC (follows +5V_L, at code `dac`), R26/C43, Q1 clamp, OPA197 gain 4, R29, 10 k laser input
         f"Bdac dacn 0 V = min({dac}, max(0, V(v5) - 0.2))", "R26 dacn opain 1k", "C43 opain 0 1n",
         "MQ1 opain clampg 0 0 mq1", f".model mq1 nmos level=1 vto={vth1} kp={kp:.4f}",
         "CQ1gs clampg 0 30p", "CQ1gd clampg opain 5p",
         "Bop opx 0 V = min(max(V(v12) - 0.3, 0), max(0, 4 * V(opain)))", "Rop opx opo 1k", "Cop opo 0 64p",
         "Eop opout 0 opo 0 1", "R29 opout aout 49.9", "Caout aout 0 1n", "R30 aout 0 100k", "Rlasa aout 0 10k"]
    return "\n".join(L)


SAVE = dict(lg="v(lg)", narm="v(narm)", clampg="v(clampg)", arml="v(arml)", ngate="v(ngate)", gout="v(gout)",
            opain="v(opain)", aout="v(aout)", v5="v(v5)", v12="v(v12)", iu21="i(Vsu21)")


def pulse_after_pause(pause, width, **kw):
    """Gate on 2 ms (C76 discharged), off for `pause`, on for `width`, then off; returns timings of the second pulse."""
    t1 = 2 * MS + pause
    t_end = t1 + width + 30 * MS
    d = run(deck([(0.2 * MS, 2 * MS), (t1, t1 + width)], t_end, **kw),
            f"tran 0.2u {t_end} 0 5u", SAVE, options=".options method=gear reltol=1e-3 abstol=1e-9 vntol=1e-4")
    t = d["time"]
    dly = lambda y, lvl, t0=t1, rising=True: (lambda x: None if x is None else round((x - t0) / US, 2))(cross(t, y, lvl, t0, rising))
    m = (t >= t1) & (t <= t1 + width)
    r = dict(pause_ms=pause / MS, width_us=width / US,
             clampg_before_V=round(float(np.interp(t1 - 1e-6, t, d["clampg"])), 2),
             gate_on_delay_us=dly(d["gout"], 6.0), narm_below_1V_us=dly(d["narm"], 1.0, rising=False),
             aout_10pct_us=dly(d["aout"], 1.0), aout_90pct_us=dly(d["aout"], 9.0),
             gate_on_time_us=(lambda a, b: None if a is None else round(((b if b is not None else t[-1]) - a) / US, 2))(
                 cross(t, d["gout"], 6.0, t1), cross(t, d["gout"], 6.0, (cross(t, d["gout"], 6.0, t1) or t1), rising=False)),
             aout_peak_in_pulse_V=round(float(d["aout"][m].max()), 2),
             u21_peak_mA=round(float(np.abs(d["iu21"][m]).max()) * 1e3, 1),
             u21_charge_nC=round(float(np.trapezoid(np.abs(d["iu21"][m]), t[m])) * 1e9, 1),
             hold_after_off_ms=(lambda x: None if x is None else round((x - (t1 + width)) / MS, 2))(
                 cross(t, d["opain"], 0.25, t1 + width, rising=False)))
    return r


def power_up(**kw):
    """The laser side powers up (12.4 V in 2 ms) with no request. How long is the clamp open, and what reaches AOUT?"""
    t_end = 30 * MS
    d = run(deck([], t_end, supply="up", **kw), f"tran 1u {t_end} 0 5u", SAVE,
            options=".options method=gear reltol=1e-3 abstol=1e-9 vntol=1e-4")
    t = d["time"]
    m = t > 0.5 * MS
    q1_off = (d["clampg"] < kw.get("vth1", 1.8)) & (d["v5"] > 2.7)        # DAC8551 works from 2.7 V
    return dict(aout_peak_V=round(float(d["aout"].max()), 2), gate_peak_V=round(float(d["gout"].max()), 3),
                clamp_open_with_dac_powered_ms=round(float(np.trapezoid(q1_off[m].astype(float), t[m])) / MS, 2))


def power_loss(t_off=3 * MS, **kw):
    """Superseded by stop.py: here the 12 V source sinks current through its 20 ohm, which a DC/DC cannot do.
    The gate has been on 1 ms (clamp open, DAC at full scale) when the board's 24 V goes away."""
    t_end = 60 * MS
    d = run(deck([(2 * MS, t_end)], t_end, rails_off_at=t_off, **kw), f"tran 1u {t_end} 0 5u", SAVE,
            options=".options method=gear reltol=1e-3 abstol=1e-9 vntol=1e-4")
    t = d["time"]
    g_off = cross(t, d["gout"], 1.0, t_off, rising=False)
    a_off = cross(t, d["aout"], 1.0, t_off, rising=False)
    return dict(gate_below_1V_after_ms=None if g_off is None else round((g_off - t_off) / MS, 2),
                aout_below_1V_after_ms=None if a_off is None else round((a_off - t_off) / MS, 2))


if __name__ == "__main__":
    out = dict(about="Simulated (ngspice, behavioral models; review/gate/clamp.py). gate_on_delay is from the optos' LEDs "
                     "turning on to GATE_OUT at 6 V; aout_90pct to AOUT at 9 V of 10 V; hold_after_off is how long the "
                     "0-10 V output stays live after the gate goes off. Loss of the supply with the gate on is in stop.py and "
                     "out/stop.json.", pause=[], corners=[], train=[], fixes=[], power=[])
    for pause in (0.1 * MS, 1 * MS, 3 * MS, 5 * MS, 10 * MS, 30 * MS, 100 * MS):
        r = pulse_after_pause(pause, 500 * US); out["pause"].append(r); print(r, flush=True)
    # corners after a long pause: U21's sink limit (13 mA is the data sheet's guaranteed I_OL), Q thresholds, short pulses
    for ilim in (13e-3, 25e-3, 50e-3):
        for vth1, vth2 in ((1.8, 1.8), (1.0, 1.0), (2.5, 2.5), (1.0, 2.5), (2.5, 1.0)):
            r = dict(ilim_mA=ilim * 1e3, vth_q1=vth1, vth_q2=vth2, **pulse_after_pause(100 * MS, 500 * US, ilim=ilim, vth1=vth1, vth2=vth2))
            out["corners"].append(r); print(r, flush=True)
    for width in (10 * US, 20 * US, 50 * US, 100 * US):
        for ilim in (13e-3, 25e-3):
            r = dict(ilim_mA=ilim * 1e3, **pulse_after_pause(100 * MS, width, ilim=ilim)); out["train"].append(r); print(r, flush=True)
    for width in (10 * US, 20 * US):              # the same at U21's typical sink current (50 mA, data sheet Fig. 3)
        for vth in (1.0, 1.8, 2.5):
            r = dict(ilim_mA=50.0, vth_q1=vth, vth_q2=vth, **pulse_after_pause(100 * MS, width, ilim=50e-3, vth1=vth, vth2=vth))
            out["train"].append(r); print(r, flush=True)
    # hot: D12's reverse leakage (model: saturation current) against R72's 50 uA
    for is12 in (1e-6, 2e-5, 1e-4):
        r = dict(d12_is_A=is12, **pulse_after_pause(100 * MS, 500 * US, is12=is12)); out["corners"].append(r); print(r, flush=True)
    # candidate values: same 10 ms time constant with a tenth of the charge
    for name, kw in (("R72 1M, C76 10 nF", dict(r72="1Meg", c76="10n")), ("R72 1M, C76 10 nF, D12 leak 20 uA", dict(r72="1Meg", c76="10n", is12=2e-5)),
                     ("R72 1M, C76 10 nF, small-signal Schottky (leak 0.2 uA)", dict(r72="1Meg", c76="10n", is12=2e-7))):
        for ilim in (13e-3, 25e-3):
            r = dict(fix=name, ilim_mA=ilim * 1e3, **pulse_after_pause(100 * MS, 500 * US, ilim=ilim, **kw)); out["fixes"].append(r); print(r, flush=True)
    # candidate: a 2N7002 in D12's place (gate ARM_L, drain CLAMP_G, source GND_L); C76 returned to +5V_L
    for name, kw in (("2N7002 in D12's place", dict(dump="fet")), ("2N7002 in D12's place, C76 to +5V_L", dict(dump="fet", c76_to="v5"))):
        for ilim, vth in ((13e-3, 1.0), (13e-3, 2.5), (25e-3, 1.8)):
            for pause in (100 * MS,):
                r = dict(fix=name, ilim_mA=ilim * 1e3, vth=vth, **pulse_after_pause(pause, 500 * US, ilim=ilim, vth1=vth, vth2=vth, **kw))
                out["fixes"].append(r); print(r, flush=True)
    for name, kw in (("as drawn", {}), ("as drawn, C76 to +5V_L", dict(c76_to="v5")), ("2N7002 in D12's place, C76 to +5V_L", dict(dump="fet", c76_to="v5"))):
        for vth1 in (1.0, 1.8, 2.5):
            for dac, lab in ((0.0, "DAC at zero scale (its power-on state, data sheet)"), (2.5, "DAC at full scale (not its power-on state: shows the window)")):
                r = dict(case="power-up, no request", circuit=name, dac=lab, vth_q1=vth1, **power_up(vth1=vth1, dac=dac, **kw))
                out["power"].append(r); print(r, flush=True)
    # loss of the supply with the gate on: see stop.py (power_loss() above lets the 12 V source sink, which is wrong)
    out["state_check"] = CHECK; print(CHECK)
    (HERE / "out" / "clamp.json").write_text(json.dumps(out, indent=1) + "\n")
