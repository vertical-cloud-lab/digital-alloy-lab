"""Recompute the MRS claim "2.5-2.9x sooner for 2.2-2.5x the money" from bofn-clocked's stored E1 runs.

Reads (read-only, from git objects; nothing is run): the 140 E1 campaign files
`benchmarks/bofn-clocked/results/e1/*.json` at PR 297's head (branch `claude/retry-issue-283-20261126-0539`,
commit ba9ce10e; the results were committed in 6e618ccc and are unchanged since). Fetch the branch first:

    git fetch origin claude/retry-issue-283-20261126-0539
    python benchmarks/bofn-prelim/rerun-651/mrs-audit/clocked_check.py [--ref <commit>]

Prints, for each kappa and target: days and dollars per arm (medians, as bofn-clocked's analyze.py computes them),
the headline ratios, the same ratios when the conventional lab's money counts every seed (a seed that never got
there counts its whole spend, a lower bound), the lab-vs-algorithm split, the paired per-seed day ratios, how close
BOFN is to the 30-day-immersion floor, the stored wall time per arm, and pKGFN's flat-KG share. Runs in about a
second; needs only numpy.
"""
from __future__ import annotations

import argparse
import json
import math
import subprocess
from collections import defaultdict

import numpy as np

PATH = "benchmarks/bofn-clocked/results/e1/"


def read_runs(ref):
    names = subprocess.run(["git", "ls-tree", "-r", "--name-only", ref, PATH], check=True, capture_output=True,
                           text=True).stdout.split()
    names = [n for n in names if n.endswith(".json")]
    batch = "".join(f"{ref}:{n}\n" for n in names).encode()
    out = subprocess.run(["git", "cat-file", "--batch"], input=batch, check=True, capture_output=True).stdout
    runs, i = [], 0
    while i < len(out):
        nl = out.index(b"\n", i)
        size = int(out[i:nl].split()[2])
        runs.append(json.loads(out[nl + 1: nl + 1 + size]))
        i = nl + 1 + size + 1
    return runs


def hit(r, T):
    h = r["hit"].get(T)
    return (h[0], h[1]) if h else (math.inf, math.inf)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ref", default="ba9ce10ea50f967d9730585b8b35bfb27c1de5e8")
    a = ap.parse_args()
    G = defaultdict(dict)
    for r in read_runs(a.ref):
        G[(r["kappa"], r["fac"], r["pol"])][r["seed"]] = r
    print(f"{sum(len(v) for v in G.values())} E1 campaigns read at {a.ref[:8]}\n")
    arms = [("conv_lots", "conv"), ("conv_atomizer", "conv"), ("vertical", "tiered"), ("vertical", "gpbo"),
            ("vertical", "bofn"), ("vertical", "pkgfn"), ("vertical", "random")]
    for kappa in (1.0, 0.0):
        print(f"=== kappa = {kappa:g}")
        S = {}
        for T in ("T1", "T2"):
            print(f"  {T}: arm | reached | median days | median $k (reached seeds only, as published) | "
                  f"median $k counting every seed (spend at the hit, else total spend; a lower bound)")
            for fac, pol in arms:
                R = G[(kappa, fac, pol)]
                days = np.array([hit(r, T)[0] for r in R.values()])
                usd = np.array([hit(r, T)[1] for r in R.values()])
                usd_all = np.array([hit(r, T)[1] if np.isfinite(hit(r, T)[1]) else r["spent"] for r in R.values()])
                md = float(np.median(days))
                mu = float(np.median(usd[np.isfinite(usd)])) if np.isfinite(usd).any() else math.nan
                mua = float(np.median(usd_all))
                S[(fac, pol, T)] = dict(days=md, usd=mu, usd_all=mua,
                                        per_seed={s: hit(r, T)[0] for s, r in R.items()})
                print(f"    {fac + '/' + pol:22s} {int(np.isfinite(days).sum()):2d}/{len(days)}  "
                      f"{md:7.1f}  {mu / 1e3:7.1f}  {mua / 1e3:7.1f}")
        print("  Headline (vertical BOFN against conventional, outside powder lots), ratios of medians:")
        for T in ("T1", "T2"):
            c, b = S[("conv_lots", "conv", T)], S[("vertical", "bofn", T)]
            p = S[("vertical", "pkgfn", T)]
            if not np.isfinite(c["days"]):
                print(f"    {T}: conventional never got there within its 4-year horizon (ratio is a lower bound)")
                continue
            print(f"    {T}: {c['days']:.0f} / {b['days']:.0f} days = {c['days'] / b['days']:.2f}x sooner; "
                  f"${b['usd'] / 1e3:.0f}k / ${c['usd'] / 1e3:.0f}k = {b['usd'] / c['usd']:.2f}x the money "
                  f"(counting every conventional seed: {b['usd'] / c['usd_all']:.2f}x); pKGFN instead of BOFN: "
                  f"{c['days'] / p['days']:.2f}x sooner, {p['usd'] / c['usd']:.2f}x the money")
            t = S[("vertical", "tiered", T)]
            if np.isfinite(t["days"]):
                print(f"        split: lab (conventional / tiered on the automated lab) {c['days'] / t['days']:.2f}x, "
                      f"algorithm (tiered / BOFN, same lab) {t['days'] / b['days']:.2f}x")
            pr = [c["per_seed"][s] / b["per_seed"][s] for s in sorted(b["per_seed"]) if s in c["per_seed"]]
            fin = [x for x in pr if np.isfinite(x)]
            print(f"        paired per-seed day ratios (conventional seed s / BOFN seed s): median "
                  f"{np.median(pr):.2f}, finite range {min(fin):.2f}-{max(fin):.2f}, {len(pr) - len(fin)} infinite")
            print(f"        BOFN's median is {b['days'] - 31:.0f} days above the 31-day immersion floor; "
                  f"with BOFN at the floor the ratio would be at most {c['days'] / 31:.2f}x")
        print()
    print("Stored wall time per campaign (seconds; mean / max / sum over seeds), and pKGFN's flat-KG share:")
    tot = 0.0
    for kappa in (1.0, 0.0):
        for fac, pol in arms:
            R = list(G[(kappa, fac, pol)].values())
            sec = [r["seconds"] for r in R]
            tot += sum(sec)
            extra = ""
            if pol == "pkgfn":
                fl, us = sum(r["kg_flat"] for r in R), sum(r["kg_used"] for r in R)
                extra = f"  flat KG on {fl}/{fl + us} = {fl / (fl + us):.0%} of model decisions"
            zv = sum(r.get("zero_value", 0) for r in R)
            print(f"  k{kappa:g} {fac + '/' + pol:22s} {np.mean(sec):6.1f} / {max(sec):6.1f} / {sum(sec):7.1f}"
                  f"  decisions {sum(r['decisions'] for r in R):5d}  zero_value {zv:3d}{extra}")
    print(f"  E1 total: {tot / 60:.0f} CPU-minutes")


if __name__ == "__main__":
    main()
