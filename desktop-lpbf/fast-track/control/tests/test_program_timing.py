"""Each scan program's own mirror timing on the XY2-100 controller (PR 682 brought into PR 683; Sterling's Dec 31
request, part 2). The programs carry their sky-writing in their metadata (process/scan_rules.py SKYWRITING: run-in
1597.5 us, run-out 497.5 us, timelag 500 us). The supervisor passes it to Xy2Scan before anything moves, heats or arms,
and again before every list, so a fresh start, a layer redone after a hold and a take-up all run on it. A program
with no timing, or with timing the controller's limits don't allow, is refused before the laser can arm, by name.
Nothing here is a safety function.
"""
import math
import pathlib
import sys
from dataclasses import replace

import pytest

HERE = pathlib.Path(__file__).resolve().parent
PROCESS = HERE.parents[1] / "process"
sys.path.insert(0, str(HERE))

import xy2rig  # noqa: E402
from ftctl.config import Config  # noqa: E402
from ftctl.hw import xy2  # noqa: E402
from ftctl.scanprog import SKYWRITING, load_npz, synthetic  # noqa: E402

COUPONS = PROCESS / "out" / "build_first_coupons_15mm.npz"
PROGRAM_SKY = dict(run_in_s=1597.5e-6, run_out_s=497.5e-6, timelag_s=500e-6)


def with_sky(prog, sky="drop"):
    """The program with its sky-writing replaced ("drop": none at all)."""
    meta = dict(prog.meta)
    if sky == "drop":
        meta.pop("skywriting", None)
    else:
        meta["skywriting"] = sky
    return replace(prog, meta=meta)


def delays_and_moves(blob):
    """The list's LASER_DELAYS records (on, off in 0.5 us) and how many MOVE_ABS (sky-writing run-ins and -outs)."""
    recs = list(xy2.iter_records(blob))
    return [(a, b) for op, _flags, a, b in recs if op == xy2.LASER_DELAYS], sum(op == xy2.MOVE_ABS for op, *_ in recs)


@pytest.fixture(scope="module")
def coupons():
    return load_npz(COUPONS)


def test_the_programs_and_the_synthetic_one_carry_the_same_sky_writing(coupons):
    sys.path.insert(0, str(PROCESS))
    import scan_rules
    assert scan_rules.SKYWRITING == PROGRAM_SKY == SKYWRITING
    assert coupons.meta["skywriting"] == PROGRAM_SKY
    assert synthetic(2).meta["skywriting"] == PROGRAM_SKY


def test_a_build_runs_every_list_on_the_programs_sky_writing(coupons, tmp_path):
    """The driver is made with other sky-writing (the driver tests' 200 / 200 / 250 us): the program's replaces it
    before the purge, and every list the controller ran has the program's run-ins, run-outs and laser delays."""
    other = dict(run_in_s=200e-6, run_out_s=200e-6, timelag_s=250e-6)
    r = xy2rig.XyRig(coupons, tmp_path, scan_kw=dict(skywriting=other))
    s = r.run(range(2), finish=False)
    assert s["result"] == "complete", s["fault"]
    assert r.scan.sky == PROGRAM_SKY
    ev = r.events("recipe", "SCAN_TIMING")
    assert len(ev) == 1 and "run-in 1597.5 us, run-out 497.5 us, timelag 500 us" in ev[0]["text"]
    purge = [e for e in r.log.events if e["code"] == "PURGE" or "purge" in e["text"].lower()]
    assert purge and r.log.events.index(ev[0]) < r.log.events.index(purge[0])     # before the purge
    assert len(r.dev.executed) == 2
    for e in r.dev.executed:
        delays, moves = delays_and_moves(e["blob"])
        assert delays == [(1000, 1000)] and moves > 0


def test_a_program_without_timing_is_refused_before_the_laser_can_arm(coupons, tmp_path):
    r = xy2rig.XyRig(with_sky(coupons), tmp_path)
    s = r.run(range(2), finish=False)
    f = s["fault"]
    assert s["result"] == "fault" and f["code"] == "FIELD_LIMIT", f
    assert "carries no sky-writing" in f["message"] and "unmelted" in f["message"], f["message"]
    assert "purged, heated and marked nothing" in f["message"]
    assert r.dev.executed == [] and not r.dev.armed and not r.w.emission
    assert "laser_start" not in r.prompts and "scan_reset" not in r.prompts
    assert not [e for e in r.log.events if (e["kind"], e["code"]) == ("heaters", "ON")]
    assert "PURGE" not in [st.value for _, _, st, _ in r.sup.sm.history]


