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
LEVELS = {"coarse": 1.6, "mid": 1.26, "medium": 1.0, "fine": 0.8, "xfine": 0.63}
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

    def build_t3(*a, **k):
        """Today's CAD (PR 364) runs the exhaust as two separate lines: a 3/8 in. stub bonded in each end port, an
        SS-810-6-6 reducing union, and a 1/2 in. line to a bulkhead in the wall; the tee and main are outside the box.
        geom.py (written for the older 'Exhaust branches / tee / main') wants solid obstacles that start at the port
        ends, whose end discs are the outlets. So: the stubs (hollow, inside the port bores) are left out; each union
        becomes a solid Ø22 cylinder on the port's axis from the port end (|x| 73.5) to the union's far end (|x| 123),
        both fused as 'Exhaust branches'; the right and left 1/2 in. lines stand in for 'Exhaust tee' and 'Exhaust
        main'; the parts outside the box are renamed so that nothing picks them."""
        import cadquery as cq

        parts = build(*a, **k)
        if k.get("bed") != "t3":
            return parts
        g = G.M.t3_gas()
        cyl = None
        for pt in g["col"]["ports"]:
            x0, x1 = pt["x"]
            s = 1.0 if x1 > 0 else -1.0
            c = cq.Solid.makeCylinder(11.0, 123.0 - abs(x1), cq.Vector(x1, pt["y"], pt["z"]), cq.Vector(s, 0, 0))
            cyl = c if cyl is None else cyl.fuse(c)
        out, lines = [], {}
        for p in parts:
            n = p.name
            if n.startswith("Argon feed tube to the nozzle"):
                # the same for the feed: today's tube is hollow and bonded into a socket in the feed boss (its end at
                # y -54), so the Ø6.6 bore no longer ends on a face at y -60, geom.py's inlet disc. A solid Ø9.5 plug
                # along the tube's first leg (y -54 to FEED['y'], 8 mm up) with the Ø6.6 bore carried on through it to
                # y -60 is fused to the tube, so the bore again ends on a Ø6.6 disc at y -60: the inlet.
                yb = G.M.GV.FEED["y"]
                c = cq.Solid.makeCylinder(0.375 * 25.4 / 2, -54.0 - yb, cq.Vector(0.0, -54.0, 8.0), cq.Vector(0, -1, 0))
                c = c.cut(cq.Solid.makeCylinder(3.3, 6.01, cq.Vector(0.0, -54.0 + 0.01, 8.0), cq.Vector(0, -1, 0)))
                out.append(types.SimpleNamespace(name=n, shape=p.shape.fuse(c)))
                continue
            if n.startswith("Exhaust line, right: 1/2"):
                lines["Exhaust tee (today's CAD: the right 1/2 in. line)"] = p.shape
            elif n.startswith("Exhaust line, left: 1/2"):
                lines["Exhaust main (today's CAD: the left 1/2 in. line)"] = p.shape
            elif n.startswith("Exhaust collector's") or n.startswith("Exhaust line, ") or n.startswith("Exhaust tee"):
                continue
            else:
                out.append(p)
        out.append(types.SimpleNamespace(name="Exhaust branches (today's CAD: the two reducing unions as solid Ø22 cylinders)", shape=cyl))
        out += [types.SimpleNamespace(name=nm, shape=sh) for nm, sh in lines.items()]
        return out

    G.M.build = build_t3 if which == "t3" else build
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
