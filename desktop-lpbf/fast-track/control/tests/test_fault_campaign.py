"""The random-moment fault campaign in the suite (PR 683), and a case of its own for each thing it found.

Sterling's request: "open the lid, press the E-stop, drop the link and cut the stages' power at many random moments in
a simulated print. Report whether anything could move, heat or fire when it shouldn't." tests/fault_campaign.py holds
the rules each trial is checked against; fault-campaign.md has the full run (2,000 trials, each with the take-up of a
build that ended). This runs 100 trials of another seed, in ten parts so the workers share them.
"""
import json
import pathlib

import pytest

import fault_campaign as fc
from ftctl import scanctl
from ftctl.config import Config
from ftctl.logger import BuildLog
from ftctl.states import S
from ftctl.supervisor import Supervisor

PARTS, PER_PART = 10, 10


@pytest.mark.parametrize("part", range(PARTS))
def test_nothing_moves_heats_or_fires_when_it_shouldnt(part, tmp_path):
    res = fc.campaign(PER_PART, seed=7, out=tmp_path, first=part * PER_PART)
    bad = [(r["variant"], r["seed"], r["faults"], v) for r in res["trials"] for v in r["violations"]]
    assert not bad, bad[:5]
    assert not res["summary"]["decision_20_misses"], res["summary"]["decision_20_misses"][:5]
    assert not res["summary"]["false_o2_faults"], res["summary"]["false_o2_faults"][:5]
    assert all(r["crash"] is None for r in res["trials"])


@pytest.mark.parametrize("program", ["coupons", "t3"])
def test_the_campaign_on_the_real_programs(program, tmp_path):
    """A few trials on PR 682's coupons and T3 (fault-campaign.md has the full runs): the same rules, and a layer a
    hold cut is picked up with no gap and nothing melted twice (fault_campaign.pickup_check)."""
    res = fc.campaign(4, seed=7, out=tmp_path, program_name=program)
    bad = [(r["variant"], r["seed"], r["faults"], v) for r in res["trials"] for v in r["violations"]]
    assert not bad, bad[:5]
    assert all(r["crash"] is None for r in res["trials"])
    assert res["summary"]["program"] == program


def test_the_campaign_is_reproducible(tmp_path):
    """The same seed gives the same faults and the same ends (the variant's name seeds it, not hash())."""
    a = fc.campaign(3, seed=11, out=tmp_path / "a")["trials"]
    b = fc.campaign(3, seed=11, out=tmp_path / "b")["trials"]
    assert [(r["faults"], r["result"], r["t_end"]) for r in a] == [(r["faults"], r["result"], r["t_end"]) for r in b]


# ---------------------------------------------------------------------------------------------- what it found
def test_k8_dropped_just_before_a_list_starts_no_list(rig, monkeypatch):
    """Found by the campaign (seed 100053 of the first run): K8 dropped 0.1 s before a list started, between two of the
    stage checks (every 0.5 s), and the list ran until the next one. The stages are now asked about just before each
    list starts. K8 alone (no E-stop) isn't a hold: the build ends by name, with no list started on that layer."""
    r = rig()
    starts = []
    start = r.m.scan.start
    r.m.scan.start = lambda: (starts.append(r.sup.row["layer"] if r.sup.row else None), start())[1]
    load = scanctl.load_list

    def load_then_drop(sup, k, layer):
        out = load(sup, k, layer)
        if k == 1:
            sup._t_flags = r.clock.now()         # the stages were just asked about, and answered
            r.w.stage_supply_ok = False          # then K8's coil supply goes
            r.clock.sleep(0.01)
        return out
    monkeypatch.setattr(scanctl, "load_list", load_then_drop)
    r.run(3, finish=False)
    r.assert_safe()
    assert r.summary["fault"]["code"] == "STAGE_FAULT", r.summary["fault"]
    assert starts == [0], starts
    assert r.sup._stages_lost


