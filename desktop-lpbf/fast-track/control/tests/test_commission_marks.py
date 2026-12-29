"""Pass marks for chapter 6's gaps (issue 489; desktop-lpbf/fast-track/commissioning/README.md)."""
import json
import math
import pathlib
import random
from dataclasses import replace

import numpy as np
import pytest

from ftctl import backref, commission as c
from ftctl import field as fieldcheck
from ftctl.config import Config, scan_field

MARKS_JSON = pathlib.Path(__file__).resolve().parents[2] / "commissioning" / "out" / "marks.json"


def ready(rig):
    r = rig()
    r.sup.connect()
    r.sup.startup()
    return r


def _transform(pts, scale=(1.0, 1.0), rot_mrad=0.0, offset=(0.0, 0.0), noise=0.0, seed=1):
    rng = np.random.default_rng(seed)
    p = np.asarray(pts, float) * np.asarray(scale)
    a = rot_mrad / 1e3
    R = np.array([[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]])
    return p @ R.T + np.asarray(offset) + rng.normal(0.0, noise, p.shape)


# ------------------------------------------------------------------------------------------- [1], [7], [8] field
def test_s1_field_scale_distortion_and_axis():
    cmd = c.grid_points(5, 10.0)
    assert len(cmd) == 25 and (-20.0, -20.0) in cmd and (20.0, 20.0) in cmd
    good = c.field_fit(cmd, _transform(cmd, (1.012, 0.991), 4.0, (0.3, -0.2), noise=0.08), "affine")
    assert abs(good["scale_x"] - 1.012) < 0.005 and abs(good["rotation_mrad"] - 4.0) < 2.0
    v = c.s1_field_verdict(good, axis_measured=(0.8, -31.1))
    assert v["passed"] and v["axis"] == "as designed"
    # a 254 mm lens run on a 163 mm correction file: scale off by tens of percent
    bad = c.field_fit(cmd, _transform(cmd, (1.56, 1.56)), "affine")
    assert not c.s1_field_verdict(bad)["scale_ok"]
    # one point 1 mm off its fit (a loose mirror) fails the distortion mark
    meas = _transform(cmd)
    meas[7] += (1.0, 0.0)
    assert not c.s1_field_verdict(c.field_fit(cmd, meas))["distortion_ok"]
    assert c.s1_field_verdict(good, axis_measured=(0.0, -33.5))["axis"].startswith("carry on")
    assert not c.s1_field_verdict(good, axis_measured=(0.0, -36.0))["passed"]


def test_burned_grid_skips_the_keepout_and_passes_the_rules():
    cfg = Config()
    axis = backref.axis_xy(cfg.scan)
    lay = c.burned_grid_layer(cfg)
    assert backref.check_layer(cfg.backref, axis, lay)[0] == []
    assert backref.axis_distance(lay.segs, axis).min() >= cfg.backref.r_min_mm
    pts = c.grid_points(9, 5.0, axis=axis, r_min=cfg.backref.r_min_mm + 1.0)
    assert 70 <= len(pts) < 81 and (0.0, -20.0) not in pts and (-20.0, -20.0) in pts
    check = c.burned_grid_layer(cfg, n=8, orientation=False)
    assert backref.check_layer(cfg.backref, axis, check)[0] == []
    assert np.all(np.abs(check.segs) <= 18.5 + 1e-9)
    # the grid reaches past the 39.8 mm bed: S2's field takes it, FT-0's refuses it
    assert fieldcheck.check_layer(scan_field("S2"), lay) == []
    assert fieldcheck.check_layer(scan_field("FT-0"), lay) != []
    with pytest.raises(ValueError):
        c.burned_grid_layer(cfg, state="FT-0")


def test_check_grid_verdict_and_lens_axis():
    cmd = c.grid_points(8, 5.0, offset=(2.5, 2.5))
    ok = c.grid_verdict(cmd, _transform(cmd, rot_mrad=2.0, offset=(0.1, 0.05), noise=0.010))
    assert ok["passed"] and ok["rms_um"] < 25
    # a 0.3 % scale error stays in the residuals of the rigid fit: up to 60 um at the corners
    assert not c.grid_verdict(cmd, _transform(cmd, scale=(1.003, 1.003)))["passed"]
    assert c.lens_axis_action((0.4, -30.5))["action"].startswith("keep")
    assert c.lens_axis_action((1.5, -31.5))["action"].startswith("set Scan")
    assert c.lens_axis_action((4.0, -30.0))["action"].startswith("fix")


