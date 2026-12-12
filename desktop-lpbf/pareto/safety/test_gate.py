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
    # 1.6: Z136.1's NHZ uses 1/e divergence; with 1/e^2 values it is sqrt(2) short (1.0-1.5 and day0/lso_numbers.py
    # gave 140 m at 300 W and 162 m at 400 W). Check against the gate's own Gaussian peak: at the NHZ it equals the MPE.
    assert 195 < n["nhz_direct_from_focus_m"] < 202
    e = gate.beam_irradiance_w_cm2(300, n["nhz_direct_from_focus_m"])
    assert math.isclose(e, gate.MPE_EYE_W_CM2, rel_tol=0.02)
    assert 26 < n["nhz_bare_fiber_m"] < 30 and 185 < n["nhz_specular_m"] < 192
    assert math.isclose(n["spot_diameter_um"], 76, abs_tol=1)
    n4 = gate.laser_numbers(400)
    assert round(n4["nhz_direct_from_focus_m"]) == round(162 * math.sqrt(2)) and round(n4["od_eyewear_direct"], 1) == 5.3


def test_o2_arithmetic():
    assert math.isclose(gate.o2_after_release(9.5, 30.0), 15.2, abs_tol=0.1)     # PR 266: size-300 into 30 m3 -> 15.3 %
    assert gate.o2_steady(86, 206, 0) < 1                                         # unventilated, continuous: goes to ~0
    assert gate.o2_steady(0, 206, 0) == gate.O2_AIR


def test_laser_rules():
    assert _fails({"enclosure": {"type": "clear_polymer", "wall_material": "acrylic"}}, "LAS-01")
    assert _fails({"enclosure": {"wall_material": "polycarbonate"}}, "LAS-01")
    assert _fails({"enclosure": {"class1_claim": "none"}}, "LAS-02")
    assert _fails({"enclosure": {"class1_claim": "maker_certified", "rated_power_w": 100}}, "LAS-02")
    # 1.8: a maker's certification counts only on a commercial_class1 enclosure (the baseline is a box we build)
    assert _fails({"enclosure": {"class1_claim": "maker_certified", "rated_power_w": 500}}, "LAS-02")
    cert = gate.bought_machine("certified", class1_certified=True, power_w=300)
    assert "LAS-02" not in gate.check(gate.with_changes({"enclosure": {"rated_power_w": 500}}, base=cert))["failed_rules"]
    assert "LAS-02" in gate.check(gate.with_changes({"enclosure": {"rated_power_w": 100}}, base=cert))["failed_rules"]
    win = {"name": "panel", "od_1070": 7, "eye_accessible": True, "sees": "direct", "distance_m": 0.3, "rated_for": "diffuse"}
    assert _fails({"enclosure": {"windows": [win]}}, "LAS-03")
    # 1.6: "rated_for: direct" without numbers no longer passes. 1.13: a rating must cover 12,586 W/cm² at 0.3 m for
    # 100 s (the 2,190 W/cm² peak times the EN 12254 beam-size factor for a 1 mm test beam), or state a wider test beam
    assert _fails({"enclosure": {"windows": [dict(win, rated_for="direct")]}}, "LAS-03")
    assert _fails({"enclosure": {"windows": [dict(win, rated_for="direct", rated_w_cm2=4000, rated_s=100)]}}, "LAS-03")
    assert not _fails({"enclosure": {"windows": [dict(win, rated_for="direct", rated_w_cm2=13000, rated_s=100)]}}, "LAS-03")
    assert not _fails({"enclosure": {"windows": [dict(win, rated_for="direct", rated_w_cm2=4000, rated_s=100,
                                                      rated_beam_mm=2.6)]}}, "LAS-03")
    assert _fails({"enclosure": {"windows": [dict(win, rated_for="direct", rated_w_cm2=300, rated_s=100)]}}, "LAS-03")
    assert _fails({"enclosure": {"windows": [dict(win, od_1070=4, rated_for="direct", rated_w_cm2=13000, rated_s=100)]}},
                  "LAS-03")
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
    # LSI hardwall panel, 4,000 W/cm² for 100 s with a 1 mm beam. 1.2-1.12 passed it at 0.3 m (~2,200 W/cm² peak);
    # 1.13's EN 12254 beam-size factor makes that ~12,600 W/cm², so it holds only from ~1.16 m (PR 419's method)
    ch = {"enclosure": {"scan_cone_surfaces": "rated_panel", "scan_cone_min_distance_m": 0.3, "panel_rated_w_cm2": 4000}}
    assert _fails(ch, "LAS-13")
    ch["enclosure"]["scan_cone_min_distance_m"] = 1.2
    assert not _fails(ch, "LAS-13")
    ch["enclosure"]["scan_cone_min_distance_m"] = 0.15
    assert _fails(ch, "LAS-13")


def test_guard_screen():
    # 1.7: PR 266's steady-state screening at the design's power replaces 1.6's flat 300 W limit on "thick_metal"
    g = gate.guard_screen(300, "aluminum", 6.35)
    # 1.8: "aluminum" is an envelope (5083's conductivity, 7075's solidus): ~1.3 kW, where 1.7's 6061 gave ~2.3 kW
    assert g["pass"] and 1200 < g["p_max_w"] < 1350 and g["melt_pool_mm"] < 0.5
    assert not gate.guard_screen(300, "stainless", 3.0)["pass"]          # holds only to ~140 W
    assert 130 < gate.guard_screen(300, "stainless", 3.0)["p_max_w"] < 150
    # mild steel at Bergström's 0.86 (mill scale): 3 mm holds to ~330 W
    assert gate.guard_screen(300, "steel", 3.0)["pass"] and not gate.guard_screen(500, "steel", 3.0)["pass"]
    assert 300 < gate.guard_screen(300, "steel", 3.0)["p_max_w"] < 350
    assert gate.guard_screen(500, "stainless", 6.0)["pass"] is False      # 6 mm 304 holds to ~330 W
    assert 1900 < gate.guard_screen(300, "copper", 3.0)["p_max_w"] < 2100  # oxidized copper, absorptance 0.80
    # the baseline's 1/4 in. aluminum beam catch passes at 400 and 500 W, and fails at 1.5 kW
    for p_w, ok in ((300, True), (400, True), (500, True), (1000, True), (1500, False), (2500, False)):
        assert _fails({"laser": {"power_w": p_w}}, "LAS-13") is (not ok), p_w
    # 1.8: bad arguments raise ValueError rather than returning nan or a pass
    for args in ((NAN, "stainless", 3.0), (300, "stainless", NAN), (-300, "stainless", 0.5),
                 (300, "stainless", float("inf")), (300, "stainless", 0), (300, "lead", 3.0)):
        try:
            gate.guard_screen(*args)
            raise AssertionError(f"guard_screen{args} must raise")
        except ValueError:
            pass
    # a maker-certified Class 1 enclosure: the maker's certification covers a stalled beam
    b = gate.bought_machine("certified", class1_certified=True, power_w=500)
    assert "LAS-13" not in {f["rule"] for f in gate.check(b)["areas"]["laser"]["failed"]}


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