def test_the_cool_down_shuts_the_argon_with_the_lid_open(rig):
    """Found by the campaign (seed 100171 of the first run): a lid opened in the cool-down after a build (not a fault
    there: nothing heats or moves) ran the idle flow into the room for the 5 min it was open. The hold's rule now holds
    there too: after Hold.lid_gas_s of open lid both argon valves and the trace sample shut; the idle flow is back
    once it is closed; the trace cell stays shut, and the vent ends the build as before."""
    r = rig()
    cfg = r.cfg
    go = r.sup.sm.go
    seen = {}

    def go_and_open(state, *a, **kw):
        out = go(state, *a, **kw)
        if state is S.COOLDOWN:
            t = r.clock.now()
            seen["cool"] = t
            r.w.at(t + 10.0, lambda w: setattr(w, "lid_closed", False))
            r.w.at(t + 310.0, lambda w: setattr(w, "lid_closed", True))
        if state is S.VENT:
            seen["vent"] = r.clock.now()
        return out
    r.sup.sm.go = go_and_open
    run = {"argon_open": 0.0, "longest": 0.0, "trace_after_off": False}

    def watch(t0, t1):
        io = r.m.io.out
        argon = io.get("ARGON") or io.get("ARGON_LOW")
        if not r.w.lid_closed and argon:
            run["argon_open"] += t1 - t0
            run["longest"] = max(run["longest"], run["argon_open"])
        else:
            run["argon_open"] = 0.0
        if any(e["code"] == "ARGON_OFF" for e in r.log.events) and io.get("TRACE_SAMPLE"):
            run["trace_after_off"] = True
    r.clock.on_advance(watch)
    s = r.run(2)
    assert s["result"] == "complete", s["fault"]
    assert seen["vent"] - seen["cool"] > 320.0, "the cool-down ended before the lid was closed again"
    # up to one of the cool-down's 2 s polls early: the count starts at the poll before the lid was seen open
    assert cfg.hold.lid_gas_s - 2.0 <= run["longest"] <= cfg.hold.lid_gas_s + 2.5, run
    info = [e["code"] for e in r.log.events if e["kind"] == "info"]
    assert info.index("ARGON_OFF") < info.index("ARGON_IDLE")
    assert not run["trace_after_off"]
    states = [h[2].value for h in r.sup.sm.history]
    assert states[-3:] == ["VENT", "SAFE_TO_OPEN", "STOPPED"]


def test_a_resume_asked_with_the_estop_still_in_can_be_asked_again(rig):
    """The campaign's one HOLD_TIMEOUT (seed 100011 of the first run, no input module) was its simulated person, who
    asked for the resume while the E-stop was still in, pressed STAGES ON (which does nothing then), and never asked
    again after the program's "still held; ask again". Asked again once the E-stop is out, the gate asks for STAGES ON
    afresh, both stages are homed, and the build finishes."""
    cfg = Config()
    cfg.hold.enabled = True
    cfg.contacts.monitored = False
    r = rig(cfg)
    t = {}

    def press(w):
        t["in"] = w.clock.now()
        w.estop_ok = False
        w.at(w.clock.now() + 785.0, lambda w2: r.sup.request_resume())       # too soon: the E-stop is still in
        w.at(w.clock.now() + 861.0, lambda w2: setattr(w2, "estop_ok", True))
    r.w.on_layer(1, lambda w: w.at(w.clock.now() + 0.4, press))
    gate = r.sup.log.event

    def ev(kind, code="", text="", **data):
        if kind == "warning" and code == "RESUME_GATE":
            r.w.at(r.clock.now() + 60.0, lambda w: r.sup.request_resume())   # the person asks again
        return gate(kind, code, text, **data)
    r.sup.log.event = ev
    s = r.run(3, finish=False)
    assert s["result"] == "complete" and s["layers_done"] == 3, s["fault"]
    assert [h["code"] for h in s["holds"]] == ["INTERLOCK_OPEN"]
    prompts = [e["code"] for e in r.log.events if e["kind"] == "prompt"]
    assert prompts.count("STAGES_ON") == 2, prompts
    assert [e["code"] for e in r.log.events if e["kind"] == "warning"].count("RESUME_GATE") == 1
    assert s["holds"][0]["s"] > 785.0 + cfg.hold.gate_timeout_s


