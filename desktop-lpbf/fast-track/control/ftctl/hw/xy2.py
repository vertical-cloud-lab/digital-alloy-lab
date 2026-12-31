"""Our own XY2-100 controller (a Raspberry Pi Pico 2 on issue 551's board, issue 549) as a ScanCard: the RTC4's
interface, from Linux.

The controller speaks XY2-100 to the hurrySCAN 25 on the same DB-25 pins as the RTC4 (xy2-100/README.md §1). It talks
to the Pi over USB CDC (or TCP port 5100 through a W5500) with the packets in xy2-100/PROTOCOL.md (protocol v2). The
model is the RTC4's: the host loads a whole layer as a list of 12-byte records; the controller checks its CRC-32 and
its contents against a limits block in flash, then runs it from its own memory on a 10 us frame clock. Nothing is
streamed while the laser is on.

What this file has:
- the packet layer (COBS framing, CRC-32 per packet and per list), shared with the fake device;
- the limits block (Limits, default_limits) and check_list: the LIST_END checks of PROTOCOL.md §3.2 in Python, the
  reference the firmware's xy2_check_list() is tested against (xy2-100/firmware/test/);
- render: a list run frame by frame (position, gate per 0.5 us cell, power, marker), the reference for the firmware's
  executor; run_records sums it up (time, gate windows, counts) for the supervisor's predictions;
- XY2-100 frame encoding, for checking the controller's output against a logic-analyzer capture;
- Xy2Scan: the ScanCard. It turns a layer into records by the RTC4's rules (same 16-bit field and K as rtc4.py,
  16-bit power for the board's DAC8551, laser delays in 0.5 us, scanner delays in 10 us ticks, the variable jump delay
  as JUMP + WAIT), plus optional sky-writing (MOVE_ABS run-in and run-out), per-vector power ramps (MARK_RAMP) and a
  field-correction table (xy2-100/calibration.md);
- FakeXy2Device: the firmware's behavior behind a serial-port-like object (two lists, the checks, the limits block and
  its SERVICE jumper, ARM/STOP, the host watchdog, SAFETY_OK, the gate permit, REPORT, fault injection), so the driver
  and the supervisor can be tested with no hardware.
"""
from __future__ import annotations

import math
import socket
import struct
import threading
import time
import zlib
from typing import Dict, Iterable, List, Optional, Sequence, Tuple

import numpy as np

from .. import backref
from ..config import FIELDS, Config
from ..scanprog import layer_time, polylines
from .interfaces import ScanCard

try:
    from .interfaces import ScanCardError
except ImportError:                       # this file dropped into a tree whose interfaces.py is older (the review's
    class ScanCardError(RuntimeError):    # join of PR 510's ftctl with this driver): the same class, defined here
        refusal = ""
from .rtc5 import Rtc5Scan

# ---------------------------------------------------------------------------------------------------- protocol v2
PROTO = 2
FW_VERSION = 0x00020008           # the firmware whose rules and replies this file's reference follows (xy2_core.h)
FW_MIN = 0x00020003               # the oldest the driver works with: from it the limits block carries the board's own
#                                   gate-on time, and a block without it is not one this file can read
TICK = 10e-6                      # one XY2-100 frame
CELLS = 20                        # 0.5 us cells a frame
FIELD_MAX16 = 32767
MAX_PAYLOAD = 1024
REC = struct.Struct("<BBHii")     # op, flags, rsv, a, b: 12 bytes
HDR = struct.Struct("<BHH")       # type, seq, len
STATUS_FMT = struct.Struct("<IHBIIIhhIHHIB")
STATUS_HEAD_FMT = struct.Struct("<III")                     # follows it from firmware 2.0.4: head_frames,
#                                                             head_bad_frames, head_bad_raw
HEAD_NONE = 0xFFFFFFFF                                      # head_bad_raw when no frame has failed
PONG_FMT = struct.Struct("<HIIIIIB")
CONFIG_FMT = struct.Struct("<BHBBBBIBB")                    # 13 bytes; v1's 11 or 12 get NAK BAD_ARG
NAK_FMT = struct.Struct("<HHI")
REPORT_FMT = struct.Struct("<BIBBHIIIIHHBII")
LIMITS_SIZE = 128

PING, CONFIG = 0x01, 0x02
LIST_BEGIN, LIST_DATA, LIST_END, EXECUTE, STOP, GOTO = 0x10, 0x11, 0x12, 0x13, 0x14, 0x15
ARM, DISARM, RESET_FAULT, STATUS = 0x16, 0x17, 0x18, 0x19
CORR_BEGIN, CORR_DATA, CORR_END = 0x1A, 0x1B, 0x1C
LIMITS_READ, LIMITS_WRITE, REPORT = 0x1D, 0x1E, 0x1F
R_ACK, R_NAK, R_PONG, R_STATUS, R_LIMITS, R_REPORT = 0x80, 0x81, 0x82, 0x83, 0x84, 0x85
COMMANDS = {PING, CONFIG, LIST_BEGIN, LIST_DATA, LIST_END, EXECUTE, STOP, GOTO, ARM, DISARM, RESET_FAULT, STATUS,
            CORR_BEGIN, CORR_DATA, CORR_END, LIMITS_READ, LIMITS_WRITE, REPORT}

NAK_NAMES = {1: "BAD_ARG", 2: "LIST_CRC", 3: "LIST_INVALID", 4: "NOT_ARMED", 5: "BUSY", 6: "INTERLOCK", 7: "FAULT",
             8: "CORR_CRC", 9: "TOO_LONG", 10: "LIMIT", 11: "ARMED", 12: "SERVICE", 13: "PERMIT", 14: "HEAD",
             15: "LIMITS", 16: "HW"}
(BAD_ARG, LIST_CRC, LIST_INVALID, NOT_ARMED, BUSY, INTERLOCK, FAULT, CORR_CRC, TOO_LONG, LIMIT, ARMED, SERVICE,
 PERMIT, HEAD, LIMITS, HW) = range(1, 17)

# LIMIT rules (PROTOCOL.md §3.2)
RULE_NAMES = {1: "OP", 2: "NO_END", 3: "BOX", 4: "NO_SPEED", 5: "SPEED_FLOOR", 6: "MARK_SHORT", 7: "RUN_SLOW",
              8: "POWER", 9: "ON_DELAY", 10: "OFF_DELAY", 11: "POLY_DELAY", 12: "MARK_DELAY", 13: "GATE_LONG",
              14: "CORR", 15: "BED", 16: "ARG", 17: "STALL",
              18: "GATE_BOARD", 19: "FIRST_MARK"}
(R_OP, R_NO_END, R_BOX, R_NO_SPEED, R_SPEED_FLOOR, R_MARK_SHORT, R_RUN_SLOW, R_POWER, R_ON_DELAY, R_OFF_DELAY,
 R_POLY_DELAY, R_MARK_DELAY, R_GATE_LONG, R_CORR, R_BED, R_ARG, R_STALL, R_GATE_BOARD, R_FIRST_MARK) = range(1, 20)

FAULT_NAMES = {0: "none", 1: "HOST_TIMEOUT", 2: "INTERLOCK", 3: "UNDERRUN", 4: "WATCHDOG_RESET", 5: "HEAD_STATUS",
               6: "LIST_ERROR", 7: "STOPPED", 8: "PERMIT", 9: "HW"}
F_HOST_TIMEOUT, F_INTERLOCK, F_UNDERRUN, F_WATCHDOG_RESET, F_HEAD_STATUS, F_LIST_ERROR, F_STOPPED, F_PERMIT, F_HW = \
    range(1, 10)

# STATUS flags
(FL_BUSY, FL_ARMED, FL_LIST1, FL_LIST2, FL_FAULT, FL_SAFETY_OK, FL_GATE_EN, FL_CORR, FL_HEAD_OK, FL_PERMIT, FL_HOST_OK,
 FL_O2_OK, FL_VALVE_OPEN, FL_SERVICE, FL_LASER_PG, FL_HW_ARM, FL_LIMITS_VALID) = (1 << i for i in range(17))
# permit_drop bits: what was missing when the permit latch opened
PD_O2, PD_VALVE, PD_HOST, PD_LATCH = 1, 2, 4, 8
PD_KEYS = ((PD_O2, "o2"), (PD_VALVE, "valve"), (PD_HOST, "host"), (PD_LATCH, "latch"))
END_NAMES = {0: "RUNNING", 1: "END", 2: "STOP", 3: "FAULT"}

# The head's 20-bit STATUS frame, as the PIO delivers it (first bit received in bit 19). The makers' documents give
# three control bits, a 16-bit status word sent MSB first and a parity slot (SCANLAB hurrySCAN manual; Novanta's SMC
# reference gives the order), so bit n of the word is bit n + 1 of the frame: the limits block's status_shift, 1
# unless the bench finds this head's frame differs. In the word, 1 = OK: bit 7 PowerOK, 6 TempOK, 4 and 3 the two
# PosAcks; bit 1 always reads 0 and bit 0 always 1; bits 15-8 repeat bits 7-0 (RTC4 manual p. 82, RTC5 p. 266).
# A frame is a head's only if those fixed bits are right and the two bytes agree, whatever the mask says: the
# RS-422 receiver's fail-safe bias and the HEAD isolator (default high) both read all ones with the head unplugged or
# unpowered, and a shorted line reads all zeros (PROTOCOL.md §2.1).
STUCK = (0x00000, 0xFFFFF)
STATUS_SHIFT = 1                  # the documented frame
STATUS_SHIFT_MAX = 4              # a 16-bit word in a 20-bit frame
HEAD_OK_WORD = 0xFDFD             # everything OK, reserved bits reading 1 (RTC5 manual p. 266), in both bytes


def fw_text(version: int) -> str:
    """A firmware version as PONG carries it (0x00020005) in words: 2.0.5."""
    return f"{version >> 16 & 0xFFFF}.{version >> 8 & 0xFF}.{version & 0xFF}"


def head_frame(word: int = HEAD_OK_WORD, shift: int = STATUS_SHIFT, control: int = 0b011) -> int:
    """A STATUS frame carrying `word` (for the fakes and the tests): the control code in the top three bits, then
    the word, and even parity in bit 0 when the word sits at the documented place."""
    f = ((control << 17) | ((word & 0xFFFF) << shift)) & 0xFFFFF
    if shift == 1:
        f |= bin(f).count("1") & 1
    return f


def head_word(raw: int, shift: int = STATUS_SHIFT) -> int:
    return (raw >> shift) & 0xFFFF


def head_frame_fault(raw: int, shift: int = STATUS_SHIFT) -> Optional[str]:
    """None if the frame carries a head's status word; otherwise what is wrong with it. The firmware's
    xy2_head_frame_ok() decides the same way (tests/test_xy2_review.py holds the two together)."""
    raw &= 0xFFFFF
    if raw == 0xFFFFF:
        return "all ones (no head on J2, or the head's side has no power)"
    if raw == 0:
        return "all zeros (the STATUS line is stuck low)"
    w = head_word(raw, shift)
    if w & 0x0303 != 0x0101:
        return "the status word's fixed bits are wrong (bits 9 and 1 read 0 and bits 8 and 0 read 1 on a head)"
    if w >> 8 != w & 0xFF:
        return "the status word's two bytes differ"
    return None


def head_frame_ok(raw: int, shift: int = STATUS_SHIFT) -> bool:
    return head_frame_fault(raw, shift) is None

# list ops
(JUMP_ABS, MARK_ABS, MOVE_ABS, JUMP_SPEED, MARK_SPEED, SCANNER_DELAYS, LASER_DELAYS, POWER, DIGITAL_OUT, WAIT, NOP, END,
 MARK_RAMP) = range(1, 14)
OP_NAMES = {1: "JUMP_ABS", 2: "MARK_ABS", 3: "MOVE_ABS", 4: "JUMP_SPEED", 5: "MARK_SPEED", 6: "SCANNER_DELAYS",
            7: "LASER_DELAYS", 8: "POWER", 9: "DIGITAL_OUT", 10: "WAIT", 11: "NOP", 12: "END", 13: "MARK_RAMP"}
MARKS = (MARK_ABS, MARK_RAMP)
MOVES = (JUMP_ABS, MARK_ABS, MOVE_ABS, MARK_RAMP)
MAX_RECORDS = 16384               # per list: 192 KiB of the RP2350's 520 KiB (firmware/core/xy2_core.h)
RECS_PER_PACKET = (MAX_PAYLOAD - 5) // REC.size       # 84
# The scan board's own gate-on time limit (its dwell timer, U52; scan-controller/design/spec.md §3a), simulated over
# its parts' tolerances (scan-controller/sim/spice/README.md §4): shortest, nominal, longest, in seconds. JP2 open is
# for the round beds, JP2 fitted for the T3 bars. Estimates until each board is measured (bring-up step 8).
BOARD_DWELL_S = {"JP2 open": (0.0753, 0.100, 0.1336), "JP2 fitted": (0.3236, 0.430, 0.5744)}
BOARD_GATE_DEFAULT = 7530         # ticks: the shortest simulated time with JP2 open, until the bench writes this
#                                   board's measured time (default_limits(board_dwell_s=...)): the T3 bed's contours
#                                   are refused until the time measured with JP2 fitted is in the limits block
# The longest gate-on time each bed's programs need, in ticks. The round beds and S2: 0.9 of the shortest simulated
# board time with JP2 open (their committed program holds the gate 50.24 ms at most on this path). The T3 bars: 300 ms
# (their contours hold it 292.72 ms; the system review's checks/gate_on_runs.py for both figures).
BED_GATE_NEED = {"d40": 6777, "t3": 30000, "d25": 6777, "s2cal": 6777}
# The board's time is typed by hand, in seconds, and nothing else stands for the board's jumper: a value outside
# these bounds is taken for a slip (430 for 430 ms, 75.3 for 75.3 ms) and refused. The simulated times above run
# from 0.0753 to 0.5744 s.
BOARD_DWELL_MIN_S = 0.05
BOARD_DWELL_MAX_S = 1.0
BOARD_GATE_CEIL = 100000          # ticks (1 s): a limits block with a longer board_gate_max is not well formed


def gate_limit_ticks(board_dwell_s: float, margin: float = 0.9) -> int:
    """The longest gate_on_max a bed may have on a board whose own time limit was measured as board_dwell_s: margin
    times it, in ticks (0.9 is an estimate for the timer's drift with temperature and supply, not a measured one).
    ValueError if board_dwell_s is not a time in seconds that a board could have (board_dwell_seconds)."""
    return int(math.floor(board_dwell_seconds(board_dwell_s) * margin / TICK + 1e-9))


