#!/usr/bin/env python3
"""The 5 V buck (U1 LM5164, L1, C4, C5) simulated with the +5V copper as it is routed.

    python3 sim_buck.py BOARD.kicad_pcb out/buck_<name>.json [--quick]

The circuit simulations in sim/spice have no buck converter in them, and where +5V appears it is an ideal source.
This one switches. Everything is linear except the controller and D3, so it is solved with fixed steps (mna.py).

Converter model (LM5164 data sheet values):
  - constant on-time: t_on = RON / (2500 * VIN) = 527 ns at 24 V with 31.6 kohm; a new on-time starts when FB is
    below 1.2 V and the 50 ns minimum off-time has passed; comparator: 10 ns filter and 20 ns delay (estimates);
  - switches 0.725 ohm (high side) and 0.34 ohm (low side), 150 pF on the switch node (estimate); the high side
    turns on in three stages over `t_edge` (about 5 ns from 10 to 90 %), and at turn-off the inductor current
    carries the switch node down before the low side closes, as in the real part;
  - L1 33 uH, 0.16 ohm, 5 pF across it (from its 12 MHz self-resonance, estimate);
  - type-3 ripple network as built: R6 100k from SW, C7 3.3 nF to +5V where C7 really taps it, C8 100 nF to FB;
    divider R1/R2 where R1 really taps +5V.
Rail model: the +5V net from extract.py (every track and via as R and L, capacitance to the plane), with each
capacitor (derated for its DC bias, with ESR and ESL) and each load on the pad where it really is.
Loads: PS1 0.19 A, PS2 0.115 A, the Pico 0.08 A through D3 (0.30 V + 0.25 ohm when conducting) with C10 behind it.

Cases: "ideal" (all of +5V one node: what a netlist-level simulation assumes), "routed" (this board), "fixed"
(C4 and C5 moved to L1's pad, the rest as routed), "rework" (routed, plus one 22 uF at D3's +5V pad, for the boards
already built).
"""
from __future__ import annotations

import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from extract import extract  # noqa: E402
from kicad_board import Board  # noqa: E402
from mna import Circuit  # noqa: E402

P = dict(vin=24.0, vref=1.2, ron_k=31.6, toff_min=50e-9, r_hs=0.725, r_ls=0.34, c_sw=150e-12,
         l1=33e-6, dcr=0.16, cp=5e-12, rcp=50.0,
         r6=100e3, c7=3.3e-9, c8=100e-9, r1=31.6e3, r2=10e3, c_fb=5e-12, cx_sw_fb=0.0,
         # capacitors as they behave at 5 V bias: (farads, ESR ohm, ESL henry incl. the via to the plane)
         c22=(13e-6, 0.004, 1.2e-9), c10=(6.0e-6, 0.005, 1.0e-9),
         i_ps1=0.19, i_ps2=0.115, i_pico=0.08, d_vf=0.30, d_r=0.25,
         cmp_tau=10e-9, cmp_delay=20e-9, dt=1e-9, t_edge=6e-9, method="bdf2")

PORTS = ["L1.2", "C7.2", "R1.1", "D3.2", "C33.1", "PS2.2", "C18.1", "PS1.2", "C4.1", "C5.1"]


