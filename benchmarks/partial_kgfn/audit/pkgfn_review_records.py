"""pKGFN review: the 48 full-budget pKGFN (a) result files, checked record by record.

Nothing is refit. For every run: the cost ledger (each step charged its group's cost, once),
the lineage records (parents, inputs, duplicates, single density and tensile children), the
true values and the noise of every record recomputed from its inputs alone, the knowledge
gradient values the steps logged (NaN, sign, argmax), the inner set's size, and how the
analysis reads a run at the budget.

Run from the repo root (about 1 min)::

    OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 python -W ignore -m benchmarks.partial_kgfn.audit.pkgfn_review_records
"""

from __future__ import annotations

import math
from collections import Counter

import torch

from benchmarks.partial_kgfn import mcmc_batch as mb
from benchmarks.partial_kgfn.audit import pkgfn_review_common as c
from benchmarks.partial_kgfn.lpbf_problem import _noise
from benchmarks.partial_kgfn.orc.lpbf import install_lpbf
from benchmarks.partial_kgfn.pkgfn_lpbf import END, GROUP_INPUTS, GROUP_NODES, GROUPS


def main() -> None:
    install_lpbf(window=True)
    prob = mb.problem()
    runs = c.long_runs()
    eifn = c.eifn_runs("sab")
    print("seeds:", "pkgfn", sorted(runs) == list(range(48)), "eifn", sorted(eifn) == list(range(48)))

    # settings: what differs between runs besides the seed
    keys = sorted({k for r in runs.values() for k in r["settings"]})
    for k in keys:
        vals = Counter(str(r["settings"].get(k)) for r in runs.values())
        if len(vals) > 1 and k != "seed":
            print(f"  setting {k!r} differs across pKGFN runs:", dict(list(vals.items())[:4]))
    s0 = runs[0]["settings"]
    print("  pKGFN settings (seed 0):", {k: s0.get(k) for k in keys if k not in ("seed",)})
    e0 = eifn[0]["settings"]
    print("  EIFN sab settings that differ from pKGFN's:", {k: (e0.get(k), s0.get(k)) for k in keys if e0.get(k) != s0.get(k)})

    bad = Counter()
    n_steps = n_rec = 0
    z_all, z_design = [], []
    dev_true = dev_obs = dev_pad = 0.0
    over, neg_min = [], math.inf
    n_inner = Counter()
    kg_neg_group = Counter()
    kg_n_group = Counter()
    not_argmax = 0
    last_ok_is_final = 0
    kinds = Counter()
    for seed, r in sorted(runs.items()):
        h, rec = r["history"], r["records"]
        costs, full, budget = r["group_costs"], r["full_cost"], r["budget"]
        assert costs == [1.0, 300.0, 100.0, 100.0, 50.0, 200.0, 300.0] and full == 1051.0 and budget == 40 * 1051.0
        # --- the ledger
        if h[0]["cost"] != 16 * full or h[0]["batch"] != 0:
            bad["start cost"] += 1
        spend = [0.0] * 7
        n_complete = 16
        for i in range(1, len(h)):
            e = h[i]
            g = GROUPS.index(e["group"])
            spend[g] += costs[g]
            n_complete += g == 6
            if e["batch"] != i:
                bad["batch index"] += 1
            if e["cost"] != h[i - 1]["cost"] + costs[g]:
                bad["cost increment"] += 1
            if e["spend"] != spend:
                bad["spend"] += 1
            if e["n_complete"] != n_complete:
                bad["n_complete"] += 1
            if h[i - 1]["cost"] >= budget:
                bad["step started at or past the budget"] += 1
            for k in ("regret_recommended", "regret_refined", "regret_best_completed"):
                if not math.isfinite(e[k]):
                    bad["non-finite regret"] += 1
                neg_min = min(neg_min, e[k])
            n_inner[e["n_inner"]] += 1
            kinds[(e["group"], e["kind"])] += 1
            # --- the logged knowledge gradients
            vals = {}
            for name, bg in e["by_group"].items():
                if bg.get("n", 0) == 0:
                    continue
                v = bg["kg_per_cost"]
                if not math.isfinite(v):
                    bad["non-finite kg"] += 1
                kg_n_group[name] += 1
                kg_neg_group[name] += v <= 0
                vals[name] = v
            if not e.get("replayed"):
                if max(vals, key=vals.get) != e["group"] or vals[e["group"]] != e["kg_per_cost"]:
                    not_argmax += 1
        if r["spend"] != spend or h[-1]["cost"] != 16 * full + sum(spend):
            bad["final ledger"] += 1
        if r["truncated"]:
            bad["truncated"] += 1
        over.append(h[-1]["cost"] - budget)
        n_steps += len(h) - 1
        # how the analysis reads the run at the budget: the last entry with cost <= budget
        idx = max(i for i, e in enumerate(h) if e["cost"] <= budget)
        last_ok_is_final += idx == len(h) - 1
        # --- the records
        if len(rec) != 16 * 7 + len(h) - 1:
            bad["record count"] += 1
        seen = [set() for _ in GROUPS]
        child_count = Counter()
        for j, q in enumerate(rec):
            g = GROUPS.index(q["group"])
            x = torch.tensor(q["inputs"], dtype=torch.double)
            if x.numel() != END[g]:
                bad["prefix length"] += 1
            if tuple(q["inputs"]) in seen[g]:
                bad["duplicate record"] += 1
            seen[g].add(tuple(q["inputs"]))
            p = q["parent"]
            if (p < 0) != (g == 0):
                bad["parent sign"] += 1
            if p >= 0:
                if rec[p]["group"] != GROUPS[g - 1] or p >= j:
                    bad["parent group or order"] += 1
                if rec[p]["inputs"] != q["inputs"][:END[g - 1]]:
                    bad["prefix is not the parent's"] += 1
                child_count[(g, p)] += 1
            if j < 112:
                if q["batch"] != 0 or g != j % 7 or (g > 0 and p != j - 1):
                    bad["design record layout"] += 1
            else:
                e = h[j - 111]
                if q["batch"] != e["batch"] or q["group"] != e["group"] or p != e["parent"]:
                    bad["record does not match its step"] += 1
                if q["inputs"][END[g] - len(GROUP_INPUTS[g]):] != e["own"]:
                    bad["own inputs"] += 1
            # true values from the record's inputs alone (zero padding), and with random padding
            pad0 = torch.cat([x, torch.zeros(13 - x.numel(), dtype=torch.double)])
            pad1 = torch.cat([x, torch.rand(13 - x.numel(), dtype=torch.double, generator=torch.Generator().manual_seed(j))])
            with torch.no_grad():
                y0 = prob.evaluate_true(pad0.unsqueeze(0))[0]
                y1 = prob.evaluate_true(pad1.unsqueeze(0))[0]
            for i, k in enumerate(GROUP_NODES[g]):
                dev_true = max(dev_true, abs(float(y0[k]) - q["true"][str(k)]))
                dev_pad = max(dev_pad, abs(float(y0[k] - y1[k])))
                zz = (q["obs"][str(k)] - q["true"][str(k)]) / float(prob.noise_sd[k])
                (z_design if j < 112 else z_all).append(zz)
                if j >= 112:
                    eps = _noise(x.unsqueeze(0), len(GROUP_NODES[g]), prob.noise_salt + b"-pkgfn-" + GROUPS[g].encode())[0]
                    dev_obs = max(dev_obs, abs(float(eps[i]) - zz))
            n_rec += 1
        for (g, p), n in child_count.items():
            if g >= 5 and n > 1:
                bad["two density or tensile children"] += 1
    print(f"runs {len(runs)}, steps {n_steps}, records {n_rec}")
    print("violations:", dict(bad) or "none")
    print(f"overshoot past the budget at the last step: min {min(over):.0f} median {sorted(over)[len(over) // 2]:.0f} max {max(over):.0f};"
          f" runs whose last entry is within the budget: {last_ok_is_final}")
    print(f"smallest regret logged anywhere: {neg_min:.3e}")
    print("inner-set sizes over all steps:", dict(n_inner))
    print(f"max |true - recomputed from inputs| {dev_true:.2e}; max change of a group's nodes under random later inputs {dev_pad:.2e};"
          f" max |noise - recomputed| (in sd) {dev_obs:.2e}")
    for name, z in (("design", z_design), ("pKGFN's own records", z_all)):
        t = torch.tensor(z)
        print(f"standardized noise, {name}: n {t.numel()}, mean {t.mean():+.3f}, sd {t.std():.3f}, max |z| {t.abs().max():.2f}")
    print("steps (not replayed) where the chosen group is not the largest logged kg/cost:", not_argmax)
    print("share of a group's best kg/cost <= 0, by group:",
          {g: f"{kg_neg_group[g]}/{kg_n_group[g]}" for g in GROUPS})
    print("chosen candidates by group and kind:", {f"{g}/{k}": n for (g, k), n in sorted(kinds.items())})

    # EIFN's ledger
    badE = Counter()
    for seed, r in eifn.items():
        h = r["history"]
        if len(h) != 25 or [e["cost"] for e in h] != [1051.0 * (16 + i) for i in range(25)]:
            badE["cost ledger"] += 1
        if r.get("truncated"):
            badE["truncated"] += 1
    print("EIFN sab ledger violations:", dict(badE) or "none")


if __name__ == "__main__":
    main()
