"""The numbers quoted in README.md, recomputed from the run files (kappa = 1).

    python final_numbers.py > final_numbers.txt
"""

import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import analysis as AN  # noqa: E402

K = 1.0
GRID = AN.GRID


def pct(c, spend):
    m, se = AN.at(c, spend)
    return f"{100 * m:.1f}% ± {100 * se:.1f}"


def main():
    old, new = AN.load("old", K), AN.load("new", K)
    print("seeds done (new):", {k: [r["seed"] for r in v] for k, v in new.items()})
    print()
    print("== best alloy at $25k / $50k / $100k (all seeds each arm has) ==")
    for k in AN.KINDS + AN.EXTRA:
        for w, data in (("old", old), ("new", new)):
            if k in data:
                c = AN.curves(data[k], K)
                print(f"{AN.NAMES[k]:55s} {w}: n={len(c):2d}  " + "  ".join(pct(c, s) for s in (25_000, 50_000, 100_000)))
    print()
    print("== same, old restricted to the seeds the new arm has ==")
    for k in AN.KINDS:
        if k in new and k in old:
            seeds = {r["seed"] for r in new[k]}
            co = AN.curves([r for r in old[k] if r["seed"] in seeds], K)
            cn = AN.curves(new[k], K)
            print(f"{AN.NAMES[k]:30s} n={len(cn):2d} old " + "  ".join(pct(co, s) for s in (25_000, 50_000, 100_000)) +
                  " | new " + "  ".join(pct(cn, s) for s in (25_000, 50_000, 100_000)))
    print()
    print("== headline ratios (matched seeds) ==")
    print(AN.headline_ratios(K, AN.HEAD_PAIRS))
    print()
    print("== rec_printed (credits untested builds) at $100k ==")
    for k in ("pkgfn", "pkgfn_free", "eifn_reuse", "tiered"):
        for w, data in (("old", old), ("new", new)):
            if k in data:
                c = AN.curves(data[k], K, metric="rec_printed")
                print(f"{AN.NAMES[k]:30s} {w}: n={len(c)} {pct(c, 100_000)}")
    print()
    print("== KG fallback ==")
    print(AN.fallback_counts(K))
    print()
    print("== corner picks (share of chosen continuous coordinates at a bound) ==")
    for k in ("ei", "ei_nofloor", "tiered", "tiered_nofloor", "tiered_naive", "tiered_naive_nofloor", "eifn", "eifn_reuse"):
        at, tot, picks, many = 0, 0, 0, 0
        for r in new.get(k, []):
            for e in r["iters"]:
                if e.get("x") is None:
                    continue
                x = np.array(e["x"], float)
                dims = x[4:] if k.startswith("tiered") else x
                b = (dims < 1e-4) | (dims > 1 - 1e-4)
                at, tot, picks = at + b.sum(), tot + b.size, picks + 1
                many += int(b.sum() >= (2 if k.startswith("tiered") else 4))
        if tot:
            lab = "2+ of 3 process settings" if k.startswith("tiered") else "4+ of 7 coordinates"
            print(f"{k:22s} {at / tot:.0%} of coordinates at a bound; {many}/{picks} picks with {lab} at a bound")
    print()
    print("== acquisition gains, new vs old list ==")
    print(AN.acq_gain_table(K))
    print()
    print(AN.kg_inner_table(K))
    print()
    print("== wall time per run (s), new ==")
    for k, v in new.items():
        w = [r.get("wall_s", np.nan) for r in v]
        print(f"{k:22s} n={len(w)} median {np.nanmedian(w):.0f}  max {np.nanmax(w):.0f}  iterations median {np.median([len(r['iters']) for r in v]):.0f}")


if __name__ == "__main__":
    main()
