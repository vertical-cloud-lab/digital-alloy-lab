"""Read-only access to the fast-track models on `claude/desktop-lpbf-fast-track`, and the lean FT-1 they cost.

The optimizer reuses, rather than copies, the repo's own models:
  fast-track/fast_track.py           durations of the orders and approvals (COMMON), the forward pass (forward)
  fast-track/cad/ft_progression.py   the build network S1 -> S2 -> FT-0 -> FT-1 (-> FT-1T3, FT-1V) (PATH, ORDERS)
  fast-track/orders/mock_orders.py   vendor lead times, card or purchase order, the task each line's arrival holds
  fast-track/lean/lean_cost.py       the lean FT-1's bought lines, made-parts variants, all-in lines and network()

Importing lean_cost runs no outputs (its main() is guarded). Nothing here writes into fast-track/.
"""
from __future__ import annotations

import copy
import csv
import functools
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[2]                       # the repo
FT = ROOT / "desktop-lpbf" / "fast-track"
PARETO = HERE.parent
sys.path.insert(0, str(FT / "lean"))
import lean_cost as LC  # noqa: E402  (puts fast-track/, cad/, fab/, orders/, flat/ on sys.path)

F, FP, MO, PL = LC.F, LC.FP, LC.MO, LC.PL


def rel(p) -> str:
    """A repo-relative path for a source column."""
    return str(pathlib.Path(p).resolve().relative_to(ROOT))


def read_csv(p):
    with open(p, newline="") as fh:
        return list(csv.DictReader(fh))


PARTS = {r["id"]: r for r in read_csv(FT / "parts.csv")}
CONFIG = {r["config_id"]: r for r in read_csv(FT / "analysis" / "out" / "configurations" / "configurations.csv")}
XOM = {r["piece"]: r for r in read_csv(FT / "fab" / "out" / "xometry-quotes.csv")}


