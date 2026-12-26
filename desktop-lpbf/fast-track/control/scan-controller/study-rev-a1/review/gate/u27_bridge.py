"""U27 (UCC27517) pins 4 and 5 bridged: IN- tied to OUT. What does the laser's gate input see?

Why the full-chain run in faults_a1.py did not finish: with IN+ high the driver is an inverter fed from its own output,
so it oscillates at tens of MHz, and a 2.5 ms run then needs millions of time points. This deck simulates only the
laser side for 40 us per case, with a pure 13 ns delay in U27 (a transmission line) instead of an RC lag, so the output
keeps slewing during the delay as the real part does.

Model values (assumptions, to be replaced by bench numbers): t_pd 13 ns typ / 23 ns max, R_OH 5 ohm, R_OL 0.5 ohm,
TTL thresholds 2.2 / 1.2 V, 150 pF of switched capacitance inside the driver (sets the supply current), B0512S as
12.4 V behind 20 ohm. Printed numbers are simulated, not measured.

  python3 u27_bridge.py        # -> out/u27_bridge.json
"""
import json, pathlib
import numpy as np
import spice

HERE = pathlib.Path(__file__).resolve().parent
U27 = [("hpm", "arml", 2.2, 1.2), ("hnm", "ngate", 2.2, 1.2), ("uvm", "v12", 4.2, 3.9)]    # state, input, thresholds
CHECK = dict(runs=0, runs_with_a_state_change_with_no_cause=0, runs_with_a_change_up_to_100_ns_ahead_of_its_cause=0)


def run(deck_text, tran, save, **kw):
    """spice.run, with U27's three comparators checked: each change of state needs a cause at its input (numerics.py).
    A change up to 100 ns ahead of its cause is counted apart: it moves an edge by nanoseconds and loses no state."""
    d = spice.run(deck_text, tran, dict(save, **{e[0]: f"v({e[0]})" for e in U27}), **kw)
    none, strict = spice.unexplained(d, U27, ahead=100e-9), spice.unexplained(d, U27)
    CHECK["runs"] += 1
    CHECK["runs_with_a_state_change_with_no_cause"] += bool(none)
    CHECK["runs_with_a_change_up_to_100_ns_ahead_of_its_cause"] += bool(strict - none)
    return d


def deck(a_on, b_on, bridge=True, td=13e-9, ceq=150e-12, rsrc=20.0, ilim=25e-3):
    kp = 1.0 / (2.6 * (5.0 - 1.8))
    L = ["* U27 pins 4-5 bridged (review/gate/u27_bridge.py)",
         "V12 n12s 0 12.4", f"R12 n12s v12 {rsrc}", "C34 v12 0 16u ic=12.4",
         "B5 n5s 0 V = min(5, max(0, V(v12) - 1.7))", "R5 n5s v5 0.5", "C36 v5 0 10u ic=5", "Rload5 v5 0 400",
         f"Va la 0 {1 if a_on else 0}", f"Vb lb 0 {1 if b_on else 0}",
         "Vsu20 ngate nu20 0",
         f"Bu20 nu20 0 I = (V(v5) > 4 ? 1 : 0) * V(la) * {ilim} * tanh(max(V(ngate), 0) / ({ilim} * 20))", "Cu20 ngate 0 15p",
         "R31 v5 ngate 1k",
         f"Bu21 narm 0 I = (V(v5) > 4 ? 1 : 0) * V(lb) * {ilim} * tanh(max(V(narm), 0) / ({ilim} * 20))", "Cu21 narm 0 15p",
         "R32 v5 narm 1k", "MQ2 arml narm 0 0 mq2", f".model mq2 nmos level=1 vto=1.8 kp={kp:.4f}", "R33 v5 arml 1k", "Carml arml 0 10p",
         # U27: comparators with hysteresis, a pure delay, a switched output stage
         "Rpd arml 0 200k", "Rpu ngate v12 200k", "Cinn ngate 0 4p",
         "Bhp hp 0 V = V(arml) > 2.2 ? 1 : (V(arml) < 1.2 ? 0 : (V(hpm) > 0.5 ? 1 : 0))", "Rhp hp hpm 100", "Chp hpm 0 1p",
         "Bhn hn 0 V = V(ngate) > 2.2 ? 1 : (V(ngate) < 1.2 ? 0 : (V(hnm) > 0.5 ? 1 : 0))", "Rhn hn hnm 100", "Chn hnm 0 1p",
         "Buv uv 0 V = V(v12) > 4.2 ? 1 : (V(v12) < 3.9 ? 0 : (V(uvm) > 0.5 ? 1 : 0))", "Ruv uv uvm 1k", "Cuv uvm 0 1p",
         "Blg lg 0 V = (V(uvm) > 0.5 && V(hpm) > 0.5 && V(hnm) < 0.5) ? 1 : 0",
         f"Tl lg 0 lgd 0 Z0=50 TD={td}", "Rtl lgd 0 50",
         "Bsm sm 0 V = V(lgd) > 0.5 ? 1 : 0", "Rsm sm smd 100", "Csm smd 0 10p",          # ~1 ns output edge
         "Vsup v12 vdrv 0",
         "Bh vdrv gdrv I = V(smd) * (V(vdrv) - V(gdrv)) / 5", "Bl gdrv 0 I = (1 - V(smd)) * V(gdrv) / 0.5",
         f"Ceq gdrv 0 {ceq}",
         "R34 gdrv gout 100", "R35 gout 0 10k", "Ccab gout 0 470p", "Cd11 gout 0 400p", "Dlas gout las dlas",
         ".model dlas d is=1e-18 n=1.6", "Vlas las las2 0", "Rlas las2 0 1.5k",
         "R36 gdrv ledl 4.7k", "Dd9 ledl 0 dled9", ".model dled9 d is=4.5e-19 n=2.0"]
    if bridge:
        L.append("Rbridge ngate gdrv 10m")
    return "\n".join(L)


