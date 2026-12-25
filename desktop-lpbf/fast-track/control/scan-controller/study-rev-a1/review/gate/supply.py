"""Laser-side supply cases for the round 3 gate (PR 653, item 6): can the gate come on with no request while the
rails ramp, dip or disappear?

    python3 supply.py            # writes out/supply.json

Both channels are held off (no light in U20 or U21). What is varied: how fast +12V_L moves, where it stops, Q2's
threshold, U27's undervoltage and input thresholds (inside the data sheet ranges, and deliberately mismatched between
IN+ and IN-), the 78L05's dropout, and R33 (1 k in round 3, 10 k in rev A).

Model limits: U27 is a comparator model with the data sheet thresholds and hysteresis, not TI's transistor model.
The 6N137 outputs are open whenever their LEDs are dark, which the data sheet promises only for V_CC of 4.5 V and
above; `opto_low_below` gives the other answer (outputs conducting below that supply) as a what-if.
"""
import itertools
import json
import os
import sys
from multiprocessing import Pool

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import spice  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
MS = 1e-3


def deck(v12_pwl, vth2=1.6, von=4.2, voff=3.9, vihp=2.2, vilp=1.2, vihn=2.2, viln=1.2, drop=1.7, r33="1k",
         v5_kill_at=None, v5_kill_tau=1e-3, opto_low_below=None, q2="2n7002"):
    """v12_pwl: list of (t, V) for the DC/DC's open-circuit output. Returns the deck text."""
    pts = " ".join(f"{t:g} {v:g}" for t, v in v12_pwl)
    kp = 1 / (2.6 * 3.2)
    # 78L05: follows the input less its dropout until it regulates; optional shutdown (thermal, or a shorted rail)
    kill = "1" if v5_kill_at is None else f"(time < {v5_kill_at:g} ? 1 : exp(-(time - {v5_kill_at:g}) / {v5_kill_tau:g}))"
    # what-if: the 6N137 outputs conduct while their supply is below `opto_low_below`
    opto = "0" if opto_low_below is None else f"(V(v5) < {opto_low_below:g} ? 1 : 0)"
    L = ["* laser-side supply cases", f"V12 n12s 0 PWL({pts})",
         "B12 n12s v12 I = max(0, (V(n12s) - V(v12)) / 20)",                 # the DC/DC only sources (about 20 ohm)
         "C34 v12 0 12u", "Rload12 v12 0 1.5k",
         f"B5 n5s 0 V = {kill} * min(5, max(0, V(v12) - {drop:g}))", "R5 n5s v5 0.5", "C36 v5 0 10u", "Rload5 v5 0 400",
         # U20 and U21, LEDs dark
         f"Bu21 narm 0 I = {opto} * 25m * tanh(max(V(narm), 0) / 0.5)", "Cu21 narm 0 15p", "R32 v5 narm 1k",
         f"Bu20 ngate 0 I = {opto} * 25m * tanh(max(V(ngate), 0) / 0.5)", "Cu20 ngate 0 15p", "R31 v5 ngate 1k",
         # Q2 inverter
         *((["MQ2 arml narm 0 0 mq2", f".model mq2 nmos level=1 vto={vth2:g} kp={kp:g} lambda=0.01", "CQ2 narm 0 40p",
             f"R33 v5 arml {r33}"]) if q2 == "2n7002" else
           # the fix tried here: a PNP (MMBT3906 class) from +5V_L to ARM_L, base through 4.7 k to NARM, 2.2 k to GND_L
           (["Q2p arml nb v5 qp", ".model qp pnp bf=100 is=1e-14 tf=0.4n cjc=4p cje=8p", "Rb nb narm 4.7k",
             "R33 arml 0 2.2k"])),
         "Carml arml 0 10p",
         # U27: pulls, undervoltage lockout, the two input comparators with hysteresis, 13 ns, output stage
         "Rpd arml 0 230k", "Rpu ngate v12 200k",
         f"Buv uv 0 V = V(v12) > {von:g} ? 1 : (V(v12) < {voff:g} ? 0 : (V(uvm) > 0.5 ? 1 : 0))", "Ruv uv uvm 1k",
         "Cuv uvm 0 1p",
         f"Bip ip 0 V = V(arml) > {vihp:g} ? 1 : (V(arml) < {vilp:g} ? 0 : (V(ipm) > 0.5 ? 1 : 0))", "Rip ip ipm 1k",
         "Cipm ipm 0 1p",
         f"Bin inn 0 V = V(ngate) > {vihn:g} ? 1 : (V(ngate) < {viln:g} ? 0 : (V(inm) > 0.5 ? 1 : 0))", "Rin inn inm 1k",
         "Cinm inm 0 1p",
         "Blg lg 0 V = V(uvm) * V(ipm) * (1 - V(inm))", "Rlg lg lgd 1k", "Clg lgd 0 13p",
         "Bh v12 gdrv I = V(lgd) > 0.5 ? (V(v12) - V(gdrv)) / 5 : 0", "Bl gdrv 0 I = V(lgd) > 0.5 ? 0 : V(gdrv) / 0.5",
         "Cgd gdrv 0 10p", "R34 gdrv gate 100", "R35 gate 0 10k", "Cgate gate 0 1n", "Rlaser gate 0 2k",
         ]
    if v12_pwl[0][1] > 6:                                     # starts powered: begin from the settled state
        L.append(".ic v(uvm)=1 v(ipm)=0 v(inm)=1 v(lgd)=0 v(v12)=12.2 v(v5)=5 v(narm)=5 v(ngate)=5 v(arml)=0 v(gdrv)=0 v(gate)=0"
                 + (" v(nb)=5" if q2 == "pnp" else ""))
    else:
        L.append(".ic v(uvm)=0 v(ipm)=0 v(inm)=0 v(lgd)=0 v(v12)=0 v(v5)=0 v(narm)=0 v(ngate)=0 v(arml)=0 v(gdrv)=0 v(gate)=0"
                 + (" v(nb)=0" if q2 == "pnp" else ""))
    return "\n".join(L) + "\n"