def test_drift_marks():
    start = [(0, 0), (12, 12), (-12, 12), (12, -2), (-12, -2)]
    assert c.drift_check(start, _transform(start, offset=(0.08, -0.05)))["passed"]
    mid = c.drift_check(start, _transform(start, offset=(0.3, 0.0)))
    assert mid["build_ok"] and not mid["passed"]
    assert not c.drift_check(start, _transform(start, offset=(0.0, 0.6)))["build_ok"]


# ------------------------------------------------------------------------------------- [2], [3] earth, thermostats
def test_bonds_and_thermostat_bench():
    assert c.bond_check({"frame": 0.012, "box": 0.03, "door": 0.08})["passed"]
    res = c.bond_check({"frame": 0.012, "lid via hinge": 2.4, "laser": float("nan")})
    assert not res["passed"] and set(res["failed"]) == {"lid via hinge", "laser"}
    b = c.thermostat_bench_check({"A": (74.0, 51.0), "B": (78.5, None), "C": (83.0, 55.0)})
    assert not b["passed"] and [k for k, r in b["rows"].items() if not r["passed"]] == ["C"]


def test_thermostat_proof_test_on_the_beam_tube(rig):
    r = ready(rig)
    w = r.w

    def operate(name, on):
        if name == "estop":
            w.estop_ok = not on
        else:
            w.stray_W = 40.0 if on else 0.0         # hot air on the tube: it settles toward 105 C

    th0 = r.cfg.thermal
    out = c.thermostat_proof_test(r.sup, operate, names=c.STATS[:2])
    assert [o["passed"] for o in out] == [True, True]
    assert all(74.0 <= o["probe_C"] <= 80.0 for o in out)
    assert all(o["held_open_until_reset"] for o in out)
    assert w.g9se and r.cfg.thermal == th0               # re-armed, and ftctl's limits put back

    # a switch that never opens: the probe reaches the abort temperature first
    w.cfg.thermal = replace(th0, stray_switch_C=150.0)
    bad = c.thermostat_proof_test(r.sup, operate, names=c.STATS[:1])
    assert not bad[0]["passed"] and bad[0]["aborted_at_C"] >= 90.0


# ------------------------------------------------------------------------------------- [4], [5] power
def test_calorimetry_numbers():
    assert abs(c.calorimetric_power(2.875, 2.0) - 400.0) < 0.5
    assert abs(c.calorimetric_power(0.2875, 2.0, duty=0.5) - 80.0) < 0.1
    assert abs(c.power_uncertainty(40.0, 2.0) - 0.104) < 0.002
    assert abs(c.power_uncertainty(400.0, 2.0) - 0.012) < 0.001
    assert c.zero_check([0.41, 0.42, 0.40, 0.43, 0.41])["passed"]
    assert not c.zero_check([0.41, 0.42, 0.40, 0.49, 0.41])["passed"]


def test_series_opposed_pair():
    # NIST type T: 0.790 mV at 20 C, 1.196 mV at 30 C (Monograph 175 table values)
    assert abs(c.type_t_uV(20.0) - 790.0) < 1.0 and abs(c.type_t_uV(30.0) - 1196.0) < 1.0
    zero = 12e-6                                    # the pair's raw offset, laser off
    for rise in (0.287, 2.875):
        v = zero + (c.type_t_uV(20.0 + rise) - c.type_t_uV(20.0)) * 1e-6
        assert abs(c.pair_rise_K(v, zero, water_C=20.0) - rise) < 1e-6
    v = (c.type_t_uV(22.875) - c.type_t_uV(20.0)) * 1e-6
    assert abs(c.pair_rise_K(v, 0.0, water_C=22.0) / 2.875 - 1) < 0.005    # 2 K off in the water: under 0.5 %


class Calorimeter:
    """The dump's water as a first-order lag on the power delivered: gain x each list's mean power over the time it
    ran (the list starts are recorded by wrapping the scan card's start)."""

    def __init__(self, r, gain=0.93, tau=25.0, flow_Lpm=2.0, offset=0.37, noise=0.004, seed=2):
        self.w, self.gain, self.tau, self.offset, self.noise = r.w, gain, tau, offset, noise
        self.k = c.calorimetric_power(1.0, flow_Lpm)
        self.rng = random.Random(seed)
        self.T, self.t = 0.0, r.w.clock.now()
        self.runs = []
        start = r.m.scan.start

        def recorded():
            start()
            if self.w.emission:
                self.runs.append((self.w.list_t0, self.w.list_dur, self.w.list_E))
        r.m.scan.start = recorded

    def power(self, a, b):
        e = sum(E / d * max(0.0, min(b, t0 + d) - max(a, t0)) for t0, d, E in self.runs if d > 0)
        return self.gain * e / (b - a)

    def __call__(self):
        now = self.w.clock.now()
        while self.t < now - 1e-12:
            h = min(0.05, now - self.t)
            self.T += (self.power(self.t, self.t + h) / self.k - self.T) * (1.0 - math.exp(-h / self.tau))
            self.t += h
        return self.T + self.offset + self.rng.gauss(0.0, self.noise)


