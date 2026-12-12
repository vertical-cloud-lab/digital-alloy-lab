"""Tests for the commercial area: bar packing, the gate run, the cost and time arithmetic, and options.csv's shape.

    python -m pytest desktop-lpbf/pareto/commercial/test_commercial.py -q      (or: python test_commercial.py)

The gate tests need the safety run's gate.py: ../safety/gate.py once merged, else `git fetch origin
claude/pareto-safety-20261212` so commercial.py can read it at its pinned commit. Without it they are skipped.
"""
import csv
import json
import re
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import bars  # noqa: E402
import commercial as c  # noqa: E402
from listings import LISTINGS  # noqa: E402

BY_ID = {r["id"]: r for r in LISTINGS}


def test_bars_checked_cases():
    assert bars.bars("rect", 112, 51, 40)["flat_blank"] == 3            # FT-1T3's plate: three blanks
    b = bars.bars("round", 120, None, 100)
    assert (b["flat_blank"], b["flat_net"]) == (3, 4)
    b = bars.bars("round", 100, None, 80)
    assert (b["flat_blank"], b["flat_net"], b["upright_net"], b["tilt_deg"]) == (0, 0, 0, 22)
    b = bars.bars("rect", 100, 100, 100)
    assert (b["flat_blank"], b["flat_net"], b["upright_net"]) == (2, 4, 0)
    b = bars.bars("rect", 125, 125, 125)
    assert (b["flat_blank"], b["flat_net"], b["upright_net"]) == (7, 9, 117)
    assert bars.tilted_ok("rect", 80, 80, 100, bars.NET) == 17           # SnowPod
    assert abs(bars.max_span("rect", 80, 80, 10) - 97.48) < 0.05


def test_condition_levels():
    assert c.condition(BY_ID["U-MLAB200R-US"]) == "untested"
    assert c.condition(BY_ID["U-DMPD100-US"]) == "unknown"               # 'not stated' is not 'untested'
    assert c.condition(BY_ID["U-EOSM100D-BA"]) == "working"


def test_weeks_and_days_are_inverse():
    for wk in (0.5, 1.0, 2.0, 3.7, 6.0, 11.0, 26.6):
        d = c.days_for_weeks(wk)
        assert abs(c.weeks_no_holidays(d) - round(wk * 7) / 7) < 1e-9
    assert c.holidays_in(30) == 4                                          # Dec 24, 25, 31 and Jan 1 by Jan 13


def test_totals_add_up():
    for r in LISTINGS:
        if r["kind"] == "sold":
            continue
        e = c.evaluate(r)
        sub = c.add(e["machine"], e["acc"], e["imp"], e["freight"], e["rigging"], e["electrical"], e["install"],
                    e["software"], e["gas_hookup"], e["lab_safety"], e["consumables"], e["tax"])
        tot = c.add(sub, c.scale(sub, e["cont_k"]), e["labor"])
        assert all(abs(a - b) < 1e-6 for a, b in zip(tot, e["total"])), r["id"]
        assert e["total"][0] <= e["total"][1] <= e["total"][2], r["id"]
        assert e["in_hand"][0] <= e["in_hand"][1] <= e["in_hand"][2], r["id"]
        assert e["first_wk"][0] <= e["first_wk"][1] <= e["first_wk"][2], r["id"]


def test_gate_verdicts():
    if c.GATE is None:
        print("skipped: gate.py not available")
        return
    strict, doc, _ = c.gate_check(BY_ID["N-XM200G"])
    assert strict["pass"] and doc["pass"]                                  # its sheet says Class 1
    strict, doc, _ = c.gate_check(BY_ID["N-MX120"])
    assert not strict["pass"] and doc["pass"]
    assert {"LAS-03", "LAS-07", "LAS-13"} <= set(strict["failed_rules"])
    strict, doc, _ = c.gate_check(BY_ID["K-SCRAP1"])
    assert "GAS-06" in strict["failed_rules"] and doc["pass"]              # a kit needs a documented O2 sensor
    # the field evaluation sits after installation for every machine (no UL 2011 listing)
    for rid in ("N-MX120", "U-EOSM100D-BA", "N-XM200G"):
        keys = [n["key"] for n in c.gate_check(BY_ID[rid])[1]["needs"]]
        assert "FIELD_EVAL" in keys, rid
    # booking it ahead shortens first print
    a = c.evaluate(BY_ID["N-MX120"])["first_wk"][1]
    b = c.evaluate(BY_ID["N-MX120"], prebooked=True)["first_wk"][1]
    assert b < a


