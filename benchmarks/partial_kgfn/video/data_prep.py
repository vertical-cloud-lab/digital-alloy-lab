"""Extract, from the committed runs, everything the video draws (issue 343 and 464 campaigns).

Nothing here is simulated or smoothed: per-seed curves are the step functions the analyses use
(``orc/analyze.py``'s ``step_at``, ``orc/pkgfn_analyze.py``'s ``value_at``), on a finer grid.
Every summary number the video quotes is copied from the committed summaries
(``orc/results_pkgfn/summary.json``, ``orc/results_followup/summary.json``,
``orc/results_reuse/summary.json``) so the number check can compare the two.

Scene 2's MAP GP with BoTorch's current default priors is the audit's rerun on the same 48 seeds,
read from git at the audit's commit (``AUDIT_COMMIT``, on the branch
``claude/issue-464-20261225-1151``; fetch it first) rather than copied into this branch.
Scene 4's EIFN that reuses powder is PR 468's reuse-only arm (``orc/results_reuse``), and its
random search the whole-pass arm (``orc/results_random``), both through ``orc/reuse_analyze.py``.

Run from the repo root (needs numpy and scipy, and the audit's commit in the local clone):

    git fetch origin claude/issue-464-20261225-1151
    python -m benchmarks.partial_kgfn.video.data_prep

Writes ``benchmarks/partial_kgfn/video/data/video_data.json``.
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

from benchmarks.partial_kgfn.orc import analyze as A  # noqa: E402
from benchmarks.partial_kgfn.orc import followup_analyze as FU  # noqa: E402
from benchmarks.partial_kgfn.orc import pkgfn_analyze as PK  # noqa: E402
from benchmarks.partial_kgfn.orc import reuse_analyze as RA  # noqa: E402

OUT = Path(__file__).resolve().parent / "data" / "video_data.json"
AUDIT_COMMIT = "645d0adf3a45dd263487e0ffa79f1b87bdf3a017"   # the audit's AUDIT.md at 645d0ad
AUDIT_MAP = "benchmarks/partial_kgfn/audit/map_rerun_raw/lpbf/eifn/q1/pending_map_dimscaled_seed{}.json"
GRID = np.round(np.arange(0.0, 24.0 + 1e-9, 0.05), 2)  # full evaluations after the 16-point design


def pk_curve(r: dict, key: str) -> np.ndarray:
    """pkgfn_analyze.value_at on a whole grid: log10 regret after n full evaluations' worth of cost."""
    h = r["history"]
    x = np.array([e["cost"] for e in h], dtype=float) / PK.own_full(r) - PK.N_INIT
    y = np.log10(np.maximum([e[key] for e in h], A.FLOOR))
    spent = x[-1] >= PK.EVALS - 1e-9
    return A.step_at(x, y, GRID, hold=spent or not r.get("truncated"))


def r4(v):
    return None if v is None or (isinstance(v, float) and np.isnan(v)) else round(float(v), 4)


def section4(arms: dict, out: dict) -> None:
    keep = {"pkgfn_long": "pKGFN (a)", "pkgfn_d_long": "pKGFN (d)", "eifn_sab": "EIFN, new powder",
            "reuse": "EIFN, reuse", "random": "random search"}
    curves = {}
    for arm in keep:
        runs = arms[arm]
        M = np.array([pk_curve(runs[s], "regret_refined") for s in sorted(runs)])
        curves[arm] = {"seeds": sorted(runs), "log10": [[r4(v) for v in row] for row in M],
                       "geo_log10": [r4(v) for v in np.nanmean(M, axis=0)],
                       "n": [int(v) for v in (~np.isnan(M)).sum(axis=0)]}
    out["s4"] = {"grid": GRID.tolist(), "curves": curves, "labels": keep}
    keys = ("n", "mean", "lo", "hi", "p", "a_better", "b_better", "d", "seeds")
    # the paired per-seed differences the tables report, recomputed here for the dot strips
    pairs, reuse = {}, {}
    for n in (16, 24):
        c = PK.paired(arms["pkgfn_long"], arms["eifn_sab"], n, "regret_refined", "regret_refined")
        pairs[str(n)] = {k: c[k] for k in keys}
        c = PK.paired(arms["pkgfn_long"], arms["reuse"], n, "regret_refined", "regret_refined")
        reuse[str(n)] = {k: c[k] for k in keys}
    out["s4"]["paired_a_eifn"] = pairs
    out["s4"]["paired_a_reuse"] = reuse
    # the main comparison fixed before the reuse runs: each seed's mean of pKGFN (a) minus EIFN reuse
    # only over budgets 12 to 24, on both scores (reuse_analyze.band), and pKGFN (d)'s
    band = {}
    for key in ("regret_refined", "regret_recommended"):
        c = RA.band(arms["pkgfn_long"], arms["reuse"], key, key)
        band[key] = {k: c[k] for k in keys + ("ratio",)}
    c = RA.band(arms["pkgfn_d_long"], arms["reuse"], "regret_refined", "regret_refined")
    band["d_refined"] = {k: c[k] for k in keys + ("ratio",)}
    out["s4"]["band_a_reuse"] = band