def run(v12_pwl, t_end, **kw):
    step = max(t_end / 40000, 2e-8)
    th = dict(von=4.2, voff=3.9, vihp=2.2, vilp=1.2, vihn=2.2, viln=1.2)
    th.update({k: v for k, v in kw.items() if k in th})
    finer = 0
    # U27's three comparators must change state only with a cause at their inputs (numerics.py). A change within 5 mV
    # of the threshold or up to 1 us ahead of the input is let through: it shifts a threshold or an edge by that much
    # and loses no state. Anything else is rerun with the largest step cut by 10, then by 100.
    for finer in range(3):
        d = spice.run(deck(v12_pwl, **kw), f"tran {step:g} {t_end:g} 0 {min(step * 5, t_end / 4000) / 10 ** finer:g} uic",
                      dict(gate="v(gate)", v12="v(v12)", v5="v(v5)", arml="v(arml)", ngate="v(ngate)", uv="v(uvm)",
                           ipm="v(ipm)", inm="v(inm)"), timeout=600)
        odd = spice.unexplained(d, [("uv", "v12", th["von"], th["voff"]), ("ipm", "arml", th["vihp"], th["vilp"]),
                                    ("inm", "ngate", th["vihn"], th["viln"])], ahead=1e-6, tol=5e-3)
        if not odd:
            break
    t, g = d["time"], d["gate"]
    on = g > 2.0
    dt = np.diff(t, append=t[-1])
    i = int(np.argmax(g))
    return dict(gate_peak_V=round(float(g.max()), 2), gate_above_2V_us=round(float((dt * on).sum() * 1e6), 1),
                v12_at_peak=round(float(d["v12"][i]), 2), v5_at_peak=round(float(d["v5"][i]), 2),
                finer_steps_tried=finer, state_changes_with_no_cause=odd)