ON_DELAY_FLOOR = -2500            # the firmware's lookahead bounds a negative laser-on delay: -1.25 ms (0.5 us units)
ON_DELAY_CEIL = 2500              # and its frame ring a positive one: +1.25 ms
# The latest laser-off delay a limits block may allow (on_delay_max + off_minus_on_max): 2.5 ms, 250 frames. Past
# it, runs a frame long could leave more gate edges waiting beyond the firmware's frame ring than its executor holds.
OFF_DELAY_CEIL = 5000
STALL_MAX = 256                   # records in a row that take no frames (the executor reads a few records a frame)
DAC_MAX = 65535                   # DAC8551, 16 bits


class Xy2Error(ScanCardError):
    pass


class Nak(Xy2Error):
    def __init__(self, code: int, where: str, rule: int = 0, index: int = 0):
        self.code, self.rule, self.index = code, rule, index
        self.refusal = NAK_NAMES.get(code, str(code))
        extra = f" ({RULE_NAMES.get(rule, rule)} at {index})" if code == LIMIT else ""
        super().__init__(f"{where}: NAK {NAK_NAMES.get(code, code)}{extra}")


class NoReply(Xy2Error):
    """A request that got no reply in time, on every try. The link itself raised nothing."""


def cobs_encode(data: bytes) -> bytes:
    out = bytearray([0])
    code_i, code = 0, 1
    for b in data:
        if b == 0:
            out[code_i] = code
            code_i, code = len(out), 1
            out.append(0)
        else:
            out.append(b)
            code += 1
            if code == 0xFF:
                out[code_i] = code
                code_i, code = len(out), 1
                out.append(0)
    out[code_i] = code
    return bytes(out)


def cobs_decode(enc: bytes) -> bytes:
    out = bytearray()
    i, n = 0, len(enc)
    while i < n:
        code = enc[i]
        if code == 0:
            raise ValueError("zero byte inside a COBS frame")
        i += 1
        end = i + code - 1
        if end > n:
            raise ValueError("COBS block runs past the frame")
        out += enc[i:end]
        i = end
        if code != 0xFF and i < n:
            out.append(0)
    return bytes(out)


def make_packet(ptype: int, seq: int, payload: bytes = b"") -> bytes:
    """One framed packet: COBS(type, seq, len, payload, crc32) + 0x00."""
    if len(payload) > MAX_PAYLOAD:
        raise Xy2Error(f"payload of {len(payload)} bytes > {MAX_PAYLOAD}")
    body = HDR.pack(ptype, seq & 0xFFFF, len(payload)) + payload
    return cobs_encode(body + struct.pack("<I", zlib.crc32(body))) + b"\x00"


def parse_packet(frame: bytes) -> Tuple[int, int, bytes]:
    """A frame without its 0x00 -> (type, seq, payload); ValueError on a bad COBS block, length or CRC."""
    body = cobs_decode(frame)
    if len(body) < HDR.size + 4:
        raise ValueError("short packet")
    ptype, seq, n = HDR.unpack_from(body)
    if len(body) != HDR.size + n + 4 or n > MAX_PAYLOAD:
        raise ValueError("bad length")
    (crc,) = struct.unpack_from("<I", body, HDR.size + n)
    if crc != zlib.crc32(body[:HDR.size + n]):
        raise ValueError("bad CRC")
    return ptype, seq, bytes(body[HDR.size:HDR.size + n])


def rec(op: int, a: int = 0, b: int = 0, flags: int = 0) -> bytes:
    return REC.pack(op, flags, 0, int(a), int(b))


def rec_ramp(x: int, y: int, p0: int, p1: int) -> bytes:
    """MARK_RAMP: a = x | y << 16 (two i16), b = p0 | p1 << 16 (two u16 DAC codes)."""
    a = (int(x) & 0xFFFF) | ((int(y) & 0xFFFF) << 16)
    b = (int(p0) & 0xFFFF) | ((int(p1) & 0xFFFF) << 16)
    return REC.pack(MARK_RAMP, 0, 0, _s32(a), _s32(b))


def _s32(v: int) -> int:
    v &= 0xFFFFFFFF
    return v - (1 << 32) if v >> 31 else v


def _s16(v: int) -> int:
    v &= 0xFFFF
    return v - 0x10000 if v >> 15 else v


def q16(bits_per_tick: float) -> int:
    v = int(round(bits_per_tick * 65536))
    if not 0 < v < 2 ** 31:
        raise Xy2Error(f"speed {bits_per_tick:.4g} bits/tick is out of range")
    return v


def rhu_div(a: int, n: int) -> int:
    """round(a / n), halves up (toward +inf), n > 0: the firmware's integer interpolation (PROTOCOL.md §3)."""
    return (2 * a + n) // (2 * n)


def move_ticks(L2: int, v_q16: int) -> int:
    """Ticks for a move of squared length L2 bits^2 at v_q16 bits/tick (Q16.16): ceil(L / v - 1e-9) in IEEE double,
    as the firmware computes it."""
    if L2 <= 0:
        return 0
    return int(math.ceil(math.sqrt(float(L2)) / (v_q16 / 65536.0) - 1e-9))


# ---------------------------------------------------------------------------------------------------- XY2-100 frames
def xy2_word(pos: int, offset_binary: bool = True) -> int:
    """Signed 16-bit field position -> the 16-bit word on the wire (offset binary: 0x8000 at the center)."""
    if not -32768 <= pos <= 32767:
        raise ValueError(pos)
    return (pos + 32768) & 0xFFFF if offset_binary else pos & 0xFFFF


def xy2_frame(word: int, parity_data_only: bool = False) -> List[int]:
    """The 20 bits of one channel's frame in the order sent: 0, 0, 1, D15..D0, even parity (over bits 0-18, or over
    the data only; PROTOCOL.md §2.1). SYNC is high for the first 19 and low for the last."""
    bits = [0, 0, 1] + [(word >> (15 - i)) & 1 for i in range(16)]
    ones = sum(bits[3:]) if parity_data_only else sum(bits)
    return bits + [ones & 1]


def xy2_unframe(bits: Sequence[int], parity_data_only: bool = False) -> int:
    """A captured 20-bit frame -> its 16-bit word; ValueError if the control bits or the parity are wrong."""
    if len(bits) != 20 or list(bits[:3]) != [0, 0, 1]:
        raise ValueError("not a 16-bit position frame")
    ones = sum(bits[3:19]) if parity_data_only else sum(bits[:19])
    if (ones & 1) != bits[19]:
        raise ValueError("parity")
    w = 0
    for b in bits[3:19]:
        w = (w << 1) | b
    return w


def pack_cells(xw: int, yw: int, gate_cells: int, parity_data_only: bool = False) -> List[int]:
    """One frame as the PIO's 20 cell bytes: bit 0 SYNC, 1 X, 2 Y, 3 Z (0), 4 unused (GP7 is an input), 5 GATE."""
    fx, fy = xy2_frame(xw, parity_data_only), xy2_frame(yw, parity_data_only)
    return [(1 if c < 19 else 0) | fx[c] << 1 | fy[c] << 2 | ((gate_cells >> c) & 1) << 5 for c in range(CELLS)]


# ---------------------------------------------------------------------------------------------------- correction table
class CorrectionTable:
    """n x n (dx, dy) bits, `step_bits` apart (65 x 65 at 1024 for the 16-bit field), index j*n + i (i along X),
    bilinear in integers between grid points (PROTOCOL.md §3.1), as the firmware applies it to every frame."""

    def __init__(self, dx: np.ndarray, dy: np.ndarray, step_bits: int = 1024):
        self.dx = np.clip(np.rint(np.asarray(dx, float)), -32768, 32767).astype(np.int16)
        self.dy = np.clip(np.rint(np.asarray(dy, float)), -32768, 32767).astype(np.int16)
        self.n = self.dx.shape[0]
        self.step = int(step_bits)
        if self.dx.shape != (self.n, self.n) or self.dy.shape != self.dx.shape:
            raise ValueError("the table must be square, dx and dy alike")
        if (self.n - 1) * self.step != 65536 or self.step & (self.step - 1) or self.n > 65:
            raise ValueError("the grid must span the 16-bit field in a power-of-two step, at most 65 points a side")
        self.shift = self.step.bit_length() - 1

    @classmethod
    def zero(cls, n: int = 65, step_bits: int = 1024):
        return cls(np.zeros((n, n)), np.zeros((n, n)), step_bits)

    def blob(self) -> bytes:
        pairs = np.empty((self.n * self.n, 2), dtype="<i2")
        pairs[:, 0] = self.dx.ravel()
        pairs[:, 1] = self.dy.ravel()
        return pairs.tobytes()

    def max_abs(self) -> Tuple[int, int]:
        """The largest |entry| and its grid point index (the one CORR_END's LIMIT would name)."""
        m = np.maximum(np.abs(self.dx.astype(np.int32)), np.abs(self.dy.astype(np.int32))).ravel()
        k = int(np.argmax(m))
        return int(m[k]), k

    def apply(self, x, y):
        """Corrected positions (bits, int, clamped), for scalars or arrays: integer bilinear, d = floor((sum T w w +
        step^2 / 2) / step^2), as the firmware."""
        x = np.rint(np.asarray(x, float)).astype(np.int64)
        y = np.rint(np.asarray(y, float)).astype(np.int64)
        ux, uy = x + 32768, y + 32768
        i = np.clip(ux >> self.shift, 0, self.n - 2)
        j = np.clip(uy >> self.shift, 0, self.n - 2)
        tx, ty = ux - (i << self.shift), uy - (j << self.shift)
        s = self.step
        half = 1 << (2 * self.shift - 1)

        def lerp(T):
            T = T.astype(np.int64)
            acc = (T[j, i] * (s - tx) * (s - ty) + T[j, i + 1] * tx * (s - ty) + T[j + 1, i] * (s - tx) * ty
                   + T[j + 1, i + 1] * tx * ty)
            return (acc + half) >> (2 * self.shift)
        xc = np.clip(x + lerp(self.dx), -32768, 32767)
        yc = np.clip(y + lerp(self.dy), -32768, 32767)
        return xc.astype(int), yc.astype(int)


# ---------------------------------------------------------------------------------------------------- limits block
_LIM_HEAD = struct.Struct("<IHHIHHIhhHHHhIBB2x")           # 40 bytes
_LIM_BED = struct.Struct("<hhhhI8s")                       # 20 bytes
LIMITS_MAGIC = 0x4D4C5958                                  # "XYLM"


class Limits:
    """The 128-byte limits block (PROTOCOL.md §2.2). Units are the controller's: DAC codes, bits, Q16.16 bits/tick,
    0.5 us and 10 us ticks. `beds` is a list of dicts: x_min, x_max, y_min, y_max (field bits), gate_on_max (ticks),
    name."""

    def __init__(self, power_max: int, mark_len_min: int, speed_floor: int, on_delay_min: int, off_minus_on_max: int,
                 poly_delay_max: int, mark_delay_max: int, corr_max: int, beds: Sequence[dict],
                 status_mask_min: int = 0, writes: int = 0, on_delay_max: int = 1000,
                 status_shift: int = STATUS_SHIFT, board_gate_max: int = BOARD_GATE_DEFAULT):
        self.on_delay_max = int(on_delay_max)
        self.status_shift = int(status_shift)
        self.board_gate_max = int(board_gate_max)
        self.power_max = int(power_max)
        self.mark_len_min = int(mark_len_min)
        self.speed_floor = int(speed_floor)
        self.on_delay_min = int(on_delay_min)
        self.off_minus_on_max = int(off_minus_on_max)
        self.poly_delay_max = int(poly_delay_max)
        self.mark_delay_max = int(mark_delay_max)
        self.corr_max = int(corr_max)
        self.beds = [dict(b) for b in beds]
        self.status_mask_min = int(status_mask_min)
        self.writes = int(writes)

    def pack(self) -> bytes:
        head = _LIM_HEAD.pack(LIMITS_MAGIC, 1, LIMITS_SIZE, self.writes, self.power_max, self.mark_len_min,
                              self.speed_floor, self.on_delay_min, self.off_minus_on_max, self.poly_delay_max,
                              self.mark_delay_max, self.corr_max, self.on_delay_max, self.status_mask_min,
                              len(self.beds), self.status_shift)
        beds = b"".join(_LIM_BED.pack(b["x_min"], b["x_max"], b["y_min"], b["y_max"], b["gate_on_max"],
                                      b.get("name", "").encode("ascii")[:8]) for b in self.beds)
        beds += bytes(_LIM_BED.size * (4 - len(self.beds)))
        body = head + beds + struct.pack("<I", self.board_gate_max)
        return body + struct.pack("<I", zlib.crc32(body))

    @property
    def hash(self) -> int:
        return struct.unpack_from("<I", self.pack(), 124)[0]

    @classmethod
    def unpack(cls, raw: bytes) -> "Limits":
        """ValueError unless the block is well formed (PROTOCOL.md §2.2), exactly as the firmware decides."""
        if len(raw) != LIMITS_SIZE:
            raise ValueError("size")
        (magic, ver, size, writes, pmax, lmin, floor, ondm, offm, polym, markm, corrm, onmax, smask,
         nb, sshift) = _LIM_HEAD.unpack_from(raw)
        if magic != LIMITS_MAGIC or ver != 1 or size != LIMITS_SIZE:
            raise ValueError("magic, version or size")
        if struct.unpack_from("<I", raw, 124)[0] != zlib.crc32(raw[:124]):
            raise ValueError("CRC")
        if not 1 <= nb <= 4:
            raise ValueError("n_beds")
        beds = []
        for i in range(nb):
            x0, x1, y0, y1, gmax, name = _LIM_BED.unpack_from(raw, 40 + _LIM_BED.size * i)
            if not (x0 < x1 and y0 < y1 and gmax > 0):
                raise ValueError(f"bed {i}")
            beds.append(dict(x_min=x0, x_max=x1, y_min=y0, y_max=y1, gate_on_max=gmax,
                             name=name.rstrip(b"\x00").decode("ascii", "replace")))
        board = struct.unpack_from("<I", raw, 120)[0]
        if lmin < 1 or floor < 1 or pmax < 1 or not ON_DELAY_FLOOR <= ondm <= 0 <= offm or \
                not ondm <= onmax <= ON_DELAY_CEIL or onmax + offm > OFF_DELAY_CEIL or \
                sshift > STATUS_SHIFT_MAX or not 1 <= board <= BOARD_GATE_CEIL:
            raise ValueError("a limit out of range")
        return cls(pmax, lmin, floor, ondm, offm, polym, markm, corrm, beds, smask, writes, onmax, sshift, board)

    def as_dict(self) -> dict:
        return dict(power_max=self.power_max, mark_len_min=self.mark_len_min, speed_floor=self.speed_floor,
                    on_delay_min=self.on_delay_min, on_delay_max=self.on_delay_max,
                    off_minus_on_max=self.off_minus_on_max,
                    poly_delay_max=self.poly_delay_max, mark_delay_max=self.mark_delay_max, corr_max=self.corr_max,
                    status_mask_min=self.status_mask_min, status_shift=self.status_shift,
                    board_gate_max=self.board_gate_max, writes=self.writes, beds=self.beds, hash=self.hash)


