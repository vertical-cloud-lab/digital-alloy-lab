"""The host beat for the scan board's IN4 (the system review's S1): the spare Pico's program
(xy2-100/host-beat/main.py), the host side that feeds it (ftctl/hw/beat.py), and both in the supervisor's loop.

The beat must run through a layer upload, when the supervisor's loop doesn't poll, and must stop when the loop stops
for good. It is not a safety function: it tells the board that the control program is alive.
"""
import threading
import time

import pytest

import xy2rig
from ftctl.hw import beat as beat_mod
from ftctl.hw import xy2
from ftctl.hw.beat import BeatError, HostBeat
from ftctl.scanprog import synthetic

PROG = xy2rig.beat_program()
BOARD_WINDOW_MAX_S = 0.333        # the board's P2 window at its longest (simulated; spec.md §3a)


class Clock:
    def __init__(self):
        self.t = 100.0

    def __call__(self):
        return self.t


def falls(beat, t0, t1, step=None):
    """Run the Pico's timer from t0 to t1 ms; the times of the pin's falling edges."""
    out, level = [], beat.level
    for t in range(t0, t1, step or PROG.HALF_PERIOD_MS):
        new = beat.tick(t)
        if level and not new:
            out.append(t)
        level = new
    return out


# ---------------------------------------------------------------------------------------------------- the Pico
def test_pico_is_silent_until_fed_and_stops_when_the_lease_runs_out():
    b = PROG.Beat()
    assert falls(b, 0, 1000) == [] and b.level == 0          # power-up: the line is held off (spec.md §3a)
    b.chars("F400\n", 1000)
    f = falls(b, 1000, 3000)
    assert f and f[0] <= 1020 and all(b_ - a == 2 * PROG.HALF_PERIOD_MS for a, b_ in zip(f, f[1:]))
    assert 1380 <= f[-1] <= 1400 and b.level == 0 and b.expired == 1     # the lease ran out: low, and no more edges
    assert 1000 / (2 * PROG.HALF_PERIOD_MS) >= 20            # the board asks for 20 Hz or more
    assert falls(b, 3000, 4000) == []


def test_pico_lease_is_extended_capped_and_dropped():
    b = PROG.Beat()
    for t in range(0, 2000, 100):                            # a feed every 100 ms keeps one unbroken wave
        b.chars("F400\n", t)
        falls(b, t, t + 100)
    assert b.beating(2000) and b.expired == 0 and b.feeds == 20
    b.chars("F99999\n", 2000)                                # no line buys more than MAX_LEASE_MS
    assert b.beating(2000 + PROG.MAX_LEASE_MS - 1) and not b.beating(2000 + PROG.MAX_LEASE_MS)
    b.chars("S\n", 2100)
    assert not b.beating(2100) and b.tick(2110) == 0
    b.chars("F0\n", 2200)
    assert not b.beating(2200)


def test_pico_ignores_noise_and_reports():
    b = PROG.Beat()
    assert b.chars("hello\nF12x\nF-5\n\x03\n" + "F" * 40 + "\nF 400\n", 0) == []
    assert not b.beating(0) and b.bad >= 5 and b.feeds == 0
    b.chars("F4", 10)                                        # a line split across reads
    b.chars("00\r\n", 20)
    assert b.beating(30) and b.feeds == 1
    (rep,) = b.chars("?\n", 30)
    assert rep.startswith("ft-beat 1 beating=1 lease_ms=390 ") and "feeds=1" in rep


