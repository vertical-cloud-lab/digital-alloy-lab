"""Sibling runs' options.csv rows as levels of the front's design space (see gatelink.py for safety and controls).

Commercial (claude/pareto-commercial-20261212, desktop-lpbf/pareto/commercial/options.csv): every machine row becomes
a `family` level. Their all-in uses the lean FT-1's basis (machine, freight, duty, install, software, S3 and S4, tax,
contingency, BYU hours, the electrical work) and leaves out the field evaluation; their weeks to first print count
approvals as 1-3 weeks in parallel. evaluate.py adds the safety run's field evaluation and room items to the price and
re-times the weeks with the safety gate's tracks, so bought and assembled machines are on one basis.
"""
from __future__ import annotations

import json
import re

import gatelink as GLK


def _f(x, default=0.0):
    try:
        return float(x)
    except (TypeError, ValueError):
        return default


def commercial_levels(Level):
    rows, src = GLK.sibling_csv("commercial")
    out = []
    for r in rows:
        try:
            fm = json.loads(r.get("function_metrics") or "{}")
        except json.JSONDecodeError:
            fm = {}
        m = re.search(r"(\d+)\s*W", fm.get("laser_power", "") or "")
        power = float(m.group(1)) if m else 200.0
        e8 = str(fm.get("e8_subsize", ""))
        bars = int(_f(fm.get("bars_per_build"), 0))
        if e8 == "flat" or bars >= 1:
            coupon, ctext = "e8_subsize", f"sub-size E8 bars flat ({bars} FT-1T3 blanks a build; commercial run's bars.py)"
        elif "tilt" in e8:
            coupon, ctext = "mini_bars", f"E8 bar only tilted ({e8}): smaller bars (commercial run's bars.py)"
        else:
            coupon, ctext = "cubes", "no E8 bar fits (commercial run's bars.py)"
        # weeks without the field evaluation (evaluate.py adds the gate's): the commercial run's "lean basis" since
        # its 07:50 push, "no_holidays" before
        w = fm.get("time_to_first_print_weeks_lean_basis") or fm.get("time_to_first_print_weeks_no_holidays") or {}
        weeks = (_f(w.get("low"), 10), _f(w.get("exp"), 20), _f(w.get("high"), 40))
        notes = (r.get("safety_notes") or "")
        c1 = str(fm.get("class1", ""))
        class1 = True if (c1.lower().startswith(("yes", "certified", "class 1 certified")) or
                          ("class1" not in fm and "Class 1 per the maker" in notes)) else None
        o2 = str(fm.get("o2_spec", "not published"))
        o2m = re.search(r"(\d+)\s*ppm", o2)
        rate = 13.65 * min(power / 258.0, 1.0)
        meta = dict(sibling=True, label=f"{r['description']} ({r['vendor']})", vendor=r["vendor"],
                    usd3=(_f(r["cost_low_usd"]), _f(r["cost_exp_usd"]), _f(r["cost_high_usd"])), weeks3=weeks,
                    coupon=coupon, coupon_text=ctext, class1=class1, gate_pass_sibling=r.get("safety_pass"),
                    o2_ppm=int(o2m.group(1)) if o2m else None, ul2011=str(fm.get("ul2011_listing", "none found")),
                    process=dict(power_W=power, build_rate=rate, load=0.86), build_volume=fm.get("build_volume", ""),
                    status=r.get("status", "estimate"), source=f"{src} {r['option_id']}", cond=(),
                    crowd_or_kit=r["option_id"].startswith("K-"))
        out.append(Level("family", r["option_id"], meta["label"], (), (), meta, meta["status"], meta["source"],
                         origin="commercial"))
    return out, src
