"""Back-reflection rules (issue 451): keep-out about the lens axis, no parked beam, hatch direction, bare-plate cap,
and STA bit 3 before arming."""
import dataclasses

import numpy as np

from ftctl import backref as BR
from ftctl.commission import ladder_layer
from ftctl.config import BackReflection, Config
from ftctl.scanprog import Layer, ScanProgram, synthetic
from ftctl.states import S

AXIS = (0.0, -30.0)


def layer(segs, P=200.0, v=1000.0, kind=0, index=0):
    segs = np.asarray(segs, float).reshape(-1, 4)
    n = len(segs)
    return Layer(index, 0.0, segs, np.full(n, P), np.full(n, v), np.full(n, kind, np.uint8), np.zeros(n, np.uint8))


def test_the_lens_axis_is_where_the_offsets_put_it():
    assert BR.axis_xy(Config().scan) == AXIS


def test_axis_distance_is_along_the_whole_vector():
    d = BR.axis_distance(np.array([[-20.0, -20.0, 20.0, -20.0],     # passes 10 mm from the axis, ends 22 mm away
                                   [0.0, 0.0, 0.0, 10.0],           # straight away from it: 30 mm at its near end
                                   [0.0, -30.0, 1.0, -30.0]]), AXIS)
    assert np.allclose(d, [10.0, 30.0, 0.0])


def test_angle_from_outward():
    a = BR.angle_from_outward(np.array([[0.0, 0.0, 0.0, 10.0],      # outward: 0
                                        [0.0, 10.0, 0.0, 0.0],      # toward the axis: 180
                                        [5.0, 0.0, 6.0, 0.0],       # +x at x > 0: a little outward
                                        [6.0, 0.0, 5.0, 0.0],       # -x at x > 0: a little inward
                                        [1.0, 1.0, 1.0, 1.0]]), AXIS)
    assert a[0] < 1e-6 and abs(a[1] - 180.0) < 1e-6
    assert 75.0 < a[2] < 90.0 and 90.0 < a[3] < 105.0
    assert np.isnan(a[4])


def test_each_rule_on_its_own():
    rules = BackReflection()
    ok = layer([[10.0, 5.0, 0.0, 5.0]])                              # 35 mm out, toward the axis's side
    assert BR.check_layer(rules, AXIS, ok) == ([], [])
    e, _ = BR.check_layer(rules, AXIS, layer([[-10.0, -20.0, 10.0, -20.0]]))   # 10 mm from the axis
    assert any("keep-out" in x for x in e)                           # (its second half also runs outward)
    assert BR.check_layer(rules, AXIS, layer([[5.02, 5.0, 5.0, 5.0]])) == ([], [])  # a 0.02 mm edge piece is fine
    e, _ = BR.check_layer(rules, AXIS, layer([[10.0, 5.0, 0.0, 5.0]], v=20.0))  # crawling
    assert any("slower" in x for x in e)
    warn = dataclasses.replace(rules, direction="warn")
    e, w = BR.check_layer(warn, AXIS, layer([[0.0, 0.0, 0.0, 10.0]]))          # hatch straight outward: a warning
    assert e == [] and len(w) == 1 and "away from the lens axis" in w[0]
    for mode in ("enforce", "inward"):                                # 'inward' turns the recipe first, then refuses
        e, w = BR.check_layer(dataclasses.replace(rules, direction=mode), AXIS, layer([[0.0, 0.0, 0.0, 10.0]]))
        assert len(e) == 1 and w == []
    assert BR.check_layer(dataclasses.replace(rules, direction="off"), AXIS, layer([[0.0, 0.0, 0.0, 10.0]])) == ([], [])
    # contours are exempt from the direction rule
    assert BR.check_layer(dataclasses.replace(rules, direction="enforce"), AXIS,
                          layer([[0.0, 0.0, 0.0, 10.0]], kind=1)) == ([], [])
    # the bare-plate cap: off by default; on, only on the first bare_layers layers
    capped = dataclasses.replace(rules, bare_max_W=100.0, bare_layers=1)
    assert BR.check_layer(rules, AXIS, layer([[10.0, 5.0, 0.0, 5.0]], P=370.0)) == ([], [])
    e, _ = BR.check_layer(capped, AXIS, layer([[10.0, 5.0, 0.0, 5.0]], P=370.0, index=0))
    assert len(e) == 1 and "bare-plate" in e[0]
    assert BR.check_layer(capped, AXIS, layer([[10.0, 5.0, 0.0, 5.0]], P=370.0, index=1)) == ([], [])
    # NaN is refused, not passed
    e, _ = BR.check_layer(rules, AXIS, layer([[np.nan, 5.0, 0.0, 5.0]]))
    assert e