NAN = float("nan")
# 1.6: inputs an independent review (2026-12-12) found passing or crashing in 1.5. Each must fail, with the rule named
# or the area's -00 rule (schema), and none may raise.
FAIL_CLOSED_CASES = [
    ({"interlocks": {"key_switch": 0}}, "LAS-09"),
    ({"interlocks": {"key_switch": "no"}}, "LAS-09"),
    ({"interlocks": {"estop": "false"}}, "LAS-12"),
    ({"enclosure": {"beam_path_enclosed": "no"}}, "LAS-04"),
    ({"interlocks": {"outputs_to_laser_hardware_interlock": 0}}, "LAS-07"),
    ({"interlocks": {"logic": {"manual_reset": "auto"}}}, "LAS-08"),
    ({"laser": {"hardware_interlock": "none"}}, "LAS-11"),
    ({"service": {"signs_labels": "planned"}}, "LAS-16"),
    ({"service": {"controlled_area_plan": "no"}}, "LAS-14"),
    ({"gas": {"supply": {"secured": "no"}}}, "GAS-04"),
    ({"gas": {"chamber_o2_trace": "none"}}, "GAS-06"),
    ({"gas": {"laser_o2_permissive": False}}, "GAS-06"),
    ({"gas": {"hepa_on_exhaust": 0}}, "GAS-07"),
    ({"powder": {"bonded_grounded": "no"}}, "POW-04"),
    ({"electrical": {"equipment_grounded": "false"}}, "ELE-04"),
    ({"electrical": {"heater_independent_limit": "none"}}, "ELE-06"),
    ({"enclosure": {"class1_claim": "certified"}}, "LAS-02"),
    ({"enclosure": {"class1_claim": True}}, "LAS-02"),
    ({"laser": {"fiber_termination": "bare_fiber"}}, "LAS-04"),
    ({"enclosure": {"wall_material": "lexan"}}, "LAS-01"),
    ({"enclosure": {"wall_material": "PMMA "}}, "LAS-01"),
    ({"service": {"sop": "draft"}}, "LAS-14"),
    ({"service": {"lso_registration": "no"}}, "LAS-15"),
    ({"gas": {"exhaust_to": "recirculated"}}, "GAS-03"),
    ({"powder": {"dha": "no"}}, "POW-01"),
    ({"powder": {"handling": "poured"}}, "POW-03"),
    ({"powder": {"handling": "open_with_lev"}}, "POW-03"),
    ({"powder": {"listing": "CE_marked"}}, "POW-11"),
    ({"powder": {"permit": "applied"}}, "POW-12"),
    ({"electrical": {"control_panel": "homemade"}}, "ELE-03"),
    ({"electrical": {"isolation": "switch"}}, "ELE-05"),
    ({"electrical": {"safety_supply": "other"}}, "ELE-07"),
    ({"electrical": {"acceptance": "CE"}}, "ELE-08"),
    ({"service": {"eyewear_od_1070": 4.5, "alignment_power_hw_limited": "false"}}, "LAS-14"),
    ({"room": {"o2_monitor": {"relay_to_supply": "no", "entry_alarm": "no"}}, "gas": {"supply": {"connected": 2}}}, "GAS-01"),
    ({"room": {"o2_monitor": {"alarm_pct": 23.5}}, "gas": {"supply": {"connected": 2}}}, "GAS-01"),
    ({"powder": {"class_d": {"present": "no", "travel_ft": 30}}}, "POW-06"),
    ({"powder": {"class_d": {"present": True, "travel_ft": None}}}, "POW-06"),
    ({"electrical": {"circuits": []}}, "ELE-01"),
    ({"electrical": {"circuits": [{"id": "x", "breaker_a": 20, "receptacle_a": 20}]}}, "ELE-01"),
    ({"enclosure": {"access_panels": []}, "interlocks": {"devices": []}}, "LAS-05"),
    ({"enclosure": {"windows": None}}, "LAS-03"),
    ({"gas": {"inert_gas": "none"}}, "GAS-06"),
    ({"interlock": {"key_switch": False}}, "LAS-00"),
    ({"enclosure": {"class1claim": "none"}}, "LAS-00"),
    ({"service": {"eyewear_od": 2}}, "LAS-00"),
    ({"enclosure": {"type": "metal_cabinet", "wall_material": "steel", "wall_thickness_mm": 1.2}}, "LAS-00"),
    ({"gas": {"supply": {"kind": "liquid_dewar"}}}, "GAS-00"),
    ({"interlocks": {"logic": {"part": "generic relay", "kind": "safety_relay"}}}, "LAS-00"),
    ({"enclosure": {"type": "commercial_class1", "wall_material": "acrylic", "scan_cone_surfaces": "thick_metal",
                    "wall_thickness_mm": 3, "access_panels": [{"name": "lid", "tool_free": True, "interlocked": True},
                                                              {"name": "beam tube", "tool_free": True, "interlocked": True}],
                    "windows": [], "beam_path_enclosed": True}}, "LAS-01"),
    ({"enclosure": {"wall_material": "polycarbonate"}}, "LAS-01"),
    ({"laser": {"power_w": 3000}}, "LAS-13"),
    ({"enclosure": {"scan_cone_material": "stainless", "scan_cone_thickness_mm": 3.0}}, "LAS-13"),
    ({"enclosure": {"scan_cone_material": None}}, "LAS-13"),
    ({"enclosure": {"scan_cone_thickness_mm": None}}, "LAS-13"),
    ({"enclosure": {"scan_cone_material": "lead"}}, "LAS-00"),
    ({"enclosure": {"scan_cone_thickness_mm": -1}}, "LAS-00"),
    ({"laser": {"wavelength_nm": 532}}, "LAS-00"),
    ({"laser": {"power_w": NAN}}, "LAS-00"),
    ({"enclosure": {"class1_claim": "maker_certified", "rated_power_w": NAN}}, "LAS-00"),
    ({"service": {"eyewear_od_1070": NAN}}, "LAS-00"),
    ({"room": {"machine_space_m3": NAN}, "gas": {"supply": {"connected": 6}}}, "GAS-00"),
    ({"enclosure": {"windows": [{"name": "port", "od_1070": 0, "eye_accessible": True, "sees": "Direct",
                                 "distance_m": 0.1}]}}, "LAS-00"),
    ({"enclosure": {"windows": [{"name": "port", "od_1070": 7, "eye_accessible": True, "sees": "direct",
                                 "distance_m": 0.05, "rated_for": "direct"}]}}, "LAS-03"),
    ({"gas": {"supply": {"space": "other"}}, "room": {"supply_space_m3": 40}}, "GAS-01"),
    ({"gas": {"supply": {"max_release_lpm": -1}}, "room": {"o2_monitor": {"relay_to_supply": False}}}, "GAS-00"),
    ({"gas": {"exhaust_to": "room", "process_flow_lpm": 20, "build_hours": None}}, "GAS-03"),
    ({"service": {"eyewear_od_1070": 3.5, "alignment_power_w": 3, "alignment_power_hw_limited": True}}, "LAS-14"),
    ({"electrical": {"circuits": [{"id": "1PA-12", "volts": 120, "breaker_a": 20, "receptacle_a": 20, "loads_a": [8.8],
                                   "assigned_to": "MX120", "confirmed_free": "unknown"}]}}, "ELE-02"),
    ({"powder": {"inventory_kg": 5000}}, "POW-07"),
    ({"interlocks": {"devices": [{"part": "x", "kind": "coded", "channels": 1, "on": "lid"},
                                 {"part": "y", "kind": "coded", "channels": 1, "on": "beam tube"}]}}, "LAS-07"),
    ({"interlocks": {"logic": {"pl": "de"}, "achieved_pl": "de"}}, "LAS-07"),
    # 1.5 crashed on these
    ({"laser": {"power_w": 0}}, "LAS-00"),
    ({"laser": {"power_w": "300"}}, "LAS-00"),
    ({"interlocks": {"logic": {"pl": "PLd"}}}, "LAS-07"),
    ({"interlocks": {"logic": {"pl": "D"}}}, "LAS-07"),
    ({"room": {"machine_space_m3": 0}}, "GAS-00"),
    ({"enclosure": {"windows": [{"name": "port", "od_1070": 7, "eye_accessible": True, "sees": "diffuse",
                                 "distance_m": None}]}}, "LAS-03"),
    ({"electrical": {"circuits": [{"id": "c", "volts": 120, "breaker_a": 20, "receptacle_a": 20, "loads_a": 15.2,
                                   "assigned_to": None, "new": True}]}}, "ELE-00"),
    ({"room": {"o2_monitor": True}}, "GAS-00"),
]


