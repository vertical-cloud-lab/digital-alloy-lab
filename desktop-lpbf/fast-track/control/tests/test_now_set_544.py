"""FT-1 under the $35,000 cap (issue 544; issue 490's follow-up): the BYU-built screw piston on a step/direction
controller (hw/stepdir.py) and the used Zaber X-LSM150A with no encoder (the drift check on its home sensor, a capped
run current, 26 mm/s), and Config.now_set(), the machine as bought now."""
import json
import re

import pytest

from ftctl.clock import SimClock
from ftctl.config import Config
from ftctl.hw.stepdir import FakeController, FakeLink, StepDirAxis, parse_status
from ftctl.hw.zaber import ZaberAxis
from ftctl.stroke import StrokeWatch


# ------------------------------------------------------------------ the screw piston's protocol, against its model
def piston(load_N=23.0, **kw):
    cfg = Config().screw
    for k, v in kw.items():
        setattr(cfg, k, v)
    clk = SimClock()
    fc = FakeController(cfg, clk.now, load_N=load_N)

    def sleep(dt):
        clk.sleep(dt)
        fc._update(clk.now())

    return StepDirAxis(FakeLink(fc), cfg, sleep=sleep), fc, sleep


def run_until_idle(ax, sleep, limit_s=120.0):
    t = 0.0
    lags = []
    while ax.busy():
        e = ax.following_error_um()
        if e is not None:
            lags.append(abs(e))
        sleep(0.05)
        t += 0.05
        assert t < limit_s, "never finished"
    return lags


def test_screw_piston_homes_then_moves_to_the_pulse():
    ax, fc, sleep = piston()
    assert ax.flags() == {"WR"}                       # not homed after power-up
    with pytest.raises(RuntimeError, match="not homed"):
        ax.move_abs(5.0)
    ax.home(wait=False)
    run_until_idle(ax, sleep)
    assert ax.flags() == set() and ax.position() == 0.0
    # the switch trips somewhere in the band it repeats to (0.10 mm by its spec sheet; PR 689: the model drew +-1 um)
    assert abs(fc.true_um) <= 0.5 * fc.cfg.home_repeat_um and fc.zero_um == fc.true_um
    z0 = fc.zero_um
    ax.move_abs(15.5, 5.0)
    lags = run_until_idle(ax, sleep)
    assert ax.position() == pytest.approx(15.5)
    assert abs(fc.true_um - z0 - 15500.0) < 2.0
    assert 0.8 < max(lags) < 2.0                      # 23 N on a 20 N/um drive: about 1.2 um behind while moving
    assert abs(ax.following_error_um()) < 1.5         # and back on the pulses at rest


def test_screw_piston_soft_limits_and_speed_cap():
    ax, fc, sleep = piston()
    ax.home(wait=False)
    run_until_idle(ax, sleep)
    ax.move_abs(99.0, speed=500.0)                    # over the travel and over vmax: both capped
    run_until_idle(ax, sleep)
    assert ax.position() == pytest.approx(Config().screw.travel_mm)
    assert fc.move is None and not fc.ot


def test_screw_piston_alarm_latches_and_clears():
    ax, fc, sleep = piston()
    ax.home(wait=False)
    run_until_idle(ax, sleep)
    fc.stall_next = True                              # the screw jams half way: the CL42T can't correct it
    ax.move_abs(10.0, 5.0)
    run_until_idle(ax, sleep)
    assert "FA" in ax.flags() and ax.position() == pytest.approx(5.0, abs=0.01)
    assert "CL42T" in ax.describe_flags(["FA"])
    with pytest.raises(RuntimeError, match="alarm latched"):
        ax.move_abs(4.0)
    assert "FA" in ax.clear_flags()
    assert "FA" not in ax.flags()
    ax.move_abs(4.0)
    run_until_idle(ax, sleep)
    assert ax.position() == pytest.approx(4.0)


def test_screw_piston_over_travel_switch():
    ax, fc, sleep = piston()
    ax.home(wait=False)
    run_until_idle(ax, sleep)
    fc.top_um = 12_000.0                              # a switch set too low (or the platen lifted): it trips at 12 mm
    ax.move_abs(15.0, 5.0)
    run_until_idle(ax, sleep)
    assert "FE" in ax.flags() and ax.position() < 12.3      # the model steps 50 ms; the firmware checks each pulse


def test_screw_piston_watchdog_stops_a_move_when_the_pc_goes_quiet():
    ax, fc, sleep = piston()
    ax.home(wait=False)
    run_until_idle(ax, sleep)
    ax.move_abs(18.0, 1.0)                            # 18 s at 1 mm/s
    for _ in range(60):                               # 3 s with no request
        sleep(0.05)
    assert fc.move is None and fc.err == 3
    assert "FW" in ax.flags() and ax.position() < 5.0


def test_screw_piston_status_line_is_checked():
    assert parse_status("S 10 10 0 1 0 0 0 1 20 1 0")["scale"] == 20
    for bad in ("", "OK", "S 1 2 3", "X 10 10 0 1 0 0 0 1 20 1 0"):
        with pytest.raises(ValueError):
            parse_status(bad)


