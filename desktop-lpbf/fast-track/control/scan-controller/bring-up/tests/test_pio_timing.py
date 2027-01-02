"""The timing of the three PIO programs in ../pico/main.py, simulated cycle by cycle.

The opcodes come from MicroPython's own assembler (../sim/mp_rp2_asm.py, v1.24.1), so they are the ones the Pico
loads. They run in rp2040-pio-emulator (`pioemu`, tested with 0.88.0), one state machine at a time. The cycle counts
are then turned into time with MicroPython's own clock-divider formula (rp2_pio.c: div = f_sys * 256 / freq, an
8.8 fixed-point number) at the Pico 2's 150 MHz.

These are simulations, not measurements: pioemu models the state machine, not the pads, the isolators or the board.

    python -m pytest -q tests/test_pio_timing.py      # from bring-up/ (needs: pip install rp2040-pio-emulator pytest)
    python tests/test_pio_timing.py                   # prints the numbers
"""
from __future__ import annotations

import pathlib
import sys
from collections import deque

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "sim"))
import fakepico  # noqa: E402

from pioemu import State, emulate  # noqa: E402

MOD, _ = fakepico.load_main()
F_SYS = 150_000_000          # the Pico 2's default system clock in MicroPython
CLK, SYNC, XP, YP, GATE, HB = 2, 3, 4, 5, 8, 9


