"""Audit check: where pKGFN (a) puts its single tracks (issue 464, 48 runs to the full budget).

Counts the energy-group steps of each run, how many were "local" candidates (the recommendation's
inputs, as they are or perturbed, on a parent powder) against Sobol ones, how close their power,
speed and spot size are to the run's final recommendation, and how many distinct powders they
were printed on.

Run from the repo root:  python -m benchmarks.partial_kgfn.audit.single_tracks
Writes ``single_tracks_output.md`` next to this file.
"""

from __future__ import annotations

import gzip
import json
from collections import Counter
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
PK = HERE.parent / "orc" / "results_pkgfn"
FULL, N_INIT = 1051.0, 16


def load(seed: int) -> dict:
    p = PK / f"resume/pk_lpbf/pkgfn/q1/pending_long4_seed{seed}.json.gz"
    if not p.exists():
        p = PK / f"pk_lpbf/pkgfn/q1/pending_long_seed{seed}.json.gz"
    with gzip.open(p, "rt") as f:
        return json.load(f)


def main() -> None:
    kinds, n_energy, n_powders, dist, new_powder_tracks = Counter(), [], [], [], 0
    for s in range(48):
        run = load(s)
        h = [e for e in run["history"] if e["cost"] <= (N_INIT + 24) * FULL + 1e-6]
        x_final = np.array(h[-1]["x_refined"])[5:8]
        recs = run["records"]
        steps = [e for e in h[1:] if e["group"] == "energy"]
        n_energy.append(len(steps))
        powders = set()
        for e in steps:
            kinds[e["kind"]] += 1
            dist.append(float(np.abs(np.array(e["own"]) - x_final).max()))
            powders.add(e["parent"])
            new_powder_tracks += recs[e["parent"]]["batch"] > 0
        n_powders.append(len(powders))
    total = sum(kinds.values())
    dist = np.array(dist)
    L = ["# Where pKGFN (a) puts its single tracks (48 runs, to the full budget)", "",
         "Written by `audit/single_tracks.py`.", "",
         f"- Single tracks per run: median {np.median(n_energy):.0f} (range {min(n_energy)} to {max(n_energy)}); "
         f"{total} in all, {new_powder_tracks} of them on a powder the run atomized itself.",
         "- By candidate kind: " + ", ".join(f"{k} {v} ({100 * v / total:.0f}%)" for k, v in kinds.most_common()) + ".",
         f"- Largest difference in power, speed or spot size from the run's final recommendation: within 0.05 for "
         f"{100 * np.mean(dist <= 0.05):.0f}% of them, within 0.1 for {100 * np.mean(dist <= 0.1):.0f}%, median {np.median(dist):.3f}.",
         f"- Distinct powders printed on per run: median {np.median(n_powders):.0f} (range {min(n_powders)} to {max(n_powders)})."]
    (HERE / "single_tracks_output.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
