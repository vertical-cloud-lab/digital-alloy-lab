"""Numbers for ``PLAN.md``: the starting-set plans, and what powder costs under the ledger.

1. For each starting-set plan (``powder_plan.PLANS``, and ``sobol``, the stored runs' design) at
   each level, over seeds 0-47: the best regret reachable with only the 16 starting powders (the
   8 process inputs re-optimized for each, on the true function), the kind of powder that gives
   it, and the best regret among the 16 starting evaluations themselves (where every method
   starts).
2. For each OEM alloy, the regret of the vendor's powder and of the lab's powder of the same
   alloy, at the design's atomization and at the best atomization.
3. From the ledger: the price of a full pass on a new composition and on a powder on hand, and
   what each plan's starting set costs and how many atomizer runs it needs, at 25, 50 and 100 g
   of usable powder per run.

Run from the repo root after ``analyze.py``, which writes the optima:
``python -m benchmarks.partial_kgfn.composition.plan_analysis`` (a few minutes on 4 cores).
Writes ``out/plan_summary.json`` and ``out/plan_tables.md``.
"""

from __future__ import annotations

import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import torch

torch.set_default_dtype(torch.double)

from benchmarks.partial_kgfn.composition import lpbf_composition as C  # noqa: E402
from benchmarks.partial_kgfn.composition import powder_plan as P  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
LEVELS = ["none", "weak", "medium", "strong"]
PLAN_NAMES = ["sobol", "balanced", "baseline", "discovery"]
SEEDS = range(48)
YIELDS = (25.0, 50.0, 100.0)
RUNS_PER_WEEK = 3  # custom-ded/compare/twin.py, atom_runs_week_max
BUILDS_PER_DAY = 2  # same file, lpbf_builds_day


def f_star(level):
    return json.loads((OUT / f"optimum_{level}.json").read_text())["f"]


def score_plan(args):
    plan, level = args
    torch.set_num_threads(1)
    prob = C.CompositionLPBFNetwork(level)
    fs = f_star(level)
    seeds = []
    for seed in SEEDS:
        rows = []
        for p in P.starting_set(plan, seed):
            pf, d50, ad = P.powder_properties(prob, p)
            best = C.process_value(prob, d50, ad)[0]
            at_start = float(C.objective_on_powder(prob, d50, ad, p.process))
            rows.append({"kind": p.kind, "key": p.key, "phase_fraction": pf, "d50": d50, "ad": ad,
                         "regret_best_process": max(fs - best, 0.0), "regret_at_start": max(fs - at_start, 0.0)})
        seeds.append(rows)
    return {"plan": plan, "level": level, "f_star": fs, "seeds": seeds}


def best_inhouse(prob, w):
    """Best atomization for composition inputs ``w``, and its best-process value."""
    from scipy.optimize import minimize

    def val(a):
        x5 = torch.tensor(np.concatenate([w, np.clip(a, 0, 1)])).unsqueeze(0)
        _, d50, ad = prob.powder(x5)
        return C.process_value(prob, float(d50[0]), float(ad[0]))[0]

    grid = [np.array([a, b]) for a in np.linspace(0, 1, 11) for b in np.linspace(0, 1, 11)]
    vals = [val(a) for a in grid]
    r = minimize(lambda a: -val(a), grid[int(np.argmax(vals))], method="Nelder-Mead",
                 options={"xatol": 1e-5, "fatol": 1e-10, "maxiter": 300})
    return max(-r.fun, max(vals))


def score_oem(level):
    torch.set_num_threads(1)
    prob = C.CompositionLPBFNetwork(level)
    fs = f_star(level)
    out = {}
    for name, c in P.OEM.items():
        w = P.weights(c)
        pf, d50, ad = P.bought_powder(prob, w)
        out[name] = {"phase_fraction": pf, "bought": max(fs - C.process_value(prob, d50, ad)[0], 0.0),
                     "inhouse_best": max(fs - best_inhouse(prob, w), 0.0)}
    return level, out


def ledger_numbers():
    out = {"full_pass_new": {}, "start": {}}
    for g in YIELDS:
        out["full_pass_new"][str(g)] = P.full_pass_new_price(g)
        for plan in PLAN_NAMES:
            costs, runs, reuse_inhouse, reuse_bought, builds = [], [], [], [], []
            for seed in SEEDS:
                powders, led = P.start(plan, seed, g)
                costs.append(led.spent)
                runs.append(led.runs())
                builds.append(sum(what in P.DOWNSTREAM for what, _, _ in led.log))
                for p in powders:
                    (reuse_bought if p.atomization is None else reuse_inhouse).append(led.full_pass_price(p.key))
            out["start"][f"{plan}/{g}"] = {
                "cost": float(np.median(costs)), "runs": float(np.median(runs)),
                "weeks_of_atomizing": float(np.median(runs)) / RUNS_PER_WEEK,
                "builds": float(np.median(builds)), "days_of_printing": float(np.median(builds)) / BUILDS_PER_DAY,
                "reuse_full_pass_inhouse": float(np.median(reuse_inhouse)),
                "reuse_full_pass_bought": float(np.median(reuse_bought)) if reuse_bought else None}
    return out


