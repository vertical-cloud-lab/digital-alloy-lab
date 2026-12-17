"""Schedule, critical path, totals and Gantt figures from qualification/test_matrix.csv.

    python qualification/plan.py

Reads test_matrix.csv (made by build_matrix.py) and writes:
  schedule.csv  start and end day of each row, low and high case, and whether it is on the critical path
  summary.csv   per part: total cost, total calendar time (critical path), BYU share, critical path
  figures/gantt_<part_id>.png and figures/overview.png

Scheduling is a plain forward pass: a row starts when every row in its depends_on has finished, and
rows run in parallel otherwise (unlimited lab capacity). The low case uses days_low everywhere and the
high case days_high, so the two bars bracket the calendar time; neither is a probability.
"""

import csv
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Patch  # noqa: E402

HERE = Path(__file__).resolve().parent
FIG = HERE / "figures"

LEVEL_COLOR = {"material": "#257de0", "process": "#f47230", "part": "#00b894"}  # validated slots 1-3
INK, INK2, GRID, AXIS = "#191919", "#666666", "#e7e7e7", "#c2c2c2"
NAMES = {
    "P1-injector": "NASA 1.2K LOX/GH2 shear-coax injector (IN625)",
    "P2-tank": "SDL / Velo3D half-ESPA propellant tank (Ti-6Al-4V)",
    "P3-fuelnozzle": "GE LEAP fuel nozzle tip (CoCr)",
    "P4-pylonbracket": "Arconic A350 XWB pylon bracket (Ti-6Al-4V)",
    "P5-kickbracket": "F-22 cockpit kick-panel bracket (Ti)",
    "P6-horn": "PolarCube 118.75 GHz feed horn (AlSi10Mg)",
}


def load():
    rows = list(csv.DictReader(open(HERE / "test_matrix.csv")))
    for r in rows:
        r["deps"] = [d.strip() for d in r["depends_on"].split(";") if d.strip()]
        for k in ("cost_low_usd", "cost_high_usd", "days_low", "days_high"):
            r[k] = float(r[k])
    return rows


def schedule(rows):
    """Forward pass per case; returns {row_id: {start_low, end_low, start_high, end_high}}."""
    by_id = {r["row_id"]: r for r in rows}
    out = {}

    def finish(rid, case):
        key = f"end_{case}"
        if rid in out and key in out[rid]:
            return out[rid][key]
        r = by_id[rid]
        start = max((finish(d, case) for d in r["deps"]), default=0.0)
        out.setdefault(rid, {})[f"start_{case}"] = start
        out[rid][key] = start + r[f"days_{case}"]
        return out[rid][key]

    for case in ("low", "high"):
        for rid in by_id:
            finish(rid, case)
    return out


def critical_path(rows, sched, case):
    by_id = {r["row_id"]: r for r in rows}
    last = max(rows, key=lambda r: sched[r["row_id"]][f"end_{case}"])
    path = [last["row_id"]]
    while by_id[path[-1]]["deps"]:
        deps = by_id[path[-1]]["deps"]
        path.append(max(deps, key=lambda d: sched[d][f"end_{case}"]))
    return list(reversed(path))


def k(x):
    """Compact dollars; escaped so matplotlib does not read $...$ as math."""
    if x >= 1e6:
        v = f"{x / 1e6:.1f}M"
    elif x >= 1e4:
        v = f"{x / 1e3:.0f}k"
    else:
        v = f"{x / 1e3:.1f}k"
    return r"\$" + v


