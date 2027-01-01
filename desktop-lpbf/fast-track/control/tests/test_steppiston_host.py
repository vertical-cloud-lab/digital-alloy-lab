"""The screw piston's firmware itself, not its Python model (PR 689).

firmware/steppiston/steppiston.ino is compiled for the PC with g++ (tests/firmware_host: a stand-in for Arduino.h, and
a model of what the pins lead to: the driver and the screw, the home switch, K8's contact and the AS5311's SSI
frames). The PC's own driver, StepDirAxis, talks to it as it would to the Teensy. Until now the tests and the
simulation ran only against FakeController, a model of this firmware written by hand, so a mistake made in both was
invisible; and the sketch wasn't compiled by any test.

What this can't show: the Teensy's timing, its pins' levels, the real AS5311, or SCALE_SIGN and DIR_SIGN on the
machine. It shows that the sketch compiles as C++ and that its logic does what the driver and the supervisor expect.
"""
import pathlib
import shutil
import subprocess

import pytest

from ftctl.config import Config
from ftctl.hw.stepdir import FakeController, FakeLink, StepDirAxis

HERE = pathlib.Path(__file__).resolve().parent
HOST = HERE / "firmware_host"
GXX = shutil.which("g++")
pytestmark = pytest.mark.skipif(GXX is None, reason="no g++ to compile the firmware for the PC")


