#!/usr/bin/env python3
"""Summarize an edge CSV from run.mjs: per pin, edge count, high/low widths and periods (ns).

usage: python3 -I edges_summary.py out.csv [--from NS] [--to NS]
"""
import argparse
import os
import statistics
import sys
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from emu_client import read_edges  # noqa: E402


def describe(vals):
    if not vals:
        return "n=0"
    c = Counter(vals)
    common = ", ".join(f"{v}x{n}" for v, n in sorted(c.items(), key=lambda kv: -kv[1])[:4])
    return (f"n={len(vals)} mean={statistics.fmean(vals):.3f} min={min(vals)} max={max(vals)}"
            f" [{common}]")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("csv")
    ap.add_argument("--from", dest="t0", type=float, default=None)
    ap.add_argument("--to", dest="t1", type=float, default=None)
    a = ap.parse_args()
    for pin, rows in sorted(read_edges(a.csv).items()):
        ev = [(t, l) for t, l in rows[1:]
              if (a.t0 is None or t >= a.t0) and (a.t1 is None or t <= a.t1)]
        rises = [t for t, l in ev if l == 1]
        highs, lows = [], []
        for (t0, l0), (t1, _) in zip(ev, ev[1:]):
            (highs if l0 == 1 else lows).append(t1 - t0)
        periods = [b - a_ for a_, b in zip(rises, rises[1:])]
        print(f"GPIO{pin}: {len(ev)} edges, first {ev[0][0] if ev else '-'} ns, last {ev[-1][0] if ev else '-'} ns")
        print(f"  high ns : {describe(highs)}")
        print(f"  low ns  : {describe(lows)}")
        print(f"  period ns: {describe(periods)}")
        if periods:
            print(f"  mean freq: {1e9 / statistics.fmean(periods):.3f} Hz")


if __name__ == "__main__":
    main()
