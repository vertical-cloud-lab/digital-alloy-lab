"""The most tiered screening can score, per seed: the better of its shortlist ceiling
(check/tiered_ceiling.txt, the best true objective over the four shortlisted alloys and all
process settings) and the best of the five starting designs every method shares, which the
score (best tensile-tested design) also counts.

    python check/tiered_cap.py > check/tiered_cap.txt

The starting designs are read from the random-search runs (row 0, spend $0), which share them
with every other method.
"""

import json
import re
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent.parent))
import analyze as A  # noqa: E402


def main():
    txt = (HERE / "tiered_ceiling.txt").read_text().splitlines()
    ceil = {}
    for i, line in enumerate(txt):
        m = re.match(r"kappa = ([0-9.]+):", line)
        if m:
            ceil[float(m.group(1))] = np.array([float(v) for v in re.findall(r"[0-9.]+", txt[i + 1])])
    for kappa in (1.0, 0.0):
        runs = sorted((HERE.parent / "results-opt" / f"k{kappa:g}").glob("random_s*.json"))
        if len(runs) < 20:
            continue
        start = np.zeros(20)
        for p in runs:
            r = json.loads(p.read_text())
            assert r["rows"][0]["spent"] == 0.0
            start[r["seed"]] = 100 * r["rows"][0]["best_validated"] / A.optimum(kappa)
        c = ceil[kappa]
        cap = np.maximum(c, start)
        above = [int(s) for s in np.where(start > c)[0]]
        print(f"kappa = {kappa:g}: cap {cap.mean():.1f}% of the optimum (seeds 0-19; min {cap.min():.1f}, max {cap.max():.1f}); "
              f"shortlist ceiling {c.mean():.1f}%; a starting design beats the shortlist on seeds {above}")
        print("   per seed:", " ".join(f"{v:.1f}" for v in cap))
        print("   best starting design:", " ".join(f"{v:.1f}" for v in start))


if __name__ == "__main__":
    main()