# ---- the synthesis (PR 294, 2026-12-12): parts.csv lines added after the optimizer's 12:00 UTC run ------------------
# lean_cost.py predates them and refuses to run while parts.csv has FT-0/FT-1 lines it doesn't place. The synthesis
# places them here, in every assembled design, so the order network times them like any other line:
#   #412 safety kit (S10-S28 less S12, as trimmed on 2026-12-13; S2 three pairs), #408 the cabinet's braced table
#   (C6b), and #409's bench and fixturing (B1-B10; PR 421, merged 2026-12-12 20:48 UTC, so read from parts.csv).
# Each kit line holds the first task that needs it (the order network's own task names).
import os  # noqa: E402
OSH_PICKUP = os.environ.get("FRONT_OSH_PICKUP", "1") == "1"   # OSH Cut is in Spanish Fork: picked up on the ship day
FIX_REF = "79ef30dc"        # #409's branch before PR 421's merge, for a checkout without B1-B10 in parts.csv
T_BENCH, T_ARM, T_DUMP = "S1 optics bench assembled", "S2 interlocks wired and proven", "S2 FULL POWER INTO THE DUMP"
T_PURGE, T_POWDER, T_BOX = "FT-0 purge and heat (O2 log)", "FT-0 FIRST TRACKS", "FT-0 assembled in the box"
ORDER_DATE = {"S20": "2026-12-17"}     # a line ordered on its own on a later day (ships not before it)
# 2026-12-13 (PR 294, the sealed Class 1 kit): the machine is Class 1 in operation and nothing fires above the guide laser
# with the box or the beam tube open (fast-track/day0/safety-equipment.md §2), so #412's barrier ring (S9) is out and
# the lit door sign (S7, S8) and the eyewear dispenser (S12) are the LSO's options: all four are at zero quantity in
# parts.csv, so they are not in KIT (a zero line would still make an order and hold a task). S2 is three pairs.
# Sensitivities put an option back (sensitivities.py): FRONT_BARRIER = "curtain" (S9a, a rated curtain at the strip
# doors, on a card) or "newport" (S9b, Newport PLSP-02: a PO and 5 weeks), on the task FRONT_BARRIER_TASK names
# (default: first full power; "later" = bought for service, holding no task); FRONT_DOOR_SIGN=1 the lit sign.
BARRIER = os.environ.get("FRONT_BARRIER", "none")
BARRIER_TASK = os.environ.get("FRONT_BARRIER_TASK", T_DUMP)
DOOR_SIGN = os.environ.get("FRONT_DOOR_SIGN", "0") == "1"
FALLBACK = {   # FRONT_BARRIER: (parts.csv id, vendor key, why)
    "curtain": ("S9a", "Laser curtain seller", "the LSO's fallback: a rated curtain across the strip doors"),
    "newport": ("S9b", "MKS Newport", "the LSO's fallback: Newport PLSP-02, two folding panels"),
}
KIT = {   # id: (task its arrival holds, vendor key, why)
    "S10": (T_ARM, "Thorlabs", "the NOTICE sign at the strip doors: the area-entry sign (LAS-16) and the posting for "
            "service with the box open (LAS-14)"),
    "S11": (T_ARM, "Uline", "posted procedures and the authorized-user list"),
    "S13": (T_POWDER, "Uline", "respirators before the first powder"),
    "S14": (T_POWDER, "Uline", "P100 filters"),
    "S15": (T_POWDER, "Global Industrial", "flame-resistant coats"),
    "S16": (T_POWDER, "Uline", "nitrile gloves"),
    "S17": (T_POWDER, "Global Industrial", "grounding and bonding before the first powder"),
    "S18": (T_POWDER, "PartsSource", "non-sparking powder tools"),
    "S19": (T_POWDER, "Safety Emporium", "powder spill kit (Class D agent, dry sand)"),
    "S20": (T_POWDER, "McMaster (dust vacuum)", "vacuum for combustible metal dust: bought on its own, and only if "
            "the room's air-powered vacuum's nameplate doesn't list Class II Div 1 Group E; its own order on Thu "
            "Dec 17 (working day 3), between McMaster's stage orders on days 0 and 5, since with either of those its "
            "$3,190 high end would make a PO"),
    "S21": (T_POWDER, "Uline", "sealed powder storage"),
    "S22": (T_PURGE, "Uline", "argon cylinder restraint before the first cylinder is connected"),
    "S23": (T_PURGE, "JMAC Supply", "O2 monitor bump-test kit before the first argon"),
    "S24": (T_PURGE, "Uline", "heat gloves and labels: the plate first heats in FT-0's purge and heat"),
    "S25": (T_ARM, "Safety sign seller", "Class 4 labels on the machine"),
    "S26": (T_BENCH, "Uline", "lockout/tagout before the laser's plug goes in"),
    "S27": (T_BENCH, "Uline", "first aid"),
    "S28": (T_POWDER, "Uline", "eyewash outside the powder enclosure"),
    "C6b": (T_BENCH, "80/20 Inc.", "#408: the braced table under the cabinet"),
}
KIT_QTY = {}   # a sensitivity's option lines: parts.csv has them at zero, so the quantity is set here
if BARRIER != "none":
    _fid, _fv, _fwhy = FALLBACK[BARRIER]
    KIT[_fid] = (BARRIER_TASK, _fv, _fwhy)
    KIT_QTY[_fid] = 1.0
if DOOR_SIGN:
    KIT["S7"] = (T_ARM, "Thorlabs", "the LSO's option: the lit door sign (ftctl Config.door_sign = True)")
    KIT["S8"] = (T_ARM, "Digi-Key", "the lit door sign's K5 relay, fuse and lead to the Pi")
    KIT_QTY.update({"S7": 1.0, "S8": 1.0})
FIXTURING = {   # #409's lines, read from its branch: id -> (task, vendor key)
    "B1": (T_BENCH, "Global Industrial"), "B2": (T_BOX, "OSH Cut (fixturing plates)"), "B3": (T_BOX, "McMaster"),
    "B4": (T_BENCH, "McMaster"), "B5": (T_BENCH, "OSH Cut (fixturing plates)"), "B6": (T_PURGE, "McMaster"),
    "B7": (T_BENCH, "McMaster"), "B8": (T_BENCH, "Woodcraft"), "B9": (T_BOX, "OSH Cut (fixturing plates)"),
    "B10": (T_BOX, "80/20 Inc."),
}
_OSH = ((3, 4), (0, 0), "OSH Cut Standard ships Thu Dec 17 for a Monday order (lean/oshcut/lean_carts.csv), 3-4 "
        "business days; picked up in Spanish Fork on the ship day (no transit)") if OSH_PICKUP else \
       ((3, 4), (1, 2), "OSH Cut Standard ships in 3-4 business days, 1-2 days in transit")