SAVE = dict(gdrv="v(gdrv)", gout="v(gout)", ngate="v(ngate)", arml="v(arml)", v12="v(v12)", v5="v(v5)", ilas="i(Vlas)",
            isup="i(Vsup)", iu20="i(Vsu20)", i12="i(V12)")


def case(a_on, b_on, bridge=True, **kw):
    T = 40e-6
    d = run(deck(a_on, b_on, bridge, **kw), f"tran 0.1n {T} 0 0.2n uic", SAVE,
            options=".options method=gear reltol=1e-3 abstol=1e-9 vntol=1e-4")
    t = d["time"]; m = t > T / 2
    g = d["gdrv"][m]; tt = t[m]
    up = np.nonzero((g[:-1] < 6) & (g[1:] >= 6))[0]
    f = (len(up) - 1) / (tt[up[-1]] - tt[up[0]]) if len(up) > 2 else 0.0
    mean = lambda y: float(np.trapezoid(y[m], tt) / (tt[-1] - tt[0]))
    return dict(channel_a_on=a_on, channel_b_on=b_on, bridged=bridge,
                out_oscillates_MHz=round(f / 1e6, 1), out_min_V=round(float(g.min()), 2), out_max_V=round(float(g.max()), 2),
                out_duty=round(mean((d["gdrv"] > 6).astype(float)), 3),
                gate_out_mean_V=round(mean(d["gout"]), 2), gate_out_min_V=round(float(d["gout"][m].min()), 2),
                laser_input_mean_mA=round(mean(d["ilas"]) * 1e3, 2),
                v12_V=round(mean(d["v12"]), 2), v5_V=round(mean(d["v5"]), 2),
                u27_supply_mean_mA=round(mean(d["isup"]) * 1e3, 1),
                u27_dissipation_W=round(mean(d["isup"] * d["v12"]) - mean(d["gout"] * d["ilas"]), 2),
                u20_pin6_max_V=round(float(d["ngate"][m].max()), 2),
                u20_output_mean_mA=round(mean(d["iu20"]) * 1e3, 1),
                u20_output_mean_W=round(mean(d["iu20"] * d["ngate"]), 3))


if __name__ == "__main__":
    out = dict(about="Simulated (ngspice; review/gate/u27_bridge.py). Model values are assumptions listed in the script.", cases=[])
    for bridge in (False, True):
        for a_on, b_on in ((0, 0), (1, 0), (0, 1), (1, 1)):
            r = case(a_on, b_on, bridge); out["cases"].append(r); print(r, flush=True)
    # sensitivity: slow driver (23 ns), stiffer and softer supply, less and more switched capacitance
    for name, kw in (("t_pd 23 ns", dict(td=23e-9)), ("supply 5 ohm", dict(rsrc=5.0)), ("supply 60 ohm", dict(rsrc=60.0)),
                     ("50 pF switched", dict(ceq=50e-12)), ("400 pF switched", dict(ceq=400e-12))):
        for a_on in (0, 1):
            r = dict(variant=name, **case(a_on, 1, True, **kw)); out["cases"].append(r); print(r, flush=True)
    out["state_check"] = CHECK; print(CHECK)
    (HERE / "out" / "u27_bridge.json").write_text(json.dumps(out, indent=1) + "\n")
