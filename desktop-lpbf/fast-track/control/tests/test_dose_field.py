"""#363: the hopper's pulsed, braked vibrator (#355) and the per-state scan-field limit (#357's note for #356). #413: the
Ø40's parked dosing (pulse with the hopper parked, brake, wait for the heap to choke, stroke with the vibrator off) and
the bench calibration of the dose against the pulse length."""
import dataclasses
import math

import numpy as np
import pytest

from ftctl import field as F
from ftctl.config import CHOKE_S, DOSE_S, FIELDS, PARKS, Config, scan_field
from ftctl.scanprog import ScanProgram, synthetic
from ftctl.states import S


def record_vibrator(r):
    """(t_on, t_off) of every vibrator pulse, and the times the recoater's moves started."""
    ev, starts = [], []
    io_set, mv = r.m.io.set, r.m.recoater.move_abs

    def set_(name, on):
        if name == "VIBRATOR" and bool(on) != r.m.io.out["VIBRATOR"]:
            ev.append((r.clock.now(), bool(on)))
        io_set(name, on)

    def move_abs(*a, **k):
        starts.append(r.clock.now())
        return mv(*a, **k)

    r.m.io.set, r.m.recoater.move_abs = set_, move_abs
    pulses = lambda: [(a[0], b[0]) for a, b in zip(ev[::2], ev[1::2])]  # noqa: E731
    return pulses, starts


def test_each_spread_pulses_and_brakes_the_vibrator(rig):
    r = rig()
    pulses, starts = record_vibrator(r)
    r.run(3, finish=False)
    p = pulses()
    assert len(p) == 3                                         # one pulse a layer, and off after each
    mo = r.cfg.motion
    for t_on, t_off in p:
        assert abs((t_off - t_on) - mo.dose_s) < 1e-3          # the brake wakes the wait: not rounded up to a poll
        # the stage started dose_lead_s after the vibrator, and was still moving when the brake came
        st = min(t for t in starts if t >= t_on)
        assert abs((st - t_on) - mo.dose_lead_s) < 1e-3
        assert t_off < st + abs(mo.stage_x(mo.park_right_x) - mo.stage_x(mo.park_left_x)) / mo.spread_speed
    assert not r.m.io.out["VIBRATOR"]
    assert [round(row["vibrator_s"], 3) for row in r.log.layers] == [mo.dose_s] * 3


def test_dose_none_keeps_it_on_for_the_whole_stroke(rig):
    cfg = Config()
    cfg.motion.dose_s = None
    r = rig(cfg)
    pulses, _ = record_vibrator(r)
    r.run(2, finish=False)
    mo = cfg.motion
    stroke = abs(mo.stage_x(mo.park_right_x) - mo.stage_x(mo.park_left_x)) / mo.spread_speed
    assert all(t_off - t_on > stroke for t_on, t_off in pulses())


def test_a_pulse_shorter_than_the_lead_brakes_before_the_stage_starts(rig):
    cfg = Config()
    cfg.motion.dose_s = 0.02
    r = rig(cfg)
    pulses, starts = record_vibrator(r)
    r.run(1, finish=False)
    (t_on, t_off), = pulses()
    assert abs((t_off - t_on) - 0.02) < 1e-3
    assert t_off < min(t for t in starts if t >= t_on)


def test_a_stall_mid_spread_leaves_the_vibrator_off(rig):
    cfg = Config()
    cfg.motion.dose_s = None                                   # on for the stroke, so the fault comes while it is on
    r = rig(cfg)
    move, n = r.sup.move, []

    def stall_second_spread(ax, target, *a, **k):              # the recoater stalls half way through layer 1's spread
        if ax is r.m.recoater and r.sup.sm.state == S.SPREAD:
            n.append(1)
            if len(n) == 2:
                r.w.axes["recoater"].stall_next = True
        return move(ax, target, *a, **k)

    r.sup.move = stall_second_spread
    s = r.run(3)
    assert s["result"] == "fault" and s["fault"]["code"] == "STAGE_FAULT"
    assert [row["complete"] for row in r.log.layers] == [1.0, 0.0]   # layer 1 stopped in its spread, logged incomplete
    r.assert_safe()                                            # among the rest: the vibrator is off


def test_dose_per_bed():
    assert set(DOSE_S) == set(PARKS) == set(CHOKE_S)
    assert DOSE_S["t3"] == 0.15                                # powder-deposit.md section 8: 0.60 g, 2.0x a layer
    assert CHOKE_S["t3"] is None                               # the T3 keeps #355's moving pulse
    for bed in PARKS:
        assert Config().for_bed(bed).motion.dose_s == DOSE_S[bed]
        assert Config().for_bed(bed).motion.choke_s == CHOKE_S[bed]
    for bed in ("d40", "d25"):                                 # #413: the re-cut Ø40 hopper doses parked
        assert CHOKE_S[bed] > 0 and 0 < DOSE_S[bed] <= 0.2
    v = Config().for_state("FT-1V").motion
    assert v.dose_s == DOSE_S["d40"] and v.choke_s == CHOKE_S["d40"]


