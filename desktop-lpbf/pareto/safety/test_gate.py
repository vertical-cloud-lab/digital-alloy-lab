"""Tests for gate.py: the API shape other runs rely on, and each area's main rules.

    python -m pytest desktop-lpbf/pareto/safety/test_gate.py -q      (or: python desktop-lpbf/pareto/safety/test_gate.py)
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gate  # noqa: E402


def _fails(changes, rule):
    r = gate.check(gate.with_changes(changes))
    return (not r["pass"]) and rule in r["failed_rules"]


def test_api_shape():
    r = gate.check(gate.baseline())
    assert set(r) >= {"gate_version", "design", "pass", "areas", "failed_rules", "needs", "approval_weeks", "numbers"}
    assert r["gate_version"].startswith("1.")
    assert tuple(r["areas"]) == gate.AREAS
    for a in r["areas"].values():
        assert set(a) == {"pass", "failed", "needs", "notes"}
    for n in r["needs"]:
        assert len(n["weeks"]) == 3 and n["estimate"] is True and n["when"] in ("parallel", "after_assembly")
    assert gate.passes(gate.baseline()) is True
    assert gate.failed_rules(gate.baseline()) == []
    aw = r["approval_weeks"]
    assert aw["before_order"] == aw["parallel"]
    fp = gate.first_print_weeks(gate.baseline(), [3, 4, 6])
    assert len(fp) == 3 and fp[1] >= 4 + aw["after_assembly"][1] - 1e-9


def test_as_drawn_fails_with_known_gaps():
    r = gate.check(gate.ft1_as_drawn())
    assert not r["pass"]
    for rid in ("LAS-03", "LAS-07", "LAS-13", "LAS-16", "GAS-01", "POW-11", "ELE-02"):
        assert rid in r["failed_rules"], rid
    assert "LAS-14" not in r["failed_rules"]      # 1.3: FT-1's LG1 glasses read OD 7+ at 950-1080 nm
    # every as-drawn failure has a listed fix
    assert set(r["failed_rules"]) <= set(gate.BASELINE_FIXES)


def test_rule_ids_unique_and_cited():
    ids = [x.id for x in gate.RULES]
    assert len(ids) == len(set(ids))
    for x in gate.RULES:
        assert x.area in gate.AREAS and x.source and x.text


def test_laser_numbers_300w():
    n = gate.laser_numbers(300)
    assert math.isclose(n["od_window_class1_full_beam"], 5.19, abs_tol=0.01)
    assert math.isclose(n["od_eyewear_direct"], 5.19, abs_tol=0.01)
    assert 135 < n["nhz_direct_from_focus_m"] < 145
    assert math.isclose(n["spot_diameter_um"], 76, abs_tol=1)
    # same method as day0/lso_numbers.py at 400 W: 162 m and OD 5.3
    n4 = gate.laser_numbers(400)
    assert round(n4["nhz_direct_from_focus_m"]) == 162 and round(n4["od_eyewear_direct"], 1) == 5.3


def test_o2_arithmetic():
    assert math.isclose(gate.o2_after_release(9.5, 30.0), 15.2, abs_tol=0.1)     # PR 266: size-300 into 30 m3 -> 15.3 %
    assert gate.o2_steady(86, 206, 0) < 1                                         # unventilated, continuous: goes to ~0
    assert gate.o2_steady(0, 206, 0) == gate.O2_AIR


def test_laser_rules():
    assert _fails({"enclosure": {"type": "clear_polymer", "wall_material": "acrylic"}}, "LAS-01")
    assert _fails({"enclosure": {"wall_material": "polycarbonate"}}, "LAS-01")
    assert _fails({"enclosure": {"class1_claim": "none"}}, "LAS-02")
    assert _fails({"enclosure": {"class1_claim": "maker_certified", "rated_power_w": 100}}, "LAS-02")
    assert not _fails({"enclosure": {"class1_claim": "maker_certified", "rated_power_w": 500}}, "LAS-02")
    win = {"name": "panel", "od_1070": 7, "eye_accessible": True, "sees": "direct", "distance_m": 0.3, "rated_for": "diffuse"}
    assert _fails({"enclosure": {"windows": [win]}}, "LAS-03")
    assert not _fails({"enclosure": {"windows": [dict(win, rated_for="direct")]}}, "LAS-03")
    assert _fails({"enclosure": {"windows": [dict(win, od_1070=4, rated_for="direct")]}}, "LAS-03")
    assert _fails({"laser": {"fiber_termination": "bare_connector"}}, "LAS-04")
    assert _fails({"enclosure": {"access_panels": [{"name": "lid", "tool_free": True, "interlocked": False}]}}, "LAS-05")
    assert _fails({"interlocks": {"devices": [{"part": "reed", "kind": "plain_reed", "channels": 1, "on": "lid"},
                                              {"part": "D4NS", "kind": "tongue_direct_opening", "channels": 2, "on": "beam tube"}]}},
                  "LAS-06")
    assert _fails({"interlocks": {"logic": {"kind": "plc", "pl": "b"}}}, "LAS-07")
    assert _fails({"interlocks": {"outputs_to_laser_hardware_interlock": False}}, "LAS-07")
    assert _fails({"interlocks": {"logic": {"manual_reset": False}}}, "LAS-08")
    assert _fails({"interlocks": {"key_switch": False}}, "LAS-09")
    assert _fails({"enclosure": {"scan_cone_surfaces": "unknown"}}, "LAS-13")
    assert _fails({"service": {"eyewear_od_1070": 3}}, "LAS-14")
    # 1.3: OD 5 covers 30 W alignment (4.2) but not the full 300 W beam (5.2) unless the cap is hardware
    assert _fails({"service": {"eyewear_od_1070": 5}}, "LAS-14")
    assert not _fails({"service": {"eyewear_od_1070": 5, "alignment_power_hw_limited": True}}, "LAS-14")
    assert _fails({"service": {"lso_registration": "none"}}, "LAS-15")


def test_gas_rules():
    # the containment enclosure (~37 m3) with two size-300 cylinders inside it
    assert _fails({"room": {"machine_space_m3": 36.8}, "gas": {"supply": {"connected": 2}}}, "GAS-02")
    # a 180 L liquid cylinder (~143 m3 of gas) in the room
    assert _fails({"gas": {"supply": {"kind": "liquid_dewar", "gas_m3_each": 143, "connected": 1}}}, "GAS-02")
    # exhaust into an unventilated room
    assert _fails({"gas": {"exhaust_to": "room"}}, "GAS-03")
    assert not _fails({"gas": {"exhaust_to": "room"}, "room": {"fresh_air_ach": 6}}, "GAS-03")
    assert _fails({"room": {"o2_monitor": {"entry_alarm": False}}, "gas": {"supply": {"connected": 2}}}, "GAS-01")
    assert _fails({"gas": {"supply": {"secured": False}}}, "GAS-04")
    assert _fails({"gas": {"overpressure": "none"}}, "GAS-05")
    assert _fails({"gas": {"laser_o2_permissive": "none"}}, "GAS-06")
    assert _fails({"gas": {"hepa_on_exhaust": False}}, "GAS-07")


def test_powder_rules():
    assert _fails({"powder": {"vacuum": "shop_vac"}}, "POW-05")
    assert _fails({"powder": {"handling": "open"}}, "POW-03")
    assert _fails({"powder": {"class_d": {"present": True, "travel_ft": 120}}}, "POW-06")
    assert _fails({"powder": {"listing": "none"}}, "POW-11")
    r = gate.check(gate.with_changes({"powder": {"inventory_kg": 5.0}}))
    assert any(n["key"] == "ERP" for n in r["needs"])
    r = gate.check(gate.with_changes({"powder": {"listing": "UL2011_listed"}}))
    assert not any(n["key"] == "FIELD_EVAL" for n in r["areas"]["powder"]["needs"])


def test_electrical_rules():
    one = [{"id": "1PA-12", "volts": 120, "breaker_a": 20, "receptacle_a": 20, "loads_a": [8.8, 15.2],
            "assigned_to": None, "new": False}]
    assert _fails({"electrical": {"circuits": one}}, "ELE-01")
    assert _fails({"electrical": {"circuits": [{"id": "x", "breaker_a": 20, "receptacle_a": 20, "loads_a": [16.7]}]}}, "ELE-01")
    assert _fails({"electrical": {"circuits": [{"id": "1PA-14", "breaker_a": 20, "receptacle_a": 20, "loads_a": [8.8],
                                                "assigned_to": "particle sizer", "confirmed_free": False}]}}, "ELE-02")
    assert _fails({"electrical": {"control_panel": "ad_hoc"}}, "ELE-03")
    assert _fails({"electrical": {"isolation": "none"}}, "ELE-05")
    assert _fails({"electrical": {"acceptance": "none"}}, "ELE-08")


def test_window_and_panel_ratings():
    # NoIR YAGW125: 300 W/cm² for 100 s at 1070 nm: fails in the direct beam at 0.17 m (~6,800 W/cm²)
    noir = {"name": "YAGW125", "od_1070": 7, "eye_accessible": True, "sees": "direct", "distance_m": 0.17,
            "rated_w_cm2": 300, "rated_s": 100}
    assert _fails({"enclosure": {"windows": [noir]}}, "LAS-03")
    assert not _fails({"enclosure": {"windows": [dict(noir, sees="diffuse")]}}, "LAS-03")
    assert 6000 < gate.beam_irradiance_w_cm2(300, 0.17) < 7500
    # LSI hardwall panel, 4,000 W/cm² for 100 s: passes at 0.3 m (~2,200 W/cm²), fails at 0.15 m
    ch = {"enclosure": {"scan_cone_surfaces": "rated_panel", "scan_cone_min_distance_m": 0.3, "panel_rated_w_cm2": 4000}}
    assert not _fails(ch, "LAS-13")
    ch["enclosure"]["scan_cone_min_distance_m"] = 0.15
    assert _fails(ch, "LAS-13")


def test_field_eval_prebooked_and_bought():
    a = gate.check(gate.with_changes({"powder": {"field_eval_prebooked": True}}))["approval_weeks"]["after_assembly"]
    b = gate.check(gate.baseline())["approval_weeks"]["after_assembly"]
    assert a[1] < b[1]
    listed = gate.bought_machine("listed, certified", listed_ul2011=True, class1_certified=True)
    r = gate.check(listed)
    assert r["pass"], r["failed_rules"]
    assert not any(n["key"].startswith("FIELD_EVAL") for n in r["needs"])
    unknown = gate.bought_machine("unlisted import, no documents")
    r = gate.check(unknown)
    assert not r["pass"] and "LAS-07" in r["failed_rules"] and "LAS-03" in r["failed_rules"]
    assert any(n["key"].startswith("FIELD_EVAL") for n in r["needs"])


def test_need_keys_stable():
    """Callers group needs by key: every need, in every case the gate builds, carries a key from NEED_KEYS."""
    cases = [gate.baseline(), gate.ft1_as_drawn(), gate.with_changes({"powder": {"field_eval_prebooked": True}}),
             gate.bought_machine("listed", listed_ul2011=True, class1_certified=True, interlock_pl="d",
                                 window_od_1070=7.0),
             gate.bought_machine("unlisted"), {"name": "empty"}]
    for d in cases:
        r = gate.check(d)
        for n in r["needs"] + [n for a in r["areas"].values() for n in a["needs"]]:
            assert n["key"] in gate.NEED_KEYS, n["key"]
            assert n.get("variant", n["key"]) in gate.NEED_WEEKS
    lso = [n for n in gate.check(gate.baseline())["needs"] if n["key"] == "LSO"]
    assert len(lso) == 1 and lso[0].get("variant") == "LSO_CUSTOM" and lso[0]["weeks"] == [1, 3, 8]


def test_missing_keys_fail_closed():
    r = gate.check({"name": "empty"})
    assert not r["pass"]
    assert all(not a["pass"] for k, a in r["areas"].items() if k != "gas") or not r["areas"]["gas"]["pass"]


if __name__ == "__main__":
    fns = [v for k, v in sorted(globals().items()) if k.startswith("test_")]
    for fn in fns:
        fn()
    print(f"{len(fns)} tests passed")
