"""The firmware's two PIO programs (../pico/xy2_100.pio), simulated cycle by cycle in rp2040-pio-emulator (pioemu,
tested with 0.88.0), and the pins decoded the way the head and the DAC read them. This is a simulation, not a
measurement: pioemu models one state machine at a time, with no input synchronizer, no DMA and no FIFO depth limit on
the TX side, and the board isn't built. tests/test_xy2_pio.py holds the decoded frames to ftctl.hw.xy2's.

Two gaps in pioemu are bridged here, and both are stated where they're used:
- it has no IN base, so `in pins, 1` reads pin 0: the runs feed the head's STATUS (GP7 on the board) on pin 0;
- it has no optional side-set, so the DAC program runs with a 2-bit side-set on two spare pins (enable, value), and
  SCLK is rebuilt with the opt rule: it changes only on an instruction that sets it.

assemble() is a small assembler for the instructions these programs use; the tests check it against pioasm's output
when pioasm is on PATH (or in $PIOASM).

    python -I pio_sim.py      # print what the simulation sees for a few frames
"""
from __future__ import annotations

import bisect
import pathlib
import re
import struct
from collections import deque
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Sequence, Tuple

PIO_FILE = pathlib.Path(__file__).resolve().parents[1] / "pico" / "xy2_100.pio"

# The board's pins (scan-controller/design/spec.md §2)
CLK, SYNC, X, Y, Z, STATUS, GATE = 2, 3, 4, 5, 6, 7, 8
SCLK, DIN, NSYNC, AUX1 = 10, 11, 13, 15
CYCLES_PER_CELL = 15          # at 30 MHz: 2 MHz cells
CELLS = 20
FRAME_CYCLES = CYCLES_PER_CELL * CELLS
SM_HZ = 30e6
STATUS_PROXY = 0              # pioemu's IN reads from pin 0 (see the module docstring)
SIDE_VAL, SIDE_EN = 20, 21    # the DAC program's side-set in pioemu: value and enable on two spare pins


# ---------------------------------------------------------------------------------------------------- assembler
@dataclass
class Program:
    name: str
    side_count: int = 0       # side-set value bits, not counting the enable bit
    side_opt: bool = False
    opcodes: List[int] = field(default_factory=list)
    wrap_target: int = 0
    wrap: Optional[int] = None


_JMP = {"": 0, "!x": 1, "x--": 2, "!y": 3, "y--": 4, "x!=y": 5, "pin": 6, "!osre": 7}
_IN = {"pins": 0, "x": 1, "y": 2, "null": 3, "isr": 6, "osr": 7}
_OUT = {"pins": 0, "x": 1, "y": 2, "null": 3, "pindirs": 4, "pc": 5, "isr": 6, "exec": 7}
_SET = {"pins": 0, "x": 1, "y": 2, "pindirs": 4}
_WAIT = {"gpio": 0, "pin": 1, "irq": 2}


def _encode(prog: Program, mn: str, args: List[str], side: Optional[int], delay: int, labels: Dict[str, int]) -> int:
    if mn == "jmp":
        cond, target = (args[0], args[1]) if len(args) == 2 else ("", args[0])
        op = 0x0000 | _JMP[cond] << 5 | (labels[target] if target in labels else int(target, 0))
    elif mn == "wait":
        op = 0x2000 | int(args[0], 0) << 7 | _WAIT[args[1]] << 5 | int(args[2], 0)
    elif mn == "in":
        op = 0x4000 | _IN[args[0]] << 5 | (int(args[1], 0) & 31)
    elif mn == "out":
        op = 0x6000 | _OUT[args[0]] << 5 | (int(args[1], 0) & 31)
    elif mn in ("push", "pull"):
        block = 0 if "noblock" in args else 1
        cond = 1 if ("iffull" in args or "ifempty" in args) else 0
        op = 0x8000 | (0x80 if mn == "pull" else 0) | cond << 6 | block << 5
    elif mn == "nop":
        op = 0xA042                                   # mov y, y
    elif mn == "set":
        op = 0xE000 | _SET[args[0]] << 5 | int(args[1], 0)
    else:
        raise ValueError(f"{prog.name}: no encoding for {mn!r}")
    bits = prog.side_count + (1 if prog.side_opt else 0)
    if delay >= 1 << (5 - bits):
        raise ValueError(f"{prog.name}: delay {delay} doesn't fit")
    ds = delay
    if side is not None:
        if not prog.side_count:
            raise ValueError(f"{prog.name}: side-set without .side_set")
        ds |= side << (5 - bits)
        if prog.side_opt:
            ds |= 1 << 4
    elif prog.side_count and not prog.side_opt:
        raise ValueError(f"{prog.name}: side-set is mandatory")
    return op | ds << 8