def gantt(part, rows, sched, crit_hi, totals):
    rows = sorted(rows, key=lambda r: (sched[r["row_id"]]["start_low"], sched[r["row_id"]]["end_low"], r["row_id"]))
    n = len(rows)
    by_id = {r["row_id"]: r for r in rows}
    long_ids = {r["row_id"] for r in rows if r["days_high"] > 400}

    def downstream(rid, seen=()):
        return any(d in long_ids or downstream(d) for d in by_id[rid]["deps"])

    main = [r for r in rows if r["row_id"] not in long_ids and not downstream(r["row_id"])]
    x_main = max(sched[r["row_id"]]["end_high"] for r in main) * 1.08
    x_all = max(sched[r["row_id"]]["end_high"] for r in rows) * 1.03
    broken = x_all > 1.5 * x_main
    fig = plt.figure(figsize=(13.5, 0.34 * n + 2.1), dpi=150)
    fig.patch.set_facecolor("#ffffff")
    if broken:
        gs = fig.add_gridspec(1, 2, width_ratios=[4.2, 1.3], wspace=0.04)
        ax = fig.add_subplot(gs[0])
        ax2 = fig.add_subplot(gs[1], sharey=ax)
        axes = [(ax, 0, x_main), (ax2, x_main, x_all)]
    else:
        ax = fig.add_subplot(111)
        ax2 = None
        axes = [(ax, 0, x_main)]
    for a, x0, x1 in axes:
        for i, r in enumerate(rows):
            sc = sched[r["row_id"]]
            c = LEVEL_COLOR[r["level"]]
            y = n - 1 - i
            on_crit = r["row_id"] in crit_hi
            a.barh(y, sc["end_high"] - sc["start_high"], left=sc["start_high"], height=0.74, color=c, alpha=0.28,
                   edgecolor=INK if on_crit else "none", linewidth=1.1 if on_crit else 0)
            a.barh(y, sc["end_low"] - sc["start_low"], left=sc["start_low"], height=0.34, color=c)
        a.set_xlim(x0, x1)
        a.grid(axis="x", color=GRID, linewidth=0.6)
        a.set_axisbelow(True)
        for side in ("top", "right", "left"):
            a.spines[side].set_visible(False)
        a.spines["bottom"].set_color(AXIS)
        a.tick_params(axis="x", labelsize=8, colors=INK2)
        a.tick_params(axis="y", length=0)
    last = axes[-1][0]
    for i, r in enumerate(rows):
        where = {"BYU": "BYU", "outside": "outside", "BYU+outside": "BYU + outside"}[r["byu_or_outside"]]
        last.text(1.01, n - 1 - i, f"{where}  {k(r['cost_low_usd'])}-{k(r['cost_high_usd'])}",
                  transform=last.get_yaxis_transform(), va="center", ha="left", fontsize=7.5, color=INK2)
    labels = []
    for r in rows:
        t = r["test"]
        t = t if len(t) <= 62 else t[:60].rstrip() + "..."
        labels.append(f"{r['row_id']}  {t}")
    ax.set_yticks(range(n - 1, -1, -1))
    ax.set_yticklabels(labels, fontsize=7.5, color=INK)
    for lab, r in zip(ax.get_yticklabels(), rows):
        if r["row_id"] in crit_hi:
            lab.set_fontweight("bold")
    ax.set_ylim(-0.7, n - 0.3)
    if ax2 is not None:
        plt.setp(ax2.get_yticklabels(), visible=False)
        ax2.spines["left"].set_visible(True)
        ax2.spines["left"].set_color(AXIS)
        ax2.spines["left"].set_linestyle((0, (3, 3)))
        ax2.set_xlabel("(axis broken: in-service evaluation)", fontsize=7.5, color=INK2)
    ax.set_xlabel("days from program start (estimate)", fontsize=8.5, color=INK2)
    ax.set_title(f"{part}: {NAMES.get(part, '')}", loc="left", fontsize=11, color=INK, pad=30)
    ax.text(0, 1.012, f"Qualification schedule (estimates). Calendar time {totals['days_low']:,.0f}-{totals['days_high']:,.0f} days on the critical path "
            f"(low and high case); cost {k(totals['cost_low'])}-{k(totals['cost_high'])}.\nBold rows are on the critical path in the high case. "
            "Right column: who runs it, and its cost range.", transform=ax.transAxes, fontsize=8, color=INK2, va="bottom")
    handles = [Patch(color=LEVEL_COLOR[l], label=l) for l in ("material", "process", "part")]
    handles += [Patch(facecolor="#9a9a9a", label="low case (days_low)"),
                Patch(facecolor="#9a9a9a", alpha=0.28, edgecolor=INK, linewidth=1.1, label="high case (days_high); outlined if critical")]
    ax.legend(handles=handles, loc="upper right", fontsize=7.5, frameon=True, facecolor="#ffffff", edgecolor="#e7e7e7",
              framealpha=0.95, ncol=1)
    fig.subplots_adjust(left=0.36, right=0.83, top=1 - 0.95 / (0.34 * n + 2.1), bottom=0.55 / (0.34 * n + 2.1))
    FIG.mkdir(exist_ok=True)
    fig.savefig(FIG / f"gantt_{part}.png", facecolor=fig.get_facecolor())
    plt.close(fig)


