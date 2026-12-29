#!/usr/bin/env python3
"""Laser-side power-up and supply drop-out (review/gate/supply.py, q2_margin.py) on a scratch copy built by
cc_scratch.py, for the Q2 the design holds.

    python3 cc_supply.py <name> [--workers 1] [--thresholds 1.5,1.57] [--no-margin]

What runs, with R33 at the design's value and no request (both optocoupler LEDs dark):
  1. supply.py's own cases (ramps up and down, dips, stalls, +5V_L lost alone: 1,035 runs for each Q2 threshold, over
     its grid of U27 thresholds, undervoltage levels and 78L05 dropouts), for every threshold the part's data sheet
     gives: minimum, typical and maximum at 25 C, and the limits over temperature. For the 2N7002: the thresholds
     supply.py already uses.
  2. q2_margin.py's own table (+5V_L collapsing with a 0.5 ms time constant), with the part's thresholds added to
     its list, and the same search carried down to lower U27 IN+ thresholds (the data sheet gives no minimum).
The deck has no logic side, so R8 and R9 are not in it (the fault deck and cc_e9.py cover them).
Writes out/supply_<name>.json. Simulated; U27 is a threshold model from its data sheet, not TI's model.

A design with no Q2 (round 6: U20 is an isolated gate driver) has no Q2 threshold to step through and no q2_margin
table. For it, supply.py's own waveforms (its ramps up and down, dips, stalls, and +5V_L lost alone, with its model of
PS2) run on cc_supply6.py's deck of round 6's gate circuit, over U20's VDD lockout (min, typ, max) x U27's lockout
(min, typ, max) x U27's input thresholds (typical, and the rising threshold at 1.0 V) x U22's dropout (1.0, 1.7,
2.0 V), in three states: no request unarmed (round 4's state), no request armed, and a request while unarmed. The
results are under new keys (by_u20_vdd_lockout), not under by_threshold or q2_margin: those two do not exist for this
circuit. The state check is cc_supply6.py's (the
form supply.py uses: every lockout and input comparator may change state only with a cause at its input).
"""
import json
import os
import pathlib
import sys
import time
from multiprocessing import get_context

sys.dont_write_bytecode = True
HERE = pathlib.Path(__file__).resolve().parent
SCRATCH = pathlib.Path(os.environ.get("CIRCUIT_CHECKS_SCRATCH", "/tmp/r6-circuit-checks"))
MS = 1e-3
supply = None
SC = HERE.parents[2]


def rel(q):
    """A path as the repo names it (no machine paths in out/)."""
    if not q:
        return q
    q = str(q)
    if q.startswith(str(SC) + "/"):
        return q[len(str(SC)) + 1:]
    return "a design folder outside the repository: " + "/".join(pathlib.Path(q).parts[-2:])


def jobs_for(vth2, r33):
    W = supply.ramps()
    base = [kw for kw in supply.grid() if kw["vth2"] == 2.5 and kw["r33"] == r33]
    jobs = [(n, pwl, t_end, dict(kw, vth2=vth2)) for n, (pwl, t_end) in W.items() for kw in base]
    jobs += [(f"+5V_L lost alone, tau {tau * 1e3:g} ms", [(0, 12.4), (1, 12.4)], 3 * MS + 12 * tau,
              dict(kw, vth2=vth2, v5_kill_at=2 * MS, v5_kill_tau=tau)) for tau in (0.05 * MS, 0.5 * MS, 5 * MS) for kw in base]
    return jobs


def margin_job(a):
    mis, vihp, r33, vth2 = a
    kw = dict(vth2=vth2, vihp=vihp, vilp=vihp - 1.0, vihn=vihp + mis, viln=vihp - 1.0 + mis, von=4.2, voff=3.9, drop=1.7,
              r33=r33, v5_kill_at=2 * MS, v5_kill_tau=0.5 * MS)
    try:
        r = supply.run([(0, 12.4), (1, 12.4)], 3 * MS + 12 * 0.5 * MS, **kw)
    except Exception as e:                                    # noqa: BLE001
        r = dict(error=str(e)[:200])
    return a, r