def test_scale_limits_in_um():
    w = StrokeWatch(Config().stroke)
    lim = (4.0, 10.0)
    assert w.judge("piston", "step", 1.2, 20.0, lim)[0] == "ok"
    level, load, text = w.judge("piston", "step", -5.0, 20.0, lim)
    assert level == "warn" and load == pytest.approx(0.5) and "behind the pulses" in text
    assert w.judge("piston", "step", 10.5, 20.0, lim)[0] == "stop"
    assert w.judge("piston", "step", 3.0, 6.096)[0] == "warn"     # a Zaber stage keeps its load angle


# ------------------------------------------------------------------ the X-LSM150A's Zaber side, on a stand-in
class _Settings:
    def __init__(self):
        self.v = {"driver.current.run": 25.0, "limit.home.preset": 0.0}
        self.writes = []

    def get(self, key, unit=None):
        return self.v[key]

    def get_default(self, key, unit=None):
        return {"driver.current.run": 25.0}[key]           # the factory default

    def set(self, key, value, unit=None):
        self.v[key] = value
        self.writes.append(key)


class _ZAxis:
    def __init__(self, pos_um=0.0, refuse=False):
        self.settings = _Settings()
        self.pos_um = pos_um
        self.refuse = refuse
        self.commands = []

    def generic_command(self, cmd):
        if self.refuse:
            raise RuntimeError("RJ BADCOMMAND")
        self.commands.append(cmd)

    def get_position(self, unit=None):
        return self.pos_um


def test_x_lsm150a_drift_cap_and_old_firmware():
    pytest.importorskip("zaber_motion")
    zax = _ZAxis(pos_um=36.6)
    ax = ZaberAxis(zax, "recoater", 26.0, 260.0, model="X-LSM150A")
    assert ax.full_step_um == pytest.approx(3.048)
    assert ax.seek_home_sensor() and zax.commands == ["tools gotolimit home neg 1 0"]
    assert ax.drift_um() == pytest.approx(36.6)       # 12 full steps lost since the last home
    ax.cap(0.6, 40.0)
    assert zax.settings.v["driver.current.run"] == pytest.approx(15.0) and ax.vmax == 26.0
    assert "maxspeed" in zax.settings.writes
    assert not ZaberAxis(_ZAxis(refuse=True), "recoater", 26.0, 260.0, model="X-LSM150A").seek_home_sensor()
    # the next run's cap starts from the factory default, not from the last run's capped value (issue 490 review)
    again = ZaberAxis(zax, "recoater", 26.0, 260.0, model="X-LSM150A")
    again.cap(0.6, 40.0)
    assert zax.settings.v["driver.current.run"] == pytest.approx(15.0)


# ------------------------------------------------------------------ the supervisor on the now set
def test_now_set_is_the_caps_machine():
    c = Config().now_set()
    assert (c.stages.piston, c.stages.recoater) == ("screw", "X-LSM150A")
    assert c.motion.spread_speed == 26.0 and not c.camera and not c.spread.enabled and not c.recorder.fitted
    assert c.cooling.chiller and not c.cooling.water_loop and not c.cooling.room_sensor
    assert not c.contacts.monitored and not c.ups.fitted
    d = Config().now_set().for_bed("t3")                 # a bed change keeps the stages
    assert d.stages.piston == "screw"


def test_build_on_the_now_set(rig):
    r = rig(Config().now_set())
    s = r.run(12)
    assert s["result"] == "complete" and s["layers_done"] == 12, s["fault"]
    assert s["strokes"]["piston:step"]["n"] == 12 and s["strokes"]["piston:step"]["max_um"] < 4.0
    assert "recoater:spread" not in s["strokes"]          # no encoder: no stroke reading on the recoater
    assert s["recoater_drift_um"]["n"] == 2 and s["recoater_drift_um"]["max_abs"] < 5.0   # layers 5 and 10
    assert r.m.recoater.run_current == pytest.approx(0.6) and r.m.recoater.vmax == 26.0
    rows = {x["layer"]: x for x in r.log.layers}
    assert "recoater_drift_um" in rows[5] and "recoater_drift_um" not in rows[4]
    assert all(x["piston_err_um"] < 4.0 for x in r.log.layers)
    codes = [e["code"] for e in r.log.events]
    assert "RECOATER_CAP" in codes and codes.count("REHOME") == 2


def test_spread_faster_than_the_stage_runs_at_its_top_speed(rig):
    cfg = Config().now_set()
    cfg.motion.spread_speed = 40.0                    # the powder studies' speed: the stage gives 26 mm/s
    r = rig(cfg)
    s = r.run(4)
    assert s["result"] == "complete", s["fault"]


def test_a_slip_is_found_at_the_next_drift_check(rig):
    r = rig(Config().now_set())
    r.w.on_layer(3, lambda w: setattr(w.axes["recoater"], "slip_next_um", 61.0))    # 20 full steps
    s = r.run(8)
    r.assert_safe()
    assert s["fault"]["code"] == "STROKE_LOAD" and s["layers_done"] == 5
    lost = float(re.search(r"lost \+([\d.]+) um", s["fault"]["message"]).group(1))
    assert abs(lost - 61.0) <= 3.0 and "look at the bed" in s["fault"]["message"]     # the sensor repeats to 3 um


