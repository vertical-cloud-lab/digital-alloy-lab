"""Kou's crack index from any Scheil curve, checked on binary Al-Si against Hyer et al. 2021 (issue 450).

Kou's index is the largest |dT/d(f_S^1/2)| up to f_S^1/2 = 0.99 (Kou 2021, doi:10.3390/met11091442). The screen in
README section 6 ranks pad crack counts against it, so the lab needs the index for each composition it casts. This
script does two things:

  1. kou_index(T, fs) computes the index from a tabulated Scheil curve, such as one exported from Thermo-Calc (TCAL) or
     Pandat. Run `python models/kou_index.py curve.csv` on a CSV whose first two columns (or columns named T and fs)
     hold temperature and solid fraction.
  2. A check: for binary Al-Si, Scheil with a straight liquidus and a constant partition coefficient has a closed form.
     Sampled at 1 K steps and passed through kou_index, it should reproduce the index Hyer et al. (2021,
     doi:10.1016/j.actamat.2021.116698) computed with Pandat's PanAl database for the Al-Si binaries they printed. It
     also shows how the composition with the largest index moves with the 0.99 cutoff.

Al-Si inputs are textbook values: pure Al melts at 660.45 C; the eutectic is at 577 C and 12.6 wt% Si; the maximum
solubility of Si in Al is 1.65 wt% (the assessment behind them is Murray & McAlister 1984, doi:10.1007/BF02868729,
not re-read here). Hyer's values come from Edison's crack-index review (edison/crack-indices/answer.md, line 24).

Run: python models/kou_index.py            (writes out/kou_index.json)
     python models/kou_index.py curve.csv  (prints the index for that curve)
"""
from __future__ import annotations

import csv
import json
import pathlib
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE.parent / "out"

AL_SI = {"Tm": 660.45, "Te": 577.0, "Ce": 12.6, "Cs_max": 1.65}
# Hyer et al. 2021 (Pandat, PanAl, Scheil): index in degC at wt% Si, via edison/crack-indices/answer.md
HYER = {0.5: 5875.0, 1.0: 2292.17, 1.5: 1324.0, 2.0: 945.0, 2.5: 734.0, 4.0: 449.0, 10.0: 94.53}
# What Hyer et al. saw in LPBF (README section 5.1): cracked, hairline cracks, or none
HYER_LPBF = {0.5: "hairline cracks", 1.0: "cracked", 2.0: "cracked", 4.0: "no cracks", 12.6: "no cracks",
             16.0: "no cracks"}


def kou_index(T, fs, cutoff: float = 0.99) -> tuple[float, float]:
    """Largest |dT/d(fs^1/2)| for fs^1/2 <= cutoff, from a tabulated curve in any order and at any step.

    The slope is taken over each interval between successive points. An interval that crosses the cutoff is clipped
    there by linear interpolation. Returns (index, fs^1/2 at the middle of the steepest interval).
    """
    T, fs = np.asarray(T, float), np.asarray(fs, float)
    order = np.argsort(fs, kind="stable")
    x, T = np.sqrt(np.clip(fs[order], 0.0, 1.0)), T[order]
    best, where = 0.0, float("nan")
    for i in range(len(x) - 1):
        x0, x1, T0, T1 = x[i], x[i + 1], T[i], T[i + 1]
        if x0 >= cutoff or x1 <= x0:
            continue
        if x1 > cutoff:
            T1 = T0 + (T1 - T0) * (cutoff - x0) / (x1 - x0)
            x1 = cutoff
        s = abs((T1 - T0) / (x1 - x0))
        if s > best:
            best, where = s, 0.5 * (x0 + x1)
    return best, where


def binary_linear(C0: float, Tm: float, Te: float, Ce: float, Cs_max: float):
    """Slope m, partition coefficient k and eutectic solid fraction for a straight liquidus and constant k."""
    m, k = (Te - Tm) / Ce, Cs_max / Ce
    fs_e = 1.0 - (C0 / Ce) ** (1.0 / (1.0 - k)) if C0 < Ce else 0.0
    return m, k, fs_e


