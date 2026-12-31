"""#426: the recirculating loop (Gas.loop) and once-through low flow between scans, on the simulated machine.

The loop's blower moves the gas over the bed; the bleed (ARGON_LOW) always runs after the purge and the boost (ARGON)
follows O2. GAS_FLOW_LOST stops a build when the flow across the nozzle or the box pressure is lost, and the box
pressure switch and K4 stop the blower on their own (they are in its relay's coil)."""
import numpy as np

from ftctl.config import Config
from ftctl.faults import Code, Fault
from ftctl.logger import read_h5


def loop_cfg(floor_ppm=1.0):
    """The Ø40 machine with the loop fitted. floor_ppm sets the sim's air in-leak as the O2 it would hold once-through
    at the build flow: 1 ppm is a tight box (loop.py's leak budget gives 9-48 ppm in the loop on the 2 L/min bleed)."""
    cfg = Config().with_loop()
    cfg.gas.floor_ppm = floor_ppm
    return cfg


def build_rate(r, n):
    """Run n layers (no cool-down) and return the argon used while the layers ran, in L/min, and the summary. r.end
    holds the outputs as the last layer ends: run(finish=False) then puts the loop at rest."""
    rec, orig = {}, r.sup.build

    def build(layers):
        rec["a0"], rec["t0"] = r.w.argon_used_L, r.clock.now()
        orig(layers)
        rec["a1"], rec["t1"] = r.w.argon_used_L, r.clock.now()
        r.end = dict(out=dict(r.m.io.out), running=r.w.blower_running)
    r.sup.build = build
    s = r.run(n, finish=False)
    assert s["result"] == "complete", s["fault"]
    return (rec["a1"] - rec["a0"]) / ((rec["t1"] - rec["t0"]) / 60.0), s


def mark_boost_off(r):
    """Record the argon used and the time whenever the make-up control shuts an open boost."""
    marks, orig = [], r.sup.set_out

    def set_out(name, on):
        was = r.sup.outputs.get(name, False)
        orig(name, on)
        if name == "ARGON" and was and not on and r.sup._makeup:
            marks.append((r.w.argon_used_L, r.clock.now()))
    r.sup.set_out = set_out
    return marks


# These tests count layers, but what they wait for is time: the O2 falling to the boost's thresholds, or drifting up
# between scans. The committed program sets how long a layer takes: the five coupons of Nov 27 about 28 s with the
# thermal dwell, the three at the 30 mm keep-out (process/README.md §Dec 31) about 11 s, so these run enough layers
# for either (60, 160 and 60; 30, 80 and 30 were enough for the five).
N_BLEED, N_CYCLES, N_HOLD = 60, 160, 60


def test_loop_build_runs_on_the_bleed(rig):
    once, _ = build_rate(rig(Config()), N_BLEED)
    r = rig(loop_cfg())
    marks = mark_boost_off(r)
    rate, s = build_rate(r, N_BLEED)
    g = r.cfg.gas
    # the purge hands over at o2_start_ppm (1000 ppm); the boost carries on to boost_off_ppm, about 6 min into the
    # build (layer ~13 of the five coupons, ~32 of the three)
    codes = [e["code"] for e in r.log.events]
    assert codes.count("BOOST_OFF") == 1 and codes.count("BOOST") == 0
    (a0, t0), = marks
    after = (r.w.argon_used_L - a0) / ((r.clock.now() - t0) / 60.0)
    assert abs(after - g.bleed_Lpm) < 0.05          # then the bleed alone: a tight box holds ~15 ppm on it
    assert after < 0.2 * once and rate < once        # once-through: the 27 L/min sheet, 5 L/min in the dwells
    assert r.end["out"]["BLOWER"] and r.end["running"] and not r.end["out"]["ARGON"]
    assert s["layers_done"] == N_BLEED
    io = r.m.io.out                                  # left hot: nobody watches the loop, so it rests on the bleed
    assert not io["BLOWER"] and not io["ARGON"] and io["ARGON_LOW"] and not r.sup._makeup
    assert not [e for e in r.log.events if e["kind"] == "warning" and e["code"] in ("LOOP_FLOW", "BOOST_LONG",
                                                                                   "H2O_HIGH", "H2O_SIGNAL")]
    assert r.w.h2o < 5.0                                 # the dryer holds the powder's water to a few ppm