def test_power_ladder_measures_the_true_power(rig):
    r = ready(rig)
    r.w.laser_power_now = lambda t0, t1: 0.0           # the beam goes into the dump, not the plate or the box air
    cal = Calorimeter(r)
    marks = replace(c.MARKS, hold_min_s=90.0, average_s=40.0)
    res = c.power_ladder(r.sup, cal, 2.0, steps=(10.0, 50.0, 100.0, 50.0), zero_s=60.0, sample_s=1.0,
                         marks=marks)
    table = dict(res["calibration"])
    assert set(table) == {10.0, 50.0, 100.0}
    for s, P in table.items():
        want = 0.93 * c._table_W(r.cfg.laser, s)
        assert abs(P - want) <= 0.02 * want + 1.0, (s, P, want)
    assert 15.0 < res["tau_s"] < 40.0
    assert res["monotone"] and res["full_power_ok"] and res["repeats"][0]["ok"]
    assert res["zeros_ok"] and abs(res["zeros"][0]["zero_K"] - 0.37) < 0.01
    assert res["passed"]
    assert not r.sup.scanning and not r.w.list_busy


def test_ladder_table_marks():
    rows = [dict(setpoint_pct=s, P_W=p) for s, p in ((10, 38), (50, 186), (100, 371), (50, 189))]
    t = c.ladder_table(rows)
    assert t["passed"] and t["calibration"] == ((10.0, 38.0), (50.0, 186.0), (100.0, 371.0))
    weak = c.ladder_table([dict(setpoint_pct=s, P_W=p) for s, p in ((10, 33), (50, 160), (100, 330))])
    assert not weak["full_power_ok"] and not weak["passed"]
    drifted = c.ladder_table(rows[:3] + [dict(setpoint_pct=50, P_W=196)])
    assert not drifted["repeats"][0]["ok"] and not drifted["passed"]


# ------------------------------------------------------------------------------------- [6] step responses
def test_step_response_from_a_trace():
    t = np.linspace(-50e-6, 250e-6, 3001)
    tau = 5e-6
    y = np.where(t < 10e-6, 0.0, 1.0 - np.exp(-(t - 10e-6) / tau))
    s = c.step_response(t, y, t_edge=0.0)
    assert abs(s["t10_90_s"] - tau * math.log(9)) < 0.3e-6
    assert abs(s["delay_s"] - (10e-6 + tau * math.log(1 / 0.9))) < 0.3e-6
    fall = c.step_response(t, 1.0 - y)
    assert not fall["rising"] and abs(fall["t10_90_s"] - tau * math.log(9)) < 0.3e-6
    v = c.step_response_verdict(11e-6, 12e-6, c.modulation_depth(np.r_[np.zeros(50), np.ones(50)]), 60e-6)
    assert v["gate_ok"] and v["analog_ok"] and v["closed_loop_ok"]
    assert not c.step_response_verdict(35e-6, 12e-6, 0.95)["gate_ok"]


# ------------------------------------------------------------------------------------- [9], [10] gas
def test_o2_step_and_verdict():
    t = np.arange(0.0, 200.0, 1.0)
    up = np.where(t < 50, 150.0, 1000.0 - 850.0 * np.exp(-(t - 50 - 3) / 8.0).clip(max=1.0))
    s = c.o2_step_response(t, up, 50.0)
    assert 18.0 <= s["t90_s"] <= 23.0 and abs(s["to_ppm"] - 1000.0) < 1.0
    assert c.o2_verdict(s["t90_s"], 24.0, 0.7)["passed"]
    slow = c.o2_verdict(42.0, 38.0, 0.7)
    assert not slow["passed"] and slow["settings"] == dict(analyzer_t90_s=42.0, trace_settle_s=126.0)
    assert c.o2_verdict(25.0, 20.0, 0.3)["action"].startswith("fit the sample pump")


