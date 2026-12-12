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


@functools.lru_cache(maxsize=1)
def _baseline():
    bought = LC.bought_lines()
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
