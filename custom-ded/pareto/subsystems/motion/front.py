"""Small Pareto front for the CuDED-1 motion study (issue 522).

    python3 front.py          # under 5 s; reads options.csv, writes out/front.csv and out/front.png

Objectives (all minimized): expected cost (USD), expected lead (weeks), nozzle error (um: the variation of the
deposit point's XY position over the travel and a build, motion_model.nozzle_error_um) and risk (motion_model.risk).
Hard gates (motion_model.gates): 300 x 300 x 200 mm travel, the table's 29 kg and the head's 15 kg (44 N m on its
300 mm arm) from the CAD's masses, CuDED-1's layout in the 0.38 m3 chamber, step/dir for LinuxCNC on the Mesa
7I96S, motion wall power within 0.6 kW, and the safety column. The pick: the cheapest option on the front with
risk <= 0.40 and nozzle error <= 150 um.
"""
import csv
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

import motion_model as mm

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
MAX_RISK, MAX_ERR = 0.40, 150.0
OBJ = ("cost_expected", "lead_weeks_expected", "nozzle_err_um", "risk")


def load():
    rows = []
    with open(HERE / "options.csv", newline="") as f:
        for r in csv.DictReader(f):
            fm = json.loads(r["function_metrics"])
            err = mm.nozzle_error_um(fm)
            rows.append(dict(option_id=r["option_id"], label=r["label"],
                             cost_low=float(r["cost_low"]), cost_expected=float(r["cost_expected"]),
                             cost_high=float(r["cost_high"]), lead_weeks_expected=float(r["lead_weeks_expected"]),
                             nozzle_err_um=err["total"], err_rep=err["rep"], err_backlash=err["backlash"],
                             err_defl=err["defl"], err_thermal=err["thermal"], risk=mm.risk(fm),
                             gates_failed="; ".join(mm.gates(fm, float(r["wall_kw"]))
                                                    + ([] if r["safety_pass"] == "yes" else ["safety"])),
                             status=r["status"]))
    return rows


def dominates(a, b):
    return all(a[k] <= b[k] for k in OBJ) and any(a[k] < b[k] for k in OBJ)


def front(rows):
    ok = [r for r in rows if not r["gates_failed"]]
    for r in rows:
        r["on_front"] = bool(r in ok and not any(dominates(o, r) for o in ok if o is not r))
    cand = sorted((r for r in rows if r["on_front"] and r["risk"] <= MAX_RISK and r["nozzle_err_um"] <= MAX_ERR),
                  key=lambda r: (r["cost_expected"], r["risk"]))
    for r in rows:
        r["pick"] = bool(cand and r is cand[0])
    return rows


# label offsets (points) so names don't collide; any option not listed gets (6, 4)
OFFSETS = {"risk": {"M-KKHIWIN": (-62, -13), "M-USCAT": (6, -13), "M-LINKIT": (-58, 6), "M-FSLSERVO": (6, 4),
                    "M-VELMEX": (6, 4), "M-CNCCONV": (-30, -14), "M-PRECSTAGE": (-40, 8)},
           "nozzle_err_um": {"M-KKHIWIN": (-34, -15), "M-USCAT": (6, 6), "M-LINKIT": (-112, -3),
                             "M-FSLSERVO": (8, -15), "M-HGR20": (6, 5), "M-CNMOD": (-40, 9),
                             "M-GANTRY": (-20, 8), "M-CNCCONV": (6, 6), "M-UR12E": (6, -13)}}
ERR_CAP = 240.0


