"""The Pico program's commands and stop conditions, run under CPython on fake pins (../sim/fakepico.py).

Each test drives ../pico/main.py's own Bringup and Outputs classes on a clock moved by hand, and checks what every
output pin is left at. "Safe" means: no state machine running, and GATE_REQ, WD_HB and SYNC held low as plain GPIOs
(CLK high, the DAC's /SYNC high). This tests the program's logic; the rp2040js run (tests/emu/) tests it on a real
MicroPython build.

    python -m pytest -q tests/test_pico_logic.py      # from bring-up/
"""
from __future__ import annotations

import pathlib
import sys

import pytest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "sim"))
import fakepico  # noqa: E402

GATE_REQ, WD_HB, SYNC, CLK, XP, YP = 8, 9, 3, 2, 4, 5


class Rig:
    def __init__(self):
        self.clock = fakepico.Clock()
        self.mod, self.hw = fakepico.load_main(self.clock)
        self.said = []
        self.out = self.mod.Outputs()
        self.b = self.mod.Bringup(self.out, self.clock, self.said.append)

    def cmd(self, line):
        n = len(self.said)
        self.b.line(line)
        return self.said[n:]

    def tick(self, ms=0, step=2):
        """Move the clock ms milliseconds, calling tick() every `step` ms like the loop does."""
        end = self.clock() + ms
        while True:
            self.b.tick()
            if self.clock() >= end:
                break
            self.clock.advance(min(step, end - self.clock()))
        return self.said

    def wait(self, ms):
        """Move the clock with a keepalive every 100 ms, as bringup.py sends them."""
        while ms > 0:
            d = min(100, ms)
            self.tick(d)
            self.cmd("K")
            ms -= d
        return self.said

    def sm(self, i):
        return self.hw.sms.get(i)

    def all_on(self):
        assert self.cmd("HELLO")[0].startswith("OK HELLO")
        assert self.cmd("FRAMES ON") == ["OK FRAMES ON"]
        assert self.cmd("HB ON") == ["OK HB ON"]
        assert self.cmd("GATE PULSE 60") == ["OK GATE PULSE 60"]
        assert self.hw.active_sms() == [0, 4, 5]

    def assert_safe(self):
        hw = self.hw
        assert hw.active_sms() == []
        assert hw.level(GATE_REQ) == 0 and hw.level(WD_HB) == 0 and hw.level(SYNC) == 0
        assert hw.level(CLK) == 1 and hw.level(XP) == 0 and hw.level(YP) == 0
        assert hw.level(13) == 1 and hw.level(10) == 0 and hw.level(11) == 0     # DAC idle
        assert self.out.gate == "LOW" and not self.out.frames and not self.out.hb


@pytest.fixture
def rig():
    return Rig()


def test_power_up_is_safe(rig):
    rig.assert_safe()
    # GATE_REQ is the first pin the program touches
    first = [e for e in rig.hw.log if e[1] == "pin"][0]
    assert first[2] == GATE_REQ and first[3] is True and first[4] == 0
    assert rig.hw.wdt is None and not rig.b.session


def test_nothing_starts_before_hello(rig):
    for c in ("FRAMES ON", "HB ON", "GATE HIGH 5", "GATE PULSE 1", "TEST STOPFRAMES"):
        r = rig.cmd(c)
        assert r and r[0].startswith("ERR no session")
        rig.assert_safe()


def test_hello_arms_watchdog_and_session(rig):
    r = rig.cmd("HELLO")
    assert r[0].startswith("OK HELLO bringup ") and "RP2350 150 MHz" in r[0]
    assert rig.hw.wdt["timeout"] == 2000 and rig.b.session
    rig.assert_safe()


def test_frames_heartbeat_gate_programs(rig):
    rig.all_on()
    f, h, g = rig.sm(0), rig.sm(4), rig.sm(5)
    assert f.prog is rig.mod.xy2_frames and f.freq == 30_000_000 and f.bases["sideset"] == CLK
    assert f.bases["out"] == XP and f.fifo == [rig.mod.WORD_A, rig.mod.WORD_B]
    assert h.prog is rig.mod.wd_hb and h.freq == 30_000 and h.bases["set"] == WD_HB and h.fifo == [3] * 8
    assert g.prog is rig.mod.gate_req and g.freq == 1_000_000 and g.bases["set"] == GATE_REQ
    assert g.fifo == [60 * 1000 - 1, 497, 496]                # 60 000 pulses of 500 us high, 500 us low
    for p in (CLK, SYNC, XP, YP):
        assert rig.hw.level(p) == "PIO"
    assert rig.hw.level(GATE_REQ) == "PIO" and rig.hw.level(WD_HB) == "PIO"


def test_gate_high_words_and_end(rig):
    rig.cmd("HELLO")
    assert rig.cmd("GATE HIGH 500") == ["OK GATE HIGH 500"]
    assert rig.sm(5).fifo == [0, 500000 - 3, 6]
    rig.wait(501)
    assert rig.out.gate == "HIGH"
    rig.wait(1)                                               # 500 ms + 2 ms: the loop takes the pin back
    assert rig.out.gate == "LOW" and "EV GATE DONE" in rig.said
    assert rig.hw.level(GATE_REQ) == 0 and not rig.sm(5).is_active