def overview(summary):
    parts = [s["part_id"] for s in summary][::-1]
    fig, axes = plt.subplots(1, 2, figsize=(12, 3.6), dpi=150, sharey=True)
    for ax, (lo, hi, label, logx) in zip(axes, [("days_low", "days_high", "calendar time to approval (days, critical path)", False),
                                               ("cost_low", "cost_high", "qualification cost (2026 USD, log scale)", True)]):
        for i, p in enumerate(parts):
            s = next(x for x in summary if x["part_id"] == p)
            ax.plot([s[lo], s[hi]], [i, i], color="#257de0", linewidth=6, solid_capstyle="round")
            ax.text(s[hi], i + 0.28, f"{s[lo]:,.0f}-{s[hi]:,.0f}" if not logx else f"{k(s[lo])}-{k(s[hi])}",
                    fontsize=8, color=INK, ha="right", va="bottom")
        ax.set_xlabel(label, fontsize=8.5, color=INK2)
        if logx:
            ax.set_xscale("log")
        ax.grid(axis="x", color=GRID, linewidth=0.6)
        ax.set_axisbelow(True)
        for side in ("top", "right", "left"):
            ax.spines[side].set_visible(False)
        ax.spines["bottom"].set_color(AXIS)
        ax.tick_params(axis="both", labelsize=8, colors=INK2, length=0)
    axes[0].set_yticks(range(len(parts)))
    axes[0].set_yticklabels(parts, fontsize=9, color=INK)
    axes[0].set_ylim(-0.6, len(parts) - 0.2)
    fig.suptitle("Six anchor parts: qualification time and cost, low to high case (estimates; method in README)",
                 x=0.01, ha="left", fontsize=10.5, color=INK)
    fig.tight_layout()
    fig.savefig(FIG / "overview.png", facecolor="#ffffff")
    plt.close(fig)


def main():
    rows = load()
    sched = schedule(rows)
    parts = list(dict.fromkeys(r["part_id"] for r in rows))
    sched_rows, summary = [], []
    for p in parts:
        pr = [r for r in rows if r["part_id"] == p]
        crit_lo = critical_path(pr, sched, "low")
        crit_hi = critical_path(pr, sched, "high")
        totals = dict(
            part_id=p, rows=len(pr),
            cost_low=sum(r["cost_low_usd"] for r in pr), cost_high=sum(r["cost_high_usd"] for r in pr),
            days_low=max(sched[r["row_id"]]["end_low"] for r in pr), days_high=max(sched[r["row_id"]]["end_high"] for r in pr),
            rows_byu=sum(r["byu_or_outside"] == "BYU" for r in pr),
            rows_byu_outside=sum(r["byu_or_outside"] == "BYU+outside" for r in pr),
            rows_outside=sum(r["byu_or_outside"] == "outside" for r in pr),
            critical_path_low=" > ".join(crit_lo), critical_path_high=" > ".join(crit_hi),
        )
        summary.append(totals)
        for r in pr:
            s = sched[r["row_id"]]
            sched_rows.append(dict(part_id=p, row_id=r["row_id"], level=r["level"], test=r["test"],
                                   start_low=round(s["start_low"]), end_low=round(s["end_low"]),
                                   start_high=round(s["start_high"]), end_high=round(s["end_high"]),
                                   critical_low=r["row_id"] in crit_lo, critical_high=r["row_id"] in crit_hi))
        gantt(p, pr, sched, set(crit_hi), totals)
    gate_rows = []
    gate_desc = {
        "G1": "feedstock accepted",
        "G2": "process locked (machine and parameters and heat treatment)",
        "G3": "design values in hand",
        "G4": "part qualified (qualification-unit tests passed)",
        "G5": "approved for flight or service",
    }
    for p in parts:
        pr = [r for r in rows if r["part_id"] == p]
        for g in sorted(gate_desc):
            members = [r for r in pr if r["gate"] <= g]
            gate_rows.append(dict(
                part_id=p, gate=g, description=gate_desc[g],
                rows=";".join(r["row_id"] for r in pr if r["gate"] == g),
                day_low=round(max(sched[r["row_id"]]["end_low"] for r in members)),
                day_high=round(max(sched[r["row_id"]]["end_high"] for r in members)),
                cost_to_gate_low=round(sum(r["cost_low_usd"] for r in members)),
                cost_to_gate_high=round(sum(r["cost_high_usd"] for r in members)),
            ))
    with open(HERE / "gates.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(gate_rows[0]))
        w.writeheader()
        w.writerows(gate_rows)
    with open(HERE / "schedule.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(sched_rows[0]))
        w.writeheader()
        w.writerows(sched_rows)
    with open(HERE / "summary.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(summary[0]))
        w.writeheader()
        for s in summary:
            w.writerow({kk: (round(v) if isinstance(v, float) else v) for kk, v in s.items()})
    overview(summary)
    for s in summary:
        print(f"{s['part_id']:16s} {s['days_low']:6.0f}-{s['days_high']:6.0f} d  {k(s['cost_low'])[1:]}-{k(s['cost_high'])[1:]}  "
              f"BYU {s['rows_byu']}, BYU+out {s['rows_byu_outside']}, out {s['rows_outside']}  crit(high): {s['critical_path_high']}")


if __name__ == "__main__":
    main()