# 1.8: inputs the second independent review (2026-12-12) found passing in 1.7
_CERT_BOX = {"laser": {"power_w": 2000}, "enclosure": {"class1_claim": "maker_certified", "rated_power_w": 2000,
                                                       "scan_cone_material": "stainless", "scan_cone_thickness_mm": 0.5}}
_RP = {"scan_cone_surfaces": "rated_panel", "scan_cone_min_distance_m": 0.3, "panel_rated_w_cm2": 4000}
_C30 = {"id": "1PA-14", "volts": 120, "breaker_a": 30, "receptacle_a": 20, "loads_a": [20.0], "assigned_to": None,
        "new": False}
FAIL_CLOSED_CASES_18 = [
    (_CERT_BOX, "LAS-02"),                                                  # a lab-built box can't be maker-certified
    (_CERT_BOX, "LAS-13"),                                                  # ... nor skip the plate screening
    ({"enclosure": {"windows": [{"name": "port", "od_1070": 0, "eye_accessible": True, "sees": None,
                                 "distance_m": 0.05}]}}, "LAS-03"),
    ({"enclosure": {"windows": [{"name": "port", "od_1070": 0, "eye_accessible": True, "distance_m": 0.05}]}}, "LAS-03"),
    ({"enclosure": {"windows": [{"name": "rear port", "od_1070": 0, "eye_accessible": False, "sees": "direct",
                                 "distance_m": 0.05}]}}, "LAS-03"),
    ({"enclosure": {"windows": [{"name": "panel", "od_1070": 7, "eye_accessible": True, "sees": "direct",
                                 "distance_m": 0.3, "rated_for": "diffuse", "rated_w_cm2": 4000, "rated_s": 100}]}},
     "LAS-03"),
    ({"laser": {"wavelength_nm": None}}, "LAS-00"),
    ({"enclosure": _RP, "laser": {"focal_length_mm": None}}, "LAS-00"),
    ({"enclosure": _RP, "laser": {"beam_diameter_mm": None}}, "LAS-00"),
    ({"laser": {"m2": None}}, "LAS-00"),
    ({"enclosure": _RP, "laser": {"focal_length_mm": 420}}, "LAS-13"),      # stated optics are used
    ({"service": {"eyewear_od_1070": 3.5, "alignment_power_w": 3, "alignment_power_hw_limited": True},
      "laser": {"min_stable_power_w": None}}, "LAS-14"),
    ({"gas": {"supply": {"space": None}}, "room": {"supply_space_m3": 15}}, "GAS-02"),
    ({"electrical": {"circuits": [_C30]}}, "ELE-01"),
    ({"electrical": {"circuits": [dict(_C30, receptacle_a=None)]}}, "ELE-01"),
    ({"electrical": {"circuits": [{"id": "1PA-14", "volts": 120, "breaker_a": 20, "receptacle_a": 20,
                                   "loads_a": [8.8]}]}}, "ELE-02"),
    ({"enclosure": {"scan_cone_surfaces": "rated_panel", "scan_cone_min_distance_m": 0.5, "panel_rated_w_cm2": 4000}}, None),
    ({"gas": {"supply": {"kind": "liquid_dewar", "gas_m3_each": 1.0, "connected": 1, "max_release_lpm": None}}},
     "GAS-00"),
    ({"gas": {"inert_gas": "none", "supply": {"connected": 10}}, "powder": {"reactive_metal": False}}, "GAS-00"),
    ({"gas": {"inert_gas": "none", "supply": {"connected": 0}}, "powder": {"reactive_metal": False}}, "GAS-06"),
    ({"room": {"machine_space_m3": 30}, "gas": {"supply": {"connected": 0}}}, "GAS-02"),
    ({"laser": {"interlock_channels": 0}}, "LAS-11"),
    ({"laser": {"interlock_channels": None}}, "LAS-11"),
    ({"electrical": {"acceptance": "listed"}}, "ELE-08"),
    ({"powder": {"inventory_kg": 2.268}}, "POW-07"),
    ({"enclosure": {"access_panels": [{"name": "lid", "tool_free": False, "interlocked": False}]},
      "interlocks": {"devices": []}}, "LAS-05"),
    ({"name": 10 ** 5000}, "LAS-00"),
    ({"interlocks": {"key_switch": 10 ** 5000}}, "LAS-00"),
    ({"laser": {"power_w": 10 ** 400}}, "LAS-00"),
    ({"gas": {"supply": {"connected": 10 ** 400}}}, "GAS-00"),
]