def assemble(path: pathlib.Path = PIO_FILE) -> Dict[str, Program]:
    """Every program in a .pio file, for the instructions these programs use."""
    progs: Dict[str, Program] = {}
    lines: List[Tuple[Program, str]] = []
    prog: Optional[Program] = None
    in_sdk = False
    for raw in path.read_text().splitlines():
        line = raw.split(";")[0].split("//")[0].strip()
        if line.startswith("%"):
            in_sdk = not line.startswith("%}")
            continue
        if in_sdk or not line:
            continue
        if line.startswith(".program"):
            prog = progs.setdefault(line.split()[1], Program(line.split()[1]))
        elif prog is not None:
            lines.append((prog, line))
    for p in progs.values():                          # pass 1: labels and directives
        labels: Dict[str, int] = {}
        body = [ln for q, ln in lines if q is p]
        n = 0
        for ln in body:
            if ln.endswith(":"):
                labels[ln[:-1]] = n
            elif ln.startswith(".side_set"):
                parts = ln.split()
                p.side_count, p.side_opt = int(parts[1]), "opt" in parts[2:]
            elif ln == ".wrap_target":
                p.wrap_target = n
            elif ln == ".wrap":
                p.wrap = n - 1
            elif not ln.startswith("."):
                n += 1
        for ln in body:                               # pass 2: encode
            if ln.endswith(":") or ln.startswith("."):
                continue
            m = re.search(r"\[(\d+)\]\s*$", ln)
            delay = int(m.group(1)) if m else 0
            ln = ln[:m.start()].strip() if m else ln
            m = re.search(r"\bside\s+(\S+)\s*$", ln)
            side = int(m.group(1), 0) if m else None
            ln = ln[:m.start()].strip() if m else ln
            mn, _, rest = ln.partition(" ")
            args = [a for a in re.split(r"[,\s]+", rest.strip()) if a]
            p.opcodes.append(_encode(p, mn, args, side, delay, labels))
        if p.wrap is None:
            p.wrap = len(p.opcodes) - 1
    return progs


# ---------------------------------------------------------------------------------------------------- runs
@dataclass
class Trace:
    """Pin levels by cycle (pin_values from each instruction's cycle until the next) and the SM's end state."""
    times: List[int]
    pins: List[int]
    end: object

    def level(self, t: int) -> int:
        return self.pins[bisect.bisect_right(self.times, t) - 1] if t >= self.times[0] else self.pins[0]

    def series(self, pin: int, t_end: int) -> List[int]:
        out, j = [], 0
        for t in range(t_end):
            while j + 1 < len(self.times) and self.times[j + 1] <= t:
                j += 1
            out.append(self.pins[j] >> pin & 1)
        return out


def _run(prog: Program, cycles: int, state, input_source=None, **cfg) -> Trace:
    from pioemu import emulate

    times, pins = [0], [state.pin_values]
    end = state
    for before, after in emulate(prog.opcodes, stop_when=lambda op, st: st.clock >= cycles, initial_state=state,
                                 input_source=input_source, wrap_target=prog.wrap_target, wrap_top=prog.wrap, **cfg):
        if before.clock == times[-1]:
            pins[-1] = after.pin_values
        else:
            times.append(before.clock)
            pins.append(after.pin_values)
        end = after
    return Trace(times, pins, end)


