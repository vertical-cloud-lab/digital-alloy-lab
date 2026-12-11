"""STEP export of the gas and vacuum parts, one assembly per state, named and colored as the model draws them (#351,
extension 5). The files are our own geometry (no vendor file inside), but they are large, so they're written outside
the repository:

    python desktop-lpbf/fast-track/cad/vendor/gas-vacuum/gv_export.py [--dir /tmp/gv-step] [FT-0 FT-1 FT-1V]
"""
from __future__ import annotations

import argparse
import pathlib
import sys
import time

import cadquery as cq

HERE = pathlib.Path(__file__).resolve().parent
CAD = HERE.parents[1]
sys.path[:0] = [str(HERE), str(CAD)]


def export(state, out_dir):
    import ft_model as M
    import gv_model as GV
    M.build(state)
    assy = cq.Assembly(name=f"{state.replace('-', '')}_gas_vacuum")
    seen = {}
    n = 0
    for lay in GV.LAST:
        for nm, shape, color, pid, _sub in lay.rows:
            k = seen.get(nm, 0)
            seen[nm] = k + 1
            label = f"{pid} {nm}" + (f" ({k + 1})" if k else "")
            rgb = tuple(int(color[i:i + 2], 16) / 255 for i in (1, 3, 5)) if str(color).startswith("#") else (0.7,) * 3
            assy.add(shape, name=label.replace("/", "-"), color=cq.Color(*rgb))
            n += 1
    path = out_dir / f"gas-vacuum-{state.lower()}.step"
    assy.export(str(path))
    return path, n


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", default="/tmp/gv-step")
    ap.add_argument("states", nargs="*", default=["FT-0", "FT-1", "FT-1V"])
    a = ap.parse_args()
    out = pathlib.Path(a.dir)
    out.mkdir(parents=True, exist_ok=True)
    for st in a.states:
        t0 = time.time()
        path, n = export(st, out)
        print(f"{st}: {n} parts -> {path} ({path.stat().st_size / 1e6:.1f} MB, {time.time() - t0:.0f} s)", flush=True)


if __name__ == "__main__":
    main()
