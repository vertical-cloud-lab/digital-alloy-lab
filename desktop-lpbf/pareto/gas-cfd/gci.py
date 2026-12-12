"""Grid convergence index after Celik et al. (2008), J. Fluids Eng. 130, 078001 (doi:10.1115/1.2960953), as the repo's
fast-track/analysis/cfd/post_t3.py uses it: three meshes, h = (1/N)^(1/dim), the observed order p by fixed-point
iteration, the extrapolated value and the fine mesh's GCI with a safety factor of 1.25.

Two additions: the 2D cases use h = (1/N)^(1/2); and a monotone series whose last change is not smaller than the one
before (convergence ratio |e21/e32| >= 1 at about equal refinement ratios, Stern et al. 2001, doi:10.1115/1.1412235)
is called "monotone, not converging" with no order or GCI, since Celik's formula takes |ln|e32/e21|| and would
return an order for it; an observed order outside 0.5-6 (the schemes are second order) gets no GCI either. Each GCI
also comes with Oberkampf & Roy's (2010, section 8.6.3) more conservative one, `gci_fine_roy`: a safety factor of 3
and the order held to 0.5-2 unless the observed order is within 10 % of 2.

  gci(f1, f2, f3, n1, n2, n3, dim=3)   # 1 = fine, 3 = coarse; n = cell counts
"""
from __future__ import annotations

import math


def gci(f1, f2, f3, n1, n2, n3, fs=1.25, dim=3):
    h1, h2, h3 = (1.0 / n1) ** (1 / dim), (1.0 / n2) ** (1 / dim), (1.0 / n3) ** (1 / dim)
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
    if e32 != 0 and abs(e21 / e32) * (r32 - 1.0) / (r21 - 1.0) >= 1.0:
        # the change grows (or holds) as the mesh is refined: not in the asymptotic range
        rng = max(f1, f2, f3) - min(f1, f2, f3)
        out.update(kind="monotone, not converging", p=None, f_ext=None, gci_fine=None,
                   band=[min(f1, f2, f3), max(f1, f2, f3)], half_range_rel=rng / 2 / abs(f1) if f1 else None,
                   converging_ratio=round(abs(e21 / e32), 3))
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
    if not ok or p < 0.5 or p > 6:
        rng = max(f1, f2, f3) - min(f1, f2, f3)
        out.update(kind="monotone, no order found", p=None, f_ext=None, gci_fine=None,
                   band=[min(f1, f2, f3), max(f1, f2, f3)], half_range_rel=rng / 2 / abs(f1) if f1 else None)
        return out
    f_ext = (r21 ** p * f1 - f2) / (r21 ** p - 1)
    ea21 = abs((f1 - f2) / f1) if f1 else float("inf")
    g = fs * ea21 / (r21 ** p - 1)
    near = abs(p - 2.0) <= 0.2
    pr = p if near else min(max(0.5, p), 2.0)
    g_roy = (1.25 if near else 3.0) * ea21 / (r21 ** pr - 1)
    out.update(kind="monotone", p=round(p, 3), f_ext=f_ext, gci_fine=g, gci_fine_roy=g_roy,
               converging_ratio=round(abs(e21 / e32), 3) if e32 else None)
    return out


if __name__ == "__main__":
    # Celik et al.'s table 1 example (reattachment length): p 1.53? (check order of magnitude only)
    print(gci(6.063, 5.972, 5.863, 18000, 8000, 4500))