def frame_words(frames: Sequence[Tuple[int, int, int]], parity_data_only: bool = False) -> List[int]:
    """(xw, yw, gate cells) frames -> the 32-bit words core 1 queues: 5 a frame, cell 0 in the low byte."""
    from ftctl.hw.xy2 import pack_cells

    words: List[int] = []
    for xw, yw, gate in frames:
        words += struct.unpack("<5I", bytes(pack_cells(xw, yw, gate, parity_data_only)))
    return words


def run_xy2(words: Sequence[int], cycles: int, status_bits=None, progs=None) -> Trace:
    """The XY2-100 program with these words in its TX FIFO, X = 19 at start (main.c's exec), for `cycles` cycles.
    status_bits(t) -> the head's STATUS level at cycle t (fed on pin 0: pioemu's IN has no base)."""
    from pioemu import State

    prog = (progs or assemble())["xy2_100"]
    out_mask = (1 << CLK) | (0x2F << SYNC)
    state = State(pin_directions=out_mask, pin_values=1 << CLK, transmit_fifo=deque(words), x_register=19)

    def src(st) -> int:
        return (status_bits(st.clock) & 1) << STATUS_PROXY if status_bits else 0

    src.__annotations__["st"] = State
    return _run(prog, cycles, state, src, auto_pull=True, pull_threshold=32, shift_osr_right=True,
                shift_isr_right=False, out_base=SYNC, out_count=6, set_base=GATE, set_count=1, side_set_base=CLK,
                side_set_count=1)


def run_dac(dac_words: Sequence[int], sync: Trace, cycles: int, progs=None) -> Trace:
    """The DAC program with these words, waiting on GP3 as the XY2 run drove it (same clock: main.c enables both SMs
    in sync). The side-set runs as a 2-bit one on two spare pins; see dac_sclk()."""
    from pioemu import State

    prog = (progs or assemble())["dac8551"]
    out_mask = (1 << DIN) | (1 << NSYNC) | (1 << AUX1) | (1 << SIDE_VAL) | (1 << SIDE_EN)
    state = State(pin_directions=out_mask, pin_values=1 << NSYNC, transmit_fifo=deque(dac_words), y_register=0)

    def src(st) -> int:
        return (sync.level(st.clock) >> SYNC & 1) << SYNC

    src.__annotations__["st"] = State
    return _run(prog, cycles, state, src, auto_pull=False, shift_osr_right=False, out_base=DIN, out_count=1,
                set_base=NSYNC, set_count=3, side_set_base=SIDE_VAL, side_set_count=2)


def dac_sclk(tr: Trace, t_end: int) -> List[int]:
    """SCLK with the optional side-set rule: an instruction that doesn't side-set leaves it where it was."""
    val, en = tr.series(SIDE_VAL, t_end), tr.series(SIDE_EN, t_end)
    out, lvl = [], 0
    for v, e in zip(val, en):
        if e:
            lvl = v
        out.append(lvl)
    return out


# ---------------------------------------------------------------------------------------------------- decoding
@dataclass
class Xy2Capture:
    frames: List[Tuple[int, int, int]]   # (xw, yw, gate cells) as the head decodes them
    frame_starts: List[int]              # cycle at which each frame's SYNC rises (its first cell's data)
    rise: List[int]
    fall: List[int]
    bad_data_changes: int                # data changes without CLK high and 7 cycles to the falling edge (must be 0)
    status_words: List[int]


