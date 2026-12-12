"""Grid convergence index after Celik et al. (2008), J. Fluids Eng. 130, 078001 (doi:10.1115/1.2960953), as the repo's
analysis/cfd/post_t3.py uses it: three meshes, h = (1/N)^(1/3), the observed order p by fixed-point iteration, the
extrapolated value and the fine mesh's GCI with a safety factor of 1.25.

  gci(f1, f2, f3, n1, n2, n3)   # 1 = fine, 3 = coarse; n = cell counts
"""
from __future__ import annotations

import math


def gci(f1, f2, f3, n1, n2, n3, fs=1.25):
    h1, h2, h3 = (1.0 / n1) ** (1 / 3), (1.0 / n2) ** (1 / 3), (1.0 / n3) ** (1 / 3)
    r21, r32 = h2 / h1, h3 / h2
    e21, e32 = f2 - f1, f3 - f2
    out = dict(f_fine=f1, f_medium=f2, f_coarse=f3, r21=round(r21, 3), r32=round(r32, 3))
    if abs(e21) < 1e-12 * max(1.0, abs(f1)) and abs(e32) < 1e-12 * max(1.0, abs(f1)):
        out.update(kind="flat", p=None, f_ext=f1, gci_fine=0.0)
        return out
    if e21 * e32 < 0:
        # oscillatory: no order; bound the error by half the range of the three
        rng = max(f1, f2, f3) - min(f1, f2, f3)
        out.update(kind="oscillatory", p=None, f_ext=None, gci_fine=None,
                   band=[min(f1, f2, f3), max(f1, f2, f3)], half_range_rel=rng / 2 / abs(f1) if f1 else None)
        return out
    s = math.copysign(1.0, e32 / e21) if e21 != 0 else 1.0
    p = 2.0
    ok = False
    for _ in range(200):
        try:
            q = math.log((r21 ** p - s) / (r32 ** p - s))
            pn = abs(math.log(abs(e32 / e21)) + q) / math.log(r21)
        except (ValueError, ZeroDivisionError):
            break
        if abs(pn - p) < 1e-7:
            p, ok = pn, True
            break
        p = pn
    if not ok or p <= 0 or p > 12:
        rng = max(f1, f2, f3) - min(f1, f2, f3)
        out.update(kind="monotone, no order found", p=None, f_ext=None, gci_fine=None,
                   band=[min(f1, f2, f3), max(f1, f2, f3)], half_range_rel=rng / 2 / abs(f1) if f1 else None)
        return out
    f_ext = (r21 ** p * f1 - f2) / (r21 ** p - 1)
    ea21 = abs((f1 - f2) / f1) if f1 else float("inf")
    g = fs * ea21 / (r21 ** p - 1)
    out.update(kind="monotone", p=round(p, 3), f_ext=f_ext, gci_fine=g,
               converging_ratio=round(abs(e21 / e32), 3) if e32 else None)
    return out


if __name__ == "__main__":
    # Celik et al.'s table 1 example (reattachment length): p 1.53? (check order of magnitude only)
    print(gci(6.063, 5.972, 5.863, 18000, 8000, 4500))
