"""Command line for one seed of one EIFN arm on the LPBF network (``../eifn_lpbf.py``).

Writes ``{arm}{tag}_seed{S}.json`` and the steps file ``{arm}{tag}_seed{S}.steps.jsonl`` to
``OUT/reuse/q1/``; a run whose steps file exists resumes from it. ``--arm new`` is issue 464's
stored EIFN arm (a new powder every evaluation), which ``step3.py run --problem lpbf --family
eifn --sample-around-best`` also runs. Run from the repo root, one process per seed::

    OMP_NUM_THREADS=1 python -m benchmarks.partial_kgfn.orc.reuse_eifn --arm reuse --seed 0 \\
        --out benchmarks/partial_kgfn/orc/results_reuse
"""

from __future__ import annotations

import argparse
import json
import os
import resource
import sys
import time
import warnings
from pathlib import Path
from types import SimpleNamespace

import torch

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
warnings.filterwarnings("ignore")
torch.set_default_dtype(torch.double)
torch.set_num_threads(int(os.environ.get("OMP_NUM_THREADS", "2")))

from benchmarks.partial_kgfn.eifn_lpbf import ARMS, EVALS, SETTINGS, run  # noqa: E402

HERE = Path(__file__).resolve().parent


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--arm", choices=ARMS, required=True)
    p.add_argument("--seed", type=int, required=True)
    p.add_argument("--out", default=str(HERE / "results_reuse"))
    p.add_argument("--evals", type=int, default=EVALS, help="budget in full passes after the design")
    p.add_argument("--max-evals", type=int, default=None, help="stop after this many evaluations (pilots)")
    p.add_argument("--tag", default="")
    p.add_argument("--force", action="store_true")
    a = p.parse_args()
    settings = {**SETTINGS, "evals": a.evals}
    folder = Path(a.out) / "reuse" / "q1"
    folder.mkdir(parents=True, exist_ok=True)
    name = f"{a.arm}{a.tag}_seed{a.seed}"
    path = folder / f"{name}.json"
    if path.exists() and not a.force:
        print(f"skip {path.name} (exists)")
        return
    t0 = time.perf_counter()
    res = run(a.arm, a.seed, SimpleNamespace(**settings), steps_path=folder / f"{name}.steps.jsonl", max_evals=a.max_evals)
    res.update({"seed": a.seed, "family": "eifn_reuse",
                "settings": {**settings, "arm": a.arm, "tag": a.tag, "max_evals": a.max_evals},
                "total_seconds": time.perf_counter() - t0, "threads": torch.get_num_threads(),
                "peak_rss_mb": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024})
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(res))
    tmp.replace(path)
    print(f"wrote {path.name} in {res['total_seconds']:.0f} s (peak RSS {res['peak_rss_mb']:.0f} MB)", flush=True)


if __name__ == "__main__":
    main()
