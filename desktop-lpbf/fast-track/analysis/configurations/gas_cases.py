"""Gas flow for the configuration comparison: write the OpenFOAM cases of the mesh study (PR 294, 2026-12-11).

The Ø40 bed's cross-flow in the Saginaw box (FT-1, also FT-0's box and nozzle) and in FT-1V's 12 in. cube, on today's
CAD (ft_model.py with PR 364 merged), k-omega SST simpleFoam at 27 L/min, with the settings of the round-3 case
'v2-sst' (analysis/cfd/make_case.py --kind cross --model sst --iters 600). Only the background cell size changes
between the meshes: make_case's --res factor, which scales every refinement level with it (coarse 1.6, medium 1.0 =
the round-3 mesh, fine 0.8). 't3' is FT-1T3's bed as the CAD draws it now (the fix is in it: three 100 mesh screens
across the slot channel and the deflector pin), at 86 L/min, as ft1t3.md's 'fix 2' cases.

The model's vendor modules need shapely, which the shared venv lacks: it is installed in /tmp/cfg-gas/pylib, so run
with PYTHONPATH=/tmp/cfg-gas/pylib.

Nothing here edits analysis/cfd: geom.py is called as a program and make_case.py is imported. Cases go to /tmp/cfg-gas
(scratch, never the repo).

    /tmp/venv/bin/python gas_cases.py geom                      # ft.stl and geom.json for the box, the cube and T3
    /tmp/venv/bin/python gas_cases.py case box coarse           # /tmp/cfg-gas/box-coarse
    /tmp/venv/bin/python gas_cases.py case cube medium --lpm 32.4 --tag q120
    /tmp/venv/bin/python gas_cases.py case t3 coarse --iters 800 --avg-iters 300
    bash gas_run_case.sh /tmp/cfg-gas/box-coarse mesh solve
"""
from __future__ import annotations

import argparse
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
CFD = HERE.parent / "cfd"
sys.path.insert(0, str(CFD))
import make_case as MC  # noqa: E402

SCR = pathlib.Path("/tmp/cfg-gas")
GEOM = {"box": ("FT-1", ["--bed", "d40"]), "cube": ("FT-1V", []), "t3": ("FT-1", ["--bed", "t3"])}
LEVELS = {"coarse": 1.6, "mid": 1.26, "medium": 1.0, "fine": 0.8}
for _k, _v in LEVELS.items():
    MC.RES.setdefault(_k, _v)


ALIASES = {"Ideal Vacuum 12 in. Cube frame": "Ideal Vacuum 12 in. cube frame"}   # today's CAD name -> geom.py's key


def geom(which: str):
    """geom.py's main() on today's CAD (ft_model.py, PR 364's). geom.py picks parts by the start of their names, and
    the cube's frame was renamed when it was redrawn from the vendor's STEP (#350), so the names are mapped back
    first; nothing else differs from running geom.py itself."""
    import types

    import geom as G

    state, extra = GEOM[which]
    out = SCR / "geom" / which
    build0 = G.M.build

    def build(*a, **k):
        parts = []
        for p in build0(*a, **k):
            name = p.name
            for new_, old_ in ALIASES.items():
                if name.startswith(new_):
                    name = old_ + name[len(new_):]
            parts.append(types.SimpleNamespace(name=name, shape=p.shape))
        return parts

    G.M.build = build
    argv, sys.argv = sys.argv, ["geom.py", "--state", state, *extra, "--out", str(out)]
    try:
        G.main()
    finally:
        sys.argv, G.M.build = argv, build0
    return out


def case(which: str, res: str, iters: int = 600, lpm: float | None = None, tag: str = "", avg_iters: int = 0):
    """lpm None: 27 L/min for the Ø40 bed, T3['lpm'] (86) for the T3 bed (make_case's defaults)."""
    out = SCR / f"{which}-{res}{('-' + tag) if tag else ''}"
    a = argparse.Namespace(geom=str(SCR / "geom" / which), out=str(out), kind="cross", t_hot=200.0, model="sst", res=res,
                           bed="t3" if which == "t3" else None, nozzle_lpm=lpm, purge_lpm=15.0, inlet="none",
                           outlet="outlet", iters=iters, avg_iters=avg_iters, t_end=2700.0, t_write=300.0, dt=0.5,
                           max_co=4.0, profile="cross", transient=False, avg_from=0.1)
    MC.build(a)
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="what", required=True)
    g_ = sub.add_parser("geom")
    g_.add_argument("which", nargs="*", default=list(GEOM))
    c = sub.add_parser("case")
    c.add_argument("which", choices=tuple(GEOM))
    c.add_argument("res", choices=tuple(LEVELS))
    c.add_argument("--iters", type=int, default=600)
    c.add_argument("--lpm", type=float, default=None)
    c.add_argument("--tag", default="")
    c.add_argument("--avg-iters", type=int, default=0, help="T3: average the last N iterations (fieldAverage)")
    a = ap.parse_args()
    if a.what == "geom":
        for w in a.which:
            print(geom(w))
    else:
        print(case(a.which, a.res, a.iters, a.lpm, a.tag, a.avg_iters))