def test_boost_cycles_in_a_leakier_box(rig):
    # an in-leak that holds ~150 ppm on the bleed alone: the boost opens at 100 ppm and shuts at 70 ppm
    r = rig(loop_cfg(floor_ppm=11.0))
    marks = mark_boost_off(r)
    rate, s = build_rate(r, N_CYCLES)
    g = r.cfg.gas
    assert [e["code"] for e in r.log.events].count("BOOST") >= 1 and len(marks) >= 2
    t_off = marks[0][1]
    o2 = [x["o2_ppm_scan_start"] for x in r.log.layers if x["t_scan_start"] > t_off]
    assert max(o2) < g.boost_on_ppm + 10.0
    assert g.bleed_Lpm < rate < 0.5 * g.purge_flow_Lpm


def test_leaky_box_holds_on_the_boost(rig):
    # the default floor (150 ppm at 27 L/min) is ~2,000 ppm on the bleed alone: the boost stays on and holds ~190 ppm
    r = rig(loop_cfg(floor_ppm=150.0))
    rate, s = build_rate(r, 12)
    g = r.cfg.gas
    assert r.end["out"]["ARGON"]
    assert abs(rate - (g.purge_flow_Lpm + g.bleed_Lpm)) < 0.5
    h = read_h5(s["files"]["hdf5"])
    assert np.nanmax(h["layers"]["o2_ppm_scan_start"]) < g.o2_start_ppm


def test_boost_holds_each_state_and_warns_when_long(rig):
    # Edison's review of the loop: minimum on and off times keep a lagging or noisy O2 reading from making the boost
    # chatter, and a boost that runs for minutes means a leak or a failed cell (a warning; the O2 interlock is unchanged)
    def handed_over(argon):
        r = rig(loop_cfg())
        sup = r.sup
        sup._makeup, sup.times["purge_s"] = True, 1500.0      # as the purge hands over
        sup.set_out("TRACE_SAMPLE", True)
        sup.set_out("ARGON", argon)

        def at(t, o2):
            sup._loop(t, dict(o2_ppm=o2, BOX_P_OK=True, LOOP_FLOW_OK=True))
            return sup.outputs["ARGON"]
        return r, at

    # the purge's flow, carried on: no hold, and as long again as the purge took before a warning
    r, at = handed_over(True)
    g = r.cfg.gas
    assert not at(0.0, 60.0)                            # straight off: nothing to hold
    r, at = handed_over(True)
    assert at(0.0, 400.0)                               # the hand-over
    assert at(1500.0 + g.boost_warn_s - 1.0, 400.0)
    assert not [e for e in r.log.events if e["code"] == "BOOST_LONG"]
    assert at(1500.0 + g.boost_warn_s + 1.0, 400.0)
    assert [e["code"] for e in r.log.events if e["kind"] == "warning"] == ["BOOST_LONG"]

    # the make-up control's own boost
    r, at = handed_over(False)
    assert at(0.0, 120.0)                               # on above boost_on_ppm
    assert at(5.0, 60.0)                                # held on for boost_min_s, though under boost_off_ppm
    t_off = g.boost_min_s + 1.0
    assert not at(t_off, 60.0)                          # then off
    assert not at(t_off + 5.0, 150.0)                   # held off
    t_on = t_off + g.boost_min_s + 1.0
    assert at(t_on, 150.0)
    assert at(t_on + g.boost_warn_s - 1.0, 150.0)
    assert not [e for e in r.log.events if e["code"] == "BOOST_LONG"]
    assert at(t_on + g.boost_warn_s + 1.0, 150.0)
    warn = [e for e in r.log.events if e["code"] == "BOOST_LONG"]
    assert len(warn) == 1 and warn[0]["kind"] == "warning"
    assert [e["code"] for e in r.log.events].count("BOOST") == 2


def test_dryer_spent_warns_and_the_build_goes_on(rig):
    # Edison's review: a dew-point transmitter on the sample line shows whether the dryer works. A spent dryer lets the
    # powder's water climb; that is a warning (H2O_HIGH), not a fault, until A/B builds set a limit
    cfg = loop_cfg()
    cfg.gas.h2o_src_mL_min = 1.0                         # a wet build, so the climb shows within the test's layers
    r = run_with(rig, 3, lambda w: setattr(w, "dryer_spent", True), n=30, cfg=cfg)
    assert r.summary["result"] == "complete", r.summary["fault"]
    warn = [e for e in r.log.events if e["kind"] == "warning" and e["code"] == "H2O_HIGH"]
    assert len(warn) == 1 and "dryer" in warn[0]["text"]
    assert r.w.h2o > 10.0


