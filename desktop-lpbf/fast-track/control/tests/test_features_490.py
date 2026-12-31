"""Issue 490's supervisor features on the simulated machine: the contact that opened the chain named, the cooling
loop's relay and pump, the dew point at arming, the stroke check, the spread check and the PicoScope."""
import math

import pytest

from ftctl.clock import SimClock
from ftctl.config import Config
from ftctl.hw.sim import SimRecorder, make_sim_machine
from ftctl.logger import BuildLog
from ftctl.supervisor import Supervisor


def run_with(rig, hook_layer, fn, n=5, cfg=None):
    r = rig(cfg)
    r.w.on_layer(hook_layer, fn)
    r.run(n, finish=False)
    return r


def fault_event(r):
    return [e for e in r.log.events if e["kind"] == "fault"][-1]


# ------------------------------------------------------------------------------------------------ the open contact
@pytest.mark.parametrize("attr,text", [("estop_ok", "the E-stop is pressed"), ("lid_closed", "the lid is open"),
                                       ("tube_closed", "the beam tube is off"), ("key_on", "the key is off")])
def test_the_open_device_is_named(rig, attr, text):
    r = run_with(rig, 2, lambda w: setattr(w, attr, False))
    r.assert_safe()
    assert r.summary["fault"]["code"] == "INTERLOCK_OPEN"
    assert text in r.summary["fault"]["message"]
    assert fault_event(r)["data"]["open"] == [text]


@pytest.mark.parametrize("fn,text", [
    (lambda w: setattr(w, "water_ok", False), "flow switch"),
    (lambda w: setattr(w, "leak", True), "the loop's pump is off"),          # the leak detector drops K7 too
    (lambda w: setattr(w, "tank_low", True), "low-level switch"),
    (lambda w: setattr(w, "loop_supply_C", 26.0), "26.0 C"),               # the loop SOLO's high alarm
    (lambda w: (setattr(w, "k6_welded", True), setattr(w, "water_ok", False)), "disagree"),
    # PR 675's wire list puts WATER_OK on GPIO 2, so the input module not answering no longer reads the cooling string
    # open (PR 510 had WATER_OK on the module): here the flow is lost too, with the module down, and the diagnosis
    # says it can't read K6's NC or the pump (test_unarmed_stops: the module down alone is a warning)
    (lambda w: (setattr(w, "di_ok", False), setattr(w, "water_ok", False)), "input module"),
])
def test_cooling_string_names_its_part(rig, fn, text):
    r = run_with(rig, 2, fn)
    r.assert_safe()
    assert r.summary["fault"]["code"] == "COOLING_FAULT"
    assert text in r.summary["fault"]["message"]


def test_cooling_relay_shorted_nc_refuses_to_arm(rig):
    r = rig()
    r.w.monitor_stuck["K6_RELEASED"] = True                  # K6's NC reads closed with the relay pulled in
    s = r.run(2, finish=False)
    r.assert_safe()
    assert s["fault"]["code"] == "COOLING_FAULT" and "disagree" in s["fault"]["message"]
    assert not [e for e in r.log.events if e["kind"] == "armed"]


def test_arm_prompt_names_the_open_contact_and_starts_the_pump(rig):
    r = rig()
    r.sup.connect()
    r.w.key_on = False
    r.w.pump_on = False
    t = r.clock.now()
    r.w.at(t + 30.0, lambda w: (setattr(w, "key_on", True), w.press_reset()))
    r.sup.arm()
    assert r.sup.armed
    prompts = {e["code"]: e["text"] for e in r.log.events if e["kind"] == "prompt"}
    assert "pump_start" in prompts and "the key is off" in prompts["safety_reset"]


# ------------------------------------------------------------------------------------------------ the dew point
def test_humid_room_refuses_to_arm(rig):
    r = rig()
    r.w.room_rh_pct, r.w.loop_supply_C = 85.0, 20.6          # dew point 19.4 C: 1.2 K under the supply
    s = r.run(2, finish=False)
    r.assert_safe()
    assert s["fault"]["code"] == "DEW_POINT" and "within 2 K" in s["fault"]["message"]
    assert not [e for e in r.log.events if e["kind"] == "armed"]