def test_fail_closed_18():
    for changes, rule in FAIL_CLOSED_CASES_18:
        if rule is None:
            continue
        r = gate.check(gate.with_changes(changes))
        assert not r["pass"], changes
        assert rule in r["failed_rules"], (changes, rule, r["failed_rules"])
    # a rated-panel distance from one enclosure is not inherited by another
    big = gate.with_changes({"enclosure": _RP})
    small = {"enclosure": {"type": "laser_panel_kit", "wall_material": "laser_panel", "wall_thickness_mm": 2.0,
                           "scan_cone_surfaces": "rated_panel", "scan_cone_material": None,
                           "scan_cone_thickness_mm": None, "beam_path_enclosed": True, "windows": [],
                           "access_panels": [{"name": "lid", "tool_free": True, "interlocked": True}]},
             "interlocks": {"devices": [{"part": "D4NS", "kind": "tongue_direct_opening", "channels": 2, "on": "lid"}]}}
    d = gate.with_changes(small, base=big)
    assert "enclosure.scan_cone_min_distance_m" in d["_inherited"] and "LAS-00" in gate.check(d)["failed_rules"]
    # a certified machine's claim can't move to a box we build
    b = gate.bought_machine("cert", class1_certified=True, power_w=1000)
    d = gate.with_changes({"enclosure": {"type": "metal_box", "wall_material": "stainless", "wall_thickness_mm": 1.0,
                                         "scan_cone_surfaces": "thick_metal", "scan_cone_material": "stainless",
                                         "scan_cone_thickness_mm": 1.0, "beam_path_enclosed": True, "windows": [],
                                         "access_panels": [{"name": "door", "tool_free": True, "interlocked": True}]}},
                          base=b)
    assert {"LAS-02", "LAS-13"} <= set(gate.check(d)["failed_rules"])
    # a powder named for aluminum is reactive whatever the flag says
    assert gate.names_reactive_metal("AlSi10Mg") and gate.names_reactive_metal("Ti-6Al-4V")
    assert gate.names_reactive_metal("6061") and not gate.names_reactive_metal("316L stainless")
    assert not gate.names_reactive_metal("Inconel alloy 718") and not gate.names_reactive_metal(None)
    # a hardwired circuit needs no receptacle; an explicit None assignment means free
    hw = dict(_C30, receptacle_a=None, hardwired=True, breaker_a=35, loads_a=[20.0], new=True)
    assert "ELE-01" not in gate.check(gate.with_changes({"electrical": {"circuits": [hw]}}))["failed_rules"]
    # crash cases: nothing raises from check(); malformed bookkeeping fails every area's -00 rule
    for bad in ({"_inherited": 1}, {"_inherited": [1]}, {"_inherited": True}, {"_replaced": 1},
                {"_replaced": ["x"]}, {"_replaced": {"a": 5}}):
        r = gate.check(dict(gate.baseline(), **bad))
        assert all(f"{p}-00" in r["failed_rules"] for p in ("LAS", "GAS", "POW", "ELE")), bad
    assert gate.check(dict(gate.baseline(), _replaced=1), areas=("gas",))["failed_rules"] == ["GAS-00"]
    for bad in (1, [1]):
        try:
            gate.with_changes({}, base=dict(gate.baseline(), _inherited=bad))
            raise AssertionError("a malformed base _inherited must raise TypeError")
        except TypeError:
            pass
    # numpy scalars and tuples are read as numbers, booleans and lists
    try:
        import numpy as np
    except ImportError:
        np = None
    if np is not None:
        for ch in ({"gas": {"supply": {"connected": np.int64(1)}}}, {"laser": {"power_w": np.float32(300)}},
                   {"interlocks": {"estop": np.bool_(True)}}, {"laser": {"power_w": np.float64(300)}}):
            assert gate.check(gate.with_changes(ch))["pass"], ch
        assert gate.first_print_weeks(gate.baseline(), np.int64(4)) == gate.first_print_weeks(gate.baseline(), 4)
    c0 = dict(gate.baseline()["electrical"]["circuits"][0], loads_a=(8.8,))
    assert gate.check(gate.with_changes({"electrical": {"circuits": [c0, gate.baseline()["electrical"]["circuits"][1]]}}))["pass"]
    # helpers: bad arguments raise ValueError or fail the schema, not TypeError deep inside
    for bw in ((4, 5), NAN, -1, "4", None, True):
        try:
            gate.first_print_weeks(gate.baseline(), bw)
            raise AssertionError(f"first_print_weeks(..., {bw!r}) must raise")
        except ValueError:
            pass
    for kw in ({"power_w": None}, {"argon_lpm": None}, {"build_hours": "4 h"}):
        assert not gate.check(gate.bought_machine("x", **kw))["pass"], kw
    for args in ((300, NAN), (300, -0.1)):
        try:
            gate.beam_irradiance_w_cm2(*args)
            raise AssertionError("must raise")
        except ValueError:
            pass



# 1.9: the third independent review's probes (each must fail on the rule named, or pass where the rule is None)
_B19 = gate.baseline()
_C0, _C1 = _B19["electrical"]["circuits"]
_HW = {"id": "1PA-30 (hardwired)", "volts": 208, "breaker_a": 30, "hardwired": True, "loads_a": [20.0],
       "assigned_to": None, "new": True}
_NO_GAS = {"inert_gas": "none", "process_flow_lpm": 0, "supply": {"connected": 0}}
_HOUSE = {"kind": "house_line", "gas_m3_each": 0, "connected": 0, "max_release_lpm": 500, "secured": True,
          "regulator_rated": True, "space": "machine"}
FAIL_CLOSED_CASES_19 = [
    ({"electrical": {"circuits": [_HW]}}, "ELE-05"),                     # hardwired under cord-and-plug isolation
    ({"electrical": {"circuits": [_HW], "isolation": "lockable_disconnect"}}, None),
    ({"powder": {"listing": "UL2011_listed"}, "electrical": {"acceptance": "listed"}}, "POW-11"),   # a box we build
    ({"powder": {"listing": "UL2011_listed"}, "electrical": {"acceptance": "listed"}}, "ELE-08"),
    ({"powder": {"material": "TiAl", "reactive_metal": False}, "gas": _NO_GAS}, "GAS-06"),
    ({"powder": {"material": "AZ91D", "reactive_metal": False}, "gas": _NO_GAS}, "GAS-06"),
    ({"powder": {"material": "Zircaloy-4", "reactive_metal": False}, "gas": _NO_GAS}, "GAS-06"),
    ({"powder": {"material": "a powder we haven't named", "reactive_metal": False}, "gas": _NO_GAS}, "GAS-06"),
    ({"powder": {"material": None, "reactive_metal": False}, "gas": _NO_GAS}, "GAS-06"),
    ({"powder": {"material": "316L", "reactive_metal": False}, "gas": _NO_GAS}, None),
    ({"powder": {"material": "316L", "reactive_metal": False}, "gas": {"inert_gas": "none"}}, "GAS-00"),  # flow left on
    ({"powder": {"material": "316L", "reactive_metal": False}, "gas": dict(_NO_GAS, supply=_HOUSE)}, "GAS-00"),
    ({"gas": {"supply": {"gas_m3_each": 0.0}}}, "GAS-02"),               # argon flowing from empty cylinders
    ({"electrical": {"circuits": [dict(_C0, assigned_to="", confirmed_free=False), _C1]}}, "ELE-02"),
    ({"electrical": {"circuits": [_C0, {"id": "new", "volts": 120, "breaker_a": 20, "receptacle_a": 20,
                                        "loads_a": [15.2], "new": True}]}}, None),
    ({"electrical": {"circuits": [{k: v for k, v in _C0.items() if k != "assigned_to"} | {"confirmed_free": True},
                                  _C1]}}, None),
    ({"enclosure": {"access_panels": [{"tool_free": True, "interlocked": True}]},
      "interlocks": {"devices": [{"part": "x", "kind": "coded", "channels": 2}]}}, "LAS-05"),
    ({"enclosure": {"access_panels": [{"name": None, "tool_free": True, "interlocked": True}]},
      "interlocks": {"devices": [{"part": "x", "kind": "coded", "channels": 2, "on": None}]}}, "LAS-06"),
    ({"enclosure": {"windows": [{"name": "w", "od_1070": 0, "eye_accessible": True, "sees": "none"}]}}, "LAS-03"),
    ({"service": {"eyewear_od_1070": 0, "alignment_power_w": 0.001, "alignment_power_hw_limited": True},
      "laser": {"min_stable_power_w": 0}}, "LAS-00"),
    ({"powder": {"inventory_kg": 2.26796185}}, "POW-07"),               # exactly 5 lb
    ({"enclosure": {"scan_cone_thickness_mm": 1e-322}}, "LAS-13"),      # a plate the screening can't compute
]


