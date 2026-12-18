"""The firmware's PIO programs (xy2-100/firmware/pico/xy2_100.pio), simulated cycle by cycle in rp2040-pio-emulator
and decoded the way the head and the DAC read the pins. Simulated, not measured: the board isn't built. Needs
`pip install rp2040-pio-emulator` (tested with 0.88.0); the pioasm check needs pioasm on PATH or in $PIOASM."""
import os
import pathlib
import random
import re
import shutil
import subprocess
import sys

import pytest

pytest.importorskip("pioemu")
ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "xy2-100" / "firmware" / "test"))
import pio_sim  # noqa: E402
from pio_sim import CELLS, CYCLES_PER_CELL, FRAME_CYCLES, SM_HZ  # noqa: E402

PROGS = pio_sim.assemble()


def _pioasm():
    exe = os.environ.get("PIOASM") or shutil.which("pioasm")
    return exe if exe and os.access(exe, os.X_OK) else None


@pytest.mark.skipif(_pioasm() is None, reason="pioasm not found (set PIOASM)")
def test_assembler_matches_pioasm(tmp_path):
    out = tmp_path / "xy2_100.pio.h"
    subprocess.run([_pioasm(), "-o", "c-sdk", str(pio_sim.PIO_FILE), str(out)], check=True)
    text = out.read_text()
    for name, prog in PROGS.items():
        body = re.search(rf"{name}_program_instructions\[\] = \{{(.*?)\}};", text, re.S).group(1)
        ops = [int(h, 16) for h in re.findall(r"0x([0-9a-f]{4}),", body)]
        assert ops == prog.opcodes, name
        assert int(re.search(rf"#define {name}_wrap_target (\d+)", text).group(1)) == prog.wrap_target
        assert int(re.search(rf"#define {name}_wrap (\d+)", text).group(1)) == prog.wrap


def _frames(n, seed):
    rnd = random.Random(seed)
    edge = [0x0000, 0xFFFF, 0x8000, 0x7FFF, 0x5555, 0xAAAA, 0x0001]
    out = []
    for k in range(n):
        xw = edge[k] if k < len(edge) else rnd.getrandbits(16)
        yw = rnd.getrandbits(16)
        gate = [0, 0xFFFFF, 0x80001, 0x00400, rnd.getrandbits(20)][k % 5]
        out.append((xw, yw, gate))
    return out


@pytest.mark.parametrize("parity_data_only", [False, True])
def test_frames_on_the_wire(parity_data_only):
    frames = _frames(24, 7)
    t_end = FRAME_CYCLES * (len(frames) + 1)
    tr = pio_sim.run_xy2(pio_sim.frame_words(frames, parity_data_only), t_end, progs=PROGS)
    cap = pio_sim.decode_xy2(tr, t_end, parity_data_only)
    assert cap.frames == frames                                   # what the head reads is what was packed
    assert cap.bad_data_changes == 0                               # data moves only with CLK high, 233 ns before
    starts = cap.frame_starts
    assert all(b - a == FRAME_CYCLES for a, b in zip(starts, starts[1:]))        # 10 us frames, no jitter
    rises = [r for r in cap.rise if r < starts[-1] + FRAME_CYCLES - CYCLES_PER_CELL]
    assert all(b - a == CYCLES_PER_CELL for a, b in zip(rises, rises[1:]))        # 2 MHz
    falls = set(cap.fall)
    assert all(r + 7 in falls for r in rises)                     # CLK high 233 ns, low 267 ns


def test_status_frames_and_a_full_rx_fifo_doesnt_stall():
    frames = _frames(7, 3)
    pattern = [(0xA5A5A ^ (k * 0x11111)) & 0xFFFFF for k in range(len(frames))]

    def status(t):                       # the head's STATUS bit for the cell under way at cycle t
        c = max(t - 1, 0) // CYCLES_PER_CELL
        k, i = divmod(c, CELLS)
        return pattern[k] >> (19 - i) & 1 if k < len(pattern) else 0

    t_end = FRAME_CYCLES * len(frames) + 2
    tr = pio_sim.run_xy2(pio_sim.frame_words(frames), t_end, status_bits=status, progs=PROGS)
    cap = pio_sim.decode_xy2(tr, t_end)
    assert cap.frames == frames
    # nobody read the RX FIFO: it holds the first 4 status frames, the rest were dropped, and the clock kept time
    assert cap.status_words == pattern[:4]
    assert all(b - a == FRAME_CYCLES for a, b in zip(cap.frame_starts, cap.frame_starts[1:]))


def test_a_dry_fifo_drops_gate_and_stalls_with_sync_low():
    frames = [(0x1234, 0x4321, 0xFFFFF), (0x2222, 0x3333, 0xFFFFF)]     # the gate on to the last cell
    t_end = FRAME_CYCLES * 5
    tr = pio_sim.run_xy2(pio_sim.frame_words(frames), t_end, progs=PROGS)
    cap = pio_sim.decode_xy2(tr, t_end)
    assert cap.frames == frames
    last = cap.frame_starts[-1] + FRAME_CYCLES
    clk, sync, gate = (tr.series(p, t_end) for p in (pio_sim.CLK, pio_sim.SYNC, pio_sim.GATE))
    assert max(cap.fall) < last                                    # no clock after the last frame
    up = next(t for t in range(last, t_end) if clk[t])             # the stalled `out` raises CLK and holds it
    assert up - last < CYCLES_PER_CELL
    assert all(clk[t] for t in range(up, t_end)) and not any(sync[t] for t in range(last, t_end))  # U10 times out
    drop = next(t for t in range(last - CYCLES_PER_CELL, t_end) if not gate[t])
    assert drop - last < CYCLES_PER_CELL                           # GATE_REQ low within a cell of the gap
    assert not any(gate[t] for t in range(drop, t_end))


def test_dac_and_marker_in_step_with_the_frames():
    rnd = random.Random(11)
    frames = _frames(12, 5)
    codes = [0, 65535, 32768, 1, 0xAAAA] + [rnd.getrandbits(16) for _ in range(len(frames) - 5)]
    marks = [0, 1, 1, 0, 1, 0, 0, 1, 1, 1, 0, 1]
    t_end = FRAME_CYCLES * (len(frames) + 1)
    xy = pio_sim.run_xy2(pio_sim.frame_words(frames), t_end, progs=PROGS)
    starts = pio_sim.decode_xy2(xy, t_end).frame_starts
    dac = pio_sim.run_dac([c << 8 | m << 7 for c, m in zip(codes, marks)], xy, t_end, progs=PROGS)
    d = pio_sim.decode_dac(dac, t_end)
    assert d.codes == codes and d.markers == marks
    assert set(d.nbits) == {24} and set(d.top_bits) == {0}         # 24 bits, normal power-down mode
    lag = [u - s for u, s in zip(d.update_at, starts)]
    assert len(set(lag)) == 1                                      # the same point in every frame
    assert 3.0 < lag[0] / SM_HZ * 1e6 < 3.6                        # 3.33 us after the frame's first cell
    assert d.aux_changes_off_sync_rise == 0                        # AUX1 moves only as /SYNC rises
