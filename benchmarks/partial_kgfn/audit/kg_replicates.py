"""Audit, second session: an attempt to disprove the knowledge-gradient finding (issue 464).

The finding (``kg_drift.py``) says that much of the value pKGFN logs as a knowledge gradient is
``drift`` (the change of the inner value at the current maximizer, which carries no information
about what to measure) and that the step it takes is within the estimator's own error. Two
things could make that wrong, and neither is tested by splitting one 8-fantasy estimate:

1. Every candidate of a step shares the same 8 fantasy normals (common random numbers), so the
   *ranking* of candidates can be stable even when each value's standard error is as large as
   the value.
2. The drift could be a fixed offset of the estimator (the equal-weight mixture with plug-in
   means is not a martingale) and not noise; a fixed offset shared by the candidates of a group
   would not change which one is picked within the group.

So this script repeats the acquisition step of a published pKGFN (a) run ``R`` times, with the
state, recommendation, inner set, candidates and window draws exactly as the run had them and
only the fantasy normals redrawn (replicate 0 uses the run's own). It records every candidate's
kg and drift in every replicate. ``--summary`` then reports

* how often two replicates pick the same group and the same candidate (the code's rule: largest
  kg per cost; and the same with the drift removed: largest gain per cost);
* how often a replicate's pick is the pick of all replicates pooled (8 R fantasies);
* the spread of a candidate's kg and gain across replicates next to their means;
* whether the pooled drift differs from 0 (a fixed offset) or averages out (noise).

Run from the repo root (R = 8: 8 to 20 minutes a state on one core):
    OMP_NUM_THREADS=1 python -W ignore -m benchmarks.partial_kgfn.audit.kg_replicates 0 0 8
    OMP_NUM_THREADS=1 python -W ignore -m benchmarks.partial_kgfn.audit.kg_replicates 0 budget 8
    python -m benchmarks.partial_kgfn.audit.kg_replicates --summary
Appends to ``kg_replicates.jsonl``; ``--summary`` writes ``kg_replicates_output.md``.
"""

from __future__ import annotations

import json
import sys
import time
from collections import Counter
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROWS = HERE / "kg_replicates.jsonl"
OUT = HERE / "kg_replicates_output.md"