NEW_VENDORS = {   # (region, lead working days, transit working days, basis)
    "Laser curtain seller": ("US", (0, 3), (2, 5), "a fallback (parts.csv S9a): Laser Safety Industries' curtain read "
                             "'In Stock', 'Typically ships in 1.9 business days' (pareto/safety/reads/laser.csv); "
                             "Thorlabs' LPCP57B similar: estimate"),
    "MKS Newport": ("US", (25, 30), (2, 5), "a fallback (parts.csv S9b): PLSP-02 read '5 Weeks' (2026-12-12, "
                    "pareto/safety/reads/laser.csv): 25-30 working days to ship"),
    "Uline": ("US", (0, 1), (1, 3), "'ships today' (parts.csv S12-S16, S21-S28, read 2026-12-12); ground: estimate"),
    "Global Industrial": ("US", (1, 5), (2, 5), "'Ships within 1 Business Day' (S15) and 'Ships in 5 Business Days' "
                          "(S17's wires); ground: estimate"),
    "PartsSource": ("US", (1, 5), (2, 5), "no stock text read: estimate"),
    "Safety Emporium": ("US", (1, 5), (2, 5), "Met-L-X '1-3 business days'; the dustpan 'Usually Ships in 5 Business "
                        "Days' (parts.csv S19)"),
    "JMAC Supply": ("US", (1, 5), (2, 5), "no stock text (parts.csv S23): estimate"),
    "Safety sign seller": ("US", (1, 3), (2, 5), "not chosen (parts.csv S25): estimate"),
    "Woodcraft": ("Utah", (0, 1), (0, 2), "a stocked pack (parts.csv B8 on #409's branch): estimate"),
    "OSH Cut (fixturing plates)": ("Spanish Fork UT", *_OSH),
    "McMaster (dust vacuum)": MO.V["McMaster"],
}
NEW_SHIP = {"Laser curtain seller": (20.0, 60.0), "MKS Newport": (50.0, 200.0), "Uline": (20.0, 80.0), "Global Industrial": (0.0, 50.0),
            "PartsSource": (10.0, 30.0), "Safety Emporium": (20.0, 60.0), "JMAC Supply": (10.0, 30.0),
            "Safety sign seller": (5.0, 15.0), "Woodcraft": (0.0, 10.0),
            "OSH Cut (fixturing plates)": (0.0, 0.0) if OSH_PICKUP else (20.0, 60.0), "McMaster (dust vacuum)": (0.0, 40.0)}


def _fixturing_rows():
    """#409's B lines: from parts.csv (PR 421 merged them); else from its branch's parts.csv (pinned), or {} if the
    ref can't be read."""
    import io
    import subprocess
    here = {i: PARTS[i] for i in FIXTURING if i in PARTS}
    if here:
        return here
    try:
        txt = subprocess.run(["git", "show", f"{FIX_REF}:desktop-lpbf/fast-track/parts.csv"], cwd=ROOT,
                             capture_output=True, text=True, check=True).stdout
    except (subprocess.CalledProcessError, FileNotFoundError):
        return {}
    return {r["id"]: r for r in csv.DictReader(io.StringIO(txt)) if r["id"] in FIXTURING}


FIX_ROWS = _fixturing_rows()


def _place_new_lines():
    MO.V.update(NEW_VENDORS)
    LC.SHIP_EST.update(NEW_SHIP)
    for i, (task, vk, why) in KIT.items():
        q = KIT_QTY.get(i, float(PARTS[i]["FT1"] or 0))
        LC.KEEP[i] = (q, why)
        LC.VENDOR[i] = vk
        LC.GATE[i] = task if task != "later" else T_DUMP
        MO.GATE[i] = task if task != "later" else T_DUMP
        if task == "later":      # sensitivity: bought for service, after first full power; holds no task
            MO.LATER[i] = (T_DUMP, 0, "a fallback barrier only for service (sensitivity)")
    LC.KEEP["S2"] = (float(PARTS["S2"]["FT1"]), "laser safety glasses: three pairs (the sealed Class 1 kit, 2026-12-13)")
    # S20 is its own McMaster order on a day McMaster has no other order (its stage orders go on days 0, 5 and 10), so
    # no order is split across cards (reviewer findings, 2026-12-12); it holds only the first powder, weeks later
    for i, d in ORDER_DATE.items():
        MO.SHIPS_NOT_BEFORE.setdefault(i, __import__("numpy").datetime64(d))
    LC.DROP["H2c"] = "#408's shelf for FT-0's LRS-350-24: the lean build runs H2b's 600 W supply from FT-0 on"
    for i, r in FIX_ROWS.items():
        task, vk = FIXTURING[i]
        LC.PARTS[i] = r
        LC.KEEP[i] = (float(r["FT1"] or 1), "#409 bench and fixturing (PR 421)")
        LC.VENDOR[i] = vk
        LC.GATE[i] = task
        MO.GATE[i] = task
    if OSH_PICKUP:            # the made parts' OSH Cut cart: ready on the ship day, no transit
        ship = LC.FRESH_OSH[1][1] if LC.FRESH_OSH else None
        LC.FLAT_ARRIVE = (LC.wd(__import__("datetime").date.fromisoformat(ship)), LC.wd(
            __import__("datetime").date.fromisoformat(ship)) + 1) if ship else (4, 5)
    if RECUT:                 # one re-cut of the flat parts after fit-up (a sensitivity, estimate)
        LC.FLAT_ARRIVE = (LC.FLAT_ARRIVE[0] + RECUT_ADD[0], LC.FLAT_ARRIVE[1] + RECUT_ADD[1])