@pytest.mark.parametrize("state, bed", [("FT-1", "d40"), ("FT-1", "d25"), ("FT-1V", None)])
def test_the_d40_hopper_doses_parked_and_strokes_with_the_vibrator_off(rig, state, bed):
    cfg = Config().for_state(state, bed)
    mo = cfg.motion
    r = rig(cfg, prog=synthetic(3, size=10.0))                 # a 10 mm square: inside the Ø25 bed's field too
    pulses, starts = record_vibrator(r)
    s = r.run(3, finish=False)
    assert s["result"] == "complete", s.get("fault")
    p = pulses()
    assert len(p) == 3
    for t_on, t_off in p:
        assert abs((t_off - t_on) - mo.dose_s) < 1e-3          # the pulse, braked
        st = min(t for t in starts if t >= t_on)               # the stroke: at least choke_s after the brake (the
        assert -1e-6 <= (st - t_off) - mo.choke_s < cfg.poll_s + 1e-6   # wait ends on its next poll), vibrator off
    assert [round(row["vibrator_s"], 3) for row in r.log.layers] == [mo.dose_s] * 3
    assert not r.m.io.out["VIBRATOR"]


def test_a_parked_dose_never_strokes_with_the_vibrator_on(rig):
    r = rig(Config().for_bed("d40"))
    r.sup.after = lambda dt, fn: None                          # the brake is lost
    starts = []
    mv = r.m.recoater.move_abs
    r.m.recoater.move_abs = lambda *a, **k: (starts.append(r.sup.sm.state), mv(*a, **k))[1]
    s = r.run(2)
    assert s["result"] == "fault" and s["fault"]["code"] == "INTERNAL_ERROR"
    assert S.SPREAD not in starts                              # the hopper never left the park with the motor on
    r.assert_safe()


def test_dose_calibration_finds_the_pulse(rig):
    from ftctl import commission
    r = rig(Config().for_bed("d40"))
    r.sup.connect()
    r.sup.startup()
    layer = commission.layer_mass_g()
    assert abs(layer - 0.050) < 5e-4                           # Ø39.8, 30 um, 0.5 packing, AlSi10Mg
    assert abs(commission.layer_mass_g(rho_kg_m3=7900) / layer - 7900 / 2680) < 1e-9
    seen = []

    def weigh(p, k):                                           # a lot that doses 5 mg + 0.8 g/s of pulse, +-1 mg
        seen.append((p, round(r.sup.cfg.motion.dose_s, 3)))
        return 0.005 + 0.8 * p + 0.001 * (k - 1)

    res = commission.dose_calibration(r.sup, weigh, layer)
    assert all(p == d for p, d in seen)                        # each stroke ran at the pulse it was weighed for
    assert abs(res["fit"]["b_g_per_s"] - 0.8) < 1e-3 and abs(res["fit"]["a_g"] - 0.005) < 1e-3
    assert abs(res["pulse_for_target_s"] - (2 * layer - 0.005) / 0.8) < 2e-3
    assert res["runs_free"] is False
    on = {row["pulse_s"]: row["vibrator_on_s"] for row in res["rows"]}
    assert on[0.0] == 0.0 and abs(on[0.11] - 0.11) < 1e-3
    assert r.sup.cfg.motion.dose_s == DOSE_S["d40"]            # put back


def test_dose_calibration_finds_a_short_pulse_on_a_curve_that_flattens(rig):
    """a lot that pours fast while the vibrator runs and arches when it stops: most of the dose in the first few
    hundredths of a second, then it flattens"""
    from ftctl import commission
    r = rig(Config().for_bed("d40"))
    r.sup.connect()
    r.sup.startup()
    layer = commission.layer_mass_g(rho_kg_m3=7900)
    res = commission.dose_calibration(r.sup, lambda p, k: 0.43 * (1 - math.exp(-p / 0.04)), layer, repeats=1)
    true = -0.04 * math.log(1 - 2 * layer / 0.43)
    assert 0.03 < res["pulse_for_target_s"] < 0.06 and abs(res["pulse_for_target_s"] - true) < 0.005
    assert res["runs_free"] is False


def test_dose_calibration_flags_a_lot_that_runs_free(rig):
    from ftctl import commission
    r = rig(Config().for_bed("d40"))
    r.sup.connect()
    r.sup.startup()
    res = commission.dose_calibration(r.sup, lambda p, k: 0.4 + 0.5 * p, commission.layer_mass_g(), repeats=2)
    assert res["runs_free"] is True and res["pulse_for_target_s"] is None   # the shutter (parts.csv M3s), not the pulse


