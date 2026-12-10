"""How far an open-end wrench fits around a hex, direction by direction, and what stops it (#351).

    python gv_probe.py FT-1 "Exhaust bulkhead union 1"          # every hex of the parts named so
    python gv_probe.py FT-1 "Exhaust bulkhead union 1" 10       # the same hexes moved 10 mm back along their axes

gv_checks.py's wrench (its head, handle and fist, the fist to either side) for each hex of the parts whose name starts
with the prefix, pointed every 15 degrees about the hex's axis: the longest that fits, in 10 mm steps to 290 mm, and
what the next step hits. The optional distance moves the hex against its axis first (for a bulkhead, inboard), a
what-if for a fitting with a longer end. gv_checks' combination wrench is 12 af + 20 mm long, its stubby 6 af + 40.
"""
import math
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent


def main(state, prefix, back=0.0):
    import ft_model as M          # noqa: E402  (ft_model puts this folder on sys.path)
    import gv_checks as C
    t0 = time.time()
    scene = C.Scene(M.build(state))
    for lay in M.GV.LAST:
        for label, gp in lay.gps:
            if not label.startswith(prefix):
                continue
            def own(nm, label=label):
                return nm == label or nm.startswith(label + ": ")
            for h in gp.hexes:
                if h.af <= 0:
                    continue
                a = np.array(h.a, float) / np.linalg.norm(h.a)
                c = np.array(h.c, float) - a * back
                t = max(min(0.3 * h.af + 2.5, h.h - 1.0), 2.0)
                e1 = C._perp(a)
                cand = scene.near(c, 400.0, own)
                print(f"{label}: {h.name}, af {h.af:.2f} at {np.round(c, 1)}, axis {np.round(a, 2)}; wrenches "
                      f"{12 * h.af + 20:.0f} and {6 * h.af + 40:.0f} mm")
                for i in range(0, 72, 3):
                    R = C._frame(a, math.radians(i * 5.0), e1)
                    best, hit = 0, []
                    for L in range(60, 300, 10):
                        hs = [set(C.Scene.hits(C._wrench(h.af, t, float(L), side), R, c, cand)) for side in (1, -1)]
                        if all(hs):
                            hit = sorted(hs[0] | hs[1])
                            break
                        best = L
                    print(f"  {i * 5:3d} deg, toward {np.round(R[:, 0], 2)}: free to {best} mm"
                          + (f"; then {', '.join(n[:50] for n in hit)}" if hit else ""))
    print(f"{time.time() - t0:.0f} s")


if __name__ == "__main__":
    sys.path.insert(0, str(HERE.parents[1]))
    main(sys.argv[1], sys.argv[2], float(sys.argv[3]) if len(sys.argv) > 3 else 0.0)