def build(case, ex, p):
    c = Circuit()
    node = {}
    if case == "ideal" or ex is None:
        for q in PORTS:
            node[q] = "v5"
    else:
        for q in PORTS:
            node[q] = ex["pads"][q]
        cap = {}
        for i, b in enumerate(ex["branches"]):
            c.L(b["a"], b["b"], max(b["l_h"], 1e-12), r=max(b["r_ohm"], 1e-6))
            for nd in (b["a"], b["b"]):
                cap[nd] = cap.get(nd, 0.0) + b["c_f"] / 2
        for nd, cv in cap.items():
            if cv > 0:
                c.C(nd, "0", cv)
    c.V("vin", "0", p["vin"], name="vin")
    c.R("vin", "sw", p["r_hs"], switch="hs")
    c.R("vin", "sw", 40.0, switch="hs_a")                    # the high side part-way on: 40 ohm, then 8 ohm
    c.R("vin", "sw", 8.0, switch="hs_b")
    c.R("sw", "0", p["r_ls"], switch="ls")
    c.C("sw", "0", p["c_sw"])
    kL = c.L("sw", node["L1.2"], p["l1"], r=p["dcr"])
    c.R("sw", "_cp", p["rcp"])
    c.C("_cp", node["L1.2"], p["cp"])
    # output capacitors
    c22, c10 = p["c22"], p["c10"]
    if case == "fixed":
        c.L(node["L1.2"], "cout", 1.0e-9, r=0.0015)          # 3 mm of 0.8 mm track to the pair
        c.C("cout", "0", 2 * c22[0], esr=c22[1] / 2, esl=c22[2] / 2)
    else:
        c.C(node["C4.1"], "0", c22[0], esr=c22[1], esl=c22[2])
        c.C(node["C5.1"], "0", c22[0], esr=c22[1], esl=c22[2])
    if case == "rework":
        c.C(node["D3.2"], "0", c22[0], esr=c22[1], esl=2.0e-9)
    if case.startswith("rework_L1"):                         # a capacitor soldered right at L1's pad to nearby ground
        c.C(node["L1.2"], "0", c22[0], esr=c22[1], esl=2.5e-9)
    c.C(node["C33.1"], "0", c10[0], esr=c10[1], esl=c10[2])
    c.C(node["C18.1"], "0", c10[0], esr=c10[1], esl=c10[2])
    # loads
    c.I(node["PS2.2"], "0", p["i_ps2"])
    c.I(node["PS1.2"], "0", p["i_ps1"])
    c.I(node["PS1.2"], "0", p.get("i_step", 0.0), switch="step")
    c.R(node["D3.2"], "vsys", p["d_r"], switch="d3", i_on=-p["d_vf"] / p["d_r"])
    c.C("vsys", "0", c10[0], esr=c10[1], esl=c10[2])
    c.I("vsys", "0", p["i_pico"])
    # feedback and ripple injection
    c.R("sw", "rr", p["r6"])
    c.C("rr", node["C7.2"], p["c7"])
    c.C("rr", "fb", p["c8"])
    c.R(node["R1.1"], "fb", p["r1"])
    c.R("fb", "0", p["r2"])
    c.C("fb", "0", p["c_fb"])
    if p["cx_sw_fb"] > 0:
        c.C("sw", "fb", p["cx_sw_fb"])
    return c, node, kL