def _one(job):
    name, pwl, t_end, kw = job
    try:
        return name, kw, run(pwl, t_end, **kw)
    except Exception as e:                                   # a deck that does not converge is reported, not hidden
        return name, kw, dict(error=str(e)[:200])


def ramps():
    """The waveforms tried for +12V_L (open-circuit value of the DC/DC), as name -> (PWL, run length)."""
    w = {}
    for tr in (0.2 * MS, 2 * MS, 20 * MS, 200 * MS):
        w[f"up in {tr * 1e3:g} ms"] = ([(0, 0), (tr, 12.4)], tr * 1.5)
        w[f"down in {tr * 1e3:g} ms"] = ([(0, 12.4), (tr * 0.2, 12.4), (tr * 1.2, 0)], tr * 2.5)
    for vb in (3.6, 3.9, 4.2, 4.5, 4.8, 5.1):                # a brownout: down to vb, hold, back up
        w[f"dip to {vb:g} V for 20 ms"] = ([(0, 12.4), (2 * MS, 12.4), (7 * MS, vb), (27 * MS, vb), (32 * MS, 12.4)],
                                          40 * MS)
        w[f"stall at {vb:g} V on the way up"] = ([(0, 0), (5 * MS, vb), (25 * MS, vb), (30 * MS, 12.4)], 36 * MS)
    return w


def grid(extra=None):
    g = []
    for vth2, (vihp, vihn), (von, voff), drop, r33 in itertools.product(
            (1.0, 1.6, 2.0, 2.5), ((2.2, 2.2), (2.18, 2.22), (2.15, 2.25), (2.0, 2.4), (2.4, 2.0)), ((3.7, 3.45), (4.2, 3.9), (4.65, 4.35)),
            (1.0, 1.7, 2.0), ("1k", "10k")):
        kw = dict(vth2=vth2, vihp=vihp, vilp=vihp - 1.0, vihn=vihn, viln=vihn - 1.0, von=von, voff=voff, drop=drop,
                  r33=r33)
        kw.update(extra or {})
        g.append(kw)
    return g


def summarize(rows):
    """rows: list of (name, kw, result). Returns the worst cases and how many runs put the gate above 2 V."""
    bad = [(n, kw, r) for n, kw, r in rows if r.get("gate_above_2V_us", 0) > 0]
    err = [(n, kw, r) for n, kw, r in rows if "error" in r]
    by_vth, by_r33, by_wave, by_mis = {}, {}, {}, {}
    for n, kw, r in bad:
        m = f"IN+ {kw['vihp']:g} V, IN- {kw['vihn']:g} V"
        by_mis[m] = by_mis.get(m, 0) + 1
        by_vth[str(kw["vth2"])] = by_vth.get(str(kw["vth2"]), 0) + 1
        by_r33[kw["r33"]] = by_r33.get(kw["r33"], 0) + 1
        by_wave[n] = by_wave.get(n, 0) + 1
    worst = sorted(bad, key=lambda x: -x[2]["gate_above_2V_us"])[:8]
    return dict(runs=len(rows), runs_with_gate_above_2V=len(bad), failed_to_simulate=len(err),
                runs_that_needed_finer_steps=sum(1 for _, _, r in rows if r.get("finer_steps_tried", 0) > 0),
                runs_left_with_a_state_change_with_no_cause=sum(1 for _, _, r in rows if r.get("state_changes_with_no_cause", 0) > 0),
                by_q2_threshold=by_vth,
                by_r33=by_r33, by_input_thresholds=by_mis, by_waveform=by_wave,
                longest_us=max([r["gate_above_2V_us"] for _, _, r in bad], default=0),
                highest_V=max([r["gate_peak_V"] for _, _, r in bad], default=0),
                worst=[dict(waveform=n, **{k: kw[k] for k in ("vth2", "vihp", "vihn", "von", "drop", "r33")}, **r)
                       for n, kw, r in worst])