def test_a_link_lost_at_a_write_is_the_lost_link_and_its_hold_starts_cold(rig):
    """Found by the campaign (six trials of the second run, holds off): the link dropped just before the first write
    of a spread, and the failed write ended the build as INTERNAL_ERROR. It is IO_LINK_LOST now, and a hold it begins
    starts with the heaters off (Sterling: "If the link to the Pi is lost, turn the heaters off at the start of that
    hold")."""
    cfg = Config()
    cfg.hold.enabled = True
    r = rig(cfg)
    go = r.sup.sm.go
    spreads = []

    def go_and_drop(state, *a, **kw):
        out = go(state, *a, **kw)
        if state is S.SPREAD:
            spreads.append(r.clock.now())
            if len(spreads) == 2:               # layer 1's spread: the link goes before its first write
                r.m.io.link_ok = False
                r.w.at(r.clock.now() + 60.0, lambda w: setattr(w.io, "link_ok", True))
                r.w.at(r.clock.now() + 90.0, lambda w: r.sup.request_resume())
        return out
    r.sup.sm.go = go_and_drop
    s = r.run(3, finish=False)
    assert s["result"] == "complete" and s["layers_done"] == 3, s["fault"]
    assert [h["code"] for h in s["holds"]] == ["IO_LINK_LOST"], s["holds"]
    ev = [(e["t"], e["kind"], e["code"]) for e in r.log.events]
    t_fault = next(t for t, k, c in ev if k == "fault" and c == "IO_LINK_LOST")
    assert any(k == "hold" and c == "HEAT_OFF" and t == t_fault for t, k, c in ev), ev
    assert not any(k == "fault" and c == "INTERNAL_ERROR" for t, k, c in ev)


@pytest.mark.parametrize("now", [False, True], ids=["zaber piston", "screw piston"])
def test_k8_dropped_in_the_drag_check_is_a_lost_stage_not_drag(rig, now):
    """Found by the campaign (four trials of the second run): K8 dropped in the start-up's piston up-stroke, the
    drag check at half current, and the build ended as STROKE_LOAD, "vacuum the gap". The stage had lost its
    power, so it is STAGE_FAULT, naming K8."""
    cfg = Config().now_set() if now else Config()
    r = rig(cfg)
    up = r.sup._piston_up

    def up_and_drop(z):
        r.w.at(r.clock.now() + 0.2, lambda w: setattr(w, "stage_supply_ok", False))
        return up(z)
    r.sup._piston_up = up_and_drop
    r.run(2, finish=False)
    r.assert_safe()
    f = r.summary["fault"]
    assert f["code"] == "STAGE_FAULT" and "K8" in f["message"], f


