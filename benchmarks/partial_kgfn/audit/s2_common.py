"""Loaders and paired statistics shared by the audit's second-session scripts.

Reads only the committed per-seed files of issues 343 and 464; imports none of the repo's
analysis code and none of the first session's scripts.
"""

from __future__ import annotations

import gzip
import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ORC = HERE.parent / "orc"
PK = ORC / "results_pkgfn"
C_LPBF = ORC / "results_followup" / "c_lpbf"
FULL = 1051.0
N_INIT = 16
SEEDS = range(48)
GROUPS = ["calphad", "powder", "energy", "scan", "thermal", "density", "mech"]


def _load(p: Path) -> dict:
    return json.load(gzip.open(p) if p.suffix == ".gz" else open(p))


def pkgfn_a(seed: int) -> dict:
    """The 48 h pKGFN (a) run of a seed: the resumed run where there is one."""
    p = PK / f"resume/pk_lpbf/pkgfn/q1/pending_long4_seed{seed}.json.gz"
    if not p.exists():
        p = PK / f"pk_lpbf/pkgfn/q1/pending_long_seed{seed}.json.gz"
    return _load(p)


def pkgfn_d(seed: int) -> dict:
    p = PK / f"pk_lpbf/pkgfn/q1/pending_point_long_seed{seed}.json.gz"
    return _load(p if p.exists() else p.with_suffix(""))


def eifn_sab(seed: int) -> dict:
    return _load(PK / f"pk_lpbf/eifn/q1/pending_sab_s025_seed{seed}.json")


def eifn_c(seed: int, nodes: str = "") -> dict:
    """PR 381's item C runs: ``nodes`` is "" for (a), "_point" for (d), "_map" for MAP."""
    return _load(C_LPBF / "eifn" / "q1" / f"pending{nodes}_seed{seed}.json")


def at_budget(history: list[dict], n_full: float) -> dict:
    """The last state whose cost is at or under ``n_full`` full evaluations after the design
    (the published tables' rule)."""
    lim = (N_INIT + n_full) * FULL + 1e-6
    return [h for h in history if h["cost"] <= lim][-1]


def lg(a) -> np.ndarray:
    return np.log10(np.asarray(a, dtype=float))


def paired(d, n_boot: int = 20000, n_flip: int = 200000, seed: int = 20261225) -> dict:
    """Mean of the paired differences ``d``, a 95% percentile-bootstrap interval and a two-sided
    sign-flip p."""
    d = np.asarray(d, dtype=float)
    rng = np.random.default_rng(seed)
    bs = d[rng.integers(0, d.size, (n_boot, d.size))].mean(1)
    flips = rng.choice([-1.0, 1.0], size=(n_flip, d.size))
    p = ((np.abs((flips * d).mean(1)) >= abs(d.mean()) - 1e-15).sum() + 1) / (n_flip + 1)
    return {"mean": float(d.mean()), "lo": float(np.percentile(bs, 2.5)), "hi": float(np.percentile(bs, 97.5)),
            "p": float(p), "n": int(d.size), "neg": int((d < 0).sum())}


def fmt(s: dict, ratio: bool = False) -> str:
    out = f"{s['mean']:+.2f} [{s['lo']:+.2f}, {s['hi']:+.2f}], p = {s['p']:.3f}, {s['neg']} of {s['n']} lower"
    if ratio:
        out += f", {10 ** abs(s['mean']):.2f}x"
    return out
