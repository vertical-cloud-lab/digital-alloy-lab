"""The reported cases of the gas-flow study (issue 389): each one's spec and its three meshes.

  python cases.py list
  python cases.py run REF_T3 KNIFE_T3 ...   # three-mesh studies, one after another (study.py), 2 cores each
  python cases.py spec REF_T3               # print the spec

Every case is run on three meshes (study.py: coarse from rest, the next level mapped from it, and so on), with the
spatter tracking on each, and its GCI written to out/studies/<name>.json. The cases use coarse / medium / fine
(mesh factor 1.4 / 1.0 / 0.71). The flat fans and the cases added later in the run (the chamber checks, the single
bar, the widened even slot and the two Ø40 variants), read against their base case mesh by mesh, use xcoarse / coarse /
medium (1.96 / 1.4 / 1.0) to fit the run's six hours. Four of those also ran the fine mesh afterwards (EXTRA), so their
GCI uses coarse / medium / fine; and the Ø25 studies are the Ø40 cases' flows read over the Ø24.8 plate (REPOST).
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
ITFLAT = dict(iters=(900, 700, 600), avgs=(300, 250, 200), nps=(1, 2, 2))   # the flat fans' wider cell: bigger meshes


def _knife():
    # the 2D screen's best sheet (kn2d_T3_k3): the exit at the bed, 85 mm before the plate, 25 L/min of argon
    return F.spec("KNIFE", "T3", w=152.4, z0=0.5, theta=0.0, gap=85.0, lpm=25.0, tu=0.2, mode="2d")


def _holes():
    # the cell screen's hole row with the most fume caught (jc_T3_h2): Ø1.5 holes at 3 mm pitch, 1.5 mm over the bed,
    # 15 mm before the plate, 33 L/min over 120 mm (the even slot's momentum per width)
    return F.spec("JETS", "T3", mode="cell", d_hole=1.5, pitch=3.0, z0=1.5, theta=0.0, gap=15.0, lpm=33.0, tu=0.05)


def _flat():
    # Loc-Line-like flat fans (fc_T3_f1): 6 x 1.5 mm orifices fanned 40 deg at 15 mm pitch, 2 mm over the bed, 15 mm
    # before the plate, 40 L/min over 120 mm
    return F.spec("FLAT", "T3", mode="cell", pitch=15.0, jet_w=6.0, jet_h=1.5, fan_deg=40.0, z0=2.0, theta=0.0, gap=15.0,
                  lpm=40.0, tu=0.1)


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
                 "6 in. air knife (EXAIR 110006SS: 0.002 in. gap, modeled by a 0.6 mm slot of the same momentum) at the bed "
                 "85 mm before the plate, 25 L/min; the collector draws 25 L/min, a roof vent takes the rest (2D center "
                 "plane)"),
    "HOLES_T3": (_holes, MAIN, IT2D,
                 "row of Ø1.5 mm holes at 3 mm pitch (drilled tube or laser-cut face), 1.5 mm over the bed, 15 mm before "
                 "the plate, 33 L/min over 120 mm (one pitch between symmetry planes: an endless row)"),
    "FLAT_T3": (_flat, LOWER, ITFLAT,
                "row of flat-fan nozzles (6 x 1.5 mm orifice, 40 deg fan) at 15 mm pitch, 2 mm over the bed, 15 mm before "
                "the plate, 40 L/min over 120 mm (one pitch between symmetry planes: an endless row)"),
    "OPT_T3": (lambda: F.spec("SLOT", "T3", w=128.0, h=5.0, z0=0.0, theta=0.0, gap=15.0, lpm=100.0, tu=0.05,
                              col_z1=10.6, col_gap=11.0, col_z0=0.6), MAIN, IT3D,
               "the sweep's best (sw_T3_t001: a 5.3 mm slot flush with the bed, no angle, 15 mm before the plate, 100 L/min "
               "per 120 mm), made 128 mm wide so the slot's ends clear the plate: a 128 x 5.0 slot at z 0-5, 100 L/min "
               "(2.6 m/s at the exit, as t001), 5 % turbulence; collector 133 x 10 at z 0.6-10.6, 11 mm behind the plate"),
    # chamber checks (the chamber run's options, origin/claude/pareto-chamber-20261212 @ fdffba3d, chamber/options.csv);
    # the powder plane is taken 62.7 mm over the box floor as in FT-1's Saginaw box, 70 mm in the cube (estimates)
    "OPT_T3_CH05": (lambda: dict(CASES["OPT_T3"][0](), chamber=dict(xh=250.0, y0=-200.0, y1=200.0, zt=137.0)), LOWER, IT3D,
                    "OPT_T3 in the chamber run's roomier stock box, CH-05 (Hubbell-Wiegmann 20 x 16 x 8 in., about 500 x "
                    "400 x 200 inside): the flow along its 400 mm, 137 mm over the powder"),
    "U45_D40_CH07": (lambda: dict(CASES["U45_D40"][0](), chamber=dict(xh=144.8, y0=-144.8, y1=144.8, zt=220.0)), LOWER, IT3D,
                     "U45_D40 in the smallest box, CH-07 (FT-1V's 12 in. cube, 289.6 inside), 220 mm over the powder"),
    "OPT_BAR1": (lambda: F.spec("SLOT", "BAR1", w=128.0, h=5.0, z0=0.0, theta=0.0, gap=15.0, lpm=100.0, tu=0.05,
                                col_z1=10.6, col_gap=11.0, col_z0=0.6), LOWER, IT3D,
                 "OPT_T3's nozzle and collector over a single-bar plate (112 x 21, one 104 x 13 blank): the collector moves "
                 "30 mm closer"),
    "U128_T3": (lambda: F.spec("SLOT", "T3", w=128.0, h=4.0, z0=2.0, theta=0.0, gap=7.0, lpm=86.0 * 128 / 120, tu=0.05,
                               col_z1=8.0, col_gap=7.0), LOWER, IT3D,
                "the even slot made 128 mm wide (4 mm more each side) at the same exit speed, 91.7 L/min: moves the slot's "
                "end vortex off the plate's side margin"),
    # the Ø40: FT-1's flat MK-11 parts with an even exit at 27 L/min run at 2.46 m/s, so no part of the sheet reaches
    # 2.5 m/s in this model (the repo's full-CAD run of the nozzle, whose exit is faster in the middle, gives 2.63 m/s);
    # two ways to a faster sheet
    "U45_D40_32": (lambda: _even("D40", h=4.06, z0=2.03, lpm=32.4, col_z0=2.03, col_z1=8.38), LOWER, IT3D,
                   "U45_D40 at the repo's higher flow, 32.4 L/min (the cube's higher-flow case; 2.96 m/s at the exit): the "
                   "same MK-11a/b flat parts"),
    "OPT_D40": (lambda: F.spec("SLOT", "D40", w=55.0, h=5.0, z0=0.0, theta=0.0, gap=15.0, lpm=43.0, tu=0.05,
                               col_z1=10.6, col_gap=11.0, col_z0=0.6), LOWER, IT3D,
                "the sweep's recipe on the Ø40: a 55 x 5 slot with the deck as its floor, 15 mm before the plate, 43 L/min "
                "(2.6 m/s at the exit, as OPT_T3); collector 60 x 10 at z 0.6-10.6, 11 mm behind the plate"),
    # the recipes run 10 % above their design flow, the margin the 2D tolerance check (tolerance.py) asks for
    "OPT_T3_110": (lambda: dict(CASES["OPT_T3"][0](), noz=dict(CASES["OPT_T3"][0]()["noz"], lpm=110.0)), LOWER, IT3D,
                   "OPT_T3 at 110 L/min (10 % over its design flow)"),
    "OPT_D40_47": (lambda: dict(CASES["OPT_D40"][0](), noz=dict(CASES["OPT_D40"][0]()["noz"], lpm=47.3)), LOWER, IT3D,
                   "OPT_D40 at 47.3 L/min (10 % over its design flow)"),
}

def get(name):
    return CASES[name]


# a fourth mesh after the three, started from the finest (study.extend; level, cores): U45_D40_32's peak at the rim
# kept rising on the three lower meshes, U128_T3's xcoarse mesh did not converge (p residual 0.028), and OPT_D40 is the
# recipe for the optimizer's Ø40 machine
EXTRA = {"U45_D40_32": ("fine", 2), "U128_T3": ("fine", 2), "OPT_D40": ("fine", 2), "OPT_D40_47": ("fine", 4)}
# the Ø25 sleeve in the Ø40 well: the Ø40 case's flow read over the Ø24.8 plate (study.repost_plate)
REPOST = {"U45_D40": "U45_D25", "U45_D40_32": "U45_D25_32", "OPT_D40": "OPT_D25"}


def run(names, nps=(2, 2, 2)):
    import study
    for n in names:
        build, levels, it, _ = CASES[n]
        s = build()
        mems = ("3g", "5g", "8g")
        npl = it.get("nps") or ((1, 1, 1) if s["mode"] != "3d" else nps)
        print("==", n, levels, flush=True)
        study.run(n, s, nps=npl, iters=it["iters"], avgs=it["avgs"], levels=levels, mems=mems)
        if n in EXTRA:
            lev, np_ = EXTRA[n]
            study.extend(n, s, lev, np_=np_)
        if n in REPOST:
            study.repost_plate(n, REPOST[n], "D25")
            study.summarize(REPOST[n])


if __name__ == "__main__":
    what = sys.argv[1]
    if what == "list":
        for k, (b, lv, it, d) in CASES.items():
            print(f"{k}: {lv}: {d}")
    elif what == "spec":
        print(json.dumps(CASES[sys.argv[2]][0](), indent=1))
    elif what == "run":
        run(sys.argv[2:])
