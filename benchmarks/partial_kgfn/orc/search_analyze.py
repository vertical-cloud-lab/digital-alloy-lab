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
PLANNED_SEEDS = (0, 3, 6)  # the same states planned for PR 468's decision rule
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
        L.append(f"| {r['seed']}{'' if r['seed'] in PLANNED_SEEDS else ' (extra)'} | {r['t']} | {r['x_full']:.1f} | "
                 f"{r['n_records']['calphad']} | {cell('s16')} | "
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
    P = [r for r in S if r["seed"] in PLANNED_SEEDS]
    L += ["", "**Per group, over the planned states** (seeds 0, 3 and 6; the extra states of other seeds are in the "
          "rows above but not in these medians): the best knowledge gradient per dollar under each search divided by "
          "the 16-candidate search's (median and range over the states where the group had candidates and a "
          "positive 16-candidate value), and for atomization (powder), how far it was from being chosen: the chosen "
          "group's value divided by powder's, under the 16-candidate and the full search (median, range).", "",
          "| group | 16+grad ÷ 16 | all parents ÷ 16 | full ÷ 16 | states |", "|---|---|---|---|---|"]
    ratios = {}
    for g in GROUPS:
        rr = {p: [] for p in ("s16_grad", "all", "full")}
        for r in P:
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
    for r in P:
        for p in gap:
            ch = r["choice"].get(p, {})
            pw = r["searches"].get("powder", {}).get(p, {})
            if ch.get("kg_per_cost") and pw.get("kg_per_cost") and pw["kg_per_cost"] > 0:
                gap[p].append(ch["kg_per_cost"] / pw["kg_per_cost"])
    L += ["", f"Chosen ÷ powder: 16-candidate search median {np.median(gap['s16']):.3g} "
          f"(range {min(gap['s16']):.3g}–{max(gap['s16']):.3g}, {len(gap['s16'])} states with a positive powder value); "
          f"full search median {np.median(gap['full']):.3g} (range {min(gap['full']):.3g}–{max(gap['full']):.3g}, "
          f"{len(gap['full'])} states)." if gap["s16"] and gap["full"] else "", ""]
    planned = [w for w in rows if w["seed"] in PLANNED_SEEDS]
    extra = [w for w in rows if w["seed"] not in PLANNED_SEEDS]
    count = lambda ws, k: {p: sum(w[k].get(p, False) for w in ws) for p in ("s16_grad", "all", "full")}  # noqa: E731
    n = len(planned)
    summary["same_state"] = {"states": rows, "ratios": ratios, "powder_gap": gap,
                             "group_changes": count(planned, "group_changes"),
                             "input_changes": count(planned, "input_changes"), "n": n,
                             "extra": {"group_changes": count(extra, "group_changes"),
                                       "input_changes": count(extra, "input_changes"), "n": len(extra)}}
    gc, ic = summary["same_state"]["group_changes"], summary["same_state"]["input_changes"]
    L += [f"Over the {n} planned states, the chosen **group** changed in {gc['s16_grad']} (16+grad), {gc['all']} "
          f"(all parents) and {gc['full']} (full); the chosen **parent or inputs** changed in {ic['s16_grad']}, "
          f"{ic['all']} and {ic['full']}."]
    if extra:
        xg, xi = summary["same_state"]["extra"]["group_changes"], summary["same_state"]["extra"]["input_changes"]
        L[-1] += (f" In the {len(extra)} extra state{'s' if len(extra) > 1 else ''}: group {xg['s16_grad']}, {xg['all']} and {xg['full']}; parent "
                  f"or inputs {xi['s16_grad']}, {xi['all']} and {xi['full']}.")
    L += [""]
    L += fresh_tables(S, summary)
    return L


def fresh_tables(S: list[dict], summary: dict) -> list[str]:
    """The same comparisons with each search's best candidate re-scored out of sample (fresh
    fantasies, window draws and inner set; ``pkgfn_search.fresh_values``)."""
    S = [r for r in S if r.get("fresh")]
    if not S:
        return []
    parts = ("s16", "s16_grad", "all", "full")
    L = ["**Out of sample.** Each search maximizes the knowledge gradient under one set of 8 fantasies, so its "
         "best value is biased up, more so the more candidates it searched. Re-scored under 8 fresh sets "
         "(fresh fantasy normals, window draws and inner points; 64 fantasies in all), each search's best "
         "candidate per group, per dollar ×1e-6, mean ± standard error:", "",
         "| seed | step | group | 16: in sample / fresh | 16+grad | all parents | full |", "|---|---|---|---|---|---|---|"]
    ratios = {g: {p: [] for p in parts[1:]} for g in GROUPS}
    shrink = {p: [] for p in parts}
    fch = {p: 0 for p in parts[1:]}
    gap = {p: [] for p in parts}
    rows = []
    for r in S:
        fr, se = r["fresh"], r["searches"]
        planned = r["seed"] in PLANNED_SEEDS  # the aggregates count the planned states only
        best = {}
        for p in parts:
            cand = [(fr[g][p]["mean"], g) for g in fr if p in fr[g]]
            best[p] = max(cand)[1] if cand else None
        for p in parts[1:]:
            fch[p] += planned and best[p] != best["s16"]
        for p in parts:
            b, pw = best[p], fr.get("powder", {}).get(p)
            if planned and b and pw and pw["mean"] > 0:
                gap[p].append(fr[b][p]["mean"] / pw["mean"])
        for g in GROUPS:
            if g not in fr or "s16" not in fr[g]:
                continue
            f16 = fr[g]["s16"]["mean"]
            for p in parts:
                if planned and p in fr[g] and se[g].get(p, {}).get("kg_per_cost", 0) > 0:
                    shrink[p].append(fr[g][p]["mean"] / se[g][p]["kg_per_cost"])
            if planned and f16 > 0:
                for p in parts[1:]:
                    if p in fr[g]:
                        ratios[g][p].append(fr[g][p]["mean"] / f16)
            def cell(p):
                if p not in fr[g]:
                    return "n/a"
                v = fr[g][p]
                ins = se[g][p]["kg_per_cost"] * 1e6
                return (f"{ins:.3g} / " if p == "s16" else "") + f"{v['mean'] * 1e6:.3g} ± {(v['se'] or 0) * 1e6:.2g}"
            L.append(f"| {r['seed']}{'' if planned else ' (extra)'} | {r['t']} | {g} | "
                     + " | ".join(cell(p) for p in parts) + " |")
        rows.append({"seed": r["seed"], "t": r["t"], "choice_fresh": best})
    f = lambda v: f"{np.median(v):.2f} ({min(v):.2f}–{max(v):.2f}, {len(v)})" if v else "n/a"  # noqa: E731
    n_planned = sum(r["seed"] in PLANNED_SEEDS for r in S)
    L += ["", "Per group, over the planned states, each search's best re-scored out of sample, divided by the 16 "
          "candidates' best re-scored the same way (median, range, states):", "", "| group | 16+grad ÷ 16 | all parents ÷ 16 | full ÷ 16 |",
          "|---|---|---|---|"]
    for g in GROUPS:
        if any(ratios[g].values()):
            L.append(f"| {g} | " + " | ".join(f(ratios[g][p]) for p in parts[1:]) + " |")
    L += ["", "Out-of-sample value ÷ in-sample value of each search's best (median, range, group-states): "
          + "; ".join(f"{p} {f(shrink[p])}" for p in parts) + ".", "",
          "Choosing each search's group by the out-of-sample values instead, the group differs from the 16-candidate "
          f"search's in {fch['s16_grad']} (16+grad), {fch['all']} (all parents) and {fch['full']} (full) of {n_planned} "
          "planned states. "
          "Chosen ÷ powder out of sample: " + "; ".join(f"{p} {f(gap[p])}" for p in parts) + ".", ""]
    # PR 468's decision rule, fixed at 13:25 UTC on 2026-12-25 before the middle and late states
    # came in: the choices count as materially changed if the full search changes the chosen group
    # in at least 3 states both in sample and out of sample, or brings atomization within 2 times of
    # the chosen group's value out of sample in at least 2 states.
    L += ["**Per state, in sample and out of sample.** The group each search would choose by its in-sample "
          "values (as a step does), and by the out-of-sample values; and the chosen group's out-of-sample value "
          "divided by atomization's (\"≤ 0\": atomization's out-of-sample value was not positive).", "",
          "| seed | step | compositions | chosen, 16 → full (in sample) | chosen, 16 → full (out of sample) | "
          "chosen ÷ atomization, 16 / full (out of sample) | chosen ÷ atomization, 16 / full (in sample) |",
          "|---|---|---|---|---|---|---|"]
    both, near, x_both, x_near, n_extra = 0, 0, 0, 0, 0
    for r, row in zip(S, rows):
        c, fb = r["choice"], row["choice_fresh"]
        fr = r["fresh"]

        def pg(p):
            pw = fr.get("powder", {}).get(p, {}).get("mean")
            b = fb[p]
            if pw is None or b is None:
                return None, "n/a"
            if pw <= 0:
                return None, "≤ 0"
            v = fr[b][p]["mean"] / pw
            return v, f"{v:.3g}"

        def pg_in(p):
            pw = r["searches"].get("powder", {}).get(p, {}).get("kg_per_cost")
            if pw is None:
                return None, "n/a"
            if pw <= 0:
                return None, "≤ 0"
            v = c[p]["kg_per_cost"] / pw
            return v, f"{v:.3g}"

        ins = c["full"]["group"] != c["s16"]["group"]
        oos = fb["full"] != fb["s16"]
        v_full, s_full = pg("full")
        # the rule counts the 9 planned states (seeds 0, 3 and 6); later seeds' states are extra
        if r["seed"] in PLANNED_SEEDS:
            both += ins and oos
            near += v_full is not None and v_full <= 2
        else:
            x_both += ins and oos
            x_near += v_full is not None and v_full <= 2
            n_extra += 1
        i16, ifull = pg_in("s16"), pg_in("full")
        row.update({"group_change_in_sample": ins, "group_change_out_of_sample": oos, "powder_ratio_full": v_full,
                    "powder_ratio_in_sample": {"s16": i16[0], "full": ifull[0]}})
        L.append(f"| {r['seed']}{'' if r['seed'] in PLANNED_SEEDS else ' (extra)'} | {r['t']} | "
                 f"{r['n_records']['calphad']} | {c['s16']['group']} → {c['full']['group']}"
                 f"{' (changed)' if ins else ''} | {fb['s16']} → {fb['full']}{' (changed)' if oos else ''} | "
                 f"{pg('s16')[1]} / {s_full} | {i16[1]} / {ifull[1]} |")
    L += ["", f"**Decision rule** (fixed before the middle and late states came in, for the 9 planned states of seeds 0, "
          f"3 and 6): the full search changed the chosen group both in sample and out of sample in **{both}** of "
          f"{n_planned} states (material if at least 3), and brought atomization within 2 times of the chosen group out "
          f"of sample in **{near}** (material if at least 2)."
          + (f" The extra state{'s' if n_extra > 1 else ''} of other seeds, outside the rule: {x_both} and {x_near} "
             f"of {n_extra}." if n_extra else ""), ""]
    summary["same_state"]["fresh"] = {"ratios": ratios, "shrink": shrink, "group_changes": fch, "powder_gap": gap,
                                      "states": rows, "rule": {"group_both": both, "atomization_within_2": near,
                                                               "n": n_planned, "material": both >= 3 or near >= 2,
                                                               "extra": {"group_both": x_both, "atomization_within_2": x_near,
                                                                         "n": n_extra}}}
    return L


def stored_powder_gap(A_: dict, summary: dict) -> list[str]:
    """How far atomization was from being chosen in the stored pKGFN (a) runs (16 candidates):
    at each step where atomization's best knowledge gradient per dollar was positive and another
    group was chosen, the chosen group's value divided by atomization's, by third of the budget.
    Steps that a resumed run repeated from its log scored only the logged group, so they drop out."""
    rows = {0: [], 1: [], 2: []}
    n_steps = n_pow = 0
    for r in A_["pkgfn_long"].values():
        for e in PA.steps_of(r):
            n_steps += 1
            if e.get("group") == "powder":
                n_pow += 1
                continue
            pw = (e.get("by_group") or {}).get("powder", {}).get("kg_per_cost")
            if pw is None or pw <= 0 or not e.get("kg_per_cost"):
                continue
            x = e["cost"] / r["full_cost"] - PA.N_INIT
            rows[0 if x <= 8 else 1 if x <= 16 else 2].append(e["kg_per_cost"] / pw)
    allr = np.array(sum(rows.values(), []))
    if not len(allr):
        return []

    def st(v):
        v = np.array(v)
        return {"n": len(v), "median": float(np.median(v)), "p10": float(np.percentile(v, 10)),
                "p90": float(np.percentile(v, 90)),
                **{f"within{k:g}": float((v <= k).mean()) for k in (1.5, 2, 3, 5, 10)}}

    out = {"all": st(allr), **{f"third{k + 1}": st(v) for k, v in rows.items()}, "steps": n_steps, "powder_chosen": n_pow}
    summary["stored_powder_gap"] = out
    L = ["## How far atomization was from being chosen in the stored runs", "",
         f"pKGFN (a), 48 seeds, the 16-candidate search: at the {len(allr)} steps (of {n_steps}; atomization was chosen "
         f"at {n_pow}) where atomization's best knowledge gradient per dollar was positive and another group was chosen, "
         "the chosen group's value divided by atomization's. Steps a resumed run repeated from its log scored only the "
         "logged group and drop out.", "",
         "| budget | steps | median | 10th percentile | 90th percentile | within 1.5× | within 2× | within 3× | within 5× | within 10× |",
         "|---|---|---|---|---|---|---|---|---|---|"]
    for k, lab in (("all", "whole run"), ("third1", "0–8 full evaluations"), ("third2", "8–16"), ("third3", "16–24")):
        o = out[k]
        L.append(f"| {lab} | {o['n']} | {o['median']:.0f}× | {o['p10']:.1f}× | {o['p90']:.0f}× | "
                 + " | ".join(f"{100 * o[f'within{k:g}']:.1f}%" for k in (1.5, 2, 3, 5, 10)) + " |")
    return L + [""]


def checks_tables(summary: dict) -> list[str]:
    """The cheaper settings against more thorough ones at the same states
    (``results_search/checks/<name>/same_state/*.json`` against ``results_search/same_state``):
    per group, the best knowledge gradient per dollar in sample and re-scored out of sample."""
    root = SEARCH / "checks"
    if not root.exists():
        return []
    base = {(r["seed"], r["t"]): r for r in (json.loads(f.read_text()) for f in (SEARCH / "same_state").glob("*.json"))}
    L = ["## The cheaper settings against more thorough ones", "",
         "Each row is a group at a state where both ran: the best knowledge gradient per dollar (×1e-6) of the full "
         "search with the settings used above, and with the more thorough settings named in the first column; "
         "in sample and re-scored under the same 8 fresh fantasy sets (mean). The chosen group under each.", "",
         "| check | seed | step | group | used: in sample / fresh | thorough: in sample / fresh | thorough ÷ used, fresh | "
         "search time, used / thorough |", "|---|---|---|---|---|---|---|---|"]
    out = []
    for d in sorted(p for p in root.iterdir() if p.is_dir()):
        for f in sorted((d / "same_state").glob("*.json")):
            c = json.loads(f.read_text())
            b = base.get((c["seed"], c["t"]))
            if not b:
                continue
            groups = c["opts"].get("groups") or list(c["searches"])
            for g in groups:
                sb, sc = b["searches"].get(g, {}).get("full", {}), c["searches"].get(g, {}).get("full", {})
                if not sb.get("n") or not sc.get("n"):
                    continue
                fb = (b.get("fresh") or {}).get(g, {}).get("full", {}).get("mean")
                fc = (c.get("fresh") or {}).get(g, {}).get("full", {}).get("mean")
                ratio = fc / fb if fb and fc and fb > 0 else None
                out.append({"check": d.name, "seed": c["seed"], "t": c["t"], "group": g,
                            "used": [sb["kg_per_cost"], fb], "thorough": [sc["kg_per_cost"], fc], "fresh_ratio": ratio,
                            "seconds": [b["seconds"]["search"], c["seconds"]["search"]], "opts": c["opts"]})
                fmt = lambda v: "n/a" if v is None else f"{v * 1e6:.3g}"  # noqa: E731
                L.append(f"| {d.name} | {c['seed']} | {c['t']} | {g} | {fmt(sb['kg_per_cost'])} / {fmt(fb)} | "
                         f"{fmt(sc['kg_per_cost'])} / {fmt(fc)} | {'n/a' if ratio is None else f'{ratio:.2f}'} | "
                         f"{b['seconds']['search'] / 60:.0f} / {c['seconds']['search'] / 60:.0f} min |")
            if not c["opts"].get("groups"):
                L.append(f"| {d.name} | {c['seed']} | {c['t']} | *chosen* | {b['choice']['full']['group']} | "
                         f"{c['choice']['full']['group']} | | |")
    summary["checks"] = out
    return L + [""] if out else []


def compositions(recs: list[dict], b_end: int) -> dict:
    """CALPHAD records a run made up to step ``b_end`` (screened compositions), and how many of
    them it atomized by then."""
    kids: dict[int, list[int]] = {}
    for i, rec in enumerate(recs):
        if 0 < rec["batch"] <= b_end:
            kids.setdefault(rec["parent"], []).append(i)
    new = [i for i, rec in enumerate(recs) if rec["group"] == "calphad" and 0 < rec["batch"] <= b_end]
    atom = [i for i in new if any(recs[j]["group"] == "powder" for j in kids.get(i, []))]
    return {"screened": len(new), "atomized": len(atom), "stopped": len(new) - len(atom)}


def stored_records(seed: int) -> list[dict] | None:
    import gzip
    for f in (HERE / "results_pkgfn" / "pk_lpbf" / "pkgfn" / "q1" / f"pending_long_seed{seed}.json.gz",
              HERE / "results_pkgfn" / "resume" / "pk_lpbf" / "pkgfn" / "q1" / f"pending_long4_seed{seed}.json.gz"):
        if f.exists():
            return json.loads(gzip.decompress(f.read_bytes())).get("records")
    return None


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
        b_st = max((e["batch"] for e in (PA.steps_of(st) if st else [])
                    if e["cost"] / st["full_cost"] - PA.N_INIT <= x_end + 1e-9), default=0)
        recs_st = stored_records(s)
        comp = {"full": compositions(r["records"], h[-1]["batch"]),
                "stored": compositions(recs_st, b_st) if recs_st else None}
        first = None
        if st and len(h) > 1:
            e1, s1 = h[1]["s16_choice"], st["history"][1]
            first = {"group": [e1["group"], s1.get("group")], "kg_per_cost": [e1["kg_per_cost"], s1.get("kg_per_cost")]}
        gain = {}
        for g in GROUPS:
            ra, rf = [], []
            for e in h[1:]:
                v = e["searches"].get(g, {})
                v16 = v.get("s16", {}).get("kg_per_cost")
                if v16 and v16 > 0 and v.get("all", {}).get("kg_per_cost") is not None:
                    ra.append(v["all"]["kg_per_cost"] / v16)
                    rf.append(v["full"]["kg_per_cost"] / v16)
            if ra:
                gain[g] = {"all": float(np.median(ra)), "full": float(np.median(rf)), "n": len(ra)}
        t_full = np.mean([e["acq_seconds"] for e in h[1:]]) if len(h) > 1 else float("nan")
        t16 = np.mean([sum(v["s16"].get("seconds", 0) for v in e["searches"].values()) for e in h[1:]]) if len(h) > 1 else float("nan")
        L.append(f"| {s} | {len(h) - 1} | {x_end:.2f} | {'/'.join(str(n) for n in r['n_eval'])} | "
                 f"{'/'.join(str(n) for n in n_st)} | {diff} of {len(h) - 1} | {t_full:.0f} s ({t_full / t16:.0f}×) |")
        regs = {}
        for key, _ in KEYS:
            # the runs stopped before 2 full evaluations, so fractions of one too
            for n in sorted({b for b in PA.BUDGETS if b <= x_end + 1e-9}
                            | {b for b in (0.25, 0.5, 0.75, 1.0, 1.25, 1.5) if b <= x_end + 1e-9}):
                regs.setdefault(key, {})[n] = [PA.value_at(r, n, key), PA.value_at(st, n, key) if st else None]
        out[s] = {"compositions": comp, "step1_s16_vs_stored": first, "gain_over_16": gain,
                  "steps": len(h) - 1, "x_end": x_end, "n_eval": r["n_eval"], "stored_n_eval_same_budget": n_st,
                  "group_differs": diff, "acq_mean": t_full, "s16_mean": t16, "log10_regret": regs,
                  "truncated": r["truncated"], "total_seconds": r["total_seconds"]}
    L += ["", "Compositions screened (CALPHAD steps), atomized, and stopped at CALPHAD, in the full-search run and in "
          "the stored run up to the same budget; the 16-candidate search at step 1 (the same state in both) against "
          "the stored run's logged step 1; and per group, the median over steps of the best knowledge gradient per "
          "dollar from all parents (no gradient) and from the full search, each divided by the 16 candidates'.", ""]
    for s_, o in out.items():
        c = o["compositions"]
        st_c = c["stored"] or {}
        f1 = o["step1_s16_vs_stored"]
        L.append(f"- seed {s_}: screened / atomized / stopped: full search {c['full']['screened']} / {c['full']['atomized']} / "
                 f"{c['full']['stopped']}; stored run {st_c.get('screened')} / {st_c.get('atomized')} / {st_c.get('stopped')}. "
                 + (f"Step 1, 16 candidates here vs logged: {f1['group'][0]} {f1['kg_per_cost'][0]:.6g} vs "
                    f"{f1['group'][1]} {f1['kg_per_cost'][1]:.6g}. " if f1 else "")
                 + "Gain over 16 (all parents, full): " + "; ".join(
                     f"{g} {v['all']:.2f}, {v['full']:.2f} ({v['n']})" for g, v in o["gain_over_16"].items()))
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
    L += checks_tables(summary)
    L += stored_powder_gap(A_, summary)
    L += run_tables(A_, summary)
    SEARCH.mkdir(parents=True, exist_ok=True)
    (SEARCH / "tables.md").write_text("\n".join(L) + "\n")
    (SEARCH / "summary.json").write_text(json.dumps(summary, indent=1, default=float))
    print("\n".join(L))


if __name__ == "__main__":
    main()
