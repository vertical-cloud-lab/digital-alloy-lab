"""The eyewear numbers of day0/safety_kit.py (parts A and B) at 400 W, the laser actually bought on Dec 18.

safety_kit.py works at 300 W, for the YLR-300-AC (parts.csv L1v1) that was the plan when it was written. The laser
bought on Dec 18 is the 400 W YLR-400-SM-EOS (L1), so the LSO needs the same numbers at 400 W. This imports
safety_kit.py unchanged and reruns its functions at 400 W (and 300 W, to check against safety-kit-numbers.md).
All figures are model figures; the LSO's evaluation decides.

    python3 desktop-lpbf/fast-track/shop/duck/safety_400.py    # prints; the review saves it to duck/out/safety_400.txt
"""
from __future__ import annotations

import importlib.util
import math
from pathlib import Path

SK_PATH = Path(__file__).resolve().parents[2] / "day0" / "safety_kit.py"
spec = importlib.util.spec_from_file_location("safety_kit", SK_PATH)
sk = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sk)

print("Eyewear: Thorlabs LG1, OD 7+ and D LB6 at 950-1080 nm (vendor, as in safety_kit.py)")
print(f"Beam: {sk.D_COL * 1e3:.0f} mm collimated (1/e2), M2 {sk.M2}, f-theta {sk.F_FT * 1e3:.0f} mm\n")
for p in (300.0, 400.0):
    print(f"At {p:.0f} W:")
    need = sk.od_needed(p)
    print(f"  A. OD needed (ANSI Z136.1, 7 mm pupil): {need:.2f}; LG1's 7+ leaves {sk.LG1['od'] - need:.1f}")
    print(f"     specular off bare Al (0.9 x): {sk.od_needed(sk.R_SPEC * p):.2f}")
    n_col = sk.lb_needed(sk.e63(p, sk.D_COL))
    print(f"  B. collimated beam (scan head off): needs D LB{n_col}; "
          f"D LB6 is rated for it only up to {sk.lb_max_power(sk.D_COL, 6):.0f} W")
    print(f"     past the f-theta's focus, D LB6 holds the full {p:.0f} W from "
          f"{sk.z_where_lb_holds(p, 6):.2f} m on")
    for z in (0.1, 0.2, 0.3, 0.5, 1.0, 2.0):
        d13 = sk.d13_past_focus(z)
        e = sk.e63(p, d13)
        n = sk.lb_needed(e)
        print(f"     {z:.1f} m past focus: 1/e diameter {d13 / math.sqrt(2) * 1e3:.1f} mm, {e:.2e} W/m2, "
              f"needs D LB{n} ({'LG1 holds' if sk.LG1['lb_d'] >= n else 'LG1 NOT rated'})")
    print()
print("The power steps at S2 (50, 100, 200, 400 W) on the collimated beam, against D LB6's limit:")
lim = sk.lb_max_power(sk.D_COL, 6)
for p in (50.0, 100.0, 200.0, 400.0):
    print(f"  {p:.0f} W: {'within' if p <= lim else 'over'} D LB6's {lim:.0f} W for a 5 mm beam")
