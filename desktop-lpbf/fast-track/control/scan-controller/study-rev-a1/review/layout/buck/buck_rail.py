#!/usr/bin/env python3
"""A behavioral model of the LM5164 buck on the scan controller's 5 V rail as it is routed, against the same buck
with its output capacitors at the inductor.

    python3 buck_rail.py [out dir]        (needs ngspice with the XSPICE code models)

What is modeled: constant on-time control as the data sheet describes it (on-time = RON / (2.5 x VIN), a new on-time
when FB falls below 1.2 V and the minimum off-time has passed), the two internal switches as resistors, L1, the type-3
ripple network (R6, C7, C8), the divider (R1, R2), and the 5 V rail as a ladder of track resistance and inductance
with each capacitor at its real distance from L1 (rail_path.py) and derated for 5 V bias (Samsung's curves, from
review/2026-12-23/bom/samsung_dc_bias.json). The Pico's supply branch is in: D3 (a Schottky diode, 9 mm from L1) feeds
VSYS, where C10 (10 uF) sits, so C10 filters the rail through the diode's dynamic resistance; the "no_d3" case leaves
that branch out to show how much it helps. What is not modeled: the IC's internal delays, current limit, light-load
mode, the capacitors on the Pico module itself, the DC-DC modules' own input ripple, and temperature. So the numbers
are a model, to be checked with a scope.
"""
import json
import pathlib
import re
import subprocess
import sys

OUT = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "/tmp/buck")
OUT.mkdir(parents=True, exist_ok=True)

VIN, VREF, RON_K = 24.0, 1.2, 31.6
TON = RON_K / (2.5 * VIN) * 1e-6          # s; data sheet: t_ON (us) = RON (kohm) / (2.5 x VIN (V))
TOFF_MIN = 50e-9                          # s; data sheet minimum off-time
R_OUT, R_IN = 1.23e-3, 2.46e-3            # ohm per mm of 0.4 mm track: 35 um outer, 17.5 um inner copper
L_OUT, L_IN = 0.30e-9, 0.45e-9            # H per mm: 0.4 mm track 0.21 mm over a plane (about 50 ohm), inner estimate
C10, C22 = 10e-6 * (1 - 0.503), 22e-6 * (1 - 0.38)   # at 5 V bias: CL21A106KAYNNN, CL31A226KAHNNN

# rail segments as routed (mm on outer layer, mm on inner layer), from rail_path.py on round 2
SEG = {"L1_to_C33": (55.2, 7.2), "C33_to_C18": (43.9, 0.0), "C18_to_C4C5": (8.2, 58.4)}
LOADS = {"vsys": 0.12, "n33": 0.10, "n18": 0.22, "n4": 0.01}   # A: Pico (through D3), PS2, PS1, U2 idle (estimates)
D_SCHOTTKY = ".model dsch d(is=31.7u rs=0.051 n=1.373 cjo=110p m=0.35 eg=0.69 xti=2 bv=40)"   # a 1N5819-class diode


def rl(mm):
    return mm[0] * R_OUT + mm[1] * R_IN, mm[0] * L_OUT + mm[1] * L_IN


