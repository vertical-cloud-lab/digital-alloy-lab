"""Pareto fronts for CuDED-1's controls and interlocks (issue 522), from options.csv.

Three groups, each with hard gates and 4-5 objectives (README, "The front"):

- controllers (area = controls, K-*): minimize expected cost, expected lead weeks and build hours; maximize a function
  score: +1 for a native isolated analog output for the laser's 0-10 V power command, +1 for realtime permissives
  (LinuxCNC HAL), +1 / +0.5 for high / medium maturity as a machine controller. Gates: fits the I/O list
  (custom-ded/design/architecture.md section 10) and does coordinated 3-axis motion.
- laser-enable chains (compat = part_of=S-LASER;role=chain, S-ILK-*): minimize expected cost, lead weeks, build hours and the
  door trip time (door opening to no emission; 0 when guard locking holds the door until emission is off); maximize
  the Performance Level (pl.py; c = 2, d = 3, e = 4, +0.5 when PL e is reachable with validation only). Gates, from
  custom-ded/safety/README.md section 1.4: PL d or better, guard-locking door switches, and LASER EN and MOD dropped
  by a safety output so a reset can't restart emission (the Raycus loop doesn't latch).
- back-reflection monitors (compat = part_of=S-LASER;role=backreflection, S-BR-*): minimize cost, lead, build hours and the
  fast trip time. Gate: a hardware path from return light to no emission within 1 ms (the safety study's 1 ms
  window, an estimate).

The composite rows (X-CONTROLS, S-LASER, S-LASER-K, S-LASER-K2) are listed in out/front.csv but are not ranked.

    python3 front.py   -> out/front.csv, out/front.png (about 2 s)
"""
import json
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

from pl import function_pl  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
BLUE, GRAY, INK, INK2 = "#257de0", "#9a9a9a", "#191919", "#666666"


def group_of(r):
    if r.area == "controls":
        return "controller"
    if r.compat == "part_of=S-LASER;role=chain":
        return "chain"
    if r.compat == "part_of=S-LASER;role=backreflection":
        return "backreflection"
    return "composite"


def score(r, fm):
    """Objectives as a dict: name -> (value, sense) with sense +1 to maximize, -1 to minimize."""
    o = {"cost": (r.cost_expected, -1), "lead": (r.lead_weeks_expected, -1), "hours": (r.build_hours, -1)}
    g = group_of(r)
    if g == "controller":
        f = (1.0 if fm.get("analog_out_native", 0) >= 1 else 0.0) + (1.0 if "HAL" in fm.get("permissives", "") else 0.0)
        f += {"high": 1.0, "medium": 0.5}.get(fm.get("maturity"), 0.0)
        o["function"] = (f, +1)
    elif g == "chain":
        pl = function_pl(fm)
        o["pl"] = ("abcde".index(pl) + (0.5 if fm.get("pl_e_possible") else 0.0) if pl else 0.0, +1)
        o["trip_ms"] = (fm["trip_ms"], -1)
    elif g == "backreflection":
        t = fm.get("trip_ms_fast")
        o["trip_ms"] = (t if t is not None else 1e9, -1)
    return o


def gate(r, fm):
    g = group_of(r)
    why = []
    if g == "controller":
        if not fm.get("fits_io_list"):
            why.append("I/O list doesn't fit")
        if not fm.get("coordinated_motion"):
            why.append("no coordinated motion")
    elif g == "chain":
        pl = function_pl(fm)
        if pl is None or pl not in "de":
            why.append(f"PL {pl} below d")
        if not fm.get("guard_locking"):
            why.append("no guard locking")
        if not fm.get("en_mod_cut_by_safety_output"):
            why.append("EN and MOD not on a safety output")
    elif g == "backreflection":
        t = fm.get("trip_ms_fast")
        if t is None or t > 1.0:
            why.append("no hardware trip within 1 ms")
    return (not why), "; ".join(why)


def dominates(a, b):
    better = False
    for k, (va, s) in a.items():
        vb = b[k][0]
        if s * va < s * vb:
            return False
        if s * va > s * vb:
            better = True
    return better


