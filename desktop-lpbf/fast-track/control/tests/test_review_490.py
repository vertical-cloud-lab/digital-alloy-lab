"""The fixes from an independent review of issue 490's hold and resume, the screw piston and the Pi node: one test
each (the review's numbering in the PR's tracking comment)."""
import json

import pytest

from ftctl.clock import SimClock
from ftctl.config import Config
from ftctl.hw.sim import make_sim_machine
from ftctl.logger import BuildLog
from ftctl.runlock import write_durably
from ftctl.supervisor import Supervisor
from test_hold import held_cfg


def prompts_after(r, code="HOLD"):
    ps = [e["code"] for e in r.log.events if e["kind"] == "prompt"]
    return ps[ps.index(code):]


def events(r, code):
    return [e for e in r.log.events if e["code"] == code]


# ------------------------------------------------------------------ 1 and 10: a hold with the chain closed
def test_operator_hold_waits_for_the_layer_then_needs_the_key_and_reset(rig):
    r = rig(held_cfg())
    r.w.resume_hooks.append(r.sup.request_resume)
    r.w.auto_resume_s = 120.0
    r.w.on_layer(2, lambda w: r.sup.request_hold("look at the bed"))      # asked for mid-scan
    s = r.run(5, finish=False)
    assert s["result"] == "complete", s["fault"]
    h = s["holds"][0]
    assert h["code"] == "OPERATOR_HOLD" and h["layer"] == 3 and h["next_layer"] == 3    # layer 2's scan finished
    rows2 = [x for x in r.log.layers if x["layer"] == 2]
    assert len(rows2) == 1 and rows2[0]["complete"] == 1.0 and not rows2[0].get("held")
    # the chain stayed closed in the hold, so the key's turn drops it: then SAFETY RESET, then LASER START
    assert prompts_after(r) == ["HOLD", "RESUME_KEY_OFF", "RESUME_RESET", "laser_start"]
    t_reset = events(r, "RESUME_RESET")[0]["t"]
    assert all(e["t"] > t_reset for e in events(r, "EMON") if e["t"] > h["t_start"])


def test_a_remote_resume_alone_moves_nothing(rig):
    r = rig(held_cfg(timeout_s=1500.0, gate_timeout_s=300.0))
    r.w.answers_key_off = False                       # nobody at the machine
    r.w.resume_hooks.append(r.sup.request_resume)
    r.w.auto_resume_s = 60.0
    r.w.on_layer(1, lambda w: r.sup.request_hold())
    moves = []
    for ax in (r.m.piston, r.m.recoater):
        orig = ax.move_abs

        def move_abs(pos, *a, _o=orig, **kw):
            if r.sup.holds:
                moves.append(pos)
            return _o(pos, *a, **kw)
        ax.move_abs = move_abs
    s = r.run(4, finish=False)
    assert s["fault"]["code"] == "HOLD_TIMEOUT"
    assert events(r, "RESUME_GATE") and not moves
    assert not [e for e in events(r, "EMON") if e["t"] > s["holds"][0]["t_start"]]
    assert not r.w.emission


# ------------------------------------------------------------------ 2: a taken-up build waits for the chain
def test_a_taken_up_build_moves_nothing_until_the_chain_is_closed_by_hand(rig):
    r = rig(held_cfg(gate_timeout_s=120.0))
    r.w.lid_closed = False                            # nobody closes it
    calls = []
    for ax in (r.m.piston, r.m.recoater):
        for name in ("home", "move_abs"):
            orig = getattr(ax, name)

            def f(*a, _o=orig, _n=name, **kw):
                calls.append(_n)
                return _o(*a, **kw)
            setattr(ax, name, f)
    s = r.sup.run([2, 3, 4], finish=False, resume_layer=2)
    assert s["fault"]["code"] == "INTERLOCK_OPEN" and "take-up of layer 2" in s["fault"]["message"]
    assert not calls and not r.m.io.out["HEAT_EN"] and not r.m.plate.running
    assert "RESUME_RESET" in [e["code"] for e in r.log.events if e["kind"] == "prompt"]


# ------------------------------------------------------------------ 3: a stale request
def test_a_request_from_before_the_hold_doesnt_resume_it(rig):
    r = rig(held_cfg(timeout_s=900.0))
    r.w.on_layer(1, lambda w: r.sup.request_path.write_text("resume\n"))     # e.g. left from an earlier build

    def open_lid(w):
        w.lid_closed = False
        w.at(w.clock.now() + 60.0, lambda w2: setattr(w2, "lid_closed", True))
    r.w.on_layer(2, open_lid)
    s = r.run(5, finish=False)
    assert s["fault"]["code"] == "HOLD_TIMEOUT" and s["holds"][0]["s"] >= 900.0
    assert not r.sup.request_path.exists()