def round6(name, workers, root, setup):
    """supply.py's waveforms on cc_supply6.py's deck (a design with no Q2)."""
    import cc_supply6 as S6
    S6.check_design(root / "kicad" / "design.py")
    W = supply.ramps()
    waves = {n: dict(v12=list(pwl), dcdc=True, t0=0.0, t_end=t_end) for n, (pwl, t_end) in W.items()}
    for tau in (0.05 * MS, 0.5 * MS, 5 * MS):
        waves[f"+5V_L lost alone, tau {tau * 1e3:g} ms"] = dict(v12=[(0, 12.4), (1, 12.4)], dcdc=True, t0=0.0,
                                                                t_end=3 * MS + 12 * tau, v5_kill=(2 * MS, tau))
    states = [st for st in S6.STATES if not (st["req"] and st["armed"])]
    t0 = time.time()
    out = dict(about="review/gate/supply.py's waveforms (ramps up and down, dips, stalls with its model of PS2, and +5V_L "
                     "lost alone) on cc_supply6.py's deck of round 6's gate circuit (circuit-checks/cc_supply.py). There is "
                     "no Q2 in this design, so there is no by_threshold and no q2_margin: the grid is U20's VDD lockout x "
                     "U27's lockout x U27's input thresholds x U22's dropout instead. U20's output is taken as a stiff "
                     "2.1 V source whenever its output side is not enabled; U21 conducts where its data sheet says "
                     "nothing. Simulated (ngspice 45.2); U20 and U27 are threshold models built from their data sheets.",
               design=rel(setup["design"]), q2=None, waveforms=sorted(waves), circuit=dict(S6.NOW),
               states=[S6.state_name(s) for s in states], by_u20_vdd_lockout={})
    ctx = get_context("fork")
    with ctx.Pool(workers) as pool:
        for a in ("max", "typ", "min"):
            t1 = time.time()
            J = []
            for lk in ("min", "typ", "max"):
                for inn in ("typ", "lowest"):
                    for dr in (1.0, 1.7, 2.0):
                        c = S6.corner(**S6.iso("typ", a, "typ", "min", 1e-6), **S6.u27(lk, inn), drop=dr)
                        cn = (f"U27 lockout {lk}, U27 inputs {'typical (2.2 / 1.2 V)' if inn == 'typ' else 'lowest (rising 1.0 V)'}, "
                              f"U22 dropout {dr:g} V")
                        J += [dict(group="supply.py", wname=n, w=w, cname=cn, c=c, st=st) for n, w in waves.items() for st in states]
            rows = pool.map(S6.run_one, J, chunksize=4)
            s = S6.summarize(rows)
            nl = s["states_with_no_request"]
            s.update(what=f"U20 VDD lockout {a}: on {S6.ISO['von_o'][a]} V, off {S6.ISO['voff_o'][a]} V",
                     runs_with_no_request=nl["runs"],
                     runs_with_gate_above_2V=nl["runs_with_gate_above_2V"], runs_with_gate_above_0p5V=nl["runs_with_gate_above_0p5V"],
                     longest_us=nl["longest_above_0p5V_us"], highest_V=nl["highest_V"], run_time_s=round(time.time() - t1, 1))
            out["by_u20_vdd_lockout"][a] = s
            print(f"U20 VDD lockout {a}: {s['runs']} runs; failed {s['failed_to_simulate']}; gate above 0.5 V in "
                  f"{nl['runs_with_gate_above_0p5V']} of {nl['runs']} runs with no request (above 2 V in {nl['runs_with_gate_above_2V']}); "
                  f"above 2 V with a request and ARM false in {s['request_with_arm_false']['runs_with_gate_above_2V']}; clamp "
                  f"lifted with ARM false in {s['clamp_lifted_with_arm_false']['runs_with_narm_below_2p5V']}; finer steps "
                  f"{s['runs_that_needed_finer_steps']}, left {s['runs_left_with_a_state_change_with_no_cause']}", flush=True)
            (HERE / "out" / f"supply_{name}.json").write_text(json.dumps(out, indent=1, default=float) + "\n")
    out["runs"] = sum(v["runs"] for v in out["by_u20_vdd_lockout"].values())
    out["runs_with_no_request"] = sum(v["runs_with_no_request"] for v in out["by_u20_vdd_lockout"].values())
    out["runs_with_no_request_and_gate_above_0p5V"] = sum(v["runs_with_gate_above_0p5V"] for v in out["by_u20_vdd_lockout"].values())
    out["runs_with_no_request_and_gate_above_2V"] = sum(v["runs_with_gate_above_2V"] for v in out["by_u20_vdd_lockout"].values())
    out["run_time_s"] = round(time.time() - t0, 1)
    (HERE / "out" / f"supply_{name}.json").write_text(json.dumps(out, indent=1, default=float) + "\n")
    print(f"supply {name}: {out['runs']} runs, {out['run_time_s']} s", flush=True)