def test_dew_point_margin_just_enough(rig):
    r = rig()
    r.w.room_rh_pct, r.w.loop_supply_C = 80.0, 20.6          # dew point 18.4 C: 2.2 K
    s = r.run(2, finish=False)
    assert s["result"] == "complete"
    assert any(e["code"] == "DEW_POINT" and e["kind"] == "info" for e in r.log.events)


def test_room_sensor_lost_refuses_to_arm(rig):
    r = rig()
    r.w.sht45_ok = False
    s = r.run(2, finish=False)
    assert s["fault"]["code"] == "DEW_POINT" and "SHT45" in s["fault"]["message"]


def test_loop_solo_lost_takes_the_low_trip(rig):
    r = rig()
    r.w.loop_solo_ok = False
    s = r.run(2, finish=False)
    assert s["result"] == "complete" and "LOOP_SUPPLY_SIGNAL" in s["warnings"]


def test_dew_point_reaching_the_supply_mid_build(rig):
    def humid(w):
        w.room_rh_pct, w.loop_supply_C = 95.0, 20.6         # dew point 21.2 C: over the supply
    r = run_with(rig, 2, humid, n=6)
    r.assert_safe()
    assert r.summary["fault"]["code"] == "DEW_POINT"


def test_no_room_sensor_no_check(rig):
    cfg = Config()
    cfg.cooling.room_sensor = False
    r = rig(cfg)
    r.w.room_rh_pct = 99.0
    assert r.run(2, finish=False)["result"] == "complete"


# ------------------------------------------------------------------------------------------------ strokes
def test_each_layer_logs_its_strokes(rig):
    r = rig()
    s = r.run(4, finish=False)
    assert s["result"] == "complete" and not [w for w in s["warnings"] if w.startswith("STROKE")]
    rows = r.log.layers
    assert all(math.isfinite(x["piston_err_um"]) and x["piston_load"] < 0.5 for x in rows)
    assert all(x["spread_load"] < 0.5 for x in rows)
    assert all("return_load" in x for x in rows[1:]) and "return_load" not in rows[0]
    assert set(s["strokes"]) == {"piston:start", "piston:step", "recoater:spread", "recoater:return"}
    assert 0.0 < s["times_s"]["piston_start_load"] < 0.5           # 23 N against 50 N at half current
    from ftctl.logger import read_h5
    lay = read_h5(r.log.dir / "build.h5")["layers"]
    assert "piston_load" in lay.dtype.names and math.isnan(lay["return_load"][0])


def test_piston_drag_creeping_up_warns_then_stops(rig):
    r = rig()
    r.w.on_layer(1, lambda w: setattr(w.axes["piston"], "load_N", 70.0))      # fines in the gap
    r.w.on_layer(3, lambda w: setattr(w.axes["piston"], "load_N", 95.0))
    r.run(6, finish=False)
    r.assert_safe()
    assert r.summary["fault"]["code"] == "STROKE_LOAD" and "piston step" in r.summary["fault"]["message"]
    assert "STROKE_PISTON_STEP" in r.summary["warnings"]
    assert r.summary["layers_done"] == 4                        # layer 4's plate step is the first at 95 N


def test_blade_hitting_a_part_stops_the_recoater(rig):
    r = run_with(rig, 2, lambda w: setattr(w.axes["recoater"], "bump_next_N", 12.0))   # layer 3's return stroke
    r.assert_safe()
    assert r.summary["fault"]["code"] == "STROKE_LOAD" and "blade" in r.summary["fault"]["message"]
    assert r.summary["layers_done"] == 3


def test_margin_stroke_stalls_on_a_jammed_piston(rig):
    r = rig()
    r.w.axes["piston"].load_N = 60.0                           # over half its 100 N: stalls at half current
    s = r.run(2, finish=False)
    r.assert_safe()
    assert s["fault"]["code"] == "STROKE_LOAD" and "up-stroke at 50 %" in s["fault"]["message"].replace("50%", "50 %")
    assert r.m.piston.run_current == 1.0
    assert not [e for e in r.log.events if e["kind"] == "armed"]


