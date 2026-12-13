"""#426: the recirculating loop (Gas.loop) and once-through low flow between scans, on the simulated machine.

The loop's blower moves the gas over the bed; the bleed (ARGON_LOW) always runs after the purge and the boost (ARGON)
follows O2. GAS_FLOW_LOST stops a build when the flow across the nozzle or the box pressure is lost, and the box
pressure switch and K4 stop the blower on their own (they are in its relay's coil)."""
import numpy as np

from ftctl.config import Config
from ftctl.logger import read_h5


def loop_cfg(floor_ppm=1.0):
    """The Ø40 machine with the loop fitted. floor_ppm sets the sim's air in-leak as the O2 it would hold once-through
    at the build flow: 1 ppm is a tight box (loop.py's leak budget gives 9-48 ppm in the loop on the 2 L/min bleed)."""
    cfg = Config().with_loop()
    cfg.gas.floor_ppm = floor_ppm
    return cfg


def build_rate(r, n):
    """Run n layers (no cool-down) and return the argon used while the layers ran, in L/min, and the summary."""
    rec, orig = {}, r.sup.build

    def build(layers):
        rec["a0"], rec["t0"] = r.w.argon_used_L, r.clock.now()
        orig(layers)
        rec["a1"], rec["t1"] = r.w.argon_used_L, r.clock.now()
    r.sup.build = build
    s = r.run(n, finish=False)
    assert s["result"] == "complete", s["fault"]
    return (rec["a1"] - rec["a0"]) / ((rec["t1"] - rec["t0"]) / 60.0), s


def mark_boost_off(r):
    """Record the argon used and the time whenever the make-up control shuts the boost."""
    marks, orig = [], r.sup.set_out

    def set_out(name, on):
        orig(name, on)
        if name == "ARGON" and not on and r.sup._makeup:
            marks.append((r.w.argon_used_L, r.clock.now()))
    r.sup.set_out = set_out
    return marks


def test_loop_build_runs_on_the_bleed(rig):
    once, _ = build_rate(rig(Config()), 30)
    r = rig(loop_cfg())
    marks = mark_boost_off(r)
    rate, s = build_rate(r, 30)
    g = r.cfg.gas
    # the purge hands over at o2_start_ppm (1000 ppm); the boost carries on to boost_off_ppm, ~10 layers in
    codes = [e["code"] for e in r.log.events]
    assert codes.count("BOOST_OFF") == 1 and codes.count("BOOST") == 0
    (a0, t0), = marks
    after = (r.w.argon_used_L - a0) / ((r.clock.now() - t0) / 60.0)
    assert abs(after - g.bleed_Lpm) < 0.05          # then the bleed alone: a tight box holds ~15 ppm on it
    assert after < 0.2 * once and rate < once        # once-through: the 27 L/min sheet, 5 L/min in the dwells
    assert r.m.io.out["BLOWER"] and r.w.blower_running and not r.m.io.out["ARGON"]
    assert s["layers_done"] == 30
    assert not [e for e in r.log.events if e["kind"] == "warning" and e["code"] in ("LOOP_FLOW", "BOOST_LONG",
                                                                                   "H2O_HIGH", "H2O_SIGNAL")]
    assert r.w.h2o < 5.0                                 # the dryer holds the powder's water to a few ppm


def test_boost_cycles_in_a_leakier_box(rig):
    # an in-leak that holds ~150 ppm on the bleed alone: the boost opens at 100 ppm and shuts at 70 ppm
    r = rig(loop_cfg(floor_ppm=11.0))
    marks = mark_boost_off(r)
    rate, s = build_rate(r, 80)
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
    assert r.m.io.out["ARGON"]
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


def test_a_dead_blower_before_arming_is_a_warning_then_a_fault(rig):
    r = rig(loop_cfg())
    r.w.blower_failed = True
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