def one_state(seed: int, which: str, R: int) -> dict:
    import torch
    from botorch.utils.sampling import draw_sobol_normal_samples

    from benchmarks.partial_kgfn import mcmc_batch as mb
    from benchmarks.partial_kgfn import pkgfn_lpbf as pk
    from benchmarks.partial_kgfn.audit import pkgfn_review_common as c
    from benchmarks.partial_kgfn.audit.pkgfn_review_kg_late import kg_and_drift
    from benchmarks.partial_kgfn.audit.pkgfn_review_rebuild import THREADS as rebuild_threads
    from benchmarks.partial_kgfn.audit.pkgfn_review_rebuild import rebuild
    from benchmarks.partial_kgfn.mcmc_network import num_draws
    from benchmarks.partial_kgfn.orc.lpbf import _plugin_objective

    torch.set_num_threads(1)
    run = c.long_runs()[seed]
    h = run["history"]
    if which == "budget":
        step = max(i for i, e in enumerate(h) if e["cost"] <= run["budget"])
    else:
        step = int(which)
    prob, lin, models, _ = rebuild(seed, step, run, max_seconds=0.0)
    if models is None:
        raise SystemExit("this state's NUTS draws are not cached: run pkgfn_review_rebuild for it first")
    a = c.args()
    x_rec = torch.tensor(h[step]["x_refined"], dtype=torch.double)
    s = 1000 * seed + step + 1  # the run's seed for its next step
    cf = torch.arange(a.fantasies) % num_draws(models[0])
    xi = draw_sobol_normal_samples(d=2, n=a.window_draws, dtype=torch.double, seed=s + 41)
    X_base = lin.completions(x_rec)
    with torch.no_grad():
        score = _plugin_objective(models, prob, X_base)
    X_inner = pk.inner_set(models, prob, X_base, x_rec, a.grid, a.inner_local, a.sab_sigma, s + 17)
    gen = torch.Generator().manual_seed(s)
    costs = pk.group_costs()
    nxt = h[step + 1] if step + 1 < len(h) else None
    groups = {}
    for g, name in enumerate(pk.GROUPS):
        cands = pk.group_candidates(lin, g, x_rec, score, a.n_cand, a.sab_sigma, gen, sobol_seed=s + 1 + g)
        if cands:
            nodes = pk.GROUP_NODES[g]
            groups[name] = {"g": g, "nodes": nodes, "kind": [k for _, _, k in cands],
                            "inputs": {k: torch.stack([lin.node_input(k, r, u) for r, u, _ in cands]) for k in nodes}}
    row = {"seed": seed, "step": step, "state": which if which == "budget" else f"step{step}",
           "cost": h[step]["cost"], "logged_group": nxt["group"] if nxt else None,
           "logged_kg_per_cost": nxt["kg_per_cost"] if nxt else None, "R": R, "fantasies": a.fantasies,
           "logged_by_group": {n: v.get("kg_per_cost") for n, v in nxt["by_group"].items()} if nxt else None,
           "logged_step_replayed": bool(nxt.get("replayed")) if nxt else None,
           "rebuild_threads": rebuild_threads,
           "groups": {n: {"cost": float(costs[v["g"]]), "kind": v["kind"], "kg": [], "drift": []}
                      for n, v in groups.items()}}
    t0 = time.perf_counter()
    for r in range(R):
        zseed = s + 31 if r == 0 else 900_000_000 + 7919 * r + s
        z = mb.fantasy_normals(a.fantasies, 1, prob.n_nodes, seed=zseed)
        for n, v in groups.items():
            kg, drift, _ = kg_and_drift(models, prob, v["nodes"], v["inputs"], X_inner, z, cf, 2, xi)
            row["groups"][n]["kg"].append(kg.tolist())
            row["groups"][n]["drift"].append(drift.tolist())
        p = pick(row, r, "kg")
        if r == 0 and row["logged_by_group"]:  # how close the rebuilt state is to the run's own, group by group
            for n, g in row["groups"].items():
                lg = row["logged_by_group"].get(n)
                print(f"    {n}: rebuilt best kg/cost {max(g['kg'][0]) / g['cost']:+.4e}, logged "
                      + (f"{lg:+.4e}" if lg is not None else "not stored (step replayed from a log)"), flush=True)
        print(f"seed {seed} step {step} replicate {r}: picks {p[0]} #{p[1]} (kg/cost {p[2]:+.3e})"
              + (f"; the run logged {row['logged_group']} ({row['logged_kg_per_cost']:+.3e})" if r == 0 else "")
              + f"; {time.perf_counter() - t0:.0f} s", flush=True)
    row["seconds"] = time.perf_counter() - t0
    return row


def pick(row: dict, r, rule: str, exclude: int | None = None) -> tuple[str, int, float]:
    """(group, candidate, value per cost) with the largest value per cost in replicate ``r``
    (``r = None``: the replicates pooled, leaving out ``exclude``)."""
    best = ("", -1, -np.inf)
    for n, g in row["groups"].items():
        kg, dr = np.array(g["kg"]), np.array(g["drift"])
        v = kg if rule == "kg" else kg - dr
        if r is None:
            keep = [i for i in range(v.shape[0]) if i != exclude]
            v = v[keep].mean(0)
        else:
            v = v[r]
        i = int(v.argmax())
        if v[i] / g["cost"] > best[2]:
            best = (n, i, float(v[i] / g["cost"]))
    return best


def _class(r: dict) -> str:
    return "start" if r["step"] == 0 else "budget" if r["state"] == "budget" else "mid-run"