def test_frost_point_round_trip():
    from ftctl.config import frost_point_C, ppm_at_frost_point
    for ppm, fp in ((1.0, -77.1), (5.0, -66.5), (10.0, -61.6), (100.0, -43.4)):   # loop.py's Murphy & Koop: -77.2,
        assert abs(frost_point_C(ppm) - fp) < 0.2                                  # -66.6, -61.6, -43.4
        assert abs(ppm_at_frost_point(frost_point_C(ppm)) - ppm) < 1e-6 * ppm + 1e-9


def run_with(rig, hook_layer, fn, n=8, cfg=None):
    r = rig(cfg or loop_cfg())
    r.w.on_layer(hook_layer, fn)
    r.run(n, finish=False)
    return r


def test_blower_stops_mid_build(rig):
    r = run_with(rig, 3, lambda w: setattr(w, "blower_failed", True))
    r.assert_safe()
    f = r.summary["fault"]
    assert f["code"] == "GAS_FLOW_LOST" and "LOOP_FLOW_OK" in f["message"]
    assert not r.m.io.out["BLOWER"] and r.m.io.out["ARGON_LOW"]      # the box rests under the bleed
    bad = [x for x in r.log.layers if x["layer"] == 3][0]
    assert bad["complete"] == 0.0                                     # caught inside the layer's scan


def test_loop_blocked_mid_build(rig):
    r = run_with(rig, 2, lambda w: setattr(w, "loop_blocked", True))
    r.assert_safe()
    assert r.summary["fault"]["code"] == "GAS_FLOW_LOST"
    assert not r.m.io.out["BLOWER"] and r.m.io.out["ARGON_LOW"]


def test_hose_off_stops_the_blower_without_the_supervisor(rig):
    r = rig(loop_cfg())
    seen = {}

    def off(w):
        w.hose_off = True
        w.at(w.clock.now() + 0.2, lambda w2: seen.update(relay=w2.io.out["BLOWER"], running=w2.blower_running))
    r.w.on_layer(2, off)
    r.run(8, finish=False)
    r.assert_safe()
    f = r.summary["fault"]
    assert f["code"] == "GAS_FLOW_LOST" and "BOX_P_OK" in f["message"]
    assert seen == {"relay": True, "running": False}     # 0.2 s in: the relay still on, the blower already stopped


def test_room_o2_low_stops_the_blower_and_the_argon(rig):
    r = run_with(rig, 2, lambda w: setattr(w, "room_o2_pct", 19.0))
    r.assert_safe()
    assert r.summary["fault"]["code"] == "ROOM_O2_LOW"
    io = r.m.io.out
    assert not io["BLOWER"] and not io["ARGON"] and not io["ARGON_LOW"]


def test_air_drawn_in_between_scans_stops_the_blower(rig):
    # a hose off between the HEPA's tee and the blower: the box stays above +2 mbar and the nozzle's flow holds, so
    # neither switch sees it, while the blower pumps room air over the bed. O2 over the trip stops it between scans too
    r = rig(loop_cfg())

    def after_the_scan(w):
        w.at(w.clock.now() + w.list_dur + 0.2, lambda w2: setattr(w2, "suction_open", True))
    r.w.on_layer(3, after_the_scan)
    r.run(8, finish=False)
    r.assert_safe()
    f = r.summary["fault"]
    assert f["code"] == "O2_HIGH" and "blower" in f["message"]
    assert [x["complete"] for x in r.log.layers if x["layer"] == 3] == [1.0]      # caught after layer 3's scan
    io = r.m.io.out
    assert not io["BLOWER"] and not io["ARGON"] and io["ARGON_LOW"]                # at rest on the bleed
    r.clock.sleep(0.5)
    assert not r.w.blower_running


def test_a_fault_before_the_purge_leaves_the_valves_shut(rig):
    # the safe stop opens the bleed only once the purge has handed over: before it, the box is still air, and argon
    # into it would only make a box someone may open to fix the recipe
    r = rig(loop_cfg())

    def bad(layers):
        raise Fault(Code.FIELD_LIMIT, "recipe outside the field (injected)", r.clock.now())
    r.sup.check_recipe = bad
    r.run(4, finish=False)
    assert r.summary["fault"]["code"] == "FIELD_LIMIT"
    assert not any(r.m.io.out.values())