# ------------------------------------------------------------------ 5: a fault in the dwell after a scan
def test_a_fault_in_the_dwell_goes_on_with_the_next_layer(rig):
    cfg = held_cfg()
    cfg.thermal.dwell_band_K = 0.2                    # every scan is followed by a dwell
    r = rig(cfg)
    r.w.resume_hooks.append(r.sup.request_resume)
    r.w.auto_resume_s = 120.0
    states = []

    def open_in_dwell(w):
        def check(w2):
            states.append(r.sup.sm.state.value)
            w2.lid_closed = False
            w2.at(w2.clock.now() + 30.0, lambda w3: setattr(w3, "lid_closed", True))
        w.at(w.clock.now() + w.list_dur + 2.0, check)
    r.w.on_layer(2, open_in_dwell)
    s = r.run(5, finish=False)
    assert states == ["DWELL"]
    assert s["result"] == "complete", s["fault"]
    h = s["holds"][0]
    assert h["layer"] == 2 and h["next_layer"] == 3
    done = [x["layer"] for x in r.log.layers if x.get("complete")]
    assert sorted(done) == [0, 1, 2, 3, 4] and len(done) == 5        # layer 2 scanned once


def test_a_fault_in_the_dwell_after_the_last_layer_ends_the_run_and_says_the_part_is_whole(rig):
    """No layer is left to hold for, so the run ends on the fault (as before). The log now says the part is whole,
    and the state file counts the last layer as done with nothing left to redo (PR 689: the fault campaign on T3,
    whose layers have a dwell, counted four such builds as misses of decision 20)."""
    import json
    cfg = held_cfg()
    cfg.thermal.dwell_band_K = 0.2                    # every scan is followed by a dwell
    cfg.hold.state_file = True
    r = rig(cfg)
    states = []

    def open_in_dwell(w):
        def check(w2):
            states.append(r.sup.sm.state.value)
            w2.lid_closed = False
        w.at(w.clock.now() + w.list_dur + 2.0, check)
    r.w.on_layer(4, open_in_dwell)
    s = r.run(5, finish=False)
    assert states == ["DWELL"]
    assert s["result"] == "fault" and s["fault"]["code"] == "INTERLOCK_OPEN" and not s["holds"]
    ev = events(r, "PART_WHOLE")
    assert len(ev) == 1 and "the part is whole" in ev[0]["text"] and "vent" in ev[0]["text"]
    done = [x["layer"] for x in r.log.layers if x.get("complete")]
    assert sorted(done) == [0, 1, 2, 3, 4]
    st = json.loads(r.sup.state_path.read_text())
    assert st["status"] == "ended" and st["layers"] == [] and st["layers_done"] == 5


# ------------------------------------------------------------------ 6: the PicoScope in a hold
def test_a_hold_stops_the_picoscope(program, tmp_path):
    cfg = held_cfg()
    clock = SimClock()
    m = make_sim_machine(cfg, clock, program.timing(), recorder=True)
    log = BuildLog(tmp_path, clock)
    sup = Supervisor(m, cfg, program, log, clock)
    w = m.world
    w.resume_hooks.append(sup.request_resume)
    w.auto_resume_s = 120.0
    seen = []

    def open_lid(w):
        w.lid_closed = False
        w.at(w.clock.now() + 20.0, lambda w2: seen.append(m.recorder.t_arm))
        w.at(w.clock.now() + 60.0, lambda w2: setattr(w2, "lid_closed", True))
    w.on_layer(1, open_lid)
    s = sup.run(list(range(3)), finish=False)
    assert s["result"] == "complete", s["fault"]
    assert seen == [None]                             # stopped in the hold
    assert "RECORDER" not in s["warnings"]