@pytest.fixture(scope="session")
def binary(tmp_path_factory):
    out = tmp_path_factory.mktemp("steppiston") / "steppiston"
    r = subprocess.run([GXX, "-std=c++17", "-O1", "-Wall", "-Werror", "-I", str(HOST), str(HOST / "host.cpp"),
                        "-o", str(out)], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr[-3000:]
    return out


class Bench:
    """The firmware as a process: StepDirAxis's link (request) and its clock (sleep), and the hands on the machine."""

    def __init__(self, binary):
        self.p = subprocess.Popen([str(binary)], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True, bufsize=1)

    def _say(self, line):
        self.p.stdin.write(line + "\n")
        self.p.stdin.flush()
        return self.p.stdout.readline().strip()

    def request(self, line):
        r = self._say("> " + line)
        assert r.startswith("< "), r
        return r[2:]

    def sleep(self, s):
        assert self._say(f"run {s * 1000.0:.3f}") == "ok"

    def k8(self, on):
        assert self._say(f"k8 {int(on)}") == "ok"

    def trip(self, um):
        assert self._say(f"trip {um}") == "ok"

    def push(self, um):
        assert self._say(f"push {um}") == "ok"

    def jump(self, um):
        assert self._say(f"jump {um}") == "ok"

    def spike(self, us):
        assert self._say(f"spike {us}") == "ok"

    def stuck(self, on):
        assert self._say(f"stuck {int(on)}") == "ok"

    def scale(self, ok):
        assert self._say(f"scale {int(ok)}") == "ok"

    def true_um(self):
        return float(self._say("true").split()[1])

    def close(self):
        self.p.stdin.close()
        self.p.wait(timeout=5)


@pytest.fixture
def bench(binary):
    b = Bench(binary)
    yield b
    b.close()


def axis(bench):
    return StepDirAxis(bench, Config().screw, sleep=bench.sleep)


def test_the_sketch_compiles_and_answers_a_status_of_14_fields(bench):
    ax = axis(bench)
    reply = bench.request("?")
    assert reply.startswith("S ") and len(reply.split()) == 15
    s = ax.status()
    assert (s["homed"], s["stg"], s["kept"], s["shift"], s["ena"]) == (0, 1, 0, 0, 1)
    assert ax.flags() == {"WR"}


def test_the_first_home_zeroes_the_pulses_and_the_scale_and_a_move_lands_where_asked(bench):
    ax = axis(bench)
    ax.home()
    s = ax.status()
    assert (s["homed"], s["pos"], s["scale"], s["kept"], s["shift"], s["err"]) == (1, 0, 0, 0, 0, 0)
    assert bench.true_um() == pytest.approx(0.0, abs=1.0)          # at the switch's edge
    assert ax.home_reference() == dict(kept=False, shift_um=0.0)
    ax.move_abs(3.0, wait=True)
    assert bench.true_um() == pytest.approx(3000.0, abs=1.0)
    assert ax.position() == pytest.approx(3.0)
    assert abs(ax.following_error_um()) < 1.0


def test_a_move_is_refused_before_a_home(bench):
    ax = axis(bench)
    with pytest.raises(RuntimeError, match="not homed"):
        ax.move_abs(1.0)


@pytest.mark.parametrize("switch_um, sink_um", [(60.0, 400.0), (-45.0, 0.0), (95.0, 2500.0)])
def test_a_home_with_keep_after_k8_dropped_puts_the_platen_back(bench, switch_um, sink_um):
    """The E-stop in a build: K8 out, the platen sinks unpowered, STAGES ON, and the home switch trips somewhere else
    in its 0.10 mm band. With keep, the driver's next move to the layer's height lands where the layers were spread.
    A plain home after it lands off by what the switch moved, which is what every resume did before PR 689."""
    ax = axis(bench)
    ax.home()
    ax.move_abs(3.0, wait=True)
    assert bench.true_um() == pytest.approx(3000.0, abs=1.0)

    bench.k8(False)
    bench.sleep(0.01)
    s = ax.status()
    assert (s["homed"], s["stg"], s["err"], s["busy"]) == (0, 0, 7, 0)
    assert {"WR", "FP"} <= ax.flags()
    with pytest.raises(RuntimeError, match="stages off"):
        ax.move_abs(3.0)
    with pytest.raises(RuntimeError, match="stages off"):
        ax.home(wait=False, keep=True)
    bench.push(-sink_um)                      # the scale, on the Teensy's own 3.3 V, follows it
    bench.sleep(0.5)
    bench.k8(True)
    bench.trip(switch_um)

    ax.home(keep=True)
    ref = ax.home_reference()
    assert ref["kept"] is True and ref["shift_um"] == pytest.approx(switch_um, abs=2.0)    # a pulse and a count
    assert ax.flags() == set()
    ax.move_abs(3.0, wait=True)
    assert bench.true_um() == pytest.approx(3000.0, abs=1.5)        # the build's height, not the new switch edge's
    assert ax.position() == pytest.approx(3.0, abs=0.002)
    assert abs(ax.following_error_um()) < 1.5

    ax.home()                                                       # as before PR 689: the scale zeroed again
    assert ax.home_reference() == dict(kept=False, shift_um=0.0)
    ax.move_abs(3.0, wait=True)
    assert bench.true_um() == pytest.approx(3000.0 + switch_um, abs=1.5)


def test_a_second_kept_home_still_refers_to_the_first(bench):
    ax = axis(bench)
    ax.home()
    for switch_um in (40.0, -30.0, 75.0):
        bench.k8(False)
        bench.sleep(0.01)
        bench.k8(True)
        bench.trip(switch_um)
        ax.home(keep=True)
        ref = ax.home_reference()
        assert ref["kept"] is True and ref["shift_um"] == pytest.approx(switch_um, abs=2.0)
        ax.move_abs(2.0, wait=True)
        assert bench.true_um() == pytest.approx(2000.0, abs=1.5)


def test_a_scale_that_slipped_a_pole_pair_shows_as_a_shift_the_supervisor_refuses(bench):
    """The AS5311 counts within a 2 mm pole pair, and the firmware unwraps up to 1 mm between its 2 kHz readings. A
    platen that moved further than that between two readings (2 m/s: not a thing this screw can do, so it stands for
    a miscount) leaves the kept zero a whole pole pair off. The firmware can't know; the home's shift then reads about
    2 mm, far over Config.screw.shift_max_um, and Supervisor._piston_rehomed ends the build for a look."""
    ax = axis(bench)
    ax.home()
    ax.move_abs(3.0, wait=True)
    bench.k8(False)
    bench.sleep(0.01)
    bench.jump(-1500.0)
    bench.sleep(0.01)
    bench.k8(True)
    bench.trip(20.0)
    ax.home(keep=True)
    ref = ax.home_reference()
    assert ref["kept"] is True
    assert abs(ref["shift_um"] - 20.0) == pytest.approx(2000.0, abs=1.0)
    assert abs(ref["shift_um"]) > Config().screw.shift_max_um


@pytest.mark.parametrize("gap_s, kept", [(0.010, True), (0.030, False)])
def test_a_gap_in_the_scales_readings_over_20_ms_loses_the_zero(bench, gap_s, kept):
    ax = axis(bench)
    ax.home()
    ax.move_abs(3.0, wait=True)
    bench.scale(False)
    bench.sleep(gap_s)
    bench.scale(True)
    bench.sleep(0.01)
    ax.home(keep=True)
    assert ax.home_reference()["kept"] is kept
    if not kept:                                # a new zero: the next keep refers to this home
        assert ax.status()["scale"] == 0
        ax.home(keep=True)
        assert ax.home_reference()["kept"] is True


def test_a_keep_with_no_first_home_is_a_plain_home(bench):
    ax = axis(bench)
    ax.home(keep=True)                          # a reset Teensy: no zero to keep
    assert ax.home_reference() == dict(kept=False, shift_um=0.0)
    assert ax.status()["homed"] == 1


@pytest.mark.parametrize("below_um", [300.0, 1800.0, 2500.0, 4200.0])
def test_a_home_from_below_the_switchs_edge_still_ends_at_the_edge(bench, below_um):
    """Unpowered, the platen can sink onto the screw's bottom stop, below the home switch's edge. The home used to back
    off once, by 1 mm, and take the slow approach's first sight of the switch as its edge: from 2.5 mm below, it
    reported "homed" 1.5 mm below the edge, and every position of the build was that much low. Now it backs off until
    the switch lets go."""
    ax = axis(bench)
    bench.push(-5000.0 - below_um)
    assert bench.true_um() == pytest.approx(-below_um, abs=0.01) and ax.status()["home"] == 1
    ax.home()
    assert ax.status()["homed"] == 1 and ax.flags() == set()
    assert bench.true_um() == pytest.approx(0.0, abs=1.0)
    ax.move_abs(3.0, wait=True)
    assert bench.true_um() == pytest.approx(3000.0, abs=1.0)


def test_a_platen_sunk_below_the_switch_in_a_build_is_put_back_by_the_home_with_keep(bench):
    ax = axis(bench)
    ax.home()
    ax.move_abs(3.0, wait=True)
    bench.k8(False)
    bench.sleep(0.01)
    bench.push(-5500.0)                         # onto the bottom stop, 2.5 mm under the switch's edge
    bench.k8(True)
    bench.trip(40.0)
    ax.home(keep=True)
    ref = ax.home_reference()
    assert ref["kept"] is True and ref["shift_um"] == pytest.approx(40.0, abs=2.0)
    ax.move_abs(3.0, wait=True)
    assert bench.true_um() == pytest.approx(3000.0, abs=1.5)


@pytest.mark.parametrize("approach, after_s", [("fast", 0.5), ("slow", 3.3), ("slow", 4.5)])
@pytest.mark.parametrize("spike_us", [20, 40])
def test_a_spike_on_the_home_input_is_not_the_switch(bench, approach, after_s, spike_us):
    """One reading of the home input used to be enough. A 20 us spike in the slow approach ended the home there:
    "homed", with the platen 0.93 mm above the switch's edge and the build's zero with it, so the plate's start
    height would have been that much into the blade's path. The input must now read on for five ticks in a row."""
    ax = axis(bench)
    ax.home(wait=False)
    for _ in range(int(round(after_s / 0.1))):            # asking as the PC does: quiet for 2 s, the watchdog stops it
        bench.sleep(0.1)
        assert ax.busy()
    assert bench.true_um() > 100.0                         # on its way down, well above the edge
    bench.spike(spike_us)
    for _ in range(400):
        if not ax.busy():
            break
        bench.sleep(0.05)
    s = ax.status()
    assert (s["homed"], s["err"], s["home"]) == (1, 0, 1)
    assert bench.true_um() == pytest.approx(0.0, abs=1.0)  # the edge, not where the spike was


def test_a_home_switch_stuck_on_is_not_a_home(bench):
    """It used to be one: the platen was zeroed 1 mm above wherever it stood. Now the home gives up after five
    backoffs with "home not found", and the platen has risen 5 mm at most."""
    ax = axis(bench)
    bench.stuck(True)
    start = bench.true_um()
    ax.home()
    s = ax.status()
    assert (s["homed"], s["busy"], s["err"]) == (0, 0, 4)
    assert {"WR", "FH"} <= ax.flags()
    assert 0.0 < bench.true_um() - start <= 5000.0 + 1.0
    with pytest.raises(RuntimeError, match="not homed"):
        ax.move_abs(1.0)


def test_a_stuck_switch_in_the_middle_of_a_build_is_refused_before_anything_moves(bench):
    """With a part on the platen, even one backoff would lift it into the recoater's path. The driver reads the scale
    first: the switch on with the platen well above the build's zero is the switch's fault, and no home is sent."""
    ax = axis(bench)
    ax.home()
    ax.move_abs(3.0, wait=True)
    bench.k8(False)
    bench.sleep(0.01)
    bench.k8(True)
    bench.stuck(True)
    with pytest.raises(RuntimeError, match="home switch reads on"):
        ax.home(keep=True)
    bench.sleep(1.0)
    assert bench.true_um() == pytest.approx(3000.0, abs=1.0) and not ax.busy()
    bench.stuck(False)                          # the wire put back: the home goes through
    ax.home(keep=True)
    assert ax.home_reference()["kept"] is True
    ax.move_abs(3.0, wait=True)
    assert bench.true_um() == pytest.approx(3000.0, abs=1.5)


def test_a_home_cut_short_by_k8_answers_idle_with_no_reference(bench):
    """What Supervisor.home_stages now checks for: the firmware drops the home and says "not busy"."""
    ax = axis(bench)
    ax.home(wait=False)
    bench.sleep(0.3)
    assert ax.busy()
    bench.k8(False)
    bench.sleep(0.01)
    s = ax.status()
    assert (s["busy"], s["homed"], s["err"], s["stg"]) == (0, 0, 7, 0)
    assert {"WR", "FP"} <= ax.flags()
    bench.k8(True)
    bench.sleep(1.0)
    assert not ax.busy() and "WR" in ax.flags()           # nothing held for later: it doesn't start by itself


def test_a_move_cut_by_k8_does_not_run_on_when_stages_on_is_pressed(bench):
    ax = axis(bench)
    ax.home()
    ax.move_abs(10.0, speed=2.0)
    bench.sleep(1.0)
    bench.k8(False)
    bench.sleep(0.01)
    at = bench.true_um()
    assert 500.0 < at < 9000.0
    bench.k8(True)
    bench.sleep(2.0)
    assert bench.true_um() == at and not ax.busy()


def test_the_pc_going_quiet_in_a_move_stops_it(bench):
    ax = axis(bench)
    ax.home()
    ax.move_abs(15.0, speed=2.0)
    bench.sleep(Config().screw.watchdog_s + 0.5)           # no request in all that time
    s = ax.status()
    assert s["busy"] == 0 and s["err"] == 3 and "FW" in ax.flags()
    assert bench.true_um() < 15000.0 - 1000.0


# -------------------------------------------------------------------------------------- the model beside the firmware
class _Draw:
    """FakeController's random draws, set by the test: the home switch's place, and no scale noise."""

    def __init__(self):
        self.switch_um = 0.0

    def uniform(self, a, b):
        return self.switch_um if b > 1.0 else 0.0


def test_the_python_model_answers_as_the_firmware_does(bench):
    """The same E-stop story on the firmware and on FakeController (the simulation's piston): the status fields the
    driver and the supervisor act on agree at each step, and so does where the platen ends up."""
    cfg = Config().screw
    clock = [0.0]
    draw = _Draw()
    fc = FakeController(cfg, lambda: clock[0], rng=draw, pos_mm=5.0)

    def tick(s):
        clock[0] += s
    model = StepDirAxis(FakeLink(fc), cfg, sleep=tick)
    real = axis(bench)
    keys = ("homed", "busy", "kept", "stg", "err", "scale_ok")

    def same(what, tol_counts=4, pos=True):
        a, b = real.status(), model.status()
        assert {k: a[k] for k in keys} == {k: b[k] for k in keys}, what
        assert abs(a["shift"] - b["shift"]) <= tol_counts, what
        assert not pos or abs(a["pos"] - b["pos"]) <= 2, what
        assert real.flags() == model.flags(), what

    def home(ax, keep, sleep):
        ax.home(wait=False, keep=keep)
        for _ in range(4000):
            if not ax.busy():
                return
            sleep(0.05)
        raise AssertionError("the home didn't end")

    same("at power-up", pos=False)          # the pulse count means nothing before a home
    home(real, False, bench.sleep), home(model, False, tick)
    same("after the first home")
    real.move_abs(3.0), model.move_abs(3.0)
    bench.sleep(1.0), tick(1.0)
    same("after a move")

    bench.k8(False), fc.power_lost(clock[0])
    bench.sleep(0.01), tick(0.01)
    same("K8 out")
    bench.k8(True), fc.power_back()
    bench.trip(70.0)
    draw.switch_um = 70.0
    home(real, True, bench.sleep), home(model, True, tick)
    same("after the home with keep")
    assert real.home_reference()["kept"] is True and model.home_reference()["kept"] is True
    real.move_abs(3.0), model.move_abs(3.0)
    bench.sleep(1.0), tick(1.0)
    same("after the move back")
    assert bench.true_um() == pytest.approx(3000.0, abs=1.5)
    assert fc.true_um - fc.scale0_um == pytest.approx(3000.0, abs=1.5)

    bench.stuck(True)                                           # the home switch fails on: no home, on either
    fc.switch_stuck = True
    for ax in (real, model):
        with pytest.raises(RuntimeError, match="home switch reads on"):
            ax.home(wait=False, keep=True)
    home(real, False, bench.sleep), home(model, False, tick)
    same("after a home on a stuck switch", pos=False)
    assert "FH" in real.flags() and real.status()["homed"] == 0
