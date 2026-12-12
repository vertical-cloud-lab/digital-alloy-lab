"""Clash check of #409's fixturing against every part of each state.

The parts checked are the bench and what holds things to it and to the room: parts.csv B1-B10 (ef_fixture.py, and B9
in ft_electrical.stand), the boom's wall tie, and the fiber supports with their drop tie and reel (lo_parts). Each is
intersected with every other part whose bounding box it touches (ft_checks.common_volume). An overlap over
ft_checks.VOL_TOL is a designed contact when ft_checks.joint() names it (ef_fixture.JOINTS and the rest), else a
clash. ft_checks.py's full run checks every part against every part; this is the fixturing's share of it, quick
enough to rerun after each change.

Run:  /tmp/venv/bin/python desktop-lpbf/fast-track/cad/ft_fixture_check.py [state ...]   (default: all five)
Writes out/fixture-clashes.json; exits 1 if any state has a clash.
"""
from __future__ import annotations

import json
import pathlib
import sys
import time

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import ft_checks as C  # noqa: E402
import ft_model as M  # noqa: E402

STATES = ("S1", "S2", "FT-0", "FT-1", "FT-1V")
PIDS = {f"B{i}" for i in range(1, 11)}
NAMES = ("Boom wall tie", "Fiber supports", "drop tie", "reel")


def fixturing(parts):
    return [i for i, p in enumerate(parts) if p.pid in PIDS or any(t in p.name for t in NAMES)
            or any(f"({t})" in p.name for t in PIDS)]


def check(state):
    t0 = time.time()
    parts = M.build(state)
    new = fixturing(parts)
    bbs = [p.shape.BoundingBox() for p in parts]
    clashes, contacts = [], []
    for i in new:
        for j in range(len(parts)):
            if j == i or (j in new and j < i) or not C.bb_overlap(bbs[i], bbs[j]):
                continue
            a, b = parts[i], parts[j]
            v = C.common_volume(a.shape, b.shape)
            if not (v > C.VOL_TOL or v != v):
                continue
            why = C.joint(a.name, b.name)
            row = dict(a=a.name, b=b.name, volume_mm3=round(v, 1) if v == v else "OCC failed")
            (contacts if why else clashes).append({**row, **({"why": why} if why else {})})
    print(f"{state}: {len(parts)} parts, {len(new)} fixturing parts, {len(clashes)} clashes, {len(contacts)} "
          f"designed contacts ({time.time() - t0:.0f} s)", flush=True)
    for c in clashes:
        print("  CLASH", c["a"], "|", c["b"], "|", c["volume_mm3"], "mm3")
    return dict(parts=len(parts), fixturing=[parts[i].name for i in new], clashes=clashes, contacts=contacts)


def main():
    states = sys.argv[1:] or STATES
    out = HERE / "out" / "fixture-clashes.json"
    R = json.loads(out.read_text()) if out.exists() else {}
    for s in states:
        R[s] = dict(check(s), utc=time.strftime("%Y-%m-%d %H:%M", time.gmtime()))
    out.write_text(json.dumps(R, indent=1))
    print(f"wrote {out.name}")
    sys.exit(1 if any(R[s]["clashes"] for s in states) else 0)


if __name__ == "__main__":
    main()
