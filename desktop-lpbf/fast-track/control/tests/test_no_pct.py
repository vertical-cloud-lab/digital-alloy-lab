"""Issue 544: FT-1 as bought under the $35,000 cap has no percent-range O2 transmitter on the exhaust (G6 waits until
after the first coupons; budget-35k/decisions.csv: "the lid opens after a timed air purge"). Its 4-20 mA channel is
then open by design, so Gas.pct_fitted False must not read as a lost signal. The trace cell opens on time, early enough
that a cell that is sampling reads high before the box falls; the tall module's flush and the heaters wait for the
cell's settled reading; and the vent is timed, with the cell isolated."""
import math
from dataclasses import replace

import pytest

from ftctl.config import Config
from ftctl.modules import MODULES
from ftctl.scanprog import synthetic
from ftctl.states import S


def no_pct(cfg):
    return replace(cfg, gas=replace(cfg.gas, pct_fitted=False))


def test_the_timed_numbers():
    g = no_pct(Config()).gas
    t_open = g.timed_trace_open_s()
    assert 95.0 < t_open < 110.0                                     # 103 s at 20 L/min through the diffuser
    # the fastest purge is at the top of the cell's range then; perfect mixing leaves about 5 %, study 3.4's slow
    # mixing about 13 %
    fastest = g.air_o2_ppm * math.exp(-t_open / 60 * g.purge_flow_Lpm / (g.purge_mixing_factor * g.box_volume_L))
    perfect = g.air_o2_ppm * math.exp(-t_open / 60 * g.purge_flow_Lpm / g.box_volume_L)
    slow = g.air_o2_ppm * math.exp(-t_open / 60 * g.purge_flow_Lpm / (g.mixing_factor * g.box_volume_L))
    assert fastest == pytest.approx(g.analyzer_range_ppm, rel=1e-9)
    assert 0.04e6 < perfect < 0.06e6 and 0.12e6 < slow < 0.14e6
    vent = g.timed_vent_s()
    assert 25 * 60 < vent < 32 * 60                                   # 28 min at ~10 L/min
    # even a slow-mixing vent of that length is past the lid's 19.5 %
    after = g.air_o2_ppm * (1.0 - math.exp(-vent / 60 * g.vent_flow_Lpm / (g.mixing_factor * g.box_volume_L)))
    assert after >= g.open_o2_ppm


def test_a_build_without_the_percent_sensor_purges_on_the_trace_cell_and_vents_on_time(rig):
    r = rig(no_pct(Config()), prog=synthetic(3, size=10.0))
    r.w.o2_reading = 20.0                                             # a working cell, sealed in argon since the last build
    s = r.run(3)
    assert s["result"] == "complete", s.get("fault")
    seq = s["states"]
    assert seq.index(S.VENT.value) < seq.index(S.SAFE_TO_OPEN.value)
    ev = {e["code"]: e for e in r.log.events}
    assert "no percent sensor: on time" in ev["TRACE_SAMPLE"]["text"]
    assert "TIMED_VENT" in ev
    g = r.cfg.gas
    assert g.timed_trace_open_s() + g.trace_settle_s <= s["times_s"]["purge_s"] < 10 * 60
    assert s["times_s"]["vent_s"] == pytest.approx(g.timed_vent_s(), abs=3.0)
    assert r.w.o2 >= g.open_o2_ppm                                   # the box really is at air when the lid may open
    assert s["sim"]["trace_cell_in_air_s"] == 0.0                     # through the diffuser, the cell never saw air


def test_the_same_build_with_the_sensor_is_unchanged(rig):
    r = rig(Config(), prog=synthetic(3, size=10.0))
    s = r.run(3)
    assert s["result"] == "complete", s.get("fault")
    assert not any(e["code"] == "TIMED_VENT" for e in r.log.events)
    assert "at " in next(e for e in r.log.events if e["code"] == "TRACE_SAMPLE")["text"]


def test_a_trace_cell_that_never_sees_the_box_stops_the_purge(rig):
    r = rig(no_pct(Config()), prog=synthetic(2, size=10.0))
    r.w.o2_reading, r.w.trace_valve_stuck = 20.0, True               # sealed in argon since the last build, and its
                                                                      # valve (or relay, or line) never opens
    r.run(2)
    assert r.summary["fault"]["code"] == "O2_HIGH"
    assert "isn't seeing the box" in r.summary["fault"]["message"]
    assert "no percent sensor" in r.summary["fault"]["message"]
    r.assert_safe()
    assert not r.log.layers


def test_a_lost_percent_signal_is_still_a_fault_when_the_sensor_is_fitted(rig):
    r = rig(Config(), prog=synthetic(2, size=10.0))
    r.w.loops_broken.add("o2_pct")
    r.run(2)
    assert r.summary["fault"]["code"] == "O2_HIGH"
    assert "o2_pct signal lost" in r.summary["fault"]["message"]


def test_the_tall_module_flushes_on_the_trace_cells_reading(rig):
    cfg = no_pct(Config().for_bed("v40"))
    r = rig(cfg, prog=synthetic(2, size=10.0))
    mo = cfg.motion
    boxes = []
    mv = r.m.piston.move_abs

    def move_abs(pos, *a, **k):
        if abs(pos - mo.piston_min_mm) < 1e-9:
            boxes.append((r.w.o2, r.sup.outputs.get("TRACE_SAMPLE")))
        return mv(pos, *a, **k)
    r.m.piston.move_abs = move_abs
    r.w.o2_reading = 20.0                                             # sealed in argon since the last build
    s = r.run(2, finish=False)
    assert s["result"] == "complete", s.get("fault")
    assert r.sup._trace_max > 2 * cfg.gas.trace_rise_ppm              # 5,600 ppm: the rise check has a wide margin
    assert len(boxes) == MODULES["v40"].deadleg_strokes
    assert all(cell for _, cell in boxes)                             # the cell open and settled ...
    assert all(ppm < cfg.gas.deadleg_below_pct * 1e4 for ppm, _ in boxes)   # ... and the box mostly argon