@pytest.mark.parametrize("bad", ["GATE PULSE 0", "GATE PULSE 121", "GATE HIGH 0", "GATE HIGH 1001", "GATE HIGH -5",
                                 "GATE HIGH 5.5", "GATE HIGH", "GATE ON", "gate high 5", "FRAMES", "HB MAYBE",
                                 "TEST", "TEST STOPLASER", "FRAMES ON NOW", "HELLO THERE", "LASER ON", "x"])
def test_any_bad_command_stops_everything(rig, bad):
    rig.all_on()
    r = rig.cmd(bad)
    assert len(r) == 1 and r[0].startswith("ERR ") and r[0].endswith("all outputs off")
    rig.assert_safe()


def test_keepalive_loss_stops_everything(rig):
    rig.all_on()
    rig.tick(400)
    rig.cmd("K")                                              # a line within 0.5 s keeps it going
    rig.tick(498)
    assert rig.hw.active_sms() == [0, 4, 5]
    rig.tick(4)
    rig.assert_safe()
    assert any(s.startswith("EV STOP keepalive") for s in rig.said)
    assert not rig.b.session
    r = rig.cmd("GATE HIGH 5")                                # nothing restarts until a new HELLO
    assert r[0].startswith("ERR no session")
    rig.assert_safe()


def test_stop_and_bye(rig):
    rig.all_on()
    assert rig.cmd("STOP") == ["OK STOP"]
    rig.assert_safe()
    rig.all_on()
    assert rig.cmd("BYE") == ["OK BYE"]
    rig.assert_safe()
    assert not rig.b.session
    rig.tick(5000)                                            # no session: no keepalive stop message
    assert not any(s.startswith("EV STOP") for s in rig.said)


def test_watchdog_fed_by_tick(rig):
    rig.cmd("HELLO")
    for _ in range(10):
        rig.tick(100)
        assert rig.clock() - rig.hw.wdt["fed"] <= 2
        rig.cmd("K")


def test_heartbeat_lease_topped_up(rig):
    rig.cmd("HELLO")
    rig.cmd("HB ON")
    h = rig.sm(4)
    h.drain(5)
    rig.tick(0)
    assert h.fifo == [3] * 8                                  # the loop refills the FIFO, never past full
    rig.cmd("HB OFF")
    assert not h.is_active and rig.hw.level(WD_HB) == 0


def test_test_stopframes_sequence(rig):
    rig.cmd("HELLO")
    r = rig.cmd("TEST STOPFRAMES")
    assert r[0].startswith("ERR TEST needs")
    rig.assert_safe()
    rig.cmd("HELLO")
    rig.cmd("FRAMES ON")
    rig.cmd("HB ON")
    t0 = rig.clock()
    assert rig.cmd("TEST STOPFRAMES") == ["OK TEST STOPFRAMES"]
    assert rig.sm(5).fifo == [0, 60000 - 3, 6]
    rig.tick(19)
    rig.cmd("K")
    assert rig.out.frames
    rig.tick(1)
    assert not rig.out.frames and rig.hw.level(SYNC) == 0 and rig.out.hb and rig.out.gate == "HIGH"
    rig.tick(42)
    assert rig.out.gate == "LOW" and rig.hw.level(GATE_REQ) == 0
    rig.tick(28)
    assert rig.said[-1] == "EV TEST DONE" and rig.clock() - t0 == 90


def test_test_stophb_sequence(rig):
    rig.cmd("HELLO")
    rig.cmd("FRAMES ON")
    rig.cmd("HB ON")
    rig.cmd("TEST STOPHB")
    rig.tick(20)
    assert not rig.out.hb and rig.hw.level(WD_HB) == 0 and rig.out.frames and rig.out.gate == "HIGH"


def test_gate_low_aborts_a_job(rig):
    rig.cmd("HELLO")
    rig.cmd("GATE PULSE 120")
    assert rig.cmd("GATE LOW") == ["OK GATE LOW"]
    g = rig.sm(5)
    assert not g.is_active and "set(pins, 0)" in g.execs and rig.hw.level(GATE_REQ) == 0


def test_line_too_long_and_odd_bytes_are_errors():
    """The serial loop in run() turns these into fail(); check the handler's side of it."""
    rig = Rig()
    rig.all_on()
    rig.b.fail("line too long")
    rig.assert_safe()


def test_pad_drive_checked_not_assumed():
    rig = Rig()
    pads = rig.mod._PADS
    for p in (CLK, SYNC, XP, YP, 6):
        assert rig.mod.pad_drive_ok(p)                        # 4 mA, slow slew: the reset values
    rig.hw.mem[pads + 4 + 4 * SYNC] = 0x56 | 0x31            # as if something had set 12 mA, fast
    assert not rig.mod.pad_drive_ok(SYNC)
    rig.mod.set_pad_drive(SYNC)
    assert rig.mod.pad_drive_ok(SYNC)


def test_unknown_chip_touches_no_registers():
    mod, hw = fakepico.load_main(chip="something else")
    assert mod._CHIP == "?" and mod._PADS is None and mod._WATCHDOG is None
    mod.Outputs()
    mod.disable_watchdog()
    assert hw.mem == {}