def main(argv):
    global supply
    name = argv[0]
    opt = lambda k, d=None: argv[argv.index(k) + 1] if k in argv else d        # noqa: E731
    workers = int(opt("--workers", "1"))
    root = SCRATCH / name
    sys.path[:0] = [str(root / "gate"), str(HERE)]
    import supply as _s
    supply = _s
    import cc_scratch
    setup = json.loads((root / "setup.json").read_text())
    D = cc_scratch.load_design(root / "kicad" / "design.py", "cc_supply_design")
    P = {p.ref: p for p in D.PARTS}
    if "Q2" not in P:
        return round6(name, workers, root, setup)
    q2 = P["Q2"].value
    r33 = cc_scratch.spice_value(P["R33"].value)
    fet = cc_scratch.FETS[q2]
    if fet:
        rows = [("minimum at 85 C", fet["vth250"]["min_85C"]), ("minimum at 25 C", fet["vth250"]["min"]),
                ("typical at 25 C", fet["vth250"]["typ"]), ("maximum at 25 C", fet["vth250"]["max"]),
                ("maximum at 0 C", fet["vth250"]["max_0C"]), ("maximum at -40 C", fet["vth250"]["max_m40C"])]
        src = fet["source"]
    else:
        rows = [("minimum (data sheet)", 1.0), ("typical (data sheet)", 1.6), ("between", 2.0), ("maximum (data sheet)", 2.5)]
        src = "data sheet: Changjing 2N7002, 1.0 / 1.6 / 2.5 V (as review/gate/README.md, finding 6)"
    if opt("--thresholds"):
        want = {float(x) for x in opt("--thresholds").split(",")}
        rows = [r for r in rows if r[1] in want]
    rows.sort(key=lambda r: -r[1])                            # the unsafe side (a high threshold) first
    t0 = time.time()
    out = dict(about="review/gate/supply.py and q2_margin.py run from the scratch copy (circuit-checks/cc_supply.py): "
                     "laser-side ramps, dips, stalls and +5V_L dropouts with no request. Simulated (ngspice 45.2); U27 "
                     "is a threshold model built from its data sheet. The threshold given is the deck's level-1 vto: "
                     "the model FET carries 250 uA slightly above it (see the substitution), so each row is on the "
                     "unsafe side of the part it names.",
               design=rel(setup["design"]), q2=q2, r33=r33, thresholds_from=src,
               substitutions=[s for s in setup["substitutions"] if s["file"] == "gate/supply.py"], by_threshold={})
    ctx = get_context("fork")
    with ctx.Pool(workers) as pool:
        for what, vth2 in rows:
            t1 = time.time()
            res = pool.map(supply._one, jobs_for(vth2, r33), chunksize=8)
            s = supply.summarize(res)
            s["worst"] = s["worst"][:3]
            s["what"] = what
            s["run_time_s"] = round(time.time() - t1, 1)
            out["by_threshold"][f"{vth2:g} V"] = s
            print(f"Q2 threshold {vth2:g} V ({what}):", json.dumps({k: v for k, v in s.items() if k not in ("worst", "by_waveform")}),
                  flush=True)
            (HERE / "out" / f"supply_{name}.json").write_text(json.dumps(out, indent=1, default=float) + "\n")
        if "--no-margin" not in argv:
            # q2_margin.py's table: for each pair of U27 input thresholds, the lowest Q2 threshold that lets the gate on
            t1 = time.time()
            vths = sorted({v for _, v in rows} | {1.8, 1.9, 2.0, 2.1, 2.2, 2.25, 2.3, 2.4, 2.5})
            grid = [(mis, vihp, r33, v) for mis in (0.05, 0.1, 0.2) for vihp in (1.4, 1.6, 1.8, 2.0, 2.2, 2.4) for v in vths]
            res = dict(pool.map(margin_job, grid, chunksize=4))
            table = []
            for mis in (0.05, 0.1, 0.2):
                for vihp in (1.4, 1.6, 1.8, 2.0, 2.2, 2.4):
                    on = {f"{v:g}": [res[(mis, vihp, r33, v)].get("gate_above_2V_us"), res[(mis, vihp, r33, v)].get("gate_peak_V")]
                          for v in vths}
                    odd = sum(1 for v in vths if res[(mis, vihp, r33, v)].get("state_changes_with_no_cause") or
                              "error" in res[(mis, vihp, r33, v)])
                    lowest = next((v for v in vths if (res[(mis, vihp, r33, v)].get("gate_above_2V_us") or 0) > 0), None)
                    table.append(dict(in_minus_above_in_plus_mV=round(mis * 1e3), in_plus_threshold_V=vihp, r33=r33,
                                      lowest_q2_threshold_with_gate_on_V=lowest, runs_with_an_error_or_unexplained_state=odd,
                                      gate_above_2V_us_and_peak_V_by_q2_threshold=on))
            out["q2_margin"] = dict(
                about="+5V_L collapses alone with a 0.5 ms time constant while +12V_L stays up, no request "
                      "(q2_margin.py's case and deck). U27's IN+ threshold is 2.2 V typical and 2.4 V maximum (data "
                      "sheet); the rows at 1.4 to 1.8 V are below anything its data sheet describes and are there to "
                      "show where the gate would start to come on.",
                q2_thresholds_tried=vths, rows=table, run_time_s=round(time.time() - t1, 1))
            for r in table:
                print("margin:", r["in_minus_above_in_plus_mV"], "mV", r["in_plus_threshold_V"], "V ->",
                      r["lowest_q2_threshold_with_gate_on_V"], flush=True)
    out["run_time_s"] = round(time.time() - t0, 1)
    (HERE / "out" / f"supply_{name}.json").write_text(json.dumps(out, indent=1, default=float) + "\n")
    print(f"supply {name}: {out['run_time_s']} s", flush=True)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    main(sys.argv[1:])
