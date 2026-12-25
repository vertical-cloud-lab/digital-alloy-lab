"""The whole-machine review of the scan board (issue 551, study-rev-a1/review/system): one test for each finding that
this branch fixes, each run on the Python fake and on the firmware's C core.

None of this is a safety function. The scan board's permits and the firmware's checks protect the laser, the optics
and the build; people are protected by the interlock chain, which doesn't pass through this code.
"""
import pathlib
import sys

import pytest

from ftctl.config import Config
from ftctl.hw import xy2
from ftctl.hw.xy2 import FakeXy2Device, Xy2Scan

FW = pathlib.Path(__file__).resolve().parents[1] / "xy2-100" / "firmware" / "test"
sys.path.insert(0, str(FW))
import xy2core  # noqa: E402

HEALTHY = 0x7FBFA                 # control code 0-1-1, the status word 0xFDFD (MSB first), even parity
ALL_ONES = 0xFFFFF                # no head on J2, or the head's side unpowered: the board biases STATUS high


def device(kind: str, **kw):
    kw.setdefault("ticks_per_status", 2000)
    if kind == "core":
        if not xy2core.available():
            pytest.skip("no C compiler")
        return xy2core.CoreDevice(**kw)
    return FakeXy2Device(**kw)


def make(program, kind, dev=None, **kw):
    cfg = Config()
    dev = dev or device(kind)
    kw.setdefault("heartbeat_hz", 0)
    kw.setdefault("reply_timeout_s", 0.02)
    card = Xy2Scan(cfg, program.timing(), link=dev, **kw)
    card.open()
    return card, dev, cfg


BOTH = pytest.mark.parametrize("kind", ["fake", "core"])


# ---------------------------------------------------------------------------------------------------- S2
# Frames that are not a head's, whatever the mask says: a stuck line of either polarity, each fixed bit wrong, and
# the two status bytes differing. (Bit n of the status word is bit n + 1 of the 20-bit frame.)
NOT_A_HEAD = {"all ones": ALL_ONES, "all zeros": 0,
              "bit 9 reads 1": HEALTHY | 1 << 10, "bit 8 reads 0": HEALTHY & ~(1 << 9),
              "bit 1 reads 1": HEALTHY | 1 << 2, "bit 0 reads 0": HEALTHY & ~(1 << 1),
              "the two bytes differ": HEALTHY ^ 1 << 16}


@BOTH
@pytest.mark.parametrize("why", sorted(NOT_A_HEAD))
def test_s2_no_head_is_refused_with_no_mask_set(program, kind, why):
    """S2: with no status mask set anywhere (the state of a new board), ARM is refused while the STATUS frame isn't a
    head's, and "head OK" isn't reported."""
    card, dev, cfg = make(program, kind, status_mask=0)
    assert card.limits.status_mask_min == 0 and dev.cfg["status_mask"] == 0
    dev.set_inputs(head_raw=HEALTHY)
    assert card.status()["flags"] & xy2.FL_HEAD_OK
    card.arm()                                               # a healthy head: accepted
    card.disarm()
    dev.set_inputs(head_raw=NOT_A_HEAD[why])
    assert not card.status()["flags"] & xy2.FL_HEAD_OK
    with pytest.raises(xy2.Nak) as e:
        card.arm()
    assert e.value.code == xy2.HEAD
    card.load_layer(program.layer(0), cfg.laser)
    with pytest.raises(xy2.Nak) as e:
        card.start()                                         # start() arms first: the same refusal, and no list runs
    assert e.value.code == xy2.HEAD and not card.busy()
    assert not any(card.head_status().values())              # and the supervisor's own read says nothing is OK


@BOTH
@pytest.mark.parametrize("why", ["all ones", "all zeros", "bit 9 reads 1", "the two bytes differ"])
def test_s2_head_dying_in_a_list_stops_it_with_no_mask_set(program, kind, why):
    """S2: the head dies while a list runs and no mask is set: the controller's own poll stops the list and latches
    HEAD_STATUS, instead of marking on until the supervisor's 0.2 s check."""
    card, dev, cfg = make(program, kind, status_mask=0)
    dev.set_inputs(head_raw=HEALTHY)
    planned = card.load_layer(program.layer(0), cfg.laser)
    card.start()
    card.status()
    assert card.busy()
    dev.set_inputs(head_raw=NOT_A_HEAD[why])                 # the firmware's next 1 ms poll sees it
    st = card.status()
    assert st["fault"] == xy2.F_HEAD_STATUS and not st["flags"] & (xy2.FL_BUSY | xy2.FL_ARMED | xy2.FL_GATE_EN)
    rep = card.report()
    assert rep["end"] == 3 and rep["fault"] == xy2.F_HEAD_STATUS
    assert 0 < rep["ticks"] < card.last_run["ticks"] and planned["t_list"] > 0
    dev.set_inputs(head_raw=HEALTHY)                         # the head is back: a person clears the fault and re-arms
    card.reset_fault()
    card.arm()


@BOTH
def test_s2_default_mask_requires_power_and_temperature(program, kind):
    """S2: unless told otherwise the driver's CONFIG asks the controller for PowerOK and TempOK (both copies), the
    bits the supervisor itself requires, so the controller stops within its 1 ms poll when either drops. A frame with
    its fixed bits right and PowerOK low is a live head reporting a fault."""
    card, dev, cfg = make(program, kind)
    want = sum(1 << (b + 1) | 1 << (b + 9) for b in (card.status_bits["power"], card.status_bits["temp"]))
    assert dev.cfg["status_mask"] == want == card.status_mask
    for bit, key in ((7, "power"), (6, "temp")):
        low = HEALTHY & ~(1 << (bit + 1)) & ~(1 << (bit + 9))        # both copies low: the fixed bits still fit
        dev.set_inputs(head_raw=HEALTHY)
        assert card.head_status() == dict(pos_x=True, pos_y=True, temp=True, power=True)
        card.load_layer(program.layer(0), cfg.laser)
        card.start()
        card.status()
        assert card.busy()
        dev.set_inputs(head_raw=low)
        st = card.status()
        assert st["fault"] == xy2.F_HEAD_STATUS and not st["flags"] & xy2.FL_BUSY
        hs = card.head_status()
        assert not hs[key] and hs["pos_x"] and hs["pos_y"]
        dev.set_inputs(head_raw=HEALTHY)
        card.reset_fault()


@BOTH
def test_s2_where_the_status_word_sits_is_the_limits_blocks(program, kind):
    """The word's place in the 20-bit frame (status_shift) lives in the limits block, beside the mask the bench
    sets: a head whose frame differs from the documented one is a limits write with the SERVICE jumper, not a new
    firmware build. A value past 4 isn't a frame's, and the block is refused."""
    card, dev, cfg = make(program, kind, status_mask=0)
    assert card.limits.status_shift == 1 and card.limits.as_dict()["status_shift"] == 1
    new = xy2.Limits.unpack(card.limits.pack())
    new.status_shift = 0                                     # this head's word starts one bit later
    dev.service = True
    got = card.write_limits(new)
    dev.service = False
    assert got.status_shift == 0
    dev.set_inputs(head_raw=HEALTHY)                         # the documented frame no longer fits
    with pytest.raises(xy2.Nak) as e:
        card.arm()
    assert e.value.code == xy2.HEAD
    dev.set_inputs(head_raw=HEALTHY >> 1)
    card.arm()
    assert card.head_status() == dict(pos_x=True, pos_y=True, temp=True, power=True)
    bad = bytearray(xy2.default_limits().pack())
    bad[37] = 5
    bad[124:128] = xy2.struct.pack("<I", xy2.zlib.crc32(bytes(bad[:124])))
    with pytest.raises(ValueError):
        xy2.Limits.unpack(bytes(bad))
    if kind == "core":
        assert not xy2core.lib().t_limits_ok(bytes(bad))


def test_s2_c_and_python_agree_on_what_a_heads_frame_is():
    """The firmware's xy2_head_frame_ok() and the driver's head_frame_ok() decide alike, over every frame that has the
    fixed bits somewhere and a spread of others; and no place for the word lets a stuck line pass."""
    if not xy2core.available():
        pytest.skip("no C compiler")
    L = xy2core.lib()
    import random
    rng = random.Random(7)
    frames = [0, ALL_ONES, HEALTHY] + [xy2.head_frame(w << 8 | w, sh, c) for w in range(256) for sh in range(5)
                                       for c in (0, 0b011, 0b111)]
    frames += [rng.randrange(1 << 20) for _ in range(20000)]
    frames += [HEALTHY ^ 1 << b for b in range(20)]
    for sh in range(xy2.STATUS_SHIFT_MAX + 1):
        for raw in frames:
            assert bool(L.xy2_head_frame_ok(raw, sh)) == xy2.head_frame_ok(raw, sh), (hex(raw), sh)
        assert not xy2.head_frame_ok(ALL_ONES, sh) and not xy2.head_frame_ok(0, sh)
    assert xy2.head_frame() == HEALTHY and xy2.head_word(HEALTHY) == xy2.HEAD_OK_WORD
    # one flipped bit anywhere in the status word is caught (the control code and the parity slot aren't checked:
    # only Novanta's manual gives them)
    assert [b for b in range(20) if xy2.head_frame_ok(HEALTHY ^ 1 << b)] == [0, 17, 18, 19]


# ---------------------------------------------------------------------------------------------------- the supervisor
# S3, S4, S5, S11 and S12 are the supervisor's. They run on tests/xy2rig.py: the simulated machine, this driver, the
# controller (fake or C core) and the board's permit latch as logic between them.
import xy2rig  # noqa: E402
from ftctl import scanctl  # noqa: E402
from ftctl.faults import Code  # noqa: E402
from ftctl.hw.ipg import ylr_mode_faults  # noqa: E402
from ftctl.scanprog import synthetic  # noqa: E402


@pytest.fixture(scope="module")
def square():
    """A small program every layer of which passes the controller's rules (the committed ones don't: S12)."""
    return synthetic(80)


@pytest.fixture
def xyrig(square, tmp_path):
    def make(kind="fake", prog=None, **kw):
        if kind == "core" and not xy2core.available():
            pytest.skip("no C compiler")
        return xy2rig.XyRig(prog or square, tmp_path, kind, **kw)
    return make


def spy_laser(r):
    """Record the order of the laser's configure() and emission(True), and of the scan controller's ARM when the
    rig's driver exists already (after r.supervisor())."""
    calls = []
    m = r.m
    configure, emission = m.laser.configure, m.laser.emission
    scan = getattr(r, "scan", None)
    if scan is not None:
        arm = scan.arm

        def armed():
            arm()
            calls.append("ARM")
        scan.arm = armed

    def conf():
        calls.append("configure")
        configure()

    def emit(on):
        if on:
            calls.append("EMON")
        emission(on)
    m.laser.configure, m.laser.emission = conf, emit
    return calls


# ---------------------------------------------------------------------------------------------------- S3
@pytest.mark.parametrize("took, words", [({"EEC", "DLE", "ABF"}, ["modulation"]),
                                         ({"EMOD", "DLE", "ABF"}, ["analog power control"]),
                                         ({"DLE", "ABF"}, ["modulation", "analog power control"])])
def test_s3_emission_is_refused_unless_the_laser_took_its_mode(rig, took, words):
    """S3: configure() returns normally but the status word doesn't show modulation mode, or analog control: emission
    is never enabled, and the fault names what is off."""
    r = rig()
    calls = spy_laser(r)
    r.m.laser.configure = lambda: (calls.append("configure"), setattr(r.w, "laser_cfg", set(took)))[0]
    r.run(2)
    r.assert_safe()
    f = r.summary["fault"]
    assert f["code"] == "LASER_FAULT" and all(w in f["message"] for w in words)
    assert "before emission is enabled" in f["message"]
    assert calls.count("EMON") == 0 and not r.w.emission
    assert r.summary["layers_done"] == 0 and not r.w.markers


def test_s3_the_head_is_checked_before_the_laser_is_touched(rig):
    """S3: a head that isn't OK stops arm() before configure() and EMON, not after them."""
    r = rig()
    calls = spy_laser(r)
    r.w.head["power"] = False
    r.run(2)
    r.assert_safe()
    assert r.summary["fault"]["code"] == "SCANNER_FAULT"
    assert calls == []


def test_s3_a_mode_lost_while_armed_stops_the_build(rig):
    """S3: the mode bits are read again while armed (every second, 5 Hz in a scan): a laser that drops out of
    modulation mode under a live gate is a fault within that period."""
    r = rig()
    r.w.on_layer(1, lambda w: w.laser_cfg.discard("EMOD"))
    r.run(3)
    r.assert_safe()
    f = r.summary["fault"]
    assert f["code"] == "LASER_FAULT" and "modulation" in f["message"] and "while armed" in f["message"]
    assert r.summary["layers_done"] == 1