def test_the_pi_node_shuts_the_gas_with_the_lid_open_and_the_pc_quiet(monkeypatch):
    """Found by the campaign (four trials of the second run): with the link down in a hold, the program can't see the
    lid or reach the valves, and the idle flow ran into the open box; once link_wait_s ended the build, nothing would
    ever have shut it. The node now applies the hold's rule itself while the PC is quiet: the lid open lid_gas_s
    without a break shuts both argon valves and the trace sample. The vent valve and the rest stay as they are, and
    the PC's next request clears it."""
    from gpiozero.pins.mock import MockFactory
    from ftctl.hw.pinode import IN_PINS, OUT_PINS, PiIoNode

    f = MockFactory()
    # its thread does nothing: watch() is driven by hand below. (Stopping it after the constructor left a race: on a
    # loaded machine its first watch(), on the real clock, could run before the stop and upset the timeline.)
    monkeypatch.setattr(PiIoNode, "_watchdog", lambda self: None)
    node = PiIoNode(pin_factory=f, tc_reader=lambda ch: 25.0, volt_reader=lambda ch: 1.0, watchdog_s=5.0,
                    legacy_inputs=True, lid_gas_s=120.0)
    node._stop.set()
    try:
        for n in ("ARGON_LOW", "TRACE_SAMPLE", "VENT", "HEAT_EN"):
            node.set(n, True)
        lid = f.pin(IN_PINS["LID_CLOSED"])
        lid.drive_low()                     # 24 V through the lid's contact: closed
        node.last_request = 0.0
        node.watch(1.0)
        assert not node.tripped and f.pin(OUT_PINS["HEAT_EN"]).state
        node.watch(6.0)                     # the PC quiet 6 s: HEAT_EN drops, the gas stays
        assert node.tripped and not f.pin(OUT_PINS["HEAT_EN"]).state and f.pin(OUT_PINS["ARGON_LOW"]).state
        lid.drive_high()                    # the lid opened
        node.watch(10.0)
        node.watch(100.0)
        lid.drive_low()                     # closed again after 90 s: the count starts over
        node.watch(101.0)
        lid.drive_high()
        node.watch(102.0)
        node.watch(221.0)                   # open 119 s without a break: still on
        assert f.pin(OUT_PINS["ARGON_LOW"]).state and f.pin(OUT_PINS["TRACE_SAMPLE"]).state
        node.watch(222.5)                   # 120.5 s: shut
        assert not f.pin(OUT_PINS["ARGON_LOW"]).state and not f.pin(OUT_PINS["TRACE_SAMPLE"]).state
        assert not f.pin(OUT_PINS["ARGON"]).state and f.pin(OUT_PINS["VENT"]).state and node.gas_shut
        node.touch()                        # the PC is back: its own outputs are its again
        assert not node.tripped and not node.gas_shut
        node.set("ARGON_LOW", True)
        node.watch(300.0)
        assert f.pin(OUT_PINS["ARGON_LOW"]).state
    finally:
        node.close()


def test_the_pi_node_leaves_the_gas_while_the_pc_talks():
    """The same lid open for 10 min with the PC asking every poll: the node leaves the gas to the program."""
    from gpiozero.pins.mock import MockFactory
    from ftctl.hw.pinode import IN_PINS, OUT_PINS, PiIoNode

    f = MockFactory()
    node = PiIoNode(pin_factory=f, tc_reader=lambda ch: 25.0, volt_reader=lambda ch: 1.0, watchdog_s=5.0,
                    legacy_inputs=True)
    node._stop.set()
    try:
        node.set("ARGON_LOW", True)
        f.pin(IN_PINS["LID_CLOSED"]).drive_high()
        for t in range(0, 600, 1):
            node.last_request = float(t)
            node.watch(t + 0.5)
        assert f.pin(OUT_PINS["ARGON_LOW"]).state and not node.tripped
    finally:
        node.close()


def test_in_a_hold_a_lid_found_open_after_a_lost_link_keeps_the_gas_shut(rig):
    """The program's side of it: in a hold, the link lost for 3 min while the lid is open (the node shuts the gas after
    2 min). When the Pi answers again with the lid still open, the hold counts the lid open all along and keeps the
    argon shut, instead of turning the idle flow back on for another Hold.lid_gas_s."""
    cfg = Config()
    cfg.hold.enabled = True
    r = rig(cfg)
    t = {}

    def press(w):
        t["in"] = w.clock.now()
        w.estop_ok = False
        w.at(w.clock.now() + 10.0, lambda w2: setattr(w2.io, "link_ok", False))
        w.at(w.clock.now() + 20.0, lambda w2: setattr(w2, "lid_closed", False))
        w.at(w.clock.now() + 200.0, lambda w2: setattr(w2.io, "link_ok", True))
        w.at(w.clock.now() + 260.0, lambda w2: setattr(w2, "estop_ok", True))
        w.at(w.clock.now() + 270.0, lambda w2: setattr(w2, "lid_closed", True))
        w.at(w.clock.now() + 300.0, lambda w2: r.sup.request_resume())
    r.w.on_layer(1, lambda w: w.at(w.clock.now() + 0.4, press))
    gas = []
    r.clock.on_advance(lambda t0, t1: gas.append((t1, bool(r.m.io.out.get("ARGON") or r.m.io.out.get("ARGON_LOW")),
                                                  r.w.lid_closed, r.m.io.link_ok)))
    s = r.run(3, finish=False)
    assert s["result"] == "complete" and s["layers_done"] == 3, s["fault"]
    t_open = t["in"] + 20.0
    on_open = [x for x in gas if not x[2] and x[1]]
    assert on_open and max(x[0] for x in on_open) <= t_open + 120.0 + 1.0, on_open[-3:]
    back = [x for x in gas if x[0] > t["in"] + 200.0 and not x[2]]
    assert back and not any(x[1] for x in back)       # the Pi back, the lid open: the argon stays shut


