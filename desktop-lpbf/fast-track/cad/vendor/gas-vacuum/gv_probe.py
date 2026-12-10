"""How far an open-end wrench fits around a hex, direction by direction, and what stops it (#351).

    python gv_probe.py FT-1 "Exhaust bulkhead union 1"              # every hex of the parts named so
    python gv_probe.py FT-1 "Exhaust bulkhead union 1" 10           # the same hexes moved 10 mm back along their axes
    python gv_probe.py FT-1 "Exhaust bulkhead union 1" --crowfoot   # a crowfoot, extension and ratchet instead

gv_checks.py's wrench (its head, handle and fist, the fist to either side) for each hex of the parts whose name starts
with the prefix, pointed every 15 degrees about the hex's axis: the longest that fits, in 10 mm steps to 290 mm, and
what the next step hits. The optional distance moves the hex against its axis first (for a bulkhead, inboard), a
what-if for a fitting with a longer end. gv_checks' combination wrench is 12 af + 20 mm long, its stubby 6 af + 40.

--crowfoot tries an open crowfoot of the hex's size (gv_checks' head thickness, its drive 0.9 af + 8 mm from the hex's
axis) on a 3/8 in. drive: no extension, 3 in. or 6 in. (Ø16), along the hex's axis away from the way it points, then a
ratchet (head Ø38 x 24, handle 190 x 18 x 12, a fist at its end) with its handle at 12 angles to the crowfoot. Held
rigid, the set has to turn the nut through 60 degrees (a straight open end re-seats every 60), in 5-degree steps. The
crowfoot may touch the part it grips; the extension, ratchet and fist may not. --reach=<mm> and --head=<mm> set the
crowfoot's drive distance from the hex's axis and the ratchet head's diameter.
"""
import math
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
EXT_MM = (0.0, 76.2, 152.4)            # 3/8 in. drive: no extension, 3 in., 6 in.
TOOL = dict(reach=None, head=38.0)     # the crowfoot's drive from the hex's axis (None: 0.9 af + 8), the ratchet head's Ø


def _crowfoot(C, af, t, ext, psi):
    """(the crowfoot itself, which grips the hex; the extension, ratchet and fist, which mustn't touch its part)."""
    import cadquery as cq
    V = cq.Vector
    d = TOOL["reach"] or 0.9 * af + 8.0
    rh = TOOL["head"] / 2

    def jaw():
        hw = 1.1 * af
        head = cq.Solid.makeBox(d + 14.0 + 0.65 * af, 2 * hw, t, V(-0.65 * af, -hw, -t / 2))
        mouth = cq.Solid.makeBox(1.25 * af + 1.0, 1.04 * af, t + 2.0, V(-0.65 * af - 1.0, -0.52 * af, -t / 2 - 1.0))
        return head.cut(mouth).clean()

    def drive():
        z = -t / 2 - 0.5
        s = None
        if ext > 0:
            s = cq.Solid.makeCylinder(8.0, ext, V(d, 0, z - ext), V(0, 0, 1))
            z -= ext
        hd = cq.Solid.makeCylinder(rh, 24.0, V(d, 0, z - 24.0), V(0, 0, 1))
        s = hd if s is None else s.fuse(hd)
        zc = z - 12.0
        arm = cq.Solid.makeBox(190.0, 18.0, 12.0, V(d, -9.0, zc - 6.0))
        fist = cq.Solid.makeBox(60.0, 30.0, 24.0, V(d + 130.0, -15.0, zc - 30.0))
        arm = arm.fuse(fist).rotate(V(d, 0, 0), V(d, 0, 1), psi)
        return s.fuse(arm).clean()
    return (C._tool(("crowfoot jaw", round(af, 2), round(t, 2), d), jaw),
            C._tool(("crowfoot drive", round(af, 2), round(t, 2), ext, psi, d, rh), drive))


def crowfoot(C, scene, h, c, a, own):
    t = max(min(0.3 * h.af + 2.5, h.h - 1.0), 2.0)
    e1 = C._perp(a)
    cand = scene.near(c, 450.0, own)                     # the jaw grips the hex: its own part left out
    cand_all = scene.near(c, 450.0, lambda nm: False)    # the drive and ratchet mustn't touch even that
    for ext in EXT_MM:
        best = []
        for psi in range(0, 360, 30):
            jaw, drv = _crowfoot(C, h.af, t, ext, float(psi))
            hits = []
            for i in range(72):
                R = C._frame(a, math.radians(i * 5.0), e1)
                hits.append(C.Scene.hits(jaw, R, c, cand) + C.Scene.hits(drv, R, c, cand_all))
            free = [not x for x in hits]
            wins = [i * 5 for i in range(72) if all(free[(i + j) % 72] for j in range(13))]
            bl = {}
            for x in hits:
                for nm in x:
                    bl[nm] = bl.get(nm, 0) + 1
            best.append((len(wins), psi, wins[:1], sorted(bl, key=lambda k: -bl[k])[:2], sum(free)))
        best.sort(key=lambda b: (-b[0], -b[4]))
        n, psi, w0, bl, nfree = best[0]
        print(f"  crowfoot, extension {ext:.0f} mm: " + (f"turns 60 deg from {w0[0]} deg ({n} starts), handle at {psi} deg"
              if n else f"no 60-degree window (at best {nfree * 5} deg free in all, handle at {psi} deg); stopped by "
              + ", ".join(b[:50] for b in bl)))


def main(state, prefix, back=0.0, crow=False):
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
                print(f"{label}: {h.name}, af {h.af:.2f} at {np.round(c, 1)}, axis {np.round(a, 2)}; wrenches "
                      f"{12 * h.af + 20:.0f} and {6 * h.af + 40:.0f} mm")
                if crow:
                    crowfoot(C, scene, h, c, a, own)
                    continue
                t = max(min(0.3 * h.af + 2.5, h.h - 1.0), 2.0)
                e1 = C._perp(a)
                cand = scene.near(c, 400.0, own)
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
    for x in sys.argv[1:]:
        if x.startswith("--reach="):
            TOOL["reach"] = float(x.split("=")[1])
        elif x.startswith("--head="):
            TOOL["head"] = float(x.split("=")[1])
    args = [x for x in sys.argv[1:] if not x.startswith("--")]
    main(args[0], args[1], float(args[2]) if len(args) > 2 else 0.0, "--crowfoot" in sys.argv)