def test_s3_mode_bits_by_laser_and_power_source():
    from ftctl.hw.ylr_ac import IpgYlrAc

    ok = 1 << 12 | 1 << 4
    assert ylr_mode_faults(ok) == [] and len(ylr_mode_faults(0)) == 2
    assert "bit 12" in ylr_mode_faults(1 << 4)[0] and "bit 4" in ylr_mode_faults(1 << 12)[0]
    serial = IpgYlrAc(power_source="serial")                 # the set point over the link: bit 4 must be off
    assert serial.mode_faults(1 << 12) == [] and len(serial.mode_faults(ok)) == 1
    assert IpgYlrAc(power_source="analog").mode_faults(ok) == []


def test_s3_a_program_start_switches_emission_off(rig):
    """The review's item 5, point 13: after a host crash the laser may still be emission-enabled; connect() sends
    EMOFF before anything is purged or heated."""
    r = rig()
    r.w.emission = True
    r.sup.connect()
    assert not r.w.emission


# ---------------------------------------------------------------------------------------------------- S4
@BOTH
def test_s4_arm_asks_for_the_boards_reset_and_waits_for_permit(xyrig, kind):
    """S4: on this rig the board's latch is clear when a build starts (connect() shuts the sample valve, and the rig's
    latch follows it). arm() asks for the RESET press after the purge and waits for the controller's PERMIT flag;
    only then is the controller armed, the laser configured and emission enabled, in that order, and the build
    runs."""
    r = xyrig(kind)
    r.supervisor()
    calls = spy_laser(r)
    r.summary = r.sup.run([0, 1])
    assert r.summary["result"] == "complete", r.fault()
    assert r.prompts == ["safety_reset", "laser_start", "scan_reset"]
    t_press, took = r.presses[0]
    assert took and len(r.presses) == 1
    t = {e["code"]: e["t"] for e in r.log.events if e["kind"] in ("prompt", "scan", "armed")}
    assert t["scan_reset"] < t_press < t["CONTROLLER_READY"] <= t["EMON"]
    assert calls == ["ARM", "configure", "EMON"]
    assert [row["complete"] for row in r.log.layers] == [1.0, 1.0]
    # The review's F18: the button a person can reach is the station's; the board's own is inside its box
    text = r.events("prompt", "scan_reset")[0]["text"]
    assert text.startswith("arming: press PERMIT RESET at the station (on the bench: SW2 on the scan controller board)")
    assert "The permit was lost" not in text and "only when you know why" in text


@BOTH
def test_s4_a_press_that_never_comes_is_reported_by_name(xyrig, kind):
    """S4: nobody presses RESET. The run ends before the laser is configured, and the fault says what was waited
    for, instead of INTERNAL_ERROR from the first layer's ARM."""
    r = xyrig(kind, press_reset=False)
    calls = spy_laser(r)
    r.run([0, 1])
    f = r.fault()
    assert r.summary["result"] == "fault" and f["code"] == "RTC_ERROR"
    assert "PERMIT did not set" in f["message"] and "RESET was not pressed" in f["message"]
    assert calls == [] and not r.dev.armed and not r.dev.executed


@BOTH
def test_s4_missing_board_inputs_are_named(xyrig, kind):
    """S4: RESET can't take while one of the latch's inputs is false. With no host beat on IN4 (finding S1's state)
    the prompt says so, and the fault names it."""
    r = xyrig(kind)
    r.w.at(60.0, lambda w: setattr(r, "host_beat", False))   # lost in the purge (missing at the start: see below)
    r.run([0])
    f = r.fault()
    assert f["code"] == "RTC_ERROR" and "the host beat is missing (IN4" in f["message"]
    assert "scan_reset" not in r.prompts                     # no point asking for a press that can't take
    assert any("host beat" in e["text"] for e in r.events("prompt", "scan_permit_inputs"))
    r2 = xyrig(kind)
    r2.relay_stuck_open = True                               # the analyzer's relay never closes
    r2.run([0])
    assert r2.fault()["code"] == "O2_TIMEOUT" and "O2 analyzer's relay is open (IN1" in r2.fault()["message"]


@BOTH
def test_s4_permit_lost_in_the_pause_asks_for_reset_again(xyrig, kind):
    """S4 (F4): the analyzer's relay opens for 5 s in the pause after layer 0. The latch clears and the controller
    latches PERMIT. At layer 1's start the supervisor says why, asks for RESET again, clears the fault, re-arms, and
    the build goes on; before, layer 1 ended the build as INTERNAL_ERROR."""
    r = xyrig(kind)
    r.supervisor()
    dwell = r.sup.dwell

    def dwell_and_drop(why):
        if why == "after the scan" and r.sup.row["layer"] == 0:
            r.open_relay(5.0)
            r.sup.wait_until(lambda: False, 8.0)
        return dwell(why)
    r.sup.dwell = dwell_and_drop
    r.summary = r.sup.run([0, 1, 2])
    assert r.summary["result"] == "complete", r.fault()
    assert r.prompts.count("scan_reset") == 2 and [p[1] for p in r.presses] == [True, True]
    warn = r.events("warning", "SCAN_PERMIT")
    assert len(warn) == 1 and "layer 1" in warn[0]["text"] and "the O2 analyzer's relay opened" in warn[0]["text"]
    assert [row["complete"] for row in r.log.layers] == [1.0, 1.0, 1.0]
    again = r.events("prompt", "scan_reset")[1]["text"]          # F18: between layers the prompt carries the cause
    assert again.startswith("layer 1: press PERMIT RESET at the station")
    assert "The permit was lost since the last layer: the O2 analyzer's relay opened." in again


@BOTH
def test_f24_a_permit_that_comes_back_with_no_press_asked_for_is_said(xyrig, kind):
    """The review's F24: the analyzer's relay opens for 1 s in the pause after layer 0, so the latch clears and the
    controller latches PERMIT; then the latch sets again with nobody asked (a press nobody asked for, or the review's
    stuck button and supply dip). At layer 1's start the supervisor finds the permit set. Before, it logged "the
    board's RESET is needed again" and no prompt followed; now it says that the permit came back with no press asked
    for, in the log and to the operator, and the build goes on."""
    r = xyrig(kind)
    r.supervisor()
    dwell = r.sup.dwell

    def dwell_and_drop(why):
        if why == "after the scan" and r.sup.row["layer"] == 0:
            r.open_relay(1.0)
            r.sup.wait_until(lambda: False, 3.0)
            assert not r.latch and r.controller_fault() == "PERMIT"   # the latch cleared; the controller's fault
            r.latch = True                                       # set again, with no prompt
            r.step()
            r.sup.wait_until(lambda: False, 1.0)
        return dwell(why)
    r.sup.dwell = dwell_and_drop
    r.summary = r.sup.run([0, 1, 2])
    assert r.summary["result"] == "complete", r.fault()
    assert r.prompts.count("scan_reset") == 1 and r.prompts.count("scan_permit_no_press") == 1
    assert [p[1] for p in r.presses] == [True]
    warn = r.events("warning", "SCAN_PERMIT")
    assert len(warn) == 1 and "needed again" not in warn[0]["text"]
    assert "layer 1" in warn[0]["text"] and "the O2 analyzer's relay opened" in warn[0]["text"]
    assert "It reads set again, and this program asked for no RESET press" in warn[0]["text"]
    said = r.events("prompt", "scan_permit_no_press")
    assert len(said) == 1 and said[0]["text"].startswith(
        "layer 1: the scan board's permit came back with no RESET press asked for; if nobody pressed PERMIT RESET, "
        "its button or wire is stuck on.")
    assert "The permit was lost since the last layer: the O2 analyzer's relay opened." in said[0]["text"]
    ready = [e["text"] for e in r.events("scan", "CONTROLLER_READY")]
    assert any(t.startswith("layer 1: scan controller cleared its fault PERMIT") and "armed" in t for t in ready)
    assert [row["complete"] for row in r.log.layers] == [1.0, 1.0, 1.0]


# ---------------------------------------------------------------------------------------------------- S5
@BOTH
def test_s5_two_builds_in_a_row(xyrig, kind):
    """S5: two builds, one after the other, on a controller that is never restarted and a board whose permit follows
    the sample valve. The first leaves no fault behind (the controller is disarmed before the vent shuts the valve),
    and the second runs."""
    r = xyrig(kind)
    r.run([0, 1])
    assert r.summary["result"] == "complete", r.fault()
    assert r.controller_fault() == "" and not r.dev.armed and not r.latch    # vented: valve shut, latch cleared
    r.run([0, 1])
    assert r.summary["result"] == "complete", r.fault()
    assert r.summary["layers_done"] == 2 and r.prompts.count("scan_reset") == 2
    assert r.controller_fault() == "" and not r.dev.armed


@BOTH
def test_s5_a_fault_left_by_a_stopped_run_is_cleared_at_arm(xyrig, kind):
    """S5: the first run ends in an E-stop mid-layer, which leaves the controller with INTERLOCK latched. The next
    run's arm() clears it once the safety relay is reset, logs it, and builds."""
    r = xyrig(kind)

    def estop(rig):
        rig.w.estop_ok = False
    r.in_layer(1, 0.3, estop)
    r.run([0, 1])
    assert r.fault()["code"] == "INTERLOCK_OPEN" and r.controller_fault() == "INTERLOCK"
    r.w.estop_ok = True
    r.run([0, 1])
    assert r.summary["result"] == "complete", r.fault()
    ready = r.events("scan", "CONTROLLER_READY")
    assert len(ready) == 1 and "cleared its fault INTERLOCK" in ready[0]["text"]


@BOTH
def test_s5_a_fault_whose_cause_remains_is_named_before_emission(xyrig, kind):
    """S5: the controller's own SAFETY_OK input (IN3) stays low while the Pi's reads high (an open wire). The fault
    it holds can't be cleared, and arm() says so by name before the laser is configured."""
    r = xyrig(kind)
    r.in_layer(0, 0.3, lambda rig: setattr(rig.w, "estop_ok", False))
    r.run([0])
    assert r.fault()["code"] == "INTERLOCK_OPEN" and r.controller_fault() == "INTERLOCK"
    r.w.estop_ok = True                                      # the E-stop is released and the relay will reset,
    r.in3_broken = True                                      # but the controller's own input stays low
    r.supervisor()
    calls = spy_laser(r)
    r.summary = r.sup.run([0])
    f = r.fault()
    assert f["code"] == "INTERLOCK_OPEN" and "will not clear its INTERLOCK fault" in f["message"]
    assert "NAK INTERLOCK" in f["message"] and calls == []
    # the supervisor's own input reads closed, so the message points at the wire to IN3 (the review's F22)
    assert "SAFETY_OK input reads closed, so look at the wire from the safety relay to the board's IN3" in f["message"]


# ---------------------------------------------------------------------------------------------------- S11
@BOTH
@pytest.mark.parametrize("ms", [100, 150, 200, 250, 300, 350, 400, 450])
def test_s11_a_cut_layer_is_a_fault_under_its_own_name(xyrig, kind, ms):
    """S11: the board's O2 permit drops at eight moments in the last layer's list (the simulated world places each to
    within its 50 ms step). The controller cuts the list short and is at once "not busy". Every time, the layer is
    logged incomplete and the build ends with the real cause; before, 7 of 8 were logged complete and the build was
    reported complete."""
    r = xyrig(kind)
    r.in_layer(1, ms / 1000.0, lambda rig: rig.open_relay(5.0))
    r.run([0, 1])
    f = r.fault()
    assert r.summary["result"] == "fault" and f["code"] == "O2_HIGH", f
    assert "PERMIT" in f["message"] and "the O2 analyzer's relay opened" in f["message"]
    assert [row["complete"] for row in r.log.layers] == [1.0, 0.0] and r.summary["layers_done"] == 1
    rep = r.scan.layer_report()
    assert rep["end"] == "FAULT" and 0 < rep["frames"] < rep["planned"]
    assert abs(rep["frames"] * xy2.TICK - ms / 1000.0) < 0.12        # the list stopped where the permit dropped
    assert not r.events("list", "END")[1:]                   # only layer 0 has a list END


@BOTH
def test_s11_the_gate_on_time_limit_is_named(xyrig, kind):
    """S11: the latch clears with both permits true, which is what the board's gate-on time limit does."""
    r = xyrig(kind)
    r.in_layer(0, 0.2, lambda rig: rig.trip_dwell())
    r.run([0, 1])
    f = r.fault()
    assert f["code"] == "RTC_ERROR" and "gate-on time limit" in f["message"] and "PERMIT" in f["message"]
    assert r.log.layers[0]["complete"] == 0.0 and r.summary["layers_done"] == 0