def scheil_curve(C0: float, dT: float = 1.0, **p):
    """Scheil T-fs curve sampled every dT kelvin from the liquidus to the eutectic, then the eutectic plateau."""
    m, k, fs_e = binary_linear(C0, **p)
    T_liq = p["Tm"] + m * C0
    T = np.arange(T_liq, p["Te"], -dT)
    fs = 1.0 - ((T - p["Tm"]) / (m * C0)) ** (1.0 / (k - 1.0))
    return np.r_[T, p["Te"], p["Te"]], np.r_[fs, fs_e, 1.0]


def index_exact(C0: float, cutoff: float = 0.99, **p) -> float:
    """Closed-form index: |m| C0 (1-k) (1-fs)^(k-2) 2 fs^1/2 rises with fs, so its maximum is at min(fs_e, cutoff^2)."""
    m, k, fs_e = binary_linear(C0, **p)
    f = min(fs_e, cutoff ** 2)
    return abs(m) * C0 * (1 - k) * (1 - f) ** (k - 2) * 2 * f ** 0.5


def peak_composition(cutoff: float, **p) -> tuple[float, float]:
    """Composition with the largest index: where the eutectic starts exactly at the cutoff."""
    m, k, _ = binary_linear(0.1, **p)
    C_star = p["Ce"] * (1 - cutoff ** 2) ** (1 - k)
    return C_star, index_exact(C_star, cutoff, **p)


def check() -> dict:
    rows = []
    for C0, hyer in HYER.items():
        T, fs = scheil_curve(C0, dT=1.0, **AL_SI)
        sampled, x_at = kou_index(T, fs)
        exact = index_exact(C0, **AL_SI)
        rows.append({"wt_pct_Si": C0, "exact": round(exact, 1), "sampled_1K": round(float(sampled), 1),
                     "sampled_vs_exact": round(float(sampled / exact) - 1, 4), "fs_half_at_max": round(float(x_at), 4),
                     "hyer_pandat": hyer, "ratio_to_hyer": round(float(sampled / hyer), 3),
                     "lpbf_hyer_2021": HYER_LPBF.get(C0, "not printed")})
    peaks = []
    for cutoff in (0.95, 0.96, 0.97, 0.98, 0.99, 0.995):
        C_star, idx = peak_composition(cutoff, **AL_SI)
        peaks.append({"cutoff_fs_half": cutoff, "wt_pct_Si_at_peak": round(float(C_star), 3),
                      "peak_index": round(float(idx))})
    # Sensitivity of the check to the solubility input (1.5 at% Si = 1.56 wt% is the other value quoted)
    alt = dict(AL_SI, Cs_max=1.56)
    sens = {C0: round(index_exact(C0, **alt) / index_exact(C0, **AL_SI), 3) for C0 in HYER}
    return {
        "model": "Scheil with a straight liquidus and constant k (closed form), sampled at 1 K and passed through "
                 "kou_index(); cutoff fs^1/2 = 0.99 as in Kou 2021",
        "inputs_Al_Si": AL_SI,
        "inputs_basis": "textbook values; assessment Murray & McAlister 1984, doi:10.1007/BF02868729 (not re-read)",
        "check_vs_hyer_2021": rows,
        "peak_vs_cutoff": peaks,
        "ratio_if_Cs_max_1.56wt": sens,
    }


def from_csv(path: str) -> None:
    with open(path, newline="") as fh:
        rows = list(csv.reader(fh))
    head = [h.strip().lower() for h in rows[0]]
    iT = head.index("t") if "t" in head else 0
    ifs = head.index("fs") if "fs" in head else 1
    data = np.array([[float(r[iT]), float(r[ifs])] for r in rows[1:] if r and r[iT].strip()])
    idx, x = kou_index(data[:, 0], data[:, 1])
    print(f"Kou index {idx:.0f} K at fs^1/2 = {x:.4f} ({len(data)} points; cutoff 0.99)")


if __name__ == "__main__":
    if len(sys.argv) > 1:
        from_csv(sys.argv[1])
        sys.exit()
    res = check()
    OUT.mkdir(exist_ok=True)
    (OUT / "kou_index.json").write_text(json.dumps(res, indent=1))
    for r in res["check_vs_hyer_2021"]:
        print(r)
    for r in res["peak_vs_cutoff"]:
        print(r)
    print("ratio if Cs_max = 1.56 wt%:", res["ratio_if_Cs_max_1.56wt"])