def campaign_rule(runs: dict) -> dict:
    """The typical run for the step-by-step replay: of the 48 pKGFN (a) runs, the one whose
    share of spend by group is closest (L1) to the mean share over all 48."""
    seeds = sorted(runs)
    share = np.array([np.array(runs[s]["spend"], float) / sum(runs[s]["spend"]) for s in seeds])
    mean = share.mean(axis=0)
    dist = np.abs(share - mean).sum(axis=1)
    order = np.argsort(dist)
    final = {s: pk_curve(runs[s], "regret_refined")[-1] for s in seeds}
    rank = sorted(seeds, key=lambda s: final[s])
    pick = seeds[int(order[0])]
    return {"seed": pick, "l1": float(dist[order[0]]), "runner_up": [seeds[int(i)] for i in order[1:4]],
            "runner_up_l1": [float(dist[i]) for i in order[1:4]], "mean_share": mean.tolist(),
            "share": share[int(order[0])].tolist(), "final_rank": rank.index(pick) + 1, "n": len(seeds),
            "final_log10": float(final[pick]),
            "median_final_log10": float(np.median(list(final.values())))}


def campaign(arms: dict, out: dict) -> None:
    runs = arms["pkgfn_long"]
    rule = campaign_rule(runs)
    s = rule["seed"]
    r = runs[s]
    recs = r["records"]
    h = r["history"]
    kids: dict[int, list[int]] = {}
    for i, rec in enumerate(recs):
        kids.setdefault(rec["parent"], []).append(i)
    steps = []
    rec_of_batch = {rec["batch"]: i for i, rec in enumerate(recs) if rec["batch"] > 0}
    for e in h[1:]:
        i = rec_of_batch.get(e["batch"])
        steps.append({"b": e["batch"], "g": e["group"], "x": round(e["cost"] / PK.own_full(r) - PK.N_INIT, 4),
                      "cost": e["cost"], "reg": r4(np.log10(max(e["regret_refined"], A.FLOOR))),
                      "rec": i, "parent": e.get("parent"), "kgpc": e.get("kg_per_cost")})
    # each composition the run screened itself (CALPHAD records with batch > 0): when, and how far
    # its lineage went (the furthest group of any descendant)
    comps = []
    for c, rec in enumerate(recs):
        if rec["group"] != "calphad" or rec["batch"] == 0:
            continue
        todo, deep, first_powder = list(kids.get(c, [])), "calphad", None
        while todo:
            j = todo.pop()
            if PK.GROUPS.index(recs[j]["group"]) > PK.GROUPS.index(deep):
                deep = recs[j]["group"]
            if recs[j]["group"] == "powder":
                first_powder = min(first_powder or 10 ** 9, recs[j]["batch"])
            todo += kids.get(j, [])
        comps.append({"rec": c, "b": rec["batch"], "furthest": deep, "powder_batch": first_powder})
    design = [{"rec": i, "group": rec["group"], "parent": rec["parent"]} for i, rec in enumerate(recs) if rec["batch"] == 0]
    e = arms["eifn_sab"][s]
    eifn = [{"x": round(q["cost"] / PK.own_full(e) - PK.N_INIT, 4),
             "reg": r4(np.log10(max(q["regret_refined"], A.FLOOR)))} for q in e["history"]]
    out["s5"] = {"rule": rule, "seed": s, "steps": steps, "comps": comps, "n_records": len(recs),
                 "design_records": len(design), "group_costs": r["group_costs"], "full_cost": r["full_cost"],
                 "spend": r["spend"], "n_eval": r["n_eval"], "eifn": eifn,
                 "pk_curve": [r4(v) for v in pk_curve(r, "regret_refined")],
                 "eifn_curve": [r4(v) for v in pk_curve(e, "regret_refined")]}


def audit_map_runs() -> dict[int, dict]:
    """The audit's EIFN runs on the LPBF network with a MAP GP under BoTorch's current default priors
    (``dimscaled``; 48 seeds, same design, budget and score as C's arms), read from git at the audit's
    commit rather than copied into this branch."""
    runs = {}
    for s in range(48):
        txt = subprocess.run(["git", "show", f"{AUDIT_COMMIT}:{AUDIT_MAP.format(s)}"], cwd=ROOT, check=True,
                             capture_output=True, text=True).stdout
        runs[s] = json.loads(txt)
    return runs