@BOTH
def test_s11_the_report_is_logged_with_each_layer(xyrig, kind):
    r = xyrig(kind)
    r.run([0, 1])
    assert r.summary["result"] == "complete"
    for row in r.log.layers:
        assert row["scan_end"] == 1.0 and row["scan_frames"] == row["scan_frames_planned"] > 0
    reps = r.events("list", "REPORT")
    assert len(reps) == 2 and all(e["data"]["end"] == "END" and e["data"]["frames"] == e["data"]["planned"]
                                  for e in reps)
    from ftctl.logger import read_h5
    h5 = read_h5(r.summary["files"]["hdf5"])                 # and in the build file
    assert list(h5["layers"]["scan_end"]) == [1.0, 1.0]
    assert list(h5["layers"]["scan_frames"]) == [row["scan_frames"] for row in r.log.layers]
    assert list(h5["layers"]["scan_frames_planned"]) == [row["scan_frames_planned"] for row in r.log.layers]


def test_s11_a_card_with_no_report_is_left_alone(rig):
    """The RTC cards and the simulated card keep no such report: the new steps do nothing for them."""
    r = rig()
    assert r.m.scan.controller() is None and r.m.scan.layer_report() is None
    assert r.m.scan.layer_check(r.prog.layer(0)) is None
    r.run(2)
    assert r.summary["result"] == "complete" and not r.log.events == []
    assert all(e["code"] != "scan_reset" for e in r.log.events)


@BOTH
def test_s11_the_list_after_a_cut_one_is_planned_from_where_the_mirrors_stopped(square, kind):
    """Found by the joined test with PR 510's hold (S13, tests/test_xy2_pr510.py): after a list that was cut short
    the mirrors are not at the park point, and the driver planned the next list's first jump from there. That list's
    report then came out a few frames off its plan, which the check above reads as a cut layer, so the redo of a held
    layer was held again. The plan now starts from the position the controller reports."""
    card, dev, cfg = make(square, kind)
    lay = square.layer(0)
    card.load_layer(lay, cfg.laser)
    card.start()
    for _ in range(5):
        card.status()                                        # 20 ms of the list for each STATUS
    card.stop()
    cut = card.layer_report()
    assert cut["end"] == "STOP" and 0 < cut["frames"] < cut["planned"]
    assert (card.status()["x"], card.st["y"]) != card.park()
    card.reset_fault()
    card.load_layer(lay, cfg.laser)
    card.start()
    for _ in range(1000):
        if not card.busy():
            break
    rep = card.layer_report()
    assert rep["end"] == "END" and rep["frames"] == rep["planned"], rep
    assert (card.status()["x"], card.st["y"]) == card.park()   # and a list that ran to its END leaves the beam parked


@BOTH
@pytest.mark.parametrize("k", [0, 1])
def test_s11_a_permit_lost_after_the_last_frame_is_not_the_layers(xyrig, kind, k):
    """The review's F20, a fault in this fix: the board's latch clears in the moment after layer k's last frame and
    before the supervisor reads the report. The report says END with every frame, so the layer is complete; the
    fault belongs to the pause, where the next layer's start asks for RESET again. Before, the build ended with "cut
    the list short (END after N of N frames)"."""
    r = xyrig(kind)
    r.supervisor()
    busy, seen = r.scan.busy, []

    def busy_then_drop():
        b = busy()
        if not b and r.sup.scanning and r.sup.row["layer"] == k and not seen:
            seen.append(r.clock.now())
            r.trip_dwell()                                   # the latch clears with its inputs true
        return b
    r.scan.busy = busy_then_drop
    r.summary = r.sup.run([0, 1])
    assert seen and r.summary["result"] == "complete", r.fault()
    assert [(row["complete"], row["scan_end"]) for row in r.log.layers] == [(1.0, 1.0), (1.0, 1.0)]
    w = r.events("warning", "SCAN_FAULT_AFTER_END")
    assert len(w) == 1 and f"layer {k}:" in w[0]["text"] and "fault PERMIT" in w[0]["text"]
    assert r.prompts.count("scan_reset") == (2 if k == 0 else 1)     # asked again only if a layer follows
    assert not r.dev.armed                                   # and the run still ends with the controller disarmed


@BOTH
def test_s11_a_list_cut_a_tenth_of_a_second_short_is_still_a_cut_layer(xyrig, kind):
    """F20's other side: the same loss 0.1 s before the list's END is the layer's own, and ends the build."""
    r = xyrig(kind)
    r.supervisor()
    planned = {}
    load = r.scan.load_layer

    def load_and_note(layer, laser_cfg=None):
        planned.update(load(layer, laser_cfg))
        return planned
    r.scan.load_layer = load_and_note
    r.in_layer(1, 0.0, lambda rig: rig.w.at(rig.clock.now() + planned["t_list_xy2"] - 0.1, lambda w: rig.trip_dwell()))
    r.summary = r.sup.run([0, 1])
    f = r.fault()
    assert r.summary["result"] == "fault" and f["code"] == "RTC_ERROR" and "fault PERMIT" in f["message"], f
    assert [row["complete"] for row in r.log.layers] == [1.0, 0.0]
    rep = r.scan.layer_report()
    assert rep["end"] == "FAULT" and 0 < rep["planned"] - rep["frames"] <= 0.2 / xy2.TICK


# ---------------------------------------------------------------------------------------------------- S12
def tight_limits(gate_ticks=50):
    lim = xy2.default_limits()
    for b in lim.beds:
        b["gate_on_max"] = gate_ticks                        # 0.5 ms: every hatch line of the square is longer
    return lim.pack()


@BOTH
def test_s12_refused_layers_stop_the_build_before_the_purge(xyrig, kind):
    """S12: a program with layers the controller's rules refuse is stopped at check_recipe(), before the purge, with
    the layer, the rule and the record; before, it purged, heated, marked the layers up to the first refused one and
    ended as INTERNAL_ERROR."""
    r = xyrig(kind, flash=tight_limits())
    r.run([0, 1, 2])
    f = r.fault()
    assert r.summary["result"] == "fault" and f["code"] == "FIELD_LIMIT", f
    assert "would refuse 3 of 3 layers" in f["message"] and "layer 0: GATE_LONG at record" in f["message"]
    assert "MARK_ABS" in f["message"]
    states = [e["code"] for e in r.events("state")]
    assert "PURGE" not in states and "HEAT" not in states and not r.prompts
    assert not r.dev.executed and r.summary["layers_done"] == 0
    assert not any(r.m.io.out[k] for k in ("ARGON", "ARGON_LOW", "HEAT_EN"))


@BOTH
def test_s12_a_list_refused_at_a_layer_is_named(xyrig, kind):
    """Should a layer change after the recipe check (a closed-loop change), the refusal at load is a fault that names
    the rule and the record, not INTERNAL_ERROR."""
    r = xyrig(kind)
    r.supervisor()
    arm = r.sup.arm

    def arm_then_tighten():
        arm()
        r.scan.limits.beds[0]["gate_on_max"] = 50            # after the recipe check: the driver's own check at load
    r.sup.arm = arm_then_tighten
    r.summary = r.sup.run([0, 1])
    f = r.fault()
    assert f["code"] == "FIELD_LIMIT" and "layer 0: the scan card did not take the list" in f["message"]
    assert "GATE_LONG at record" in f["message"] and not r.dev.executed
    assert Code.FIELD_LIMIT == scanctl.code_for("LIMIT") == scanctl.code_for("TOO_LONG")   # as before the purge


def test_s12_the_committed_program_is_refused_at_the_start(program, tmp_path):
    """The process worker's committed program, if it is on this machine: the controller refuses some of its layers
    (S12; fixing the program is issue 550's), and the build now says so before the purge."""
    r = xy2rig.XyRig(program, tmp_path, "fake")
    r.supervisor()
    r.scan.open()
    layers = list(range(min(program.n_layers, 12)))
    bad = [k for k in layers if r.scan.layer_check(r.sup.prog.layer(k))]
    if not bad:
        pytest.skip("every layer of this program passes the controller's rules")
    r.summary = r.sup.run(layers)
    f = r.fault()
    assert f["code"] == "FIELD_LIMIT" and f"would refuse {len(bad)} of {len(layers)} layers" in f["message"]
    assert f"the first is layer {bad[0]}" in f["message"] and not r.dev.executed


# ---------------------------------------------------------------------------------------------------- B1
import struct  # noqa: E402
import zlib  # noqa: E402

import numpy as np  # noqa: E402

from ftctl.scanprog import Layer  # noqa: E402

# The board's own gate-on time limit at the short end of its parts' tolerances, and the committed programs' longest
# gate-on runs on this path. All simulated: scan-controller/sim/spice/README.md §4 and the review's
# checks/gate_on_runs.py.
SHORTEST_S = {"JP2 open": 0.0753, "JP2 fitted": 0.3236}
LONGEST_RUN_S = {"d40": 0.05024, "t3": 0.29272}
MARK_MM = {"d40": 30.0, "t3": 100.0}


def jp2_fitted(dwell_s=SHORTEST_S["JP2 fitted"]) -> bytes:
    """The limits block the bench writes for a board whose time limit measured dwell_s with JP2 fitted."""
    return xy2.default_limits(board_dwell_s=dwell_s).pack()


def one_mark(kind, bed, ms, flash=b"default"):
    """One straight mark through the field's center that holds the gate on for about `ms`, as records for `bed`."""
    cfg = Config().for_bed(bed)
    dev = device(kind, flash=flash, ticks_per_status=20000)
    card = Xy2Scan(cfg, synthetic(1).timing(), link=dev, bed=bed, heartbeat_hz=0, reply_timeout_s=0.02)
    card.open()
    h = MARK_MM[bed] / 2
    lay = Layer(0, 0.03, np.array([[-h, 0.0, h, 0.0]]), np.array([200.0]), np.array([2 * h / (ms / 1e3)]),
                np.array([1], np.uint8), np.array([0], np.uint8))
    return card, dev, cfg, lay, card.build_records(lay)[0]


def gate_ms(lim, name):
    return {b["name"]: b["gate_on_max"] for b in lim.beds}[name] * xy2.TICK * 1e3


def test_b1_every_beds_limit_is_under_the_boards_own_time():
    """B1: the built-in gate-on limits were the board's nominal times (100 ms, and 400 ms for the T3 bed against a
    nominal 430 ms), over what a board at the short end of its tolerance passes (75.3 ms, and 323.6 ms with JP2
    fitted). Now a limits block is made for a stated board time, every bed's limit is at most 0.9 of it, and with no
    time stated it is made for the shortest a board could have with JP2 open."""
    lim = xy2.default_limits()
    assert lim.board_gate_max * xy2.TICK == pytest.approx(SHORTEST_S["JP2 open"])
    for dwell in (None, 0.0753, 0.100, 0.1336, 0.3236, 0.3300, 0.430, 0.5744):
        lim = xy2.default_limits(board_dwell_s=dwell)
        board_ms = (dwell or SHORTEST_S["JP2 open"]) * 1e3
        assert lim.board_gate_max * xy2.TICK * 1e3 == pytest.approx(board_ms)
        assert xy2.Limits.unpack(lim.pack()).board_gate_max == lim.board_gate_max
        for b in lim.beds:
            assert b["gate_on_max"] * xy2.TICK * 1e3 <= 0.9 * board_ms + 1e-9, (dwell, b["name"])
        for name in ("d40", "d25", "s2cal"):                 # the round beds' programs fit on every board
            assert gate_ms(lim, name) > LONGEST_RUN_S["d40"] * 1e3
    # The T3 bed: its contours fit only on a board measured with JP2 fitted, and not on one at the very short corner
    assert gate_ms(xy2.default_limits(), "t3") < SHORTEST_S["JP2 open"] * 1e3 < LONGEST_RUN_S["t3"] * 1e3
    assert gate_ms(xy2.default_limits(board_dwell_s=0.3236), "t3") < LONGEST_RUN_S["t3"] * 1e3
    for dwell in (0.3260, 0.430, 0.5744):
        assert LONGEST_RUN_S["t3"] * 1e3 < gate_ms(xy2.default_limits(board_dwell_s=dwell), "t3") <= 300.0 + 1e-9
    with pytest.raises(xy2.Xy2Error):
        xy2.default_limits(board_dwell_s=0.0)