def tables(summary):
    L = ["# Starting-set plans and powder prices: tables", "",
         "Written by `plan_analysis.py` from `out/plan_summary.json`. Regrets are x 1e-3, noiseless, seeds 0-47.", "",
         "## The best regret reachable with only the starting powders", "",
         "Median over seeds [10th, 90th percentile] of the best regret among the 16 starting powders with the",
         "8 process inputs re-optimized for each, and of the best of the 16 starting evaluations themselves",
         "(the design's process inputs). With all powders the best regret is 0.", ""]
    for key, title in [("regret_best_process", "process re-optimized"), ("regret_at_start", "starting evaluations")]:
        L += [f"### {title}", "", "| plan | " + " | ".join(LEVELS) + " |", "|---" * (len(LEVELS) + 1) + "|"]
        for plan in PLAN_NAMES:
            cells = []
            for level in LEVELS:
                r = summary["plans"][f"{plan}/{level}"]
                best = [min(p[key] for p in s) for s in r["seeds"]]
                cells.append(f"{1e3 * np.median(best):.2f} [{1e3 * np.quantile(best, 0.1):.2f}, {1e3 * np.quantile(best, 0.9):.2f}]")
            L.append(f"| {plan} | " + " | ".join(cells) + " |")
        L.append("")
    L += ["## Which kind of starting powder is the best one (process re-optimized)", "",
          "Share of the 48 seeds in which the best starting powder is of each kind.", "",
          "| plan | level | " + " | ".join(P.KINDS[:-1]) + " |", "|---" * (len(P.KINDS) + 1) + "|"]
    for plan in PLAN_NAMES[1:]:
        for level in LEVELS[1:]:
            r = summary["plans"][f"{plan}/{level}"]
            kinds = [min(s, key=lambda p: p["regret_best_process"])["kind"] for s in r["seeds"]]
            L.append(f"| {plan} | {level} | " + " | ".join(f"{kinds.count(k) / len(kinds):.0%}" for k in P.KINDS[:-1]) + " |")
    L += ["", "## Each kind's best-process regret", "",
          "Median over all powders of that kind in the balanced plan, 48 seeds.", "",
          "| level | " + " | ".join(P.KINDS[:-1]) + " |", "|---" * len(P.KINDS) + "|"]
    for level in LEVELS:
        r = summary["plans"][f"balanced/{level}"]
        cells = []
        for k in P.KINDS[:-1]:
            v = [p["regret_best_process"] for s in r["seeds"] for p in s if p["kind"] == k]
            cells.append(f"{1e3 * np.median(v):.2f}")
        L.append(f"| {level} | " + " | ".join(cells) + " |")
    L += ["", "## OEM alloys: the vendor's powder against the lab's", "",
          "Best-process regret of the vendor's powder, of the lab's powder at the best atomization, and of the",
          "lab's powder at the design's atomization (median over the seeds of the balanced and baseline plans).", "",
          "| level | alloy | phase fraction | bought | in-house, best atomization | in-house, design atomization |",
          "|---|---|---|---|---|---|"]
    for level in LEVELS:
        for name, o in summary["oem"][level].items():
            v = [p["regret_best_process"] for plan in ("balanced", "baseline")
                 for s in summary["plans"][f"{plan}/{level}"]["seeds"] for p in s if p["key"] == name + "_inhouse"]
            L.append(f"| {level} | {name} | {o['phase_fraction']:.2f} | {1e3 * o['bought']:.2f} | "
                     f"{1e3 * o['inhouse_best']:.2f} | {1e3 * np.median(v):.2f} |")
    led = summary["ledger"]
    L += ["", "## Prices under the ledger (benchmark dollars)", "",
          "A full pass on a new composition: " + ", ".join(f"{v:,.0f} at {float(g):.0f} g a run" for g, v in led["full_pass_new"].items())
          + " (the stored runs charged 1,051).", "",
          "| plan | g a run | starting set cost | atomizer runs | weeks at 3 runs a week | builds | days at 2 builds a day | reuse full pass, in-house | reuse full pass, bought |",
          "|---|---|---|---|---|---|---|---|---|"]
    for plan in PLAN_NAMES:
        for g in YIELDS:
            s = led["start"][f"{plan}/{g}"]
            rb = f"{s['reuse_full_pass_bought']:,.0f}" if s["reuse_full_pass_bought"] else "-"
            L.append(f"| {plan} | {g:.0f} | {s['cost']:,.0f} | {s['runs']:.0f} | {s['weeks_of_atomizing']:.1f} | "
                     f"{s['builds']:.0f} | {s['days_of_printing']:.0f} | {s['reuse_full_pass_inhouse']:,.0f} | {rb} |")
    return "\n".join(L) + "\n"


def main():
    OUT.mkdir(exist_ok=True)
    jobs = [(plan, level) for plan in PLAN_NAMES for level in LEVELS]
    with ProcessPoolExecutor(4) as ex:
        plans = list(ex.map(score_plan, jobs))
        oem = dict(ex.map(score_oem, LEVELS))
    summary = {"plans": {f"{r['plan']}/{r['level']}": r for r in plans}, "oem": oem, "ledger": ledger_numbers()}
    (OUT / "plan_summary.json").write_text(json.dumps(summary))
    (OUT / "plan_tables.md").write_text(tables(summary))
    print((OUT / "plan_tables.md").read_text())


if __name__ == "__main__":
    sys.exit(main())
