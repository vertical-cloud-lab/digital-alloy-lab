"""A home in the middle of a build must bring the plate back to the height the layers were spread at (PR 689, the
final check of Dec 31).

Before this, every resume homed both stages, and the screw piston's Teensy zeroed its scale at every home. Its home
switch repeats to 0.10 mm by its spec sheet, which is three 30 um layers: the next spread could have been that much
too thick, or the blade that much into the part. Neither the tests nor the fault campaign saw it, because the model
of the firmware drew each home from +-1 um, and nothing checked where the plate really was.

Now: a piston that still has its reference isn't homed in a resume; one that lost it (the E-stop takes the stages'
power) is homed with the scale's zero kept, and its moves carry the home's shift; a home whose zero was lost ends the
build unless the switch has been measured to repeat within a third of a layer."""
import json
import pathlib

import pytest

from ftctl.config import Config
from ftctl.hw.stepdir import FakeController, FakeLink, StepDirAxis, parse_status
from ftctl.logger import BuildLog
from ftctl.supervisor import Supervisor

CONTROL = pathlib.Path(__file__).resolve().parents[1]
TOL_UM = 2.0                    # the scale's count is 0.49 um, and the pulse 1 um


def held_cfg():
    cfg = Config().now_set()
    cfg.hold.enabled = True
    return cfg


def list_heights(r):
    """The plate's true height (um, from the model of the firmware) as each list starts: [(layer, um)]."""
    out = []
    orig = r.m.scan.start

    def start():
        out.append((r.sup._loaded[0], r.w.axes["piston"].true_um))
        return orig()

    r.m.scan.start = start
    return out


def off_layer_um(r, heights):
    """Each list's plate height against its layer's, counted from the build's first list (um)."""
    k0, h0 = heights[0]
    lm = r.sup.prog.layer_mm * 1e3
    return [(k, h - (h0 - (k - k0) * lm)) for k, h in heights]


def homes(r):
    """The H requests the piston's controller gets: [the request]."""
    sent = []
    fc = r.w.axes["piston"]
    orig = fc.handle

    def handle(line):
        if line.startswith("H"):
            sent.append(line)
        return orig(line)

    fc.handle = handle
    return sent


def codes(r, kind):
    return [e["code"] for e in r.log.events if e["kind"] == kind]


def at_layer(r, k, fn, after_s=0.4):
    r.w.on_layer(k, lambda w: w.at(w.clock.now() + after_s, fn))


# ------------------------------------------------------------------------------------------ the driver and the model
def piston(seed=3, **kw):
    cfg = Config().now_set().screw
    for k, v in kw.items():
        setattr(cfg, k, v)
    import random
    t = [0.0]
    fc = FakeController(cfg, lambda: t[0], rng=random.Random(seed))
    ax = StepDirAxis(FakeLink(fc), cfg, sleep=lambda dt: t.__setitem__(0, t[0] + dt))

    def idle():
        while ax.busy():
            t[0] += 0.05
    return ax, fc, idle, t


def test_the_model_of_the_firmware_homes_within_the_switch_band_not_at_a_point():
    """The shared assumption this check found: the model drew each home from +-1 um. It now draws from the band the
    switch repeats to, so two homes differ by tens of micrometers, as the spec sheet allows."""
    found = []
    for seed in range(30):
        ax, fc, idle, _ = piston(seed)
        ax.home(wait=False)
        idle()
        found.append(fc.true_um)
    band = Config().screw.home_repeat_um
    assert band == 100.0
    assert max(found) - min(found) > 0.6 * band and all(abs(x) <= band / 2 for x in found)


def test_a_home_without_keep_moves_the_zero_and_one_with_keep_does_not():
    ax, fc, idle, t = piston()
    ax.home(wait=False)
    idle()
    assert ax.home_reference() == dict(kept=False, shift_um=0.0)
    ax.move_abs(7.5)
    idle()
    h0 = fc.true_um
    worst_kept = 0.0
    for _ in range(12):                              # an E-stop each time: the stages' power off and on
        fc.power_lost(t[0])
        fc.power_back()
        assert "WR" in ax.flags()
        ax.home(wait=False, keep=True)
        idle()
        ref = ax.home_reference()
        assert ref["kept"] is True
        assert ax.position() == pytest.approx(ref["shift_um"] / 1e3, abs=1e-9)       # pos 0, in the build's frame
        ax.move_abs(7.5)
        idle()
        assert abs(ax.following_error_um()) < 1.0    # the lag is read in the same frame
        worst_kept = max(worst_kept, abs(fc.true_um - h0))
    assert worst_kept < TOL_UM
    # and the old way, for the contrast: a plain home takes the switch as the zero
    worst_plain = 0.0
    for _ in range(12):
        ax.home(wait=False)
        idle()
        assert ax.home_reference()["kept"] is False
        ax.move_abs(7.5)
        idle()
        worst_plain = max(worst_plain, abs(fc.true_um - h0))
    assert worst_plain > 30.0                        # a whole layer