@BOTH
@pytest.mark.parametrize("bed, ms", [("d40", 80), ("d40", 95), ("t3", 330), ("t3", 360), ("t3", 390)])
def test_b1_a_gate_longer_than_a_short_board_passes_is_refused(kind, bed, ms):
    """B1: one straight mark that holds the gate on for longer than a short-running board passes was accepted and run
    by the controller (the review's checks/gate_on_runs.py: 330, 360 and 390 ms on the T3 bed). It is refused now when
    the list is loaded, by the host's check and by the controller's own, also with the block written for the shortest
    board that has JP2 fitted."""
    for dwell in (None, SHORTEST_S["JP2 fitted"]) if bed == "t3" else (None,):
        card, dev, cfg, lay, blob = one_mark(kind, bed, ms, b"default" if dwell is None else jp2_fitted(dwell))
        with pytest.raises(xy2.Nak) as e:
            card.upload(1, blob)                             # past the host's check: the controller's own
        assert (e.value.code, e.value.rule) == (xy2.LIMIT, xy2.R_GATE_LONG) and dev.lists[1] is None
        assert card.check(blob) == (xy2.R_GATE_LONG, e.value.index)
        text = card.layer_check(lay)
        assert "GATE_LONG at record" in text and "the board's own time limit as" in text
        with pytest.raises(xy2.Xy2Error):
            card.load_layer(lay, cfg.laser)


@BOTH
@pytest.mark.parametrize("bed, ms, dwell", [("d40", 60, None), ("t3", 60, None), ("t3", 285, 0.3236),
                                            ("t3", 295, 0.430)])
def test_b1_a_gate_the_board_passes_still_runs(kind, bed, ms, dwell):
    """What every board of that kind passes still runs to END, and the gate's longest run in the controller's report
    is under the block's board time by a tenth or more."""
    card, dev, cfg, lay, blob = one_mark(kind, bed, ms, b"default" if dwell is None else jp2_fitted(dwell))
    card.load_layer(lay, cfg.laser)
    card.start()
    for _ in range(100):
        if not card.busy():
            break
    rep = card.layer_report()
    assert rep["end"] == "END" and not rep["fault"], rep
    assert rep["gate_longest_s"] == pytest.approx(ms / 1e3, abs=0.002)
    assert rep["gate_longest_s"] <= 0.9 * card.limits.board_gate_max * xy2.TICK


@BOTH
def test_b1_a_bed_whose_limit_is_not_under_the_boards_time_takes_no_list(kind):
    """The limits block carries the installed board's own time limit, and a bed whose gate-on limit is not below it
    takes no list (rule GATE_BOARD): a block edited by hand, or one with the T3 bed's 300 ms on a board whose time was
    measured with JP2 open. The other beds of the same block are not affected."""
    lim = xy2.default_limits()
    lim.beds[1]["gate_on_max"] = xy2.BED_GATE_NEED["t3"]
    card, dev, cfg, lay, blob = one_mark(kind, "t3", 20, lim.pack())
    assert card.check(blob) == (xy2.R_GATE_BOARD, 1)
    with pytest.raises(xy2.Nak) as e:
        card.upload(1, blob)
    assert (e.value.code, e.value.rule, e.value.index) == (xy2.LIMIT, xy2.R_GATE_BOARD, 1) and dev.lists[1] is None
    text = card.layer_check(lay)
    assert text.startswith("GATE_BOARD for bed 1") and "300.0 ms" in text and "75.3 ms" in text
    card, dev, cfg, lay, blob = one_mark(kind, "d40", 20, lim.pack())
    assert card.check(blob) is None
    card.upload(1, blob)
    for gmax, bad in ((lim.board_gate_max, (xy2.R_GATE_BOARD, 0)), (lim.board_gate_max - 1, None)):
        lim.beds[0]["gate_on_max"] = gmax                    # equal is refused; one tick under passes
        assert xy2.check_list(blob, lim, 0) == bad
        if kind == "core":
            assert xy2core.check_list(blob, lim, 0) == bad


@BOTH
def test_b1_a_block_without_the_boards_time_is_not_a_limits_block(kind):
    """A block with no board time (zero: one written before the field existed) is not well formed, in Python and in
    C, so the controller stays on its built-in defaults and refuses ARM until a block with the board's time is
    written."""
    raw = bytearray(xy2.default_limits().pack())
    struct.pack_into("<I", raw, 120, 0)
    struct.pack_into("<I", raw, 124, zlib.crc32(bytes(raw[:124])))
    with pytest.raises(ValueError):
        xy2.Limits.unpack(bytes(raw))
    dev = device(kind, flash=bytes(raw))
    card = Xy2Scan(Config(), synthetic(1).timing(), link=dev, heartbeat_hz=0, reply_timeout_s=0.02)
    card.open()
    assert card.pong["limits_state"] != 0 and not card.status()["flags"] & xy2.FL_LIMITS_VALID
    with pytest.raises(xy2.Nak):
        card.arm()
    assert card.limits.board_gate_max == xy2.BOARD_GATE_DEFAULT      # the built-in defaults, reported as such


@BOTH
def test_b1_the_build_stops_before_the_purge_and_not_at_the_boards_timer(xyrig, kind):
    """B1 on the whole machine: a 20 mm square's contour holds the gate on for 99 ms. The old 100 ms limit accepted
    it, and a board whose timer runs short (75.3 ms) would have cut it in the first layer, after the purge and the
    heat-up. Now its layers are refused at the recipe check, and the message gives the bed's limit and the board's
    time."""
    r = xyrig(kind, prog=synthetic(2, size=20.0))
    r.run([0, 1])
    f = r.fault()
    assert r.summary["result"] == "fault" and f["code"] == "FIELD_LIMIT", f
    assert "would refuse 2 of 2 layers" in f["message"] and "GATE_LONG at record" in f["message"]
    assert "67.8 ms" in f["message"] and "75.3 ms" in f["message"]
    assert "PURGE" not in [e["code"] for e in r.events("state")] and not r.dev.executed


# ---------------------------------------------------------------------------------------------------- F23
# The review's note on the S2 fix: with the fixed bits always required, one bad status frame at one 1 ms poll ends a
# build, and nothing said how often a frame fails. From firmware 2.0.4 the controller counts the head's frames and
# the ones that fail its check, and STATUS reports both, with the last frame that failed. The controller still stops
# on the first bad frame its poll sees: whether it should wait for more is a bench question these counts answer.
import dataclasses  # noqa: E402
import math  # noqa: E402
import types  # noqa: E402

ONE_BIT_OFF = HEALTHY ^ 1 << 5    # a head's frame with one bit of the status word wrong: its two bytes differ
PER_STATUS = 2001                 # frames between two STATUS replies here: 2000 a STATUS, and the one after a packet


@BOTH
def test_f23_status_counts_the_heads_frames_and_the_ones_that_fail(program, kind):
    """STATUS carries the frames read, the frames that failed the check and the last one that failed. A frame that
    is not a head's is counted whether or not the controller is armed, and both controllers count alike."""
    card, dev, cfg = make(program, kind, status_mask=0)
    a, b = card.status(), card.status()
    assert a["head_bad_frames"] == b["head_bad_frames"] == 0 and b["head_bad_raw"] is None
    assert b["head_frames"] - a["head_frames"] == PER_STATUS
    dev.set_inputs(head_raw=ONE_BIT_OFF)                     # disarmed: nothing to stop, and nothing latched
    c = card.status()
    assert c["fault"] == 0 and c["head_bad_frames"] == PER_STATUS and c["head_bad_raw"] == ONE_BIT_OFF
    assert c["head_frames"] - b["head_frames"] == PER_STATUS + 1
    dev.set_inputs(head_raw=HEALTHY)
    d = card.status()
    assert d["head_bad_frames"] == PER_STATUS + 1 and d["head_bad_raw"] == ONE_BIT_OFF
    e = card.status()
    assert e["head_bad_frames"] == d["head_bad_frames"] and e["head_frames"] - d["head_frames"] == PER_STATUS


@BOTH
def test_f23_the_frame_that_stopped_a_list_is_named_afterwards(program, kind):
    """One bit wrong for one poll while a list runs: the controller stops as it did before (it acts on the first
    bad frame its poll sees). With the head healthy again, the driver's summary now says which frame failed and what
    was wrong with it; before, the fault had no cause to show once the next frame was good."""
    card, dev, cfg = make(program, kind, status_mask=0)
    card.load_layer(program.layer(0), cfg.laser)
    card.start()
    n0 = card.status()["head_bad_frames"]
    assert card.busy() and n0 == 0
    dev.set_inputs(head_raw=ONE_BIT_OFF)
    dev.set_inputs(head_raw=HEALTHY)
    c = card.controller()
    assert c["fault"] == "HEAD_STATUS" and not c["busy"] and not c["armed"]
    assert c["head_bad_frames"] == 1 and c["head_last_bad"] == f"STATUS frame 0x{ONE_BIT_OFF:05X}: the status " \
                                                               "word's two bytes differ"
    assert "reads healthy now; the last one that failed the check was " + c["head_last_bad"] in c["note"]
    assert "the last one that failed" in scanctl.describe(c)
    card.reset_fault()
    assert "failed the check" not in card.controller()["note"]          # the note belongs to the fault


def test_f23_frames_that_fail_between_two_polls_are_counted(program):
    """What the 1 ms poll cannot see: it looks at one frame in about a hundred. Core 1 hands every frame it reads to
    the core, so frames that fail between two polls are in the count while the list runs on with no fault."""
    card, dev, cfg = make(program, "core", status_mask=0)
    card.load_layer(program.layer(0), cfg.laser)
    card.start()
    a = card.status()
    seq = [HEALTHY, ONE_BIT_OFF, HEALTHY, ALL_ONES, ALL_ONES, HEALTHY]
    dev.head_rx(seq)
    b = card.status()
    assert b["fault"] == 0 and b["flags"] & xy2.FL_BUSY and b["flags"] & xy2.FL_HEAD_OK
    assert b["head_bad_frames"] - a["head_bad_frames"] == 3 and b["head_bad_raw"] == ALL_ONES
    assert b["head_frames"] - a["head_frames"] == PER_STATUS + len(seq)


@BOTH
def test_f23_the_count_uses_the_polls_own_check(program, kind):
    """A head's frame with PowerOK low in both copies fails the check when a mask asks for PowerOK (the driver's
    default), and passes when none does; the count follows, and the note names the bits."""
    low = HEALTHY & ~(1 << 8) & ~(1 << 16)
    card, dev, cfg = make(program, kind)
    assert card.status_mask and xy2.head_frame_ok(low)
    dev.set_inputs(head_raw=low)
    st = card.status()
    assert st["head_bad_frames"] == PER_STATUS and st["head_bad_raw"] == low
    assert card.controller()["head_last_bad"] == (f"STATUS frame 0x{low:05X}: a head's frame with required bits 8, "
                                                  "16 low (frame bits; the status word's bit 0 is frame bit 1)")
    card, dev, cfg = make(program, kind, status_mask=0)
    dev.set_inputs(head_raw=low)
    st = card.status()
    assert st["head_bad_frames"] == 0 and st["head_bad_raw"] is None and st["flags"] & xy2.FL_HEAD_OK


def test_f23_c_and_python_count_the_same_frames(program):
    """The core's count and the driver's own check agree frame by frame, wherever the limits block puts the word."""
    import random
    rng = random.Random(23)
    for sh in (0, 1, 4):
        card, dev, cfg = make(program, "core", status_mask=0)
        new = xy2.Limits.unpack(card.limits.pack())
        new.status_shift = sh
        dev.service = True
        card.write_limits(new)
        dev.service = False
        dev.set_inputs(head_raw=xy2.head_frame(shift=sh))    # the harness's own frames are healthy ones
        frames = [0, ALL_ONES] + [xy2.head_frame(shift=sh) ^ 1 << b for b in range(20)]
        frames += [rng.randrange(1 << 20) for _ in range(3000)]
        frames += [xy2.head_frame(w << 8 | w, sh) for w in range(256)]
        a = card.status()
        dev.head_rx(frames)
        b = card.status()
        want = [f for f in frames if not xy2.head_frame_ok(f, sh)]
        assert 0 < len(want) < len(frames)
        assert b["head_bad_frames"] - a["head_bad_frames"] == len(want) and b["head_bad_raw"] == want[-1]


@BOTH
def test_f23_a_controller_without_the_counts_is_read_as_before(program, kind):
    """Firmware before 2.0.4 answers STATUS with 36 bytes. The driver reads it as it did, the counts are None, and
    the supervisor's look at them does nothing."""
    card, dev, cfg = make(program, kind)
    req = card._req
    card._req = lambda t, *a, **k: req(t, *a, **k)[:xy2.STATUS_FMT.size] if t == xy2.STATUS else req(t, *a, **k)
    st = card.status()
    assert st["head_frames"] is None and st["head_bad_frames"] is None and st["head_bad_raw"] is None
    assert st["flags"] & xy2.FL_HEAD_OK and card.head_status() == dict(pos_x=True, pos_y=True, temp=True, power=True)
    c = card.controller()
    assert c["head_bad_frames"] is None and c["head_last_bad"] == ""
    sup = types.SimpleNamespace(log=types.SimpleNamespace(event=lambda *a, **k: pytest.fail("logged")))
    scanctl.head_frames(sup, c, "layer 0")
    scanctl.head_frames(sup, c, "layer 1")
    assert not hasattr(sup, "_scan_head_seen")