def test_a_fault_in_the_vent_leaves_the_bleed_shut(rig):
    r = rig(loop_cfg())
    orig = r.sup.set_out

    def set_out(name, on):
        orig(name, on)
        if name == "VENT" and on:
            r.sup.request_stop(graceful=False)
    r.sup.set_out = set_out
    r.run(6)
    assert r.summary["fault"]["code"] == "OPERATOR_STOP"
    io = r.m.io.out
    assert io["VENT"] and not io["ARGON"] and not io["ARGON_LOW"] and not io["BLOWER"]


def test_the_cool_down_keeps_the_blower_and_the_make_up(rig):
    # the blower drives the trace O2 sample, so it runs through the cool-down and the make-up with it: a leaky box (the
    # sim's default floor, ~2,000 ppm on the bleed alone) reaches the vent near the boost's band, not at ~1,400 ppm.
    # The vent stops the blower before the argon and opens the vent valve last.
    seen, offs = {}, []

    def run(cfg):
        r = rig(cfg)
        orig = r.sup.set_out

        def set_out(name, on):
            if name == "VENT" and on:
                seen.update(o2=r.w.o2, blower=r.m.io.out["BLOWER"], argon=r.m.io.out["ARGON_LOW"])
            if name == "BLOWER" and not on and r.m.io.out.get("BLOWER"):
                offs.append((r.sup.sm.state.value, r.w.blower_running, r.m.io.out["ARGON_LOW"]))
            orig(name, on)
        r.sup.set_out = set_out
        r.run(6)
        return r
    r = run(loop_cfg(floor_ppm=150.0))
    assert r.summary["result"] == "complete", r.summary["fault"]
    assert offs == [("VENT", True, True)]            # running until the vent, and stopped before the bleed shuts
    assert seen["o2"] < 3 * r.cfg.gas.boost_on_ppm and not seen["blower"] and not seen["argon"]
    io = r.m.io.out
    assert io["VENT"] and not io["ARGON"] and not io["ARGON_LOW"] and not r.sup._makeup
    cfg = loop_cfg()
    cfg.vent_after_build = False                     # no vent: nobody watches the loop, so it rests on the bleed
    r = rig(cfg)
    r.run(6)
    io = r.m.io.out
    assert not io["BLOWER"] and not io["ARGON"] and io["ARGON_LOW"] and not r.sup._makeup


def test_a_cell_sealed_in_argon_does_not_end_the_purge_early(rig):
    # the last vent leaves the trace cell sealed in argon, reading low: the purge hands over only once the cell has
    # sampled the box for trace_settle_s. Before, it handed over at ~1.5 % O2 as the cell opened: the heaters started
    # there, and in the loop O2_HIGH tripped a few seconds later
    for cfg in (Config(), loop_cfg()):
        r = rig(cfg)
        r.w.o2_reading = 20.0
        seen = {}
        orig = r.sup.sm.go

        def go(new, reason="", r=r, orig=orig, seen=seen):
            if new.value == "HEAT":
                seen.update(o2=r.w.o2, reading=r.w.o2_reading)
            orig(new, reason)
        r.sup.sm.go = go
        s = r.run(3, finish=False)
        assert s["result"] == "complete", s["fault"]
        assert seen["o2"] < r.cfg.gas.o2_start_ppm and seen["reading"] < r.cfg.gas.o2_start_ppm


def test_a_failed_write_at_the_vent_still_shuts_the_boost(rig):
    # the vent clears the make-up flag only after the argon's writes: if one fails, safe_stop still shuts the boost
    # and opens the bleed. A box this leaky keeps the boost open to the vent
    r = rig(loop_cfg(floor_ppm=450.0))
    orig, failed = r.m.io.set, []

    def flaky(name, on):
        if name == "BLOWER" and not on and r.sup.sm.state.value == "VENT" and not failed:
            failed.append(r.m.io.out["ARGON"])
            raise ConnectionError("the I/O node didn't answer")
        return orig(name, on)
    r.m.io.set = flaky
    s = r.run(4)
    # IO_LINK_LOST: a write the Pi doesn't answer is the lost link by its name (INTERNAL_ERROR before PR 683's fault
    # campaign, fault-campaign.md finding 4); the rest is as #426 had it
    assert s["fault"]["code"] == "IO_LINK_LOST" and failed == [True]
    out = r.m.io.out
    assert not out["ARGON"] and out["ARGON_LOW"] and not out["BLOWER"] and not out["VENT"] and not r.sup._makeup