def _field_box(cfg: Config, area, margin_mm: float, K16: float) -> dict:
    """A bed's area (ScanField.area, machine frame mm) -> its box in field bits, through the head's offsets, swap and
    signs (Rtc5Scan._xy), grown by margin_mm."""
    if area[0] == "circle":
        r = area[1] / 2 + margin_mm
        xs, ys = (-r, r), (-r, r)
    else:
        xs, ys = (area[1] - margin_mm, area[2] + margin_mm), (area[3] - margin_mm, area[4] + margin_mm)
    probe = Rtc5Scan.__new__(Rtc5Scan)
    probe.cfg = cfg
    pts = [probe._xy((x, y)) for x in xs for y in ys]
    bx = [int(math.floor(p[0] * K16)) for p in pts] + [int(math.ceil(p[0] * K16)) for p in pts]
    by = [int(math.floor(p[1] * K16)) for p in pts] + [int(math.ceil(p[1] * K16)) for p in pts]
    clip = lambda v: max(-32768, min(32767, v))                # noqa: E731
    return dict(x_min=clip(min(bx)), x_max=clip(max(bx)), y_min=clip(min(by)), y_max=clip(max(by)))


class BoardDwellError(Xy2Error, ValueError):
    """The board's own gate-on time limit as typed is not a time in seconds (board_dwell_seconds)."""


def board_dwell_seconds(board_dwell_s) -> float:
    """The board's own gate-on time limit as typed, checked: a real number of seconds (not a bool) from
    BOARD_DWELL_MIN_S to BOARD_DWELL_MAX_S. Anything else is a BoardDwellError, which is a ValueError."""
    if isinstance(board_dwell_s, bool) or not isinstance(board_dwell_s, (int, float, np.integer, np.floating)):
        raise BoardDwellError(f"the board's own gate-on time limit must be a number of seconds, "
                              f"not {board_dwell_s!r}")
    if not BOARD_DWELL_MIN_S <= float(board_dwell_s) <= BOARD_DWELL_MAX_S:
        raise BoardDwellError(f"the board's own gate-on time limit is given in seconds, from {BOARD_DWELL_MIN_S} to "
                              f"{BOARD_DWELL_MAX_S} (0.43 for 430 ms): {board_dwell_s!r} is not such a time")
    return float(board_dwell_s)


def default_limits(cfg: Optional[Config] = None, dac_full_V: float = 10.0,
                   board_dwell_s: Optional[float] = None) -> Limits:
    """The built-in defaults (estimates until the bench sets them; the firmware's limits_default.h is generated from
    this). From issue 550's numbers (custom-control/firmware-requirements.md):
    - power ceiling 300 W (below 400 W until IPG says whether this laser has back-reflection protection), as a DAC code
      through Config.laser.analog_V and a nominal 10 V full scale;
    - speed floor 100 mm/s, in bits per tick at the configured K;
    - laser-on delay from 0 to 500 us; laser-off minus laser-on at most 500 us and the polygon delay at most 500 us,
      about twice the committed programs' 250 us, 250 us and 250 us; the mark delay at most 1.1 ms, twice their
      550 us (FW-14). The laser-on delay's ceiling keeps the gate window on the run: both delays shifted late by
      the same amount would pass the other rules and light the laser during the mark delay that follows;
    - correction entries at most 1024 bits (2.8 mm; the simulated calibration needs under 50);
    - beds 0-3: the Ø40, the T3 plate, the Ø25 (each with a 2 mm margin for sky-writing run-in and run-out) and S2's
      Ø62.1 calibration field, with their longest gate-on time: what the bed's programs need (BED_GATE_NEED), and
      never more than 0.9 of the installed board's own time limit (gate_limit_ticks), so that no list the controller
      accepts is cut by the board's timer in the middle of a layer (the system review's B1);
    - board_gate_max: the installed board's own time limit, which every bed's limit must be below (rule GATE_BOARD).

    board_dwell_s is that time as measured on the installed board with JP2 as fitted (bring-up step 8). Without it the
    block is made for the shortest time the board could have with JP2 open (75.3 ms, simulated): the round beds and S2
    get 67.77 ms, and so does the T3 bed, whose 292.7 ms contours are then refused when the layers are checked. A T3
    build needs JP2 fitted, the board's time measured that way, and this block written from it: the T3 bed then gets
    300 ms, or less on a board that measures under 333 ms (a board under 325 ms is too short for the T3 contours
    with a tenth in hand, and they stay refused). The Pico can't read JP2, so this number is what stands for it.
    It is in seconds: a value that is not a real number from 0.05 to 1.0 (430 for 430 ms, 75.3, True) is a
    ValueError here, and a block whose board_gate_max is over 1 s is not well formed for the firmware either."""
    cfg = cfg or Config()
    K16 = cfg.scan.K() / 16.0
    pmax = int(math.floor(cfg.laser.analog_V(300.0) / dac_full_V * DAC_MAX))
    floor = int(round(100.0 * K16 * TICK * 65536))
    beds = []
    board = BOARD_GATE_DEFAULT if board_dwell_s is None else int(round(board_dwell_seconds(board_dwell_s) / TICK))
    usable = max(1, gate_limit_ticks(board * TICK))
    for name, area, margin in (("d40", FIELDS[("FT-1", "d40")].area, 2.0),
                               ("t3", FIELDS[("FT-1", "t3")].area, 2.0),
                               ("d25", FIELDS[("FT-1", "d25")].area, 2.0),
                               ("s2cal", ("circle", FIELDS[("S2", None)].d_mm), 0.0)):
        b = _field_box(cfg, area, margin, K16)
        b.update(gate_on_max=min(BED_GATE_NEED[name], usable), name=name)
        beds.append(b)
    return Limits(power_max=pmax, mark_len_min=1, speed_floor=floor, on_delay_min=0, off_minus_on_max=1000,
                  poly_delay_max=50, mark_delay_max=110, corr_max=1024, beds=beds, on_delay_max=1000,
                  board_gate_max=board)


# ---------------------------------------------------------------------------------------------------- list rules
def iter_records(blob: bytes) -> Iterable[Tuple[int, int, int, int]]:
    for op, flags, _rsv, a, b in REC.iter_unpack(blob):
        yield op, flags, a, b


class _Fail(Exception):
    def __init__(self, rule: int, index: int):
        self.rule, self.index = rule, index


def _walk(recs: List[Tuple[int, int, int, int]], start=(0, 0), lim: Optional[Limits] = None, bed: int = 0) -> dict:
    """One pass over a list by PROTOCOL.md §3's rules: the timeline (segments, gate windows in 0.5 us cells, power and
    marker events) and, with `lim`, the LIST_END checks of §3.2 in their order (raises _Fail at the first one).
    Without `lim` (the driver's own predictions) only a move with no speed is an error."""
    B = lim.beds[bed] if lim is not None else None
    jump_v = mark_v = 0
    jump_delay = mark_delay = poly_delay = 0
    on_d = off_d = 0
    t = 0
    px, py = int(start[0]), int(start[1])
    placed = False                 # rule FIRST_MARK: the list has had a JUMP_ABS or MOVE_ABS, so px, py are its own
    first_end = 0                  # ... and the tick at which that first one ended its motion
    segs = []                      # (t0, n, (x0, y0), (x1, y1), kind)
    marks = []                     # (t0, n) of every MARK_ABS and MARK_RAMP, in order, a zero-tick one too
    wins = []                      # (on_h, off_h) in 0.5 us cells from EXECUTE
    pev = []                       # ("P", t, code) or ("R", t0, n, p0, p1)
    marker = [(0, 0)]
    n_mark = n_jump = n_move = 0
    in_run, run_t0, travel = False, 0, 0.0
    g_on, g_off = 0, -2 ** 63      # rule GATE_LONG: the last gate-on stretch, [g_on, g_off) in 0.5 us cells,
    p_off = -2 ** 63               # and the cell where the one before it ended
    nrec = len(recs)
    idle = 0                       # records in a row that took no frames (rule STALL)

    def fail(rule, k):
        raise _Fail(rule, k)

    def hold(n, kind):
        nonlocal t
        if n > 0:
            segs.append((t, n, (px, py), (px, py), kind))
            t += n

    for k, (op, _fl, a, b) in enumerate(recs):
        if lim is not None and k:
            idle = idle + 1 if t == t_prev else 0
            if idle > STALL_MAX:
                fail(R_STALL, k - 1)
        t_prev = t
        if op not in OP_NAMES:
            if lim is not None:
                fail(R_OP, k)
            raise Xy2Error(f"record {k}: unknown op {op}")
        if op == END and k != nrec - 1 and lim is not None:
            fail(R_NO_END, k)
        if op in MOVES:
            if op == MARK_RAMP:
                x, y = _s16(a), _s16(a >> 16)
                p0, p1 = b & 0xFFFF, (b >> 16) & 0xFFFF
            else:
                x, y = a, b
            if B is not None and not (B["x_min"] <= x <= B["x_max"] and B["y_min"] <= y <= B["y_max"]):
                fail(R_BOX, k)
            is_mark = op in MARKS
            if lim is not None and is_mark and not placed:
                fail(R_FIRST_MARK, k)  # before any rule that uses its length: the check does not know where it starts
            first = lim is not None and not placed     # the list's first JUMP_ABS or MOVE_ABS: its real length is not
            placed = True                              # known to the check, so it needs its speed whatever the walk's
            v = jump_v if op == JUMP_ABS else mark_v
            dx, dy = x - px, y - py
            L2 = dx * dx + dy * dy
            if (L2 > 0 or first) and v <= 0:
                if lim is not None:
                    fail(R_NO_SPEED, k)
                raise Xy2Error(f"record {k}: {OP_NAMES[op]} with no speed set")
            if lim is not None and is_mark and L2 < lim.mark_len_min ** 2:
                fail(R_MARK_SHORT, k)
            if lim is not None and op == MARK_RAMP and max(p0, p1) > lim.power_max:
                fail(R_POWER, k)
            n = move_ticks(L2, v)
            if n > 2 ** 31:
                if lim is not None:
                    fail(R_ARG, k)
                raise Xy2Error(f"record {k}: a move of {n} ticks")
            if is_mark and not in_run:
                in_run, run_t0, travel = True, t, 0.0
            if n:
                segs.append((t, n, (px, py), (x, y), {JUMP_ABS: "jump", MOVE_ABS: "move"}.get(op, "mark")))
            if is_mark:
                marks.append((t, n))
            if op == MARK_RAMP:
                pev.append(("R", t, n, p0, p1))
            t += n
            if first:
                first_end = t
            px, py = x, y
            if op == JUMP_ABS:
                n_jump += 1
                hold(jump_delay, "jump_delay")
            elif op == MOVE_ABS:
                n_move += 1
            else:
                n_mark += 1
                travel += math.sqrt(float(L2))
                if k + 1 < nrec and recs[k + 1][0] in MARKS:
                    hold(poly_delay, "polygon_delay")
                else:
                    on_h, off_h = 20 * run_t0 + on_d, 20 * t + off_d
                    if off_h > on_h:
                        wins.append((on_h, off_h))
                        if lim is not None:
                            if on_h < 20 * first_end:  # the gate would come on before the first move has ended
                                fail(R_FIRST_MARK, k)
                            if travel * 20.0 * 65536.0 < float(lim.speed_floor) * float(off_h - on_h):
                                fail(R_RUN_SLOW, k)
                            if on_h > g_off:           # the gate is off for a cell or more: a new stretch
                                p_off, g_on, g_off = g_off, on_h, off_h
                            else:                      # the window touches or overlaps the last stretch: one stretch
                                if on_h <= p_off:      # ... and the one before it, which is no longer kept
                                    fail(R_GATE_LONG, k)
                                g_on, g_off = min(g_on, on_h), max(g_off, off_h)
                            if g_off - g_on > 20 * B["gate_on_max"]:
                                fail(R_GATE_LONG, k)
                    in_run = False
                    hold(mark_delay, "mark_delay")
        elif op == JUMP_SPEED:
            if lim is not None and a <= 0:
                fail(R_NO_SPEED, k)
            jump_v = a
        elif op == MARK_SPEED:
            if lim is not None and a < lim.speed_floor:
                fail(R_SPEED_FLOOR, k)
            mark_v = a
        elif op == SCANNER_DELAYS:
            md, pd = b & 0xFFFF, (b >> 16) & 0xFFFF
            if lim is not None:
                if pd > lim.poly_delay_max:
                    fail(R_POLY_DELAY, k)
                if md > lim.mark_delay_max:
                    fail(R_MARK_DELAY, k)
                if a < 0:
                    fail(R_ARG, k)
            jump_delay, mark_delay, poly_delay = max(a, 0), md, pd
        elif op == LASER_DELAYS:
            if lim is not None:
                if a < lim.on_delay_min or b < lim.on_delay_min or a > lim.on_delay_max:
                    fail(R_ON_DELAY, k)
                if b - a > lim.off_minus_on_max:
                    fail(R_OFF_DELAY, k)
            on_d, off_d = a, b
        elif op == POWER:
            if lim is not None:
                if a > lim.power_max:
                    fail(R_POWER, k)
                if a < 0:
                    fail(R_ARG, k)
            pev.append(("P", t, min(max(a, 0), DAC_MAX)))
        elif op == DIGITAL_OUT:
            if lim is not None and a & ~1:
                fail(R_ARG, k)
            marker.append((t, a & 1))
        elif op == WAIT:
            if lim is not None and a < 0:
                fail(R_ARG, k)
            hold(a, "wait")
        elif op == END:
            break
    if lim is not None and (nrec == 0 or recs[-1][0] != END):
        fail(R_NO_END, max(nrec - 1, 0))
    return dict(ticks=t, segs=segs, marks=marks, wins=wins, pev=pev, marker=marker, end=(px, py), n_mark=n_mark, n_jump=n_jump,
                n_move=n_move)