def test_f23_the_supervisors_look_takes_differences_and_the_counts_wrap():
    got = []
    sup = types.SimpleNamespace(log=types.SimpleNamespace(event=lambda *a, **k: got.append((a, k))))
    look = lambda n, bad: scanctl.head_frames(sup, dict(head_frames=n, head_bad_frames=bad, head_last_bad="X"), "here")  # noqa: E731
    look(0xFFFFFF00, 0xFFFFFFFE)                             # the first look sets the mark: frames failed while no
    assert not got                                           # run was looking are not this run's news
    look(0xFFFFFFF0, 0xFFFFFFFE)
    assert not got
    look(0x00000010, 0x00000001)                             # both counts wrapped since
    (kind, code, text), data = got.pop()
    assert (kind, code) == ("warning", "SCAN_HEAD_FRAMES") and data == dict(failed=3, frames=0x20)
    assert text.startswith("here: 3 of the 32 status frames") and "(the last one: X)" in text
    look(0x00000020, 0x00000001)
    assert not got


@BOTH
def test_f23_failed_frames_in_a_build_that_runs_on_are_logged(xyrig, kind):
    """Three frames fail during layer 0 and no poll sees them: both layers complete, and the log has one warning
    with the count and the last frame that failed, at the look after layer 0."""
    r = xyrig(kind)

    def glitch(rig):
        if kind == "core":
            rig.dev.head_rx([ONE_BIT_OFF] * 3)
        else:                                                # the fake has no frames of its own between polls
            rig.dev.head_frames += 3
            rig.dev.head_bad_frames += 3
            rig.dev.head_bad_raw = ONE_BIT_OFF
    r.in_layer(0, 0.2, glitch)
    r.run([0, 1])
    assert r.summary["result"] == "complete", r.fault()
    w = r.events("warning", "SCAN_HEAD_FRAMES")
    assert len(w) == 1 and w[0]["text"].startswith("layer 0: 3 of the ") and w[0]["data"]["failed"] == 3
    assert f"0x{ONE_BIT_OFF:05X}: the status word's two bytes differ" in w[0]["text"]
    assert w[0]["data"]["frames"] > 3


@BOTH
def test_f23_a_head_that_dies_in_a_layer_leaves_its_count_in_the_log(xyrig, kind):
    """The head dies in layer 1: the build ends as before, on the supervisor's own read of the head, and the look
    at the stop logs how many frames had failed by then."""
    r = xyrig(kind)
    r.in_layer(1, 0.2, lambda rig: rig.dev.set_inputs(head_raw=ALL_ONES))
    r.run([0, 1])
    f = r.fault()
    assert r.summary["result"] == "fault" and f["code"] == "SCANNER_FAULT", f
    assert r.controller_fault() == "HEAD_STATUS"
    w = r.events("warning", "SCAN_HEAD_FRAMES")
    assert len(w) == 1 and w[0]["text"].startswith("at the end of the run: ") and "all ones" in w[0]["text"]
    assert w[0]["data"]["failed"] >= 1


# ---------------------------------------------------------------------------------------------------- review pass 1
# Found by the fresh reviewers of these fixes (the first pass), each with the test that failed before its fix.
def at_prompt(r, kind, fn, delay=5.0):
    """Call fn(rig) `delay` s after the operator is shown the prompt `kind`."""
    op = r.operator

    def operator(k):
        op(k)
        if k == kind:
            r.w.at(r.clock.now() + delay, lambda w: fn(r))
    r.operator = operator


@BOTH
@pytest.mark.parametrize("what, code", [("room O2", "ROOM_O2_LOW"), ("stop", "OPERATOR_STOP")])
def test_a_fault_during_the_reset_prompt_keeps_its_own_code(xyrig, kind, what, code):
    """While the operator is asked for the board's RESET, the loop goes on polling. A fault it raises then (the
    room's O2 alarm, an operator's stop) is that fault, with its own actions: it was reported as RTC_ERROR "PERMIT
    did not set", and the room alarm then left the argon request on."""
    r = xyrig(kind, press_reset=False)
    events = {"room O2": lambda rig: setattr(rig.w, "room_o2_pct", 18.0),
              "stop": lambda rig: rig.sup.request_stop(graceful=False)}
    at_prompt(r, "scan_reset", events[what])
    r.run([0, 1])
    f = r.fault()
    assert r.summary["result"] != "complete" and r.prompts.count("scan_reset") == 1
    assert f["code"] == code, f
    assert "PERMIT did not set" not in f["message"]
    if what == "room O2":
        assert not r.m.io.out["ARGON"] and not r.m.io.out["ARGON_LOW"]


@BOTH
def test_the_boards_inputs_prompt_reaches_the_operator(xyrig, kind):
    """The prompt that names a missing latch input (no host beat on IN4 here) is shown to the operator like any
    other, not only written to the log."""
    r = xyrig(kind)
    r.w.at(60.0, lambda w: setattr(r, "host_beat", False))   # lost in the purge
    r.run([0])
    assert "scan_permit_inputs" in r.prompts and r.events("prompt", "scan_permit_inputs")
    assert r.fault()["code"] == "RTC_ERROR" and "host beat is missing" in r.fault()["message"]


@BOTH
def test_a_list_after_a_cut_one_jumps_to_its_first_vector_before_it_marks(kind):
    """A list is cut short far from the park point, and the next layer's first vector starts at the park point (the
    bed's center). The records were built as if the mirrors stood at the park point, so they had no first jump, and
    the controller marked, gate on, from where the mirrors had stopped to the first vector's end, while the report
    still read END with every planned frame. Now the first record that moves is always a jump."""
    cfg = Config()
    dev = device(kind)
    card = Xy2Scan(cfg, synthetic(1).timing(), link=dev, heartbeat_hz=0, reply_timeout_s=0.02)
    card.open()
    park = card.park()
    assert card.bits((0.0, 0.0)) == park
    far = Layer(0, 0.03, np.array([[-15.0, -12.0, 15.0, -12.0]]), np.array([200.0]), np.array([600.0]),
                np.array([1], np.uint8), np.array([0], np.uint8))
    card.load_layer(far, cfg.laser)
    card.start()
    card.status()
    card.status()
    card.stop()
    st = card.status()
    assert math.hypot(st["x"] - park[0], st["y"] - park[1]) / card.K > 5.0       # stopped well away from the park point
    card.reset_fault()
    lay = Layer(1, 0.03, np.array([[0.0, 0.0, 5.0, 0.0], [5.0, 1.0, 0.0, 1.0]]), np.array([200.0, 200.0]),
                np.array([800.0, 800.0]), np.array([1, 1], np.uint8), np.array([0, 0], np.uint8))
    card.load_layer(lay, cfg.laser)
    card.start()
    for _ in range(1000):
        if not card.busy():
            break
    rep = card.layer_report()
    assert rep["end"] == "END" and rep["frames"] == rep["planned"]
    if kind == "core":                                       # every frame with the gate on lies on the two vectors
        f = dev.list_frames()
        x, y = f["x"][f["gate"] != 0], f["y"][f["gate"] != 0]
    else:
        tr = dev.last_trace()
        x, y = tr["x_bits"][tr["gate"]], tr["y_bits"][tr["gate"]]
    y_mm, x_mm = (y.astype(float) - park[1]) / card.K, (x.astype(float) - park[0]) / card.K
    assert len(y_mm) > 1000 and -0.05 < y_mm.min() and y_mm.max() < 1.05 and -0.05 < x_mm.min() and x_mm.max() < 5.05
    for kw in ({}, dict(start=(st["x"], st["y"])), dict(start=park)):
        moves = [(op, a, b) for op, _f, a, b in xy2.iter_records(card.build_records(lay, **kw)[0]) if op in xy2.MOVES]
        assert moves[0] == (xy2.JUMP_ABS, *park)             # wherever the list is taken to start


def after_load(r, k, fn):
    """Call fn(rig) once layer k's list is loaded, before it is started."""
    load = r.scan.load_layer

    def load_then(layer, laser_cfg=None):
        out = load(layer, laser_cfg)
        if (r.sup.row or {}).get("layer") == k:
            fn(r)
        return out
    r.scan.load_layer = load_then


BETWEEN = {"the O2 relay opens": lambda rig: rig.open_relay(5.0),
           "IN3 opens": lambda rig: (setattr(rig, "in3_broken", True), rig.step()),
           "the head goes": lambda rig: (rig.dev.set_inputs(head_raw=ALL_ONES), rig.step()),
           "the board's time limit": lambda rig: rig.trip_dwell()}


@BOTH
@pytest.mark.parametrize("what, code, words", [
    ("the O2 relay opens", "O2_HIGH", "the O2 analyzer's relay opened"),
    ("IN3 opens", "INTERLOCK_OPEN", "look at the wire from the safety relay to the board's IN3"),
    ("the head goes", "SCANNER_FAULT", "HEAD_STATUS"),
    ("the board's time limit", "RTC_ERROR", "gate-on time limit")])
def test_a_fault_latched_between_the_load_and_the_start_keeps_its_own_code(xyrig, kind, what, code, words):
    """The controller latches a fault after layer 1's list is loaded and before it is started. The driver's start()
    then refuses without a refusal name of its own ("controller fault X: reset_fault() first"), and the build ended
    as RTC_ERROR whatever X was: an opened O2 relay without O2_HIGH's actions, an open interlock input without
    INTERLOCK_OPEN's. The fault the controller holds now gives the code."""
    r = xyrig(kind)
    r.supervisor()
    after_load(r, 1, BETWEEN[what])
    r.summary = r.sup.run([0, 1])
    f = r.fault()
    assert f["code"] == code and words in f["message"], f
    assert "layer 1: the scan card did not start the list" in f["message"]
    assert [row["complete"] for row in r.log.layers] == [1.0, 0.0] and not r.w.emission


def test_a_refusal_with_no_cause_of_its_own_takes_the_latched_faults_code():
    """scanctl.refused(): NAK FAULT and the driver's own refusal say only that a fault is latched, so the code is
    the latched fault's; NAK PERMIT with no fault latched takes the input the latch lacks; a refusal with a name
    keeps it."""
    def code(refusal, **c):
        e = xy2.Xy2Error("refused")
        e.refusal = refusal
        return scanctl.refused(e, "x", dict(dict(fault="", cause=[], waiting=[], note=""), **c), 0.0).code
    assert code("", fault="INTERLOCK") == Code.INTERLOCK_OPEN
    assert code("FAULT", fault="HEAD_STATUS") == Code.SCANNER_FAULT
    assert code("FAULT", fault="PERMIT", cause=["o2"]) == Code.O2_HIGH
    assert code("FAULT", fault="PERMIT", cause=["host"]) == Code.RTC_ERROR
    assert code("PERMIT", waiting=["o2"]) == Code.O2_HIGH
    assert code("PERMIT", waiting=["valve"]) == Code.RTC_ERROR
    assert code("HEAD", fault="PERMIT", cause=["o2"]) == Code.SCANNER_FAULT      # the refusal's own name comes first
    assert code("INTERLOCK") == Code.INTERLOCK_OPEN and code("", fault="") == Code.RTC_ERROR
    e = xy2.Xy2Error("no reply")                                                  # no controller state at all
    assert scanctl.refused(e, "x", None, 0.0).code == Code.RTC_ERROR


# A layer of more records than a list holds, each of which passes every rule: layer 0's hatch vectors cut into pieces
def long_layer(prog, pieces=180):
    lay = prog.layer(0)
    keep = lay.kind == 0
    t = np.linspace(0.0, 1.0, pieces + 1)
    a, b = lay.segs[keep][:, None, :2], lay.segs[keep][:, None, 2:]
    p = a + (b - a) * t[None, :, None]                       # points along each vector
    segs = np.concatenate([p[:, :-1], p[:, 1:]], axis=2).reshape(-1, 4)
    rep = lambda v: np.repeat(v[keep], pieces)               # noqa: E731
    return Layer(0, lay.z_mm, segs, rep(lay.power_W), rep(lay.speed_mm_s), rep(lay.kind), rep(lay.part))


class WithLayer:
    """A program with one layer replaced."""

    def __init__(self, prog, k, layer):
        self._prog, self._k, self._layer = prog, k, layer

    def __getattr__(self, name):
        return getattr(self._prog, name)

    def layer(self, k):
        return self._layer if k == self._k else self._prog.layer(k)


