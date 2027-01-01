"""Hold and resume (issue 490): a fault in Config.hold.codes during the layer loop holds the build instead of ending
it; a person clears it and asks for the resume, and the interrupted layer is redone from its spread after a purge, a
heat-up, a hot home of the recoater and arming by hand (the piston is homed again only if it lost its reference:
tests/test_rehome.py). And the state file, for a resume in a new process."""
import json

import pytest

from ftctl.config import Config
from ftctl.states import S


def held_cfg(**kw):
    cfg = Config()
    cfg.hold.enabled = True
    for k, v in kw.items():
        setattr(cfg.hold, k, v)
    return cfg


def watch_piston(r):
    """Record every piston target after the first hold starts."""
    seen = []
    orig = r.m.piston.move_abs

    def move_abs(pos, *a, **kw):
        if r.sup.holds:
            seen.append(pos)
        return orig(pos, *a, **kw)

    r.m.piston.move_abs = move_abs
    return seen


def ended_safely(r, code):
    w, m, s = r.w, r.m, r.summary
    assert s["result"] == "fault" and s["fault"]["code"] == code
    assert s["final_state"] == "STOPPED"
    assert not w.emission and not w.list_busy
    assert not m.piston.busy() and not m.recoater.busy()
    assert not m.io.out["VIBRATOR"] and not m.io.out["HEAT_EN"]
    assert not m.plate.running and not m.block.running


def record_writes(r):
    """Every output write: (held, name, on)."""
    writes = []
    orig = r.m.io.set

    def set_(name, on):
        writes.append((r.sup.held, name, bool(on)))
        return orig(name, on)

    r.m.io.set = set_
    return writes


def test_lid_opened_mid_scan_is_held_then_resumed(rig):
    r = rig(held_cfg())
    seen = watch_piston(r)
    writes = record_writes(r)

    def open_lid(w):
        w.lid_closed = False
        t = w.clock.now()
        w.at(t + 60.0, lambda w2: setattr(w2, "lid_closed", True))
        w.at(t + 90.0, lambda w2: r.sup.request_resume())

    r.w.on_layer(3, open_lid)
    s = r.run(6, finish=False)
    assert s["result"] == "complete" and s["layers_done"] == 6, s["fault"]
    assert [h["code"] for h in s["holds"]] == ["INTERLOCK_OPEN"] and s["holds"][0]["layer"] == 3
    assert "the lid is open" in s["holds"][0]["message"]
    assert 85.0 < s["holds"][0]["s"] < 100.0 and s["holds"][0]["resume_s"] > 0
    rows = [x for x in r.log.layers if x["layer"] == 3]
    assert rows[0]["complete"] == 0.0 and rows[0]["held"] == 1.0
    assert rows[1]["complete"] == 1.0 and rows[1]["redo"] == 1.0
    vis = s["states"]
    assert S.HELD.value in vis
    i = r.sup.sm.visited().index(S.HELD)
    assert [x.value for x in r.sup.sm.visited()[i:i + 5]] == ["HELD", "PURGE", "HEAT", "HOME", "READY"]
    # decision 20 (c) (Sterling, 2026-12-31). PR 510 kept the heaters on through this hold (the box stayed inert); now
    # the lid switches them off (C-38's stop, before the hold) and the hold starts cold: HEAT_EN is never written on in
    # it, and the heat comes back only in the resume's HEAT, after SAFETY RESET. The lid is open 60 s, inside
    # Hold.lid_gas_s, so the idle flow runs on (test_a_lid_left_open_in_a_hold_shuts_the_argon)
    ev = r.log.events
    i0 = next(i for i, e in enumerate(ev) if (e["kind"], e["code"]) == ("prompt", "HOLD"))
    i1 = next(i for i, e in enumerate(ev) if (e["kind"], e["code"]) == ("hold", "RESUME"))
    held = [(e["kind"], e["code"]) for e in ev[i0:i1] if e["kind"] in ("heaters", "hold")]
    assert ("heaters", "ON") not in held and ("hold", "HEAT_ON") not in held and ("hold", "ARGON_OFF") not in held
    assert [(e["kind"], e["code"]) for e in ev[:i0] if e["kind"] == "heaters"][-1] == ("heaters", "OFF")
    assert ("hold", "HEAT_OFF") in [(e["kind"], e["code"]) for e in ev[:i1]]
    assert writes and not [w for w in writes if w == (True, "HEAT_EN", True)]
    assert r.m.plate.running                          # heating again after the resume
    # and the piston never went above layer 3's height. It isn't homed again (PR 689): the lid doesn't take the
    # stages' power, so it still has its reference, and the plate stays at the height the layer was spread at
    z3 = r.sup.layer_z(3)
    assert seen and all(p <= z3 + 1e-9 for p in seen) and 0.0 not in seen and seen[0] == pytest.approx(z3)
    assert "PISTON_KEPT" in [e["code"] for e in r.log.events if e["kind"] == "info"]
    # SAFETY RESET and LASER START by hand again
    prompts = [e["code"] for e in r.log.events if e["kind"] == "prompt"]
    assert prompts.count("laser_start") == 2 and "HOLD" in prompts
    # the lid had opened the chain already, so no key turn: SAFETY RESET in the hold, then LASER START in arm()
    assert prompts[prompts.index("HOLD"):] == ["HOLD", "RESUME_RESET", "laser_start"]


