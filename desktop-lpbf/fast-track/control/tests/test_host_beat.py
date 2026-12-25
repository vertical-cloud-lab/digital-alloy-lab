"""The host beat for the scan board's IN4 (the system review's S1): the spare Pico's program
(xy2-100/host-beat/main.py), the host side that feeds it (ftctl/hw/beat.py), and both in the supervisor's loop.

The beat must run through a layer upload, when the supervisor's loop doesn't poll, and must stop when the loop stops
for good. It is not a safety function: it tells the board that the control program is alive.
"""
import pytest

import xy2rig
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


# ---------------------------------------------------------------------------------------------------- in the machine
@pytest.fixture(scope="module")
def long_square():
    # each list runs about 4 s. Its contour holds the gate on for 59 ms, under the round beds' 67.7 ms (a 20 mm
    # square's contour would hold it for 99 ms, which the controller refuses now: review B1)
    return synthetic(3, size=12.0, hatch=0.03)


@pytest.mark.parametrize("kind", ["fake", "core"])
def test_a_build_runs_on_the_real_beat_chain(long_square, tmp_path, kind):
    """The supervisor's poll checks in, the feeder leases the Pico, the Pico's edges make P2, and the board's RESET
    takes. The beat keeps running through every layer's upload; at the end of the run it stops."""
    if kind == "core" and not xy2rig.xy2core.available():
        pytest.skip("no C compiler")
    r = xy2rig.XyRig(long_square, tmp_path, kind, beat=True)
    r.run([0, 1])
    assert r.summary["result"] == "complete", r.fault()
    assert r.pico.beat.expired == 0 and r.beat.fed > 100
    assert r.prompts.count("scan_reset") == 1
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