# ------------------------------------------------------------------ no percent sensor: a resume from an inert box
def _no_pct(hold: bool) -> Config:
    """FT-1 as bought (Config.now_set): no percent O2 sensor (decision 5's open case)."""
    cfg = Config().now_set()
    cfg.gas.pct_fitted = False
    cfg.hold.enabled = hold
    return cfg


def _codes(sup, *codes):
    return [e["code"] for e in sup.log.events if e["code"] in codes]


def test_a_take_up_without_the_percent_sensor_vents_first_and_finishes(rig):
    """Found by the campaign's take-ups (seed 500024, and four more of 40 trials): FT-1 as bought, holds off, a build
    ended by the lid and taken up from its state file 25 min later. The box was still inert under the idle flow, the
    take-up's purge opened the trace cell on time, the cell read the box's 150 ppm or so, and the program called it a
    cell that isn't sampling: O2_HIGH, and the take-up ended. Now the take-up lets the plate cool under open_plate_C on
    the idle flow, vents the box (Gas.air_first_s) and purges from air, and the build finishes."""
    r = rig(_no_pct(hold=False))
    r.w.on_layer(1, lambda w: w.at(w.clock.now() + 0.4, lambda w2: setattr(w2, "lid_closed", False)))
    r.w.on_layer(1, lambda w: w.at(w.clock.now() + 30.0, lambda w2: setattr(w2, "lid_closed", True)))
    s = r.run(3, finish=False)
    assert s["result"] == "fault" and s["fault"]["code"] == "INTERLOCK_OPEN", s["fault"]
    r.clock.sleep(1500.0)                           # 25 min: the plate still hot, the box still inert
    assert r.w.o2 < 1000.0 and r.w.tc["plate"] > r.cfg.thermal.open_plate_C
    st = json.loads(pathlib.Path(r.sup.state_path).read_text())
    sup2 = Supervisor(r.m, r.cfg, r.prog, BuildLog(r.log.dir, r.clock, f"{r.log.name}-r1"), r.clock)
    s2 = sup2.run([int(x) for x in st["layers"]], resume_layer=st["next_layer"], finish=False)
    assert s2["result"] == "complete", s2["fault"]
    assert not _codes(sup2, "O2_HIGH", "O2_TIMEOUT")
    assert _codes(sup2, "AIR_FIRST", "AIR_FIRST_COOL") == ["AIR_FIRST", "AIR_FIRST_COOL"]
    vent = [e["t"] for e in sup2.log.events if e["code"] in ("AIR_FIRST_COOL", "TRACE_SAMPLE")]
    assert sup2.times["air_first_s"] > r.cfg.gas.air_first_s() and vent[1] > vent[0]