def deck(case, scale=1.0, loads=LOADS):
    """case 'as_routed': capacitors where they are. 'caps_at_l1': C4 and C5 moved to L1's output pad.
    'no_d3': as routed, with the Pico's load taken straight from the rail and C10 left out."""
    lines = [f"* LM5164 5 V rail, {case}",
             f"Vin vin 0 {VIN}", "Rvin vin vinx 0.05", "Cin vinx 0 1.7u",
             ".model swhs sw(vt=0.5 vh=0.05 ron=0.725 roff=1meg)", ".model swls sw(vt=0.5 vh=0.05 ron=0.34 roff=1meg)",
             "Shs vinx sw gate 0 swhs", "Sls sw 0 ngate 0 swls",
             "L1 sw l1x 33u", "Rl1 l1x vo1 0.15",
             "R1 vo1 fb 31.6k", "R2 fb 0 10k", "R6 sw rr 100k", "C7 rr vo1 3.3n", "C8 rr fb 100n",
             # modulator: trig rises when FB < 1.2 V and the minimum off-time has passed
             "Bcmp cmp 0 V = (V(fb) < 1.2) ? 1 : 0",
             "Bnr nr 0 V = 1 - V(gate)", f"Rrd nr ready 1k", f"Crd ready 0 {TOFF_MIN / 0.693 / 1e3:.4g}",
             "Btrig trig 0 V = V(cmp) * ((V(ready) > 0.5) ? 1 : 0)",
             "Vcn cn 0 0", "Vclr clr 0 0",
             "Aos trig cn clr gate os",
             f".model os oneshot(cntl_array=[-1 1] pw_array=[{TON:.4g} {TON:.4g}] clk_trig=0.5 pos_edge_trig=true "
             "out_low=0 out_high=1 rise_time=4n fall_time=4n rise_delay=1n fall_delay=1n retrig=false)",
             "Bng ngate 0 V = 1 - V(gate)"]
    r1, l1 = rl(SEG["L1_to_C33"]); r2, l2 = rl(SEG["C33_to_C18"]); r3, l3 = rl(SEG["C18_to_C4C5"])
    r1, l1, r2, l2, r3, l3 = (v * scale for v in (r1, l1, r2, l2, r3, l3))
    lines += [f"Rt1 vo1 t1 {r1:.5g}", f"Lt1 t1 n33 {l1:.5g}", f"Rt2 n33 t2 {r2:.5g}", f"Lt2 t2 n18 {l2:.5g}",
              f"Rt3 n18 t3 {r3:.5g}", f"Lt3 t3 n4 {l3:.5g}"]

    def cap(name, node, c):
        return [f"R{name} {node} {name}a 0.005", f"L{name} {name}a {name}b 1.2n", f"C{name} {name}b 0 {c:.4g} ic=5"]

    lines += cap("c33", "n33", C10) + cap("c18", "n18", C10)
    far = "vo1" if case == "caps_at_l1" else "n4"
    lines += cap("c4", far, C22) + cap("c5", far, C22)
    lines += ["Rn4 n4 0 1meg"]
    if case == "no_d3":
        lines += ["Rvs vo1 vsys 1m"]
    else:
        lines += [D_SCHOTTKY, "D3 vo1 vsys dsch"] + cap("c10", "vsys", C10)
        lines[-1] = lines[-1].replace("ic=5", "ic=4.7")
    for node, amp in loads.items():
        lines.append(f"I{node} {node} 0 {amp}")
    lines += [".ic v(vo1)=5 v(n33)=5 v(n18)=5 v(n4)=5 v(fb)=1.2 v(rr)=5 v(gate)=0" + ("" if case == "no_d3" else " v(vsys)=4.7"),
              ".options method=gear reltol=1e-4 abstol=1e-9 vntol=1e-6",
              ".tran 2n 2.6m 2.0m 5n uic",
              ".control", "run",
              f"wrdata {OUT}/{case}_{scale:g}.txt v(vo1) v(n33) v(n18) v(n4) v(sw) i(L1) v(fb) v(gate) v(vsys)",
              ".endc", ".end"]
    return "\n".join(lines) + "\n"


def run(case, scale=1.0, loads=LOADS):
    f = OUT / f"{case}_{scale:g}.cir"
    f.write_text(deck(case, scale, loads))
    r = subprocess.run(["ngspice", "-b", str(f)], capture_output=True, text=True, timeout=1800)
    if r.returncode != 0 or not (OUT / f"{case}_{scale:g}.txt").exists():
        print(r.stdout[-1500:], r.stderr[-1500:])
        raise SystemExit("ngspice failed")
    import numpy as np
    d = np.loadtxt(OUT / f"{case}_{scale:g}.txt")
    t = d[:, 0]
    cols = {"vo1": d[:, 1], "n33": d[:, 3], "n18": d[:, 5], "n4": d[:, 7], "sw": d[:, 9], "il": d[:, 11], "fb": d[:, 13], "gate": d[:, 15], "vsys": d[:, 17]}
    g = cols["gate"] > 0.5
    rises = t[1:][(~g[:-1]) & g[1:]]
    per = np.diff(rises)
    res = {"case": case, "track_scale": scale, "t_on_ns": round(TON * 1e9, 1),
           "f_sw_kHz": round(1e-3 / per.mean(), 1) if len(per) else None,
           "period_ns_min_mean_max": [round(per.min() * 1e9, 1), round(per.mean() * 1e9, 1), round(per.max() * 1e9, 1)] if len(per) else None,
           "period_jitter_pct": round(100 * per.std() / per.mean(), 2) if len(per) else None,
           "pulses": int(len(rises)), "il_pp_A": round(float(cols["il"].max() - cols["il"].min()), 3)}
    # ripple on a uniform 1 ns grid, 0.2 to 99.8 percentile, so that the one-step numerical glitch the ideal switches
    # leave at each edge (under 0.1 ns wide) is not counted
    tu = np.arange(t[0], t[-1], 1e-9)
    for k in ("vo1", "n33", "n18", "n4", "vsys"):
        v = np.interp(tu, t, cols[k])
        lo, hi = np.percentile(v, [0.2, 99.8])
        res[k] = {"mean_V": round(float(v.mean()), 4), "ripple_pp_mV": round(float((hi - lo) * 1e3), 1)}
    return res, t, cols