def decode_xy2(tr: Trace, t_end: int, parity_data_only: bool = False) -> Xy2Capture:
    from ftctl.hw.xy2 import xy2_unframe

    clk = tr.series(CLK, t_end)
    data = [tuple(tr.series(p, t_end)) for p in (SYNC, X, Y, Z, GATE)]
    rise = [t for t in range(1, t_end) if clk[t] and not clk[t - 1]]
    fall = [t for t in range(1, t_end) if clk[t - 1] and not clk[t]]
    fall_set = set(fall)
    # a data change must come with CLK high and 7 cycles (233 ns) before the falling edge the head samples on
    off = sum(1 for t in range(1, t_end)
              if any(d[t] != d[t - 1] for d in data) and not (clk[t] and t + 7 in fall_set))
    sync_up = [t for t in range(1, t_end) if data[0][t] and not data[0][t - 1]]
    cells = [tuple(d[t - 1] for d in data) for t in fall]        # what the head reads on each falling edge
    frames, starts, k = [], [], 0
    while k + CELLS <= len(cells):
        if cells[k][0] == 1 and (k == 0 or cells[k - 1][0] == 0):
            fr = cells[k:k + CELLS]
            if [c[0] for c in fr] != [1] * 19 + [0]:
                raise ValueError(f"SYNC pattern broken at cell {k}")
            if any(c[3] for c in fr):
                raise ValueError("Z isn't idle")
            xw = xy2_unframe([c[1] for c in fr], parity_data_only)
            yw = xy2_unframe([c[2] for c in fr], parity_data_only)
            gate = sum(c[4] << i for i, c in enumerate(fr))
            frames.append((xw, yw, gate))
            starts.append(max(t for t in sync_up if t < fall[k]))
            k += CELLS
        else:
            k += 1
    return Xy2Capture(frames, starts, rise, fall, off, list(tr.end.receive_fifo))


@dataclass
class DacCapture:
    codes: List[int]                     # the DAC's 16-bit code from each /SYNC window
    top_bits: List[int]                  # the 8 bits above the code (must be 0: normal power-down mode)
    nbits: List[int]                     # SCLK falling edges in each window (must be 24)
    update_at: List[int]                 # cycle of each window's 24th falling edge (the DAC updates its output)
    markers: List[int]                   # AUX1 just after each window
    aux_changes_off_sync_rise: int       # AUX1 changes anywhere but on /SYNC's rising edge (must be 0)


def decode_dac(tr: Trace, t_end: int) -> DacCapture:
    sclk, din = dac_sclk(tr, t_end), tr.series(DIN, t_end)
    ns, aux = tr.series(NSYNC, t_end), tr.series(AUX1, t_end)
    lows = [t for t in range(1, t_end) if ns[t - 1] and not ns[t]]
    highs = [t for t in range(1, t_end) if not ns[t - 1] and ns[t]]
    codes, tops, nbits, upd, marks = [], [], [], [], []
    for a in lows:
        b = next((h for h in highs if h > a), None)
        if b is None:
            break
        edges = [t for t in range(a + 1, b + 1) if sclk[t - 1] and not sclk[t]]
        v = 0
        for t in edges:
            v = v << 1 | din[t - 1]
        nbits.append(len(edges))
        codes.append(v & 0xFFFF)
        tops.append(v >> 16)
        upd.append(edges[-1] if edges else -1)
        marks.append(aux[b])
    off = sum(1 for t in range(1, t_end) if aux[t] != aux[t - 1] and t not in set(highs))
    return DacCapture(codes, tops, nbits, upd, marks, off)


if __name__ == "__main__":
    import sys

    sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))
    progs = assemble()
    for p in progs.values():
        print(p.name, " ".join(f"{op:04x}" for op in p.opcodes), "wrap", p.wrap_target, p.wrap)
    frames = [(0x8000, 0x8000, 0), (0x1234, 0xFEDC, 0xFFFFF), (0x0001, 0x7FFF, 0b1010 << 8)]
    n = len(frames)
    tr = run_xy2(frame_words(frames), FRAME_CYCLES * (n + 1))
    cap = decode_xy2(tr, FRAME_CYCLES * (n + 1))
    print("frames back", [(hex(a), hex(b), hex(g)) for a, b, g in cap.frames], "starts", cap.frame_starts)
    dac = run_dac([(c << 8) | (m << 7) for c, m in ((0, 0), (40000, 1), (65535, 0))], tr, FRAME_CYCLES * (n + 1),
                  progs)
    d = decode_dac(dac, FRAME_CYCLES * (n + 1))
    print("dac", d.codes, "bits", d.nbits, "update after frame start (us)",
          [round((u - s) / SM_HZ * 1e6, 3) for u, s in zip(d.update_at, cap.frame_starts)], "markers", d.markers)