def test_a_lid_hold_resumed_late_without_the_percent_sensor_vents_first(rig):
    """Decision 20 (c) on FT-1 as bought: the lid open 5 min in a layer (the hold shuts the argon and the trace cell
    after Hold.lid_gas_s), then closed, and the resume asked 30 min later, when the idle flow has made the box inert
    again. Before the fix the resume's purge opened the cell on time onto the inert box and held a second time on a
    false O2_HIGH, "it isn't seeing the box", and only a second resume went on (the campaign counted it a pass:
    complete, with a hold). Now the resume vents first, and the build finishes on the lid's hold alone."""
    r = rig(_no_pct(hold=True))
    r.w.on_layer(1, lambda w: w.at(w.clock.now() + 0.4, lambda w2: setattr(w2, "lid_closed", False)))
    r.w.on_layer(1, lambda w: w.at(w.clock.now() + 300.0, lambda w2: setattr(w2, "lid_closed", True)))
    r.w.on_layer(1, lambda w: w.at(w.clock.now() + 2100.0, lambda w2: r.sup.request_resume()))
    s = r.run(3, finish=False)
    assert s["result"] == "complete" and s["layers_done"] == 3, s["fault"]
    assert [h["code"] for h in s["holds"]] == ["INTERLOCK_OPEN"], s["holds"]
    assert not _codes(r.sup, "O2_HIGH")
    assert _codes(r.sup, "ARGON_OFF", "ARGON_IDLE", "AIR_FIRST") == ["ARGON_OFF", "ARGON_IDLE", "AIR_FIRST"]


def test_without_the_percent_sensor_a_cell_that_isnt_sampling_is_never_resumed_through(rig):
    """The second thing the take-ups showed: without the percent sensor, the check that the trace cell is sampling ran
    only in a purge that opened the cell itself. A resume after the O2_HIGH hold for a cell that isn't sampling found
    the cell open, skipped the check, ended the purge on the cell's stale low reading and printed. Now the verdict
    shuts the cell, so every resume vents, opens it on time and checks again, and a third fault on the layer ends it."""
    r = rig(_no_pct(hold=True))
    r.w.auto_resume_s = 900.0
    r.w.resume_hooks.append(lambda: (r.w.press_pump_start(), r.sup.request_resume()))
    r.w.on_layer(1, lambda w: w.at(w.clock.now() + 0.4, lambda w2: setattr(w2, "lid_closed", False)))
    r.w.on_layer(1, lambda w: w.at(w.clock.now() + 200.0, lambda w2: setattr(w2, "trace_valve_stuck", True)))
    r.w.on_layer(1, lambda w: w.at(w.clock.now() + 300.0, lambda w2: setattr(w2, "lid_closed", True)))
    scans = []
    r.clock.on_advance(lambda t0, t1: scans.append(t1) if r.sup.sm.state is S.SCAN else None)
    s = r.run(3, finish=False)
    assert s["result"] == "fault" and s["fault"]["code"] == "O2_HIGH", s["fault"]
    assert s["layers_done"] == 1, s["layers_done"]
    t_hold = s["holds"][0]["t_start"]
    assert not [t for t in scans if t > t_hold]         # no scan after the lid's hold: the cell never seen sampling
    assert [h["code"] for h in s["holds"]] == ["INTERLOCK_OPEN", "O2_HIGH"], s["holds"]
    assert _codes(r.sup, "AIR_FIRST").count("AIR_FIRST") == 2         # each resume vents and checks again


@pytest.mark.parametrize("variant, seed", [("now", 307644), ("zaber-no-module", 309302)])
def test_the_lid_count_starts_a_poll_early(variant, seed, tmp_path):
    """Found by the 10,000-trial run (seed 3; these are two of its three cases): the argon ran 123 s with the lid
    open in a cool-down, against the 2-min rule plus 2.5 s. The count started at the poll that first saw the lid
    open, up to 2 s late there. It now starts at the poll before, and runs to the poll that sees the lid closed."""
    r = fc.trial(variant, seed, fc.baseline(variant, tmp_path / "baseline"), tmp_path / "trials")
    assert not r["violations"], r["violations"]
    assert r["argon_lid_open_s"] <= Config().hold.lid_gas_s + fc.REACT_S