def test_a_lid_left_open_in_a_hold_shuts_the_argon(rig):
    """c38-fable-check §4: not hours of argon into the room. The lid left open 15 min in a hold: past Hold.lid_gas_s
    both argon valves and the trace sample shut, the heaters stay off, the idle flow comes back when the lid is
    closed, and the resume purges, heats and redoes the layer."""
    r = rig(held_cfg())
    writes = record_writes(r)
    t_open = {}

    def open_lid(w):
        w.lid_closed = False
        t_open["t"] = t = w.clock.now()
        w.at(t + 900.0, lambda w2: setattr(w2, "lid_closed", True))
        w.at(t + 960.0, lambda w2: r.sup.request_resume())

    r.w.on_layer(2, open_lid)
    s = r.run(4, finish=False)
    assert s["result"] == "complete" and s["layers_done"] == 4, s["fault"]
    ev = r.log.events
    off = next(e for e in ev if (e["kind"], e["code"]) == ("hold", "ARGON_OFF"))
    idle = next(e for e in ev if (e["kind"], e["code"]) == ("hold", "ARGON_IDLE"))
    lim = r.cfg.hold.lid_gas_s
    assert lim <= off["t"] - t_open["t"] <= lim + 2 * r.cfg.hold.poll_s
    assert 900.0 <= idle["t"] - t_open["t"] <= 900.0 + 2 * r.cfg.hold.poll_s
    shut = [w for w in writes if w[0] and w[1] in ("ARGON", "ARGON_LOW", "TRACE_SAMPLE")]
    assert (True, "ARGON_LOW", False) in shut and (True, "TRACE_SAMPLE", False) in shut
    assert not [w for w in writes if w == (True, "HEAT_EN", True)]
    # nothing argon was opened while the lid stood open past the limit: the first opening after ARGON_OFF is the
    # idle flow's, once the lid was closed
    i = next(i for i, w in enumerate(writes) if w == (True, "TRACE_SAMPLE", False))
    assert next(w for w in writes[i:] if w[2] and w[1] in ("ARGON", "ARGON_LOW", "TRACE_SAMPLE")) == \
        (True, "ARGON_LOW", True)


def test_hold_is_off_by_default(rig):
    r = rig()
    r.w.on_layer(3, lambda w: setattr(w, "lid_closed", False))
    s = r.run(6, finish=False)
    r.assert_safe()
    assert s["holds"] == [] and S.HELD.value not in s["states"]


def test_hold_times_out(rig):
    r = rig(held_cfg(timeout_s=900.0))
    r.w.on_layer(2, lambda w: setattr(w, "lid_closed", False))       # nobody comes
    r.run(5, finish=False)
    ended_safely(r, "HOLD_TIMEOUT")
    st = json.loads(r.sup.state_path.read_text())
    assert st["status"] == "ended" and st["next_layer"] == 2 and st["layers"] == [2, 3, 4]


def test_stop_in_a_hold(rig):
    r = rig(held_cfg())
    def trip(w):
        w.lid_closed = False
        w.at(w.clock.now() + 30.0, lambda w2: r.sup.request_stop())
    r.w.on_layer(2, trip)
    r.run(5, finish=False)
    ended_safely(r, "OPERATOR_STOP")


def test_a_fault_not_in_the_list_still_ends_the_build(rig):
    r = rig(held_cfg())
    r.w.on_layer(2, lambda w: setattr(w, "laser_bits", 1 << 3))        # back reflection: never held
    r.run(5, finish=False)
    ended_safely(r, "BACK_REFLECTION")
    assert r.summary["holds"] == []


def test_third_hold_on_a_layer_ends_the_build(rig):
    r = rig(held_cfg())
    r.w.resume_hooks.append(r.sup.request_resume)
    r.w.auto_resume_s = 60.0
    r.w.on_layer(1, lambda w: setattr(w, "spread_defect", ("bump", 10)))   # layer 2's spreads all show a bump
    r.run(5, finish=False)
    ended_safely(r, "SPREAD_CHECK")
    assert [h["layer"] for h in r.summary["holds"]] == [2, 2]
    assert any(e["code"] == "HOLD_LIMIT" for e in r.log.events)


def test_air_in_the_hold_turns_the_heaters_off_and_the_resume_purges(rig):
    r = rig(held_cfg())

    def trip(w):
        w.lid_closed = False
        w.extra_leak_Lpm = 30.0                          # the lid lifted: air in
        t = w.clock.now()
        w.at(t + 400.0, lambda w2: (setattr(w2, "lid_closed", True), setattr(w2, "extra_leak_Lpm", 0.0)))
        w.at(t + 450.0, lambda w2: r.sup.request_resume())

    r.w.on_layer(2, trip)
    s = r.run(5, finish=False)
    assert s["result"] == "complete", s["fault"]
    codes = [e["code"] for e in r.log.events if e["kind"] == "hold"]
    assert "HEAT_OFF" in codes and codes.index("HEAT_OFF") < codes.index("RESUME")
    assert r.m.plate.running


