"""Compare our derived enclosure-frame models with the vendor CAD they were measured on (#350).

    python fetch_vendor.py            # the vendor files, into /tmp/ef-vcad (sha256-checked, not committed)
    python ef_verify.py [--dest /tmp/ef-vcad] [--only frame,plate]

For each part: both volumes, and the two one-sided differences (ours minus the vendor's, the vendor's minus ours) as a
share of the vendor's volume. A grade-A part should sit within a few per cent both ways. Prints a Markdown table.
"""
from __future__ import annotations

import argparse
import math
import os
import sys

import cadquery as cq

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import ef_cube as CUBE  # noqa: E402
import ef_saginaw as SAG  # noqa: E402
import fetch_vendor as FV  # noqa: E402

V = cq.Vector


def load(path):
    s = cq.importers.importStep(path)
    sols = []
    for v in s.vals():
        sols += v.Solids()
    return sols


def comp(sols):
    return cq.Compound.makeCompound(sols) if len(sols) > 1 else sols[0]


def one(sols):
    """Fuse solids into one (a welded part the vendor drew as several bodies)."""
    s = sols[0]
    for o in sols[1:]:
        s = s.fuse(o, tol=1e-4)
    return s


def common(a, b):
    """The volume a and b share. OCC's booleans sometimes fail quietly on faces that coincide by design, so try a few
    ways and keep the first plausible answer (no more than either volume, more than half the smaller)."""
    lo, hi = 0.5 * min(a.Volume(), b.Volume()), min(a.Volume(), b.Volume()) * 1.001
    for f in (lambda: a.intersect(b), lambda: a.intersect(b, tol=1e-4), lambda: a.Volume() - a.cut(b).Volume(),
              lambda: a.intersect(b, tol=1e-3)):
        try:
            r = f()
            v = r if isinstance(r, float) else r.Volume()
        except Exception:
            continue
        if lo <= v <= hi:
            return v
    return float("nan")


def diff(ours, theirs):
    """Pair each of our solids with the vendor solid nearest it (bbox centres), sum what each pair shares."""
    va, vb = sum(s.Volume() for s in ours), sum(s.Volume() for s in theirs)
    left = list(theirs)
    shared = 0.0
    for s in sorted(ours, key=lambda s: -s.Volume()):
        c = s.BoundingBox().center
        k = min(range(len(left)), key=lambda i: (left[i].BoundingBox().center - c).Length
                + abs(left[i].Volume() - s.Volume()) ** (1 / 3))
        shared += common(s, left.pop(k))
        if not left:
            break
    return va, vb, va - shared, vb - shared


def hinge_vendor_closed(sols):
    """Turn the vendor's leaf B and its two screws shut about the pin (23.02 deg; see ef_cube's hinge notes)."""
    ang = math.degrees(math.atan2(2.52, 5.93))
    out = []
    for so in sols:
        b = so.BoundingBox()
        if (abs(so.Volume() - 10794) < 5 and b.zmin < -20) or (abs(so.Volume() - 625) < 3 and b.zmin < -10):
            so = so.rotate(V(25.4, 0, -1.27), V(25.4, 1, -1.27), ang)
        out.append(so)
    return out


def pick(*vols, fuse=False):
    """Keep the vendor solids whose volumes match (to 0.1 %); fuse them into one (welded parts drawn as several)."""
    def f(sols):
        keep = [s for s in sols if any(abs(s.Volume() - v) < 1e-3 * v for v in vols)]
        return [one(keep)] if fuse else keep
    return f


SAG_STEP = ("saginaw-enclosure", "SCE-16EL1208SSLP.stp")

CASES = {
    "frame": ("P107540", lambda: CUBE.frame(), None, True),
    "plate": ("P108171", lambda: CUBE.plate(), None, True),
    "hinge": ("P106868", lambda: list(CUBE.hinge_closed()), hinge_vendor_closed, True),
    "knob": ("P107936", lambda: list(CUBE.quick_knob(tight=False)), None, False),
    "u-clamp": ("P108102", lambda: list(CUBE.u_clamp(0, 0)), None, False),
    "box body": (SAG_STEP, lambda: SAG.body(), pick(606387, 140729, fuse=True), True),
    "box door": (SAG_STEP, lambda: SAG.door(), pick(265292), False),
    "box gasket": (SAG_STEP, lambda: SAG.gasket(), pick(114726), True),
    "box studs": (SAG_STEP, lambda: SAG.studs(), pick(2199), True),
}


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--dest", default="/tmp/ef-vcad")
    ap.add_argument("--only", default="")
    a = ap.parse_args()
    keys = [k for k in a.only.split(",") if k] or list(CASES)
    print("| part | vendor file | ours (cm³) | vendor (cm³) | ours − vendor | vendor − ours |")
    print("|---|---|---:|---:|---:|---:|")
    for k in keys:
        pn, build, fix, booleans = CASES[k]
        p = FV.path(pn[0], a.dest, pn[1]) if isinstance(pn, tuple) else FV.path(pn, a.dest)
        pn = pn[1] if isinstance(pn, tuple) else pn
        if not os.path.exists(p):
            print("| %s | %s | (run fetch_vendor.py) | | | |" % (k, pn))
            continue
        theirs = load(p)
        if fix:
            theirs = fix(theirs)
        ours = build()
        ours = [s for o in (ours if isinstance(ours, list) else [ours]) for s in o.Solids()]
        if booleans:
            va, vb, d1, d2 = diff(ours, theirs)
            print("| %s | %s | %.1f | %.1f | %.2f %% | %.2f %% |" % (k, pn, va / 1e3, vb / 1e3, 100 * d1 / vb, 100 * d2 / vb))
        else:
            va, vb = sum(s.Volume() for s in ours), sum(s.Volume() for s in theirs)
            print("| %s | %s | %.1f | %.1f | volume %+.1f %% | (volume only) |" % (k, pn, va / 1e3, vb / 1e3,
                                                                                    100 * (va - vb) / vb))
        sys.stdout.flush()


if __name__ == "__main__":
    main()