def test_stroke_check_off(rig):
    cfg = Config()
    cfg.stroke.enabled = False
    r = rig(cfg)
    r.w.on_layer(1, lambda w: setattr(w.axes["piston"], "load_N", 95.0))
    s = r.run(3, finish=False)
    assert s["result"] == "complete" and s["strokes"] == {}


# ------------------------------------------------------------------------------------------------ the spread check
def spreads(r, k):
    return [e for e in r.log.events if e["kind"] == "spread" and e["text"].startswith(f"layer {k}:")]


def test_every_spread_is_checked(rig):
    r = rig()
    s = r.run(3, finish=False)
    assert s["result"] == "complete"
    assert [e["code"] for e in r.log.events if e["kind"] == "spread"] == ["OK"] * 3
    assert all(x["spread_bump_mm2"] == 0.0 and x["respreads"] == 0.0 for x in r.log.layers)


def test_bare_patch_respread_once(rig):
    r = run_with(rig, 1, lambda w: setattr(w, "spread_defect", ("bare", 1)), n=4)
    assert r.summary["result"] == "complete"
    assert [e["code"] for e in spreads(r, 2)] == ["BARE", "OK"]
    assert [x for x in r.log.layers if x["layer"] == 2][0]["respreads"] == 1.0


def test_bare_patch_that_stays(rig):
    r = run_with(rig, 1, lambda w: setattr(w, "spread_defect", ("bare", 5)), n=4)
    r.assert_safe()
    assert r.summary["fault"]["code"] == "SPREAD_CHECK" and "bare" in r.summary["fault"]["message"]
    assert [e["code"] for e in spreads(r, 2)] == ["BARE", "BARE"]


def test_bump_stops_at_once(rig):
    r = run_with(rig, 1, lambda w: setattr(w, "spread_defect", ("bump", 1)), n=4)
    r.assert_safe()
    assert r.summary["fault"]["code"] == "SPREAD_CHECK" and "bumps" in r.summary["fault"]["message"]
    assert [e["code"] for e in spreads(r, 2)] == ["BUMPS"]


def test_bump_held_then_resumed(rig):
    cfg = Config()
    cfg.hold.enabled = True
    r = rig(cfg)
    r.w.resume_hooks.append(r.sup.request_resume)
    r.w.auto_resume_s = 120.0
    r.w.on_layer(1, lambda w: setattr(w, "spread_defect", ("bump", 1)))
    s = r.run(4, finish=False)
    assert s["result"] == "complete" and [h["code"] for h in s["holds"]] == ["SPREAD_CHECK"]
    assert [e["code"] for e in spreads(r, 2)] == ["BUMPS", "OK"]


# ------------------------------------------------------------------------------------------------ the PicoScope
def recorder_rig(program, tmp_path, recorder=True):
    cfg = Config()
    clock = SimClock()
    m = make_sim_machine(cfg, clock, program.timing(), recorder=recorder)
    log = BuildLog(tmp_path, clock)
    return m, log, Supervisor(m, cfg, program, log, clock)


def test_picoscope_takes_every_layer(program, tmp_path):
    h5py = pytest.importorskip("h5py")
    m, log, sup = recorder_rig(program, tmp_path)
    assert isinstance(m.recorder, SimRecorder)
    s = sup.run(list(range(3)), finish=False)
    assert s["result"] == "complete"
    with h5py.File(tmp_path / "build-scope.h5", "r") as f:
        assert sorted(f) == ["layer_00000", "layer_00001", "layer_00002"]
        g = f["layer_00001"]
        mk = g["layer_marker"][()] * g["layer_marker"].attrs["volts_per_count"]
        on_s = (mk > 2.5).sum() * g.attrs["dt"]
        row = [x for x in log.layers if x["layer"] == 1][0]
        assert abs(on_s - row["planned_scan_s"]) < 0.01           # the marker spans the list
        assert row["scope_samples"] == g["layer_marker"].shape[0]


def test_picoscope_failing_doesnt_stop_the_build(program, tmp_path):
    m, log, sup = recorder_rig(program, tmp_path)

    def boom(layer, t):
        raise OSError("USB unplugged")

    m.recorder.arm = boom
    s = sup.run(list(range(2)), finish=False)
    assert s["result"] == "complete" and "RECORDER" in s["warnings"]