def test_a_failed_write_at_rest_still_shuts_the_boost(rig):
    # putting the loop at rest clears the make-up flag only after its writes: if one fails, safe_stop still shuts the
    # boost and opens the bleed (a leaky box keeps the boost open to the last layer)
    r = rig(loop_cfg(floor_ppm=150.0))
    orig, failed = r.m.io.set, []

    def flaky(name, on):
        if name == "BLOWER" and not on and r.sup.sm.state.value == "DONE" and not failed:
            failed.append(r.m.io.out["ARGON"])
            raise ConnectionError("the I/O node didn't answer")
        return orig(name, on)
    r.m.io.set = flaky
    s = r.run(4, finish=False)
    # IO_LINK_LOST: a write the Pi doesn't answer is the lost link by its name (INTERNAL_ERROR before PR 683's fault
    # campaign, fault-campaign.md finding 4); the rest is as #426 had it
    assert s["fault"]["code"] == "IO_LINK_LOST" and failed == [True]
    out = r.m.io.out
    assert not out["ARGON"] and out["ARGON_LOW"] and not out["BLOWER"] and not r.sup._makeup


def test_a_stuck_sample_valve_stops_the_purge(rig):
    # the cell's sample valve stays shut, so the cell keeps reading the argon it was sealed in: the purge must not end
    # on that. Before, it handed over at 0.8-1.1 % O2, and in the loop the make-up then shut the boost on the cell's
    # 20 ppm, so every layer scanned at ~8,000 ppm
    for cfg in (Config(), loop_cfg()):
        r = rig(cfg)
        r.w.o2_reading, r.w.trace_valve_stuck = 20.0, True
        r.run(3, finish=False)
        r.assert_safe()
        f = r.summary["fault"]
        assert f["code"] == "O2_HIGH" and "isn't seeing the box" in f["message"]
        assert r.summary["layers_done"] == 0 and not r.m.io.out["BLOWER"]


def test_the_settle_outlasts_the_cells_lag(rig):
    # a box already near the start threshold (1,300 ppm) and a cell sealed in argon: the cell opens at once, and a
    # settle much shorter than trace_settle_s (2 s) would hand over at ~1,290 ppm on a reading of ~200 ppm
    for cfg in (Config(), loop_cfg()):
        r = rig(cfg)
        w = r.w
        w.o2, w.o2_pct_reading, w.o2_reading = 1300.0, 0.13, 20.0
        seen, orig = {}, r.sup.sm.go

        def go(new, reason="", r=r, orig=orig, seen=seen):
            if new.value == "HEAT":
                seen["o2"] = r.w.o2
            orig(new, reason)
        r.sup.sm.go = go
        s = r.run(2, finish=False)
        assert s["result"] == "complete", s["fault"]
        assert seen["o2"] < r.cfg.gas.o2_start_ppm


def test_blower_stops_without_the_supervisor(program, tmp_path):
    """The hardware alone, nobody watching: K4 (the room O2 alarm) and the box pressure switch are in the blower
    relay's coil, so either stops the blower with its relay still on, and it runs again once both close."""
    from tests.conftest import Rig
    r = Rig(program, tmp_path, loop_cfg())
    w, io = r.w, r.m.io
    io.set("ARGON_LOW", True)
    io.set("BLOWER", True)
    r.clock.sleep(0.5)
    assert w.blower_running and io.get("LOOP_FLOW_OK") and io.get("BOX_P_OK")
    w.room_o2_pct = 19.0
    r.clock.sleep(0.5)
    assert io.out["BLOWER"] and not w.blower_running and not io.get("LOOP_FLOW_OK")
    w.room_o2_pct = 20.9
    r.clock.sleep(0.5)
    assert w.blower_running
    w.hose_off = True
    r.clock.sleep(0.5)
    assert io.out["BLOWER"] and not w.blower_running and not io.get("BOX_P_OK")
    w.hose_off = False
    r.clock.sleep(0.5)
    assert w.blower_running