def test_a_zero_that_was_lost_is_not_kept():
    ax, fc, idle, t = piston()
    ax.home(wait=False, keep=True)                   # the first home: there is no zero to keep
    idle()
    assert ax.home_reference()["kept"] is False
    fc.scale_slip = True                             # the scale unreadable long enough to slip a pole pair
    ax.home(wait=False, keep=True)
    idle()
    assert ax.home_reference()["kept"] is False and not fc.scale_slip        # a new zero, said so
    ax.home(wait=False, keep=True)
    idle()
    assert ax.home_reference()["kept"] is True


def test_status_lines_of_three_firmware_ages_parse():
    assert parse_status("S 1 2 0 1 0 0 0 1 5 1 0")["kept"] is None                       # PR 510's: 11 fields
    assert parse_status("S 1 2 0 1 0 0 0 1 5 1 0 1")["kept"] is None                     # with STAGES_ON: 12
    s = parse_status("S 1 2 0 1 0 0 0 1 5 1 0 1 1 -53")
    assert (s["stg"], s["kept"], s["shift"]) == (1, 1, -53)
    with pytest.raises(ValueError):
        parse_status("S 1 2 0 1 0 0 0 1 5 1 0 1 1")                                      # 13: not a status


def test_a_firmware_from_before_the_kept_zero_says_it_cannot_tell():
    ax, fc, idle, _ = piston()
    fc.keeps = False
    ax.home(wait=False, keep=True)
    idle()
    assert ax.home_reference() == dict(kept=None, shift_um=0.0)


def test_the_firmware_and_its_model_agree_on_the_kept_zero():
    """The firmware isn't compiled here, so this pins its text: the status's two new fields, H's fourth argument, the
    zero kept only with a reference that hasn't slipped, and the scale read on the Teensy's own supply."""
    ino = (CONTROL / "firmware" / "steppiston" / "steppiston.ino").read_text()
    assert '"S %ld %ld %d %d %d %d %d %d %ld %d %d %d %d %ld"' in ino
    assert "scaleKept, (long)homeShift" in ino
    assert "op == 'H' && (n == 3 || n == 4)" in ino and "homeKeep = (n == 4 && d != 0)" in ino
    assert "if (homeKeep && scaleRef && !scaleSlip && scaleOk)" in ino
    assert "homeShift = scaleAbs - scaleZero;" in ino
    assert "millis() - scaleBadMs > SCALE_GAP_MS" in ino
    doc = (CONTROL / "ftctl" / "hw" / "stepdir.py").read_text()
    assert "<stg> <kept> <shift>" in doc and "H <fast> <slow> <backoff> [<keep>]" in doc


# ------------------------------------------------------------------------------------------ the program
def test_a_lid_hold_leaves_the_piston_where_it_is(rig):
    """The lid doesn't take the stages' power. The resume homes the recoater and not the piston, and the layer is
    spread again at exactly the height it was spread at."""
    r = rig(held_cfg())
    hs, sent = list_heights(r), homes(r)

    def lid(w):
        w.lid_closed = False
        w.at(w.clock.now() + 60.0, lambda w2: setattr(w2, "lid_closed", True))
        w.at(w.clock.now() + 90.0, lambda w2: r.sup.request_resume())

    at_layer(r, 2, lid)
    s = r.run(5, finish=False)
    assert s["result"] == "complete" and len(s["holds"]) == 1, s["fault"]
    assert len(sent) == 1 and len(sent[0].split()) == 4          # the start-up's home only, and it zeroes the scale
    assert "PISTON_KEPT" in codes(r, "info") and "PISTON_REHOMED" not in codes(r, "info")
    off = off_layer_um(r, hs)
    assert [k for k, _ in off] == [0, 1, 2, 2, 3, 4]
    assert max(abs(d) for _, d in off) < TOL_UM, off


