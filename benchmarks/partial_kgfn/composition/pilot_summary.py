"""Tables of the pilot (``run_pilot.py``): what each method did over the whole campaign (part A),
and the time and memory of its choices at the full settings (parts B and C). Writes
``out/pilot/summary.md`` and ``out/pilot/summary.json``. It reports no regrets: the pilot is too
small to compare methods, and isn't meant to.

    python -m benchmarks.partial_kgfn.composition.pilot_summary
"""

from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
OUT = HERE / "out" / "pilot"
PRINTER = {"energy", "scan", "thermal", "density", "mech"}
ATOMIZER = {"first_run", "restock_run"}
ORDER = ["pkgfn", "eifn-choice", "eifn-new", "random"]
NAMES = {"pkgfn": "pKGFN (a)", "eifn-choice": "EIFN, reuse or new", "eifn-new": "EIFN, new powder",
         "random": "random search"}


def machine_days(d, horizon):
    use = Counter()
    for b in d["bookings"]:
        m = "printer" if b["what"] in PRINTER else "atomizer" if b["what"] in ATOMIZER else None
        if m:
            use[m] += max(0.0, min(b["machine_end"], horizon) - min(b["start"], horizon))
    return use


def running_at_choice(d):
    key = "running" if d["method"] == "pkgfn" else "pending"
    return [s[key] for s in d["steps"] if s.get(key) is not None]


def budget_day(d):
    """The first checkpoint at which the run had spent what it spent in the end."""
    for c in d["checkpoints"]:
        if c["spent"] >= d["spent"] - 1e-6:
            return c["t"]
    return None


def step_kinds(d):
    if d["method"] == "pkgfn":
        return dict(Counter(s["group"] for s in d["steps"]))
    return dict(Counter(s["kind"] for s in d["steps"]))


def part_a():
    rows = []
    for f in sorted((OUT / "tiny").glob("*.json")):
        d = json.loads(f.read_text())
        use = machine_days(d, d["days"])
        run = running_at_choice(d)
        rows.append({"method": d["method"], "one_at_a_time": d["one_at_a_time"], "actions": d["n_actions"],
                     "spent": d["spent"], "budget_spent_by_day": budget_day(d), "kinds": step_kinds(d),
                     "printer_days": round(use["printer"], 1), "atomizer_days": round(use["atomizer"], 1),
                     "running_median": float(np.median(run)) if run else 0.0, "running_max": max(run) if run else 0,
                     "wall_seconds": d["wall_seconds"]})
    return rows


def part_b():
    rows = []
    for f in sorted((OUT / "full").glob("*.json")):
        d = json.loads(f.read_text())
        acq = [s["acq_seconds"] for s in d["steps"] if d["method"] != "random"]
        rec = [c["rec_seconds"] for c in d["checkpoints"]]
        stopped = d.get("stopped_at_day")
        rows.append({"method": d["method"], "one_at_a_time": d["one_at_a_time"], "seed": d["seed"],
                     "actions": d["n_actions"], "spent": d["spent"], "finished": stopped is None,
                     "stopped_choosing_at_day": stopped, "budget_spent_by_day": budget_day(d),
                     "wall_seconds": d["wall_seconds"], "fit_seconds": d["fit_seconds"], "n_fits": d["n_fits"],
                     "acq_seconds_total": float(sum(acq)),
                     "acq_seconds_median": float(np.median(acq)) if acq else 0.0,
                     "acq_seconds_max": float(max(acq)) if acq else 0.0,
                     "rec_seconds_median": float(np.median(rec)) if rec else 0.0,
                     "peak_rss_mb": d["peak_rss_mb"], "kinds": step_kinds(d)})
    return rows


def fmt_min(s):
    return f"{s / 60:.0f} min" if s < 5400 else f"{s / 3600:.1f} h"


def write(a, b):
    lines = ["# The pilot (`run_pilot.py`): what the methods did, and what it cost", "",
             "No regrets here: 4 seeds can't compare methods, and the pilot isn't meant to.", "",
             "## Part A: whole campaigns at tiny settings (seed 0; stored budget 25,224, 130 working days)", "",
             "| method | chooses | actions | spent | budget spent by day | printer days | atomizer days "
             "| experiments running at a choice: median (max) | steps | wall |",
             "|---|---|---|---|---|---|---|---|---|---|"]
    for r in sorted(a, key=lambda r: (ORDER.index(r["method"]), r["one_at_a_time"])):
        kinds = ", ".join(f"{k} {v}" for k, v in sorted(r["kinds"].items(), key=lambda kv: -kv[1]))
        lines.append(f"| {NAMES[r['method']]} | {'one at a time' if r['one_at_a_time'] else 'while others run'} "
                     f"| {r['actions']} | {r['spent']:,.0f} | {r['budget_spent_by_day']:g} | {r['printer_days']:g} "
                     f"| {r['atomizer_days']:g} | {r['running_median']:g} ({r['running_max']}) | {kinds} "
                     f"| {fmt_min(r['wall_seconds'])} |")
    lines += ["", "## Parts B and C: full settings, 1 core each, time-boxed", "",
              "| method | chooses | seed | finished | actions | spent | wall | fitting: total (fits) "
              "| choosing: total, median a choice (max) | a checkpoint's recommendation | peak memory |",
              "|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in sorted(b, key=lambda r: (ORDER.index(r["method"]), r["one_at_a_time"], r["seed"])):
        fin = "yes" if r["finished"] else f"stopped choosing at day {r['stopped_choosing_at_day']:.1f}"
        lines.append(f"| {NAMES[r['method']]} | {'one at a time' if r['one_at_a_time'] else 'while others run'} "
                     f"| {r['seed']} | {fin} | {r['actions']} | {r['spent']:,.0f} | {fmt_min(r['wall_seconds'])} "
                     f"| {fmt_min(r['fit_seconds'])} ({r['n_fits']}) | {fmt_min(r['acq_seconds_total'])}, "
                     f"{r['acq_seconds_median']:.1f} s ({r['acq_seconds_max']:.0f} s) | {r['rec_seconds_median']:.1f} s "
                     f"| {r['peak_rss_mb'] / 1024:.2f} GB |")
    (OUT / "summary.md").write_text("\n".join(lines) + "\n")
    (OUT / "summary.json").write_text(json.dumps({"part_a": a, "part_b": b}, indent=1))


def main():
    a, b = part_a(), part_b()
    write(a, b)
    print((OUT / "summary.md").read_text())


if __name__ == "__main__":
    main()