def run(case, ex, p=None, t_settle=2.5e-3, t_meas=1.0e-3, step_at=None, keep=None):
    p = dict(P, **(p or {}))
    c, node, kL = build(case, ex, p)
    dt = p["dt"]
    sim = c.build(dt, p["method"])
    t_on = p["ron_k"] / (2500.0 * p["vin"]) * 1e-3              # RON[kohm] / (2500 * VIN[V]) in ms
    iload = p["i_ps1"] + p["i_ps2"] + p["i_pico"]
    # start near the operating point: high side on with a source that gives about 5.05 V out
    x = sim.dc({"hs": True, "ls": False, "d3": True, "step": False},
               vscale={"vin": 5.05 + iload * (p["r_hs"] + p["dcr"] + 0.1)})
    xp = x.copy()
    n_total = int(round((t_settle + t_meas) / dt))
    n_settle = int(round(t_settle / dt))
    ifb, isw = sim.idx("fb"), sim.idx("sw")
    watch = {q: sim.idx(node[q]) for q in ("L1.2", "C33.1", "PS2.2", "PS1.2", "C4.1", "R1.1", "C7.2")}
    watch["VSYS"] = sim.idx("vsys")
    watch["FB"] = ifb
    watch["SW"] = isw
    ia, ib = sim.idx(node["D3.2"]), sim.idx("vsys")
    names = list(watch)
    cols = np.array([watch[k] for k in names])
    nm = n_total - n_settle
    rec = np.empty((nm, len(cols)), dtype=np.float32)
    il = np.empty(nm, dtype=np.float32)
    # phase: 0 low side on (off-time), 1..3 high side turning on, 4 high side on, 5 dead time after turn-off
    phase, cnt, d3, stepped = 0, 10 ** 6, True, False
    fbf = p["vref"] + 0.01
    delay_n = max(1, int(round(p["cmp_delay"] / dt)))
    pending = -1
    starts = []
    a = dt / p["cmp_tau"]
    n_on, n_offmin = int(round(t_on / dt)), int(round(p["toff_min"] / dt))
    n_stage = max(1, int(round(p["t_edge"] / 2 / dt)))
    n_dead_max = int(round(30e-9 / dt))
    SW = {0: dict(hs=False, hs_a=False, hs_b=False, ls=True), 1: dict(hs=False, hs_a=True, hs_b=False, ls=False),
          2: dict(hs=False, hs_a=True, hs_b=True, ls=False), 4: dict(hs=True, hs_a=True, hs_b=True, ls=False),
          5: dict(hs=False, hs_a=False, hs_b=False, ls=False)}
    state = dict(SW[0], d3=True, step=False)
    A1, A2, B = sim.mats(state)
    step_n = None if step_at is None else int(round(step_at / dt))
    for n in range(n_total):
        x, xp = A1 @ x + A2 @ xp + B, x
        cnt += 1
        fbf += (x[ifb] - fbf) * a
        change = False
        if phase == 0:
            if pending >= 0:
                pending -= 1
                if pending < 0:
                    phase, cnt, change = 1, 0, True          # the on-time is counted from here
                    if n >= n_settle:
                        starts.append(n)
            elif cnt >= n_offmin and fbf < p["vref"]:
                pending = delay_n
        elif phase == 1:
            if cnt >= n_stage:
                phase, change = 2, True
        elif phase == 2:
            if cnt >= 2 * n_stage:
                phase, change = 4, True
        elif phase == 4:
            if cnt >= n_on:
                phase, cnt, change = 5, 0, True
        elif phase == 5:
            if x[isw] <= 0.0 or cnt >= n_dead_max:
                phase, cnt, change = 0, 0, True
        # the diode: conducting while its current is forward, off until the voltage across it reaches its drop
        vd = x[ia] - x[ib]
        if d3:
            if vd < p["d_vf"]:
                d3, change = False, True
        elif vd > p["d_vf"] + 0.002:
            d3, change = True, True
        if step_n is not None and n == step_n:
            stepped, change = True, True
        if change:
            state = dict(SW[phase], d3=d3, step=stepped)
            A1, A2, B = sim.mats(state)
        if n >= n_settle:
            rec[n - n_settle] = x[cols]
            il[n - n_settle] = x[sim.N + kL]
    out = dict(case=case, t_on_ns=t_on * 1e9, loads_A=iload)
    # ripple: as it is, and through a 25 ns moving average (what a 20 MHz-limited scope shows)
    k = max(1, int(round(25e-9 / dt)))
    ker = np.ones(k) / k
    for j, name in enumerate(names):
        v = rec[:, j].astype(float)
        vs = np.convolve(v, ker, mode="valid")
        out[name] = dict(mean=float(v.mean()), pp_mV=float((v.max() - v.min()) * 1e3), pp_20MHz_mV=float((vs.max() - vs.min()) * 1e3),
                         min=float(v.min()), max=float(v.max()))
    st = np.array(starts, dtype=float) * dt
    if len(st) > 3:
        per = np.diff(st)
        med = float(np.median(per))
        out["switching"] = dict(f_kHz=1e-3 / float(per.mean()), period_ns=med * 1e9, jitter_pct=float(per.std() / per.mean() * 100),
                                short_periods=int((per < 0.6 * med).sum()), long_periods=int((per > 1.6 * med).sum()),
                                min_period_ns=float(per.min() * 1e9), max_period_ns=float(per.max() * 1e9), n=int(len(per)))
    out["il"] = dict(mean=float(il.mean()), pp_A=float(il.max() - il.min()))
    if keep:
        n0 = max(0, nm - int(round(keep / dt)))
        out["wave"] = dict(dt=dt, names=names, v=rec[n0:].T.tolist(), il=il[n0:].tolist())
    return out


def step_response(case, ex, p=None, di=0.15, t_settle=1.5e-3):
    """A load step of `di` at PS1 (its isolated side picking up load): how far each point dips and how it recovers."""
    p = dict(P, **(p or {}), i_step=di)
    r = run(case, ex, p, t_settle=t_settle, t_meas=0.9e-3, step_at=t_settle + 0.3e-3, keep=0.9e-3)
    w = r.pop("wave")
    dt = w["dt"]
    k = max(1, int(round(25e-9 / dt)))
    n_step = int(round(0.3e-3 / dt))
    out = dict(case=case, di_A=di, switching=r.get("switching"))
    for name, v in zip(w["names"], w["v"]):
        if name == "SW":
            continue
        v = np.convolve(np.array(v), np.ones(k) / k, mode="valid")
        before = v[: n_step - k]
        after = v[n_step:]
        out[name] = dict(before=float(before.mean()), dip_mV=float((before.mean() - after.min()) * 1e3),
                         over_mV=float((after.max() - before.mean()) * 1e3), settled=float(after[-int(100e-6 / dt):].mean()))
    return out


def row(tag, r):
    s = r.get("switching", {})
    return (f"| {tag} | {r['L1.2']['mean']:.3f} | {r['L1.2']['pp_20MHz_mV']:.0f} | {r['L1.2']['pp_mV']:.0f} | {r['PS2.2']['mean']:.3f} | "
            f"{r['PS2.2']['pp_20MHz_mV']:.1f} | {r['PS1.2']['mean']:.3f} | {r['PS1.2']['pp_20MHz_mV']:.1f} | {r['VSYS']['mean']:.3f} | "
            f"{r['VSYS']['pp_20MHz_mV']:.1f} | {r['FB']['pp_20MHz_mV']:.0f} | {r['FB']['pp_mV']:.0f} | {s.get('f_kHz', 0):.0f} | "
            f"{s.get('jitter_pct', 0):.2f} | {s.get('short_periods', 0)} / {s.get('long_periods', 0)} |")