def divider(freq: int, f_sys: int = F_SYS) -> float:
    """MicroPython's clock divider for StateMachine(freq=...): 16.8 fixed point."""
    div = f_sys * 256 // freq
    return (div // 256) + (div & 0xFF) / 256


def cycle_us(freq: int, f_sys: int = F_SYS) -> float:
    return divider(freq, f_sys) / f_sys * 1e6


def wraps(prog):
    e = prog[3]
    return (e >> 7) & 31, (e >> 12) & 31


def run(prog, cycles: int, state: State, **cfg):
    """Pin levels by cycle: (times, values) where values[i] holds from times[i] on; and the end state."""
    wt, wtop = wraps(prog)
    times, vals = [0], [state.pin_values]
    end = state
    for before, after in emulate(list(prog[0]), stop_when=lambda op, st: st.clock >= cycles, initial_state=state,
                                 wrap_target=wt, wrap_top=wtop, **cfg):
        if before.clock == times[-1]:
            vals[-1] = after.pin_values
        else:
            times.append(before.clock)
            vals.append(after.pin_values)
        end = after
    assert end.clock >= cycles, "pioemu stopped early (an instruction it doesn't model?)"
    return times, vals, end


def series(times, vals, pin: int, t_end: int):
    out, j = [], 0
    for t in range(t_end):
        while j + 1 < len(times) and times[j + 1] <= t:
            j += 1
        out.append(vals[j] >> pin & 1)
    return out


def edges(s, rising=True):
    return [t for t in range(1, len(s)) if s[t] != s[t - 1] and s[t] == (1 if rising else 0)]


def runs(s, level):
    """Lengths of each run of `level`, ignoring a run cut by either end."""
    out, n, started = [], 0, False
    for v in s:
        if v == level:
            n += 1
        else:
            if n and started:
                out.append(n)
            n = 0
            started = True
    return out


# ---------------------------------------------------------------------------------------------------------- frames
def frames_trace(n_frames: int = 6):
    st = State(pin_directions=0b111100, pin_values=1 << CLK,
               transmit_fifo=deque([MOD.WORD_A, MOD.WORD_B]))
    t_end = 5 + 300 * n_frames + 20
    times, vals, end = run(MOD.xy2_frames, t_end, st, side_set_base=CLK, side_set_count=2, out_base=XP, out_count=2,
                           shift_osr_right=True, auto_pull=False, pull_threshold=32)
    return {p: series(times, vals, p, t_end) for p in (CLK, SYNC, XP, YP)}, t_end


def test_frames_period_and_sync():
    s, _ = frames_trace()
    up = edges(s[SYNC])
    assert len(up) >= 5
    periods = {b - a for a, b in zip(up, up[1:])}
    assert periods == {300}                                   # 300 cycles a frame
    assert abs(300 * cycle_us(MOD.FRAME_SM_HZ) - 10.0) < 1e-9  # = 10.000 us at 150 MHz: 100.000 kHz
    hi, lo = runs(s[SYNC], 1), runs(s[SYNC], 0)
    assert set(hi) == {285} and set(lo) == {15}               # SYNC high for 19 cells, low for 1


def test_frames_clock_cells():
    s, _ = frames_trace()
    up = edges(s[CLK])
    assert {b - a for a, b in zip(up, up[1:])} == {15}        # 0.5 us cells: CLK at 2.000 MHz
    assert set(runs(s[CLK], 1)) == {7} and set(runs(s[CLK], 0)) == {8}


def test_frames_decode_to_center():
    """Read X and Y the way the head does (on CLK's falling edge), frame by frame from SYNC's rising edge."""
    s, t_end = frames_trace()
    falls = edges(s[CLK], rising=False)
    up = edges(s[SYNC])
    want = MOD.xy2_bits(MOD.CENTER)
    decoded = 0
    for a, b in zip(up, up[1:]):
        f = [t for t in falls if a <= t < b]
        assert len(f) == 20
        xs = [s[XP][t - 1] for t in f]
        ys = [s[YP][t - 1] for t in f]
        assert xs == want and ys == want
        decoded += 1
        # setup and hold around each sampling edge: data steady from >= 6 cycles before to >= 8 after
        for t in f:
            for p in (XP, YP):
                assert len({s[p][u] for u in range(t - 6, min(t + 8, t_end))}) == 1
    assert decoded >= 4


# ------------------------------------------------------------------------------------------------------------ WD_HB
def test_heartbeat_lease_and_stop():
    leases = 3
    st = State(pin_directions=1 << HB, transmit_fifo=deque([MOD.HB_LEASE] * leases))
    per_lease = (MOD.HB_LEASE + 1) * 60
    t_end = per_lease * leases + 400
    times, vals, end = run(MOD.wd_hb, t_end, st, set_base=HB, set_count=1)
    s = series(times, vals, HB, t_end)
    up = edges(s)
    assert len(up) == (MOD.HB_LEASE + 1) * leases            # 4 periods a lease, then nothing
    gaps = [b - a for a, b in zip(up, up[1:])]
    assert set(gaps) == {60, 62}                              # 2.000 ms; 2.067 ms across a lease boundary
    assert set(runs(s, 1)) == {30}                            # 1.000 ms high
    assert s[-300:] == [0] * 300                              # leases spent: stays low
    assert abs(60 * cycle_us(MOD.HB_SM_HZ) - 2000) < 1e-6


# --------------------------------------------------------------------------------------------------------- GATE_REQ
def gate_trace(n: int, high: int, low: int, tail: int = 200):
    st = State(pin_directions=1 << GATE, transmit_fifo=deque([n - 1, high - 3, low - 4]))
    t_end = 10 + n * (high + low) + tail
    times, vals, end = run(MOD.gate_req, t_end, st, set_base=GATE, set_count=1)
    return series(times, vals, GATE, t_end)


def test_gate_pulses_1khz():
    s = gate_trace(6, 500, 500)
    hi = runs(s, 1) + ([] if s[-1] else [])
    assert hi == [500] * 6                                    # 500 us high, six times
    assert set(runs(s, 0)[:-1] or [500]) <= {500}
    up = edges(s)
    assert {b - a for a, b in zip(up, up[1:])} == {1000}      # 1.000 kHz
    assert s[-150:] == [0] * 150                              # the job ends low


def test_gate_high_bounded():
    s = gate_trace(1, 60000, 10)                              # TEST's 60 ms
    assert runs(s, 1) == [60000] and s[-150:] == [0] * 150
    s = gate_trace(1, 500000, 10)                             # step 8's 500 ms
    assert runs(s, 1) == [500000] and s[-150:] == [0] * 150
    assert abs(cycle_us(MOD.GATE_SM_HZ) - 1.0) < 1e-12


def numbers():
    rows = []
    s, _ = frames_trace()
    up = edges(s[SYNC])
    rows.append(("SYNC period (frames)", "%d cycles at %.3f us = %.3f us (%.3f kHz)" % (
        up[1] - up[0], cycle_us(MOD.FRAME_SM_HZ), (up[1] - up[0]) * cycle_us(MOD.FRAME_SM_HZ),
        1e3 / ((up[1] - up[0]) * cycle_us(MOD.FRAME_SM_HZ)))))
    rows.append(("CLK", "high %d, low %d cycles: %.3f MHz" % (
        runs(s[CLK], 1)[0], runs(s[CLK], 0)[0], 1 / (15 * cycle_us(MOD.FRAME_SM_HZ)))))
    rows.append(("frame divider at 150 / 125 MHz", "%.4f / %.4f" % (divider(MOD.FRAME_SM_HZ),
                                                                 divider(MOD.FRAME_SM_HZ, 125_000_000))))
    rows.append(("WD_HB", "1 ms high / 1 ms low, %.3f ms between rising edges (2.067 across a lease)" %
                 (60 * cycle_us(MOD.HB_SM_HZ) / 1000)))
    rows.append(("WD_HB after the last lease put", "at most %d ms" % ((MOD.HB_FIFO + 1) * (MOD.HB_LEASE + 1) * 2)))
    rows.append(("GATE_REQ pulse", "500 us high / 500 us low = 1.000 kHz"))
    return rows


if __name__ == "__main__":
    for k, v in numbers():
        print("%-34s %s (simulated)" % (k, v))