# ------------------------------------------------------------------ 7 and 8: the Pi's link in a spread and a hold
def test_the_vibrator_stays_off_after_a_link_loss_in_a_spread(rig):
    r = rig(held_cfg())
    r.w.resume_hooks.append(r.sup.request_resume)
    r.w.auto_resume_s = 120.0
    io, writes, armed = r.m.io, [], {}
    orig = io.set

    def set_(name, on):
        orig(name, on)
        writes.append((r.clock.now(), name, bool(on)))
        if name == "VIBRATOR" and on and armed.pop("go", False):      # layer 2's spread: the Pi stops answering
            io.link_ok = False
            r.w.at(r.clock.now() + 40.0, lambda w: setattr(io, "link_ok", True))
    io.set = set_
    r.w.on_layer(1, lambda w: armed.update(go=True))
    s = r.run(4, finish=False)
    assert s["result"] == "complete", s["fault"]
    assert s["holds"][0]["code"] == "IO_LINK_LOST"
    t_back = events(r, "IO_LINK_BACK")[0]["t"]
    t_res = events(r, "RESUME")[0]["t"]
    assert ("VIBRATOR", False) in [(n, on) for t, n, on in writes if t == t_back]
    assert not [w for w in writes if w[1] == "VIBRATOR" and w[2] and t_back <= w[0] <= t_res]


def test_a_resume_asked_for_while_the_link_is_down_waits_for_it(rig):
    r = rig(held_cfg())

    def open_lid(w):
        w.lid_closed = False
        t = w.clock.now()
        w.at(t + 30.0, lambda w2: setattr(w2, "lid_closed", True))
        w.at(t + 40.0, lambda w2: setattr(w2.io, "link_ok", False))
        w.at(t + 50.0, lambda w2: r.sup.request_resume())             # taken while the Pi is down
        w.at(t + 100.0, lambda w2: setattr(w2.io, "link_ok", True))
    r.w.on_layer(2, open_lid)
    s = r.run(5, finish=False)
    assert s["result"] == "complete", s["fault"]
    assert events(r, "IO_LINK_BACK") and s["holds"][0]["s"] > 100.0


# ------------------------------------------------------------------ 4: taking up an ended build
def ended_state(tmp_path, name, **fault):
    from ftctl.__main__ import main
    assert main(["simulate", "--layers", "5", "--program", "synthetic", "--fault", "estop@layer2", "--out",
                 str(tmp_path), "--name", name, "--no-finish"]) == 2
    sp = tmp_path / f"{name}-state.json"
    st = json.loads(sp.read_text())
    if fault:
        st["fault"].update(fault)
        sp.write_text(json.dumps(st))
    return sp


def test_an_ended_build_is_taken_up_once(tmp_path, capsys):
    from ftctl.__main__ import main
    sp = ended_state(tmp_path, "b")
    assert main(["resume", "--out", str(tmp_path), "--name", "b"]) == 0
    assert json.loads(sp.read_text())["taken_up_by"] == "b-r1"
    assert main(["resume", "--out", str(tmp_path), "--name", "b"]) == 1
    assert "taken up already, as b-r1" in capsys.readouterr().err
    assert not (tmp_path / "b-r2-state.json").exists()


def test_final_and_inspect_first_ends(tmp_path, capsys):
    from ftctl.__main__ import main
    ended_state(tmp_path, "t", code="HOLD_TIMEOUT", final=True)
    assert main(["resume", "--out", str(tmp_path), "--name", "t", "--inspected"]) == 1
    assert "start a new build" in capsys.readouterr().err
    ended_state(tmp_path, "br", code="BACK_REFLECTION", inspect=True)
    assert main(["resume", "--out", str(tmp_path), "--name", "br"]) == 1
    assert "--inspected" in capsys.readouterr().err and not (tmp_path / "br-r1-state.json").exists()
    assert main(["resume", "--out", str(tmp_path), "--name", "br", "--inspected"]) == 0
    assert json.loads((tmp_path / "br-r1-state.json").read_text())["status"] == "done"


def test_the_state_file_marks_timeout_and_hold_limit_ends(rig):
    r = rig(held_cfg(timeout_s=600.0))
    r.w.on_layer(1, lambda w: setattr(w, "lid_closed", False))        # never closed, never resumed
    r.run(3, finish=False)
    f = json.loads(r.sup.state_path.read_text())["fault"]
    assert f["code"] == "HOLD_TIMEOUT" and f["final"] and not f["inspect"]

    r = rig(held_cfg(max_per_layer=1))
    r.w.resume_hooks.append(r.sup.request_resume)
    r.w.auto_resume_s = 60.0

    def open_briefly(w):
        w.lid_closed = False
        w.at(w.clock.now() + 20.0, lambda w2: setattr(w2, "lid_closed", True))
    r.w.on_layer(1, open_briefly)

    def again(w):                                     # the redone layer 1 opens it again: past the limit
        w.on_layer(1, lambda w2: setattr(w2, "lid_closed", False))
    r.w.resume_hooks.append(lambda: again(r.w))
    s = r.run(3, finish=False)
    assert s["fault"]["code"] == "INTERLOCK_OPEN"
    f = json.loads(r.sup.state_path.read_text())["fault"]
    assert f["inspect"] and not f["final"]