def test_an_estop_hold_homes_the_piston_and_the_scale_puts_the_plate_back(rig):
    """The E-stop takes the stages' power, the Teensy clears homed, and the resume must home. The switch trips tens
    of micrometers from where it did; the scale's zero stands, the shift is logged, and the layer is spread again
    within 2 um of its height. The piston sinking 3 mm while unpowered changes nothing."""
    worst_shift = 0.0
    for seed in (1, 2, 3, 4):
        r = rig(held_cfg(), seed=seed)
        r.w.piston_sink_mm = 3.0
        hs, sent = list_heights(r), homes(r)

        def press(w, r=r):
            w.estop_ok = False
            w.at(w.clock.now() + 60.0, lambda w2: setattr(w2, "estop_ok", True))
            w.at(w.clock.now() + 90.0, lambda w2: r.sup.request_resume())

        at_layer(r, 2, press)
        s = r.run(5, finish=False)
        assert s["result"] == "complete" and len(s["holds"]) == 1, s["fault"]
        assert [len(x.split()) for x in sent] == [4, 5] and sent[1].split()[4] == "1"    # the resume's home keeps
        ev = [e for e in r.log.events if e["code"] == "PISTON_REHOMED"]
        assert len(ev) == 1 and ev[0]["kind"] == "info"
        worst_shift = max(worst_shift, abs(ev[0]["data"]["shift_um"]) if "data" in ev[0] else abs(ev[0]["shift_um"]))
        off = off_layer_um(r, hs)
        assert [k for k, _ in off] == [0, 1, 2, 2, 3, 4]
        assert max(abs(d) for _, d in off) < TOL_UM, (seed, off)
    assert worst_shift > 10.0        # the homes did differ: the scale, not luck, put the plate back


def test_the_same_estop_on_the_program_before_this_fix_is_a_layer_off(rig, monkeypatch):
    """The contrast: with the resume's home taken as the zero (keep ignored, as the firmware before this did), the
    same builds come back tens of micrometers off. This is what the simulation now shows and didn't."""
    worst = 0.0
    for seed in (1, 2, 3, 4):
        cfg = held_cfg()
        cfg.screw.home_repeat_um, cfg.screw.rehome_blind_um = 100.0, 1e9      # (go on blind, to see the height)
        r = rig(cfg, seed=seed)
        r.w.axes["piston"].keeps = False
        hs = list_heights(r)

        def press(w, r=r):
            w.estop_ok = False
            w.at(w.clock.now() + 60.0, lambda w2: setattr(w2, "estop_ok", True))
            w.at(w.clock.now() + 90.0, lambda w2: r.sup.request_resume())

        at_layer(r, 2, press)
        s = r.run(5, finish=False)
        assert s["result"] == "complete", s["fault"]
        worst = max(worst, max(abs(d) for _, d in off_layer_um(r, hs)))
    assert worst > 20.0


def test_a_mid_build_home_with_the_zero_lost_ends_the_build_for_a_look(rig):
    """A firmware that can't keep the zero (or a Teensy that was reset): the plate is back only as well as the switch
    repeats, 100 um against a 30 um layer. The build ends, nothing is spread, and a take-up needs --inspected."""
    r = rig(held_cfg())
    r.w.axes["piston"].keeps = False
    hs = list_heights(r)

    def press(w):
        w.estop_ok = False
        w.at(w.clock.now() + 60.0, lambda w2: setattr(w2, "estop_ok", True))
        w.at(w.clock.now() + 90.0, lambda w2: r.sup.request_resume())

    at_layer(r, 2, press)
    s = r.run(5, finish=False)
    assert s["result"] == "fault" and s["fault"]["code"] == "STAGE_FAULT", s
    assert "home switch repeats, 100 um" in s["fault"]["message"] and "layer of 30 um" in s["fault"]["message"]
    assert [k for k, _ in hs] == [0, 1, 2]                       # layer 2's first list, and none after the home
    st = json.loads(pathlib.Path(r.sup.state_path).read_text())
    assert st["fault"]["inspect"] is True and not st["fault"]["final"]


def test_a_switch_measured_to_repeat_within_a_third_of_a_layer_goes_on_with_a_warning(rig):
    cfg = held_cfg()
    cfg.screw.home_repeat_um = 8.0
    r = rig(cfg)
    r.w.axes["piston"].keeps = False
    hs = list_heights(r)

    def press(w):
        w.estop_ok = False
        w.at(w.clock.now() + 60.0, lambda w2: setattr(w2, "estop_ok", True))
        w.at(w.clock.now() + 90.0, lambda w2: r.sup.request_resume())

    at_layer(r, 2, press)
    s = r.run(5, finish=False)
    assert s["result"] == "complete", s["fault"]
    assert "PISTON_REHOMED" in codes(r, "warning")
    assert max(abs(d) for _, d in off_layer_um(r, hs)) <= 8.0 + TOL_UM


