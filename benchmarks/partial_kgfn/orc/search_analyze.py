"""Analysis of PR 468's check of issue 464: random search, and pKGFN with a full candidate search.

Reads the random-search arms (``results_random/random/q1/{full,steps}_seed*.json``,
``random_lpbf.py``), the same-state comparisons and whole runs of the full search
(``results_search/same_state/*.json``, ``results_search/runs/*.json``, ``pkgfn_search.py``) and
issue 464's stored arms (``pkgfn_analyze.arms()``), and writes ``results_search/tables.md`` and
``results_search/summary.json``. Statistics are ``pkgfn_analyze``'s: log10 regret floored at 1e-6,
geometric means over seeds, paired per-seed differences with 95% bootstrap intervals and sign-flip
p-values, at 2, 4, 8, 12, 16, 20 and 24 full evaluations after the 16-point design.

Run from the repo root::

    python -m benchmarks.partial_kgfn.orc.search_analyze
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

from benchmarks.partial_kgfn.orc import pkgfn_analyze as PA  # noqa: E402

HERE = Path(__file__).resolve().parent
RANDOM = HERE / "results_random" / "random" / "q1"
SEARCH = HERE / "results_search"
GROUPS = PA.GROUPS
KEYS = (("regret_refined", "refined"), ("regret_recommended", "C's rule"))
STORED = (("pkgfn_long", "pKGFN (a)"), ("pkgfn_d_long", "pKGFN (d)"), ("eifn_sab", "EIFN, sample_around_best"),
          ("eifn_c", "EIFN, C's runs"))


def load_random(arm: str) -> dict[int, dict]:
    out = {}
    for f in sorted(RANDOM.glob(f"{arm}_seed*.json")):
        out[int(f.stem.rsplit("_seed", 1)[1])] = json.loads(f.read_text())
    return out


def fmt_c(c: dict) -> str:
    if not c.get("n"):
        return "n/a"
    return f"{c['mean']:+.2f} [{c['lo']:+.2f}, {c['hi']:+.2f}], p {PA.fmt_p(c['p'])}, {c['a_better']}/{c['n']}"


def random_tables(A_: dict, R: dict[str, dict], summary: dict) -> list[str]:
    L = ["## Random search (48 seeds)", "",
         "Geometric-mean regret at each budget (full evaluations after the design), with the number of "
         "seeds. `full`: 24 uniformly random full evaluations, scored by EIFN's rule; `steps`: uniformly random "
         "single steps (a random group that can run, a random eligible parent, random new inputs), scored by "
         "pKGFN's rule (`random_lpbf.py`).", ""]
    arms_ = [(f"random_{k}", f"Random, {'whole passes' if k == 'full' else 'single steps'}") for k in R] + list(STORED)
    runs = {**{f"random_{k}": v for k, v in R.items()}, **{k: A_[k] for k, _ in STORED}}
    summary["random"] = {"geo": {}, "paired": {}}
    for key, kname in KEYS:
        L += [f"**{kname}**", "", "| arm | " + " | ".join(str(n) for n in PA.PAIRED) + " |",
              "|---|" + "---|" * len(PA.PAIRED)]
        for arm, label in arms_:
            cells = []
            for n in PA.PAIRED:
                g, lo, hi, k = PA.geo(runs[arm], n, key)
                summary["random"]["geo"].setdefault(arm, {}).setdefault(key, {})[n] = [g, lo, hi, k]
                cells.append("n/a" if not k else f"{g:.2g} ({k})")
            L.append(f"| {label} | " + " | ".join(cells) + " |")
        L.append("")
    for base in R:
        b = f"random_{base}"
        L += [f"**Paired against random search ({'whole passes' if base == 'full' else 'single steps'}):** "
              "mean log10 regret difference (arm minus random) [95% interval], sign-flip p, and seeds where the "
              "arm was lower / seeds compared. Negative favors the arm.", ""]
        for key, kname in KEYS:
            L += [f"*{kname}*", "", "| arm − random | " + " | ".join(str(n) for n in PA.PAIRED) + " |",
                  "|---|" + "---|" * len(PA.PAIRED)]
            for arm, label in STORED + ((("random_steps", "Random, single steps"),) if base == "full" and "steps" in R
                                         else ()):
                cells = []
                for n in PA.PAIRED:
                    c = PA.paired(runs[arm], runs[b], n, key, key)
                    c.pop("d", None), c.pop("seeds", None)
                    summary["random"]["paired"].setdefault(f"{arm}-{b}", {}).setdefault(key, {})[n] = c
                    cells.append(fmt_c(c))
                L.append(f"| {label} | " + " | ".join(cells) + " |")
            L.append("")
    return L


def same_state_tables(summary: dict) -> list[str]:
    files = sorted((SEARCH / "same_state").glob("*.json"))
    if not files:
        return []
    S = [json.loads(f.read_text()) for f in files]
    S.sort(key=lambda r: (r["seed"], r["t"]))
    L = ["## The same states under four searches", "",
         "Each row is a saved state of a stored pKGFN (a) run (the state after step t, rebuilt from its records "
         "with its own NUTS seeds; the 16-candidate search reproduces the logged next step). Searches: **16** "
         "(the runs' 16 candidates per group), **16+grad** (those refined with L-BFGS-B), **all parents** "
         "(every eligible parent at the starting inputs, no gradient step), **full** (both). The chosen group "
         "and its knowledge gradient per dollar (×1e-6) under each search; \"same\" marks the 16-candidate choice.", "",
         "| seed | step | full evals | compositions | 16 | 16+grad | all parents | full | refined parents | s16 = log | search time |",
         "|---|---|---|---|---|---|---|---|---|---|---|"]
    rows = []
    for r in S:
        c = r["choice"]
        def cell(p):
            if not c.get(p, {}).get("group"):
                return "n/a"
            same = " (same)" if p != "s16" and c[p]["group"] == c["s16"]["group"] else ""
            return f"{c[p]['group']} {c[p]['kg_per_cost'] * 1e6:.3g}{same}"
        nref = {g: s.get("n_refined") for g, s in r["searches"].items() if s.get("n_refined") is not None}
        L.append(f"| {r['seed']} | {r['t']} | {r['x_full']:.1f} | {r['n_records']['calphad']} | {cell('s16')} | "
                 f"{cell('s16_grad')} | {cell('all')} | {cell('full')} | "
                 f"{'all' if not r['opts'].get('refine_top') else 'best ' + str(r['opts']['refine_top'])} | "
                 f"{'yes' if r['s16_matches_log'] else 'no'} | {r['seconds']['search'] / 60:.0f} min |")
        rows.append({"seed": r["seed"], "t": r["t"], "x": r["x_full"], "compositions": r["n_records"]["calphad"],
                     "choice": {p: c[p].get("group") for p in c}, "s16_matches_log": r["s16_matches_log"],
                     "group_changes": {p: c[p].get("group") != c["s16"]["group"] for p in c if c[p].get("group")},
                     "input_changes": {p: (c[p].get("parent"), c[p].get("own")) != (c["s16"].get("parent"),
                                                                                     c["s16"].get("own"))
                                       for p in c if c[p].get("group")},
                     "search_seconds": r["seconds"]["search"], "refine_top": r["opts"].get("refine_top")})
    L += ["", "**Per group, over the states:** the best knowledge gradient per dollar under each search divided by "
          "the 16-candidate search's (median and range over the states where the group had candidates and a "
          "positive 16-candidate value), and for atomization (powder), how far it was from being chosen: the chosen "
          "group's value divided by powder's, under the 16-candidate and the full search (median, range).", "",
          "| group | 16+grad ÷ 16 | all parents ÷ 16 | full ÷ 16 | states |", "|---|---|---|---|---|"]
    ratios = {}
    for g in GROUPS:
        rr = {p: [] for p in ("s16_grad", "all", "full")}
        for r in S:
            s = r["searches"].get(g, {})
            v16 = s.get("s16", {}).get("kg_per_cost")
            if not s.get("s16", {}).get("n") or v16 is None or v16 <= 0:
                continue
            for p in rr:
                if s.get(p, {}).get("kg_per_cost") is not None:
                    rr[p].append(s[p]["kg_per_cost"] / v16)
        ratios[g] = rr
        if rr["full"]:
            f = lambda v: f"{np.median(v):.2f} ({min(v):.2f}–{max(v):.2f})" if v else "n/a"  # noqa: E731
            L.append(f"| {g} | {f(rr['s16_grad'])} | {f(rr['all'])} | {f(rr['full'])} | {len(rr['full'])} |")
    gap = {"s16": [], "full": []}
    for r in S:
        for p in gap:
            ch = r["choice"].get(p, {})
            pw = r["searches"].get("powder", {}).get(p, {})
            if ch.get("kg_per_cost") and pw.get("kg_per_cost") and pw["kg_per_cost"] > 0:
                gap[p].append(ch["kg_per_cost"] / pw["kg_per_cost"])
    L += ["", f"Chosen ÷ powder: 16-candidate search median {np.median(gap['s16']):.3g} "
          f"(range {min(gap['s16']):.3g}–{max(gap['s16']):.3g}, {len(gap['s16'])} states with a positive powder value); "
          f"full search median {np.median(gap['full']):.3g} (range {min(gap['full']):.3g}–{max(gap['full']):.3g}, "
          f"{len(gap['full'])} states)." if gap["s16"] and gap["full"] else "", ""]
    n = len(rows)
    summary["same_state"] = {"states": rows, "ratios": ratios, "powder_gap": gap,
                             "group_changes": {p: sum(r["group_changes"].get(p, False) for r in rows)
                                               for p in ("s16_grad", "all", "full")},
                             "input_changes": {p: sum(r["input_changes"].get(p, False) for r in rows)
                                               for p in ("s16_grad", "all", "full")}, "n": n}
    gc, ic = summary["same_state"]["group_changes"], summary["same_state"]["input_changes"]
    L += [f"Over the {n} states, the chosen **group** changed in {gc['s16_grad']} (16+grad), {gc['all']} (all parents) "
          f"and {gc['full']} (full); the chosen **parent or inputs** changed in {ic['s16_grad']}, {ic['all']} and "
          f"{ic['full']}.", ""]
    return L


def run_tables(A_: dict, summary: dict) -> list[str]:
    files = sorted((SEARCH / "runs").glob("full_search_seed*.json"))
    if not files:
        return []
    L = ["## Whole runs with the full search", "",
         "pKGFN (a) from the same design, fits and seeds, choosing each step by the full search (every eligible "
         "parent scored; the gradient step from the best starts), against the stored run of the same seed (the "
         "16-candidate search). At every step the run also records what the 16-candidate search would have "
         "chosen at the same state.", "",
         "| seed | steps | full evals reached | groups chosen (cal/pow/ene/scan/the/den/mech) | stored run, same budget | "
         "steps where the 16-candidate choice differs in group | acquisition per step (full ÷ 16 here) |",
         "|---|---|---|---|---|---|---|"]
    out = {}
    for f in files:
        r = json.loads(f.read_text())
        s = r["seed"]
        h = r["history"]
        x_end = h[-1]["cost"] / r["full_cost"] - PA.N_INIT
        st = A_["pkgfn_long"].get(s)
        n_st = [0] * len(GROUPS)
        if st:
            for e in PA.steps_of(st):
                if e["cost"] / st["full_cost"] - PA.N_INIT <= x_end + 1e-9:
                    n_st[GROUPS.index(e["group"])] += 1
        diff = sum(e["s16_choice"]["group"] != e["group"] for e in h[1:])
        t_full = np.mean([e["acq_seconds"] for e in h[1:]]) if len(h) > 1 else float("nan")
        t16 = np.mean([sum(v["s16"].get("seconds", 0) for v in e["searches"].values()) for e in h[1:]]) if len(h) > 1 else float("nan")
        L.append(f"| {s} | {len(h) - 1} | {x_end:.2f} | {'/'.join(str(n) for n in r['n_eval'])} | "
                 f"{'/'.join(str(n) for n in n_st)} | {diff} of {len(h) - 1} | {t_full:.0f} s ({t_full / t16:.0f}×) |")
        regs = {}
        for key, _ in KEYS:
            for n in [b for b in PA.BUDGETS if b <= x_end + 1e-9]:
                regs.setdefault(key, {})[n] = [PA.value_at(r, n, key), PA.value_at(st, n, key) if st else None]
        out[s] = {"steps": len(h) - 1, "x_end": x_end, "n_eval": r["n_eval"], "stored_n_eval_same_budget": n_st,
                  "group_differs": diff, "acq_mean": t_full, "s16_mean": t16, "log10_regret": regs,
                  "truncated": r["truncated"], "total_seconds": r["total_seconds"]}
    L += ["", "log10 regret, full search vs the stored run of the same seed, at the budgets reached:", ""]
    for s, o in out.items():
        for key, kname in KEYS:
            cells = [f"{n}: {v[0]:.2f} vs {v[1]:.2f}" for n, v in o["log10_regret"].get(key, {}).items() if v[1] is not None]
            L.append(f"- seed {s}, {kname}: " + "; ".join(cells))
    summary["runs"] = out
    return L + [""]


def main() -> None:
    A_ = PA.arms()
    R = {k: v for k in ("full", "steps") if (v := load_random(k))}
    summary: dict = {}
    L = ["# PR 468: random search, and pKGFN with a full candidate search", "",
         "Written by `orc/search_analyze.py`. Synthetic node functions shaped like the lab's LPBF network, not lab data.", ""]
    if R:
        L += random_tables(A_, R, summary)
    L += same_state_tables(summary)
    L += run_tables(A_, summary)
    SEARCH.mkdir(parents=True, exist_ok=True)
    (SEARCH / "tables.md").write_text("\n".join(L) + "\n")
    (SEARCH / "summary.json").write_text(json.dumps(summary, indent=1, default=float))
    print("\n".join(L))


if __name__ == "__main__":
    main()