def plot(rows):
    from matplotlib.ticker import FuncFormatter
    blue, gray, ink, ink2 = "#257de0", "#9c9c9c", "#191919", "#666666"
    fig, axes = plt.subplots(1, 2, figsize=(11.5, 5.0), sharex=True)
    panels = ((axes[0], "risk", "Risk (estimate): 1 - chance of no powder-ingress,\nthermal, integration or supply problem"),
              (axes[1], "nozzle_err_um", "Nozzle error, um: repeatability + backlash +\ntable tilt under load + screw growth"))
    for ax, key, ylab in panels:
        for r in rows:
            x, y = r["cost_expected"] / 1000, r[key]
            capped = key == "nozzle_err_um" and y > ERR_CAP
            y = min(y, ERR_CAP)
            if r["gates_failed"]:
                ax.scatter(x, y, s=64, facecolors="white", edgecolors=gray, linewidths=2, zorder=2)
            elif r["on_front"]:
                ax.scatter(x, y, s=72, color=blue, edgecolors="white", linewidths=2, zorder=3)
            else:
                ax.scatter(x, y, s=64, color=gray, edgecolors="white", linewidths=2, zorder=2)
            name = r["option_id"].replace("M-", "") + f" ({r['lead_weeks_expected']:.0f} wk)"
            if capped:
                name += f", {r[key]:.0f} um, off scale"
            if r["pick"]:
                name += ": pick"
            off = OFFSETS[key].get(r["option_id"], (6, 4))
            ax.annotate(name, (x, y), xytext=off, textcoords="offset points", fontsize=8,
                        color=ink if (r["on_front"] and not r["gates_failed"]) else ink2,
                        fontweight="bold" if r["pick"] else "normal")
        ax.set_xlim(0, 13)
        ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: f"${v:.0f}k"))
        ax.set_xlabel("Expected cost, USD", color=ink2)
        ax.set_ylabel(ylab, color=ink2, fontsize=9)
        ax.grid(True, color="#e6e6e6", linewidth=0.8)
        ax.set_axisbelow(True)
        for s_ in ("top", "right"):
            ax.spines[s_].set_visible(False)
        for s_ in ("left", "bottom"):
            ax.spines[s_].set_color("#bbbbbb")
        ax.tick_params(colors=ink2, labelsize=8)
    axes[0].set_ylim(0.25, 0.65)
    axes[1].set_ylim(0, 260)
    h = [plt.Line2D([], [], marker="o", ls="", color=blue, markeredgecolor="white", markersize=8,
                    label="on the front (passes every gate)"),
         plt.Line2D([], [], marker="o", ls="", color=gray, markeredgecolor="white", markersize=8,
                    label="passes the gates, dominated"),
         plt.Line2D([], [], marker="o", ls="", markerfacecolor="white", markeredgecolor=gray, markersize=8,
                    markeredgewidth=2, label="fails a CuDED-1 gate")]
    fig.suptitle("CuDED-1 motion options: expected cost against risk and nozzle error (expected lead in brackets)",
                 y=0.985, fontsize=11, color=ink)
    fig.legend(handles=h, loc="upper center", bbox_to_anchor=(0.5, 0.945), ncol=3, frameon=False, fontsize=9)
    fig.tight_layout(rect=(0, 0, 1, 0.88))
    fig.savefig(OUT / "front.png", dpi=150)


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    rows = front(load())
    cols = ["option_id", "on_front", "pick", "gates_failed", "cost_low", "cost_expected", "cost_high",
            "lead_weeks_expected", "nozzle_err_um", "err_rep", "err_backlash", "err_defl", "err_thermal", "risk",
            "status", "label"]
    with open(OUT / "front.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        for r in sorted(rows, key=lambda r: (bool(r["gates_failed"]), not r["on_front"], r["cost_expected"])):
            w.writerow(r)
    plot(rows)
    for r in sorted(rows, key=lambda r: (bool(r["gates_failed"]), not r["on_front"], r["cost_expected"])):
        print(f"{r['option_id']:12s} front={str(r['on_front']):5s} pick={str(r['pick']):5s} "
              f"${r['cost_expected']:>8,.0f} {r['lead_weeks_expected']:>4.0f} wk {r['nozzle_err_um']:6.1f} um "
              f"risk {r['risk']:.2f}  {r['gates_failed']}")
