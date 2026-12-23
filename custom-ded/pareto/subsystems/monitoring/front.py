"""Small Pareto front for CuDED-1's monitoring and height control (issue 522).

    python3 drift.py && python3 build_options.py && python3 front.py     # < 15 s

Reads options.csv and scores every option on four objectives, all minimized:
- cost_expected (USD, as installed) and lead_weeks_expected (order to arrival), from options.csv;
- hold_mm: the 95th percentile of the largest standoff error from the powder focus over an 80-layer wall
  (drift.py), capped at 5 mm (past 2 mm the wall has failed and the number only says it ran away);
- risk = 1 - (1 - p_fail_80) (1 - cu_risk) (1 - integration risk) (1 - env_risk) (1 - quote risk) (1 - port risk):
  p_fail_80 from drift.py; cu_risk (copper's low emissivity and high reflectivity at 1,080 nm for optical sensors),
  env_risk (spatter, powder and heat at the sensor) and the rest are estimates: integration risk is
  integration hours / 400 capped at 0.25, quote risk 0.10 for quote-only items, port risk 0.10 when the option needs
  a camera port the chosen head may not have.
Hard gates: the safety gate (nothing in the beam path that breaks the Class 1 enclosure; a camera or detector sees
the process only through a filter that blocks 1,080 nm: safety_pass starts with "yes"), CB 154 power (every option
draws a few watts from the controls supply, so all pass), and fit with CuDED-1 (closed loops sold only with whole
machines fail).
Pick: the cheapest gated option on the front that holds the standoff within 1.0 mm (the stream-gas study's +-1 mm)
with risk at most 0.35. Writes out/front.csv and out/front.png.
"""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
HOLD_MAX, RISK_MAX = 1.0, 0.35

INK, INK2, GRID, AXIS = "#191919", "#666666", "#e7e7e7", "#c2c2c2"
FRONT, PICK, OTHER = "#257de0", "#f47230", "#b0b0b0"


def score(df):
    rows = []
    for _, r in df.iterrows():
        m = json.loads(r.function_metrics)
        hold = m.get("hold_mm_80")
        p80 = m.get("p_fail_80")
        ih = m.get("integration_h") or 0
        port = 0.10 if "needs=head_camera_port" in str(r.compat) else 0.0
        quote = 0.10 if m.get("quote_only") else 0.0
        risk = None
        if p80 is not None:
            risk = 1 - (1 - p80) * (1 - m.get("cu_risk", 0)) * (1 - min(0.25, ih / 400)) \
                * (1 - m.get("env_risk", 0)) * (1 - quote) * (1 - port)
        gates = []
        if not str(r.safety_pass).startswith("yes"):
            gates.append("safety")
        if r.wall_kw > 0.05:
            gates.append("power")
        if "oem_only" in str(r.compat):
            gates.append("fit")
        rows.append(dict(option_id=r.option_id, label=r.label, cost_expected=r.cost_expected,
                         cost_low=r.cost_low, cost_high=r.cost_high, lead_weeks_expected=r.lead_weeks_expected,
                         hold_mm=None if hold is None else min(5.0, hold), p_fail_40=m.get("p_fail_40"),
                         p_fail_80=p80, integration_h=ih, risk=None if risk is None else round(risk, 3),
                         measures=m.get("measures"), control=m.get("control"),
                         gate="pass" if not gates else "fail: " + ", ".join(gates), status=r.status))
    return pd.DataFrame(rows)


def pareto(s):
    ok = s[s.gate == "pass"].copy()
    key = np.c_[ok.cost_expected.round(-1), (ok.lead_weeks_expected * 2).round() / 2,
                (ok.hold_mm / 0.05).round() * 0.05, ok.risk.round(2)]
    front = []
    for i in range(len(ok)):
        dom = np.all(key <= key[i], axis=1) & np.any(key < key[i], axis=1)
        front.append(not dom.any())
    ok["on_front"] = front
    s = s.merge(ok[["option_id", "on_front"]], on="option_id", how="left")
    s["on_front"] = s.on_front.fillna(False).astype(bool)
    return s