# One re-cut of the flat parts after fit-up (the synthesis request: "faster re-cuts after fit-up"). A day to find the
# misfit and fix the drawing, then OSH Cut's Priority Rush (ships the next working day, lean/oshcut/lean_carts.csv;
# Expedited two) picked up in Spanish Fork: +2 / +3 working days. Shipped instead: the same plus 1-2 days in transit.
# Estimate; a sensitivity only (FRONT_OSH_RECUT=1).
RECUT = os.environ.get("FRONT_OSH_RECUT", "0") == "1"
RECUT_ADD = (2, 3) if OSH_PICKUP else (3, 5)

_place_new_lines()


def bought_lines():
    """lean_cost.bought_lines() with the kit's and fixturing's lines on the task each holds."""
    out = LC.bought_lines()
    for ln in out:
        if ln["id"] in KIT_QTY:      # an option line (zero in parts.csv): ordered with FT-0's kit, not after O2's log
            ln["stage"] = "FT-0"
        if ln["id"] in KIT_QTY and KIT[ln["id"]][0] == "later":    # sensitivity: a fallback barrier only for service
            ln["later"] = True
            ln["gate"] = T_DUMP
            ln["group"] = "safety kit (#412)"
            continue
        if ln["id"] in KIT:
            ln["gate"] = KIT[ln["id"]][0]
            ln["group"] = "safety kit (#412)" if ln["id"].startswith("S") else "cabinet (#408)"
        elif ln["id"] in FIXTURING:
            ln["gate"] = FIXTURING[ln["id"]][0]
            ln["group"] = "bench and fixturing (#409)"
    return out


@functools.lru_cache(maxsize=1)
def _baseline():
    bought = bought_lines()
    need, f0 = LC.need_days(bought)
    M = LC.made_parts(need)
    ch, _log = LC.optimize(M, bought, f0)
    v1 = LC.variant1(M, ch)
    v2, _ = LC.variant2_mix(M, bought, ch)
    # the lean README's own numbers, recomputed here to check the reuse (variant 1, recommended)
    r1 = LC.run_variant(copy.deepcopy(bought), M, copy.deepcopy(v1), 1)
    r2 = LC.run_variant(copy.deepcopy(bought), M, copy.deepcopy(v2), 2)
    return dict(bought=bought, need=need, f0=f0, M=M, ch=ch, v1=v1, v2=v2, r1=r1, r2=r2)


def baseline():
    """A deep copy, so callers may change it."""
    return copy.deepcopy(_baseline())


def wd_of_date(date) -> int:
    """BYU working days from Mon 2026-12-14 to date (holidays Dec 24, 25, 31, Jan 1, Jan 18 not counted)."""
    return LC.wd(date)


def wd_from_calendar(days: float) -> float:
    """Calendar days after the Monday order -> the working-day index of that date."""
    import datetime as dt
    return float(LC.wd(LC.ORDER_DAY + dt.timedelta(days=int(round(days)))))


def date_of_wd(n: float):
    return LC.wd_date(n)


if __name__ == "__main__":
    b = _baseline()
    print("lean variant 1 all-in (low, expected, high):", [round(x) for x in b["r1"]["total"]], "first coupons", b["r1"]["fc"])
    print("lean variant 2 all-in (low, expected, high):", [round(x) for x in b["r2"]["total"]], "first coupons", b["r2"]["fc"])