def test_fail_closed_19():
    for changes, rule in FAIL_CLOSED_CASES_19:
        r = gate.check(gate.with_changes(changes))
        if rule is None:
            assert r["pass"], (changes, r["failed_rules"])
        else:
            assert not r["pass"] and rule in r["failed_rules"], (changes, rule, r["failed_rules"])
    # a bought machine can still arrive listed
    listed = gate.bought_machine("listed", listed_ul2011=True, class1_certified=True, interlock_pl="d",
                                 window_od_1070=7.0)
    assert "POW-11" not in gate.check(listed)["failed_rules"] and "ELE-08" not in gate.check(listed)["failed_rules"]
    # the powder-name screens
    for m in ("TiAl", "gamma-TiAl", "NiTi", "Nitinol", "AZ91D", "WE43", "ZK60", "Zircaloy-4", "AlMgSc", "Addalloy",
              "AlCu4Mg", "AlCrFeNi", "2219", "AA2219", "1100", "5754", "A380", "Elektron 43", "CP titanium", "Ti64",
              "Al7075", "Scalmalloy", "Mg", "tantalum", "6061-T6", "2024", "steel and 2024 blend"):
        assert gate.names_reactive_metal(m) and not gate.known_non_reactive(m), m
    for m in ("316L", "SS316L", "1.4404", "IN718", "Inconel 718", "Inconel 625", "CoCrMo", "MS1", "18Ni300", "H13",
              "CuCrZr", "GRCop-42", "C18150", "tungsten"):
        assert gate.known_non_reactive(m) and not gate.names_reactive_metal(m), m
    # 1.12: a lot or a date in the name, or an alloy left off the closed list, makes it unknown (taken as reactive)
    for m in ("316L (Carpenter lot 2024-118)", "17-4PH, received 2024", "Haynes 282", "alloy 625", "steel"):
        assert not gate.known_non_reactive(m) and not gate.names_reactive_metal(m), m
    for m in (None, "", "brass", "CuAl10", "FeTi", "IN718 (Ni-Cr-Fe-Nb-Mo-Ti-Al)", b"316L", 316):
        assert not gate.known_non_reactive(m), m
    # crash cases: check() never raises; the helpers raise ValueError or TypeError
    r = gate.check(dict(_B19, _replaced={10 ** 5000: []}))
    assert all(f"{p}-00" in r["failed_rules"] for p in ("LAS", "GAS", "POW", "ELE"))
    deep = cur = {}
    for _ in range(3000):
        cur["x"] = {}
        cur = cur["x"]
    assert "LAS-00" in gate.check(dict(_B19, name=deep))["failed_rules"]
    for f in (lambda: gate.with_changes({"name": deep}),
              *(lambda bad=bad: gate.with_changes({}, base=dict(_B19, _inherited=bad)) for bad in (0, False, "", {}))):
        try:
            f()
            raise AssertionError("must raise TypeError")
        except TypeError:
            pass
    for f in (lambda: gate.first_print_weeks(_B19, 10 ** 400), lambda: gate.first_print_weeks(_B19, [1, 2, 10 ** 400]),
              lambda: gate.guard_screen(300, "aluminum", 1e-322), lambda: gate.od_diffuse(300, 1e-200),
              lambda: gate.beam_irradiance_w_cm2(300, 0.1, focal_length_mm=1e-300)):
        try:
            f()
            raise AssertionError("must raise ValueError")
        except ValueError:
            pass
    d = gate.with_changes({"enclosure": {"access_panels": [{"name": ["lid"], "tool_free": True, "interlocked": True}]}})
    assert "LAS-00" in gate.check(d)["failed_rules"]                     # an unhashable name is merged, then failed



# 1.10: the fourth independent review's probes
_P = {"material": "316L", "reactive_metal": False}
FAIL_CLOSED_CASES_110 = [
    ({"powder": {"material": "W.Nr. 3.7165", "reactive_metal": False}, "gas": _NO_GAS}, "GAS-06"),   # Ti-6Al-4V
    ({"powder": {"material": "316L/TC4 FGM", "reactive_metal": False}, "gas": _NO_GAS}, "GAS-06"),   # a blend
    ({"powder": {"material": "319-T6", "reactive_metal": False}, "gas": _NO_GAS}, "GAS-06"),         # cast aluminum
    ({"powder": {"material": "Fe et Al", "reactive_metal": False}, "gas": _NO_GAS}, "GAS-06"),
    ({"powder": {"material": "IN 718", "reactive_metal": False},
      "gas": {"chamber_o2_trace": False, "laser_o2_permissive": "none"}}, None),                    # a known name
    ({"electrical": {"circuits": [dict(_C0, confirmed_free=False, new=True), _C1]}}, "ELE-02"),
    ({"electrical": {"circuits": [dict(_C0, hardwired=True), _C1], "isolation": "lockable_disconnect"}}, "ELE-01"),
    ({"enclosure": {"access_panels": [{"name": "lid", "tool_free": True, "interlocked": True},
                                      {"name": "lid ", "tool_free": True, "interlocked": True}]},
      "interlocks": {"devices": [{"part": "D4NS", "kind": "coded", "channels": 2, "on": "lid"}]}}, "LAS-05"),
    ({"gas": {"inert_gas": "nitrogen"}, "powder": {"material": "Ti-6Al-4V"}}, "GAS-06"),
    ({"gas": {"inert_gas": "nitrogen"}, "powder": {"material": "AZ91D"}}, "GAS-06"),
    ({"gas": {"inert_gas": "nitrogen"}, "powder": {"material": None}}, "GAS-06"),
    ({"gas": {"inert_gas": "nitrogen"}}, "GAS-06"),                     # 1.11: AlSi10Mg needs argon too
    ({"powder": _P, "gas": {"inert_gas": "none", "process_flow_lpm": None, "supply": {"connected": None}}}, "GAS-00"),
    ({"powder": _P, "gas": {"inert_gas": "none", "process_flow_lpm": 0, "supply": None}}, "GAS-00"),
]