@BOTH
def test_a_layer_of_more_records_than_a_list_holds_is_refused_before_the_purge(xyrig, square, kind):
    """A layer whose every record passes the rules, but which has more records than a list holds (16,384), passed
    the check before the purge and was refused when its list was loaded, after the purge and the heating."""
    lay = long_layer(square)
    cfg = Config()                                           # the pieces are not turned toward the lens axis as the
    cfg = dataclasses.replace(cfg, backref=dataclasses.replace(cfg.backref, direction="off"))  # program's vectors are
    r = xyrig(kind, prog=WithLayer(square, 1, lay), cfg=cfg)
    r.supervisor()
    r.scan.open()
    blob, _ = r.scan.build_records(lay)
    assert len(blob) // xy2.REC.size > xy2.MAX_RECORDS and r.scan.check(blob) is None
    why = r.scan.layer_check(lay)
    assert why and why.startswith("TOO_LONG ") and f"{len(blob) // xy2.REC.size} records" in why
    assert r.scan.layer_check(square.layer(0)) is None
    with pytest.raises(xy2.Xy2Error) as e:                   # the driver's own refusal at the load says the same
        r.scan.load_layer(lay, r.cfg.laser)
    assert "TOO_LONG" in str(e.value) and e.value.refusal == "TOO_LONG"
    r.scan.close()
    r.run([0, 1, 2])
    f = r.fault()
    assert f["code"] == "FIELD_LIMIT" and "would refuse 1 of 3 layers (TOO_LONG 1)" in f["message"], f
    assert "layer 1: TOO_LONG" in f["message"] and "This run purged, heated and marked nothing" in f["message"]
    assert r.clock.now() < 5.0 and not r.prompts and not r.m.io.out["ARGON"]


class UsbPort:
    """What pyserial's Serial is to SerialLink, on a test device. Unplugged, every call raises as pyserial's do
    (serial.SerialException is an OSError)."""

    def __init__(self, dev):
        self.dev, self.unplugged = dev, False

    def _there(self):
        if self.unplugged:
            raise OSError(5, "Input/output error")

    @property
    def in_waiting(self):
        self._there()
        return 4096

    def write(self, data):
        self._there()
        return self.dev.write(data)

    def read(self, n):
        self._there()
        return self.dev.read(n)

    def close(self):
        pass


@BOTH
def test_a_pulled_usb_cable_is_the_scan_cards_fault(xyrig, kind):
    """The controller's USB cable is pulled 0.2 s into layer 1. pyserial raises an OSError, which was no ScanCardError:
    the build ended as INTERNAL_ERROR "unexpected: OSError", and the driver's STATUS thread died of it. It is the scan
    card's own fault now, and the stop sequence still runs to its end."""
    r = xyrig(kind)
    r.supervisor()
    port = UsbPort(r.dev)
    r.scan.link = xy2.SerialLink("/dev/ttyACM0", serial_port=port)
    r.in_layer(1, 0.2, lambda rig: setattr(port, "unplugged", True))
    r.summary = r.sup.run([0, 1])
    f = r.fault()
    assert f["code"] == "RTC_ERROR", f
    assert "/dev/ttyACM0" in f["message"] and "Input/output error" in f["message"]
    assert [row["complete"] for row in r.log.layers] == [1.0, 0.0]
    assert not r.w.emission and not r.m.io.out["VIBRATOR"] and r.sup.sm.state.name == "STOPPED"
    with pytest.raises(xy2.Xy2Error):
        r.scan.status()


def test_the_links_turn_a_dead_port_into_the_drivers_error():
    """SerialLink and TcpLink: an OSError from the port or the socket is an Xy2Error (a ScanCardError); a read that
    only timed out is no data."""
    import socket

    class Dead:
        in_waiting = 1

        def write(self, data):
            raise OSError(19, "No such device")

        def read(self, n):
            raise OSError(5, "Input/output error")

        sendall, recv = write, read

    link = xy2.SerialLink("/dev/ttyACM7", serial_port=Dead())
    for call in (lambda: link.write(b"x"), lambda: link.read(1)):
        with pytest.raises(xy2.Xy2Error) as e:
            call()
        assert "/dev/ttyACM7" in str(e.value)
    tcp = object.__new__(xy2.TcpLink)
    tcp.sock, tcp.peer = Dead(), "10.0.0.2:5100"
    for call in (lambda: tcp.write(b"x"), lambda: tcp.read(1)):
        with pytest.raises(xy2.Xy2Error) as e:
            call()
        assert "10.0.0.2:5100" in str(e.value)

    class Quiet(Dead):
        def recv(self, n):
            raise socket.timeout()
    tcp.sock = Quiet()
    assert tcp.read(1) == b""


@BOTH
def test_the_stop_sequence_stops_the_stages_before_it_talks_to_a_controller_again(xyrig, kind):
    """safe_stop(): the stages and the vibrator are stopped before the controller is disarmed. Disarming came third,
    and on a dead link each request to the controller waits out its retries, so the stages ran on meanwhile. It
    also keeps the first five steps the ones PR 510 counts on (it inserts its recorder's stop at place 5)."""
    r = xyrig(kind)
    r.supervisor()
    order = []

    def spy(obj, name, tag):
        fn = getattr(obj, name)

        def wrapped(*a, **kw):
            order.append(tag)
            return fn(*a, **kw)
        setattr(obj, name, wrapped)
    r.sup.run([0])                                            # one good layer, then a fault in the next run's layer
    r.supervisor()
    for obj, name, tag in ((r.m.piston, "stop", "piston.stop"), (r.m.recoater, "stop", "recoater.stop"),
                           (r.scan, "disarm", "scan disarm"), (r.scan, "stop_once", "scan.stop")):
        spy(obj, name, tag)                                   # the stop sequence's STOP is the driver's one-try one
    set_out = r.sup.set_out

    def out(name, on):
        if name == "VIBRATOR" and not on:
            order.append("vibrator off")
        return set_out(name, on)
    r.sup.set_out = out
    r.in_layer(0, 0.2, lambda rig: setattr(rig.w, "estop_ok", False))
    r.summary = r.sup.run([0])
    assert r.fault()["code"] == "INTERLOCK_OPEN"
    tail = order[order.index("scan.stop"):]
    assert tail == ["scan.stop", "piston.stop", "recoater.stop", "vibrator off", "scan disarm"], order
    assert not r.dev.armed


@BOTH
@pytest.mark.parametrize("ms", [100, 150, 200, 250, 300, 350, 400, 450])
def test_a_cut_layers_report_is_in_its_row_whichever_check_found_the_cut(xyrig, kind, ms):
    """The eight cut layers of S11 again. When the supervisor's own 0.2 s check saw the controller's fault before
    the wait ended (2 of the 8), the report was never read: the row had no scan_end and the log no REPORT. The
    stop sequence reads it now, so every cut layer's row says how far its list got."""
    r = xyrig(kind)
    r.in_layer(1, ms / 1000.0, lambda rig: rig.open_relay(5.0))
    r.run([0, 1])
    assert r.fault()["code"] == "O2_HIGH"
    row = r.log.layers[1]
    assert row["complete"] == 0.0 and row["scan_end"] == 0.0
    assert 0 < row["scan_frames"] < row["scan_frames_planned"]
    assert abs(row["scan_frames"] * xy2.TICK - ms / 1000.0) < 0.12
    reps = r.events("list", "REPORT")
    assert len(reps) == 2 and reps[1]["data"]["end"] == "FAULT" and reps[1]["data"]["fault"] == "PERMIT"


@BOTH
def test_a_list_the_supervisor_stopped_has_its_report_in_the_row(xyrig, kind):
    """A fault of the supervisor's own in a list (the E-stop, seen on its SAFETY_OK input): the row and the log get
    the controller's report of the list that was cut. A list that was loaded and never started has a report that
    says so (NONE, no frames), not the frames of the list before it."""
    r = xyrig(kind)
    r.in_layer(1, 0.25, lambda rig: setattr(rig.w, "estop_ok", False))
    r.run([0, 1])
    assert r.fault()["code"] == "INTERLOCK_OPEN"
    row = r.log.layers[1]
    assert row["scan_end"] == 0.0 and 0 < row["scan_frames"] < row["scan_frames_planned"]
    assert r.events("list", "REPORT")[1]["data"]["end"] in ("FAULT", "STOP")
    r2 = xyrig(kind)
    r2.supervisor()
    after_load(r2, 1, BETWEEN["the O2 relay opens"])
    r2.summary = r2.sup.run([0, 1])
    row = r2.log.layers[1]
    assert row["scan_end"] == 0.0 and row["scan_frames"] == 0.0 and row["scan_frames_planned"] > 0
    rep = r2.events("list", "REPORT")[1]["data"]
    assert rep["end"] == "NONE" and rep["frames"] == 0 and rep["fault"] == ""


def test_the_stop_sequence_goes_on_when_the_report_cannot_be_read(xyrig):
    """cut_report() on a dead link: a warning, and the row is still logged and the machine stopped."""
    r = xyrig("fake")
    r.supervisor()
    port = UsbPort(r.dev)
    r.scan.link = xy2.SerialLink("/dev/ttyACM0", serial_port=port)
    r.in_layer(0, 0.2, lambda rig: setattr(port, "unplugged", True))
    r.summary = r.sup.run([0])
    assert r.fault()["code"] == "RTC_ERROR" and len(r.log.layers) == 1 and "scan_end" not in r.log.layers[0]
    assert r.events("warning", "SCAN_REPORT") and r.events("warning", "SCAN_DISARM")
    assert r.sup.sm.state.name == "STOPPED"


def starve_status(r, k, stall_s):
    """No STATUS reaches the controller for stall_s in the pause after layer k (this program stalled: a long write,
    the camera). The rig sends the driver's STATUS from its clock and swallows a failed one, as the driver's thread
    does."""
    status = r.scan.status
    quiet = {"until": -1.0}

    def status_or_stalled():
        if r.clock.now() < quiet["until"]:
            raise xy2.Xy2Error("(the STATUS thread is starved: nothing is sent)")
        return status()
    dwell = r.sup.dwell

    def dwell_then_stall(why):
        if why == "after the scan" and r.sup.row["layer"] == k:
            quiet["until"] = r.clock.now() + stall_s
            r.scan.status = status_or_stalled
        return dwell(why)
    r.sup.dwell = dwell_then_stall


@BOTH
def test_a_host_watchdog_trip_in_the_pause_does_not_end_the_build(xyrig, kind):
    """The controller's host watchdog (250 ms while armed) trips in the pause after layer 0, with no list running:
    this program did not send STATUS for 0.4 s. Layer 1's start ended the build on the latched HOST_TIMEOUT. It is
    now logged, cleared and the controller armed again, as a permit lost in the pause is: nothing was cut, and the
    same stall in a list still cuts that layer and ends the build (S11)."""
    r = xyrig(kind)
    r.supervisor()
    starve_status(r, 0, 0.4)
    r.summary = r.sup.run([0, 1, 2])
    assert r.summary["result"] == "complete", r.fault()
    warn = r.events("warning", "SCAN_HOST_TIMEOUT")
    assert len(warn) == 1 and "layer 1" in warn[0]["text"] and "HOST_TIMEOUT" in warn[0]["text"]
    ready = [e["text"] for e in r.events("scan", "CONTROLLER_READY")]
    assert any("layer 1" in t and "cleared its fault HOST_TIMEOUT" in t and "armed" in t for t in ready)
    assert r.prompts.count("scan_reset") == 1                # the board's latch never cleared: no second press
    assert [row["complete"] for row in r.log.layers] == [1.0, 1.0, 1.0]


@BOTH
def test_another_fault_latched_in_the_pause_still_ends_the_build(xyrig, kind):
    """Only the permit and the host watchdog are taken up between layers. The head's status failing in the pause
    is the scanner's fault, by its name."""
    r = xyrig(kind)
    r.supervisor()
    dwell = r.sup.dwell

    def dwell_and_fail(why):
        if why == "after the scan" and r.sup.row["layer"] == 0:
            r.dev.set_inputs(head_raw=ALL_ONES)
            r.sup.wait_until(lambda: False, 1.0)
            r.dev.set_inputs(head_raw=HEALTHY)
        return dwell(why)
    r.sup.dwell = dwell_and_fail
    r.summary = r.sup.run([0, 1, 2])
    f = r.fault()
    assert f["code"] == "SCANNER_FAULT" and "latched a fault in the pause" in f["message"] and "HEAD_STATUS" in f["message"]
    assert r.summary["layers_done"] == 1


@BOTH
def test_the_host_beats_counts_over_the_build_are_in_the_build_file(xyrig, kind):
    """The build file's record of the controller was written at connect(), before the host beat's first feed, so
    its counts and worst gaps were those of a beat that had not started. It is written again when the controller
    is disarmed, and logged."""
    import json

    from ftctl.logger import read_h5
    r = xyrig(kind, beat=True)
    r.run([0, 1])
    assert r.summary["result"] == "complete", r.fault()
    rec = json.loads(read_h5(r.summary["files"]["hdf5"])["attrs"]["scan_controller"])
    hb = rec["host_beat"]
    assert rec["fw_version"] and hb["fed"] > 100 and hb["withheld"] == 0
    assert 0 < hb["worst_checkin_gap_armed_s"] < hb["stale_s"] and 0 < hb["worst_feed_gap_s"] < hb["lease_ms"] / 1e3
    ev = r.events("scan", "HOST_BEAT")
    assert len(ev) == 1 and ev[0]["data"]["fed"] == hb["fed"]
    assert ev[0]["data"]["worst_checkin_gap_armed_s"] == hb["worst_checkin_gap_armed_s"]


