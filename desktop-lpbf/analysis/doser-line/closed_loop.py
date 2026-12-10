"""Closing the loop on each line's mass with the load cell (issue #347, extension E3): an 11 mm FT-1T3 build at 40 um
(275 layers, 681 mg a line at D 1.3), the line tube's mg/rev drifting as the reservoir empties, the load cell weighing
the doser before and after every line, and the next line's revolutions trimmed from what the last ones gave.

Assumed (not measured; the bench test in doser-line.md §6 measures them):
  * mg/rev falls 10 % from a full to an empty reservoir (head pressure) and comes back at the refill at layer 145,
    plus a slow +-4 % wander (humidity, packing) and a per-revolution scatter of 10 % (CV), independent from turn to
    turn (the DEM's L2 gives ~2-3 % once steady, so this is pessimistic): so 5.2 turns a line scatter 4.4 %;
  * the load cell's before-and-after difference has sigma 6.7 mg (10 readings each side, line_budget.py);
  * the first line runs on the bench calibration (131 mg/rev at 120 rpm, the DEM's L2) with a 5 % error.
Controllers: open loop (the calibration, never updated), and a loss-in-weight estimate of mg/rev updated after every
line, q <- q + g (measured mg/rev - q), with g 0.3; and a cumulative-mass variant that also returns any shortfall
in the next line.

    /tmp/venv/bin/python desktop-lpbf/analysis/doser-line/closed_loop.py
Writes out/closed_loop.json and out/closed_loop.png.
"""
import json
import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")

N_LAYERS = 275
TARGET = 681.0             # mg a line (FT-1T3, 40 um, D 1.3)
NEED = 524.0               # mg a layer, steady (D 1.0)
Q_CAL = 131.0              # mg/rev at 120 rpm, bench calibration (the DEM's L2, once steady)
CAL_ERR = 0.05
CV_REV = 0.10
SIG_LC = 6.7               # mg
GAIN = 0.3
REFILL = 145


def true_q(k, rng_wander):
    fill = (k % REFILL) / REFILL                       # 0 full -> 1 empty
    return Q_CAL * (1 - 0.10 * fill) * (1 + rng_wander[k])


def simulate(mode, seed):
    rng = np.random.default_rng(seed)
    wander = 0.04 * np.sin(2 * np.pi * np.arange(N_LAYERS) / 190.0 + rng.uniform(0, 2 * np.pi))
    q_hat = Q_CAL * (1 + CAL_ERR * rng.choice([-1, 1]))
    owe = 0.0
    doses, meas = [], []
    for k in range(N_LAYERS):
        want = TARGET + (owe if mode == "cumulative" else 0.0)
        n_rev = want / q_hat
        n_full = int(np.floor(n_rev))
        q_k = true_q(k, wander)
        per_rev = q_k * (1 + CV_REV * rng.standard_normal(n_full + 1))
        m = per_rev[:n_full].sum() + per_rev[n_full] * (n_rev - n_full)
        y = m + SIG_LC * rng.standard_normal()
        doses.append(m)
        meas.append(y)
        if mode in ("loop", "cumulative"):
            q_hat = q_hat + GAIN * (y / n_rev - q_hat)
        if mode == "cumulative":
            owe = float(np.clip(want - y, -0.2 * TARGET, 0.2 * TARGET))
    return np.array(doses)


def main():
    os.makedirs(OUT, exist_ok=True)
    res = {}
    traces = {}
    for mode in ("open", "loop", "cumulative"):
        D = np.array([simulate(mode, s) for s in range(200)])
        err = D / TARGET - 1
        res[mode] = dict(rms_error_pct=float(100 * np.sqrt(np.mean(err ** 2))),
                         p01_dose_over_need=float(np.percentile(D, 0.1) / NEED),
                         worst_dose_over_need=float(D.min() / NEED),
                         build_powder_g=float(D.sum(axis=1).mean() / 1e3),
                         cv_layer_to_layer_pct=float(100 * np.mean(D.std(axis=1) / D.mean(axis=1))))
        traces[mode] = D[0]
    res["assumptions"] = dict(n_layers=N_LAYERS, target_mg=TARGET, need_mg=NEED, q_cal=Q_CAL, cal_err=CAL_ERR,
                              cv_rev=CV_REV, sigma_lc_mg=SIG_LC, gain=GAIN, refill_layer=REFILL,
                              fill_drift=-0.10, wander=0.04)
    json.dump(res, open(os.path.join(OUT, "closed_loop.json"), "w"), indent=1)
    print(json.dumps({k: v for k, v in res.items() if k != "assumptions"}, indent=1))

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(9, 3.6))
    colors = {"open": "#B0B0B0", "loop": "#4C78A8", "cumulative": "#F58518"}
    labels = {"open": "open loop (bench calibration)", "loop": "mg/rev updated after each line",
              "cumulative": "updated, and any shortfall added to the next line"}
    for mode, D in traces.items():
        ax.plot(np.arange(N_LAYERS), D, lw=0.9, color=colors[mode], label=f"{labels[mode]}: "
                f"RMS {res[mode]['rms_error_pct']:.1f} %")
    ax.axhline(TARGET, color="k", lw=0.7, ls="--")
    ax.axhline(NEED, color="#D62728", lw=0.7, ls=":")
    ax.text(N_LAYERS - 3, NEED + 5, "steady need (D 1.0)", color="#D62728", fontsize=8, ha="right")
    ax.axvline(REFILL, color="0.6", lw=0.7)
    ax.text(REFILL + 2, TARGET * 1.08, "refill", fontsize=8, color="0.4")
    ax.set_xlabel("layer")
    ax.set_ylabel("powder in the line (mg)")
    ax.set_ylim(NEED * 0.9, TARGET * 1.32)
    ax.legend(fontsize=8, loc="upper left", frameon=False, ncol=2)
    ax.grid(alpha=0.3)
    ax.set_title("FT-1T3, 40 µm, 11 mm build: each line weighed on the doser's load cell (one seed)", fontsize=10)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "closed_loop.png"), dpi=140)


if __name__ == "__main__":
    main()
