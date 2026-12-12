"""Shared paths, dates and helpers for the outsourced-parts Pareto study (issue 391, 2026-12-12)."""
from __future__ import annotations

import csv
import datetime as dt
import json
import pathlib

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parents[2]
FT = REPO / "desktop-lpbf" / "fast-track"
FAB = FT / "fab"
OUT = HERE / "out"
OUT.mkdir(exist_ok=True)

# The schedule's order day (fast-track README, lean/README.md): orders go out Monday Dec 14.
ORDER_DAY = dt.date(2026, 12, 14)
# Carrier and vendor holidays in the window (Xometry's own dates skip Dec 24-25 and Jan 1; see prod_ship_check()).
VENDOR_HOLIDAYS = {dt.date(2026, 12, 24), dt.date(2026, 12, 25), dt.date(2027, 1, 1)}
# BYU is closed Dec 24-25 and Dec 31-Jan 1 (flat/README.md); a part delivered then is in hand the next working day.
BYU_HOLIDAYS = {dt.date(2026, 12, 24), dt.date(2026, 12, 25), dt.date(2026, 12, 31), dt.date(2027, 1, 1)}

# Need dates, early end, from lean/README.md "Made parts": S1 and S2 by Dec 30, FT-0 by Jan 4, FT-1 by Jan 6.
# FT-1T3 (the 112 x 51 bed, the one that fits a sub-size E8 bar) and FT-1V (the cube) are given FT-1's date: if the
# optimizer picks either for the first print, its parts are needed with FT-1's.
NEED_BY = {"S1": dt.date(2026, 12, 30), "S2": dt.date(2026, 12, 30), "FT-0": dt.date(2027, 1, 4),
           "FT-1": dt.date(2027, 1, 6), "FT-1T3": dt.date(2027, 1, 6), "FT-1V": dt.date(2027, 1, 6)}
NEED_BASIS = "lean/README.md need dates (early end), for a Dec 14 order; FT-1T3 and FT-1V given FT-1's"

TAX_RATE = 0.0745     # Provo UT, lean/prices.csv (Utah State Tax Commission chart); not added to quote rows
LABOR_RATE = 65.0     # fab plan's shop rate, used only for the in-house comparison column


def d(s: str) -> dt.date | None:
    s = (s or "").strip()[:10]
    try:
        return dt.date.fromisoformat(s)
    except ValueError:
        return None


def busday_add(start: dt.date, n: int, holidays=VENDOR_HOLIDAYS) -> dt.date:
    """n business days after start (start itself not counted)"""
    day = start
    left = n
    while left > 0:
        day += dt.timedelta(days=1)
        if day.weekday() < 5 and day not in holidays:
            left -= 1
    return day


def in_hand(delivered: dt.date) -> dt.date:
    """the first BYU working day on or after a delivery"""
    day = delivered
    while day.weekday() >= 5 or day in BYU_HOLIDAYS:
        day += dt.timedelta(days=1)
    return day


def cal_days(order: dt.date, arrive: dt.date) -> int:
    return (in_hand(arrive) - order).days


def read_csv(p) -> list[dict]:
    with open(p, newline="") as f:
        return list(csv.DictReader(f))


def write_csv(p, rows: list[dict], fields: list[str] | None = None):
    fields = fields or list(rows[0].keys())
    with open(p, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
        w.writeheader()
        for r in rows:
            w.writerow(r)


def jdump(obj) -> str:
    return json.dumps(obj, separators=(", ", ": "), ensure_ascii=False)


def num(x, default=None):
    try:
        if x is None or str(x).strip() == "":
            return default
        return float(str(x).replace("$", "").replace(",", ""))
    except ValueError:
        return default