def section2(out: dict) -> None:
    """C (third session): EIFN at q = 1 on the LPBF network with (a), (d) and a MAP GP; the MAP GP
    drawn is the audit's rerun with BoTorch's current default priors (the published arm had the
    pre-0.12 priors, kept here for the number check)."""
    f = FU.RES / "c_lpbf"
    arms = {"pending": "(a) aligned draws", "pending_point": "(d) median model", "pending_map": "MAP GP, pre-0.12 priors",
            "map_current": "MAP GP, current priors"}
    cost = (16 + np.arange(0, 25)) * 1051.0
    loaded = {n: FU.load(f, 1, n) for n in ("pending", "pending_point", "pending_map")}
    loaded["map_current"] = audit_map_runs()
    res = {}
    for name in arms:
        runs = loaded[name]
        M = np.array([A.curve(runs[s], "eifn", cost, "cost", key="regret_best_observed") for s in sorted(runs)])
        res[name] = {"seeds": sorted(runs), "log10": [[r4(v) for v in row] for row in M],
                     "geo_log10": [r4(v) for v in M.mean(axis=0)]}
    a, d, m, mc = (loaded[n] for n in arms)
    keys = ("n", "mean", "lo", "hi", "p", "a_better", "b_better")
    pa = FU.paired(a, d, 42040.0, "regret_best_observed")
    pm = FU.paired(a, m, 42040.0, "regret_best_observed")
    pc = FU.paired(a, mc, 42040.0, "regret_best_observed")
    out["s2"] = {"x": list(range(25)), "labels": arms, "curves": res, "audit_commit": AUDIT_COMMIT,
                 "paired": {"a-d": {k: pa[k] for k in keys}, "a-map": {k: pm[k] for k in keys},
                            "a-map_current": {k: pc[k] for k in keys}}}


def section3(out: dict) -> None:
    """Paired per-seed differences, MC pending points minus exact fantasy models (EIFN, Manu,
    local starts) at cost 2240: q = 8 on seeds 0-47 (second session) and 48-95 (A, the fixed
    test), and q = 12 and 24 (B)."""
    strips = {}
    old_P, old_F = FU.load(FU.OLD, 8, "pending_local"), FU.load(FU.OLD2, 8, "fantasy_local")
    strips["q8_old"] = FU.paired(old_P, old_F, FU.BUDGET)
    f = FU.RES / "a_q8"
    strips["q8_new"] = FU.paired(FU.load(f, 8, "pending_local"), FU.load(f, 8, "fantasy_local"), FU.BUDGET)
    f = FU.RES / "b_qlarge"
    for q in (12, 24):
        strips[f"q{q}"] = FU.paired(FU.load(f, q, "pending_local"), FU.load(f, q, "fantasy_local"), FU.BUDGET)
    out["s3"] = {k: {kk: c[kk] for kk in ("n", "mean", "lo", "hi", "p", "a_better", "b_better", "ties", "d", "seeds")}
                 for k, c in strips.items()}


def main() -> None:
    out: dict = {"source_commit": "79be2767", "audit_commit": AUDIT_COMMIT[:7]}
    arms = RA.arms()   # pkgfn_analyze.arms() (the resumed runs merged into pkgfn_long), random search, the reuse arms
    section4(arms, out)
    campaign(arms, out)
    section2(out)
    section3(out)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(out, separators=(",", ":")))
    s4 = out["s4"]["curves"]
    for arm, c in s4.items():
        idx = [int(np.argmin(np.abs(GRID - b))) for b in PK.BUDGETS]
        print(arm, [round(10 ** c["geo_log10"][i] * 1e3, 1) if c["geo_log10"][i] is not None else None for i in idx],
              "n", [c["n"][i] for i in idx])
    for n, c in out["s4"]["paired_a_eifn"].items():
        print(f"(a)-EIFN refined at {n}: {c['mean']:+.2f} [{c['lo']:+.2f}, {c['hi']:+.2f}] p={c['p']:.4f} "
              f"{c['a_better']}/{c['b_better']} n={c['n']}")
    for n, c in out["s4"]["paired_a_reuse"].items():
        print(f"(a)-reuse refined at {n}: {c['mean']:+.3f} [{c['lo']:+.2f}, {c['hi']:+.2f}] p={c['p']:.4f} "
              f"{c['a_better']}/{c['b_better']} n={c['n']} ratio {10 ** -c['mean']:.3f}")
    for k, c in out["s4"]["band_a_reuse"].items():
        print(f"band 12-24 {k}: {c['mean']:+.3f} [{c['lo']:+.2f}, {c['hi']:+.2f}] p={c['p']:.4f} "
              f"{c['a_better']}/{c['b_better']} n={c['n']} ratio {c['ratio']:.3f}")
    print("campaign rule:", {k: v for k, v in out["s5"]["rule"].items() if k not in ("mean_share", "share")})
    print("campaign steps", len(out["s5"]["steps"]), "comps", len(out["s5"]["comps"]),
          "atomized", sum(c["powder_batch"] is not None for c in out["s5"]["comps"]))
    for k, c in out["s2"]["paired"].items():
        print("C", k, f"{c['mean']:+.2f} [{c['lo']:+.2f}, {c['hi']:+.2f}] p={c['p']:.4f} n={c['n']}")
    print("C geo final", {k: round(10 ** v["geo_log10"][-1], 5) for k, v in out["s2"]["curves"].items()})
    for k, c in out["s3"].items():
        print("s3", k, f"{c['mean']:+.2f} [{c['lo']:+.2f}, {c['hi']:+.2f}] p={c['p']:.4f} n={c['n']} "
              f"fantasy better {c['b_better']} pending better {c['a_better']}")
    print("wrote", OUT, OUT.stat().st_size // 1024, "kB")


if __name__ == "__main__":
    main()
