"""The reported cases of the gas-flow study (issue 389): each one's spec and its three meshes.

  python cases.py list
  python cases.py run REF_T3 KNIFE_T3 ...   # three-mesh studies, one after another (study.py), 2 cores each
  python cases.py spec REF_T3               # print the spec

Every case is run on three meshes (study.py: coarse from rest, the next level mapped from it, and so on), with the
spatter tracking on each, and its GCI written to out/studies/<name>.json. LEVELS gives the meshes: the main cases use
coarse / medium / fine (mesh factor 1.4 / 1.0 / 0.71); the bought-nozzle families whose finest mesh would pass 1.5
million cells use xcoarse / coarse / medium (1.96 / 1.4 / 1.0).
"""
from __future__ import annotations

import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import families as F  # noqa: E402

MAIN = ("coarse", "medium", "fine")
LOWER = ("xcoarse", "coarse", "medium")


def _even(plate, **kw):
    a = dict(h=4.0, z0=2.0, theta=0.0, gap=7.0, lpm=86.0, tu=0.05, col_z1=8.0, col_gap=7.0)
    a.update(kw)
    if plate != "T3" and "lpm" not in kw:
        a["lpm"] = 86.0 * F.slot_width(plate) / 120.0     # the same exit speed on a narrower exit
    return F.spec("SLOT", plate, **a)


IT3D = dict(iters=(600, 500, 400), avgs=(250, 200, 150))     # 3D: SIMPLEC; each finer mesh starts from the coarser
IT2D = dict(iters=(1500, 1500, 1500), avgs=(500, 500, 500))   # 2D and one-pitch cells: SIMPLE, under-relaxed


def _knife():
    # the 2D screen's best sheet (kn2d_T3_k3): the exit at the bed, 85 mm before the plate, 25 L/min of argon
    return F.spec("KNIFE", "T3", w=152.4, z0=0.5, theta=0.0, gap=85.0, lpm=25.0, tu=0.2, mode="2d")


CASES = {
    # name: (spec builder, levels, iterations, description)
    "U120_T3": (lambda: _even("T3"), MAIN, IT3D,
                "even 120 x 4 mm slot 2 mm over the bed, 7 mm before the plate, 86 L/min (FT-1T3's slot with an even exit: "
                "a perforated-face or sintered-face box, or a DMLS nozzle whose exit is even)"),
    "REF_T3": (lambda: F.spec("REF", "T3"), MAIN, IT3D,
               "FT-1T3's slot nozzle as built (MK-27 with three screens and the pin): the exit profile of the repo's "
               "fix-2 fine-mesh run, 120 x 4 mm, 86 L/min"),
    "U45_D40": (lambda: _even("D40", h=4.06, z0=2.03, lpm=27.0, col_z0=2.03, col_z1=8.38), MAIN, IT3D,
                "FT-1's Ø40 nozzle and collector as their flat redesign (MK-11a/b): an even 45 x 4.06 slot at z 2.03-6.10, "
                "7 mm before the Ø40 plate, 27 L/min; collector window 50 x 6.35 at z 2.03-8.38"),
    "KNIFE_T3": (_knife, MAIN, IT2D,
                 "6 in. air knife (EXAIR 110006SS: 0.002 in. gap, modelled by a 0.6 mm slot of the same momentum) at the bed "
                 "85 mm before the plate, 25 L/min; the collector draws 25 L/min, a roof vent takes the rest (2D centre "
                 "plane)"),
}

def get(name):
    return CASES[name]


def run(names, nps=(2, 2, 2)):
    import study
    for n in names:
        build, levels, it, _ = CASES[n]
        s = build()
        mems = ("3g", "5g", "8g")
        npl = (1, 1, 1) if s["mode"] != "3d" else nps
        print("==", n, levels, flush=True)
        study.run(n, s, nps=npl, iters=it["iters"], avgs=it["avgs"], levels=levels, mems=mems)


if __name__ == "__main__":
    what = sys.argv[1]
    if what == "list":
        for k, (b, lv, it, d) in CASES.items():
            print(f"{k}: {lv}: {d}")
    elif what == "spec":
        print(json.dumps(CASES[sys.argv[2]][0](), indent=1))
    elif what == "run":
        run(sys.argv[2:])