def check_list(blob: bytes, lim: Limits, bed: int = 0) -> Optional[Tuple[int, int]]:
    """The LIST_END checks (PROTOCOL.md §3.2): None if the list passes, else (rule, record index). The firmware's
    xy2_check_list must give the same answer for every list (xy2-100/firmware/test/).

    GATE_LONG (rule 13) holds the gate-on stretch to the bed's gate_on_max, not each run: the executor ORs the runs'
    windows [on_h, off_h), so two runs whose windows touch or overlap (no mark delay, or a laser-off delay longer
    than the gap to the next run) keep the gate on from one into the other, and the board's own timer times the gate.
    The walk (_walk) keeps the last stretch: a window that opens after the cell where it ends starts a new stretch,
    any other joins it, and the list is refused at the mark whose window takes the stretch past 20 x gate_on_max
    cells. A window that reaches back to the stretch before the last one (a laser-on delay stepped down between two
    runs by more than the time between their starts) is refused under the same rule, because that stretch's start is
    no longer kept. So for a list that passes, REPORT's gate_longest is never above the bed's limit, wherever the
    mirrors are when the list starts (tests/test_xy2_firmware.py). The walk does not clip a window at the list's
    last frame as the executor does, so it can count up to a laser-off delay more than the executor sends there.
    (No window of a list that passes opens before the list's first frame: rule 19 below.)

    FIRST_MARK (rule 19): the walk starts every list at (0, 0) and the executor where the mirrors are, so the walk
    knows a mark's length only after the list has fixed the position with a JUMP_ABS or MOVE_ABS. A MARK_ABS or
    MARK_RAMP before the list's first JUMP_ABS or MOVE_ABS is refused at that record, after BOX and before every
    rule that uses its length (NO_SPEED, MARK_SHORT, ARG, RUN_SLOW, GATE_LONG). The first JUMP_ABS or MOVE_ABS is
    itself still walked from (0, 0): its ARG check (a move longer than 2^31 ticks), whether it takes any frame (STALL)
    and the list's total time are the walk's, not the executor's. The frames it is out by move every later window
    by the same amount, so MARK_SHORT, RUN_SLOW and GATE_LONG come out the same. Its speed must be set whatever
    length the walk gives it (NO_SPEED): walked from (0, 0) to (0, 0) it has no length, and run from where the
    mirrors are it would step them there in no frames.

    The same rule refuses a gate window that opens before that first JUMP_ABS or MOVE_ABS has ended its motion
    (on_h < 20 x the tick at which that move's frames end), at the last mark of the window's run, before RUN_SLOW and
    GATE_LONG. It takes a negative laser-on delay. During that move the mirrors are on their way from wherever the
    list found them (the power-on point, a GOTO point, where a stopped list left them, or a point of another bed
    after CONFIG), which need not be inside the bed's box, and the walk cannot know the path. A window that opens in
    the hold after the move (a jump delay or a WAIT), with the mirrors at its target, passes. The first move's
    end and every window shift together with where the list starts, so the answer does not depend on it. So for a
    list that passes, every frame with the gate on commands a point inside the bed's box, and no window is clipped
    at the list's first frame."""
    if not 0 <= bed < len(lim.beds):
        return (R_BED, bed)
    if lim.beds[bed]["gate_on_max"] >= lim.board_gate_max:
        return (R_GATE_BOARD, bed)        # the board as jumpered would cut a gate this bed's limit allows
    try:
        _walk(list(iter_records(blob)), (0, 0), lim, bed)
    except _Fail as f:
        return (f.rule, f.index)
    return None


def _gate_cells(wins, ticks: int) -> np.ndarray:
    """Per frame, the 20-bit mask of 0.5 us cells with the gate on (windows ORed, nothing outside the list)."""
    g = np.zeros(ticks, np.uint32)
    full = np.uint32((1 << CELLS) - 1)
    for on_h, off_h in wins:
        lo, hi = max(on_h, 0), min(off_h, CELLS * ticks)
        if hi <= lo:
            continue
        k0, k1 = lo // CELLS, (hi - 1) // CELLS
        for k in (k0, k1) if k1 > k0 else (k0,):
            a, b = max(lo, CELLS * k), min(hi, CELLS * k + CELLS)
            g[k] |= np.uint32(((1 << (b - a)) - 1) << (a - CELLS * k))
        if k1 - k0 > 1:
            g[k0 + 1:k1] = full
    return g


def render(blob: bytes, start=(0, 0)) -> dict:
    """The list frame by frame, as the firmware's executor sends it: x, y (commanded, before correction), the gate's
    20-bit cell mask, the power code and the marker for each 10 us frame."""
    w = _walk(list(iter_records(blob)), start)
    T = w["ticks"]
    x = np.full(T, int(start[0]), np.int64)
    y = np.full(T, int(start[1]), np.int64)
    for t0, n, p0, p1, _kind in w["segs"]:
        j = np.arange(1, n + 1, dtype=np.int64)
        x[t0:t0 + n] = p0[0] + (2 * (p1[0] - p0[0]) * j + n) // (2 * n)
        y[t0:t0 + n] = p0[1] + (2 * (p1[1] - p0[1]) * j + n) // (2 * n)
    pw = np.zeros(T, np.int64)
    for e in w["pev"]:
        if e[0] == "P":
            pw[e[1]:] = e[2]
        else:
            _, t0, n, p0, p1 = e
            j = np.arange(1, n + 1, dtype=np.int64)
            pw[t0:t0 + n] = p0 + (2 * (p1 - p0) * j + n) // (2 * n)
            pw[t0 + n:] = p1
    mk = np.zeros(T, np.int64)
    for t0, bit in w["marker"]:
        mk[t0:] = bit
    return dict(ticks=T, x=x, y=y, gate=_gate_cells(w["wins"], T), power=pw, marker=mk, end=w["end"], walk=w)


def report_of(fr: dict, frames: int) -> dict:
    """REPORT's frame counts (PROTOCOL.md §4.1) for the first `frames` frames of a rendered list."""
    g = fr["gate"][:frames]
    bits = np.unpackbits(g.astype("<u4").view(np.uint8).reshape(-1, 4), axis=1, bitorder="little")[:, :CELLS]
    flat = bits.ravel()
    longest = run = 0
    if flat.any():
        d = np.diff(np.r_[0, flat.astype(np.int8), 0])
        starts, ends = np.flatnonzero(d == 1), np.flatnonzero(d == -1)
        longest = int((ends - starts).max())
        run = int(flat.sum())
    return dict(ticks=int(frames), gate_frames=int(np.count_nonzero(g)), gate_cells=run, gate_longest=longest,
                power_max=int(fr["power"][:frames].max()) if frames else 0)


def run_records(blob: bytes, start=(0, 0), corr: Optional[CorrectionTable] = None, want_trace: bool = False) -> dict:
    """Run a list by PROTOCOL.md §3's rules on a 10 us clock, as the firmware does. Returns its time in ticks, the
    gate's on-intervals (us from EXECUTE, inside the list), counts, the end position and, with want_trace, the
    per-frame trace (from render)."""
    w = _walk(list(iter_records(blob)), start)
    T = w["ticks"]
    gates = [(max(a, 0) * 0.5, min(b, CELLS * T) * 0.5) for a, b in w["wins"] if min(b, CELLS * T) > max(a, 0)]
    power = [(0, 0)] + [(e[1], e[2]) if e[0] == "P" else (e[1], e[4]) for e in w["pev"]]
    out = dict(ticks=T, t_list=T * TICK, gates_us=gates, t_laser_on=sum(b - a for a, b in gates) * 1e-6,
               n_mark=w["n_mark"], n_jump=w["n_jump"], n_move=w["n_move"], end=w["end"], power=power,
               marker=w["marker"], segments=w["segs"])
    if want_trace:
        fr = render(blob, start)
        xc, yc = corr.apply(fr["x"], fr["y"]) if corr is not None else (fr["x"], fr["y"])
        out["trace"] = dict(t_s=np.arange(1, T + 1) * TICK, x_bits=fr["x"].astype(int), y_bits=fr["y"].astype(int),
                            xc_bits=np.asarray(xc), yc_bits=np.asarray(yc), gate=fr["gate"] != 0,
                            gate_cells=fr["gate"], power=fr["power"].astype(int), marker=fr["marker"].astype(int))
    return out


# ---------------------------------------------------------------------------------------------------- links
class SerialLink:
    """USB CDC-ACM to the Pico 2 (pyserial). The baud rate is ignored by CDC; the timeout bounds each read."""

    def __init__(self, port: str = "/dev/ttyACM0", timeout_s: float = 0.01, serial_port=None):
        self.port = port
        if serial_port is not None:                        # an open port handed in (the tests' stand-in for pyserial's)
            self.s = serial_port
            return
        import serial                                      # pyserial: only needed on the real machine
        self.s = serial.Serial(port, baudrate=115200, timeout=timeout_s, write_timeout=1.0)
        self.s.reset_input_buffer()

    # pyserial's SerialException is an OSError: the cable pulled, the Pico reset, a write that timed out. To the
    # supervisor it is the scan card's fault, as a refusal or a missing reply is.
    def write(self, data: bytes) -> None:
        try:
            self.s.write(data)
        except OSError as e:
            raise Xy2Error(f"the scan controller's port {self.port} failed on a write: {e}") from None

    def read(self, n: int) -> bytes:
        try:
            return self.s.read(max(1, min(n, self.s.in_waiting or 1)))
        except OSError as e:
            raise Xy2Error(f"the scan controller's port {self.port} failed on a read: {e}") from None

    def close(self) -> None:
        self.s.close()


class TcpLink:
    """The same packets over TCP port 5100 (the optional W5500 on the controller board)."""

    def __init__(self, host: str, port: int = 5100, timeout_s: float = 0.01):
        self.peer = f"{host}:{port}"
        self.sock = socket.create_connection((host, port), timeout=2.0)
        self.sock.settimeout(timeout_s)
        self.sock.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)

    def write(self, data: bytes) -> None:
        try:
            self.sock.sendall(data)
        except OSError as e:                                   # a timeout too: part of the packet may have gone
            raise Xy2Error(f"the scan controller's connection {self.peer} failed on a write: {e}") from None

    def read(self, n: int) -> bytes:
        try:
            return self.sock.recv(n)
        except socket.timeout:                                 # nothing yet: not an error
            return b""
        except OSError as e:
            raise Xy2Error(f"the scan controller's connection {self.peer} failed on a read: {e}") from None

    def close(self) -> None:
        self.sock.close()