def test_make_inward_keeps_the_area_and_passes_enforce():
    prog = synthetic(3, size=10.0)
    enforce = dataclasses.replace(BackReflection(), direction="enforce")
    for k in range(3):
        lay = prog.layer(k)
        e, _ = BR.check_layer(enforce, AXIS, lay)
        assert e                                                      # the meander scans outward half the time
        new = BR.make_inward(lay, AXIS)
        assert BR.check_layer(enforce, AXIS, new) == ([], [])
        L0 = np.hypot(*(lay.segs[:, 2:] - lay.segs[:, :2]).T).sum()
        L1 = np.hypot(*(new.segs[:, 2:] - new.segs[:, :2]).T).sum()
        assert abs(L0 - L1) < 1e-6                                    # same marked length
        assert set(np.unique(new.power_W)) <= set(np.unique(lay.power_W))   # each piece keeps its vector's power
        assert (new.kind == 1).sum() == (lay.kind == 1).sum()         # contours untouched


def test_the_focus_ladder_runs_toward_the_axis():
    rules = dataclasses.replace(BackReflection(), direction="enforce")
    for x0 in (8.0, -13.0):
        assert BR.check_layer(rules, AXIS, ladder_layer(x0=x0)) == ([], [])


def test_inward_program_turns_every_layer_and_keeps_the_area():
    prog = synthetic(4, size=10.0)
    new, n = BR.inward_program(prog, AXIS)
    assert n > 0 and new.n_layers == prog.n_layers and new.source == prog.source
    enforce = dataclasses.replace(BackReflection(), direction="enforce")
    assert BR.check_program(enforce, AXIS, new, range(new.n_layers)) == ([], [])
    for k in range(prog.n_layers):
        a, b = prog.layer(k), new.layer(k)
        assert abs(np.hypot(*(a.segs[:, 2:] - a.segs[:, :2]).T).sum()
                   - np.hypot(*(b.segs[:, 2:] - b.segs[:, :2]).T).sum()) < 1e-6
        assert (b.kind == 1).sum() == (a.kind == 1).sum()
    again, n2 = BR.inward_program(new, AXIS)
    assert n2 == 0 and np.array_equal(again.segs, new.segs)             # a turned recipe stays as it is


def test_the_default_recipe_is_turned_inward_and_completes(rig):
    r = rig(prog=synthetic(3, size=10.0))
    s = r.run(3, finish=False)
    assert s["result"] == "complete", s.get("fault")
    assert any(e["code"] == "BR_RULE" and "turned toward the lens axis" in e["text"] for e in r.log.events)
    assert not any(e["kind"] == "warning" and e["code"] == "BR_RULE" for e in r.log.events)


def test_warn_mode_runs_outward_hatch_and_logs_it(rig):
    cfg = Config()
    cfg = dataclasses.replace(cfg, backref=dataclasses.replace(cfg.backref, direction="warn"))
    r = rig(cfg, prog=synthetic(3, size=10.0))
    s = r.run(3, finish=False)
    assert s["result"] == "complete", s.get("fault")
    assert any(e["kind"] == "warning" and e["code"] == "BR_RULE" for e in r.log.events)


def test_a_recipe_inside_the_keep_out_stops_before_the_purge(rig):
    prog = synthetic(3, size=10.0)
    s_ = prog.segs.copy()
    s_[:, [1, 3]] -= 12.0                                           # the square's front edge 13 mm from the axis
    prog = dataclasses.replace(prog, segs=s_)
    r = rig(prog=prog)
    s = r.run(3)
    assert s["result"] == "fault" and s["fault"]["code"] == "BR_RULE"
    assert S.PURGE.value not in s["states"]
    assert not r.w.emission


def test_enforce_refuses_outward_hatch_and_make_inward_fixes_it(rig):
    cfg = Config()
    cfg = dataclasses.replace(cfg, backref=dataclasses.replace(cfg.backref, direction="enforce"))
    prog = synthetic(2, size=10.0)
    s = rig(cfg, prog=prog).run(2)
    assert s["result"] == "fault" and s["fault"]["code"] == "BR_RULE"
    layers = [BR.make_inward(prog.layer(k), AXIS) for k in range(2)]
    ptr = np.r_[0, np.cumsum([len(x) for x in layers])]
    fixed = ScanProgram(np.vstack([x.segs for x in layers]), np.concatenate([x.kind for x in layers]),
                        np.concatenate([x.part for x in layers]), ptr, prog.meta, prog.source + " (inward)")
    s = rig(cfg, prog=fixed).run(2, finish=False)
    assert s["result"] == "complete", s.get("fault")


def test_no_arming_on_a_standing_back_reflection_alarm(rig):
    r = rig(prog=synthetic(2, size=10.0))
    r.w.laser_bits = 1 << 3
    s = r.run(2)
    assert s["result"] == "fault" and s["fault"]["code"] == "BACK_REFLECTION"
    assert "before arming" in s["fault"]["message"]
    assert not r.w.emission