@pytest.mark.parametrize("sky, words", [
    (dict(PROGRAM_SKY, timelag_s=600e-6), "allows a laser-on delay of 0 to 500 us"),
    (dict(run_in_s=1597.5e-6, run_out_s=497.5e-6), "no timelag_s"),
    (dict(PROGRAM_SKY, settle_s=1e-4), "doesn't know settle_s"),
    (dict(PROGRAM_SKY, run_in_s=-1e-3), "run_in_s is -0.001"),
    (dict(PROGRAM_SKY, run_out_s=float("nan")), "run_out_s is nan"),
    (dict(PROGRAM_SKY, timelag_s=True), "timelag_s is True"),
    (dict(PROGRAM_SKY, run_in_s="1597.5 us"), "run_in_s is '1597.5 us'"),
    ([1597.5e-6, 497.5e-6, 500e-6], "not a table of times"),
])
def test_timing_the_controller_cant_use_is_refused_by_name(coupons, sky, words):
    card = xy2.Xy2Scan(Config(), coupons.timing(), link=xy2.FakeXy2Device(ticks_per_status=2000), heartbeat_hz=0,
                       reply_timeout_s=0.02)
    card.open()
    before = card.sky
    why = card.use_program(with_sky(coupons, sky))
    assert why is not None and words in why, why
    assert card.sky == before                          # unchanged: the supervisor stops the run on the refusal
    assert card.use_program(coupons) is None and card.sky == PROGRAM_SKY


def test_a_timelag_over_the_limits_block_stops_the_run_before_the_purge(coupons, tmp_path):
    r = xy2rig.XyRig(with_sky(coupons, dict(PROGRAM_SKY, timelag_s=600e-6)), tmp_path)
    s = r.run(range(2), finish=False)
    assert s["result"] == "fault" and s["fault"]["code"] == "FIELD_LIMIT"
    assert "timelag, 600 us" in s["fault"]["message"] and r.dev.executed == [] and not r.dev.armed


def test_a_run_in_that_leaves_the_field_is_a_refused_layer_not_a_crash(coupons, tmp_path):
    """A run-in typed in microseconds as seconds (1597.5 s): the moves leave the 16-bit field. The layer check names
    it, as it names any other rule, before the purge."""
    r = xy2rig.XyRig(with_sky(coupons, dict(PROGRAM_SKY, run_in_s=1597.5)), tmp_path)
    s = r.run(range(2), finish=False)
    assert s["result"] == "fault" and s["fault"]["code"] == "FIELD_LIMIT", s["fault"]
    assert "FIELD" in s["fault"]["message"] and "leaves the field" in s["fault"]["message"]
    assert r.dev.executed == [] and not r.dev.armed


def test_a_layer_redone_after_a_hold_runs_on_the_programs_sky_writing(coupons, tmp_path):
    """Hold on. The lid opens 0.3 s into layer 1's list and shuts a minute later; the simulated person resumes 200 s
    into the hold. Every list before and after the hold, the redone layer 1 too, has the program's timing, and the
    driver's sky-writing is set from the program again before each list (scanctl.load_list)."""
    cfg = Config()
    cfg.hold.enabled = True
    r = xy2rig.XyRig(coupons, tmp_path, cfg=cfg)
    r.w.auto_resume_s = 200.0

    def open_lid(rig):
        rig.w.lid_closed = False
        rig.w.at(rig.clock.now() + 60.0, lambda w: setattr(w, "lid_closed", True))
        rig.scan.sky = None                            # as if something had dropped it during the hold
    r.in_layer(1, 0.3, open_lid)
    sup = r.supervisor()
    r.w.resume_hooks[:] = [sup.request_resume]
    s = r.summary = sup.run([0, 1, 2], finish=False)
    assert s["result"] == "complete", s["fault"]
    assert [(h["layer"], h["code"]) for h in s["holds"]] == [(1, "INTERLOCK_OPEN")]
    assert len(r.dev.executed) == 4                    # 0, 1 cut short, 1 again, 2
    for e in r.dev.executed:
        delays, moves = delays_and_moves(e["blob"])
        assert delays == [(1000, 1000)] and moves > 0
    assert r.scan.sky == PROGRAM_SKY
    assert len(r.events("recipe", "SCAN_TIMING")) == 2  # set before the purge, and again after the hold dropped it


def test_the_rtc_style_delays_are_not_a_quiet_fallback():
    """Xy2Scan made with no sky-writing still builds RTC-style lists for bench scripts that call load_layer() with no
    program (the field calibration grid). The supervisor never runs a program that way: use_program() refuses a
    program without its own timing, and check_program() calls it before the layers are checked."""
    src = (HERE.parent / "ftctl" / "scanctl.py").read_text()
    body = src[src.index("def check_program("):src.index("def require_head(")]
    assert body.index("use_timing(sup)") < body.index("scan.layer_check(")
    load = src[src.index("def load_list("):src.index("def start_list(")]
    assert "use_timing(sup)" in load
    assert math.isclose(SKYWRITING["timelag_s"], 500e-6)