def main():
    OUT.mkdir(exist_ok=True)
    s = pareto(score(pd.read_csv(HERE / "options.csv")))
    cand = s[s.on_front & (s.hold_mm <= HOLD_MAX) & (s.risk <= RISK_MAX)].sort_values("cost_expected")
    pick = cand.option_id.iloc[0] if len(cand) else None
    s["pick"] = s.option_id == pick
    s.sort_values(["gate", "on_front", "cost_expected"], ascending=[False, False, True]).to_csv(OUT / "front.csv", index=False)

    g = s[s.gate == "pass"].copy()
    g["x"] = g.cost_expected.clip(lower=30)            # $0 options drawn at 30 on the log axis
    RUN = 2.7                                           # where options whose error runs away are drawn
    g["hold_plot"] = np.where(g.hold_mm > 2.0, RUN, g.hold_mm)
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.8), sharex=True)
    # (label, offset in points) per panel; only these points are labeled
    lab0 = {"Q-NONE": ("open loop (fast track)", (6, 6)), "Q-NONE-SS": ("self-stabilizing open loop", (6, -12)),
            "Q-CAMMAN": ("camera, manual", (-4, 8)), "Q-CAMAUTO": ("camera, every layer (pick)", (8, -4)),
            "Q-TOUCH": ("touch probe", (6, -11)), "Q-LINESCAN": ("line scanner", (6, 4)),
            "Q-PYRO2": ("pyrometers, thermal cameras, Clamir: power or dwell control", (-60, 8))}
    lab1 = {"Q-NONE": ("open loop (fast track)", (6, 4)), "Q-NONE-SS": ("self-stabilizing open loop", (6, 4)),
            "Q-CAMMAN": ("camera, manual", (-20, -14)), "Q-CAMAUTO": ("camera, every layer (pick)", (8, 2)),
            "Q-TOUCH": ("touch probe", (6, -4)), "Q-LINESCAN": ("line scanner", (6, 4)),
            "Q-LWIR": ("LWIR camera", (6, 4)), "Q-PYRO1": ("1-color pyrometer", (6, 4)), "Q-CLAMIR": ("Clamir", (6, 4))}
    for ax, col, ylab, lab in ((axes[0], "hold_plot", "Standoff error held over 80 layers, mm (95th percentile)", lab0),
                               (axes[1], "risk", "Risk, 0-1 (front.py)", lab1)):
        other = ~g.on_front
        ax.scatter(g.x[other], g[col][other], s=36, color=OTHER, edgecolor="white", linewidth=1.5, zorder=2,
                   label="dominated")
        fr = g.on_front & ~g.pick
        ax.scatter(g.x[fr], g[col][fr], s=64, color=FRONT, edgecolor="white", linewidth=1.5, zorder=3,
                   label="on the front")
        ax.scatter(g.x[g.pick], g[col][g.pick], s=220, marker="*", color=PICK, edgecolor="white", linewidth=1.5,
                   zorder=4, label="pick")
        for _, r in g.iterrows():
            if r.option_id in lab:
                text, off = lab[r.option_id]
                ax.annotate(text, (r.x, r[col]), xytext=off, textcoords="offset points", fontsize=8, color=INK2)
        ax.set_xscale("log")
        ax.set_xlabel("Expected cost, USD, log scale (free options at 30)", color=INK2)
        ax.set_ylabel(ylab, color=INK2)
        ax.grid(True, color=GRID, linewidth=0.8)
        ax.set_axisbelow(True)
        for sp in ("top", "right"):
            ax.spines[sp].set_visible(False)
        for sp in ("left", "bottom"):
            ax.spines[sp].set_color(AXIS)
        ax.tick_params(colors=INK2, labelsize=8)
    axes[0].axhline(HOLD_MAX, color=AXIS, linewidth=1)
    axes[0].annotate("1 mm: the stream-gas study's limit", (2500, HOLD_MAX), xytext=(0, 4),
                     textcoords="offset points", fontsize=8, color=INK2)
    axes[0].axhline(2.0, color=AXIS, linewidth=1)
    axes[0].annotate("runs away: the error passes 2 mm,\nwhere capture is down to 34-40 %", (900, RUN), xytext=(10, -10),
                     textcoords="offset points", fontsize=8, color=INK2)
    axes[0].set_ylim(0, 3.2)
    axes[0].set_yticks([0, 0.5, 1.0, 1.5, 2.0])
    axes[1].legend(loc="lower right", fontsize=8, frameon=False, labelcolor=INK2)
    fig.suptitle("CuDED-1 monitoring options that pass the gates: cost against the standoff error held, and against risk",
                 color=INK, fontsize=10)
    fig.tight_layout()
    fig.savefig(OUT / "front.png", dpi=150)
    n_gate = int((s.gate != "pass").sum())
    print(f"{len(s)} options, {n_gate} fail a gate, {int(s.on_front.sum())} on the front; pick {pick}")
    print(s[s.on_front][["option_id", "cost_expected", "lead_weeks_expected", "hold_mm", "risk"]].to_string(index=False))


if __name__ == "__main__":
    main()