def test_crossflow_in_argon():
    rho = c.gas_density(85.6, 20.0)
    assert abs(rho - 1.403) < 0.005
    pts = [(x, y, 3.0, 0.5 * rho * (2.5 * (1 - 0.1 * abs(x) / 15)) ** 2)
           for x in (-15, -7.5, 0, 7.5, 15) for y in (-10, 0, 10)]
    res = c.crossflow_check(pts, blow_test_ok=True)
    assert res["speed_ok"] and res["even_ok"] and res["passed"] and abs(res["mean_m_s"] - 2.4) < 0.05
    assert not c.crossflow_check(pts)["passed"]                         # the blow test still to do
    starved = [(x, y, z, dp * (0.2 if x == 15 else 1.0)) for x, y, z, dp in pts]
    assert not c.crossflow_check(starved, blow_test_ok=True)["even_ok"]


# ------------------------------------------------------------------------------------- [11], [12] heat
def test_thermocouple_checks():
    assert abs(c.boiling_point_C(101.325) - 100.0) < 0.02
    assert abs(c.boiling_point_C(85.6) - 95.34) < 0.02
    assert c.e230_tolerance_C(200.0, "K standard") == 2.2 and abs(c.e230_tolerance_C(200.0, "T standard") - 1.5) < 1e-9
    ok = c.warm_tip_check("plate", {"plate": 4.1, "block": 0.1, "window": 0.0})
    rev = c.warm_tip_check("plate", {"plate": -3.0, "block": 0.1})
    crossed = c.warm_tip_check("plate", {"plate": 3.0, "block": 2.5})
    assert ok["passed"] and not rev["passed"] and rev["reversed"] == ["plate"] and crossed["crossed"] == ["block"]
    fp = c.fixed_point_check({"plate": ("K standard", 0.8, 96.1), "window": ("K special", -1.6, 95.0)})
    assert fp["rows"]["plate"]["passed"] and not fp["rows"]["window"]["passed"] and not fp["passed"]
    assert c.hot_agreement({"plate": 199.0, "block": 202.5, "limit": 201.0})["passed"]
    assert not c.hot_agreement({"plate": 195.0, "block": 202.5, "limit": 201.0})["passed"]


def test_heater_cutout_at_a_lowered_setpoint(rig):
    r = rig()
    r.sup.connect()
    th0 = r.cfg.thermal
    calls = []

    def operate(action, value):
        calls.append((action, value))
        if action == "cn708_reset":
            r.w.cn708_tripped = False

    res = c.heater_cutout_test(r.sup, operate)
    assert res["trip_code"] == "LIMIT_TRIPPED" and abs(res["trip_C"] - 100.0) <= 5.0
    assert res["latched"] and res["reset_ok"]
    assert res["soft_code"] == "PLATE_OVERTEMP" and res["soft_C"] < 100.0
    assert res["passed"]
    assert r.cfg.thermal == th0 and calls[0] == ("cn708_set", 100.0) and calls[-1] == ("cn708_set", 240.0)
    assert not r.sup.heating and not r.m.io.out["HEAT_EN"]


# ------------------------------------------------------------------------------------- [13] slide
def test_slide_loss_actions():
    new = [301.2, 300.4, 300.9]
    assert c.slide_loss(new, [299.8, 299.1])["action"] == "keep"
    assert c.slide_loss(new, [296.0, 296.6])["action"].startswith("clean")
    assert c.slide_loss(new, [293.0, 292.4])["action"] == "retire the slide"
    assert "never" in c.slide_loss(new, [280.0, 281.0])["action"]


# ------------------------------------------------------------------------------------- [14] rung 1
def _toy_model(P, v, A):
    """Width grows as sqrt(A P / sqrt(v)) above a melting threshold (a stand-in for Eagar-Tsai)."""
    q = A * P / math.sqrt(v)
    return 0.0 if q < 12.0 else 9.0 * math.sqrt(q - 12.0) + 15.0


RUNG1 = [(50.0, 0.5)] + [(P, v) for P in (100.0, 200.0, 300.0, 400.0) for v in (0.25, 0.5, 1.0, 2.0)]


def test_rung1_fit_recovers_absorptivity():
    rng = random.Random(4)
    rows = [dict(P_W=P, v_m_s=v, W_um=_toy_model(P, v, 0.15) * rng.uniform(0.93, 1.07)) for P, v in RUNG1]
    res = c.rung1_fit(rows, _toy_model, placement=dict(pitch_mm=1.52, length_mm=9.95, center_offset_mm=0.1))
    assert abs(res["A"] - 0.15) < 0.015 and res["rms_log"] < 0.1 and res["passed"]
    # a line that should melt but left a broken track fails continuity
    rows[-1]["continuous"] = 0.5
    assert c.rung1_fit(rows, _toy_model)["not_continuous"] and not c.rung1_fit(rows, _toy_model)["passed"]
    # the STA bit set fails the rung whatever the widths
    assert not c.rung1_fit(rows[:-1], _toy_model, sta_clear=False)["passed"]


