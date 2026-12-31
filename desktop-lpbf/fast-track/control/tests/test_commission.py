"""Commissioning routines on the simulated machine."""
import random

from ftctl import commission


def ready(rig):
    r = rig()
    r.sup.connect()
    r.sup.startup()
    return r


def test_focus_ladder_first_light(rig):
    r = ready(rig)
    e0 = r.w.energy_in_plate_J
    out = commission.focus_ladder(r.sup)
    mo = r.cfg.motion
    # audit 3 F3: 8 mm either side of the powder plane in 1 mm steps, as far as the piston reaches (+4 mm here)
    top = int(mo.piston_travel_mm - mo.piston_build_start_mm)
    assert [o["dz_mm"] for o in out] == [float(z) for z in range(-8, top + 1)] and 0 < top < 8
    assert len({o["y_mm"] for o in out}) == len(out)                           # one line a height, none overlaid
    assert all(o["P_W"] == 50.0 for o in out)
    assert all(abs(o["energy_J"] - 50.0 * 5.0 / 500.0) < 0.05 for o in out)    # 50 W x 10 ms per 5 mm line
    assert r.w.energy_in_plate_J > e0
    assert abs(r.m.piston.position() - r.cfg.motion.piston_build_start_mm) < 1e-6


def test_focus_ladder_takes_given_heights(rig):
    r = ready(rig)
    out = commission.focus_ladder(r.sup, dz_mm=(-6, -4, -2, 0, 2, 4))
    assert [o["dz_mm"] for o in out] == [-6.0, -4.0, -2.0, 0.0, 2.0, 4.0]


def test_fit_focus_finds_the_focus_and_marks_pass_or_fail():
    """audit 3 F3: widths that follow a 76 um spot with a 3.88 mm Rayleigh range, read with a few um of error."""
    rnd = random.Random(3)
    z = [float(k) for k in range(-8, 5)]

    def widths(z0, noise_um=3.0):
        return [76.0 * (1 + ((k - z0) / 3.88) ** 2) ** 0.5 + rnd.uniform(-noise_um, noise_um) for k in z]

    good = commission.fit_focus(z, widths(0.4))
    assert good["ok"] and abs(good["focus_mm"] - 0.4) < 0.5 and good["why"] == ""
    assert abs(good["waist_um"] - 76.0) < 8.0 and abs(good["rayleigh_mm"] - 3.88) < 0.6
    off = commission.fit_focus(z, widths(2.6))
    assert not off["ok"] and off["inside"] and abs(off["focus_mm"] - 2.6) < 0.5 and "head down" in off["why"]
    low = commission.fit_focus(z, widths(-3.0))
    assert not low["ok"] and abs(low["focus_mm"] + 3.0) < 0.5 and "head up" in low["why"]
    out = commission.fit_focus(z, widths(9.0, noise_um=0.0))
    assert not out["ok"] and not out["inside"]
    # the old ladder (-1 to +1 mm) is refused: its five lines differ by 3 % from end to end
    try:
        commission.fit_focus([-1.0, -0.5, 0.0, 0.5, 1.0], [76.0, 76.2, 76.0, 76.3, 78.4])
        raise AssertionError("a 2 mm ladder was accepted")
    except ValueError as e:
        assert "4 mm" in str(e)


def test_hot_piston_stall_margin(rig):
    r = ready(rig)
    res = commission.hot_piston_test(r.sup)
    assert res["strokes"] == 10 and res["spread_stroke_s"] < 0.1
    # load 23 N against 100 N: moves at 25 % current, stalls at 20 %
    assert res["lowest_current_that_moved"] == 0.25
    assert res["drag_upper_bound_N"] == 25.0 and res["margin"] == 4.0
    assert r.m.piston.run_current == 1.0


def test_dose_spread_cv(rig):
    r = ready(rig)
    rng = random.Random(3)
    res = commission.dose_spread_test(r.sup, lambda k: rng.gauss(0.095, 0.095 * 0.08))
    assert res["cycles"] == 20 and res["passed"] and res["cv"] < 0.15


def test_chain_proof_each_device_alone(rig):
    r = ready(rig)
    w = r.w
    attr = {"estop": "estop_ok", "key": "key_on", "lid": "lid_closed", "beam_tube": "tube_closed"}
    out = commission.chain_proof_test(r.sup, operate=lambda dev, opened: setattr(w, attr[dev], not opened))
    assert [o["opened_chain"] for o in out] == [True] * 4
    assert w.g9se


def test_the_chain_proof_test_switches_the_heaters_off_first(rig):
    """It opens the lid on purpose. Run after start-up, the plate was heating at its setpoint with the lid open (the
    Dec 31 check of the Dec 26 audit's C-38, audit-dec26/recheck/c38-fable-check.md on PR 294's branch). The heaters
    go off before the first device is opened, and stay off."""
    r = ready(rig)
    w = r.w
    assert r.sup.heating and r.m.io.out["HEAT_EN"]
    attr = {"estop": "estop_ok", "key": "key_on", "lid": "lid_closed", "beam_tube": "tube_closed"}
    seen = {}

    def operate(dev, opened):
        if opened and not seen:
            seen.update(heat_en=r.m.io.out["HEAT_EN"], plate=r.m.plate.running, block=r.m.block.running)
        setattr(w, attr[dev], not opened)
    out = commission.chain_proof_test(r.sup, operate=operate)
    assert [o["opened_chain"] for o in out] == [True] * 4
    assert seen == dict(heat_en=False, plate=False, block=False)          # off before the first device was opened
    assert not r.sup.heating and not r.m.io.out["HEAT_EN"]                 # and still off afterwards
    assert any(e["code"] == "PROOF_HEAT_OFF" for e in r.log.events)