def test_fail_closed_110():
    for changes, rule in FAIL_CLOSED_CASES_110:
        r = gate.check(gate.with_changes(changes))
        if rule is None:
            assert r["pass"], (changes, r["failed_rules"])
        else:
            assert not r["pass"] and rule in r["failed_rules"], (changes, rule, r["failed_rules"])
    # a bought machine on a hardwired circuit gets a lockable disconnect
    hw = {"id": "x", "volts": 208, "breaker_a": 30, "hardwired": True, "loads_a": [20.0], "new": True}
    assert gate.check(gate.bought_machine("X", class1_certified=True, circuits=[hw]))["pass"]
    for m in ("W.Nr. 3.7165", "W.Nr. 3.2381", "319", "Alu-Bronze", "Cu-Be", "Cu-2Be", "C17200", "316L (AA2024)",
              "IN718/Grade 5", "17-4PH & ADC12", "Grade 5 Co.", "316L/EN AC-43000", "316L/A6061", "Fe et Al",
              "Haynes 282 et al", "316L Carpenter", "316L 5", "CuZn37", "x" * 201, "17-4" + " " * 64000 + "x"):
        assert not gate.known_non_reactive(m), m
    for m in ("IN 718", "IN-718", "IN 625", "17/4 PH", "17–4PH", "316Ti", "316 L", "UNS S31603", "Cu-Cr-Zr",
              "Co-Cr-Mo", "Inconel® 718", "Hastelloy C-276", "Stellite 6", "X2CrNiMo17-12-2", "AISI 4140",
              "CuNi2SiCr"):
        assert gate.known_non_reactive(m), m
    for m in ("316L powder, 15-45 µm", "Maraging steel 1.2709"):    # 1.12: a size or a second name: unknown
        assert not gate.known_non_reactive(m), m
    # the public numeric helpers raise ValueError on bad arguments
    for f in (lambda: gate.laser_numbers(beam_diameter_mm=0), lambda: gate.laser_numbers(power_w=10 ** 400),
              lambda: gate.o2_after_release(1, 0), lambda: gate.o2_after_release(-50, 100),
              lambda: gate.o2_steady(10 ** 400, 1, 1), lambda: gate.o2_steady(1000, 1, -1),
              lambda: gate.o2_after_hours(10, -1, 100, 0), lambda: gate.od_diffuse(300, 0.1, rho=NAN),
              lambda: gate.od_needed(NAN), lambda: gate.nohd_m(300, 0)):
        try:
            f()
            raise AssertionError("must raise ValueError")
        except ValueError:
            pass
    L = []
    L.append(L)
    for f in (lambda: gate.first_print_weeks(_B19, L), lambda: gate.check(_B19, areas=[["laser"]]),
              lambda: gate.check(_B19, areas="laser")):
        try:
            f()
            raise AssertionError("must raise ValueError")
        except ValueError:
            pass


def test_fail_closed():
    for changes, rule in FAIL_CLOSED_CASES:
        r = gate.check(gate.with_changes(changes))
        assert not r["pass"], changes
        assert rule in r["failed_rules"], (changes, rule, r["failed_rules"])
    # whole-design inputs that crashed 1.5
    for design in ([], "FT-1", None, 3):
        r = gate.check(design)
        assert not r["pass"] and all(f"{p}-00" in r["failed_rules"] for p in ("LAS", "GAS", "POW", "ELE"))
    d = gate.baseline()
    del d["enclosure"]["windows"]
    assert "LAS-03" in gate.check(d)["failed_rules"]
    d = gate.baseline()
    del d["gas"]["supply"]["connected"]
    assert "GAS-02" in gate.check(d)["failed_rules"]
    r = gate.check(gate.bought_machine("odd inputs", class1_certified="unknown", listed_ul2011="false"))
    assert not r["pass"]
    r = gate.check(gate.bought_machine("odd PL", interlock_pl="PLd"))
    assert not r["pass"] and "LAS-07" in r["failed_rules"]
    try:
        gate.check(gate.baseline(), areas=())
        raise AssertionError("areas=() must raise")
    except ValueError:
        pass
    # a failing design has no time to first print; a passing one takes a number or a list
    assert gate.first_print_weeks(gate.with_changes({"powder": {"listing": "none"}}), [3, 4, 6]) is None
    assert gate.first_print_weeks(gate.baseline(), 4) == gate.first_print_weeks(gate.baseline(), [4, 4, 4])
    # restating every type-dependent field clears the inheritance failure
    ok = {"enclosure": {"type": "vacuum_chamber", "wall_material": "aluminum", "wall_thickness_mm": 12.7,
                        "scan_cone_surfaces": "thick_metal", "scan_cone_material": "aluminum",
                        "scan_cone_thickness_mm": 12.7, "beam_path_enclosed": True, "windows": [],
                        "access_panels": [{"name": "front door", "tool_free": True, "interlocked": True}]},
          "interlocks": {"devices": [{"part": "D4NS", "kind": "tongue_direct_opening", "channels": 2, "on": "front door"}]}}
    r = gate.check(gate.with_changes(ok))
    assert r["pass"], r["failed_rules"]


# 1.11: the fifth independent review's probes
_N2 = {"inert_gas": "nitrogen"}
FAIL_CLOSED_CASES_111 = [
    ({"gas": _N2, "powder": {"material": "6Al-4V ELI"}}, "GAS-06"),          # a titanium alloy named by its Al
    ({"gas": _N2, "powder": {"material": "AlSi10Mg/6Al-4V"}}, "GAS-06"),
    ({"gas": _N2, "powder": {"material": "Тi-6Al-4V"}}, "GAS-06"),       # a Cyrillic T
    ({"gas": _N2, "powder": {"material": "T​i-6Al-4V"}}, "GAS-06"),     # a zero-width space
    ({"gas": _N2, "powder": {"material": "316L", "reactive_metal": True}}, "GAS-06"),
    ({"gas": _N2, "powder": {"material": "316L", "reactive_metal": False}}, None),
    ({"gas": _NO_GAS, "powder": {"material": "Maraging 300", "reactive_metal": False}}, None),
]
for _m in ("17-4PH (Ti™)", "IN718 (Mg™)", "316L (Duralumin)", "IN718 (7075Al)", "316L/4047 15-45 um",
           "IN 625 (Silumin)", "316L (BT6)", "Haynes 282Ti", "316L (T​i64)", "316L (Тi64)"):
    FAIL_CLOSED_CASES_111.append(({"gas": _NO_GAS, "powder": {"material": _m, "reactive_metal": False}}, "GAS-06"))


def test_fail_closed_111():
    for changes, rule in FAIL_CLOSED_CASES_111:
        r = gate.check(gate.with_changes(changes))
        if rule is None:
            assert r["pass"], (changes, r["failed_rules"])
        else:
            assert not r["pass"] and rule in r["failed_rules"], (changes, rule, r["failed_rules"])
    for m in ("Maraging 300", "17-4PH SS", "SS 17-4PH", "Nickel 200", "Stellite™ 6", "Inconel™ 718",
              "Hastelloy C-276", "CuCr1Zr"):
        assert gate.known_non_reactive(m), m
    for m in ("316L 15-45µm", "Monel K500", "IN738LC", "316L (Sandvik Osprey) 15-45 um", "316L (1.4404)",
              "IN718 (UNS N07718)"):                       # 1.12: sizes, notes and gamma-prime alloys: unknown
        assert not gate.known_non_reactive(m), m
    for m in ("316L/4047 15-45 um", "Duralumin", "7075Al", "Тi", "IN 625 (Silumin)", "316L (VT6)", "316L (C103)",
              "Hastelloy X2195", "18Ni3002195", "CuZr702", "316L (lot 5", "316L 1234 um", "316L 15-45-63 um"):
        assert not gate.known_non_reactive(m), m
    assert all(gate.names_reactive_metal(m) for m in ("Duralumin", "7075Al", "4047", "2195", "Al-Li"))
    try:
        gate.laser_numbers(wavelength_nm=1e-150)
        raise AssertionError("must raise ValueError")
    except ValueError:
        pass
    assert gate.od_needed(1e-9) == 0.0 and gate.od_needed(5e-324) == 0.0
    panels = [{"name": f"p{i}", "tool_free": False} for i in range(16000)] + [{"name": "p1", "tool_free": False}]
    t0 = __import__("time").perf_counter()
    r = gate.check(gate.with_changes({"enclosure": {"access_panels": panels}}), areas=["laser"])
    assert "LAS-05" in r["failed_rules"] and __import__("time").perf_counter() - t0 < 5