# ---------------------------------------------------------------------------------------------------- the ScanCard
class Xy2Scan(ScanCard):
    """The Pico 2 controller behind the RTC4's interface (hw/interfaces.ScanCard).

    Units match rtc4.py: 16-bit field bits with K16 = K / 16, so a layer gives the same coordinates on either path.
    Power is the board's 16-bit DAC8551 code (dac_full_V is its full scale: about 9.970 V simulated, 10 V nominal,
    calibrated on the bench), the laser delays 0.5 us, the scanner delays 10 us ticks. The host applies the lens-axis
    offsets and the head's swap and signs (Scan config), as for the RTC; the correction table is in the field frame
    after them. The controller checks every list against its limits block when it's loaded (PROTOCOL.md §3.2), and
    this driver checks it first with the same rules, so a refusal names the record before anything is sent.
    """

    _xy = Rtc5Scan._xy                    # machine frame (mm) -> field frame (mm): the same offsets, swap and signs
    ticks10 = staticmethod(Rtc5Scan.ticks10)
    half_us = staticmethod(Rtc5Scan.half_us)

    def __init__(self, cfg: Config, timing: dict, link=None, port: str = "/dev/ttyACM0", *,
                 host_timeout_ms: int = 250, offset_binary: bool = True, parity_data_only: bool = False,
                 status_mask: Optional[int] = None, bed=0, dac_full_V: float = 10.0,
                 status_bits: Optional[Dict[str, int]] = None, skywriting: Optional[dict] = None,
                 correction: Optional[CorrectionTable] = None, heartbeat_hz: float = 20.0,
                 reply_timeout_s: float = 0.25, retries: int = 3, beat=None, beat_quiet_s: float = 1.5):
        self.cfg = cfg
        self.timing = timing
        self.link = link
        self.port = port
        self.K = cfg.scan.K() / 16.0
        self.host_timeout_ms = int(host_timeout_ms)
        self.offset_binary = offset_binary
        self.parity_data_only = parity_data_only
        # CONFIG's status_mask (bits of the 20-bit frame that must read 1). None: PowerOK and TempOK, both copies,
        # worked out at open() from status_bits and the limits block's status_shift, so the controller stops in its
        # own 1 ms poll on the two bits the supervisor requires. An int is sent as it is (0: the fixed bits only).
        self._mask_auto = status_mask is None
        self.status_mask = 0 if status_mask is None else int(status_mask)
        self.bed = bed                    # the limits block's bed: an index, or its name ("d40", "s2cal"), resolved at open()
        self.dac_full_V = float(dac_full_V)
        # SCANLAB's head-status word on the RTC4 (manual p. 82; rtc5.py reads the same low byte): bit 3 PosAck X,
        # 4 PosAck Y, 6 TempOK, 7 PowerOK. These are bits of the status word, not of the raw 20-bit frame: the word's
        # place in the frame is the limits block's status_shift. Both are confirmed on the bench (PROTOCOL §6).
        self.status_bits = dict(pos_x=3, pos_y=4, temp=6, power=7) if status_bits is None else dict(status_bits)
        self.sky = skywriting
        self.correction = correction
        self.heartbeat_hz = heartbeat_hz
        # The board's host beat (IN4, permit P2): a hw.beat.HostBeat feeding the spare Pico that makes the edges. It
        # is fed only while the supervisor's loop checks in (checkin()), unlike the STATUS thread below, which feeds
        # the firmware's own host watchdog and runs for as long as this process does. None: something else drives IN4.
        self.beat = beat
        self.beat_quiet_s = beat_quiet_s  # how long open() gives a beat it isn't sending to stop (_beat_must_be_ours)
        self.reply_timeout_s = reply_timeout_s
        self.retries = retries
        self.list_no = 0                  # the list loaded last (1 or 2); 0 = none
        self.seq = 0
        self.rxbuf = bytearray()
        self.lock = threading.RLock()
        self.st = None                    # the last STATUS, as a dict
        self.pong = None
        self.limits: Optional[Limits] = None
        self.limits_state = None
        self.last_records = b""
        self.last_start = None            # where the mirrors were when the last list was planned (bits)
        self.last_n = 0                   # its vectors
        self.last_run = None              # run_records of the last list loaded (the prediction)
        self.last_report = None
        self.boot = None                  # open(): the fault the controller held from before, and whether it cleared
        self.retried = 0
        self._hb_stop = threading.Event()
        self._hb = None

    # ------------------------------------------------------------------ packets
    def _send(self, ptype: int, payload: bytes = b"", tries: Optional[int] = None) -> Tuple[int, bytes]:
        """One request, one reply; resent on a timeout or a damaged reply. Every command is safe to repeat but
        EXECUTE, which start() sends one try at a time (tries=1) and asks about before it sends another."""
        if self.link is None:
            raise Xy2Error(f"the scan controller's port {self.port} was never opened")
        with self.lock:
            n = self.retries + 1 if tries is None else tries
            for _ in range(n):
                self.seq = (self.seq + 1) & 0xFFFF
                self.link.write(make_packet(ptype, self.seq, payload))
                rep = self._recv(self.seq)
                if rep is not None:
                    return rep
                self.retried += 1
            raise NoReply(f"no reply to 0x{ptype:02x} after {n} tr" + ("y" if n == 1 else "ies"))

    def _recv(self, seq: int) -> Optional[Tuple[int, bytes]]:
        deadline = time.monotonic() + self.reply_timeout_s
        while time.monotonic() < deadline:
            k = self.rxbuf.find(0)
            if k < 0:
                chunk = self.link.read(4096)
                if chunk:
                    self.rxbuf += chunk
                else:
                    time.sleep(0.0005)
                continue
            frame = bytes(self.rxbuf[:k])
            del self.rxbuf[:k + 1]
            if not frame:
                continue
            try:
                rtype, rseq, payload = parse_packet(frame)
            except ValueError:
                continue                  # a damaged reply: wait for the timeout and resend
            if rseq == seq:
                return rtype, payload
        return None

    def _req(self, ptype: int, payload: bytes = b"", where: str = "", tries: Optional[int] = None) -> bytes:
        rtype, rp = self._send(ptype, payload, tries)
        if rtype == R_NAK:
            code, rule, index = NAK_FMT.unpack_from(rp + bytes(max(0, NAK_FMT.size - len(rp))))
            raise Nak(code, where or f"0x{ptype:02x}", rule, index)
        return rp

    # ------------------------------------------------------------------ conversions
    def bits(self, xy) -> tuple:
        x, y = self._xy(xy)
        bx, by = int(round(x * self.K)), int(round(y * self.K))
        if abs(bx) > FIELD_MAX16 or abs(by) > FIELD_MAX16:
            raise Xy2Error(f"point {tuple(xy)} mm is outside the 16-bit field (K = {self.K:.1f} bits/mm)")
        return bx, by

    def da(self, P_W: float) -> int:
        """Watts -> the DAC8551's 16-bit code, through the laser's 0-10 V calibration and the DAC's full scale."""
        V = self.cfg.laser.analog_V(P_W)
        return int(min(max(round(V / self.dac_full_V * DAC_MAX), 0), DAC_MAX))

    def speed(self, v_mm_s: float) -> int:
        return q16(v_mm_s * self.K * TICK)

    def park(self) -> Tuple[int, int]:
        """Where each list leaves the beam: the middle of the active bed's box (field bits), or the field center
        before the limits are known."""
        if self.limits is None or not 0 <= self.bed < len(self.limits.beds):
            return (0, 0)
        b = self.limits.beds[self.bed]
        return ((b["x_min"] + b["x_max"]) // 2, (b["y_min"] + b["y_max"]) // 2)

    # ------------------------------------------------------------------ controller commands
    def ping(self) -> dict:
        rp = self._req(PING, where="PING")
        proto = struct.unpack_from("<H", rp)[0]
        if proto != PROTO:
            raise Xy2Error(f"controller speaks protocol {proto}, this driver {PROTO}")
        proto, fw, build, up, lhash, lwrites, lstate = PONG_FMT.unpack_from(rp)
        if fw < FW_MIN:                   # said here, by name: its limits block would not even unpack
            raise Xy2Error(f"the scan controller's firmware is {fw_text(fw)}, and this driver needs {fw_text(FW_MIN)} "
                           f"or later (it is written for {fw_text(FW_VERSION)}): build xy2-100/firmware/pico and flash "
                           "it")
        self.pong = dict(proto=proto, fw_version=fw, build_id=build, uptime_ms=up, limits_hash=lhash,
                         limits_writes=lwrites, limits_state=lstate)
        self.limits_state = lstate
        return self.pong

    def provenance(self) -> dict:
        """What the build file records about the controller (FW-13): its firmware version, build id, protocol and the
        hash of the limits block it reported, with the block itself and the bed this run uses. After open()."""
        p = self.pong or {}
        lim = self.limits
        return dict(controller="xy2-100", proto=p.get("proto"), fw_version=p.get("fw_version"),
                    build_id=p.get("build_id"), limits_hash=lim.hash if lim else p.get("limits_hash"),
                    limits_writes=p.get("limits_writes"), limits_state=p.get("limits_state"), bed=self.bed,
                    limits=lim.as_dict() if lim else None,
                    host_beat=self.beat.stats() if self.beat is not None else None)

    def status_shift(self) -> int:
        return self.limits.status_shift if self.limits is not None else STATUS_SHIFT

    def default_status_mask(self) -> int:
        """PowerOK and TempOK in both copies of the status byte, as frame bits."""
        sh = self.status_shift()
        return sum((1 << b | 1 << (b + 8)) << sh for b in (self.status_bits["power"], self.status_bits["temp"]))

    def configure(self) -> None:
        if self._mask_auto:
            self.status_mask = self.default_status_mask()
        self._req(CONFIG, CONFIG_FMT.pack(PROTO, self.host_timeout_ms, int(self.offset_binary), 0, 0, 0,
                                          self.status_mask, int(self.parity_data_only), self.bed), "CONFIG")

    def status(self, tries: Optional[int] = None) -> dict:
        """The controller's STATUS (PROTOCOL.md section 4). head_frames and head_bad_frames count the head's status
        frames the controller has read and the ones that failed its check; they wrap at 2**32, so take differences.
        head_bad_raw is the last frame that failed. All three are None from firmware before 2.0.4."""
        rp = self._req(STATUS, where="STATUS", tries=tries)
        f = STATUS_FMT.unpack_from(rp)
        keys = ("flags", "fault", "list", "pos", "ticks", "head_status", "x", "y", "frames", "rx_errors", "underruns",
                "limits_hash", "permit_drop")
        st = dict(zip(keys, f))
        st.update(head_frames=None, head_bad_frames=None, head_bad_raw=None)
        if len(rp) >= STATUS_FMT.size + STATUS_HEAD_FMT.size:
            n, bad, raw = STATUS_HEAD_FMT.unpack_from(rp, STATUS_FMT.size)
            st.update(head_frames=n, head_bad_frames=bad, head_bad_raw=None if raw == HEAD_NONE else raw)
        self.st = st
        return self.st

    def report(self) -> dict:
        """What the last list did (PROTOCOL.md §4.1), for the build file (FW-12)."""
        rp = self._req(REPORT, where="REPORT")
        keys = ("list", "list_crc", "bed", "end", "fault", "ticks", "gate_frames", "gate_cells", "gate_longest",
                "power_max", "underruns", "permit_drop", "records", "limits_hash")
        self.last_report = dict(zip(keys, REPORT_FMT.unpack_from(rp)))
        return self.last_report

    def read_limits(self) -> Limits:
        rp = self._req(LIMITS_READ, where="LIMITS_READ")
        self.limits = Limits.unpack(rp[:LIMITS_SIZE])
        return self.limits

    def write_limits(self, lim: Limits) -> Limits:
        """Service only (the board's SERVICE jumper fitted, disarmed): replace the limits block. The count of writes
        goes up by one, as the controller requires; returns the block read back. This driver's correction table is
        loaded again afterwards, so that the controller checks it against the new block: refused (Nak LIMIT, rule
        CORR), the block is written all the same, the controller has no table, and this driver drops its own. If
        the link fails after the write instead, the driver keeps its table, and the next open() loads it again."""
        cur = self.read_limits()
        new = Limits(**{k: v for k, v in lim.as_dict().items() if k not in ("hash", "writes")}, writes=cur.writes + 1)
        try:
            self._req(LIMITS_WRITE, new.pack(), "LIMITS_WRITE")
        except Nak as e:
            # When the ACK is lost, the resend is refused for its count of writes (BAD_ARG) with the block written.
            # The block read back says which it was: a refusal, or that
            if e.code != BAD_ARG or self.read_limits().hash != new.hash:
                raise
        # From here the block is written, and firmware 2.0.8 has unloaded the correction table with the old block,
        # whose corr_max it had passed
        got = self.read_limits()
        if got.hash != new.hash:
            raise Xy2Error("the limits read back differ from the block written")
        if self._mask_auto and self.status_mask != self.default_status_mask():
            self.configure()                                       # the word moved in the frame: so does the mask
        if self.correction is not None:
            try:
                self.load_correction(self.correction)
            except Nak as e:
                if e.code == LIMIT and e.rule == R_CORR:           # the new block forbids this table: dropped, so
                    self.correction = None                         # that neither side has one. Any other failure
                raise                                              # keeps it for the next open() to load again
        return got

    def arm(self) -> None:
        self._req(ARM, where="ARM")
        self._start_heartbeat()

    def disarm(self) -> None:
        self._req(DISARM, where="DISARM")
        self._refresh()

    def _refresh(self) -> None:
        """The cached status after a command that changes the armed flag (checkin() reads it, and no STATUS thread
        runs while disarmed). Never raises: the command itself was acknowledged."""
        try:
            self.status()
        except Xy2Error:
            pass

    def reset_fault(self) -> None:
        self._req(RESET_FAULT, where="RESET_FAULT")

    def goto(self, xy_mm) -> None:
        """Park the beam (gate off; idle only): the guide-beam checks and the calibration traces."""
        self._req(GOTO, struct.pack("<hh", *self.bits(xy_mm)), "GOTO")

    def park_beam(self) -> None:
        """The beam back to the park point (gate off; idle only), where every list starts and ends (machine.lists)."""
        self._req(GOTO, struct.pack("<hh", *self.park()), "GOTO")

    def load_correction(self, table: CorrectionTable, enable: bool = True) -> None:
        blob = table.blob()
        self._req(CORR_BEGIN, struct.pack("<HH", table.n, table.step), "CORR_BEGIN")
        per = (MAX_PAYLOAD - 4) // 4
        npts = table.n * table.n
        for first in range(0, npts, per):
            self._req(CORR_DATA, struct.pack("<I", first) + blob[4 * first:4 * min(first + per, npts)], "CORR_DATA")
        self._req(CORR_END, struct.pack("<IB", zlib.crc32(blob), int(enable)), "CORR_END")
        self.correction = table if enable else None                # the table open() and write_limits() load
        #                                                            again, and last_run is rendered with: the last
        #                                                            one the controller accepted switched on

    def upload(self, lst: int, blob: bytes) -> None:
        n = len(blob) // REC.size
        if n > MAX_RECORDS:                                        # the controller's own answer: NAK TOO_LONG
            e = Xy2Error(self.too_long_text(n))
            e.refusal = "TOO_LONG"
            raise e
        self._req(LIST_BEGIN, struct.pack("<BI", lst, n), "LIST_BEGIN")
        for first in range(0, n, RECS_PER_PACKET):
            chunk = blob[first * REC.size:min(first + RECS_PER_PACKET, n) * REC.size]
            self._req(LIST_DATA, struct.pack("<BI", lst, first) + chunk, "LIST_DATA")
        self._req(LIST_END, struct.pack("<BII", lst, n, zlib.crc32(blob)), "LIST_END")

    # ------------------------------------------------------------------ heartbeat
    def _start_heartbeat(self) -> None:
        if self.heartbeat_hz <= 0 or (self._hb is not None and self._hb.is_alive()):
            return
        self._hb_stop.clear()
        self._hb = threading.Thread(target=self._beat, name="xy2-heartbeat", daemon=True)
        self._hb.start()

    def _beat(self) -> None:
        period = 1.0 / self.heartbeat_hz
        while not self._hb_stop.wait(period):
            try:
                self.status(tries=1)      # one try: the next beat is the retry. With every retry it held the link's
            except Xy2Error:              # lock for 1.0 s on a silent controller, and the stop sequence's STOP
                pass                      # waited behind it. The controller's own watchdog covers a dead link

    def _stop_heartbeat(self) -> None:
        self._hb_stop.set()
        if self._hb is not None:
            self._hb.join(timeout=1.0)
        self._hb = None

    # ------------------------------------------------------------------ list building
    def _unit(self, p0, p1):
        dx, dy = p1[0] - p0[0], p1[1] - p0[1]
        L = math.hypot(dx, dy)
        return (dx / L, dy / L) if L > 0 else (0.0, 0.0)

    def _ext(self, p, u, d):
        q = (int(round(p[0] + u[0] * d)), int(round(p[1] + u[1] * d)))
        if abs(q[0]) > FIELD_MAX16 or abs(q[1]) > FIELD_MAX16:
            raise Xy2Error(f"sky-writing run-in or run-out at {q} bits leaves the field")
        return q

    def build_records(self, layer, ramps: Optional[dict] = None,
                      start: Optional[Tuple[int, int]] = None) -> Tuple[bytes, dict]:
        """The layer as records. `ramps` (optional): {segment index: (P0_W, P1_W)} turns that segment's mark into a
        MARK_RAMP (one record per ramped vector). `start`: where the mirrors will be when the list starts, in bits
        (the park point if not given); only the first jump's delay depends on it. The list never relies on it: the
        first record that moves is always a jump to the first vector's start, with the gate off, so a list that
        starts somewhere else (after one that was cut short) cannot mark its way there."""
        tm, K = self.timing, self.K
        sky = self.sky
        R = [rec(DIGITAL_OUT, 1)]                                  # layer marker up
        mark_delay = 0 if sky else self.ticks10(tm["mark_delay"])
        R.append(rec(SCANNER_DELAYS, 0, mark_delay | (self.ticks10(tm["polygon_delay"]) << 16)))
        if sky:
            lag = sky.get("timelag_s", tm.get("laser_on_delay", 100e-6))
            on = off = self.half_us(lag)
        else:
            on, off = self.half_us(tm["laser_on_delay"]), self.half_us(tm["laser_off_delay"])
        R.append(rec(LASER_DELAYS, on, off))
        R.append(rec(JUMP_SPEED, self.speed(tm["v_jump"])))
        cur_P = cur_v = None
        park = self.park()
        pos = park if start is None else start                     # each list ends at the park point
        n_mark = 0
        seg_i = 0
        first = True
        for p0, run in polylines(layer):
            s = self.bits(p0)
            pts = [self.bits(p1) for p1, *_ in run]
            P, v = run[0][1], run[0][2]                            # one power and speed a run (polylines)
            target = s
            if sky:
                target = self._ext(s, self._unit(pts[0], s), v * K * sky.get("run_in_s", 200e-6))
            gap_mm = math.hypot(target[0] - pos[0], target[1] - pos[1]) / K
            if gap_mm > 1e-3 or first:                             # the first jump always: see the docstring
                first = False
                R.append(rec(JUMP_ABS, *target))
                jd = tm["jump_delay"] if gap_mm >= tm["jump_limit"] else (
                    tm["jump_delay_min"] + (tm["jump_delay"] - tm["jump_delay_min"]) * gap_mm / tm["jump_limit"])
                R.append(rec(WAIT, self.ticks10(jd)))              # the RTC's variable jump delay
            if P != cur_P:
                R.append(rec(POWER, self.da(P)))
                cur_P = P
            if v != cur_v:
                R.append(rec(MARK_SPEED, self.speed(v)))
                cur_v = v
            if sky:
                R.append(rec(MOVE_ABS, *s))
            for p in pts:
                if ramps and seg_i in ramps:
                    p0w, p1w = ramps[seg_i]
                    R.append(rec_ramp(p[0], p[1], self.da(p0w), self.da(p1w)))
                    cur_P = p1w
                else:
                    R.append(rec(MARK_ABS, *p))
                n_mark += 1
                seg_i += 1
            pos = pts[-1]
            if sky:
                prev = pts[-2] if len(pts) > 1 else s
                pos = self._ext(pts[-1], self._unit(prev, pts[-1]), v * K * sky.get("run_out_s", 200e-6))
                R.append(rec(MOVE_ABS, *pos))
        R.append(rec(POWER, 0))
        R.append(rec(JUMP_ABS, *park))
        R.append(rec(WAIT, self.ticks10(tm["jump_delay"])))
        R.append(rec(DIGITAL_OUT, 0))                              # layer marker down
        R.append(rec(END))
        return b"".join(R), dict(n_mark_list=n_mark, n_records=len(R))

    # ------------------------------------------------------------------ ScanCard
    def open(self) -> None:
        self.boot = None                                           # not the last open()'s, if this one raises early
        if self.link is None:
            try:
                self.link = SerialLink(self.port)
            except Exception as e:                                 # noqa: BLE001  (pyserial's, or a missing device)
                raise Xy2Error(f"the scan controller's port {self.port} did not open: {e}") from None
        if self.beat is not None:
            self.beat.open()                                       # the beat Pico answers by name, or the run stops here
        self.ping()
        if self.beat is not None:
            self._beat_must_be_ours()
            self.beat.start()
        self.read_limits()
        names = [b["name"] for b in self.limits.beds]
        if isinstance(self.bed, str):
            if self.bed not in names:
                raise Xy2Error(f"the controller's limits block has no bed {self.bed!r} (it has {names})")
            self.bed = names.index(self.bed)
        st = self.status()
        held = st                                                  # as found, before this program's own STOP
        if st["flags"] & FL_ARMED or st["flags"] & FL_BUSY:
            self.stop()                                            # CONFIG is refused while armed or busy
        self.configure()
        st = self.status()
        self.boot_fault = st["fault"]                              # e.g. WATCHDOG_RESET from before this run
        cleared = False
        if st["flags"] & FL_FAULT:
            try:
                self.reset_fault()
                cleared = True
            except Nak:
                pass          # its cause remains (the permit latch is clear until the purge is done and RESET is
                #               pressed): the supervisor's arming step clears it then (scanctl.before_emission)
        # For the supervisor's log (scanctl.at_connect): cleared here, the fault would otherwise leave no trace. It
        # is the fault the controller held as it was found: the STOP above latches STOPPED, which is this program's
        self.boot = dict(fault=FAULT_NAMES.get(held["fault"], str(held["fault"])) if held["fault"] else "",
                         cause=([k for bit, k in PD_KEYS if held["permit_drop"] & bit]
                                if held["fault"] == F_PERMIT else []),
                         cleared=cleared, armed=bool(held["flags"] & FL_ARMED), busy=bool(held["flags"] & FL_BUSY))
        if self.correction is not None:
            self.load_correction(self.correction)
        # Park the beam (gate off) where every list starts and ends, so the first list's jump is the one predicted.
        # The field center is outside the beds' boxes (the lens axis is offset from the bed), so it isn't a place the
        # controller will go.
        self._req(GOTO, struct.pack("<hh", *self.park()), "GOTO")
        self.status()

    def check(self, blob: bytes) -> Optional[Tuple[int, int]]:
        """The controller's LIST_END checks, run here first against the limits it reported (None: passes)."""
        if self.limits is None:
            return None
        return check_list(blob, self.limits, self.bed)

    def load_layer(self, layer, laser_cfg=None) -> dict:
        # The list and its plan start where the controller's position is. That is the park point after every list
        # that ran to its END, and wherever the mirrors stopped after one that was cut short (a fault, a STOP, a
        # hold): planned from the park point, the first jump of the list after a cut one came out a few frames
        # wrong, and the end-of-list report then read a whole layer as cut short. A list loaded while the other one
        # runs starts at that one's end, the park point.
        # The back-reflection keep-out is this driver's rule too (the Dec 26 audits, optics F14 and controls C-26). The
        # supervisor checks every layer before it releases it, but a bench script that calls load_layer() itself
        # skipped that check, and the controller's limits block does not know the keep-out: a calibration grid with a
        # cross on the lens axis loaded and ran.
        near = backref.keepout_error(self.cfg.backref, backref.axis_xy(self.cfg.scan), layer)
        if near is not None:
            e = Xy2Error(f"the layer breaks the back-reflection keep-out: {near}")
            e.refusal = "BR_RULE"
            raise e
        st = self.status()
        start = self.park() if st["flags"] & FL_BUSY else (st["x"], st["y"])
        blob, info = self.build_records(layer, start=start)
        bad = self.check(blob)
        if bad is not None:               # the controller's own answer would be NAK LIMIT
            e = Xy2Error(f"the layer breaks the controller's limits: {self.refusal_text(blob, bad)}")
            e.refusal = "LIMIT"
            raise e
        lst = 2 if self.list_no == 1 else 1                        # the list not running: load while the other runs
        # The controller's report names a list by its number and CRC, and layer_report() and start() take a report
        # that names this list as proof that this load ran. It must not read so already: the same layer run before
        # (by the last program run, or two loads back when the load between was refused at its start) would have a
        # list that never started logged as run to its END. Then the other list number is used. That case is only
        # met with nothing running: a running list is the other number, and the report is then that list's.
        old = self.report()
        if old["list"] == lst and old["list_crc"] == zlib.crc32(blob) and not st["flags"] & FL_BUSY:
            lst = 3 - lst
        self.upload(lst, blob)
        self.list_no = lst
        self.last_records = blob
        self.last_start = start
        self.last_n = len(layer)
        self.last_run = run_records(blob, start=start, corr=self.correction)
        lt = layer_time(layer, self.timing)
        lt.update(info)
        lt["t_list_xy2"] = self.last_run["ticks"] * TICK
        lt["t_list"] = max(lt["t_list"], lt["t_list_xy2"])         # the supervisor's timeout: the longer of the two
        return lt

    def start(self) -> None:
        st = self.status()
        if st["flags"] & FL_FAULT:
            raise Xy2Error(f"controller fault {FAULT_NAMES.get(st['fault'], st['fault'])}: reset_fault() first")
        if not st["flags"] & FL_ARMED:
            self.arm()
        self._execute()

    def _execute(self) -> None:
        """EXECUTE for the list loaded last, sent so that the list can't run twice. EXECUTE is the one command that
        is not safe to repeat: sent again after a lost ACK, it found a list shorter than the reply timeout already
        ended and ran it a second time. So it goes out one try at a time, and when no answer comes the controller
        is asked what became of it before another is sent."""
        payload = struct.pack("<B", self.list_no)
        crc = zlib.crc32(self.last_records)
        for _ in range(self.retries + 1):
            try:
                rtype, rp = self._send(EXECUTE, payload, tries=1)
            except NoReply:
                st = self.status()
                if st["flags"] & FL_BUSY and st["list"] == self.list_no:
                    return                                         # the ACK was lost, the list is running
                rep = self.report()
                if rep["list"] == self.list_no and rep["list_crc"] == crc:
                    return                                         # it ran and has ended (load_layer: the report
                continue                                           # can't be an older run's). Else: never arrived
            if rtype != R_NAK:
                return
            code, rule, index = NAK_FMT.unpack_from(rp + bytes(max(0, NAK_FMT.size - len(rp))))
            st = self.status()
            if code == BUSY and st["flags"] & FL_BUSY and st["list"] == self.list_no:
                return
            raise Nak(code, "EXECUTE", rule, index)
        raise NoReply(f"no reply to EXECUTE after {self.retries + 1} tries, and the controller's state says it took "
                      "none of them")

    def busy(self) -> bool:
        return bool(self.status()["flags"] & FL_BUSY)

    def stop(self) -> None:
        self._req(STOP, where="STOP")
        self._refresh()

    def stop_once(self) -> None:
        """STOP, one try (scanctl.stop_list, the stop sequence's first step). No answer is a NoReply at once."""
        self._send(STOP, b"", tries=1)
        self._refresh()

    def head_status(self) -> Dict[str, bool]:
        """The head's status bits, decoded from the status word. Nothing is OK unless the frame is a head's (its
        fixed bits right, its two bytes the same): a missing or unpowered head reads all ones."""
        raw = self.status()["head_status"]
        sh = self.status_shift()
        ok = head_frame_ok(raw, sh)
        w = head_word(raw, sh)
        return {k: ok and bool(w >> b & 1) for k, b in self.status_bits.items()}

    def head_note(self) -> str:
        """The last STATUS frame read, and what is wrong with it if it isn't a head's (for a fault's message)."""
        if not self.st:
            return ""
        return self.frame_note(self.st["head_status"])

    def frame_note(self, raw: int) -> str:
        """A STATUS frame and what the controller's check has against it: not a head's frame, or a head's frame
        with a bit the masks require reading 0."""
        sh = self.status_shift()
        why = head_frame_fault(raw, sh)
        if why is None:
            m = self.status_mask | (self.limits.status_mask_min if self.limits is not None else 0)
            low = [b for b in range(20) if m >> b & 1 and not raw >> b & 1]
            if low:
                why = "a head's frame with required bit" + ("s " if len(low) > 1 else " ") + \
                      ", ".join(str(b) for b in low) + " low (frame bits; the status word's bit 0 is frame bit " \
                      f"{sh})"
        return f"STATUS frame 0x{raw:05X}" + (f": {why}" if why else "")

    def last_error(self) -> int:
        return int(self.st["fault"]) if self.st else 0

    # ------------------------------------------------------------------ for the supervisor's steps (ftctl/scanctl.py)
    def controller(self) -> dict:
        """The controller's permits and latched fault, from a fresh STATUS (interfaces.ScanCard.controller)."""
        st = self.status()
        fl = st["flags"]
        waiting = [k for bit, k in ((FL_O2_OK, "o2"), (FL_VALVE_OPEN, "valve"), (FL_HOST_OK, "host")) if not fl & bit]
        note = []
        if not fl & FL_LIMITS_VALID:
            note.append("no valid limits block in its flash (a new board: write one on the bench)")
        if not fl & FL_LASER_PG:
            note.append("LASER_PG low (the board's laser side has no power)")
        if not fl & FL_HW_ARM:
            note.append("HW_ARM low (the board's own watchdogs)")
        fault = st["fault"]
        if not fl & FL_HEAD_OK:
            note.append("head not OK: " + self.head_note())
        elif fault == F_HEAD_STATUS and st["head_bad_raw"] is not None:
            note.append("the head's status frame reads healthy now; the last one that failed the check was "
                        + self.frame_note(st["head_bad_raw"]))
        if fl & FL_SERVICE:
            note.append("the SERVICE jumper is fitted")
        return dict(permit=bool(fl & FL_PERMIT), waiting=waiting, safety_ok=bool(fl & FL_SAFETY_OK),
                    armed=bool(fl & FL_ARMED), busy=bool(fl & FL_BUSY), limits_valid=bool(fl & FL_LIMITS_VALID),
                    fault=FAULT_NAMES.get(fault, str(fault)) if fault else "",
                    cause=[k for bit, k in PD_KEYS if st["permit_drop"] & bit] if fault == F_PERMIT else [],
                    note="; ".join(note), head_frames=st["head_frames"], head_bad_frames=st["head_bad_frames"],
                    head_last_bad="" if st["head_bad_raw"] is None else self.frame_note(st["head_bad_raw"]))

    def layer_report(self) -> dict:
        """The end-of-list report for the list loaded last (PROTOCOL.md §4.1), with the frames that were planned."""
        rep = self.report()
        planned = self.last_run["ticks"] if self.last_run else 0
        # Mine: the report names the list loaded last. load_layer() saw to it that the report did not read so when
        # the list was loaded, so it does only once the controller has taken an EXECUTE for this load.
        mine = rep["list"] == self.list_no and rep["list_crc"] == zlib.crc32(self.last_records)
        if not mine:                      # the controller's report is of another list: the one loaded last never ran
            return dict(end="NONE", fault="", cause=[], frames=0, planned=planned, gate_frames=0, gate_longest_s=0.0,
                        underruns=0)
        fault = rep["fault"]
        return dict(end=END_NAMES.get(rep["end"], str(rep["end"])),
                    fault=FAULT_NAMES.get(fault, str(fault)) if fault else "",
                    cause=[k for bit, k in PD_KEYS if rep["permit_drop"] & bit], frames=rep["ticks"], planned=planned,
                    gate_frames=rep["gate_frames"], gate_longest_s=rep["gate_longest"] * TICK / CELLS,
                    underruns=rep["underruns"])

    def layer_check(self, layer) -> Optional[str]:
        """What the controller would refuse this layer's list for (None: it would take it): more records than a list
        holds, a point (or a sky-writing run-in or run-out) outside the 16-bit field, or one of its LIST_END rules
        against the limits it reported."""
        try:
            blob, _ = self.build_records(layer)
        except Xy2Error as e:
            return f"FIELD {e}"
        n = len(blob) // REC.size
        if n > MAX_RECORDS:
            return self.too_long_text(n)
        return self.refusal_text(blob, self.check(blob))

    def cut_point(self) -> Optional[Tuple[int, float]]:
        """Where the melting stopped in the list loaded last (ScanCard.cut_point): (m, f), its vectors before m
        melted and vector m to the fraction f of its length; (n, 0.0) if it ran to its END, (0, 0.0) if it never
        ran. From the controller's REPORT (the frames it sent) and this driver's plan of the same list (render, from
        where it started): the last gate-on cell it sent, with the beam a timelag behind the commands. The timelag
        is the sky-writing's (the laser delays are set to it, so that the gate turns on and off where the beam
        reaches each end at the mark speed; process/sky_ends.py). None without sky-writing, whose RTC-style delays
        don't say where the beam was, or if the report can't be read."""
        if not self.last_records or self.sky is None or self.last_start is None:
            return None
        try:
            rep = self.layer_report()
        except Xy2Error:
            return None
        n = self.last_n
        if rep["end"] == "NONE":
            return 0, 0.0
        if rep["end"] == "RUNNING":                    # not stopped yet: where it ends isn't known
            return None
        frames = int(rep["frames"])
        if rep["end"] == "END" and frames >= int(rep["planned"]):
            return n, 0.0
        w = _walk(list(iter_records(self.last_records)), self.last_start)
        if len(w["marks"]) != n:
            return None
        g = _gate_cells(w["wins"], w["ticks"])[:frames]
        on = np.flatnonzero(g)
        if not len(on):
            return 0, 0.0
        i = int(on[-1])
        cell_end = i * CELLS + int(g[i]).bit_length()          # the end of the last gate-on cell, in 0.5 us cells
        tau = (cell_end - self.half_us(self.sky["timelag_s"])) / CELLS   # the beam's place: the command, in frames
        for m, (t0, nt) in enumerate(w["marks"]):
            if tau < t0 + nt:
                return m, (min(max((tau - t0) / nt, 0.0), 1.0) if nt > 0 and tau > t0 else 0.0)
        return n, 0.0

    # ------------------------------------------------------------------ the program's own timing
    SKY_KEYS = ("run_in_s", "run_out_s", "timelag_s")

    def skywriting_error(self, sky) -> Optional[str]:
        """Why a program's sky-writing (its meta["skywriting"]) can't be used, or None. It must be there: without it
        the lists would run on RTC-style delays (the scan timing's laser_on_delay, laser_off_delay and mark_delay),
        which PR 682 found leave the ends of the lines unmelted. It must give exactly run_in_s, run_out_s and
        timelag_s, each a time in seconds above 0. The timelag goes out as both laser delays (LASER_DELAYS, on = off),
        so it must lie inside the laser-on delays the controller's limits block allows (the block it reported, else
        the built-in one). The run-in and the run-out are moves at the mark speed with the gate off: the list rules
        check them (the bed's box) when every layer is checked with them (scanctl.check_program)."""
        if sky is None:
            return ("it carries no sky-writing (no meta['skywriting']), so its lists would run on RTC-style laser "
                    "delays, which leave the ends of the lines unmelted (process/README.md, Dec 31). Make it again "
                    "with process/scan_program.py or process/optics_t3.py, which write it")
        if not isinstance(sky, dict):
            return f"its sky-writing is not a table of times: {sky!r}"
        missing = [k for k in self.SKY_KEYS if k not in sky]
        extra = sorted(set(sky) - set(self.SKY_KEYS))
        if missing or extra:
            return (f"its sky-writing must give exactly {', '.join(self.SKY_KEYS)}; it has {sorted(sky)}"
                    + (f" (no {', '.join(missing)})" if missing else "")
                    + (f" (this driver doesn't know {', '.join(extra)})" if extra else ""))
        for k in self.SKY_KEYS:
            v = sky[k]
            if isinstance(v, bool) or not isinstance(v, (int, float, np.integer, np.floating)) or \
                    not math.isfinite(float(v)) or float(v) <= 0:
                return f"its sky-writing's {k} is {v!r}, not a time in seconds above 0"
        lim = self.limits if self.limits is not None else default_limits(self.cfg, self.dac_full_V)
        lag = self.half_us(float(sky["timelag_s"]))
        if not lim.on_delay_min <= lag <= lim.on_delay_max:
            return (f"its sky-writing's timelag, {float(sky['timelag_s']) * 1e6:g} us, goes out as the laser-on and "
                    f"laser-off delays, and the controller's limits block allows a laser-on delay of "
                    f"{lim.on_delay_min * 0.5:g} to {lim.on_delay_max * 0.5:g} us")
        return None

    def use_program(self, program) -> Optional[str]:
        """The program's sky-writing for every list made after this, in place of whatever this driver was made with
        (PR 682: the programs carry it in their metadata, and the supervisor's own RTC-style delays leave the ends of
        the lines unmelted). Returns why not (skywriting_error), with this driver's own unchanged; the supervisor
        then stops the run before anything moves, heats or arms. Lists made without a program (a bench script
        calling load_layer) use the sky-writing this driver was made with, or none."""
        meta = getattr(program, "meta", None) or {}
        sky = meta.get("skywriting")
        why = self.skywriting_error(sky)
        if why is not None:
            return why
        self.sky = {k: float(sky[k]) for k in self.SKY_KEYS}
        return None

    @staticmethod
    def too_long_text(n: int) -> str:
        return f"TOO_LONG for a list: {n} records, and a list holds {MAX_RECORDS}"

    def refusal_text(self, blob: bytes, bad: Optional[Tuple[int, int]]) -> Optional[str]:
        if bad is None:
            return None
        rule = RULE_NAMES.get(bad[0], bad[0])
        lim, bed = self.limits, self.bed
        gate = ""
        if lim is not None and isinstance(bed, int) and 0 <= bed < len(lim.beds):
            gate = (f": bed {lim.beds[bed]['name']!r} may hold the gate on for {lim.beds[bed]['gate_on_max'] * TICK * 1e3:.1f} ms, "
                    f"and the limits block gives the board's own time limit as {lim.board_gate_max * TICK * 1e3:.1f} ms "
                    f"(measured with JP2 as fitted, or the shortest it could be with JP2 open)")
        if bad[0] in (R_BED, R_GATE_BOARD):                         # these two name a bed, not a record
            return f"{rule} for bed {bad[1]}" + (gate if bad[0] == R_GATE_BOARD else "")
        op = OP_NAMES.get(REC.unpack_from(blob, REC.size * bad[1])[0], "?") if bad[1] * REC.size < len(blob) else "?"
        return f"{rule} at record {bad[1]} ({op})" + (gate if bad[0] == R_GATE_LONG else "")

    def list_time(self) -> Optional[float]:
        st = self.status()
        return None if st["flags"] & FL_BUSY else st["ticks"] * TICK

    def trace(self) -> Optional[dict]:
        tr = getattr(self.link, "last_trace", None)               # the fake device draws one; the Pico doesn't
        return tr() if callable(tr) else None

    def checkin(self) -> None:
        if self.beat is not None:
            self.beat.checkin(armed=bool(self.st and self.st["flags"] & FL_ARMED))

    def _beat_must_be_ours(self) -> None:
        """Before this program's first feed, the board must report no host beat (IN4, its permit P2). If it reports
        one, something else is making it (the bring-up kit's bench beat left on J4, a shorted input, another
        program's feeder still running): P2 would then hold with this program hung, which is the case the beat is
        for. A lease left by a run that ended a moment ago is given beat_quiet_s to run out."""
        deadline = time.monotonic() + self.beat_quiet_s
        while self.status()["flags"] & FL_HOST_OK:
            if time.monotonic() >= deadline:
                raise Xy2Error("the scan board reports a host beat on IN4 that this program is not sending (it has "
                               f"not fed its beat Pico yet, and waited {self.beat_quiet_s:.1f} s): something else "
                               "is driving IN4, such as the bring-up kit's bench beat or a wiring fault. The board's "
                               "host permit would hold with this program stopped")
            time.sleep(0.05)

    def close(self) -> None:
        self._stop_heartbeat()
        if self.beat is not None:
            self.beat.stop()
        if self.link is not None:
            try:
                self.disarm()
            except Xy2Error:
                pass
            self.link.close()


# ---------------------------------------------------------------------------------------------------- fake device
class FakeXy2Device:
    """The controller's firmware in Python, behind a serial-port-like object (write, read, close).

    It decodes COBS packets, drops damaged ones (rx_errors), keeps two lists, the correction table and the limits
    block ("flash"), refuses what the firmware refuses (PROTOCOL.md NAK codes and §3.2's rules) and runs a list with
    render. The board's inputs are attributes (safety_ok, permit, host_ok, o2_ok, valve_open, service, laser_pg,
    hw_arm, head_raw); set them with set_inputs() so a drop while armed acts as the firmware's poll would. Time comes
    from `clock` (seconds; time.monotonic by default, or a test's own), or, with ticks_per_status, advances a fixed
    number of frames per STATUS request so tests are deterministic. The host watchdog trips when a packet arrives
    later than host_timeout_ms after the previous one while armed or busy, which is when the firmware's timer would.
    `flash`: the limits block's bytes (default: default_limits()); None or invalid = a new board (defaults, no ARM).
    """

    def __init__(self, clock=time.monotonic, ticks_per_status: Optional[int] = None, max_records: int = MAX_RECORDS,
                 flash: Optional[bytes] = b"default"):
        self.clock = clock
        self.ticks_per_status = ticks_per_status
        self.max_records = max_records
        self.rx = bytearray()
        self.tx = bytearray()
        self.cfg = dict(host_timeout_ms=250, offset_binary=1, swap_xy=0, flip_x=0, flip_y=0, status_mask=0,
                        parity_data_only=0, bed=0)
        self.flash = default_limits().pack() if flash == b"default" else flash
        self._load_limits()
        self.lists: Dict[int, Optional[bytes]] = {1: None, 2: None}
        self.list_crc = {1: 0, 2: 0}
        self.list_bed = {1: 0, 2: 0}
        self.building: Dict[int, dict] = {}
        self.corr: Optional[CorrectionTable] = None
        self.corr_enabled = False
        self.corr_build = None
        self.corr_mem = bytearray(4 * 65 * 65)                     # the table's memory, as the C core's: a new load is
        self.armed = False                                         # written over the old one, and nothing clears it
        self.fault = 0
        # the board's inputs (all OK, jumper out)
        self.safety_ok = True
        self.permit = True
        self.host_ok = True
        self.o2_ok = True
        self.valve_open = True
        self.service = False
        self.laser_pg = True
        self.hw_arm = True
        self.head_raw = head_frame()                               # a healthy head: 0xFDFD at the documented place
        self.head_frames = 0                                       # the head's status frames read, and the ones that
        self.head_bad_frames = 0                                   # failed the check; both wrap (firmware 2.0.4)
        self.fw_version = FW_VERSION                               # what PONG reports
        self.head_bad_raw: Optional[int] = None                    # the last frame that failed
        self._head_seen = 0                                        # the device's frames already in the two counts
        self._ticks_passed = 0                                     # with ticks_per_status: the frames STATUS has run
        self.permit_drop = 0
        self.pos = (0, 0)
        self.frames = 0
        self.rx_errors = 0
        self.underruns = 0
        self.last_rx = None
        self.run = None                                            # dict(list, result, frames, t0, elapsed, ...)
        self.done_ticks = 0
        self.rep = dict(list=0, list_crc=0, bed=0, end=0, fault=0, ticks=0, gate_frames=0, gate_cells=0,
                        gate_longest=0, power_max=0, underruns=0, permit_drop=0, records=0, limits_hash=0)
        self.corrupt_next = 0                                      # fault injection: damage the next n packets
        self.drop_replies = 0                                      # fault injection: execute, but don't answer
        self.log: List[Tuple[int, int]] = []
        self.executed: List[dict] = []
        self.boot = clock()

    def _load_limits(self) -> None:
        try:
            self.lim = Limits.unpack(self.flash) if self.flash is not None else None
        except ValueError:
            self.lim = None
        self.lim_valid = self.lim is not None
        if self.lim is None:
            self.lim = default_limits()                            # the built-in defaults: checks run, ARM refused
        self.lim_raw = self.lim.pack()

    # serial-port side
    def write(self, data: bytes) -> None:
        self.rx += data
        while True:
            k = self.rx.find(0)
            if k < 0:
                return
            frame = bytes(self.rx[:k])
            del self.rx[:k + 1]
            if frame:
                self._frame(frame)

    def read(self, n: int) -> bytes:
        out = bytes(self.tx[:n])
        del self.tx[:n]
        return out

    def close(self) -> None:
        pass

    def last_trace(self) -> Optional[dict]:
        if not self.executed:
            return None
        e = self.executed[-1]
        r = run_records(e["blob"], start=e["start"], corr=self.corr if self.corr_enabled else None, want_trace=True)
        return r["trace"]

    # test hooks
    def set_safety(self, ok: bool) -> None:
        """The G9SE's X1 through the opto input: low stops a list within a frame and latches INTERLOCK."""
        self.set_inputs(safety_ok=ok)

    def set_inputs(self, **kw) -> None:
        """Change board inputs (safety_ok, permit, host_ok, o2_ok, valve_open, service, laser_pg, hw_arm,
        head_raw) and act on them as the firmware's 1 ms poll would."""
        self._head_count()                                         # the frames so far, with the head as it was
        for k, v in kw.items():
            if not hasattr(self, k):
                raise AttributeError(k)
            setattr(self, k, v)
        self._advance()
        self._poll()
        self._head_count(1)

    def _head_count(self, extra: int = 0) -> None:
        """Count the head's status frames since the last look, each one the frame in hand: one for every 10 us of
        the device's own time (the clock's, or the ticks STATUS has run), and `extra` for the frame the C core's test
        device runs after each packet and each set_inputs(), so the two count alike."""
        ticked = self.ticks_per_status is not None
        now = self._ticks_passed if ticked else int(round((self.clock() - self.boot) / TICK))
        d = max(0, now - self._head_seen) + extra
        self._head_seen = max(now, self._head_seen) + (0 if ticked else extra)
        if not d:
            return
        self.head_frames = (self.head_frames + d) & 0xFFFFFFFF
        if not self._head_ok():
            self.head_bad_frames = (self.head_bad_frames + d) & 0xFFFFFFFF
            self.head_bad_raw = self.head_raw & 0xFFFFF

    def _poll(self) -> None:
        if self.run is None and not self.armed:
            return
        if not self.safety_ok:
            self._abort(F_INTERLOCK)
        elif not self.permit:
            self.permit_drop = ((0 if self.o2_ok else PD_O2) | (0 if self.valve_open else PD_VALVE)
                                | (0 if self.host_ok else PD_HOST))
            if not self.permit_drop:
                self.permit_drop = PD_LATCH
            self._abort(F_PERMIT)
        elif not (self.hw_arm and self.laser_pg):
            self._abort(F_HW)
        elif not self._head_ok():
            self._abort(F_HEAD_STATUS)

    # internals
    def _mask(self) -> int:
        return self.cfg["status_mask"] | self.lim.status_mask_min

    def _head_ok(self) -> bool:
        m = self._mask()
        return head_frame_ok(self.head_raw, self.lim.status_shift) and (self.head_raw & m) == m

    def _reply(self, seq: int, rtype: int, payload: bytes = b"") -> None:
        if self.drop_replies > 0:
            self.drop_replies -= 1
            return
        self.tx += make_packet(rtype, seq, payload)

    def _nak(self, seq: int, code: int, rule: int = 0, index: int = 0) -> None:
        self._reply(seq, R_NAK, NAK_FMT.pack(code, rule, index))

    def _advance(self, ticks: Optional[int] = None) -> None:
        """Move the running list forward to now (or by `ticks`); finish it when its time is up."""
        if self.run is None:
            return
        r = self.run
        if ticks is not None:
            r["elapsed"] += ticks
        elif self.ticks_per_status is None:
            r["elapsed"] = int(round((self.clock() - r["t0"]) / TICK))
        total = r["fr"]["ticks"]
        if r["elapsed"] >= total:
            self._finish(total, 1, 0)

    def _finish(self, frames: int, end: int, fault: int) -> None:
        r = self.run
        frames = min(frames, r["fr"]["ticks"])
        self.frames += frames
        self.done_ticks = frames
        if frames:
            self.pos = (int(r["fr"]["x"][frames - 1]), int(r["fr"]["y"][frames - 1]))
        self.rep = dict(list=r["list"], list_crc=r["crc"], bed=r["bed"], end=end, fault=fault,
                        **report_of(r["fr"], frames), underruns=0, permit_drop=self.permit_drop if fault == F_PERMIT
                        else 0, records=r["nrec"] if end == 1 else 0, limits_hash=self.lim.hash)
        if self.executed and self.executed[-1]["result"] is r["fr"]:
            self.executed[-1].update(frames=frames, end=END_NAMES.get(end, str(end)))   # what it drew (tests)
        self.run = None

    def _abort(self, fault: int) -> None:
        """Gate off and power 0 within a frame, marker low, both lists invalid, hold position; latch the fault."""
        if self.run is not None:
            self._finish(self.run["elapsed"], 2 if fault == F_STOPPED else 3, fault)
        self.lists = {1: None, 2: None}
        self.building = {}
        self.armed = False
        self.fault = self.fault or fault

    def _flags(self) -> int:
        f = 0
        if self.run is not None:
            f |= FL_BUSY
        if self.armed:
            f |= FL_ARMED
        if self.lists[1] is not None:
            f |= FL_LIST1
        if self.lists[2] is not None:
            f |= FL_LIST2
        if self.fault:
            f |= FL_FAULT
        if self.safety_ok:
            f |= FL_SAFETY_OK
        if self.armed and self.safety_ok and not self.fault and self.permit and self.hw_arm:
            f |= FL_GATE_EN
        if self.corr_enabled:
            f |= FL_CORR
        if self._head_ok():
            f |= FL_HEAD_OK
        for ok, bit in ((self.permit, FL_PERMIT), (self.host_ok, FL_HOST_OK), (self.o2_ok, FL_O2_OK),
                        (self.valve_open, FL_VALVE_OPEN), (self.service, FL_SERVICE), (self.laser_pg, FL_LASER_PG),
                        (self.hw_arm, FL_HW_ARM), (self.lim_valid, FL_LIMITS_VALID)):
            if ok:
                f |= bit
        return f

    def _frame(self, frame: bytes) -> None:
        if self.corrupt_next > 0:
            self.corrupt_next -= 1
            frame = bytes([frame[0] ^ 0x5A]) + frame[1:] if len(frame) > 1 else frame
        try:
            ptype, seq, p = parse_packet(frame)
        except ValueError:
            self.rx_errors += 1
            return self._head_count(1)
        if ptype not in COMMANDS:
            self.rx_errors += 1
            return self._head_count(1)
        now = self.clock()
        if (self.armed or self.run is not None) and self.last_rx is not None and \
                (now - self.last_rx) * 1000.0 > self.cfg["host_timeout_ms"]:
            if self.run is not None and self.ticks_per_status is None:
                self.run["elapsed"] = int(round((self.last_rx + self.cfg["host_timeout_ms"] / 1000.0 - self.run["t0"])
                                                / TICK))
            self._advance(0)
            if self.run is not None or self.armed:
                self._abort(F_HOST_TIMEOUT)
        self.last_rx = now
        self.log.append((ptype, seq))
        if ptype == STATUS and self.ticks_per_status:
            self._ticks_passed += self.ticks_per_status
        self._head_count()
        self._advance(self.ticks_per_status if (ptype == STATUS and self.ticks_per_status) else None)
        self._handle(ptype, seq, p)
        self._head_count(1)

    def _handle(self, t: int, seq: int, p: bytes) -> None:
        ack = lambda: self._reply(seq, R_ACK)                     # noqa: E731
        busy = self.run is not None
        locked = self.armed or busy                                # FW-15: nothing that moves the beam changes now
        if t == PING:
            self._reply(seq, R_PONG, PONG_FMT.pack(PROTO, self.fw_version, 0xF7C0DE, int((self.clock() - self.boot) * 1000),
                                                   self.lim.hash, self.lim.writes, 0 if self.lim_valid else 1))
        elif t == CONFIG:
            if len(p) != CONFIG_FMT.size:
                return self._nak(seq, BAD_ARG)
            v = CONFIG_FMT.unpack(p)
            if locked:
                return self._nak(seq, ARMED)
            if v[0] != PROTO or not 50 <= v[1] <= 2000 or max(v[2], v[3], v[4], v[5], v[7]) > 1 or v[6] >> 20:
                return self._nak(seq, BAD_ARG)
            if v[8] >= len(self.lim.beds):
                return self._nak(seq, LIMIT, R_BED, v[8])
            self.cfg = dict(zip(("proto", "host_timeout_ms", "offset_binary", "swap_xy", "flip_x", "flip_y",
                                 "status_mask", "parity_data_only", "bed"), v))
            self.lists = {1: None, 2: None}                        # checked against the old settings
            ack()
        elif t == STATUS:
            run = self.run
            x, y = self.pos
            self._reply(seq, R_STATUS, STATUS_FMT.pack(
                self._flags(), self.fault, run["list"] if run else 0, 0, run["elapsed"] if run else self.done_ticks,
                self.head_raw, x, y, self.frames & 0xFFFFFFFF, self.rx_errors & 0xFFFF, self.underruns,
                self.lim.hash, self.permit_drop) + STATUS_HEAD_FMT.pack(
                self.head_frames, self.head_bad_frames, HEAD_NONE if self.head_bad_raw is None else self.head_bad_raw))
        elif t == REPORT:
            r = dict(self.rep)
            if self.run is not None:
                rr = self.run
                r = dict(list=rr["list"], list_crc=rr["crc"], bed=rr["bed"], end=0, fault=0,
                         **report_of(rr["fr"], min(rr["elapsed"], rr["fr"]["ticks"])), underruns=0, permit_drop=0,
                         records=0, limits_hash=self.lim.hash)
            self._reply(seq, R_REPORT, REPORT_FMT.pack(*(r[k] for k in (
                "list", "list_crc", "bed", "end", "fault", "ticks", "gate_frames", "gate_cells", "gate_longest",
                "power_max", "underruns", "permit_drop", "records", "limits_hash"))))
        elif t == LIST_BEGIN:
            if len(p) != 5:                                        # a payload of the wrong length: BAD_ARG, as the
                return self._nak(seq, BAD_ARG)                     # C core answers it (here and below)
            lst, n = struct.unpack("<BI", p)
            if lst not in (1, 2):
                return self._nak(seq, BAD_ARG)
            if n > self.max_records:
                return self._nak(seq, TOO_LONG)
            if busy and self.run["list"] == lst:
                return self._nak(seq, BUSY)
            self.lists[lst] = None
            self.building[lst] = dict(n=n, data=bytearray(n * REC.size), got=0)
            ack()
        elif t == LIST_DATA:
            if len(p) < 5:
                return self._nak(seq, BAD_ARG)
            lst, first = struct.unpack_from("<BI", p)
            b = self.building.get(lst)
            data = p[5:]
            if b is None or len(data) % REC.size or first > b["got"] or first * REC.size + len(data) > len(b["data"]):
                return self._nak(seq, BAD_ARG)
            b["data"][first * REC.size:first * REC.size + len(data)] = data
            b["got"] = max(b["got"], first + len(data) // REC.size)
            ack()
        elif t == LIST_END:
            if len(p) != 9:
                return self._nak(seq, BAD_ARG)
            lst, n, crc = struct.unpack("<BII", p)
            if lst not in (1, 2):
                return self._nak(seq, BAD_ARG)
            b = self.building.pop(lst, None)
            done = self.lists.get(lst)
            if b is None and done is not None and len(done) == n * REC.size and zlib.crc32(done) == crc:
                return ack()                                       # a resend after a lost ACK
            if b is None or n != b["n"] or b["got"] != n or zlib.crc32(bytes(b["data"])) != crc:
                return self._nak(seq, LIST_CRC)
            bad = check_list(bytes(b["data"]), self.lim, self.cfg["bed"])
            if bad is not None:
                return self._nak(seq, LIMIT, *bad)
            self.lists[lst] = bytes(b["data"])
            self.list_crc[lst] = crc
            self.list_bed[lst] = self.cfg["bed"]
            ack()
        elif t == EXECUTE:
            if len(p) != 1:
                return self._nak(seq, BAD_ARG)
            (lst,) = struct.unpack("<B", p)
            if self.fault:
                return self._nak(seq, FAULT)
            if busy:
                return self._nak(seq, BUSY)
            if not self.armed:
                return self._nak(seq, NOT_ARMED)
            if not self.safety_ok:
                return self._nak(seq, INTERLOCK)
            if not self.permit:
                return self._nak(seq, PERMIT)
            if lst not in (1, 2) or self.lists[lst] is None:
                return self._nak(seq, LIST_INVALID)
            fr = render(self.lists[lst], start=self.pos)
            self.run = dict(list=lst, fr=fr, t0=self.clock(), elapsed=0, crc=self.list_crc[lst],
                            bed=self.list_bed[lst], nrec=len(self.lists[lst]) // REC.size)
            self.permit_drop = 0
            self.executed.append(dict(list=lst, blob=self.lists[lst], start=self.pos, result=fr))
            ack()
        elif t == STOP:
            self._advance()
            self._abort(F_STOPPED)
            ack()
        elif t == GOTO:
            if len(p) != 4:
                return self._nak(seq, BAD_ARG)
            if busy:
                return self._nak(seq, BUSY)
            x, y = struct.unpack("<hh", p)
            if self.cfg["bed"] >= len(self.lim.beds):
                return self._nak(seq, LIMIT, R_BED, self.cfg["bed"])
            B = self.lim.beds[self.cfg["bed"]]
            if not (B["x_min"] <= x <= B["x_max"] and B["y_min"] <= y <= B["y_max"]):
                return self._nak(seq, LIMIT, R_BOX, 0)
            self.pos = (x, y)
            ack()
        elif t == ARM:
            if not self.safety_ok:
                return self._nak(seq, INTERLOCK)
            if self.fault:
                return self._nak(seq, FAULT)
            if not self.permit:
                return self._nak(seq, PERMIT)
            if not self._head_ok():
                return self._nak(seq, HEAD)
            if not self.lim_valid:
                return self._nak(seq, LIMITS)
            if not (self.hw_arm and self.laser_pg):
                return self._nak(seq, HW)
            self.armed = True
            ack()
        elif t == DISARM:
            if busy:
                return self._nak(seq, BUSY)                        # STOP a running list; DISARM doesn't run it dark
            self.armed = False
            ack()
        elif t == RESET_FAULT:
            if self.fault == F_INTERLOCK and not self.safety_ok:
                return self._nak(seq, INTERLOCK)
            if self.fault == F_PERMIT and not self.permit:
                return self._nak(seq, PERMIT)
            self.fault = 0
            ack()
        elif t == CORR_BEGIN:
            if locked:
                return self._nak(seq, ARMED)
            if len(p) != 4:
                return self._nak(seq, BAD_ARG)
            n, step = struct.unpack("<HH", p)
            if (n - 1) * step != 65536 or step & (step - 1) or n > 65:
                return self._nak(seq, BAD_ARG)
            self.corr_build = dict(n=n, step=step)
            self.corr = None                                       # the C core builds the new table over the old one:
            self.corr_enabled = False                              # no table is loaded until a CORR_END passes
            ack()
        elif t == CORR_DATA:
            if locked:
                return self._nak(seq, ARMED)
            if len(p) < 4:
                return self._nak(seq, BAD_ARG)
            (first,) = struct.unpack_from("<I", p)
            cb, data = self.corr_build, p[4:]
            if cb is None or len(data) % 4 or 4 * first + len(data) > 4 * cb["n"] ** 2:
                return self._nak(seq, BAD_ARG)
            self.corr_mem[4 * first:4 * first + len(data)] = data
            ack()
        elif t == CORR_END:
            if locked:
                return self._nak(seq, ARMED)
            if len(p) != 5:
                return self._nak(seq, BAD_ARG)
            crc, enable = struct.unpack("<IB", p)
            cb, self.corr_build = self.corr_build, None
            if cb is None and self.corr is not None and zlib.crc32(self.corr.blob()) == crc:
                self.corr_enabled = bool(enable)                   # a resend after a lost ACK
                return ack()
            if cb is None:
                return self._nak(seq, CORR_CRC)
            n = cb["n"]
            mem = bytes(self.corr_mem[:4 * n * n])                 # cells this load did not send keep what they held
            if zlib.crc32(mem) != crc:
                return self._nak(seq, CORR_CRC)
            pairs = np.frombuffer(mem, dtype="<i2").reshape(-1, 2)
            tab = CorrectionTable(pairs[:, 0].reshape(n, n), pairs[:, 1].reshape(n, n), cb["step"])
            m, k = tab.max_abs()
            if m > self.lim.corr_max:
                return self._nak(seq, LIMIT, R_CORR, k)
            self.corr = tab
            self.corr_enabled = bool(enable)
            ack()
        elif t == LIMITS_READ:
            self._reply(seq, R_LIMITS, self.lim_raw)
        elif t == LIMITS_WRITE:
            if not self.service:
                return self._nak(seq, SERVICE)
            if locked:
                return self._nak(seq, ARMED)
            try:
                new = Limits.unpack(p)
            except ValueError:
                return self._nak(seq, BAD_ARG)
            stored = Limits.unpack(self.flash).writes if self.lim_valid else 0
            if new.writes != stored + 1:
                return self._nak(seq, BAD_ARG)
            self.flash = bytes(p)
            self._load_limits()
            self.lists = {1: None, 2: None}
            self.corr = None                                       # it passed the old block's corr_max: unloaded and
            self.corr_enabled = False                              # off, as in the C core (a load in progress stays)
            if self.cfg["bed"] >= len(self.lim.beds):              # the bed CONFIG chose is not in the new block:
                self.cfg["bed"] = 0                                # back to bed 0, as the C core does
            ack()