def test_a_small_slip_is_a_warning(rig):
    r = rig(Config().now_set())
    r.w.on_layer(2, lambda w: setattr(w.axes["recoater"], "bump_next_N", 12.0))      # over the capped 15 N: slips
    s = r.run(6)
    assert s["result"] == "complete", s["fault"]
    # one electrical cycle (12.2 um), read to within the sensor's 3 um: a warning however the noise falls
    assert "RECOATER_DRIFT" in s["warnings"] and s["recoater_drift_um"]["max_abs"] >= 9.0


def test_a_binding_screw_piston_is_stroke_load(rig):
    r = rig(Config().now_set())
    r.w.on_layer(3, lambda w: setattr(w.axes["piston"], "load_N", 220.0))
    s = r.run(8)
    r.assert_safe()
    assert s["fault"]["code"] == "STROKE_LOAD"
    assert "behind the pulses" in s["fault"]["message"]


def test_the_drivers_alarm_is_a_stage_fault(rig):
    r = rig(Config().now_set())
    r.w.on_layer(2, lambda w: setattr(w.axes["piston"], "stall_next", True))
    s = r.run(6)
    r.assert_safe()
    assert s["fault"]["code"] == "STAGE_FAULT" and "CL42T" in s["fault"]["message"]


def test_a_held_slip_is_read_again_before_the_resumes_home(rig):
    cfg = Config().now_set()
    cfg.hold.enabled = True
    r = rig(cfg)

    def slip(w):
        w.axes["recoater"].slip_next_um = 61.0
        w.at(w.clock.now() + 60.0, lambda w2: r.sup.request_resume())

    r.w.on_layer(3, slip)
    s = r.run(8, finish=False)
    assert s["result"] == "complete" and s["layers_done"] == 8, s["fault"]
    assert [h["code"] for h in s["holds"]] == ["STROKE_LOAD"]
    reh = [e for e in r.log.events if e["code"] == "REHOME"]
    assert "resume" in json.dumps(reh[1]) and abs(reh[1]["data"]["drift_um"] - 61.0) < 3.0
    assert s["recoater_drift_um"]["n"] == 2           # layer 5's and the resume's: the redone layer starts homed


def test_cli_simulates_the_now_set(tmp_path, capsys):
    from ftctl.__main__ import main
    out = str(tmp_path)
    rc = main(["simulate", "--now", "--layers", "7", "--program", "synthetic", "--out", out, "--name", "n1",
               "--fault", "recoater_slip@layer2"])
    text = capsys.readouterr().out
    assert "the $35,000 cap's FT-1" in text
    # the slip on layer 2 is found at the drift check after layer 4 (issue 490 review: this passed on any failure)
    summary = json.loads(text[text.index("\n{") + 1:])
    assert rc == 2 and summary["fault"]["code"] == "STROKE_LOAD" and summary["layers_done"] == 5


def test_the_chillers_set_point_against_a_humid_room(rig):
    cfg = Config().now_set()
    cfg.cooling.room_sensor = True                    # the SHT45 fitted (a later line)
    r = rig(cfg)
    r.w.room_rh_pct = 95.0                            # dew point a little under the room: within 2 K of 22 C
    r.w.room_C = 22.5
    s = r.run(3)
    r.assert_safe()
    assert s["fault"]["code"] == "DEW_POINT" and "the chiller's set point at 22.0 C" in s["fault"]["message"]


def test_no_room_sensor_on_the_now_set_is_a_warning(rig):
    r = rig(Config().now_set())
    r.w.room_rh_pct = 99.0
    s = r.run(2)
    assert s["result"] == "complete" and "DEW_POINT_UNCHECKED" in s["warnings"]


def test_pi_node_without_the_input_module_reads_water_and_lid_on_gpio():
    pytest.importorskip("gpiozero")
    from gpiozero.pins.mock import MockFactory
    from ftctl.hw.pinode import PiIoNode, main
    f = MockFactory()
    node = PiIoNode(pin_factory=f, tc_reader=lambda ch: 25.0, volt_reader=lambda ch: 1.0, legacy_inputs=True)
    try:
        f.pin(2).drive_low()                          # the opto board pulls the pin low with 24 V present
        f.pin(3).drive_high()
        assert node.get("WATER_OK") is True and node.get("LID_CLOSED") is False
        assert node.get("DI_OK") is False and node.get("ESTOP_OK") is False   # no module: nothing to name contacts
    finally:
        node.close()
    with pytest.raises(ValueError, match="SHT45"):
        PiIoNode(pin_factory=MockFactory(), tc_reader=lambda ch: 25.0, volt_reader=lambda ch: 1.0,
                 room_reader=lambda: (21.0, 40.0), legacy_inputs=True)
    with pytest.raises(SystemExit):                   # --no-di without --no-sht45 is refused before any hardware
        main(["--no-di"])
