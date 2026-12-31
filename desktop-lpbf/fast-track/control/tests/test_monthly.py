"""The monthly checks (issue 490; reliability/maintenance-plan.md "Monthly") on the simulated machine."""
import json
import math

from ftctl import commission


def ready(rig):
    r = rig()
    r.sup.connect()
    r.sup.startup()
    return r


ATTR = {"estop": "estop_ok", "key": "key_on", "lid": "lid_closed", "beam_tube": "tube_closed", "water": "water_ok"}


def test_laser_power_against_calibration_and_last_month(rig):
    r = ready(rig)
    rows = commission.laser_power_check(r.sup, lambda P: 0.97 * P, fire_s=5.0, history={200.0: 198.0})
    assert [x["P_W"] for x in rows] == [100.0, 200.0, 350.0] and all(x["in_band"] for x in rows)
    assert rows[1]["drift"] == round(194.0 / 198.0 - 1, 3) and all(x["passed"] for x in rows)
    faded = commission.laser_power_check(r.sup, lambda P: 0.75 * P, powers_W=(200.0,), fire_s=2.0)
    assert not faded[0]["passed"]                       # 150 W for 200: the source is fading (L1)
    assert r.w.energy_in_plate_J > 0


def test_room_o2_bump(rig):
    r = ready(rig)
    res = commission.room_o2_bump_test(r.sup, lambda on: setattr(r.w, "room_o2_pct", 17.5 if on else 20.9))
    assert res["passed"] and res["lowest_pct"] == 17.5 and res["alarm_s"] is not None
    dead = commission.room_o2_bump_test(r.sup, lambda on: None, timeout=10.0)   # a sensor that doesn't respond
    assert not dead["passed"] and dead["alarm_s"] is None


def test_interlocks_with_their_monitor_inputs(rig):
    r = ready(rig)
    w = r.w
    rows = commission.interlock_monitor_check(r.sup, lambda dev, opened: setattr(w, ATTR[dev], not opened))
    assert [x["device"] for x in rows] == ["estop", "key", "lid", "beam_tube", "water"]
    assert all(x["passed"] for x in rows), rows
    assert rows[-1]["k6_nc_closed"] is True and w.g9se
    # a monitor input stuck closed (a short on its wire): opening the lid isn't seen, so only the lid's row fails
    w.monitor_stuck["LID_CLOSED"] = True
    rows = commission.interlock_monitor_check(r.sup, lambda dev, opened: setattr(w, ATTR[dev], not opened),
                                              devices=("lid", "key"))
    assert rows[0]["opened_chain"] and not rows[0]["named"] and not rows[0]["passed"]
    assert rows[1]["passed"]
    # stuck open (a broken wire) reads open before the test too: it fails, and doesn't pass as "seen" (issue 490 review)
    w.monitor_stuck["LID_CLOSED"] = False
    rows = commission.interlock_monitor_check(r.sup, lambda dev, opened: setattr(w, ATTR[dev], not opened),
                                              devices=("lid",))
    assert rows[0]["opened_chain"] and not rows[0]["closed_before"] and not rows[0]["passed"]
    # the input module not answering: every input reads open, so nothing is named
    del w.monitor_stuck["LID_CLOSED"]
    w.di_ok = False
    rows = commission.interlock_monitor_check(r.sup, lambda dev, opened: setattr(w, ATTR[dev], not opened),
                                              devices=("key",), timeout=5.0)
    assert not rows[0]["di_ok"] and not rows[0]["passed"]