if __name__ == "__main__":
    import numpy as np
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    results = []
    fig, axes = plt.subplots(2, 1, figsize=(9, 6.5), sharex=True)
    for ax, case, title in ((axes[0], "as_routed", "As routed (rev A and round 2): first capacitor on the rail 62 mm from L1, C4 and C5 173 mm away; C10 behind D3"),
                            (axes[1], "caps_at_l1", "Same circuit with C4 and C5 at L1's output pad")):
        res, t, c = run(case)
        results.append(res)
        m = t > t[-1] - 12e-6
        for k, lab, col in (("vo1", "at L1's output (FB sense point)", "#c83434"), ("n33", "at C33 / PS2 input", "#c2a000"),
                            ("n18", "at C18 / PS1 input", "#3465a4"), ("n4", "at C4, C5, TP2", "#4e9a06")):
            tu = np.arange(t[m][0], t[m][-1], 2e-9)
            ax.plot((tu - tu[0]) * 1e6, (np.interp(tu, t, c[k]) - 5.0) * 1e3, label=lab, color=col, lw=1.3)
        ax.set_ylabel("5 V rail minus 5.000 V (mV)")
        lo = min(np.percentile(c[k][m], 1) for k in ("vo1", "n33", "n18", "n4")); hi = max(np.percentile(c[k][m], 99) for k in ("vo1", "n33", "n18", "n4"))
        ax.set_ylim((lo - 5.0) * 1e3 - 15, (hi - 5.0) * 1e3 + 25)
        ax.set_title(title + f"\nripple at L1 {res['vo1']['ripple_pp_mV']} mV p-p, switching {res['f_sw_kHz']} kHz", fontsize=9)
        ax.grid(alpha=0.3)
        ax.legend(fontsize=7, ncol=2, loc="upper right")
    axes[1].set_xlabel("time (µs)")
    fig.suptitle("Model: LM5164 output ripple along the 5 V rail, 24 V in, 0.45 A load", fontsize=10)
    fig.tight_layout()
    fig.savefig(OUT / "buck_rail.png", dpi=140)
    # sensitivity: the Pico branch left out, track parasitics x0.5 and x2, and a light and a heavy load
    res, _, _ = run("no_d3")
    results.append(res)
    for scale in (0.5, 2.0):
        res, _, _ = run("as_routed", scale)
        results.append(res)
    for name, k in (("load 0.25 A", 0.556), ("load 0.8 A", 1.78)):
        res, _, _ = run("as_routed", 1.0, {n: a * k for n, a in LOADS.items()})
        res["case"] = "as_routed " + name
        results.append(res)
    json.dump({"inputs": {"VIN": VIN, "TON_ns": TON * 1e9, "TOFF_MIN_ns": TOFF_MIN * 1e9, "C10_eff_uF": C10 * 1e6, "C22_eff_uF": C22 * 1e6,
                          "segments_mm_outer_inner": SEG, "segments_R_ohm_L_nH": {k: [round(rl(v)[0], 4), round(rl(v)[1] * 1e9, 1)] for k, v in SEG.items()},
                          "loads_A": LOADS}, "results": results}, open(OUT / "buck_rail.json", "w"), indent=1)
    for r in results:
        print(json.dumps(r))