def test_options_csv_shape():
    path = os.path.join(HERE, "options.csv")
    rows = list(csv.DictReader(open(path, newline="")))
    assert rows, "run commercial.py first"
    assert list(rows[0].keys()) == c.FIELDS
    ids = [r["option_id"] for r in rows]
    assert len(ids) == len(set(ids))
    for r in rows:
        assert r["area"] == "commercial"
        assert r["safety_pass"] in ("yes", "no", "na")
        assert r["status"] in ("quote", "datasheet", "simulation", "estimate")
        lo, ex, hi = (float(r[k]) for k in ("cost_low_usd", "cost_exp_usd", "cost_high_usd"))
        assert lo <= ex <= hi, r["option_id"]
        lo, ex, hi = (float(r[k]) for k in ("lead_days_low", "lead_days_exp", "lead_days_high"))
        assert lo <= ex <= hi, r["option_id"]
        m = json.loads(r["function_metrics"])
        if not r["option_id"].startswith("P-"):
            for k in ("laser_power", "build_volume", "o2_spec", "bars_per_build", "time_to_first_print_weeks",
                      "cb154_fit", "safety_gate", "front_level"):
                assert k in m, (r["option_id"], k)
    # exactly the XM200G passes as documented
    assert [r["option_id"] for r in rows if r["safety_pass"] == "yes"] == ["N-XM200G"]


def test_optimizer_interface():
    """The fields the optimizer's front/siblings.py reads from this folder's options.csv (claude/pareto-optimizer-20261212:
    c204d4e reads the first key and the notes phrase; 00bcc3e also reads the lean-basis key and function_metrics' class1):
    the first pass's weeks under their first key, and 'Class 1 per the maker' only where the maker's sheet says so."""
    rows = list(csv.DictReader(open(os.path.join(HERE, "options.csv"), newline="")))
    sourced = {r["id"] for r in LISTINGS if str(r.get("class1", "")).startswith("yes")}
    assert sourced == {"N-XM200G"}
    for r in rows:
        if r["option_id"].startswith("P-"):
            continue
        m = json.loads(r["function_metrics"])
        w = m["time_to_first_print_weeks_no_holidays"]
        assert w["low"] <= w["exp"] <= w["high"], r["option_id"]
        assert w["exp"] <= m["time_to_first_print_weeks"]["exp"], r["option_id"]   # the gate only adds time
        assert ("Class 1 per the maker" in r["safety_notes"]) == (r["option_id"] in sourced), r["option_id"]
        # siblings.py knows "flat" and "tilted ..."; "upright" (ORLAS, Fusion S: near-net bars upright only) it reads
        # as cubes, which understates those two machines (both are off every front). "no" (AO Metal's A30, Ø30 mm: no
        # E8 bar at all) it reads as cubes too, which is right.
        assert m["e8_subsize"] in ("flat", "upright", "no") or m["e8_subsize"].startswith("tilted"), r["option_id"]
        assert (m["e8_subsize"] == "flat") == (m["bars_per_build"] >= 1), r["option_id"]


def test_aluminum_and_service_fields():
    rows = list(csv.DictReader(open(os.path.join(HERE, "options.csv"), newline="")))
    levels = {"published", "maker lists", "other Al", "not listed", "not found", "not checked"}
    for r in rows:
        if r["option_id"].startswith("P-"):
            continue
        m = json.loads(r["function_metrics"])
        assert m["aluminum"]["level"] in levels, r["option_id"]
        if m["aluminum"]["level"] == "published":
            assert m["aluminum"]["source"].startswith("https://doi.org/"), r["option_id"]
        if r["option_id"].startswith("U-"):
            ss = m["seller_service"]
            assert {"seller", "service", "software", "record", "record_source"} <= set(ss), r["option_id"]
            assert all(u.startswith("https://") for u in ss["record_source"].split()), r["option_id"]
            assert re.fullmatch(r"2026-12-12T\d\d:\d\d:\d\dZ", ss["record_read_utc"]), r["option_id"]
            assert "not checked" not in ss["seller"], r["option_id"]


if __name__ == "__main__":
    for name, fn in sorted(globals().items()):
        if name.startswith("test_") and callable(fn):
            fn()
            print("ok", name)