def test_operator_hold_and_the_request_file(rig):
    r = rig(held_cfg())

    def ask(w):
        r.sup.request_hold("a person wants a look at the plate")
        w.at(w.clock.now() + 40.0, lambda w2: r.sup.request_path.write_text("resume\n"))

    r.w.on_layer(2, ask)
    s = r.run(4, finish=False)
    assert s["result"] == "complete", s["fault"]
    assert [h["code"] for h in s["holds"]] == ["OPERATOR_HOLD"]
    assert not r.sup.request_path.exists()


def test_operator_hold_ignored_when_holds_are_off(rig):
    r = rig()
    r.w.on_layer(1, lambda w: r.sup.request_hold())
    s = r.run(3, finish=False)
    assert s["result"] == "complete" and any(e["code"] == "HOLD_OFF" for e in r.log.events)


def test_power_cut_on_the_ups_is_held_and_resumed(rig):
    cfg = held_cfg()
    cfg.ups.fitted = True
    r = rig(cfg)
    r.w.resume_hooks.append(r.sup.request_resume)
    r.w.auto_resume_s = 240.0

    def cut(w):
        w.mains = False
        w.at(w.clock.now() + 180.0, lambda w2: setattr(w2, "mains", True))

    r.w.on_layer(2, cut)
    s = r.run(5, finish=False)
    assert s["result"] == "complete", s["fault"]
    assert [h["code"] for h in s["holds"]] == ["POWER_LOST"]
    ev = [e["code"] for e in r.log.events]
    assert "ON_BATTERY" in ev and "MAINS_BACK" in ev
    # the pump's contactor stays out after the cut until START (sealed in): the resume asked for it
    assert any(e["kind"] == "prompt" and e["code"] == "pump_start" for e in r.log.events)


def test_power_cut_past_the_ups_time_ends_the_build_with_a_state_file(rig):
    cfg = held_cfg()
    cfg.ups.fitted = True
    cfg.ups.shutdown_after_s = 300.0
    r = rig(cfg)
    r.w.on_layer(2, lambda w: setattr(w, "mains", False))
    r.run(5, finish=False)
    ended_safely(r, "POWER_LOST")
    st = json.loads(r.sup.state_path.read_text())
    assert st["status"] == "ended" and st["next_layer"] == 2 and st["fault"]["code"] == "POWER_LOST"


def test_power_cut_without_holds_is_power_lost(rig):
    cfg = Config()
    cfg.ups.fitted = True
    r = rig(cfg)
    r.w.on_layer(2, lambda w: setattr(w, "mains", False))
    r.run(5, finish=False)
    ended_safely(r, "POWER_LOST")


def test_resume_from_the_state_file_in_a_new_supervisor(rig):
    r = rig()
    r.w.on_layer(3, lambda w: setattr(w, "estop_ok", False))
    r.run(6, finish=False)
    st = json.loads(r.sup.state_path.read_text())
    assert st["status"] == "ended" and st["layers"] == [3, 4, 5] and st["layers_done"] == 3
    r2 = rig()
    seen = []
    orig = r2.m.piston.move_abs
    r2.m.piston.move_abs = lambda pos, *a, **kw: (seen.append(pos), orig(pos, *a, **kw))[1]
    s2 = r2.sup.run(st["layers"], resume_layer=st["next_layer"], finish=False)
    assert s2["result"] == "complete" and s2["layers_done"] == 3
    assert max(seen) <= r2.sup.layer_z(3) + 1e-9          # never up to the build start: a part is on the plate
    assert r2.log.layers[0]["redo"] == 1.0
    assert json.loads(r2.sup.state_path.read_text())["status"] == "done"


def test_state_file_follows_the_build(rig):
    r = rig()
    r.run(3, finish=False)
    st = json.loads(r.sup.state_path.read_text())
    assert st["status"] == "done" and st["layers"] == [] and st["layers_done"] == 3


def test_command_line_hold_end_and_resume(tmp_path, capsys):
    from ftctl.__main__ import main
    out = str(tmp_path)
    assert main(["simulate", "--layers", "5", "--program", "synthetic", "--hold", "--resume-after", "200",
                 "--fault", "lid_open@layer2", "--out", out, "--no-finish"]) == 0
    assert main(["simulate", "--layers", "5", "--program", "synthetic", "--fault", "estop@layer2", "--out", out,
                 "--name", "b2", "--no-finish"]) == 2
    assert json.loads((tmp_path / "b2-state.json").read_text())["next_layer"] == 2
    assert main(["resume", "--out", out, "--name", "b2"]) == 0
    st = json.loads((tmp_path / "b2-r1-state.json").read_text())
    assert st["status"] == "done" and st["layers_done"] == 3
    assert main(["resume", "--out", out, "--name", "b2-r1"]) == 0          # done: nothing to resume
