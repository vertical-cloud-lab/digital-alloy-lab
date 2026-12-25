"""Audit check (issue 464): how much of pKGFN's knowledge gradient is information, and how
often is its choice within the estimator's own error?

``pkgfn_lpbf.lpbf_group_kg`` returns, for a candidate measurement,

    kg = mean over 8 fantasies of [max over the inner set of U_f(x)] - U(x*),

with U the model's inner value and x* its current maximizer over the inner set. Split it as

    kg = gain + drift,   gain  = mean_f [max_x U_f(x) - U_f(x*)]  >= 0,
                         drift = mean_f U_f(x*) - U(x*).

``gain`` is what the measurement can change about the recommendation: it is exactly 0 when the
inner maximizer stays at x* in every fantasy. ``drift`` is the change in the value at x* itself.
For a posterior mean that is a martingale under the fantasies its expectation is 0, so it carries
no information about which measurement to take; here it is neither zero nor small (the port's
plug-in means are not a martingale, as ``orc/RESULTS.md`` says, and 8 fantasies are few).

For one state of a published pKGFN (a) run this script rebuilds the acquisition step the run
took next (same models, recommendation, inner set, candidates, fantasy normals and seeds, through
``pkgfn_review_kg_late.kg_and_drift`` and ``pkgfn_review_rebuild.rebuild``, both part of this
audit) and records, for every candidate of every group, kg, drift and the standard error of the
fantasy mean. It then compares three rules on the same candidates: the code's (largest kg per
cost), the same with the drift removed (largest gain per cost), and what the run logged.

``STEP`` is 0 (the shared starting state, cached fits, no NUTS) or ``budget`` (the last state
within the budget; needs the NUTS draws cached by ``pkgfn_review_rebuild``).

Run from the repo root (1 to 3 minutes a state):
    OMP_NUM_THREADS=1 python -W ignore -m benchmarks.partial_kgfn.audit.kg_drift 0 0
    OMP_NUM_THREADS=1 python -W ignore -m benchmarks.partial_kgfn.audit.kg_drift 2 budget
    OMP_NUM_THREADS=1 python -W ignore -m benchmarks.partial_kgfn.audit.kg_drift --summary
"""

from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROWS = HERE / "kg_drift.jsonl"
OUT = HERE / "kg_drift_output.md"


def one_state(seed: int, which: str) -> dict:
    import torch
    from botorch.utils.sampling import draw_sobol_normal_samples

    from benchmarks.partial_kgfn import mcmc_batch as mb
    from benchmarks.partial_kgfn import pkgfn_lpbf as pk
    from benchmarks.partial_kgfn.audit import pkgfn_review_common as c
    from benchmarks.partial_kgfn.audit.pkgfn_review_kg_late import kg_and_drift
    from benchmarks.partial_kgfn.audit.pkgfn_review_rebuild import rebuild
    from benchmarks.partial_kgfn.mcmc_network import num_draws
    from benchmarks.partial_kgfn.orc.lpbf import _plugin_objective

    torch.set_num_threads(1)
    run = c.long_runs()[seed]
    h = run["history"]
    step = max(i for i, e in enumerate(h) if e["cost"] <= run["budget"]) if which == "budget" else int(which)
    prob, lin, models, _ = rebuild(seed, step, run, max_seconds=0.0)
    if models is None:
        raise SystemExit("this state's NUTS draws are not cached: run pkgfn_review_rebuild for it first")
    a = c.args()
    x_rec = torch.tensor(h[step]["x_refined"], dtype=torch.double)
    s = 1000 * seed + step + 1  # the run's seed for its next step
    z = mb.fantasy_normals(a.fantasies, 1, prob.n_nodes, seed=s + 31)
    cf = torch.arange(a.fantasies) % num_draws(models[0])
    xi = draw_sobol_normal_samples(d=2, n=a.window_draws, dtype=torch.double, seed=s + 41)
    X_base = lin.completions(x_rec)
    with torch.no_grad():
        score = _plugin_objective(models, prob, X_base)
    X_inner = pk.inner_set(models, prob, X_base, x_rec, a.grid, a.inner_local, a.sab_sigma, s + 17)
    gen = torch.Generator().manual_seed(s)
    costs = pk.group_costs()
    nxt = h[step + 1] if step + 1 < len(h) else None
    row = {"seed": seed, "step": step, "cost": h[step]["cost"], "state": "start" if step == 0 else "budget",
           "logged_group": nxt["group"] if nxt else None, "groups": {}}
    t0 = time.perf_counter()
    for g, name in enumerate(pk.GROUPS):
        cands = pk.group_candidates(lin, g, x_rec, score, a.n_cand, a.sab_sigma, gen, sobol_seed=s + 1 + g)
        if not cands:
            continue
        nodes = pk.GROUP_NODES[g]
        inputs = {k: torch.stack([lin.node_input(k, r, u) for r, u, _ in cands]) for k in nodes}
        kg, drift, se = kg_and_drift(models, prob, nodes, inputs, X_inner, z, cf, 2, xi)
        logged = nxt["by_group"].get(name, {}).get("kg_per_cost") if nxt else None
        row["groups"][name] = {"cost": float(costs[g]), "kind": [k for _, _, k in cands], "kg": kg.tolist(),
                               "drift": drift.tolist(), "se": se.tolist(), "logged_best_kg_per_cost": logged}
        print(f"seed {seed} step {step}: {name}: best kg/cost {float(kg.max()) / costs[g]:+.3e} (logged "
              f"{logged if logged is None else format(logged, '+.3e')}), all drift at "
              f"{int(((kg - drift).abs() <= 1e-15).sum())} of {len(cands)}", flush=True)
    row["seconds"] = time.perf_counter() - t0
    return row


