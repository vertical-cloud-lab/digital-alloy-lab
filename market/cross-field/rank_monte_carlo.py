"""How often each part ranks first by the value of a 40 % faster qualification (issue 636).

Same assumptions as Edison's audit (edison/analysis/): 10,000 draws; each part's yearly benefit is its mid times a
triangular factor from 0.5 to 2 (mode 1); qualification time and cost are triangular over thread 3's low, mid and high
(qualification/cross-field/summary.csv on its branch). Value = 0.40 x time (months) x benefit / 12 + 0.20 x cost.

    python market/cross-field/rank_monte_carlo.py                   # current part_volumes.csv
    python market/cross-field/rank_monte_carlo.py --benefit N1-debris-filter=14400000   # override one benefit
"""

import argparse
import csv
import io
import subprocess
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
THREAD3 = "origin/claude/issue-638-20261223-0210:qualification/cross-field/summary.csv"
DAYS_PER_MONTH = 30.44


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--draws", type=int, default=10000)
    ap.add_argument("--seed", type=int, default=636)
    ap.add_argument("--benefit", action="append", default=[], help="PART_ID=USD_PER_YEAR, to test one benefit")
    args = ap.parse_args()
    override = {k: float(v) for k, v in (b.split("=") for b in args.benefit)}

    totals = {r["part_id"]: r for r in csv.DictReader(open(HERE / "part_volumes.csv")) if r["role"] == "total"}
    text = subprocess.run(["git", "-C", str(HERE), "show", THREAD3], capture_output=True, text=True, check=True).stdout
    qual = {r["part_id"]: r for r in csv.DictReader(io.StringIO(text))}

    rng = np.random.default_rng(args.seed)
    n = args.draws
    values = {}
    for pid, row in totals.items():
        q = qual[pid]
        months = rng.triangular(float(q["days_low"]), float(q["days_mid"]), float(q["days_high"]), n) / DAYS_PER_MONTH
        cost = rng.triangular(float(q["cost_low"]), float(q["cost_mid"]), float(q["cost_high"]), n)
        benefit = override.get(pid, float(row["benefit_usd_per_yr_mid"])) * rng.triangular(0.5, 1.0, 2.0, n)
        values[pid] = 0.40 * months * benefit / 12 + 0.20 * cost

    ids = list(values)
    first = np.argmax(np.vstack([values[i] for i in ids]), axis=0)
    print(f"{n:,} draws, seed {args.seed}" + (f", benefit override {override}" if override else ""))
    for k, pid in enumerate(ids):
        v = values[pid]
        print(f"  {pid:24s} first in {np.mean(first == k):6.1%}   median ${np.median(v) / 1e6:5.1f}M"
              f"   10th-90th percentile ${np.percentile(v, 10) / 1e6:5.1f}M-${np.percentile(v, 90) / 1e6:5.1f}M")


if __name__ == "__main__":
    main()