def test_pico_lease_across_the_tick_counters_wrap():
    period = 1 << 30                                         # MicroPython's ticks_ms wraps; ticks_diff and ticks_add

    def diff(a, b):
        return ((a - b + period // 2) % period) - period // 2

    b = PROG.Beat(diff, lambda a, n: (a + n) % period)
    b.feed(400, period - 100)
    assert b.beating(period - 1) and b.beating(50) and b.beating(299) and not b.beating(300)


def test_pico_reads_the_lease_once_where_the_timer_can_end_it():
    """The timer's callback can run between two steps of the loop's beating() or report() and end the lease there.
    Each reads the deadline once: a second read would give None, and ticks_diff(None, now) is a TypeError that ends
    main() (the watchdog then restarts the Pico)."""
    class Raced(PROG.Beat):
        """The timer fires once, at fire_ms, right after the next read of the deadline."""
        fire_ms = None

        @property
        def deadline(self):
            value = self._deadline
            if self.fire_ms is not None:
                t, self.fire_ms = self.fire_ms, None
                self.tick(t)
            return value

        @deadline.setter
        def deadline(self, value):
            self._deadline = value

    b = Raced()
    b.feed(400, 0)                                           # the lease ends at 400
    b.fire_ms = 400
    assert b.beating(399) and b.expired == 1                 # the loop's answer for 399; the tick ended the lease
    assert not b.beating(399)
    b.feed(400, 1000)
    b.fire_ms = 1400
    assert b.report(1399).startswith("ft-beat 1 beating=1 lease_ms=1 ")      # both figures from the one read
    assert b.report(1399).startswith("ft-beat 1 beating=0 lease_ms=0 ") and b.expired == 2


def test_pico_drops_an_over_long_line_whole():
    """A line of more than 16 characters is dropped up to and including its newline. Only its first 17 characters
    were: seventeen characters of noise and then "F400" renewed the lease."""
    b = PROG.Beat()
    assert b.chars("X" * 17 + "F400\n", 0) == []
    assert b.feeds == 0 and not b.beating(1) and b.bad == 1
    assert b.chars("X" * 17 + "?\n", 10) == [] and b.bad == 2   # nor is its tail answered


def test_pico_reads_the_line_after_an_over_long_one():
    b = PROG.Beat()
    for ch in "X" * 40 + "\r\n" + "F400\n":                  # as main() reads them, one character at a time
        b.chars(ch, 0)
    assert b.feeds == 1 and b.beating(1)
    assert b.bad == 1                                        # the long line is counted once, whatever its length
    b.chars("S\n" + "Y" * 17 + "\nF400\n?\n", 500)            # and in one read
    assert b.feeds == 2 and b.beating(501) and b.bad == 2


# ---------------------------------------------------------------------------------------------------- the host side
def make_beat(**kw):
    clk = Clock()
    pico = xy2rig.FakePico(clk)
    hb = HostBeat(link=pico, clock=clk, threaded=False, **kw)
    hb.open()
    hb.start()
    return hb, pico, clk


def run(hb, pico, clk, seconds, checkin_every=None):
    """Simulated time: the feeder's step every period_s, the supervisor's check-in every checkin_every s (or never)."""
    t_end = clk.t + seconds
    next_ci = clk.t
    while clk.t < t_end - 1e-9:
        if checkin_every is not None and clk.t >= next_ci - 1e-9:
            hb.checkin()
            next_ci += checkin_every
        hb.step()
        clk.t += hb.period_s
        pico.advance()


def test_host_feeds_only_while_the_loop_checks_in():
    hb, pico, clk = make_beat()
    assert hb.identity.startswith("ft-beat 1 ")
    run(hb, pico, clk, 3.0)                                  # the loop has never checked in: no feed, no edge
    assert hb.fed == 0 and pico.falls == [] and not pico.p2()
    run(hb, pico, clk, 5.0, checkin_every=0.05)
    assert pico.p2() and hb.withheld == 30
    gaps = [b - a for a, b in zip(pico.falls, pico.falls[1:])]
    assert max(gaps) <= 0.0201                               # one unbroken wave: the feeds overlap
    t_stop = clk.t                                           # the loop stops for good
    run(hb, pico, clk, 6.0)
    last = pico.falls[-1]
    assert not pico.p2()
    assert t_stop + hb.stale_s - 0.06 <= last <= t_stop + hb.stale_s + hb.period_s + hb.lease_ms / 1000.0
    worst = last + BOARD_WINDOW_MAX_S - t_stop               # when the board's latch has cleared, at the latest
    assert worst < 3.0
    assert pico.beat.expired == 1 and hb.report()["beating"] == 0
    run(hb, pico, clk, 1.0, checkin_every=0.05)              # the loop is back: the beat is back
    assert pico.p2()


def test_host_beat_runs_through_a_layer_upload():
    """The supervisor's loop doesn't poll while it uploads a layer. A gap under stale_s doesn't stop the beat."""
    hb, pico, clk = make_beat()
    run(hb, pico, clk, 1.0, checkin_every=0.05)
    n0 = len(pico.falls)
    run(hb, pico, clk, 1.5)                                  # 1.5 s with no check-in
    run(hb, pico, clk, 1.0, checkin_every=0.05)
    gaps = [b - a for a, b in zip(pico.falls[n0 - 1:], pico.falls[n0:])]
    assert max(gaps) <= 0.0201 and pico.beat.expired == 0
    assert 1.5 <= hb.worst_checkin_gap_s < 1.7               # kept, for sizing stale_s from a dry run


def test_host_stop_and_unplug():
    hb, pico, clk = make_beat()
    run(hb, pico, clk, 1.0, checkin_every=0.05)
    hb.stop()                                                # the end of a run: the Pico is told to stop at once
    pico.advance()
    assert not pico.beat.beating(int(clk.t * 1000)) and not hb.running
    clk.t += 0.5
    assert not pico.p2()
    hb.start()
    pico.unplugged = True                                    # a write that fails is counted; nothing is raised
    hb.checkin()
    assert hb.step() is False and hb.errors == 1


class Bus:
    """The host's USB serial ports, for a HostBeat that opens its own: port name -> (serial number, device). It
    stands in for pyserial in ftctl.hw.beat (find_port's rule and SerialLink)."""

    def __init__(self, monkeypatch):
        self.ports = {}
        monkeypatch.setattr(beat_mod, "find_port", self.find)
        monkeypatch.setattr(beat_mod, "SerialLink", self.open)

    def find(self, serial_number):
        found = [name for name, (sn, _) in self.ports.items() if sn == serial_number]
        if len(found) != 1:
            raise BeatError(f"{len(found)} USB serial devices have the serial number {serial_number!r}")
        return found[0]

    def open(self, port):
        return self.ports[port][1]                           # KeyError: no such port


def test_host_opens_its_port_again_after_the_pico_re_enumerates(monkeypatch):
    """The beat Pico restarts, or its cable is reseated, and it comes back as a new USB device, here under another
    port name. Every write to the old port fails, and open() on the same object reused it, so the beat stayed off
    until the program was restarted. The feeder now closes the dead port and looks for the Pico again by serial
    number, at most once a second. Nothing is fed until it has answered by name, and then only while the loop
    checks in."""
    clk, bus = Clock(), Bus(monkeypatch)
    first = xy2rig.FakePico(clk)
    bus.ports["/dev/ttyACM1"] = ("beat-sn", first)
    hb = HostBeat(serial_number="beat-sn", clock=clk, threaded=False)
    hb.open()
    hb.start()
    run(hb, first, clk, 1.0, checkin_every=0.05)
    assert first.p2() and hb.link is first

    first.unplugged = True                                   # the Pico restarts: its port is gone
    del bus.ports["/dev/ttyACM1"]
    fed = hb.fed
    run(hb, first, clk, 3.0, checkin_every=0.05)             # the loop checks in all the while
    assert hb.fed == fed                                     # nothing to feed
    second = xy2rig.FakePico(clk)                            # back on USB under another name, and silent
    bus.ports["/dev/ttyACM2"] = ("beat-sn", second)
    tries = hb.stats().get("reopen_tries")
    run(hb, second, clk, 1.5, checkin_every=0.05)
    assert second.p2() and hb.fed > fed                      # the beat is back, with the program still running
    assert hb.link is second and second.beat.feeds == hb.fed - fed
    st = hb.stats()
    assert 2 <= tries <= 3 and st["reopen_tries"] == tries + 1 and st["reopened"] == 1     # once a second in the 3 s
    assert st["errors"] >= 30 and st["identity"].startswith("ft-beat 1 ")

    second.unplugged = True                                  # again, and this time the loop stops as well
    del bus.ports["/dev/ttyACM2"]
    run(hb, second, clk, 0.5, checkin_every=0.05)
    run(hb, second, clk, 3.0)                                # no check-in for 3 s: past stale_s
    third = xy2rig.FakePico(clk)
    bus.ports["/dev/ttyACM1"] = ("beat-sn", third)
    run(hb, third, clk, 3.0)                                 # the Pico is back and the loop is not: no feed
    assert third.beat.feeds == 0 and not third.p2()
    run(hb, third, clk, 1.0, checkin_every=0.05)             # the loop is back: the beat is back
    assert third.p2() and hb.link is third and hb.stats()["reopened"] == 2

    hb.stop()                                                # the end of a run; the Pico restarts before the next
    del bus.ports["/dev/ttyACM1"]
    third.unplugged = True
    with pytest.raises(BeatError):
        hb.open()                                            # still away: the next run stops here, by name
    fourth = xy2rig.FakePico(clk)
    bus.ports["/dev/ttyACM3"] = ("beat-sn", fourth)
    assert hb.open().startswith("ft-beat 1 ") and hb.link is fourth    # the same object opens the port anew
    hb.start()
    run(hb, fourth, clk, 1.0, checkin_every=0.05)
    assert fourth.p2()
    hb.close()
    assert hb.link is None and not hb.running


def test_host_does_not_feed_another_device_that_took_the_port(monkeypatch):
    """Opened by name, the port can belong to another device after a replug. The feeder asks it for its name, as
    open() does, closes it again and feeds it nothing."""
    class Other:
        def __init__(self):
            self.got, self.closed = b"", 0

        def write(self, data):
            self.got += data

        def readline(self):
            return b"MicroPython v1.24 on a board that is not the beat Pico\r\n"

        def close(self):
            self.closed += 1

    clk, bus = Clock(), Bus(monkeypatch)
    pico, other = xy2rig.FakePico(clk), Other()
    bus.ports["/dev/ttyACM1"] = ("", pico)
    hb = HostBeat(port="/dev/ttyACM1", clock=clk, threaded=False)
    hb.open()
    hb.start()
    run(hb, pico, clk, 0.5, checkin_every=0.05)
    pico.unplugged = True
    bus.ports["/dev/ttyACM1"] = ("", other)
    run(hb, pico, clk, 3.0, checkin_every=0.05)
    assert other.got.count(b"?") == other.closed >= 2 and b"F" not in other.got
    assert hb.link is None and hb.stats()["reopened"] == 0


def test_host_feeder_thread_feeds_and_ends():
    """The feeder as a thread on the real clock (the other tests run step() themselves): it feeds while the loop
    checks in, and stop() ends it."""
    pico = xy2rig.FakePico(time.monotonic)
    hb = HostBeat(link=pico, period_s=0.01)
    hb.open()
    hb.start()
    t_end = time.monotonic() + 0.3
    while time.monotonic() < t_end:
        hb.checkin()
        time.sleep(0.01)
    assert any(t.name == "host-beat" for t in threading.enumerate())
    hb.stop()
    fed = hb.fed
    assert fed >= 3 and pico.beat.feeds == fed and not hb.running
    assert not any(t.name == "host-beat" for t in threading.enumerate())
    time.sleep(0.05)
    assert hb.fed == fed and not pico.beat.beating(int(time.monotonic() * 1000))


def test_host_refuses_a_device_that_is_not_the_beat_pico():
    class Other:
        def write(self, data):
            pass

        def readline(self):
            return b""

        def close(self):
            pass
    with pytest.raises(BeatError):
        HostBeat(link=Other(), threaded=False).open()
    with pytest.raises(BeatError):
        HostBeat(threaded=False).open()                      # no port and no serial number
    with pytest.raises(ValueError):
        HostBeat(link=Other(), period_s=0.5, lease_ms=400)   # a lease shorter than the feed period would gap


def test_host_refuses_a_stale_s_that_is_not_a_time_in_its_range():
    """stale_s is a finite number of seconds, longer than the feed period and at most STALE_MAX_S. float("inf") was
    taken before, and the feeder then never withheld. At the longest stale_s taken, the beat still stops after
    the loop does."""
    link = xy2rig.FakePico(Clock())
    for bad in (float("inf"), float("-inf"), float("nan"), 0, -1.0, 0.05, 0.1, 10.001, 1e9, "2", None, True):
        with pytest.raises(ValueError):
            HostBeat(link=link, stale_s=bad, threaded=False)
    with pytest.raises(ValueError):
        HostBeat(link=link, stale_s=0.3, period_s=0.3, threaded=False)       # not longer than the feed period
    for ok in (0.11, 1, 2.0, beat_mod.STALE_MAX_S):
        assert HostBeat(link=link, stale_s=ok, threaded=False).stale_s == ok
    assert beat_mod.STALE_MAX_S == 10.0
    hb, pico, clk = make_beat(stale_s=beat_mod.STALE_MAX_S)
    run(hb, pico, clk, 1.0, checkin_every=0.05)
    t_stop = clk.t                                           # the loop stops for good
    run(hb, pico, clk, beat_mod.STALE_MAX_S + 2.0)
    assert not pico.p2() and hb.withheld > 0
    assert t_stop + hb.stale_s - 0.2 <= pico.falls[-1] <= t_stop + hb.stale_s + hb.period_s + hb.lease_ms / 1000.0


def test_host_start_does_not_feed_on_the_check_in_of_the_run_before():
    """stop() forgets the last check-in. A start() within stale_s of it feeds nothing until the loop checks in
    again."""
    hb, pico, clk = make_beat()
    run(hb, pico, clk, 1.0, checkin_every=0.05)
    assert pico.p2() and hb.withheld == 0
    hb.stop()                                                # the end of a run, 0.1 s after its last check-in
    fed = hb.fed
    hb.start()                                               # the next run starts at once: well within stale_s
    run(hb, pico, clk, 1.0)                                  # its loop has not checked in yet
    assert hb.fed == fed and hb.withheld == 10 and not hb.alive() and not pico.p2()
    run(hb, pico, clk, 0.5, checkin_every=0.05)              # now it has
    assert hb.fed > fed and pico.p2()


def lost_port(monkeypatch):
    """A HostBeat that opened its own port, running, with the loop checking in, after the Pico has gone from USB:
    the port is closed and one try at opening it again has failed."""
    clk, bus = Clock(), Bus(monkeypatch)
    first = xy2rig.FakePico(clk)
    bus.ports["/dev/ttyACM1"] = ("beat-sn", first)
    hb = HostBeat(serial_number="beat-sn", clock=clk, threaded=False)
    hb.open()
    hb.start()
    run(hb, first, clk, 0.5, checkin_every=0.05)
    first.unplugged = True
    del bus.ports["/dev/ttyACM1"]
    run(hb, first, clk, 0.5, checkin_every=0.05)
    assert hb.link is None and hb.running and hb.reopen_tries == 1 and hb.reopened == 0
    return hb, clk, bus


class CountedPico(xy2rig.FakePico):
    closed = 0

    def close(self):
        self.closed += 1


def test_host_reopen_that_outlasts_stop_does_not_install_its_port(monkeypatch):
    """stop() comes while the feeder is opening the port again. The port it gets is closed and not installed: after
    stop() the object holds no port, and the Pico found there is not fed."""
    hb, clk, bus = lost_port(monkeypatch)
    second = CountedPico(clk)                                # back on USB under another name
    bus.ports["/dev/ttyACM2"] = ("beat-sn", second)

    def opening(port):
        hb.stop()                                            # the run ends while the port is being opened
        return bus.open(port)
    monkeypatch.setattr(beat_mod, "SerialLink", opening)
    clk.t += beat_mod.REOPEN_S
    hb.checkin()
    assert hb.step() is False
    assert hb.reopen_tries == 2 and not hb.running           # the try was made, and stop() ran inside it
    assert hb.link is None and hb.reopened == 0 and second.closed == 1 and second.beat.feeds == 0


def test_host_does_not_look_for_its_port_after_stop(monkeypatch):
    """After stop() the feeder does not try to open a failed port again, even while the loop goes on checking in:
    no port is opened, asked for its name or installed."""
    hb, clk, bus = lost_port(monkeypatch)
    second = CountedPico(clk)
    bus.ports["/dev/ttyACM2"] = ("beat-sn", second)
    opened = []
    monkeypatch.setattr(beat_mod, "SerialLink", lambda port: opened.append(port) or bus.open(port))
    hb.stop()
    for _ in range(30):                                      # 3 s: three tries, if it were still running
        hb.checkin()
        assert hb.step() is False
        clk.t += hb.period_s
    assert opened == [] and hb.reopen_tries == 1 and hb.link is None and second.closed == 0
    hb.start()                                               # the next run's start() without open(): it looks again
    hb.checkin()
    assert hb.step() is False and opened == ["/dev/ttyACM2"] and hb.link is second and hb.reopened == 1


# ---------------------------------------------------------------------------------------------------- in the machine
@pytest.fixture(scope="module")
def long_square():
    # each list runs about 4 s. Its contour holds the gate on for 59 ms, under the round beds' 67.7 ms (a 20 mm
    # square's contour would hold it for 99 ms, which the controller refuses now: review B1)
    return synthetic(3, size=12.0, hatch=0.03)


@pytest.mark.parametrize("kind", ["fake", "core"])
def test_a_build_runs_on_the_real_beat_chain(long_square, tmp_path, kind):
    """The supervisor's poll checks in, the feeder leases the Pico, the Pico's edges make P2, and the board's RESET
    takes, once. Over the two layers the lease never runs out. This rig's upload takes no simulated time, so the
    test does not show the beat running through an upload: test_host_beat_runs_through_a_layer_upload does, on the
    feeder alone. The run leaves the beat running; it stops when the driver is closed, which the test does itself."""
    if kind == "core" and not xy2rig.xy2core.available():
        pytest.skip("no C compiler")
    r = xy2rig.XyRig(long_square, tmp_path, kind, beat=True)
    r.run([0, 1])
    assert r.summary["result"] == "complete", r.fault()
    assert r.pico.beat.expired == 0 and r.beat.fed > 100
    assert r.prompts.count("scan_reset") == 1
    assert r.beat.running                                    # still fed after the run: what stops it is the close
    r.scan.close()
    r.clock.sleep(1.0)
    assert not r.host_beat and not r.beat.running


@pytest.mark.parametrize("kind", ["fake", "core"])
def test_a_hung_supervisor_stops_the_beat_and_the_board_cuts_the_list(long_square, tmp_path, kind):
    """S1's reason: the supervisor's loop hangs 0.3 s into a list that still has seconds to run, while the driver's
    USB STATUS thread goes on. The beat stops, the board's latch clears, the controller cuts the list, and the fault
    names the host beat. Without a beat tied to the loop the list would have run to its end."""
    if kind == "core" and not xy2rig.xy2core.available():
        pytest.skip("no C compiler")
    r = xy2rig.XyRig(long_square, tmp_path, kind, beat=True)
    r.hang_in_layer(1, 0.3, 8.0)
    r.run([0, 1])
    f = r.fault()
    assert r.summary["result"] == "fault" and f["code"] == "RTC_ERROR", f
    assert "PERMIT" in f["message"] and "the host beat stopped" in f["message"]
    rep = r.scan.layer_report()
    ran_s = rep["frames"] * xy2.TICK
    hb = r.beat
    limit = 0.3 + hb.stale_s + hb.period_s + hb.lease_ms / 1000.0 + xy2rig.P2_WINDOW_S + 0.25    # the rig's 0.1 s steps
    assert rep["end"] == "FAULT" and 0.3 + hb.stale_s - 0.1 <= ran_s <= limit < rep["planned"] * xy2.TICK
    assert r.log.layers[-1]["complete"] == 0.0


@pytest.mark.parametrize("kind", ["fake", "core"])
def test_a_beat_this_program_is_not_sending_stops_the_run_at_the_start(long_square, tmp_path, kind):
    """The review's F17: before its first feed the program requires the board to report no host beat. With the
    bring-up kit's bench beat left on J4 (or IN4 shorted), P2 would hold with this program hung, so the run stops at
    connect(), before the purge, and says why. Nothing has been fed."""
    if kind == "core" and not xy2rig.xy2core.available():
        pytest.skip("no C compiler")
    r = xy2rig.XyRig(long_square, tmp_path, kind, beat=True)     # (the check waits 1.5 s of real time)
    r.other_beat = True
    r.step()
    r.run([0])
    f = r.fault()
    assert r.summary["result"] == "fault" and f["code"] == "RTC_ERROR", f
    assert "a host beat on IN4 that this program is not sending" in f["message"]
    assert r.beat.fed == 0 and r.pico.beat.feeds == 0 and not r.dev.executed
    assert "PURGE" not in [e["code"] for e in r.events("state")] and not r.prompts


@pytest.mark.parametrize("wrong", ["another device", "unplugged"])
def test_a_missing_or_wrong_beat_pico_is_the_scan_paths_fault(long_square, tmp_path, wrong):
    """The review's F22: the beat Pico missing, or another device on its port, ended the run as INTERNAL_ERROR
    ("unexpected: BeatError"). It is the scan path's own fault now, named, and still before the purge."""
    r = xy2rig.XyRig(long_square, tmp_path, "fake", beat=True)
    if wrong == "unplugged":
        r.pico.unplugged = True
    else:
        r.pico.readline = lambda: b"MicroPython v1.24 on a board that is not the beat Pico\r\n"
    r.run([0])
    f = r.fault()
    assert r.summary["result"] == "fault" and f["code"] == "RTC_ERROR", f
    assert ("does not answer" if wrong == "unplugged" else "did not answer as the beat Pico") in f["message"]
    assert "unexpected" not in f["message"] and "PURGE" not in [e["code"] for e in r.events("state")]


def test_the_figure_for_sizing_the_limit_is_the_armed_one(long_square, tmp_path):
    """The review's F22: the cooldown and the vent poll every 2 s, after the controller is disarmed, so the longest
    gap between check-ins read 2.0 s on every complete run. The gap with the controller armed is kept apart, and
    that is the one to hold against the feeder's 2 s limit."""
    r = xy2rig.XyRig(long_square, tmp_path, "fake", beat=True)
    r.run([0, 1])
    assert r.summary["result"] == "complete", r.fault()
    st = r.beat.stats()
    assert st["worst_checkin_gap_s"] >= 1.9 and 0 < st["worst_checkin_gap_armed_s"] <= 0.5 + 1e-6, st
    assert st["worst_checkin_gap_armed_s"] < r.beat.stale_s / 2
