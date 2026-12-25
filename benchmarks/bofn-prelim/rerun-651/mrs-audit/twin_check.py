"""Recompute the MRS twin claims from byu-vcl's committed round 3 and 3b runs (PRs 394 and 400).

Reads (read-only; nothing is simulated) these run files of vertical-cloud-lab/byu-vcl at commit c80b1f2 (PR 400's
write-up commit; round 3's runs there are byte-identical to PR 394's b8cde0e), plus the oracle that sets the targets:

    vertical-lab/out/twin3/runs/main.jsonl          round 3 main benchmark: stocked automated lab, 1 year, 12 seeds
    vertical-lab/out/twin3/runs/conventional.jsonl  round 3 conventional lab, ordering metal as it goes, 3 years
    vertical-lab/out/twin3b/runs/v_lean.jsonl       round 3b automated lab ordering metal as it goes
    vertical-lab/out/twin3b/runs/c_lean_net.jsonl   round 3b conventional lab, lean, BOFN and pKGFN (4 seeds)
    vertical-lab/out/twin2/oracle.json              state of the art and the oracle's best (targets T1, T2)

By default the files are downloaded from raw.githubusercontent.com (public) into /tmp/mrs-audit-cache; pass
`--dir <path to a byu-vcl checkout or extract>` to read them locally instead. About 7 MB; runs in a few seconds.

    python benchmarks/bofn-prelim/rerun-651/mrs-audit/twin_check.py [--dir /tmp/byu-vcl]

Prints: (1) who reaches aluminum's halfway target (T2) in the main benchmark, and copper's final best alloy, per
planner; (2) for GP-BO, how many of its new designs per seed never got a final result (they stay in its private
pending set, `GPBO3.inflight_x`, forever: byu-vcl issue 591), approximated from the per-run counters as lots made
minus designs tested (an upper bound: designs still truly in flight at day 365 are included), and the same count
minus every action still in flight at day 365 (the designs that were stale by then); (3) the "1.8x" (the
conventional lab's heuristic against the automated lab's pKGFN or BOFN, both ordering metal as they go, aluminum's
T2), with Kaplan-Meier medians computed the way twin/like3b.py does, how close the conventional median is to being
unbounded, and the same planner in both labs.
"""
from __future__ import annotations

import argparse
import json
import math
import urllib.request
from pathlib import Path

import numpy as np

SHA = "c80b1f23b1e76e8018ce91479a1271fbcfce75e8"
FILES = {
    "main": "vertical-lab/out/twin3/runs/main.jsonl",
    "conventional": "vertical-lab/out/twin3/runs/conventional.jsonl",
    "v_lean": "vertical-lab/out/twin3b/runs/v_lean.jsonl",
    "c_lean_net": "vertical-lab/out/twin3b/runs/c_lean_net.jsonl",
    "oracle": "vertical-lab/out/twin2/oracle.json",
}
CACHE = Path("/tmp/mrs-audit-cache") / SHA[:7]


def text(name, local):
    rel = FILES[name]
    if local:
        return (Path(local) / rel).read_text()
    p = CACHE / rel
    if not p.exists():
        p.parent.mkdir(parents=True, exist_ok=True)
        url = f"https://raw.githubusercontent.com/vertical-cloud-lab/byu-vcl/{SHA}/{rel}"
        with urllib.request.urlopen(url, timeout=60) as r:
            p.write_bytes(r.read())
    return p.read_text()


def rows(name, local):
    return [json.loads(line) for line in text(name, local).splitlines() if line.strip()]


def km_median(t, reached):
    """twin/accel.py's Kaplan-Meier median: the first time the share not yet there drops to 0.5; inf if it never does."""
    t, e = np.asarray(t, float), np.asarray(reached, bool)
    order = np.lexsort((~e, t))
    t, e = t[order], e[order]
    s, at_risk, i, n = 1.0, len(t), 0, len(t)
    while i < n:
        tt, d, c = t[i], 0, 0
        while i < n and t[i] == tt:
            d += int(e[i])
            c += int(not e[i])
            i += 1
        if d:
            s *= 1.0 - d / at_risk
            if s <= 0.5 + 1e-12:
                return float(tt)
        at_risk -= d + c
    return math.inf


def to_target(row, camp, target):
    for d, _usd, u in row["campaigns"][camp]["curve_new"]:
        if u >= target - 1e-12:
            return float(d), True
    return float(row["cfg"].get("days", 365)), False


