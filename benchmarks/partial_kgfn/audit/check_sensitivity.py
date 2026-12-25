"""Audit check: which of the 13 inputs matter near the LPBF optimum?

Moves one input at a time by 0.1 (into the box) from the audit's maximizer
(``check_optimum.json``) and reports the loss in the true objective, as it is and after the laser
power alone is re-tuned (a one-dimensional search), which restores the keyholing limit.

Run from the repo root:  python -m benchmarks.partial_kgfn.audit.check_sensitivity
Writes ``check_sensitivity_output.md`` next to this file.
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import torch
from scipy.optimize import minimize_scalar

torch.set_default_dtype(torch.double)
torch.set_num_threads(1)

from benchmarks.partial_kgfn.lpbf_problem import INPUT_NAMES, LPBFNetwork  # noqa: E402

HERE = Path(__file__).resolve().parent
POWER = 5


def main() -> None:
    prob = LPBFNetwork(window=True)
    opt = json.loads((HERE / "check_optimum.json").read_text())
    x0, f0 = np.array(opt["x"]), opt["constrained_max"]

    def f(x) -> float:
        with torch.no_grad():
            return float(prob.objective_true(torch.tensor(x).unsqueeze(0)))

    def retuned(x) -> float:
        def g(p):
            y = x.copy()
            y[POWER] = p
            return -f(y)
        best = min((minimize_scalar(g, bounds=(lo, lo + 0.1), method="bounded", options={"xatol": 1e-10})
                    for lo in np.arange(0.0, 1.0, 0.1)), key=lambda r: r.fun)
        return -best.fun

    L = ["# Which inputs matter near the LPBF optimum", "",
         "Written by `audit/check_sensitivity.py`. Each input is moved by 0.1 from the maximizer (toward the",
         "inside of the box where it sits on a bound), the others held. Loss in the true objective, x 1e-3.", "",
         "| input | at the maximizer | loss as moved | loss after re-tuning power alone |", "|---|---|---|---|"]
    for i, name in enumerate(INPUT_NAMES):
        x = x0.copy()
        x[i] = x0[i] - 0.1 if x0[i] >= 0.1 else x0[i] + 0.1
        raw = f0 - f(x)
        L.append(f"| {name} | {x0[i]:.3f} | {raw * 1e3:.2f} | "
                 + ("" if i == POWER else f"{(f0 - retuned(x)) * 1e3:.2f}") + " |")
    x = x0.copy()
    x[POWER] = x0[POWER] + 0.1
    L += ["", f"Power moved up by 0.1 instead (into keyholing): loss {(f0 - f(x)) * 1e3:.2f} x 1e-3.",
          f"Power moved by 0.01: {(f0 - f(np.where(np.arange(13) == POWER, x0 - 0.01, x0))) * 1e3:.3f} down, "
          f"{(f0 - f(np.where(np.arange(13) == POWER, x0 + 0.01, x0))) * 1e3:.3f} up (x 1e-3)."]
    (HERE / "check_sensitivity_output.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
