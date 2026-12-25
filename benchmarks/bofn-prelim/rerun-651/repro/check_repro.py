"""Check that re-running the stored (old-search) planners reproduces the stored runs.

    BOFN_NO_REC=1 python run_sweep.py --kappas 1.0 --seeds 0-0 \
        --kinds pkgfn tiered random ei eifn eifn_reuse tiered_naive --out /tmp/repro
    python rerun-651/repro/check_repro.py /tmp/repro > rerun-651/repro/repro_k1.md

BOFN_NO_REC only skips the paper-protocol recommender (`rec`), which draws from
its own generators, so it cannot change any purchase; `rec` is not compared.
"""

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[2]
new_root = Path(sys.argv[1])
print("| run | steps (stored / re-run) | same purchases | same spend | max abs diff, best validated | max abs diff, rec_printed |")
print("|---|---|---|---|---|---|")
for p in sorted(new_root.glob("k*/*.json")):
    new = json.loads(p.read_text())
    old = json.loads((HERE / "results" / p.parent.name / p.name).read_text())
    ro, rn = old["rows"], new["rows"]
    same_a = [r["action"] for r in ro] == [r["action"] for r in rn]
    same_s = [r["spent"] for r in ro] == [r["spent"] for r in rn]
    n = min(len(ro), len(rn))
    dbv = max(abs(ro[i]["best_validated"] - rn[i]["best_validated"]) for i in range(n))
    drp = max(abs(ro[i]["rec_printed"] - rn[i]["rec_printed"]) for i in range(n))
    print(f"| {p.parent.name}/{p.stem} | {len(ro)} / {len(rn)} | {same_a} | {same_s} | {dbv:.1e} | {drp:.1e} |")