def test_rung1_fit_on_the_eagar_tsai_table():
    table = json.loads(MARKS_JSON.read_text())["rung1"]["rows"]
    model = c.table_model(table)
    assert abs(model(200.0, 0.5, 0.1) - 70.2) < 1.0                     # the process README's 70 um at A = 0.1
    rows = [dict(P_W=P, v_m_s=v, W_um=model(P, v, 0.2)) for P, v in RUNG1]
    res = c.rung1_fit(rows, model)
    assert abs(res["A"] - 0.2) < 0.01 and res["passed"]


# ------------------------------------------------------------------------------------- [15] pads
def test_pad_layer_passes_field_and_back_reflection_rules():
    cfg = Config()
    lay = c.pad_layer(cfg)
    assert sorted(set(lay.part.tolist())) == list(range(6))
    assert int((lay.kind == 1).sum()) == 24
    hatch = lay.kind == 0
    assert np.allclose(lay.segs[hatch][:, 1], lay.segs[hatch][:, 3])         # hatch along X
    assert np.hypot(lay.segs[:, 0::2], lay.segs[:, 1::2]).max() <= 12.5
    assert abs(c.tang_value(176.0, 83.0, 0.10) - 0.454) < 0.002
    with pytest.raises(ValueError):
        c.pad_layer(cfg, centers=((-7.0, -16.0),) + c.PAD_CENTERS[1:])      # a pad into the keep-out


def test_pad_verdict_picks_the_hatch():
    good = dict(cover=0.98, balling=False, lift_mm=0.02)
    all_pass = {k: dict(good) for k in "ABCDEF"}
    assert c.pad_verdict(all_pass)["hatch_for_rung4_mm"] == 0.10             # C passes too, capped at 0.10
    only_a = dict(all_pass, B=dict(good, cover=0.9), C=dict(good, balling=True), D=dict(good, cover=0.7))
    assert c.pad_verdict(only_a)["hatch_for_rung4_mm"] == 0.08
    none = {k: dict(good, cover=0.5) for k in "ABCDEF"}
    assert not c.pad_verdict(none)["passed"]
    assert c.pad_verdict(dict(all_pass, B=dict(good, tang=0.7), C=dict(good, tang=0.9)))["hatch_for_rung4_mm"] == 0.08


# ------------------------------------------------------------------------------------- [17] coupons
def test_coupon_density_and_verdict():
    assert abs(c.water_density_g_cm3(22.0) - 0.99777) < 2e-5
    m_air = 4.005
    rho = 2.66
    m_w = m_air - m_air * (c.water_density_g_cm3(22.0) - 0.0012) / (rho - 0.0012)
    assert abs(c.coupon_density(m_air, m_w, 22.0) - rho) < 1e-9
    v = c.coupon_verdict({"A": 2.645, "B": 2.633, "C": 2.651, "d1": 2.64, "d2": 2.636}, {"A": 0.008})
    assert v["passed"]
    low = c.coupon_verdict({"A": 2.645, "B": 2.61}, {"A": 0.008})
    assert not low["passed"] and not low["archimedes_ok"]["B"]
    # the section decides when it and the Archimedes figure disagree
    assert c.coupon_verdict({"A": 2.625}, {"A": 0.012})["passed"]
    assert not c.coupon_verdict({"A": 2.65}, {"A": 0.02})["passed"]
    assert not c.coupon_verdict({"A": 2.65}, cracks=True)["passed"]
    # the first build: judged on the nominal cubes (A, d, e); the variants are scored, not judged
    first = {"A": 2.645, "B": 2.60, "C": 2.651, "d": 2.64, "e": 2.636}
    v = c.coupon_verdict(first, {"A": 0.008}, sets=c.FIRST_BUILD_SETS)
    assert v["passed"] and v["set_ok"] == {"nominal": True, "wide": False, "slow": True} and v["next_set"] is None
    w = c.coupon_verdict(dict(first, A=2.62), sets=c.FIRST_BUILD_SETS)
    assert not w["passed"] and w["next_set"] == "slow"
    assert not c.coupon_verdict(dict(first, A=2.62, C=2.60), sets=c.FIRST_BUILD_SETS)["next_set"]
