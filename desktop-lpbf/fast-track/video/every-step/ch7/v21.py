#!/usr/bin/env python3
"""Chapter 7, v2.1 (issue 476): facts the Dec 18 purchases and the Dec 19 review changed; no narration changes.

build_storyboard.py still builds v2's beats; its main() calls apply() before writing storyboard.json. Sources, on
PR 294's branch at es.BASE21 (ef2f433): budget-35k/bought.csv and README.md row 15 (no RTC4 or PC bought; both only
if the board misses its Jan 12 gate), and shop/rubber-duck-dec18.md sections 1 and 5 (first tracks Thu Jan 28 in the
middle case; the CW-6000DN ruled out, the pick not bought).
"""
from __future__ import annotations


def F(k, v, tag=None):
    d = {"k": k, "v": v}
    if tag:
        d["tag"] = tag
    return d


def apply(beats: list[dict]) -> list[dict]:
    seen = set()
    for b in beats:
        if b["id"] == "7.0002":
            assert b["heading"] == "Three build modules, one screw drive"
            rows = b["visual"]["rows"]
            assert rows[-1][0] == "first build", rows[-1]
            rows[-1] = ["first build", "about Jan 28 (tracks; middle case)", "after first coupons, Feb 8",
                        "after first coupons, Feb 8"]
            b["visual"]["tags"][-1] = "model"
        elif b["id"] == "7.0008":
            assert b["heading"] == "Start of the day: four checks"
            b["facts"] = [F("Cooling", "a chiller: Boss CW-6000 or CW-5200, not bought", "gap") if f["k"] == "Cooling"
                          else f for f in b["facts"]]
        elif b["id"] == "7.0009":
            assert b["heading"] == "Power up: the Pi and the scan controller"
            b["facts"] = [F("Fallback", "an RTC4 and a PC, bought only if needed", "source") if f["k"] == "Insurance"
                          else f for f in b["facts"]]
        elif b["id"] == "7.0045":
            assert b["heading"] == "The scan"
            b["facts"] = [F("Scan path", "Pico 2 board (an RTC4 only as a fallback)", "source")
                          if f["k"] == "Scan path" else f for f in b["facts"]]
        else:
            continue
        b["v21"] = "changed"
        seen.add(b["id"])
    assert seen == {"7.0002", "7.0008", "7.0009", "7.0045"}, seen
    return beats