@BOTH
def test_a_run_left_hot_disarms_the_controller_too(xyrig, kind):
    """run(finish=False) leaves the box hot and under argon, and the controller disarmed as finish() does: armed,
    it would latch PERMIT when the next run's connect() shuts the sample valve."""
    r = xyrig(kind)
    r.run([0], finish=False)
    assert r.summary["result"] == "complete" and not r.dev.armed and r.controller_fault() == ""
    assert not r.w.emission
    r.run([0, 1])
    assert r.summary["result"] == "complete", r.fault()
    assert not any("cleared" in e["text"] for e in r.events("scan", "CONTROLLER_READY"))


def test_a_scan_card_error_outside_a_layers_steps_is_the_cards_fault(xyrig):
    """run(): a ScanCardError that no step catches (here from the driver's open(): no reply to PING) ends the run as
    the scan card's fault under its own name, not as INTERNAL_ERROR."""
    r = xyrig("fake")
    r.supervisor()
    port = UsbPort(r.dev)
    port.unplugged = True
    r.scan.link = xy2.SerialLink("/dev/ttyACM0", serial_port=port)
    r.summary = r.sup.run([0])
    f = r.fault()
    assert f["code"] == "RTC_ERROR" and f["message"].startswith("scan card: the scan controller's port /dev/ttyACM0")


@BOTH
def test_no_host_beat_at_the_start_stops_the_build_before_the_purge(xyrig, kind):
    """The board reports no host beat on IN4 when the program starts (the beat Pico's wire is off, or there is no
    beat Pico). It was named at arm(), 17 minutes of purge and heating later. A beat that only starts a moment
    after connect() is waited for."""
    r = xyrig(kind)
    r.host_beat = False
    r.step()                                                 # the board's inputs as they are now
    r.run([0, 1])
    f = r.fault()
    assert f["code"] == "RTC_ERROR" and "no host beat on IN4" in f["message"] and "This run purged, heated and marked nothing" in f["message"]
    assert r.clock.now() < 10.0 and not r.prompts and not r.m.io.out["ARGON"] and not r.dev.executed
    r2 = xyrig(kind)
    r2.host_beat = False
    r2.step()
    r2.w.at(1.0, lambda w: setattr(r2, "host_beat", True))
    r2.run([0])
    assert r2.summary["result"] == "complete", r2.fault()


@BOTH
def test_no_limits_block_stops_the_build_before_the_purge(xyrig, kind):
    """A new board: no valid limits block in its flash, so the controller runs on its built-in defaults and refuses
    to arm. That too was found at arm(), after the purge."""
    r = xyrig(kind, flash=None)
    r.run([0, 1])
    f = r.fault()
    assert f["code"] == "RTC_ERROR" and "no valid limits block" in f["message"] and "This run purged, heated and marked nothing" in f["message"]
    assert r.clock.now() < 10.0 and not r.prompts and not r.m.io.out["ARGON"]


@BOTH
def test_firmware_older_than_the_driver_needs_is_refused_by_name(program, kind):
    """PONG's firmware version: the fake reports the version of the firmware it stands for, which is the core's; a
    controller older than the driver can read is refused at open() by that name, not by a ValueError from its limits
    block."""
    card, dev, cfg = make(program, kind)
    assert card.pong["fw_version"] == xy2.FW_VERSION >= xy2.FW_MIN and xy2.fw_text(0x00020005) == "2.0.5"
    if kind == "fake":
        old = FakeXy2Device(ticks_per_status=2000)
        old.fw_version = xy2.FW_MIN - 1
        with pytest.raises(xy2.Xy2Error) as e:
            Xy2Scan(cfg, program.timing(), link=old, heartbeat_hz=0, reply_timeout_s=0.02).open()
        assert "firmware is 2.0.2" in str(e.value) and "needs 2.0.3 or later" in str(e.value)


# ------------------------------------------------------------------ what the second fresh review of these fixes found
def test_connect_sends_emoff_before_the_scan_controller_is_opened(xyrig):
    """connect() opened the scan controller before the laser. When the controller did not open (a dead port, an old
    firmware, a host beat that is not this program's), the EMOFF that connect() sends was skipped, and safe_stop()'s
    own EMOFF met a laser port that had never been opened: a run started after a crash ended "stopped" with emission
    still enabled. The laser is opened, and EMOFF sent, first."""
    r = xyrig("fake")
    r.supervisor()
    r.w.emission = True                                       # left enabled by a run that crashed
    calls, opened = [], [False]
    laser_open, laser_emission = r.m.laser.open, r.m.laser.emission

    def open_():
        calls.append("open")
        opened[0] = True
        laser_open()

    def emission(on):
        calls.append(("emission", on, opened[0]))
        if not opened[0]:                                     # as hw/ipg.py: the port exists only after open()
            raise AttributeError("'NoneType' object has no attribute 'reset_input_buffer'")
        laser_emission(on)
    r.m.laser.open, r.m.laser.emission = open_, emission
    port = UsbPort(r.dev)
    port.unplugged = True
    r.scan.link = xy2.SerialLink("/dev/ttyACM0", serial_port=port)
    r.summary = r.sup.run([0])
    assert r.fault()["code"] == "RTC_ERROR" and "/dev/ttyACM0" in r.fault()["message"]
    assert calls[:2] == ["open", ("emission", False, True)], calls
    assert not r.w.emission


@BOTH
def test_a_list_that_never_started_is_not_given_the_last_runs_report(xyrig, kind):
    """Two runs of the same single layer, which is how a bench test is repeated. In the second the O2 relay opens
    between the list's load and its start, so the controller never runs it. The controller's report was still the
    first run's, of a list with the same number and CRC, and the row of the list that never ran read END with every
    frame. The driver now loads such a list under the other list number, so the old report can't be taken for it."""
    r = xyrig(kind)
    r.run([0])
    assert r.summary["result"] == "complete", r.fault()
    ran = len(r.dev.executed)
    r.supervisor()
    after_load(r, 0, lambda rig: rig.open_relay(5.0))
    r.summary = r.sup.run([0])
    assert r.fault()["code"] == "O2_HIGH", r.fault()
    assert len(r.dev.executed) == ran                         # the controller ran nothing in the second run
    row = r.log.layers[-1]
    assert (row["complete"], row["scan_end"], row["scan_frames"]) == (0.0, 0.0, 0.0), row
    assert row["scan_frames_planned"] > 0
    assert "the controller's report: NONE, 0 of" in r.events("list", "REPORT")[-1]["text"]


class DropExecuteAck:
    """A link that loses the reply to the first EXECUTE. The time the driver then waits for it passes on the device."""

    def __init__(self, dev, t, wait_s):
        self.dev, self.t, self.wait_s, self.dropped = dev, t, wait_s, 0

    def write(self, data):
        ptype, _, _ = xy2.parse_packet(data[:-1])
        self.dev.write(data)
        if ptype == xy2.EXECUTE and not self.dropped:
            self.dropped = 1
            while self.dev.read(4096):                        # the ACK is lost
                pass
            self.t[0] += self.wait_s

    def read(self, n):
        return self.dev.read(n)

    def close(self):
        pass


@BOTH
@pytest.mark.parametrize("wait_s", [0.20, 0.26])
def test_a_lost_execute_ack_does_not_run_a_short_list_twice(kind, wait_s):
    """A list of 40 ms, and the ACK to its EXECUTE lost. The driver sent EXECUTE again when no answer came: 200 ms
    later the list had ended, and the controller ran it a second time (a layer exposed twice and logged complete);
    260 ms later the controller's host watchdog had tripped, the resend was refused, and a list that had run to its
    END was reported as not started. EXECUTE now goes out once, and the controller is asked what became of it."""
    prog = synthetic(1, size=2.0)
    t = [0.0]
    dev = (xy2core.CoreDevice if kind == "core" else FakeXy2Device)(clock=lambda: t[0])
    dev.set_inputs(permit=True, valve_open=True, o2_ok=True, host_ok=True, safety_ok=True)
    cfg = Config()
    card = Xy2Scan(cfg, prog.timing(), link=DropExecuteAck(dev, t, wait_s), heartbeat_hz=0, reply_timeout_s=0.02)
    card.open()
    card.arm()
    lt = card.load_layer(prog.layer(0), cfg.laser)
    assert lt["t_list_xy2"] < 0.1
    card.start()                                              # no error: the list did run
    for _ in range(200):
        t[0] += 0.005
        if not card.busy():
            break
    rep = card.layer_report()
    assert len(dev.executed) == 1
    assert rep["end"] == "END" and rep["frames"] == rep["planned"] > 0


@BOTH
def test_an_execute_that_never_arrived_is_sent_again(kind):
    """The other half: the EXECUTE packet itself is lost, so the controller has nothing running and no report of
    this list. Then the driver does send it again, and the list runs once."""
    prog = synthetic(1, size=2.0)
    t = [0.0]
    dev = (xy2core.CoreDevice if kind == "core" else FakeXy2Device)(clock=lambda: t[0])
    dev.set_inputs(permit=True, valve_open=True, o2_ok=True, host_ok=True, safety_ok=True)
    cfg = Config()

    class DropExecute:
        lost = 0

        def write(self, data):
            if xy2.parse_packet(data[:-1])[0] == xy2.EXECUTE and not self.lost:
                self.lost = 1
                return                                        # never reaches the controller
            dev.write(data)

        def read(self, n):
            return dev.read(n)

        def close(self):
            pass
    link = DropExecute()
    card = Xy2Scan(cfg, prog.timing(), link=link, heartbeat_hz=0, reply_timeout_s=0.02)
    card.open()
    card.arm()
    card.load_layer(prog.layer(0), cfg.laser)
    card.start()
    assert link.lost == 1 and card.busy() and len(dev.executed) == 1


@BOTH
def test_a_fault_cleared_at_connect_is_in_the_log(xyrig, kind):
    """The first run ends on the head's status (HEAD_STATUS latched). The head is healthy again before the second
    run, so the driver's open() clears the fault at connect, and nothing said it had been there. It is now logged."""
    r = xyrig(kind)

    def head_dies(rig):
        rig.dev.set_inputs(head_raw=ALL_ONES)
        rig.step()
    r.in_layer(1, 0.3, head_dies)
    r.run([0, 1])
    assert r.fault()["code"] == "SCANNER_FAULT" and r.controller_fault() == "HEAD_STATUS"
    r.dev.set_inputs(head_raw=HEALTHY)
    r.step()
    r.run([0])
    assert r.summary["result"] == "complete", r.fault()
    old = r.events("warning", "SCAN_OLD_FAULT")
    assert len(old) == 1 and "fault HEAD_STATUS" in old[0]["text"] and "cleared at connect" in old[0]["text"]
    assert old[0]["data"]["cleared"] is True


@BOTH
def test_a_fault_whose_cause_remains_at_connect_is_logged_and_left_for_arming(xyrig, kind):
    """A run that ended on the board's permit leaves PERMIT latched, and before the purge its cause is still there.
    The log says so at connect; the RESET prompt at arming then does not call it a loss "since the last layer"."""
    r = xyrig(kind)
    r.in_layer(1, 0.3, lambda rig: rig.open_relay(5.0))
    r.run([0, 1])
    assert r.fault()["code"] == "O2_HIGH" and r.controller_fault() == "PERMIT"
    r.run([0])
    assert r.summary["result"] == "complete", r.fault()
    old = r.events("warning", "SCAN_OLD_FAULT")
    assert len(old) == 1 and "fault PERMIT (the O2 analyzer's relay opened)" in old[0]["text"]
    assert "stays latched" in old[0]["text"] and old[0]["data"]["cleared"] is False
    asked = r.events("prompt", "scan_reset")
    assert len(asked) == 1 and asked[0]["text"].startswith("arming: press PERMIT RESET")
    assert "since the last layer" not in asked[0]["text"]


class SilentLink:
    """A controller that stops answering with its USB still up: writes go nowhere, reads return nothing."""

    def __init__(self, dev):
        self.dev, self.silent, self.sent = dev, False, []

    def write(self, data):
        if self.silent:
            self.sent.append(xy2.parse_packet(data[:-1])[0])
        else:
            self.dev.write(data)

    def read(self, n):
        return b"" if self.silent else self.dev.read(n)

    def close(self):
        pass