def summary() -> None:
    every = sorted((json.loads(line) for line in ROWS.read_text().splitlines() if line.strip()),
                   key=lambda r: (r["state"] == "budget", r["step"] > 0, r["seed"], r["step"]))
    # a state after step 0 is the run's own only if its NUTS refits used the run's 2 threads
    rows = [r for r in every if r["step"] == 0 or r.get("rebuild_threads") == 2]
    other = [r for r in every if not (r["step"] == 0 or r.get("rebuild_threads") == 2)]
    L = ["# Does pKGFN's step survive redrawing its 8 fantasies? (written by `kg_replicates.py`)", "",
         "Each row is one state of a published pKGFN (a) run, with its models, recommendation, inner set,",
         "candidates and window draws as the run had them. The acquisition step is repeated R times with only",
         "the fantasy normals redrawn; replicate 0 uses the run's own and must give the run's logged step.",
         "kg is the value the code computes, gain = kg - drift, and the rule is the largest value per cost over",
         "all groups and candidates. 'Pooled' is the mean over all R replicates (8 R fantasies). Leaving the",
         "replicate itself out of the pool would be cleaner, but between two near-tied candidates it makes every",
         "replicate disagree with its own complement, so the pool includes it.", "",
         "States after step 0 need the run's NUTS refits. NUTS draws depend on the thread count, and the",
         "published (a) runs used 2 threads, so these states are rebuilt with 2 (`PKGFN_REBUILD_THREADS=2`);",
         "'rebuilt best value per group' compares replicate 0 with the run's log for every group the log holds.", "",
         "## Which step is taken", "",
         "| seed | state | the run's logged group | replicate 0 reproduces it | largest relative difference between a group's "
         "rebuilt and logged best value | groups picked by kg per cost over R replicates | "
         "pairs of replicates with the same group / same candidate | a replicate's pick is the pooled pick: group / candidate | "
         "groups picked by gain per cost | pairs with the same group / candidate | pick is the pooled pick: group / candidate |",
         "|---|---|---|---|---|---|---|---|---|---|---|"]
    keys = ("kg_g", "kg_c", "kg_pg", "kg_pc", "gain_g", "gain_c", "gain_pg", "gain_pc")
    tot = {c: {k: [0, 0] for k in keys} for c in ("start", "mid-run", "budget", "all")}
    repro = 0

    def line(row, count=True):
        nonlocal repro
        R = row["R"]
        cells = {}
        for rule in ("kg", "gain"):
            picks = [pick(row, r, rule) for r in range(R)]
            pairs = [(a, b) for a in range(R) for b in range(a + 1, R)]
            sg = sum(picks[a][0] == picks[b][0] for a, b in pairs)
            sc = sum(picks[a][:2] == picks[b][:2] for a, b in pairs)
            pooled = pick(row, None, rule)  # all R replicates pooled (8 R fantasies)
            pg = sum(picks[r][0] == pooled[0] for r in range(R))
            pc = sum(picks[r][:2] == pooled[:2] for r in range(R))
            if count:
                for k, v, n in ((f"{rule}_g", sg, len(pairs)), (f"{rule}_c", sc, len(pairs)),
                                (f"{rule}_pg", pg, R), (f"{rule}_pc", pc, R)):
                    for c in (_class(row), "all"):
                        tot[c][k][0] += v
                        tot[c][k][1] += n
            cnt = Counter(p[0] for p in picks)
            cells[rule] = (", ".join(f"{k} {v}" for k, v in cnt.most_common()), f"{sg} / {sc} of {len(pairs)}",
                           f"{pg} / {pc} of {R}")
        p0 = pick(row, 0, "kg")
        ok = p0[0] == row["logged_group"] and abs(p0[2] - row["logged_kg_per_cost"]) <= 1e-9 + 1e-6 * abs(p0[2])
        if count:
            repro += ok
        rel = [abs(max(g["kg"][0]) / g["cost"] - row["logged_by_group"][n]) / max(abs(row["logged_by_group"][n]), 1e-300)
               for n, g in row["groups"].items()
               if row.get("logged_by_group") and row["logged_by_group"].get(n) is not None]
        rel_s = f"{max(rel):.0e} ({len(rel)} groups)" if rel else "not stored"
        return (f"| {row['seed']} | {row['state']} | {row['logged_group']} | {'yes' if ok else 'NO'} | {rel_s} | {cells['kg'][0]} | "
                f"{cells['kg'][1]} | {cells['kg'][2]} | {cells['gain'][0]} | {cells['gain'][1]} | {cells['gain'][2]} |")

    L += [line(row) for row in rows]

    def pct(c, k):
        return f"{100 * tot[c][k][0] / max(tot[c][k][1], 1):.0f}%"

    L += ["", f"Replicate 0 gives the run's logged group and value at {repro} of {len(rows)} states.", "",
          "| states | rule | two redraws pick the same group | the same candidate | a redraw picks the pooled choice's group | its candidate |",
          "|---|---|---|---|---|---|"]
    for c in ("start", "mid-run", "budget", "all"):
        n = sum(1 for r in rows if c == "all" or _class(r) == c)
        if n:
            for rule, lab in (("kg", "kg per cost (the code's)"), ("gain", "gain per cost")):
                L.append(f"| {c} ({n}) | {lab} | {pct(c, rule + '_g')} | {pct(c, rule + '_c')} | {pct(c, rule + '_pg')} | "
                         f"{pct(c, rule + '_pc')} |")
    L += ["", "## How large the noise and the drift are, by group", "",
          "For each candidate: the mean of kg over the R replicates, its standard deviation across replicates",
          "(the spread of the 8-fantasy estimate the run uses), and the same for gain. 'Offset' asks whether the",
          "pooled drift is a fixed offset: t = pooled drift / its standard error over replicates; with pure noise",
          "about 5% of candidates would have |t| > 2.", "",
          "| state | group | candidates | median of mean kg | median sd of kg across replicates | candidates with "
          "sd above |mean kg| | median of mean gain | median sd of gain | candidates with gain 0 in every replicate | "
          "median of pooled drift | candidates with |t| > 2 for the drift | pooled drift as a share of pooled |kg|, median |",
          "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for label in ("start", "mid-run", "budget"):
        sub = [r for r in rows if _class(r) == label]
        if not sub:
            continue
        names = [n for n in ("calphad", "powder", "energy", "scan", "thermal", "density", "mech")
                 if any(n in r["groups"] for r in sub)]
        for n in names:
            st = {k: [] for k in ("mk", "sk", "mg", "sg", "md", "t", "share", "zero")}
            for r in sub:
                if n not in r["groups"]:
                    continue
                kg, dr = np.array(r["groups"][n]["kg"]), np.array(r["groups"][n]["drift"])
                gain, R = kg - dr, kg.shape[0]
                mk, md = kg.mean(0), dr.mean(0)
                sd = dr.std(0, ddof=1) / np.sqrt(R)
                st["mk"].append(mk)
                st["sk"].append(kg.std(0, ddof=1))
                st["mg"].append(gain.mean(0))
                st["sg"].append(gain.std(0, ddof=1))
                st["md"].append(md)
                st["t"].append(np.where(sd > 0, md / np.where(sd > 0, sd, 1), 0.0))
                st["share"].append(np.abs(md) / np.maximum(np.abs(mk), 1e-300))
                st["zero"].append(np.abs(gain).max(0) <= 1e-15)
            st = {k: np.concatenate(v) for k, v in st.items()}
            noisy = st["sk"] > np.abs(st["mk"])
            L.append(f"| {label} ({len(sub)} states) | {n} | {st['mk'].size} | {np.median(st['mk']):+.1e} | "
                     f"{np.median(st['sk']):.1e} | {int(noisy.sum())} ({100 * noisy.mean():.0f}%) | {np.median(st['mg']):.1e} | "
                     f"{np.median(st['sg']):.1e} | {int(st['zero'].sum())} | {np.median(st['md']):+.1e} | "
                     f"{int((np.abs(st['t']) > 2).sum())} ({100 * (np.abs(st['t']) > 2).mean():.0f}%) | {np.median(st['share']):.2f} |")
    L += ["", "## The picked candidate", "",
          "For the candidate the run's own fantasies pick (replicate 0): its kg in that replicate, the mean and",
          "standard deviation of its kg over all replicates, the mean gain and mean drift, in how many replicates",
          "its gain is exactly 0 (the measurement moves the inner maximizer in none of the 8 fantasies), and",
          "whether it is also the pick by gain per cost in replicate 0.", "",
          "| seed | state | group | cost | kg, the run's fantasies | mean kg over replicates | sd across replicates | mean gain | "
          "mean drift | replicates in which its kg is negative | replicates in which its gain is 0 | also the pick by gain |",
          "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    n_same = n_zero = 0
    for row in rows:
        n, i, _ = pick(row, 0, "kg")
        g = row["groups"][n]
        kg, dr = np.array(g["kg"])[:, i], np.array(g["drift"])[:, i]
        same = pick(row, 0, "gain")[:2] == (n, i)
        zero0 = abs(kg[0] - dr[0]) <= 1e-15
        n_same += same
        n_zero += zero0
        L.append(f"| {row['seed']} | {row['state']} | {n} | {g['cost']:.0f} | {kg[0]:+.2e} | {kg.mean():+.2e} | "
                 f"{kg.std(ddof=1):.1e} | {(kg - dr).mean():.2e} | {dr.mean():+.2e} | {int((kg < 0).sum())} of {kg.size} | "
                 f"{int((np.abs(kg - dr) <= 1e-15).sum())} of {kg.size} | {'yes' if same else 'no'} |")
    L += ["", f"With the run's own fantasies, the step taken is also the pick by gain per cost at {n_same} of {len(rows)} "
          f"states, and its gain is exactly 0 at {n_zero}."]
    L += ["", "## One line per state", "",
          "The step the run took (the pick of its own fantasies), how much of its value is gain over all R x 8 fantasies,",
          "t = mean drift / its standard error over the R replicates, and what the two rules pick over the R replicates.", "",
          "| seed | state | spend | the run's step (cost) | its kg, the run's fantasies | mean kg | mean gain | fantasies' share of kg that is gain | "
          "replicates with gain exactly 0 | t of the drift | picks by kg per cost | picks by gain per cost |",
          "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    n_mid = n_mid_zero = n_mid_other = 0
    for row in rows:
        n, i, _ = pick(row, 0, "kg")
        g = row["groups"][n]
        kg, dr = np.array(g["kg"])[:, i], np.array(g["drift"])[:, i]
        gain = kg - dr
        t = dr.mean() / (dr.std(ddof=1) / np.sqrt(dr.size)) if dr.std(ddof=1) > 0 else float("nan")
        by = {rule: Counter(pick(row, r, rule)[0] for r in range(row["R"])) for rule in ("kg", "gain")}
        if row["step"] > 0:
            n_mid += 1
            n_mid_zero += int((np.abs(gain) <= 1e-15).sum() >= row["R"] - 1)
            n_mid_other += by["gain"].most_common(1)[0][0] != n
        L.append(f"| {row['seed']} | {row['state']} | {row['cost']:.0f} | {n} ({g['cost']:.0f}) | {kg[0]:+.2e} | {kg.mean():+.2e} | "
                 f"{gain.mean():.2e} | {100 * gain.mean() / kg.mean():.0f}% | {int((np.abs(gain) <= 1e-15).sum())} of {kg.size} | "
                 f"{t:+.1f} | " + " | ".join(", ".join(f"{k} {v}" for k, v in by[rule].most_common()) for rule in ("kg", "gain")) + " |")
    if n_mid:
        L += ["", f"After step 0: at {n_mid_zero} of {n_mid} states the step the run took has a gain of exactly 0 in all replicates "
              f"or all but one, and at {n_mid_other} of {n_mid} the group picked most often by gain per cost is another group."]
    names = ("calphad", "powder", "energy", "scan", "thermal", "density", "mech")
    L += ["", "## Each group's best candidate per unit cost, pooled over the replicates", "",
          "For each group: the largest pooled kg per cost over its candidates, then the largest pooled gain per cost",
          "(x 1e-6; '-' when the group has no candidate). The last two columns give the group with the largest",
          "value in the row under each rule.", "",
          "| seed | state | " + " | ".join(f"{n}: kg, gain" for n in names) + " | largest kg per cost | largest gain per cost |",
          "|---|---|" + "---|" * (len(names) + 2)]
    for row in rows:
        cells, best = [], {"kg": ("", -np.inf), "gain": ("", -np.inf)}
        for n in names:
            if n not in row["groups"]:
                cells.append("-")
                continue
            g = row["groups"][n]
            kg, dr = np.array(g["kg"]).mean(0), np.array(g["drift"]).mean(0)
            vk, vg = kg.max() / g["cost"], (kg - dr).max() / g["cost"]
            cells.append(f"{vk * 1e6:+.3f}, {vg * 1e6:.3f}")
            if vk > best["kg"][1]:
                best["kg"] = (n, vk)
            if vg > best["gain"][1]:
                best["gain"] = (n, vg)
        L.append(f"| {row['seed']} | {row['state']} | " + " | ".join(cells) + f" | {best['kg'][0]} | {best['gain'][0]} |")
    if other:
        L += ["", "## The same data, other NUTS draws", "",
              "States rebuilt with 1-thread NUTS refits: the run's data and seeds, but not the run's draws, so replicate 0",
              "is not expected to give the logged step. They show what the step depends on besides the fantasies.", "",
              "| seed | state | the run's logged group | replicate 0 reproduces it | largest relative difference between a group's "
              "rebuilt and logged best value | groups picked by kg per cost over R replicates | "
              "pairs of replicates with the same group / same candidate | a replicate's pick is the pooled pick: group / candidate | "
              "groups picked by gain per cost | pairs with the same group / candidate | pick is the pooled pick: group / candidate |",
              "|---|---|---|---|---|---|---|---|---|---|---|"]
        L += [line(row, count=False) for row in other]
    OUT.write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    if "--summary" in sys.argv:
        summary()
    else:
        seed, which, R = int(sys.argv[1]), sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 8
        state = which if which == "budget" else f"step{int(which)}"
        done = set()
        if ROWS.exists():
            done = {(r["seed"], r["state"]) for r in map(json.loads, filter(str.strip, ROWS.read_text().splitlines()))}
        if "--check" in sys.argv:  # replicate 0 only, printed next to the run's log, nothing written
            one_state(seed, which, 1)
        elif (seed, state) in done:
            print(f"skip seed {seed} {state} (done)")
        else:
            row = one_state(seed, which, R)
            with ROWS.open("a") as f:
                f.write(json.dumps(row) + "\n")