def test_a_kept_home_far_from_the_first_ends_the_build(rig):
    """The scale says the switch tripped 0.4 mm from where it did: the switch or its target has moved, or the scale
    slipped. Nothing is spread on that."""
    r = rig(held_cfg())
    fc = r.w.axes["piston"]
    hs = list_heights(r)

    def press(w):
        w.estop_ok = False
        fc.scale0_um += 400.0                        # (as if the scale had slipped, unnoticed)
        w.at(w.clock.now() + 60.0, lambda w2: setattr(w2, "estop_ok", True))
        w.at(w.clock.now() + 90.0, lambda w2: r.sup.request_resume())

    at_layer(r, 2, press)
    s = r.run(5, finish=False)
    assert s["result"] == "fault" and s["fault"]["code"] == "STAGE_FAULT"
    assert "over 300 um" in s["fault"]["message"]
    assert [k for k, _ in hs] == [0, 1, 2]


def test_a_take_up_by_a_new_run_keeps_the_zero_too(rig, tmp_path):
    """The build ends on a fault that isn't held (K8's supply lost), and `python -m ftctl resume` takes it up as a new
    run on the same machine. The new run knows nothing of the first one's homes: the Teensy does. The taken-up layer
    is spread within 2 um of its height."""
    cfg = held_cfg()
    r = rig(cfg, seed=5)
    hs = list_heights(r)

    def cut(w):
        w.stage_supply_ok = False
        w.at(w.clock.now() + 30.0, lambda w2: setattr(w2, "stage_supply_ok", True))

    at_layer(r, 2, cut)
    s = r.run(5, finish=False)
    assert s["result"] == "fault" and s["fault"]["code"] == "STAGE_FAULT"
    st = json.loads(pathlib.Path(r.sup.state_path).read_text())
    k = int(st["next_layer"])
    assert k == 2
    r.clock.sleep(120.0)
    r.w.auto_stages_on = True if hasattr(r.w, "auto_stages_on") else None
    sup2 = Supervisor(r.m, cfg, r.prog, BuildLog(tmp_path, r.clock, "taken-up"), r.clock)
    r.sup = sup2
    s2 = sup2.run([int(x) for x in st["layers"]], resume_layer=k, pickup=st.get("pickup"), finish=False)
    assert s2["result"] == "complete", s2["fault"]
    assert "PISTON_REHOMED" in [e["code"] for e in sup2.log.events if e["kind"] == "info"]
    off = off_layer_um(r, hs)
    assert [kk for kk, _ in off][:3] == [0, 1, 2] and off[-1][0] == 4
    assert max(abs(d) for _, d in off) < TOL_UM, off


def test_the_zabers_resume_as_before(rig):
    """The Zaber pair has no scale to keep a zero on: an E-stop's resume homes both, on the stage's own sensor."""
    cfg = Config()
    cfg.hold.enabled = True
    r = rig(cfg)

    def press(w):
        w.estop_ok = False
        w.at(w.clock.now() + 60.0, lambda w2: setattr(w2, "estop_ok", True))
        w.at(w.clock.now() + 90.0, lambda w2: r.sup.request_resume())

    at_layer(r, 2, press)
    s = r.run(5, finish=False)
    assert s["result"] == "complete", s["fault"]
    assert "STAGES_HOMED" in codes(r, "info") and "PISTON_REHOMED" not in codes(r, "info")


# ------------------------------------------------------------------------------------------ after an E-stop (the trace)
def test_an_estop_pressed_and_cleared_inside_a_lid_hold_still_homes_the_piston(rig):
    """FT-1 as bought has no E-stop input. The lid begins a hold (the chain open, the heaters off), and in it the
    E-stop is pressed, turned out again, and STAGES ON pressed, all before the resume is asked for. Nothing told the
    program: the chain was open already, K1 was off already, and K8 is back. The piston's Teensy cleared homed when
    K8 dropped, and that (WR) is what makes the resume home it, with the zero kept, instead of taking the piston as
    still referenced."""
    r = rig(held_cfg())
    hs, sent = list_heights(r), homes(r)
    fc = r.w.axes["piston"]

    def lid(w):
        w.lid_closed = False
        t = w.clock.now()
        w.at(t + 20.0, lambda w2: setattr(w2, "estop_ok", False))
        w.at(t + 30.0, lambda w2: setattr(w2, "estop_ok", True))
        w.at(t + 35.0, lambda w2: w2.press_stages_on())
        w.at(t + 60.0, lambda w2: setattr(w2, "lid_closed", True))
        w.at(t + 90.0, lambda w2: r.sup.request_resume())

    at_layer(r, 2, lid)
    s = r.run(5, finish=False)
    assert s["result"] == "complete" and len(s["holds"]) == 1, s["fault"]
    assert fc.homed and [len(x.split()) for x in sent] == [4, 5]             # homed again, with keep
    assert "PISTON_KEPT" not in codes(r, "info") and "PISTON_REHOMED" in codes(r, "info")
    assert max(abs(d) for _, d in off_layer_um(r, hs)) < TOL_UM