def test_a_dead_blower_stops_the_purge(rig):
    # the blower drives the trace O2 sample: without it the purge could never be confirmed, so it stops after
    # purge_flow_wait_s instead of running out purge_timeout_s (an hour of argon)
    r = rig(loop_cfg())
    r.w.blower_failed = True
    r.run(4, finish=False)
    r.assert_safe()
    f, g = r.summary["fault"], r.cfg.gas
    assert f["code"] == "GAS_FLOW_LOST" and "purge" in f["message"]
    assert f["t"] <= g.blower_spinup_s + g.purge_flow_wait_s + 1.0
    assert r.summary["layers_done"] == 0 and not r.sup.heating


def test_a_slow_blower_start_in_the_purge_is_no_fault(rig):
    # BOX_P_OK is in the blower relay's coil, so the blower starts only once the argon has the just-vented box over
    # +2 mbar: a start 40 s late is inside purge_flow_wait_s (the review's 7 s start tripped GAS_FLOW_LOST at 6 s)
    r = rig(loop_cfg())
    r.w.blower_failed = True
    r.w.at(40.0, lambda w: setattr(w, "blower_failed", False))
    s = r.run(3, finish=False)
    assert s["result"] == "complete", s["fault"]


def test_flow_lost_in_the_cool_down_rests_the_make_up(rig):
    # the blower moves the trace sample, so a blower that trips in the cool-down freezes the cell's reading: the
    # make-up shuts the boost and rests on the bleed instead of following a still sample (before: the boost stayed
    # open for the rest of the cool-down, ~1,000 L). The sim's leaky default box keeps the boost open until then.
    r = rig(loop_cfg(floor_ppm=150.0))
    rec, orig = {}, r.sup.sm.go

    def go(new, reason=""):
        if new.value == "COOLDOWN":
            t_i = r.clock.now() + 60.0
            rec["t_i"] = t_i
            r.w.at(t_i, lambda w: (setattr(w, "blower_failed", True), rec.update(boost=r.m.io.out["ARGON"])))
        if new.value == "VENT":
            rec.update(t_v=r.clock.now(), ar_v=r.w.argon_used_L)
        orig(new, reason)
    r.sup.sm.go = go
    s = r.run(4)
    assert s["result"] == "complete", s["fault"]
    assert rec["boost"]                              # the boost was open when the blower tripped
    codes = [e["code"] for e in r.log.events]
    assert "LOOP_FLOW" in codes
    shut = [e for e in r.log.events if e["code"] == "BOOST_OFF" and e.get("t", 0) >= rec["t_i"]]
    assert shut and shut[0]["t"] - rec["t_i"] < 2.0 and "still" in shut[0]["text"]
    assert not [e for e in r.log.events if e["code"] == "BOOST" and e.get("t", 0) >= rec["t_i"]]


def test_a_blower_dead_before_arming_is_a_warning_then_a_fault(rig):
    r = rig(loop_cfg())
    orig = r.sup.sm.go

    def go(new, reason=""):
        if new.value == "HEAT":                    # the purge is done: the blower dies while the plate heats
            r.w.blower_failed = True
        orig(new, reason)
    r.sup.sm.go = go
    r.run(4, finish=False)
    r.assert_safe()
    assert r.summary["fault"]["code"] == "GAS_FLOW_LOST"
    assert r.summary["layers_done"] == 0
    assert [e for e in r.log.events if e["kind"] == "warning" and e["code"] == "LOOP_FLOW"]


def test_once_through_low_flow_between_scans(rig):
    base, _ = build_rate(rig(Config()), 12)
    cfg = Config()
    cfg.argon_low_between_scans = True
    r = rig(cfg)
    low, s = build_rate(r, 12)
    assert low < 0.8 * base
    assert s["layers_done"] == 12
    assert not r.m.io.out["BLOWER"]                  # no loop: the blower output is never used


def test_a_hold_on_low_flow_recovers_on_the_full_flow(rig):
    # a leaky box (450 ppm at the build flow) drifts over the start threshold on the low flow between scans: the hold
    # turns the full flow back on, or it never gets back under it (O2_TIMEOUT at layer 15 before this was fixed)
    cfg = Config()
    cfg.gas.floor_ppm = 450.0
    cfg.argon_low_between_scans = True
    r = rig(cfg)
    s = r.run(N_HOLD, finish=False)
    assert s["result"] == "complete", s["fault"]
    assert sum(1 for x in r.log.layers if x["hold_s"] > 0) >= 1