def arm(R, policy, stock=None, seeds=None):
    out = {r["cfg"]["seed"]: r for r in R if r["cfg"]["policy"] == policy
           and (stock is None or r["cfg"].get("stock", "stocked") == stock)
           and not r["cfg"].get("cu_hidden") and not r["cfg"].get("cu_budget")}
    return {s: out[s] for s in sorted(out) if seeds is None or s in seeds}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", default=None, help="read the files from this byu-vcl tree instead of downloading")
    a = ap.parse_args()
    o = json.loads(text("oracle", a.dir))
    T = {}
    for k in ("flaime_al", "onr_cu"):
        t1 = o[k]["sota_utility"]
        T[k] = dict(T1=t1, T2=round(t1 + 0.5 * (o[k]["best_found"]["utility"] - t1), 4))
    print("targets:", T, "\n")

    M = rows("main", a.dir)
    pols = ["bofn3", "pkgfn3", "bofn3_usd", "tiered", "heuristic", "gpbo", "sobol", "random"]
    print("(1) Round 3 main benchmark (stocked automated lab, one year): aluminum T2 and copper's final best")
    print("    planner      n  Al T2 reached  Al T2 KM median day  Al best (mean +- SE)  Cu best (mean +- SE)  "
          "Cu T1 reached  mean wall s/run")
    for p in pols:
        A = arm(M, p)
        n = len(A)
        al = [to_target(r, "flaime_al", T["flaime_al"]["T2"]) for r in A.values()]
        cu1 = [to_target(r, "onr_cu", T["onr_cu"]["T1"]) for r in A.values()]
        b_al = np.array([r["campaigns"]["flaime_al"]["best_new"] for r in A.values()])
        b_cu = np.array([r["campaigns"]["onr_cu"]["best_new"] for r in A.values()])
        se = lambda x: x.std(ddof=1) / math.sqrt(len(x))
        print(f"    {p:11s} {n:2d}  {sum(ok for _, ok in al):2d}/{n:<2d}          {km_median(*zip(*al)):7.0f}"
              f"              {b_al.mean():.2f} +- {se(b_al):.2f}          {b_cu.mean():.2f} +- {se(b_cu):.2f}"
              f"          {sum(ok for _, ok in cu1):2d}/{n:<2d}      {np.mean([r['seconds'] for r in A.values()]):6.0f}")
    print()

    print("(2) GP-BO's never-finished designs (main benchmark): lots made vs designs with a final result")
    for camp, done_key in (("flaime_al", "test"), ("onr_cu", "immersion")):
        made, fin, infl = [], [], []
        for s, r in arm(M, "gpbo").items():
            c = r["campaigns"][camp]
            made.append(c["n_lots"])
            fin.append(c["done"].get(done_key, 0))
            infl.append(c["n_inflight_end"])
        made, fin, infl = map(np.array, (made, fin, infl))
        never = made - fin
        stale = never - infl
        print(f"    {camp}: per seed, lots made {made.min()}-{made.max()} (median {np.median(made):.0f}); "
              f"final results {fin.min()}-{fin.max()} (median {np.median(fin):.0f}); never finished "
              f"{never.min()}-{never.max()} (median {np.median(never):.0f}, {np.median(never / made):.0%} of lots); "
              f"actions still in flight at day 365: median {np.median(infl):.0f}; never finished minus everything "
              f"in flight (stale by day 365): {stale.min()}-{stale.max()} (median {np.median(stale):.0f})")
    print("    (GPBO3 adds every admitted new design to inflight_x and drops it only when a final result for that\n"
          "     recipe comes back, so all but the in-flight ones are stale pseudo-observations by the end.)\n")

    C = rows("conventional", a.dir)
    V = rows("v_lean", a.dir)
    CN = rows("c_lean_net", a.dir)
    tgt = T["flaime_al"]["T2"]
    print("(3) The '1.8x': aluminum T2, both labs ordering metal as they go, seeds 0-11")
    conv = arm(C, "heuristic", "lean", range(12))
    tc = [to_target(conv[s], "flaime_al", tgt) for s in range(12)]
    mc = km_median(*zip(*tc))
    ev = sorted(d for d, ok in tc if ok)
    print(f"    conventional heuristic: {len(ev)}/12 reached in 3 years; KM median day {mc:.0f}; event days {ev}")
    print("    with one fewer seed reaching it, fewer than half get there and its median is unbounded (> 1095 days)")
    for p in ("pkgfn3", "bofn3"):
        vert = arm(V, p, "lean", range(12))
        tv = [to_target(vert[s], "flaime_al", tgt) for s in range(12)]
        mv = km_median(*zip(*tv))
        first = sum(1 for (dc, okc), (dv, okv) in zip(tc, tv) if okv and (not okc or dv < dc))
        print(f"    automated lab {p}: {sum(ok for _, ok in tv)}/12 reached; KM median day {mv:.0f}; factor "
              f"{mc / mv:.2f}x; automated lab first on {first}/12 seeds; if the heuristic's median were unbounded, "
              f">= {1095 / mv:.1f}x")
    print("    same planner in both labs, both lean (seeds 0-3, the conventional lab's 3-year runs):")
    for p in ("pkgfn3", "bofn3"):
        c4 = arm(CN, p, "lean", range(4))
        v4 = arm(V, p, "lean", range(4))
        tc4 = [to_target(c4[s], "flaime_al", tgt) for s in range(4)]
        tv4 = [to_target(v4[s], "flaime_al", tgt) for s in range(4)]
        print(f"      {p}: conventional KM median {km_median(*zip(*tc4)):.0f} ({sum(o for _, o in tc4)}/4), automated "
              f"{km_median(*zip(*tv4)):.0f} ({sum(o for _, o in tv4)}/4): factor "
              f"{km_median(*zip(*tc4)) / km_median(*zip(*tv4)):.2f}x")


if __name__ == "__main__":
    main()