def test_a_home_cut_short_is_not_taken_for_a_home(rig):
    """K8's 24 V is lost while the start-up homes. The Teensy drops the home and answers "not busy"; the program used
    to take idle for homed and went on to the next move, which the controller refused. Now the home itself is the
    fault, and it says what to look at."""
    r = rig(Config().now_set())

    def cut(w):
        w.stage_supply_ok = False

    seen = {}
    orig = r.m.piston.home

    def home(*a, **kw):
        out = orig(*a, **kw)
        r.w.at(r.clock.now() + 1.0, cut)             # one second into the home
        seen["t"] = r.clock.now()
        return out

    r.m.piston.home = home
    s = r.run(3, finish=False)
    assert s["result"] == "fault" and s["fault"]["code"] == "STAGE_FAULT", s
    assert "t" in seen
    msg = s["fault"]["message"]
    assert msg.startswith("piston: its home didn't finish") and "STAGES ON" in msg, msg
    assert r.sup._stages_lost and not r.sup._stages_homed


# ------------------------------------------------------------------------------------------ the home switch itself
def test_a_home_switch_stuck_on_at_a_resume_ends_the_build_without_lifting_the_part(rig):
    """The E-stop in a build, and the piston's home switch fails on (or its wire is pulled) before the resume. A home
    sent then would lift the platen by the backoff, the part with it, into the recoater's path. The driver reads the
    scale first and refuses (hw/stepdir.py; on the firmware itself in test_steppiston_host.py), and the build ends
    with a stage fault that names the switch."""
    r = rig(held_cfg())
    fc = r.w.axes["piston"]
    sent = homes(r)
    seen = {}

    def press(w):
        w.estop_ok = False
        w.at(w.clock.now() + 30.0, lambda w2: (setattr(fc, "switch_stuck", True), seen.update(at=fc.true_um)))
        w.at(w.clock.now() + 60.0, lambda w2: setattr(w2, "estop_ok", True))
        w.at(w.clock.now() + 90.0, lambda w2: r.sup.request_resume())

    at_layer(r, 2, press)
    s = r.run(5, finish=False)
    assert s["result"] == "fault" and s["fault"]["code"] == "STAGE_FAULT", s["fault"]
    assert "home switch reads on" in str(s["fault"])
    assert len(sent) == 1                                   # the start-up's home only: no second H went out
    assert fc.true_um == pytest.approx(seen["at"], abs=0.5)  # and the platen is where the E-stop left it


def test_a_first_home_on_a_stuck_switch_is_a_fault_not_a_home(rig):
    r = rig(Config().now_set())
    r.w.axes["piston"].switch_stuck = True
    s = r.run(3, finish=False)
    assert s["result"] == "fault" and s["fault"]["code"] == "STAGE_FAULT", s["fault"]
    assert "home" in str(s["fault"]) and "FH" in str(s["fault"])
    assert not r.w.exposures                                 # nothing was scanned


def test_a_piston_whose_latch_was_cleared_at_the_resume_is_homed_with_keep(rig):
    """A lid hold in which the piston's controller latched a fault (here its watchdog: the PC quiet in a move).
    The resume clears it, which switches the driver off and on, and the controller still says "homed". The piston is
    not taken as referenced: it is homed, with the scale's zero kept, and the layer is spread at its height."""
    r = rig(held_cfg())
    hs, sent = list_heights(r), homes(r)
    fc = r.w.axes["piston"]

    def lid(w):
        w.lid_closed = False
        w.at(w.clock.now() + 20.0, lambda w2: setattr(fc, "err", 3))
        w.at(w.clock.now() + 60.0, lambda w2: setattr(w2, "lid_closed", True))
        w.at(w.clock.now() + 90.0, lambda w2: r.sup.request_resume())

    at_layer(r, 2, lid)
    s = r.run(5, finish=False)
    assert s["result"] == "complete" and len(s["holds"]) == 1, s["fault"]
    assert "STAGE_LATCH_CLEARED" in codes(r, "warning")
    assert [len(x.split()) for x in sent] == [4, 5]              # homed again, with keep
    assert "PISTON_KEPT" not in codes(r, "info") and "PISTON_REHOMED" in codes(r, "info")
    assert max(abs(d) for _, d in off_layer_um(r, hs)) < TOL_UM
