"""FT-1 as bought, on the joined program (request 1's done-when list, PR 683).

- C-01 (audit 7; audit 4's monitor_tcs_as_bought.py): a monitoring thermocouple with no probe yet can be marked absent
  (Thermal.absent_tcs, `--absent-tc`); otherwise the first reading of its open channel stops the run.
- Decision 5 is open (the percent O2 sensor, G6): the program runs both ways. `--no-pct` (PR 562's Gas.pct_fitted
  False) runs from the purge to the vent, and a hold's heater rule reads the trace cell when the percent sensor isn't
  there (PR 510's read the percent sensor alone).
"""
import json

import pytest

from ftctl.config import Config
from ftctl.faults import Code


def summary_of(text):
    return json.loads(text[text.index("\n{") + 1:])


def test_simulate_now_no_pct_runs_purge_to_vent_with_the_stage_tc_absent(tmp_path, capsys):
    from ftctl.__main__ import main
    rc = main(["simulate", "--now", "--no-pct", "--absent-tc", "stage", "--program", "synthetic", "--layers", "4",
               "--out", str(tmp_path), "--name", "c01"])
    text = capsys.readouterr().out
    s = summary_of(text)
    assert rc == 0 and s["result"] == "complete" and s["layers_done"] == 4, s.get("fault")
    states = s["states"]
    assert states.index("PURGE") < states.index("HEAT") < states.index("VENT") < states.index("SAFE_TO_OPEN")
    events = [json.loads(line) for line in (tmp_path / "c01-events.jsonl").read_text().splitlines()]
    warned = [e for e in events if e["kind"] == "warning" and e["code"] == "TC_ABSENT_STAGE"]
    assert len(warned) == 1 and "isn't watched" in warned[0]["text"]
    assert any(e["code"] == "TIMED_VENT" for e in events)              # no percent sensor: the vent is timed


def test_the_open_stage_channel_still_stops_a_run_that_doesnt_mark_it(rig):
    r = rig(Config().now_set())
    r.w.tc_open.add("stage")
    r.run(2, finish=False)
    f = r.summary["fault"]
    assert f["code"] == "TC_OPEN" and "'stage'" in f["message"]


def test_only_a_monitoring_thermocouple_can_be_marked_absent(rig):
    cfg = Config()
    cfg.thermal.absent_tcs = ("plate_C",)
    r = rig(cfg)
    r.run(2, finish=False)
    f = r.summary["fault"]
    assert f["code"] == "TC_OPEN" and "can't be marked absent" in f["message"]
    assert r.w.argon_used_L == 0.0


@pytest.mark.parametrize("pct", [True, False], ids=["percent sensor", "no percent sensor"])
def test_decision_5_a_hold_keeps_the_heaters_on_either_way(rig, pct):
    """A person's hold on layer 2 with the box inert: the heaters stay on through it with or without the percent
    sensor (without it the trace cell, sampling under its range, says the box is under Hold.heat_max_ppm)."""
    cfg = Config()
    cfg.gas.pct_fitted = pct
    cfg.hold.enabled = True
    r = rig(cfg)

    def ask(w):
        r.sup.request_hold("a look at the plate")
        w.at(w.clock.now() + 120.0, lambda w2: r.sup.request_resume())
    r.w.on_layer(1, ask)
    s = r.run(4, finish=False)
    assert s["result"] == "complete", s["fault"]
    assert [h["code"] for h in s["holds"]] == ["OPERATOR_HOLD"]
    ev = r.log.events
    i0 = next(i for i, e in enumerate(ev) if (e["kind"], e["code"]) == ("prompt", "HOLD"))
    i1 = next(i for i, e in enumerate(ev) if (e["kind"], e["code"]) == ("hold", "RESUME"))
    held = [(e["kind"], e["code"]) for e in ev[i0:i1]]
    assert ("hold", "HEAT_OFF") not in held and ("heaters", "OFF") not in held, held


@pytest.mark.parametrize("pct", [True, False], ids=["percent sensor", "no percent sensor"])
def test_decision_5_air_in_a_hold_turns_the_heaters_off_either_way(rig, pct):
    """Air into a hold (a hose off, not the lid): the heaters go off once the box is over Hold.heat_max_ppm, by the
    percent sensor, or without it by the trace cell reaching the top of its range."""
    cfg = Config()
    cfg.gas.pct_fitted = pct
    cfg.hold.enabled = True
    r = rig(cfg)

    def leak(w):
        r.sup.request_hold("a look at the plate")
        w.extra_leak_Lpm = 30.0
        w.at(w.clock.now() + 900.0, lambda w2: r.sup.request_stop())
    r.w.on_layer(1, leak)
    r.run(4, finish=False)
    assert r.summary["fault"]["code"] == Code.OPERATOR_STOP.value
    assert any((e["kind"], e["code"]) == ("hold", "HEAT_OFF") for e in r.log.events)