# The sixth independent review (of 1.11) found 27 names that 1.11's parser read as non-reactive; 1.12 replaces the
# parser with a closed list (NON_REACTIVE_POWDERS). Each must now be unknown, and fail GAS-06 with no inert gas.
_NEG = lambda t: "".join(chr(0x1F170 + ord(c) - 65) for c in t)      # negative squared Latin letters
SIXTH_REVIEW_NAMES = (
    "Alloy 954", "Copper Alloy 954", "Alloy 955 -325 mesh", "Alloy 958", "Alloy 642", "Alloy 712", "Alloy 702",
    "Copper Alloy 25 -325 mesh", "Copper (Alloy 25, -325 mesh)", "Copper Alloy 25 45um", "Copper Alloy 3 -325 mesh",
    "Nickel Alloy 360 -325 mesh", "316L/Grade 19 45 um", "IN718 + AM 60 -325 mesh",
    "IN718/60\u034f61 45um", "Copper + 70\ufe0f75 45um", "IN718/60\u206561 45um", "IN718 + Grade\u034f5 45 um",
    "316L lot 60\u034f61",
    f"316L ({_NEG('TI')})", f"{_NEG('TITANIUM')} 316L", "316L \U0001F1F9\U0001F1EE", "316L + \U0001F163\U0001F158",
    "Nickel 360", "C15000", "C19900", "316L + TiN",
)


def test_fail_closed_112():
    assert len(SIXTH_REVIEW_NAMES) == 27
    for m in SIXTH_REVIEW_NAMES:
        assert not gate.known_non_reactive(m), m
        d = gate.with_changes({"powder": {"material": m, "reactive_metal": False},
                               "gas": {"inert_gas": "none", "process_flow_lpm": 0, "supply": {"connected": 0}}})
        r = gate.check(d)
        assert not r["pass"] and "GAS-06" in r["failed_rules"], (m, r["failed_rules"])
    # every listed name is known, alone, with a trademark sign or a trailing "powder", in any case
    for names in gate.NON_REACTIVE_POWDERS.values():
        for n in names:
            for v in (n, n.upper(), n.lower(), n + " powder", n.replace(" ", "-")):
                assert gate.known_non_reactive(v), v
    # a listed name with anything else added is unknown: a size, a lot, a supplier, a second metal, parentheses
    for m in ("316L 15-45 um", "316L lot 7", "316L (Carpenter)", "Copper (99.9%)", "Tungsten 0.6-1 um", "316L/Al",
              "IN718 + Ti", "Copper alloy", "Nickel alloy", "Bronze", "Brass", "Maraging steel", "Haynes 282",
              "Monel K-500", "IN939", "316L\u200b", "\u0422i", "316L\t316L", "C17200", "CuBe2", "Cu-Al10"):
        assert not gate.known_non_reactive(m), m
    # 1.12 adds no rule: a known non-reactive powder with no inert gas still passes, as in 1.9-1.11
    ok = gate.with_changes({"powder": {"material": "316L", "reactive_metal": False, "_lot": "Carpenter 2024-118"},
                            "gas": {"inert_gas": "none", "process_flow_lpm": 0, "supply": {"connected": 0}}})
    assert "GAS-06" not in gate.check(ok)["failed_rules"]
    # and the note says why an unknown name is taken as reactive
    bad = gate.with_changes({"powder": {"material": "316L (Carpenter)", "reactive_metal": False}})
    notes = " ".join(n for a in gate.check(bad)["areas"].values() for n in a["notes"])
    assert "NON_REACTIVE_POWDERS" in notes, notes


def test_beam_size_factor_113():
    """1.13: panel and window ratings against the EN 12254 beam-size factor (PR 419's day0/safety_kit.py §D)."""
    # PR 419's table: 300 W through FT-1's optics, 1 mm equivalents at 0.86, 1.63 and 2.14 m; 30 W at 0.86 m
    for z, want, pw in ((0.86, 5555, 300), (1.63, 2038, 300), (2.14, 1182, 300), (0.86, 555, 30)):
        assert abs(gate.rating_irradiance_w_cm2(pw, z) - want) / want < 0.01, (z, gate.rating_irradiance_w_cm2(pw, z))
    assert gate.rating_irradiance_w_cm2(300, 0.3) >= gate.beam_irradiance_w_cm2(300, 0.3)   # never below the peak
    assert gate.rating_irradiance_w_cm2(0, 0.3) == 0.0 and gate.beam_size_factor(0.5) == 1.0
    assert gate.beam_size_factor(15) == gate.beam_size_factor(40)                         # held to 1-15 mm
    for bad in (0, -1, float("nan"), float("inf")):
        try:
            gate.rating_irradiance_w_cm2(300, 0.3, bad)
            raise AssertionError(f"rated_beam_mm={bad} must raise ValueError")
        except ValueError:
            pass

    def lsi(dist, beam=None):
        enc = {"type": "laser_panel_kit", "beam_path_enclosed": True, "class1_claim": "design", "rated_power_w": None,
               "wall_material": "laser_panel", "wall_thickness_mm": 3.2, "scan_cone_surfaces": "rated_panel",
               "scan_cone_material": None, "scan_cone_thickness_mm": None, "scan_cone_min_distance_m": dist,
               "panel_rated_w_cm2": 4000, "windows": [],
               "access_panels": [{"name": "door", "tool_free": True, "interlocked": True}]}
        if beam is not None:
            enc["panel_rated_beam_mm"] = beam
        d = gate.with_changes({"enclosure": enc,
                               "interlocks": {"devices": [{"part": "x", "kind": "coded", "channels": 2, "on": "door"}]}})
        return gate.check(d, areas=["laser"])["failed_rules"]
    assert "LAS-13" in lsi(0.3)                      # 1.12 passed it: 2,190 W/cm² peak < 4,000
    assert "LAS-13" not in lsi(1.2)                  # holds from about 1.16 m
    assert "LAS-13" not in lsi(0.3, beam=2.6)        # or at 0.3 m if the rating holds for a 2.6 mm beam
    assert "LAS-13" in lsi(0.3, beam=2.4)
    assert "LAS-00" in lsi(0.3, beam=0) and "LAS-00" in lsi(0.3, beam="1 mm")
    # a window in the direct beam: a rating that covered the peak but not the 1 mm equivalent now fails
    win = {"name": "port", "od_1070": 7.0, "eye_accessible": True, "sees": "direct", "distance_m": 1.0,
           "rated_for": "direct", "rated_w_cm2": 1000, "rated_s": 100}
    r = gate.check(gate.with_changes({"enclosure": {"windows": [win]}}), areas=["laser"])
    assert "LAS-03" in r["failed_rules"]
    r = gate.check(gate.with_changes({"enclosure": {"windows": [dict(win, rated_w_cm2=5000)]}}), areas=["laser"])
    assert "LAS-03" not in r["failed_rules"], r["failed_rules"]
    # the baseline and FT-1's results don't change
    assert gate.check(gate.baseline())["pass"] and not gate.check(gate.ft1_as_drawn())["pass"]