def main():
    out = {}
    W = ramps()
    with Pool(4) as pool:
        # 1. rails ramp, dip and stall with no request
        jobs = [(n, pwl, t_end, kw) for n, (pwl, t_end) in W.items() for kw in grid()]
        rows = pool.map(_one, jobs, chunksize=8)
        out["ramps, dips and stalls, no request"] = summarize(rows)
        print("ramps:", json.dumps({k: v for k, v in out["ramps, dips and stalls, no request"].items() if k != "worst"}),
              flush=True)
        # 2. +5V_L alone collapses (78L05 shuts down or the rail is shorted) while +12V_L stays up
        jobs = [(f"+5V_L lost alone, tau {tau * 1e3:g} ms", [(0, 12.4), (1, 12.4)], 3 * MS + 12 * tau,
                 dict(kw, v5_kill_at=2 * MS, v5_kill_tau=tau)) for tau in (0.05 * MS, 0.5 * MS, 5 * MS) for kw in grid()]
        rows = pool.map(_one, jobs, chunksize=8)
        out["+5V_L lost alone, +12V_L stays"] = summarize(rows)
        print("5V lost:", json.dumps({k: v for k, v in out["+5V_L lost alone, +12V_L stays"].items() if k != "worst"}),
              flush=True)
        # 3. the same with a Q2 whose threshold is at most 1.5 V (BSS138 class)
        jobs = [(n, pwl, t_end, dict(kw, vth2=1.5)) for n, (pwl, t_end) in W.items() for kw in grid() if kw["vth2"] == 2.5]
        jobs += [(f"+5V_L lost alone, tau {tau * 1e3:g} ms", [(0, 12.4), (1, 12.4)], 3 * MS + 12 * tau,
                  dict(kw, vth2=1.5, v5_kill_at=2 * MS, v5_kill_tau=tau)) for tau in (0.05 * MS, 0.5 * MS, 5 * MS)
                 for kw in grid() if kw["vth2"] == 2.5]
        rows = pool.map(_one, jobs, chunksize=8)
        out["all of the above with Q2 threshold 1.5 V at most"] = summarize(rows)
        print("Q2 1.5 V:", json.dumps({k: v for k, v in out["all of the above with Q2 threshold 1.5 V at most"].items()
                                       if k != "worst"}), flush=True)
        # 3b. the same with a PNP stage in Q2's place (off is then the unpowered state)
        jobs = [(n, pwl, t_end, dict(kw, q2="pnp")) for n, (pwl, t_end) in W.items() for kw in grid() if kw["vth2"] == 2.5]
        jobs += [(f"+5V_L lost alone, tau {tau * 1e3:g} ms", [(0, 12.4), (1, 12.4)], 3 * MS + 12 * tau,
                  dict(kw, q2="pnp", v5_kill_at=2 * MS, v5_kill_tau=tau)) for tau in (0.05 * MS, 0.5 * MS, 5 * MS)
                 for kw in grid() if kw["vth2"] == 2.5]
        rows = pool.map(_one, jobs, chunksize=8)
        out["all of the above with a PNP stage in Q2's place"] = summarize(rows)
        print("PNP:", json.dumps({k: v for k, v in out["all of the above with a PNP stage in Q2's place"].items()
                                  if k != "worst"}), flush=True)
        # 4. what-if: both 6N137 outputs conduct while their supply is below 4 V (the data sheet says nothing there)
        jobs = [(n, pwl, t_end, dict(kw, opto_low_below=4.0)) for n, (pwl, t_end) in W.items()
                for kw in grid() if kw["drop"] == 1.7 and kw["r33"] == "1k"]
        rows = pool.map(_one, jobs, chunksize=8)
        out["what-if: both 6N137 outputs conduct below 4 V supply"] = summarize(rows)
        print("opto what-if:", json.dumps({k: v for k, v in out["what-if: both 6N137 outputs conduct below 4 V supply"].items()
                                           if k != "worst"}), flush=True)
    os.makedirs(os.path.join(HERE, "out"), exist_ok=True)
    json.dump(out, open(os.path.join(HERE, "out", "supply.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