def test_the_monthly_interlock_check_switches_the_heaters_off_first(rig):
    """It opens the lid on purpose. Run after start-up, the plate was heating at its setpoint with the lid open (the
    Dec 31 check of the Dec 26 audit's C-38 found the same in the daily proof test). The heaters go off before the
    first device is opened, and stay off."""
    r = ready(rig)
    w = r.w
    assert r.sup.heating and r.m.io.out["HEAT_EN"]
    seen = {}

    def operate(dev, opened):
        if dev == "lid" and opened:
            seen.update(heat_en=r.m.io.out["HEAT_EN"], plate=r.m.plate.running, block=r.m.block.running)
        setattr(w, ATTR[dev], not opened)
    rows = commission.interlock_monitor_check(r.sup, operate, devices=("estop", "lid"))
    assert all(x["passed"] for x in rows), rows
    assert seen == dict(heat_en=False, plate=False, block=False)          # off before the lid was opened
    assert not r.sup.heating and not r.m.io.out["HEAT_EN"]                # and still off afterwards
    assert any(e["code"] == "MONTHLY_HEAT_OFF" for e in r.log.events)


def test_leak_test_logs_the_decay(rig):
    r = ready(rig)
    state = {"p": 0.0, "t": r.clock.now()}

    def gauge(tau_s):
        def read():
            now = r.clock.now()
            dt, state["t"] = now - state["t"], now
            if r.sup.outputs.get("ARGON"):
                state["p"] += 1.0 * dt                        # fills at 1 mbar/s
            else:
                state["p"] *= math.exp(-dt / tau_s)
            return state["p"]
        return read

    good = commission.leak_test(r.sup, gauge(1800.0))
    assert good["passed"] and good["start_mbar"] >= 10.0 and 2.5 < good["decay_mbar"] < 3.5
    assert len(good["trace"]) == 61 and not r.sup.outputs["ARGON"]
    state["p"] = 0.0
    worse = commission.leak_test(r.sup, gauge(700.0), first_decay_mbar=good["decay_mbar"])
    assert not worse["passed"] and worse["decay_mbar"] > 1.5 * good["decay_mbar"]


def test_thermocouples_against_a_reference(rig):
    r = ready(rig)
    s = r.sup.poll()
    rows = commission.thermocouple_check(r.sup, lambda ch: s[ch] + 1.0)
    assert all(x["passed"] for x in rows)
    rows = commission.thermocouple_check(r.sup, lambda ch: s[ch] + (4.0 if ch == "window" else 0.0))
    assert [x["channel"] for x in rows if not x["passed"]] == ["window"]
    assert commission.tc_tolerance_C(200.0) == 2.5 and commission.tc_tolerance_C(400.0) == 3.0


def test_monthly_record(rig, tmp_path):
    r = ready(rig)
    w = r.w
    rec = commission.monthly_checks(
        r.sup, tmp_path, "2027-01-15",
        power=dict(read_W=lambda P: 0.98 * P, fire_s=2.0),
        room_o2=dict(apply_gas=lambda on: setattr(w, "room_o2_pct", 17.5 if on else 20.9)),
        interlocks=dict(operate=lambda dev, opened: setattr(w, ATTR[dev], not opened)),
        thermocouples=dict(reference=lambda ch: r.sup.snap[ch]),
        heater_leads=dict(ok=True, note="plate heater's lead re-tied at the gland"))
    assert rec["passed"] and rec["skipped"] == ["leak"] and rec["failed"] == []
    on_disk = json.loads((tmp_path / "monthly-2027-01-15.json").read_text())
    assert on_disk["downtime_row"]["cause_id"] == "X3" and set(on_disk["checks"]) == {
        "power", "room_o2", "interlocks", "thermocouples", "heater_leads"}
    assert on_disk["checks"]["heater_leads"]["note"].startswith("plate heater")


def test_monthly_heater_leads_by_eye(rig, tmp_path):
    """The maintenance plan's monthly P2 line: a person's look at the heater leads goes in the record, and a frayed lead
    fails the month; with no look recorded it's listed as skipped, never as passed."""
    r = ready(rig)
    rec = commission.monthly_checks(r.sup, tmp_path, "2027-02-15",
                                    heater_leads=dict(ok=False, note="block heater's insulation cracked at the clamp"))
    assert not rec["passed"] and rec["failed"] == ["heater_leads"]
    assert "heater_leads" in rec["downtime_row"]["notes"]
    rec = commission.monthly_checks(r.sup, tmp_path, "2027-03-15")
    assert "heater_leads" in rec["skipped"] and "heater_leads" not in rec["checks"]