HEAD = ("| Case | L1 pad, V | ripple, mV | with edges, mV | PS2 pin, V | ripple, mV | PS1 pin, V | ripple, mV | VSYS, V | ripple, mV | "
        "FB ripple, mV | FB with edges, mV | f, kHz | period jitter, % | short / long periods |\n|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|")


def main():
    board_path, out_path = sys.argv[1], sys.argv[2]
    quick = "--quick" in sys.argv
    full = "--sweep" in sys.argv
    ts, tm = (0.8e-3, 0.4e-3) if quick else (2.5e-3, 1.0e-3)
    res = dict(board=os.path.basename(board_path), params={k: v for k, v in P.items()}, cases={}, steps={})
    lines = [HEAD]
    exs = {}
    for planes, key in ((["In1.Cu"], "hiL"), (None, "loL")):
        exs[key] = extract(Board.load(board_path, planes=planes), "+5V")
    res["copper"] = {k: dict(total_len_mm=e["total_len_mm"], r_ohm=sum(b["r_ohm"] for b in e["branches"]),
                             l_nH=sum(b["l_h"] for b in e["branches"]) * 1e9) for k, e in exs.items()}
    todo = [("ideal: +5V as one node", "ideal", "hiL", {}),
            ("as routed", "routed", "hiL", {}),
            ("as routed, every pour a return plane", "routed", "loL", {}),
            ("C4, C5 at L1's pad", "fixed", "hiL", {}),
            ("as routed + 22 uF at D3's +5V pad", "rework", "hiL", {}),
            ("as routed + 22 uF at L1's pad", "rework_L1", "hiL", {})]
    if full:
        todo += [("as routed, 0.5 ns step", "routed", "hiL", dict(dt=0.5e-9)),
                 ("as routed, backward Euler", "routed", "hiL", dict(method="be")),
                 ("as routed, fast comparator (2 ns, 5 ns)", "routed", "hiL", dict(cmp_tau=2e-9, cmp_delay=5e-9)),
                 ("as routed, L1 with 15 pF across it", "routed", "hiL", dict(cp=15e-12)),
                 ("as routed, 2 ns switch edge", "routed", "hiL", dict(t_edge=2e-9)),
                 ("as routed, 0.3 pF from SW to FB", "routed", "hiL", dict(cx_sw_fb=0.3e-12)),
                 ("as routed, fast comparator + 15 pF + 2 ns edge + 0.3 pF", "routed", "hiL",
                  dict(cmp_tau=2e-9, cmp_delay=5e-9, cp=15e-12, t_edge=2e-9, cx_sw_fb=0.3e-12)),
                 ("as routed, 20 V in", "routed", "hiL", dict(vin=20.0)),
                 ("as routed, 28 V in", "routed", "hiL", dict(vin=28.0)),
                 ("as routed, capacitors at 60 % (cold, aged)", "routed", "hiL", dict(c22=(8e-6, 0.004, 1.2e-9), c10=(3.6e-6, 0.005, 1.0e-9))),
                 ("as routed, loads x 1.5", "routed", "hiL", dict(i_ps1=0.285, i_ps2=0.17, i_pico=0.12)),
                 ("C4, C5 at L1's pad, fast comparator + 15 pF + 2 ns edge + 0.3 pF", "fixed", "hiL",
                  dict(cmp_tau=2e-9, cmp_delay=5e-9, cp=15e-12, t_edge=2e-9, cx_sw_fb=0.3e-12))]
    for tag, case, key, pp in todo:
        r = run(case, exs[key], pp, t_settle=ts, t_meas=tm)
        res["cases"][tag] = dict(r, planes=key, changed=pp)
        lines.append(row(tag, r))
        print(lines[-1], flush=True)
    for tag, case in (("ideal", "ideal"), ("as routed", "routed"), ("C4, C5 at L1's pad", "fixed"), ("as routed + 22 uF at D3's +5V pad", "rework")):
        r = step_response(case, exs["hiL"], t_settle=ts)
        res["steps"][tag] = r
        print("step", tag, {k: (round(v["dip_mV"], 1), round(v["over_mV"], 1), round(v["settled"], 3)) for k, v in r.items() if isinstance(v, dict) and "dip_mV" in v},
              r["switching"], flush=True)
    res["table_md"] = "\n".join(lines)
    json.dump(res, open(out_path, "w"), indent=1)


if __name__ == "__main__":
    main()