def main():
    os.makedirs(OUT, exist_ok=True)
    df = pd.read_csv(os.path.join(HERE, "options.csv"))
    rows = []
    for r in df.itertuples(index=False):
        fm = json.loads(r.function_metrics)
        g = group_of(r)
        ok, why = gate(r, fm) if g != "composite" else (None, "composite: not ranked")
        rows.append(dict(group=g, option_id=r.option_id, cost_expected=r.cost_expected, cost_low=r.cost_low,
                         cost_high=r.cost_high, lead_weeks_expected=r.lead_weeks_expected, build_hours=r.build_hours,
                         objectives=score(r, fm), gate_pass=ok, gate_reason=why, fm=fm))
    for g in ("controller", "chain", "backreflection"):
        members = [x for x in rows if x["group"] == g and x["gate_pass"]]
        for x in members:
            x["on_front"] = not any(dominates(y["objectives"], x["objectives"]) for y in members if y is not x)
    out = []
    for x in rows:
        o = x["objectives"]
        out.append(dict(group=x["group"], option_id=x["option_id"], cost_expected=x["cost_expected"],
                        cost_low=x["cost_low"], cost_high=x["cost_high"], lead_weeks_expected=x["lead_weeks_expected"],
                        build_hours=x["build_hours"],
                        function_score=o.get("function", (None,))[0], pl_score=o.get("pl", (None,))[0],
                        pl=function_pl(x["fm"]) if x["group"] == "chain" else x["fm"].get("pl"),
                        trip_ms=None if "trip_ms" not in o or o["trip_ms"][0] >= 1e9 else o["trip_ms"][0],
                        gate_pass=x["gate_pass"], gate_reason=x["gate_reason"], on_front=x.get("on_front", False)))
    res = pd.DataFrame(out)
    order = {"controller": 0, "chain": 1, "backreflection": 2, "composite": 3}
    res = res.sort_values(by=["group", "on_front", "cost_expected"], key=lambda s: s.map(order) if s.name == "group" else s,
                          ascending=[True, False, True])
    res.to_csv(os.path.join(OUT, "front.csv"), index=False)
    plot(res)
    for g in ("controller", "chain", "backreflection"):
        f = res[(res.group == g) & res.on_front]
        print(g, "front:", ", ".join(f"{a} (${c:,.0f})" for a, c in zip(f.option_id, f.cost_expected)))


def plot(res):
    """Dot plot: one row per option, expected cost with its low-high range; marker shows gate and front status."""
    panels = [("controller", "Controller (replaces X-CONTROLS)"),
              ("chain", "Laser-enable chain (part of S-LASER)"),
              ("backreflection", "Back-reflection monitor (part of S-LASER)")]
    sizes = [max(3, (res.group == g).sum()) for g, _ in panels]
    fig, axes = plt.subplots(3, 1, figsize=(10, 0.42 * sum(sizes) + 2.6), dpi=150,
                             gridspec_kw=dict(height_ratios=sizes), sharex=False)
    for ax, (g, title) in zip(axes, panels):
        d = res[res.group == g].sort_values("cost_expected", ascending=False).reset_index(drop=True)
        labels = []
        for i, r in d.iterrows():
            ax.plot([r.cost_low, r.cost_high], [i, i], color="#d0d0d0", lw=2, solid_capstyle="round", zorder=1)
            if r.gate_pass and r.on_front:
                ax.plot(r.cost_expected, i, "o", ms=11, color=BLUE, mec="white", mew=1.5, zorder=3)
            elif r.gate_pass:
                ax.plot(r.cost_expected, i, "o", ms=9, mfc="white", mec=BLUE, mew=2, zorder=3)
            else:
                ax.plot(r.cost_expected, i, "x", ms=8, color=GRAY, mew=2, zorder=3)
            name = r.option_id
            if g == "chain":
                trip = "door locked until emission is off" if r.trip_ms == 0 else f"door trip {r.trip_ms:g} ms"
                name += f"   PL {r.pl}, {trip}"
            elif g == "controller":
                name += f"   {r.lead_weeks_expected:g} wk, {r.build_hours:g} h"
            elif g == "backreflection" and pd.notna(r.trip_ms):
                name += f"   trip {r.trip_ms:g} ms"
            labels.append(name)
            if not r.gate_pass:
                ax.annotate(r.gate_reason, (r.cost_high, i), xytext=(8, -3), textcoords="offset points",
                            fontsize=7, color=INK2)
        ax.set_yticks(range(len(d)))
        ax.set_yticklabels(labels, fontsize=8, color=INK)
        ax.set_ylim(-0.7, len(d) - 0.3)
        ax.set_title(title, fontsize=10.5, color=INK, loc="left")
        ax.grid(True, axis="x", color="#e6e6e6", lw=0.8)
        ax.set_axisbelow(True)
        for s in ("top", "right", "left"):
            ax.spines[s].set_visible(False)
        ax.spines["bottom"].set_color("#bbbbbb")
        ax.tick_params(axis="x", colors=INK2, labelsize=8)
        ax.tick_params(axis="y", length=0)
        ax.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"${v:,.0f}"))
        hi = d.cost_high.max()
        ax.set_xlim(-0.03 * hi, hi * 1.45 + 1)
    axes[-1].set_xlabel("Cost, USD: dot = expected, bar = low to high", fontsize=9, color=INK2)
    h = [plt.Line2D([], [], marker="o", ls="", ms=8, color=BLUE, mec="white", mew=1.5, label="passes the gates, on the front"),
         plt.Line2D([], [], marker="o", ls="", ms=8, mfc="white", mec=BLUE, mew=2, label="passes the gates, dominated"),
         plt.Line2D([], [], marker="x", ls="", ms=8, color=GRAY, mew=2, label="fails a gate (reason at right)")]
    fig.legend(handles=h, loc="lower center", ncol=3, frameon=False, fontsize=8.5)
    fig.suptitle("CuDED-1 controls and interlocks: options, gates and fronts", fontsize=12, color=INK, x=0.01, ha="left")
    fig.tight_layout(rect=(0, 0.04, 1, 0.97))
    fig.savefig(os.path.join(OUT, "front.png"))
    plt.close(fig)


if __name__ == "__main__":
    main()