def test_dose_calibration_flags_316l_at_the_re_cut_slit(rig):
    """#413's DEM: 316L pours through the 1.5 mm slit with the vibrator off until its heap chokes it, and the stroke
    drags out more: ~0.66 g a stroke at 0.11 s, and about as much with no pulse (4+ layers' worth of a 0.147 g layer)"""
    from ftctl import commission
    r = rig(Config().for_bed("d40"))
    r.sup.connect()
    r.sup.startup()
    layer = commission.layer_mass_g(rho_kg_m3=7900)
    res = commission.dose_calibration(r.sup, lambda p, k: 0.60 + 0.5 * p, layer, repeats=1)
    assert res["runs_free"] is True and res["pulse_for_target_s"] is None


def test_dose_test_uses_the_build_pulse(rig):
    from ftctl import commission
    r = rig()
    r.sup.connect()
    r.sup.startup()
    res = commission.dose_spread_test(r.sup, lambda k: 0.6, cycles=3)
    assert res["dose_s"] == 0.15 and abs(res["vibrator_on_s"] - 0.15) < 1e-3


# ------------------------------------------------------------------ the scan field
def test_every_field_holds_its_bed():
    for (state, bed), f in FIELDS.items():
        assert f.state == state and f.bed == bed
        if f.area is None:
            continue
        if f.area[0] == "circle":
            assert f.area[1] <= f.d_mm
        else:
            x0, x1, y0, y1 = f.area[1:]
            assert all(math.hypot(x - f.center[0], y - f.center[1]) <= f.d_mm / 2 for x in (x0, x1) for y in (y0, y1))
    t3 = scan_field("FT-1", "t3")
    assert t3.center == (0.0, 8.5) and t3.d_mm == 120.3
    assert scan_field("FT-1V").d_mm == 49.0 and scan_field("S2").area is None
    with pytest.raises(KeyError):
        scan_field("S1")


def test_config_carries_the_field_of_its_state_and_bed():
    assert Config().scan_field == scan_field("FT-1", "d40")
    assert Config().for_bed("t3").scan_field == scan_field("FT-1", "t3")
    assert Config().for_bed("d25").scan_field.area == ("circle", 24.8)
    v = Config().for_state("FT-1V")
    assert v.scan_field.d_mm == 49.0 and v.motion.recoater_travel_mm == 101.6
    assert Config().for_state("FT-0").scan_field.state == "FT-0"
    assert '"scan_field"' in Config().to_json()


def test_limits_are_in_the_machine_frame():
    f = scan_field("FT-1", "d40")
    # machine y 19.5 is field y 49.5 on the card (Scan.y_offset_mm -30): the check doesn't apply the offset
    segs = np.array([[0.0, 19.5, 0.0, -19.5], [0.0, 0.0, 0.0, 20.0], [np.nan, 0.0, 1.0, 1.0]])
    assert F.outside(f, segs).tolist() == [False, True, True]
    t3 = scan_field("FT-1", "t3")
    assert F.outside(t3, np.array([[-52.0, -14.0, 52.0, 31.0], [0.0, 0.0, 0.0, 32.0]])).tolist() == [False, True]


def shifted(prog: ScanProgram, dx: float, dy: float) -> ScanProgram:
    s = prog.segs.copy()
    s[:, [0, 2]] += dx
    s[:, [1, 3]] += dy
    return dataclasses.replace(prog, segs=s, source=prog.source + f" shifted ({dx}, {dy})")


def test_a_recipe_outside_the_field_stops_before_the_purge(rig):
    r = rig(prog=synthetic(5, size=50.0))                      # 50 mm square on the Ø40 bed
    s = r.run(5)
    assert s["result"] == "fault" and s["fault"]["code"] == "FIELD_LIMIT"
    assert S.PURGE.value not in s["states"]                    # nothing moved, heated or flowed
    assert not r.m.io.out["ARGON"] and not r.w.emission


def test_the_t3_blanks_pass_on_the_t3_bed_only(rig):
    prog = shifted(synthetic(3, size=10.0), 45.0, 25.0)        # a 10 mm square at the T3 rectangle's corner
    s = rig(Config().for_bed("t3"), prog=prog).run(3, finish=False)
    assert s["result"] == "complete", s.get("fault")
    s = rig(Config().for_bed("d40"), prog=prog).run(3, finish=False)
    assert s["result"] == "fault" and s["fault"]["code"] == "FIELD_LIMIT"


def test_each_layer_is_checked_again_as_released(rig):
    r = rig(prog=synthetic(4, size=10.0))
    release = r.sup.release

    def moved(k, layer):                                       # a change that moves a vector out, on layer 2
        new, extras = release(k, layer)
        if k == 2:
            new = dataclasses.replace(new, segs=new.segs + np.array([30.0, 0.0, 30.0, 0.0]))
        return new, extras

    r.sup.release = moved
    loads = []
    load = r.m.scan.load_layer
    r.m.scan.load_layer = lambda layer, laser: (loads.append(layer.index), load(layer, laser))[1]
    s = r.run(4)
    assert s["result"] == "fault" and s["fault"]["code"] == "FIELD_LIMIT"
    assert loads == [0, 1]                                     # layer 2 was never loaded
    r.assert_safe()