def test_fail_closed_114():
    """1.14: the four gaps an independent review of 1.12 and 1.13 found (its probes, /tmp/gate-review7/repro.py)."""
    probe = {"gas": {"inert_gas": "none", "process_flow_lpm": 0, "supply": {"connected": 0}}}
    # 2. "Alloy 718" is also 4047's old brazing name (Al-12Si), "Alloy 625" also C62500 (aluminum bronze);
    # 4. the generic steel names take in 17-7PH, A-286 and maraging grades, over the list's 1 % line
    for m in ("Alloy 718", "alloy-718 powder", "Alloy 625", "ALLOY 625", "Steel", "Stainless", "Stainless steel",
              "Tool steel", "steel powder", "SS"):
        assert not gate.known_non_reactive(m), m
        r = gate.check(gate.with_changes(dict(probe, powder={"material": m, "reactive_metal": False})))
        assert "GAS-06" in r["failed_rules"], (m, r["failed_rules"])
    for m in ("Inconel 718", "IN718", "UNS N07718", "Inconel 625", "IN625", "2.4856", "316L stainless steel", "SS 17-4PH"):
        assert gate.known_non_reactive(m), m
    # 3. a test beam under 1 mm is refused: the schema fails LAS-00, and the helper raises
    win = {"name": "port", "od_1070": 7.0, "eye_accessible": True, "sees": "direct", "distance_m": 1.0,
           "rated_for": "direct", "rated_w_cm2": 5000, "rated_s": 100}
    assert "LAS-03" not in gate.check(gate.with_changes({"enclosure": {"windows": [win]}}), areas=["laser"])["failed_rules"]
    for rb in (0.2, 0.999, 1e-320):
        r = gate.check(gate.with_changes({"enclosure": {"windows": [dict(win, rated_beam_mm=rb)]}}), areas=["laser"])
        assert "LAS-00" in r["failed_rules"], (rb, r["failed_rules"])
        r = gate.check(gate.with_changes({"enclosure": {"scan_cone_surfaces": "rated_panel", "scan_cone_min_distance_m": 1.2,
                                                        "panel_rated_w_cm2": 4000, "panel_rated_beam_mm": rb}}),
                       areas=["laser"])
        assert "LAS-00" in r["failed_rules"], (rb, r["failed_rules"])
        try:
            gate.rating_irradiance_w_cm2(300, 1.0, rb)
            raise AssertionError(f"rated_beam_mm={rb} must raise ValueError")
        except ValueError:
            pass
    assert gate.rating_irradiance_w_cm2(300, 1.0, 1.0) == gate.rating_irradiance_w_cm2(300, 1.0)
    # 1. a base's stated test beam doesn't carry over to new panels after an enclosure.type change
    panels = {"scan_cone_surfaces": "rated_panel", "scan_cone_min_distance_m": 0.3, "panel_rated_w_cm2": 4000}
    base = gate.with_changes({"enclosure": dict(panels, panel_rated_beam_mm=3.0)})
    assert "LAS-13" not in gate.check(base, areas=["laser"])["failed_rules"]            # 3 mm test: holds at 0.3 m
    enc = dict(gate.baseline()["enclosure"], type="laser_panel_kit", wall_material="laser_panel", **panels)
    enc.pop("panel_rated_beam_mm", None)
    moved = gate.with_changes({"enclosure": enc}, base=base)
    assert "enclosure.panel_rated_beam_mm" in moved.get("_inherited", []), moved.get("_inherited")
    assert not gate.check(moved)["pass"]
    # restating it (None: a 1 mm test) is accepted, and then LAS-13 fails on the 1 mm equivalent
    restated = gate.with_changes({"enclosure": dict(enc, panel_rated_beam_mm=None)}, base=base)
    r = gate.check(restated, areas=["laser"])
    assert "LAS-00" not in r["failed_rules"] and "LAS-13" in r["failed_rules"], r["failed_rules"]
    # callers building on baseline(), which doesn't state it, are unaffected by a type change
    assert "panel_rated_beam_mm" not in gate.baseline()["enclosure"]


def test_fail_closed_115():
    """1.15: the gap an independent review of 1.14 found (its probes, /tmp/review8/): a base's panel test beam carried
    over to a new panel rating stated without an enclosure.type change."""
    base = gate.with_changes({"enclosure": {"scan_cone_surfaces": "rated_panel", "scan_cone_min_distance_m": 0.3,
                                            "panel_rated_w_cm2": 9000, "panel_rated_beam_mm": 3.0}})
    assert gate.check(base)["pass"]
    # directly: a new 4,000 W/cm² rating (LSI's hardwall, a 1 mm test) must restate its test beam
    d = gate.with_changes({"enclosure": {"panel_rated_w_cm2": 4000}}, base=base)
    assert d.get("_inherited") == ["enclosure.panel_rated_beam_mm"], d.get("_inherited")
    assert gate.check(d)["failed_rules"] == ["LAS-00"], gate.check(d)["failed_rules"]
    # by way of another surface: thick metal (the panel's rating and test beam must be restated), then back
    via = gate.with_changes({"enclosure": {"scan_cone_surfaces": "thick_metal"}}, base=base)
    assert set(via.get("_inherited", [])) == {"enclosure.panel_rated_w_cm2", "enclosure.panel_rated_beam_mm"}
    back = gate.with_changes({"enclosure": {"scan_cone_surfaces": "rated_panel", "panel_rated_w_cm2": 4000}}, base=via)
    assert "enclosure.panel_rated_beam_mm" in back.get("_inherited", []) and not gate.check(back)["pass"]
    # restated: None or 1.0 is a 1 mm test, which fails LAS-13 at 0.3 m; a stated 3 mm test passes; the same rating
    # restated is the same panel
    for tb, ok in ((None, False), (1.0, False), (3.0, True)):
        e = gate.with_changes({"enclosure": {"panel_rated_w_cm2": 4000, "panel_rated_beam_mm": tb}}, base=base)
        r = gate.check(e)
        assert "_inherited" not in e and r["pass"] is ok and (ok or r["failed_rules"] == ["LAS-13"]), (tb, r["failed_rules"])
    same = gate.with_changes({"enclosure": {"panel_rated_w_cm2": 9000}}, base=base)
    assert "_inherited" not in same and gate.check(same)["pass"]
    thick = gate.with_changes({"enclosure": {"scan_cone_surfaces": "thick_metal", "panel_rated_w_cm2": None,
                                             "panel_rated_beam_mm": None}}, base=base)
    assert "_inherited" not in thick and gate.check(thick)["pass"]
    # baseline() states neither, so callers that change the surface or add a panel on it restate nothing new
    assert "panel_rated_w_cm2" not in gate.baseline()["enclosure"]
    lsi = gate.with_changes({"enclosure": {"scan_cone_surfaces": "rated_panel", "scan_cone_min_distance_m": 1.2,
                                           "panel_rated_w_cm2": 4000}})
    assert "_inherited" not in lsi and gate.check(lsi)["pass"]


def test_missing_keys_fail_closed():
    r = gate.check({"name": "empty"})
    assert not r["pass"]
    assert all(not a["pass"] for k, a in r["areas"].items() if k != "gas") or not r["areas"]["gas"]["pass"]


if __name__ == "__main__":
    fns = [v for k, v in sorted(globals().items()) if k.startswith("test_")]
    for fn in fns:
        fn()
    print(f"{len(fns)} tests passed")