# ------------------------------------------------------------------ 9, 14, 15: the screw piston
def test_a_latched_alarm_is_cleared_before_the_home(rig):
    r = rig(Config().now_set())
    fc = r.w.axes["piston"]
    fc.alm, fc.err = True, 1                         # left latched by the last run's jam
    s = r.run(3)
    assert s["result"] == "complete", s["fault"]
    ev = events(r, "STAGE_LATCH_CLEARED")
    assert ev and "FA" in ev[0]["text"] and "start-up" in ev[0]["text"]


def test_a_take_up_with_a_latched_alarm(rig):
    """A build that ended on the jam, taken up: the gate's polls only warn, and startup clears it after SAFETY
    RESET."""
    cfg = Config().now_set()
    cfg.hold.enabled = True
    r = rig(cfg)
    fc = r.w.axes["piston"]
    fc.alm, fc.err = True, 1
    fc.scale_ref = True         # the Teensy kept its power, and with it the scale's zero from the build's first home
    s = r.sup.run([2, 3, 4], finish=False, resume_layer=2)
    assert s["result"] == "complete", s["fault"]
    assert "STAGE_LATCHED" in s["warnings"] and events(r, "STAGE_LATCH_CLEARED")
    assert events(r, "PISTON_REHOMED")                       # homed with that zero kept (PR 689)


def test_a_take_up_on_a_teensy_that_lost_its_zero_ends_for_a_look(rig):
    """The same take-up on a Teensy that was reset since the build began: the home would put the plate back only
    as well as the switch repeats (0.10 mm against 30 um layers), so the build ends and says so (PR 689)."""
    cfg = Config().now_set()
    cfg.hold.enabled = True
    r = rig(cfg)
    s = r.sup.run([2, 3, 4], finish=False, resume_layer=2)
    assert s["result"] == "fault" and s["fault"]["code"] == "STAGE_FAULT"
    assert "home switch repeats" in s["fault"]["message"] and not r.w.exposures


def test_home_clears_a_stale_error_code():
    from ftctl.hw.stepdir import FakeController, parse_status
    cfg = Config().screw
    t = [0.0]
    fc = FakeController(cfg, lambda: t[0])
    fc.handle("E 1")
    fc.err = 3                                       # the watchdog stopped the last move
    assert fc.handle("H 4000 400 500") == "OK" and fc.err == 0
    assert parse_status(fc.handle("?"))["err"] == 0


def test_the_serial_link_skips_a_late_reply():
    from ftctl.hw.stepdir import SerialLink

    class Ser:
        def __init__(self):
            self.buf, self.late = [b"OK\n"], []         # a reply that came after its request timed out

        def reset_input_buffer(self):
            self.buf = []

        def write(self, data):
            self.buf += self.late
            self.late = []

        def readline(self):
            return self.buf.pop(0) if self.buf else b""

    link = SerialLink.__new__(SerialLink)
    link.ser = Ser()
    link.ser.late = [b"OK\n", b"S 0 0 0 1 0 1 0 1 0 1 0\n"]   # a late OK still on its way, then the status
    assert link.request("?").startswith("S ")
    link.ser = Ser()
    with pytest.raises(TimeoutError):
        link.request("?")                          # the stale OK is flushed, and nothing answers


# ------------------------------------------------------------------ 11: a dead input module
def test_a_dead_input_module_costs_one_timeout_a_period():
    from ftctl.hw.pinode import DiModule
    t = [0.0]

    class Ins:
        calls = 0

        def read_bits(self, *a, **kw):
            Ins.calls += 1
            t[0] += 0.2                              # its timeout
            raise IOError("no answer")

    di = DiModule("unused", instrument=Ins(), clock=lambda: t[0])
    for _ in range(10):                              # a snapshot reads each input
        with pytest.raises(IOError):
            di.read()
    assert Ins.calls == 1
    t[0] += 0.2
    with pytest.raises(IOError):
        di.read()
    assert Ins.calls == 2


# ------------------------------------------------------------------ the state file
def test_write_durably_replaces_the_file_whole(tmp_path):
    p = tmp_path / "b-state.json"
    write_durably(p, "one")
    write_durably(p, "two")
    assert p.read_text() == "two" and not list(tmp_path.glob("*.tmp"))
