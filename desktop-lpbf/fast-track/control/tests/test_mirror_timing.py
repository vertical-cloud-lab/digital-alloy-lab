"""The mirror timing's units and signs, read off the scan controller's own code (PR 689, the final check of Dec 31:
"Check the units and signs of the mirror timing against the XY2-100 controller's own code").

Every other check of a line's ends goes through this program's own reading of its list (xy2.render, xy2._walk,
process/sky_ends.py). Here the firmware's C core runs the list the driver made from a scan program's sky-writing, and
only the frames the core sent are read: where it commanded the mirrors in each 10 us frame, and in which 0.5 us cells
it held the gate on. They are judged by first principles, with nothing taken from the driver's plan.

A beam that follows the commands a timelag late, at the mark speed, is at a line's first point when the command is
v x timelag past it, and at its last point when the command is v x timelag past that. So:
- the gate opens with the command v x timelag beyond the line's start, and closes v x timelag beyond its end (the
  sign: a later gate for a lagging beam; the unit: the timelag in seconds reaches the core as 0.5 us cells);
- the gate is open for the line's length over its speed (the speed's unit: field bits a frame, Q16);
- the command has been moving along the line, at the mark speed, for the run-in before it reaches the start, and
  goes on for the run-out past the end (their sign: before the start, after the end).

What this can't tell: whether the head's tracking error really is the program's timelag. That is the delay test
pattern's on the machine (README section 16.6).
"""
import pathlib
import sys

import numpy as np
import pytest

from ftctl.config import Config
from ftctl.hw import xy2
from ftctl.hw.xy2 import Xy2Scan
from ftctl.scanprog import Layer, load_npz

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "xy2-100" / "firmware" / "test"))
import xy2core  # noqa: E402

COUPONS = HERE.parents[1] / "process" / "out" / "build_first_coupons_15mm.npz"
FRAME_S = 10e-6                 # one XY2-100 frame (PROTOCOL.md section 1): not taken from the driver
CELL_S = 0.5e-6                 # one gate cell: 20 a frame


@pytest.fixture(scope="module")
def coupons():
    if not xy2core.available():
        pytest.skip("the firmware core needs cc and make")
    return load_npz(COUPONS)


def one_line(prog, x0, y0, x1, y1, P, v):
    """A layer of one vector, in machine mm."""
    lay = prog.layer(1)
    return Layer(lay.index, lay.z_mm, np.array([[x0, y0, x1, y1]], float), np.array([float(P)]),
                 np.array([float(v)]), np.array([lay.kind[0]]), np.array([lay.part[0]]))


def core_frames(prog, layer):
    """The frames the C core sent for this layer's list, the driver set up by the program's own sky-writing."""
    cfg = Config()
    dev = xy2core.CoreDevice(ticks_per_status=2000)
    card = Xy2Scan(cfg, prog.timing(), link=dev, heartbeat_hz=0, reply_timeout_s=0.02)
    card.open()
    assert card.use_program(prog) is None
    card.load_layer(layer, cfg.laser)
    card.start()
    for _ in range(200000):
        if not card.busy():
            break
    else:
        raise AssertionError("the list never ended")
    return dev.list_frames(), card


def gate_cells(frames):
    """The 0.5 us cells with the gate on, counted from the list's first frame: each frame's 20-bit mask, bit 0 its
    first cell (PROTOCOL.md section 3.3)."""
    g = frames["gate"].astype(np.uint32)
    bits = (g[:, None] >> np.arange(20, dtype=np.uint32)[None, :]) & 1
    return np.flatnonzero(bits.ravel())