def test_the_stop_sequence_sends_stop_once_before_emoff_to_a_silent_controller(xyrig):
    """The scan controller stops answering during a list. The stop sequence's first step sent STOP with all of the
    driver's retries (1.0 s at the default reply timeout) before EMOFF and the stages. It now sends STOP once, goes
    on, and sends it again with every retry after the other steps."""
    r = xyrig("fake")
    r.supervisor()
    link = SilentLink(r.dev)
    r.scan.link = link
    seen = {}
    emission = r.m.laser.emission

    def emoff(on):
        if not on and link.silent:
            seen.setdefault("stops before EMOFF", link.sent.count(xy2.STOP))
        return emission(on)
    r.m.laser.emission = emoff
    r.in_layer(0, 0.2, lambda rig: setattr(link, "silent", True))
    r.summary = r.sup.run([0])
    assert r.fault()["code"] == "RTC_ERROR", r.fault()
    assert seen["stops before EMOFF"] == 1, (seen, link.sent)
    assert link.sent.count(xy2.STOP) == 1 + (r.scan.retries + 1)      # and again afterwards, with every retry
    assert not r.w.emission


def test_a_refusal_after_startup_does_not_say_nothing_was_purged(xyrig):
    """check_program()'s refusals end "This run purged, heated and marked nothing", which is so where run() calls it,
    before the purge. Called on a machine that startup() has purged and heated, the sentence is left out."""
    r = xyrig("fake", flash=None)                              # a new board: no limits block
    r.supervisor()
    with pytest.raises(scanctl.Fault) as e:
        scanctl.check_program(r.sup, [0])
    assert e.value.message.endswith("This run purged, heated and marked nothing")
    r.sup.sm.state = scanctl.S.READY                           # as after startup()
    with pytest.raises(scanctl.Fault) as e:
        scanctl.check_program(r.sup, [0])
    assert "no valid limits block" in e.value.message and "purged" not in e.value.message


@BOTH
def test_arm_reads_the_head_again_after_emon(xyrig, kind):
    """arm() reads the scan head once more after EMON is acknowledged, before it calls the machine armed (the second
    pass found that this line could be removed with every test passing). The head's status goes bad as emission is
    enabled: arming ends there, on the head, and no list is loaded."""
    r = xyrig(kind)
    r.supervisor()
    emission, load, loads = r.m.laser.emission, r.scan.load_layer, []

    def emon(on):
        emission(on)
        if on:
            r.dev.set_inputs(head_raw=ALL_ONES)
            r.step()
    r.m.laser.emission = emon
    r.scan.load_layer = lambda *a, **kw: (loads.append(1), load(*a, **kw))[1]
    r.summary = r.sup.run([0])
    f = r.fault()
    assert f["code"] == "SCANNER_FAULT" and f["message"].startswith("scan head status"), f
    assert not loads and not r.events("armed", "EMON") and not r.w.emission


@BOTH
def test_the_supervisors_own_check_names_a_list_the_controller_stopped(xyrig, kind):
    """While a list runs, the supervisor's 0.2 s check reads the controller's fault word and ends the build on it by
    the controller's name for it (the second pass found no test for that branch: the end of the wait catches the
    same fault a moment later, under the same code). At 200 ms into the list this check is the one that sees it."""
    r = xyrig(kind)
    r.in_layer(1, 0.2, lambda rig: rig.open_relay(5.0))
    r.run([0, 1])
    f = r.fault()
    assert f["code"] == "O2_HIGH"
    assert f["message"].startswith("the scan controller stopped the list: fault PERMIT (the O2 analyzer's relay opened)")


# ------------------------------------------------------------------- what the third fresh review of these fixes found
class RepliesLost:
    """A controller that still hears the host while its replies are lost, and misses the first STOP sent to it."""

    def __init__(self, dev):
        self.dev, self.deaf, self.stops, self.dropped = dev, False, 0, 0

    def write(self, data):
        if self.deaf and xy2.parse_packet(data[:-1])[0] == xy2.STOP:
            self.stops += 1
            if not self.dropped:
                self.dropped = 1
                return                                        # this one never arrives
        self.dev.write(data)

    def read(self, n):
        if self.deaf:
            while self.dev.read(4096):                        # the replies are lost
                pass
            return b""
        return self.dev.read(n)

    def close(self):
        pass


@BOTH
def test_a_stop_that_was_not_answered_is_sent_again_before_the_run_ends(xyrig, kind):
    """The second pass made the stop sequence's STOP one try. With no reply, the stop sequence then asked STATUS
    before it would send STOP again, and that raised first: STOP went out once in the whole sequence, where it had
    gone out four times. A controller that missed that one packet was left running its list, armed, at the end of
    the run. An unanswered STOP is now owed, and sent again with every retry after the other steps."""
    r = xyrig(kind)
    r.supervisor()
    link = RepliesLost(r.dev)
    r.scan.link = link
    r.in_layer(0, 0.2, lambda rig: setattr(link, "deaf", True))
    r.summary = r.sup.run([0])
    assert r.fault()["code"] == "RTC_ERROR", r.fault()
    assert link.stops == 1 + (r.scan.retries + 1)
    link.deaf = False                                         # look at the controller itself
    c = r.scan.controller()
    assert not c["busy"] and not c["armed"] and c["fault"] == "STOPPED", c
    assert not r.w.emission


@BOTH
def test_a_stop_of_this_programs_own_is_not_logged_as_an_old_fault(xyrig, kind):
    """A run ended by its operator leaves the controller with STOPPED latched, the mark of the stop sequence's own
    STOP. The next run's log called that a fault the controller held from before. It is not logged as one."""
    r = xyrig(kind)
    r.in_layer(1, 0.2, lambda rig: rig.sup.request_stop(False))
    r.run([0, 1])
    assert r.fault()["code"] == "OPERATOR_STOP" and r.controller_fault() == "STOPPED"
    r.run([0])
    assert r.summary["result"] == "complete", r.fault()
    assert not r.events("warning", "SCAN_OLD_FAULT") and not r.events("warning", "SCAN_FOUND_ARMED")


@BOTH
def test_a_controller_found_armed_at_connect_is_said_to_be_so(program, kind):
    """open() stops a controller it finds armed, and its STOP latches STOPPED. The log then said the controller had
    held a fault from before the run. It now says what was found: armed, with no fault."""
    card, dev, cfg = make(program, kind)
    dev.set_inputs(permit=True, valve_open=True, o2_ok=True, host_ok=True, safety_ok=True)
    card.arm()
    again = Xy2Scan(cfg, program.timing(), link=dev, heartbeat_hz=0, reply_timeout_s=0.02)
    again.open()
    assert again.boot == dict(fault="", cause=[], cleared=True, armed=True, busy=False)
    events = []
    sup = types.SimpleNamespace(m=types.SimpleNamespace(scan=again),
                                log=types.SimpleNamespace(event=lambda *a, **kw: events.append(a)))
    scanctl.at_connect(sup)
    assert [e[1] for e in events] == ["SCAN_FOUND_ARMED"] and "found armed at connect" in events[0][2]
    # the fourth pass: the text said "as a program that ended without its stop sequence leaves it". That is so only
    # within the host watchdog's time: left alone for longer, the controller is found disarmed with HOST_TIMEOUT
    assert "host watchdog" in events[0][2] and "another program" in events[0][2]


def test_the_status_thread_sends_one_try_and_a_driver_never_opened_says_so(program):
    """The 20 Hz STATUS thread sent each STATUS with every retry, holding the link's lock for 1.0 s on a silent
    controller, and the stop sequence's STOP waited behind it. Its STATUS is now one try. And a driver whose port
    was never opened (the laser's port failed first) says that, where it raised an AttributeError."""
    card, dev, cfg = make(program, "fake")
    seen = []

    def status(tries=None):
        seen.append(tries)
        card._hb_stop.set()
        return {}
    plain, card.status, card.heartbeat_hz = card.status, status, 1000.0
    card._hb_stop.clear()
    card._beat()
    assert seen == [1]
    card.status = plain
    silent = SilentLink(dev)
    silent.silent = True
    card.link = silent
    with pytest.raises(xy2.NoReply):
        card.status(tries=1)
    assert silent.sent == [xy2.STATUS]
    never = Xy2Scan(cfg, program.timing(), port="/dev/ttyACM9", heartbeat_hz=0)
    with pytest.raises(xy2.Xy2Error) as e:
        never.stop()
    assert "/dev/ttyACM9 was never opened" in str(e.value)


# ------------------------------------------------------------------ what the fourth fresh review of these fixes found
class OneStopLost:
    """A link on which one STOP never arrives: the first after `go` is set. Every other packet arrives and is
    answered. `after` is what the host sent from then on."""

    def __init__(self, dev):
        self.dev, self.go, self.lost, self.after = dev, False, False, []

    def write(self, data):
        t = xy2.parse_packet(data[:-1])[0]
        if self.lost:
            self.after.append(t)
        elif self.go and t == xy2.STOP:
            self.lost = True
            return
        self.dev.write(data)

    def read(self, n):
        return self.dev.read(n)

    def close(self):
        pass


@BOTH
def test_the_owed_stop_goes_out_before_the_cut_layers_report_is_read(xyrig, kind):
    """The third pass's tests counted STOPs, and passed with either of the two calls that send the owed STOP
    removed, because the other one sent it. This one holds the first call (cut_report): with a layer cut and its
    STOP not answered, STOP is sent again before the report is read, so the layer's row records a list that was
    stopped, not one still running."""
    r = xyrig(kind)
    r.supervisor()
    link = OneStopLost(r.dev)
    r.scan.link = link

    def stop(rig):
        link.go = True
        rig.sup.request_stop(False)
    r.in_layer(0, 0.2, stop)
    r.summary = r.sup.run([0])
    assert r.fault()["code"] == "OPERATOR_STOP" and link.lost, r.fault()
    assert xy2.STOP in link.after and xy2.REPORT in link.after, link.after
    assert link.after.index(xy2.STOP) < link.after.index(xy2.REPORT), link.after
    assert r.events("list", "REPORT")[-1]["data"]["end"] == "STOP"
    assert r.controller_fault() == "STOPPED" and not r.scan.controller()["armed"]


@BOTH
def test_the_owed_stop_goes_out_when_no_layer_is_open(xyrig, kind):
    """And this one holds the second call (stand_down), the only one reached when the run stops with no layer's
    list running: here at the RESET prompt, before the first layer. The stop sequence's one STOP never arrives,
    and the next packet the controller is sent is STOP again, before it is asked anything."""
    r = xyrig(kind, press_reset=False)
    link = OneStopLost(r.dev)

    def stop(rig):
        link.go = True
        rig.sup.request_stop(graceful=False)
    at_prompt(r, "scan_reset", stop)                         # before the supervisor is made: it takes r.operator
    r.supervisor()
    r.scan.link = link
    r.summary = r.sup.run([0, 1])
    assert r.fault()["code"] == "OPERATOR_STOP" and link.lost, r.fault()
    assert link.after and link.after[0] == xy2.STOP, link.after
    assert not r.scan.controller()["armed"]


@BOTH
def test_an_old_fault_is_logged_when_open_fails_after_clearing_it(xyrig, kind):
    """The driver's open() clears a fault whose cause is gone, then loads its correction table and parks the
    beam. When one of those raised, connect() never reached the log line for the fault that had just been cleared,
    and the next run found none. It is logged all the same, and a driver whose open() fails early has no record
    left from an open() before."""
    r = xyrig(kind)
    r.run([0])
    assert r.summary["result"] == "complete", r.fault()
    r.dev.set_inputs(permit=True, valve_open=True, o2_ok=True, host_ok=True, safety_ok=True)
    card = Xy2Scan(r.cfg, r.prog.timing(), link=r.dev, heartbeat_hz=0, reply_timeout_s=0.02)
    card.open()
    card.arm()
    r.dev.set_inputs(permit=False)                           # the permit drops with the controller armed: latched
    r.dev.set_inputs(permit=True)                            # and its cause is gone by the next run
    assert r.controller_fault() == "PERMIT"
    r.supervisor()

    def no_park(*a, **kw):
        raise xy2.Xy2Error("the park move was refused")
    r.scan.park = no_park                                    # open() has cleared the fault by the time it parks
    r.summary = r.sup.run([0])
    assert r.summary["result"] != "complete" and "park move was refused" in r.fault()["message"], r.fault()
    old = r.events("warning", "SCAN_OLD_FAULT")
    assert len(old) == 1 and "PERMIT" in old[0]["text"], r.log.events
    r.scan.boot = dict(fault="HW", cause=[], cleared=True, armed=False, busy=False)
    r.scan.link = None                                       # an open() that fails at its port
    r.scan.port = "/dev/ttyACM9"
    with pytest.raises(xy2.Xy2Error):
        r.scan.open()
    assert r.scan.boot is None