def picks(row: dict) -> dict:
    """The candidate each rule picks: by kg per cost (the code's rule) and by gain per cost."""
    best = {}
    for name, g in row["groups"].items():
        kg, drift, se = (np.array(g[k]) for k in ("kg", "drift", "se"))
        gain = kg - drift
        for rule, v in (("kg", kg), ("gain", gain)):
            i = int(v.argmax())
            cand = {"group": name, "per_cost": float(v[i]) / g["cost"], "kg": float(kg[i]), "drift": float(drift[i]),
                    "gain": float(gain[i]), "se": float(se[i]), "cost": g["cost"]}
            if rule not in best or cand["per_cost"] > best[rule]["per_cost"]:
                best[rule] = cand
    return best


def summary() -> None:
    rows = sorted((json.loads(line) for line in ROWS.read_text().splitlines() if line.strip()),
                  key=lambda r: (r["state"] != "start", r["seed"]))
    out = ["# pKGFN's knowledge gradient split into gain and drift (written by `kg_drift.py`)", "",
           "kg = gain + drift for every candidate of the step a published pKGFN (a) run took next. gain is the",
           "mean over the 8 fantasies of how much the inner maximum exceeds the value at the current maximizer",
           "(0 when the maximizer moves in no fantasy); drift is the mean change of the value at the current",
           "maximizer, which carries no information about what to measure. s.e. is the standard error of the",
           "mean over the 8 fantasies.", ""]
    for state, title in (("start", "The shared starting state (before each run's first step)"),
                         ("budget", "The last state within the budget")):
        sub = [r for r in rows if r["state"] == state]
        if not sub:
            continue
        out += [f"## {title}: {len(sub)} seeds ({', '.join(str(r['seed']) for r in sub)})", "",
                "| group | cost | candidates | all drift (gain exactly 0) | mean drift | mean gain | "
                "median s.e. | a group's best kg is all drift | a group's best kg is under 2 s.e. |",
                "|---|---|---|---|---|---|---|---|---|"]
        names = [n for n in ("calphad", "powder", "energy", "scan", "thermal", "density", "mech")
                 if any(n in r["groups"] for r in sub)]
        for n in names:
            kg = np.concatenate([r["groups"][n]["kg"] for r in sub if n in r["groups"]])
            dr = np.concatenate([r["groups"][n]["drift"] for r in sub if n in r["groups"]])
            se = np.concatenate([r["groups"][n]["se"] for r in sub if n in r["groups"]])
            gain = kg - dr
            nb = nd = n2 = 0
            for r in sub:
                if n not in r["groups"]:
                    continue
                g = r["groups"][n]
                i = int(np.argmax(g["kg"]))
                nb += 1
                nd += abs(g["kg"][i] - g["drift"][i]) <= 1e-15
                n2 += g["kg"][i] < 2 * g["se"][i]
            cost = next(r["groups"][n]["cost"] for r in sub if n in r["groups"])
            out.append(f"| {n} | {cost:.0f} | {len(kg)} | {int((np.abs(gain) <= 1e-15).sum())} "
                       f"({100 * (np.abs(gain) <= 1e-15).mean():.0f}%) | {dr.mean():+.2e} | {gain.mean():.2e} | "
                       f"{np.median(se):.1e} | {nd} of {nb} | {n2} of {nb} |")
        same = by_kg = by_gain = logged_ok = under2 = alldrift = 0
        table = ["", "| seed | the code's pick (largest kg per cost) | its kg | of which drift | s.e. | "
                 "pick with the drift removed (largest gain per cost) | the run's logged choice |", "|---|---|---|---|---|---|---|"]
        from collections import Counter

        ck, cg = Counter(), Counter()
        for r in sub:
            p = picks(r)
            k, g = p["kg"], p["gain"]
            same += k["group"] == g["group"]
            logged_ok += k["group"] == r["logged_group"]
            under2 += k["kg"] < 2 * k["se"]
            alldrift += abs(k["gain"]) <= 1e-15
            ck[k["group"]] += 1
            cg[g["group"]] += 1
            table.append(f"| {r['seed']} | {k['group']} | {k['kg']:+.2e} | {k['drift']:+.2e} | {k['se']:.1e} | "
                         f"{g['group']} (gain {g['gain']:.2e}) | {r['logged_group']} |")
        n = len(sub)
        out += table + ["",
                        f"The rebuilt pick is the group the run logged at {logged_ok} of {n} states. The picked candidate's kg "
                        f"is under 2 standard errors at {under2} of {n} and all drift at {alldrift} of {n}. With the drift "
                        f"removed the same candidates give another group at {n - same} of {n} states "
                        f"(by kg per cost: {dict(ck)}; by gain per cost: {dict(cg)}).", ""]
    OUT.write_text("\n".join(out))
    print("\n".join(out))


if __name__ == "__main__":
    if "--summary" in sys.argv:
        summary()
    else:
        seed, which = int(sys.argv[1]), sys.argv[2]
        state = "start" if which == "0" else "budget"
        done = set()
        if ROWS.exists():
            done = {(r["seed"], r["state"]) for r in map(json.loads, filter(str.strip, ROWS.read_text().splitlines()))}
        if (seed, state) in done:
            print(f"skip seed {seed} {state} (done)")
        else:
            row = one_state(seed, which)
            with ROWS.open("a") as f:
                f.write(json.dumps(row) + "\n")