@pytest.mark.parametrize("line", [
    (-4.0, 16.0, 6.0, 16.0),        # +X
    (6.0, 17.0, -4.0, 17.0),        # -X
    (16.0, -3.0, 16.0, 5.0),        # +Y
    (-17.0, 5.0, -17.0, -3.0),      # -Y
    (15.0, -14.0, 20.0, -9.0),      # a diagonal, across the jump that brings the mirrors from the park point
])
@pytest.mark.parametrize("v_mm_s", [800.0, 1250.0])
def test_the_cores_gate_and_mirrors_against_first_principles(coupons, line, v_mm_s):
    sky = coupons.meta["skywriting"]
    lag, run_in, run_out = (float(sky[k]) for k in ("timelag_s", "run_in_s", "run_out_s"))
    assert 100e-6 < lag < 2e-3 and run_in > 0 and run_out > 0          # seconds, as the program's file gives them
    frames, card = core_frames(coupons, one_line(coupons, *line, 200.0, v_mm_s))
    K = card.K                                                         # field bits a mm
    a, b = np.array(line[:2]), np.array(line[2:])
    L = float(np.hypot(*(b - a)))
    u = (b - a) / L
    # where the core commanded the mirrors, along the line from its first point (mm), frame by frame. The driver's
    # field may be mirrored or swapped: bits() is asked for the two ends only, and the frames are projected on them
    pa, pb = np.array(card.bits(a), float), np.array(card.bits(b), float)
    ub = (pb - pa) / np.hypot(*(pb - pa))
    s = ((frames["x"].astype(float) - pa[0]) * ub[0] + (frames["y"].astype(float) - pa[1]) * ub[1]) / K
    off = np.abs((frames["x"].astype(float) - pa[0]) * -ub[1] + (frames["y"].astype(float) - pa[1]) * ub[0]) / K
    on = gate_cells(frames)
    assert len(on) and np.all(np.diff(on) == 1)                        # one window, with no gap
    t_on, t_off = on[0] * CELL_S, (on[-1] + 1) * CELL_S

    t_latch = (np.arange(len(s)) + 1) * FRAME_S     # the head latches a frame once it has shifted in: at its end

    def s_at(t):                    # the command in effect at time t, linear between frames
        return float(np.interp(t, t_latch, s)), float(np.interp(t, t_latch, off))

    step = v_mm_s * FRAME_S                                            # the command's travel a frame: 8 or 12.5 um
    tol = 0.5 * step + 2.0 / K                                         # half a frame, and two bits
    # the gate opens with the command v x timelag beyond the start: later, not earlier, and seconds as cells
    s_on, off_on = s_at(t_on)
    assert s_on == pytest.approx(v_mm_s * lag, abs=tol), (s_on, v_mm_s * lag)
    assert off_on < 2.0 / K
    # ... and closes v x timelag beyond the end
    s_off, off_off = s_at(t_off)
    assert s_off - L == pytest.approx(v_mm_s * lag, abs=tol), (s_off - L, v_mm_s * lag)
    assert off_off < 2.0 / K
    # the gate is on for the line's length over its speed (bits a frame, Q16: a factor of 2 or 65536 would show)
    assert t_off - t_on == pytest.approx(L / v_mm_s, abs=2 * FRAME_S)
    # the command moves along the line, at the mark speed, from the run-in before the start to the run-out past the
    # end: at the run-in's start it is v x run_in before the first point, and between there and v x run_out past
    # the last one every frame's step is the mark speed's
    on_line = off < 2.0 / K
    # the furthest back along the line is the run-in's start (the command waits there through the jump's delay: its
    # last frame there), and the furthest on, after it, is the run-out's end (its first frame there)
    smin = s[on_line].min()
    i_in = int(np.flatnonzero(on_line & (s <= smin + 0.5 / K))[-1])
    later = np.arange(len(s)) > i_in
    smax = s[on_line & later].max()
    i_out = int(np.flatnonzero(on_line & later & (s >= smax - 0.5 / K))[0])
    assert i_in < i_out and np.all(on_line[i_in:i_out + 1])
    assert s[i_in] == pytest.approx(-v_mm_s * run_in, abs=2.0 / K), (s[i_in], -v_mm_s * run_in)
    assert s[i_out] == pytest.approx(L + v_mm_s * run_out, abs=2.0 / K), (s[i_out], L + v_mm_s * run_out)
    d = np.diff(s[i_in:i_out + 1])
    assert np.all(d > 0) and np.max(np.abs(d - step)) < 0.02 * step + 2.0 / K      # steady, forward, at the mark speed
    assert (i_out - i_in) * FRAME_S == pytest.approx(run_in + L / v_mm_s + run_out, abs=3 * FRAME_S)
    i0 = int(np.argmin(np.abs(s[i_in:i_out + 1])) + i_in)              # the frame that commands the first point
    # and the gate is off through the whole run-in and the run-out
    assert on[0] > (i0 + 1) * 20 and on[-1] <= (i_out + 1) * 20 + 20
    # the power is the vector's while the gate is on (the DAC code changes on a frame)
    lit = np.unique(on // 20)
    assert set(frames["power"][lit].tolist()) == {card.da(200.0)}


def test_the_timelag_goes_out_as_cells_of_half_a_microsecond(coupons):
    """The one conversion the test above would hide if both it and the driver were wrong the same way: read the
    LASER_DELAYS record itself. 500 us is 1,000 cells of 0.5 us, in both fields, and positive."""
    sky = coupons.meta["skywriting"]
    cfg = Config()
    dev = xy2core.CoreDevice(ticks_per_status=2000)
    card = Xy2Scan(cfg, coupons.timing(), link=dev, heartbeat_hz=0, reply_timeout_s=0.02)
    card.open()
    assert card.use_program(coupons) is None
    blob, _ = card.build_records(coupons.layer(1))
    delays = [(a, b) for op, _fl, a, b in xy2.iter_records(blob) if op == xy2.LASER_DELAYS]
    want = int(round(float(sky["timelag_s"]) / CELL_S))
    assert delays and set(delays) == {(want, want)} and want == 1000
