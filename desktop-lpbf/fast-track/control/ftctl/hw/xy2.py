"""Our own XY2-100 controller (a Raspberry Pi Pico 2, issue 549) as a ScanCard: the RTC4's interface, from Linux.

The controller speaks XY2-100 to the hurrySCAN 25 on the same DB-25 pins as the RTC4 (xy2-100/README.md §1) and
talks to the Pi over USB CDC (or TCP port 5100 through a W5500) with the packets in xy2-100/PROTOCOL.md. The model is
the RTC4's: the host loads a whole layer as a list of 12-byte records, the controller checks its CRC-32, then runs
it from its own memory on a 10 us frame clock. Nothing is streamed while the laser is on.

What this file has:
- the packet layer (COBS framing, CRC-32 per packet and per list), shared with the fake device;
- XY2-100 frame encoding, for checking the controller's output against a logic-analyzer capture;
- Xy2Scan: the ScanCard. It turns a layer into records by the RTC4's rules (same 16-bit field and K as rtc4.py,
  12-bit power, laser delays in 0.5 us, scanner delays in 10 us ticks, the variable jump delay as JUMP + WAIT), plus
  optional sky-writing (MOVE_ABS run-in and run-out) and a field-correction table (xy2-100/calibration.md);
- run_records: the list rules of PROTOCOL.md §3 in Python, which predicts a list's time and gate-on time and draws
  its trace;
- FakeXy2Device: the firmware's behavior behind a serial-port-like object (two lists, CRC checks, ARM/STOP, the host
  watchdog, SAFETY_OK, fault injection), so the driver and the supervisor can be tested with no hardware.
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

from ..config import Config
from ..scanprog import layer_time, polylines
from .interfaces import ScanCard
from .rtc5 import Rtc5Scan

# ---------------------------------------------------------------------------------------------------- protocol v1
PROTO = 1
TICK = 10e-6                      # one XY2-100 frame
FIELD_MAX16 = 32767
MAX_PAYLOAD = 1024
REC = struct.Struct("<BBHii")     # op, flags, rsv, a, b: 12 bytes
HDR = struct.Struct("<BHH")       # type, seq, len
STATUS_FMT = struct.Struct("<IHBIIIhhIHH")
PONG_FMT = struct.Struct("<HIII")
CONFIG_FMT = struct.Struct("<HBBBBIBB")

PING, CONFIG = 0x01, 0x02
LIST_BEGIN, LIST_DATA, LIST_END, EXECUTE, STOP, GOTO = 0x10, 0x11, 0x12, 0x13, 0x14, 0x15
ARM, DISARM, RESET_FAULT, STATUS = 0x16, 0x17, 0x18, 0x19
CORR_BEGIN, CORR_DATA, CORR_END = 0x1A, 0x1B, 0x1C
R_ACK, R_NAK, R_PONG, R_STATUS = 0x80, 0x81, 0x82, 0x83
COMMANDS = {PING, CONFIG, LIST_BEGIN, LIST_DATA, LIST_END, EXECUTE, STOP, GOTO, ARM, DISARM, RESET_FAULT, STATUS,
            CORR_BEGIN, CORR_DATA, CORR_END}

NAK_NAMES = {1: "BAD_ARG", 2: "LIST_CRC", 3: "LIST_INVALID", 4: "NOT_ARMED", 5: "BUSY", 6: "INTERLOCK", 7: "FAULT",
             8: "CORR_CRC", 9: "TOO_LONG"}
BAD_ARG, LIST_CRC, LIST_INVALID, NOT_ARMED, BUSY, INTERLOCK, FAULT, CORR_CRC, TOO_LONG = range(1, 10)

FAULT_NAMES = {0: "none", 1: "HOST_TIMEOUT", 2: "INTERLOCK", 3: "UNDERRUN", 4: "WATCHDOG_RESET", 5: "HEAD_STATUS",
               6: "LIST_ERROR", 7: "STOPPED"}
F_HOST_TIMEOUT, F_INTERLOCK, F_UNDERRUN, F_WATCHDOG_RESET, F_HEAD_STATUS, F_LIST_ERROR, F_STOPPED = range(1, 8)

# STATUS flags
FL_BUSY, FL_ARMED, FL_LIST1, FL_LIST2, FL_FAULT, FL_SAFETY_OK, FL_GATE_EN, FL_CORR, FL_HEAD_OK = (1 << i for i in range(9))
# A 20-bit STATUS frame of all ones or all zeros is a stuck line, never "head OK": the RS-422 receiver's fail-safe and
# the board's isolator (default high) both read high with the head unplugged or unpowered (PROTOCOL.md §2.1).
STUCK = (0x00000, 0xFFFFF)

# list ops
JUMP_ABS, MARK_ABS, MOVE_ABS, JUMP_SPEED, MARK_SPEED, SCANNER_DELAYS, LASER_DELAYS, POWER, DIGITAL_OUT, WAIT, NOP, END = \
    range(1, 13)
OP_NAMES = {1: "JUMP_ABS", 2: "MARK_ABS", 3: "MOVE_ABS", 4: "JUMP_SPEED", 5: "MARK_SPEED", 6: "SCANNER_DELAYS",
            7: "LASER_DELAYS", 8: "POWER", 9: "DIGITAL_OUT", 10: "WAIT", 11: "NOP", 12: "END"}
MAX_RECORDS = 16384               # per list: 192 KiB of the RP2350's 520 KiB; firmware/README.md
RECS_PER_PACKET = (MAX_PAYLOAD - 5) // REC.size       # 84


class Xy2Error(RuntimeError):
    pass


class Nak(Xy2Error):
    def __init__(self, code: int, where: str):
        self.code = code
        super().__init__(f"{where}: NAK {NAK_NAMES.get(code, code)}")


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


def q16(bits_per_tick: float) -> int:
    v = int(round(bits_per_tick * 65536))
    if not 0 < v < 2 ** 31:
        raise Xy2Error(f"speed {bits_per_tick:.4g} bits/tick is out of range")
    return v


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


# ---------------------------------------------------------------------------------------------------- correction table
class CorrectionTable:
    """65 x 65 (dx, dy) bits on a 1024-bit grid, index j*n + i (i along X), bilinear in between (PROTOCOL.md §3.1)."""

    def __init__(self, dx: np.ndarray, dy: np.ndarray, step_bits: int = 1024):
        self.dx = np.clip(np.rint(np.asarray(dx, float)), -32768, 32767).astype(np.int16)
        self.dy = np.clip(np.rint(np.asarray(dy, float)), -32768, 32767).astype(np.int16)
        self.n = self.dx.shape[0]
        self.step = int(step_bits)
        if self.dx.shape != (self.n, self.n) or self.dy.shape != self.dx.shape:
            raise ValueError("the table must be square, dx and dy alike")
        if (self.n - 1) * self.step != 65536:
            raise ValueError("the grid must span the 16-bit field")

    @classmethod
    def zero(cls, n: int = 65, step_bits: int = 1024):
        return cls(np.zeros((n, n)), np.zeros((n, n)), step_bits)

    def blob(self) -> bytes:
        pairs = np.empty((self.n * self.n, 2), dtype="<i2")
        pairs[:, 0] = self.dx.ravel()
        pairs[:, 1] = self.dy.ravel()
        return pairs.tobytes()

    def apply(self, x, y):
        """Corrected positions (bits, int, clamped), for scalars or arrays."""
        x = np.asarray(x, float)
        y = np.asarray(y, float)
        fx = (x + 32768.0) / self.step
        fy = (y + 32768.0) / self.step
        i = np.clip(np.floor(fx).astype(int), 0, self.n - 2)
        j = np.clip(np.floor(fy).astype(int), 0, self.n - 2)
        tx, ty = fx - i, fy - j

        def lerp(T):
            T = T.astype(float)
            return (T[j, i] * (1 - tx) * (1 - ty) + T[j, i + 1] * tx * (1 - ty) + T[j + 1, i] * (1 - tx) * ty
                    + T[j + 1, i + 1] * tx * ty)
        xc = np.clip(np.rint(x + lerp(self.dx)), -32768, 32767).astype(int)
        yc = np.clip(np.rint(y + lerp(self.dy)), -32768, 32767).astype(int)
        return xc, yc


# ---------------------------------------------------------------------------------------------------- list rules
def iter_records(blob: bytes) -> Iterable[Tuple[int, int, int, int]]:
    for op, flags, _rsv, a, b in REC.iter_unpack(blob):
        yield op, flags, a, b


def run_records(blob: bytes, start=(0, 0), corr: Optional[CorrectionTable] = None, want_trace: bool = False) -> dict:
    """Run a list by PROTOCOL.md §3's rules on a 10 us clock, as the firmware does. Returns its time in ticks, the
    gate's on-intervals (us from EXECUTE), counts, the end position and, with want_trace, the per-frame trace."""
    jump_v = mark_v = 0.0
    jump_delay = mark_delay = poly_delay = 0
    on_d = off_d = 0
    t = 0
    pos = (int(start[0]), int(start[1]))
    segs = []                      # (t0, n, p0, p1, kind)
    gates = []                     # (on_us, off_us)
    power, marker = [(0, 0)], [(0, 0)]
    n_mark = n_jump = n_move = 0
    run_t0 = None
    recs = list(iter_records(blob))

    def move(p1, v, kind):
        nonlocal t, pos
        L = math.hypot(p1[0] - pos[0], p1[1] - pos[1])
        if L > 0 and v <= 0:
            raise Xy2Error(f"{kind} with no speed set")
        n = int(math.ceil(L / v - 1e-9)) if L > 0 else 0
        if n:
            segs.append((t, n, pos, p1, kind))
        t += n
        pos = p1

    def hold(n, kind="hold"):
        nonlocal t
        if n > 0:
            segs.append((t, n, pos, pos, kind))
            t += n

    for k, (op, _fl, a, b) in enumerate(recs):
        nxt = recs[k + 1][0] if k + 1 < len(recs) else None
        if op == JUMP_ABS:
            move((a, b), jump_v, "jump")
            n_jump += 1
            hold(jump_delay, "jump_delay")
        elif op == MARK_ABS:
            if run_t0 is None:
                run_t0 = t
            move((a, b), mark_v, "mark")
            n_mark += 1
            if nxt == MARK_ABS:
                hold(poly_delay, "polygon_delay")
            else:
                on_us, off_us = run_t0 * 10.0 + on_d * 0.5, t * 10.0 + off_d * 0.5
                if off_us > on_us:
                    gates.append((on_us, off_us))
                run_t0 = None
                hold(mark_delay, "mark_delay")
        elif op == MOVE_ABS:
            move((a, b), mark_v, "move")
            n_move += 1
        elif op == JUMP_SPEED:
            jump_v = a / 65536.0
        elif op == MARK_SPEED:
            mark_v = a / 65536.0
        elif op == SCANNER_DELAYS:
            jump_delay, mark_delay, poly_delay = a, b & 0xFFFF, (b >> 16) & 0xFFFF
        elif op == LASER_DELAYS:
            on_d, off_d = a, b
        elif op == POWER:
            power.append((t, a))
        elif op == DIGITAL_OUT:
            marker.append((t, a & 1))
        elif op == WAIT:
            hold(a, "wait")
        elif op == NOP:
            pass
        elif op == END:
            break
        else:
            raise Xy2Error(f"record {k}: unknown op {op}")
    out = dict(ticks=t, t_list=t * TICK, gates_us=gates, t_laser_on=sum(b - a for a, b in gates) * 1e-6,
               n_mark=n_mark, n_jump=n_jump, n_move=n_move, end=pos, power=power, marker=marker, segments=segs)
    if want_trace:
        x = np.empty(t, float)
        y = np.empty(t, float)
        for t0, n, p0, p1, _kind in segs:
            f = np.arange(1, n + 1) / n
            x[t0:t0 + n] = p0[0] + (p1[0] - p0[0]) * f
            y[t0:t0 + n] = p0[1] + (p1[1] - p0[1]) * f
        x, y = np.rint(x).astype(int), np.rint(y).astype(int)
        gate = np.zeros(t, bool)
        mid = (np.arange(t) + 0.5) * 10.0                    # frame k spans [10k, 10k + 10) us
        for a_us, b_us in gates:
            gate |= (mid >= a_us) & (mid < b_us)
        pw = np.zeros(t, int)
        for t0, code in power:
            pw[t0:] = code
        mk = np.zeros(t, int)
        for t0, bit in marker:
            mk[t0:] = bit
        xc, yc = corr.apply(x, y) if corr is not None else (x, y)
        out["trace"] = dict(t_s=np.arange(1, t + 1) * TICK, x_bits=x, y_bits=y, xc_bits=np.asarray(xc),
                            yc_bits=np.asarray(yc), gate=gate, power=pw, marker=mk)
    return out


# ---------------------------------------------------------------------------------------------------- links
class SerialLink:
    """USB CDC-ACM to the Pico 2 (pyserial). The baud rate is ignored by CDC; the timeout bounds each read."""

    def __init__(self, port: str = "/dev/ttyACM0", timeout_s: float = 0.01):
        import serial                                      # pyserial: only needed on the real machine
        self.s = serial.Serial(port, baudrate=115200, timeout=timeout_s, write_timeout=1.0)
        self.s.reset_input_buffer()

    def write(self, data: bytes) -> None:
        self.s.write(data)

    def read(self, n: int) -> bytes:
        return self.s.read(max(1, min(n, self.s.in_waiting or 1)))

    def close(self) -> None:
        self.s.close()


class TcpLink:
    """The same packets over TCP port 5100 (the optional W5500 on the controller board)."""

    def __init__(self, host: str, port: int = 5100, timeout_s: float = 0.01):
        self.sock = socket.create_connection((host, port), timeout=2.0)
        self.sock.settimeout(timeout_s)
        self.sock.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)

    def write(self, data: bytes) -> None:
        self.sock.sendall(data)

    def read(self, n: int) -> bytes:
        try:
            return self.sock.recv(n)
        except socket.timeout:
            return b""

    def close(self) -> None:
        self.sock.close()


# ---------------------------------------------------------------------------------------------------- the ScanCard
class Xy2Scan(ScanCard):
    """The Pico 2 controller behind the RTC4's interface (hw/interfaces.ScanCard).

    Units match rtc4.py: 16-bit field bits with K16 = K / 16, so a layer gives the same coordinates on either path.
    Power is 12-bit (0.1 W steps at 400 W against the RTC4's 0.4 W), the laser delays 0.5 us, the scanner delays
    10 us ticks. The host applies the lens-axis offsets and the head's swap and signs (Scan config), as for the RTC;
    the correction table is in the field frame after them.
    """

    _xy = Rtc5Scan._xy                    # machine frame (mm) -> field frame (mm): the same offsets, swap and signs
    ticks10 = staticmethod(Rtc5Scan.ticks10)
    half_us = staticmethod(Rtc5Scan.half_us)

    def __init__(self, cfg: Config, timing: dict, link=None, port: str = "/dev/ttyACM0", *,
                 host_timeout_ms: int = 250, offset_binary: bool = True, parity_data_only: bool = False,
                 status_mask: int = 0, gate_active_high: bool = True, status_bits: Optional[Dict[str, int]] = None,
                 skywriting: Optional[dict] = None, correction: Optional[CorrectionTable] = None,
                 heartbeat_hz: float = 20.0, reply_timeout_s: float = 0.25, retries: int = 3):
        self.cfg = cfg
        self.timing = timing
        self.link = link
        self.port = port
        self.K = cfg.scan.K() / 16.0
        self.host_timeout_ms = int(host_timeout_ms)
        self.offset_binary = offset_binary
        self.parity_data_only = parity_data_only
        self.status_mask = int(status_mask)
        self.gate_active_high = gate_active_high
        # SCANLAB's head-status word on the RTC4 (manual p. 82; rtc5.py reads the same low byte): bit 3 PosAck X,
        # 4 PosAck Y, 6 TempOK, 7 PowerOK. The raw XY2-100 STATUS frame's order is settled on the bench (PROTOCOL §6).
        self.status_bits = dict(pos_x=3, pos_y=4, temp=6, power=7) if status_bits is None else dict(status_bits)
        self.sky = skywriting
        self.correction = correction
        self.heartbeat_hz = heartbeat_hz
        self.reply_timeout_s = reply_timeout_s
        self.retries = retries
        self.list_no = 0                  # the list loaded last (1 or 2); 0 = none
        self.seq = 0
        self.rxbuf = bytearray()
        self.lock = threading.RLock()
        self.st = None                    # the last STATUS, as a dict
        self.pong = None
        self.last_records = b""
        self.last_run = None              # run_records of the last list loaded (the prediction)
        self.retried = 0
        self._hb_stop = threading.Event()
        self._hb = None

    # ------------------------------------------------------------------ packets
    def _send(self, ptype: int, payload: bytes = b"") -> Tuple[int, bytes]:
        """One request, one reply; resent on a timeout or a damaged reply (every command here is safe to repeat,
        and EXECUTE's repeat is checked below)."""
        with self.lock:
            last = None
            for attempt in range(self.retries + 1):
                self.seq = (self.seq + 1) & 0xFFFF
                self.link.write(make_packet(ptype, self.seq, payload))
                rep = self._recv(self.seq)
                if rep is not None:
                    return rep
                self.retried += 1
                last = attempt
            raise Xy2Error(f"no reply to 0x{ptype:02x} after {last + 1} tries")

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

    def _req(self, ptype: int, payload: bytes = b"", where: str = "") -> bytes:
        rtype, rp = self._send(ptype, payload)
        if rtype == R_NAK:
            (code,) = struct.unpack_from("<H", rp)
            raise Nak(code, where or f"0x{ptype:02x}")
        return rp

    # ------------------------------------------------------------------ conversions
    def bits(self, xy) -> tuple:
        x, y = self._xy(xy)
        bx, by = int(round(x * self.K)), int(round(y * self.K))
        if abs(bx) > FIELD_MAX16 or abs(by) > FIELD_MAX16:
            raise Xy2Error(f"point {tuple(xy)} mm is outside the 16-bit field (K = {self.K:.1f} bits/mm)")
        return bx, by

    def da(self, P_W: float) -> int:
        V = self.cfg.laser.analog_V(P_W)
        return int(min(max(round(V / 10.0 * 4095), 0), 4095))

    def speed(self, v_mm_s: float) -> int:
        return q16(v_mm_s * self.K * TICK)

    # ------------------------------------------------------------------ controller commands
    def ping(self) -> dict:
        rp = self._req(PING, where="PING")
        proto, fw, build, up = PONG_FMT.unpack_from(rp)
        self.pong = dict(proto=proto, fw_version=fw, build_id=build, uptime_ms=up)
        return self.pong

    def configure(self) -> None:
        self._req(CONFIG, CONFIG_FMT.pack(self.host_timeout_ms, int(self.offset_binary), 0, 0, 0, self.status_mask,
                                          int(self.gate_active_high), int(self.parity_data_only)), "CONFIG")

    def status(self) -> dict:
        rp = self._req(STATUS, where="STATUS")
        f = STATUS_FMT.unpack_from(rp)
        keys = ("flags", "fault", "list", "pos", "ticks", "head_status", "x", "y", "frames", "rx_errors", "underruns")
        self.st = dict(zip(keys, f))
        return self.st

    def arm(self) -> None:
        self._req(ARM, where="ARM")
        self._start_heartbeat()

    def disarm(self) -> None:
        self._req(DISARM, where="DISARM")

    def reset_fault(self) -> None:
        self._req(RESET_FAULT, where="RESET_FAULT")

    def goto(self, xy_mm) -> None:
        """Park the beam (gate off; idle only): the guide-beam checks and the calibration traces."""
        self._req(GOTO, struct.pack("<hh", *self.bits(xy_mm)), "GOTO")

    def load_correction(self, table: CorrectionTable, enable: bool = True) -> None:
        blob = table.blob()
        self._req(CORR_BEGIN, struct.pack("<HH", table.n, table.step), "CORR_BEGIN")
        per = (MAX_PAYLOAD - 4) // 4
        npts = table.n * table.n
        for first in range(0, npts, per):
            self._req(CORR_DATA, struct.pack("<I", first) + blob[4 * first:4 * min(first + per, npts)], "CORR_DATA")
        self._req(CORR_END, struct.pack("<IB", zlib.crc32(blob), int(enable)), "CORR_END")
        self.correction = table

    def upload(self, lst: int, blob: bytes) -> None:
        n = len(blob) // REC.size
        if n > MAX_RECORDS:
            raise Xy2Error(f"{n} records > {MAX_RECORDS} a list")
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
                self.status()
            except Xy2Error:
                pass                      # the next one retries; the controller's own watchdog covers a dead link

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

    def build_records(self, layer) -> Tuple[bytes, dict]:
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
        pos = (0, 0)                                               # each list ends at the field center
        n_mark = 0
        for start, run in polylines(layer):
            s = self.bits(start)
            pts = [self.bits(p1) for p1, *_ in run]
            P, v = run[0][1], run[0][2]                            # one power and speed a run (polylines)
            target = s
            if sky:
                target = self._ext(s, self._unit(pts[0], s), v * K * sky.get("run_in_s", 200e-6))
            gap_mm = math.hypot(target[0] - pos[0], target[1] - pos[1]) / K
            if gap_mm > 1e-3:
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
                R.append(rec(MARK_ABS, *p))
                n_mark += 1
            pos = pts[-1]
            if sky:
                prev = pts[-2] if len(pts) > 1 else s
                pos = self._ext(pts[-1], self._unit(prev, pts[-1]), v * K * sky.get("run_out_s", 200e-6))
                R.append(rec(MOVE_ABS, *pos))
        R.append(rec(POWER, 0))
        R.append(rec(JUMP_ABS, 0, 0))
        R.append(rec(WAIT, self.ticks10(tm["jump_delay"])))
        R.append(rec(DIGITAL_OUT, 0))                              # layer marker down
        R.append(rec(END))
        return b"".join(R), dict(n_mark_list=n_mark, n_records=len(R))

    # ------------------------------------------------------------------ ScanCard
    def open(self) -> None:
        if self.link is None:
            self.link = SerialLink(self.port)
        p = self.ping()
        if p["proto"] != PROTO:
            raise Xy2Error(f"controller speaks protocol {p['proto']}, this driver {PROTO}")
        self.configure()
        st = self.status()
        self.boot_fault = st["fault"]                              # e.g. WATCHDOG_RESET from before: logged, cleared
        if st["flags"] & FL_FAULT:
            self.reset_fault()
        if self.correction is not None:
            self.load_correction(self.correction)
        self.status()

    def load_layer(self, layer, laser_cfg=None) -> dict:
        blob, info = self.build_records(layer)
        lst = 2 if self.list_no == 1 else 1                        # the list not running: load while the other runs
        self.upload(lst, blob)
        self.list_no = lst
        self.last_records = blob
        self.last_run = run_records(blob, corr=self.correction)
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
        try:
            self._req(EXECUTE, struct.pack("<B", self.list_no), "EXECUTE")
        except Nak as e:                                           # a lost ACK, then the resend found it running
            st = self.status()
            if not (e.code == BUSY and st["flags"] & FL_BUSY and st["list"] == self.list_no):
                raise

    def busy(self) -> bool:
        return bool(self.status()["flags"] & FL_BUSY)

    def stop(self) -> None:
        self._req(STOP, where="STOP")

    def head_status(self) -> Dict[str, bool]:
        raw = self.status()["head_status"]
        ok = raw not in STUCK          # a stuck or unpowered STATUS line reads all ones (or zeros): nothing is OK
        return {k: ok and bool(raw >> b & 1) for k, b in self.status_bits.items()}

    def last_error(self) -> int:
        return int(self.st["fault"]) if self.st else 0

    def list_time(self) -> Optional[float]:
        st = self.status()
        return None if st["flags"] & FL_BUSY else st["ticks"] * TICK

    def trace(self) -> Optional[dict]:
        tr = getattr(self.link, "last_trace", None)               # the fake device draws one; the Pico doesn't
        return tr() if callable(tr) else None

    def close(self) -> None:
        self._stop_heartbeat()
        if self.link is not None:
            try:
                self.disarm()
            except Xy2Error:
                pass
            self.link.close()


# ---------------------------------------------------------------------------------------------------- fake device
class FakeXy2Device:
    """The controller's firmware in Python, behind a serial-port-like object (write, read, close).

    It decodes COBS packets, drops damaged ones (rx_errors), keeps two lists and the correction table, refuses what
    the firmware refuses (PROTOCOL.md NAK codes) and runs a list with run_records. Time comes from `clock` (seconds;
    time.monotonic by default, or a test's own), or, with ticks_per_status, advances a fixed number of frames per
    STATUS request so tests are deterministic. The host watchdog trips when a packet arrives later than
    host_timeout_ms after the previous one while armed or busy, which is when the firmware's own timer would have.
    """

    def __init__(self, clock=time.monotonic, ticks_per_status: Optional[int] = None, max_records: int = MAX_RECORDS):
        self.clock = clock
        self.ticks_per_status = ticks_per_status
        self.max_records = max_records
        self.rx = bytearray()
        self.tx = bytearray()
        self.cfg = dict(host_timeout_ms=250, offset_binary=1, swap_xy=0, flip_x=0, flip_y=0, status_mask=0,
                        gate_active_high=1, parity_data_only=0)
        self.lists: Dict[int, Optional[bytes]] = {1: None, 2: None}
        self.building: Dict[int, dict] = {}
        self.corr: Optional[CorrectionTable] = None
        self.corr_enabled = False
        self.corr_build = None
        self.armed = False
        self.fault = 0
        self.safety_ok = True
        self.head_raw = 0xD8                                       # PosAck X/Y, TempOK, PowerOK in the low byte
        self.pos = (0, 0)
        self.frames = 0
        self.rx_errors = 0
        self.underruns = 0
        self.last_rx = None
        self.run = None                                            # dict(list, result, t0, elapsed)
        self.done_ticks = 0
        self.corrupt_next = 0                                      # fault injection: damage the next n packets
        self.drop_replies = 0                                      # fault injection: execute, but don't answer
        self.log: List[Tuple[int, int]] = []
        self.executed: List[dict] = []
        self.boot = clock()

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
        self.safety_ok = ok
        if not ok:
            self._advance()
            if self.run is not None or self.armed:
                self._abort(F_INTERLOCK)

    # internals
    def _reply(self, seq: int, rtype: int, payload: bytes = b"") -> None:
        if self.drop_replies > 0:
            self.drop_replies -= 1
            return
        self.tx += make_packet(rtype, seq, payload)

    def _nak(self, seq: int, code: int) -> None:
        self._reply(seq, R_NAK, struct.pack("<H", code))

    def _advance(self, ticks: Optional[int] = None) -> None:
        """Move the running list forward to now (or by `ticks`); finish it when its time is up."""
        if self.run is None:
            return
        r = self.run
        if ticks is not None:
            r["elapsed"] += ticks
        elif self.ticks_per_status is None:
            r["elapsed"] = int(round((self.clock() - r["t0"]) / TICK))
        total = r["result"]["ticks"]
        if r["elapsed"] >= total:
            self.frames += total
            self.done_ticks = total
            self.pos = r["result"]["end"]
            self.run = None

    def _abort(self, fault: int) -> None:
        """Gate off and power 0 within a frame, marker low, both lists invalid, hold position; latch the fault."""
        if self.run is not None:
            self.done_ticks = min(self.run["elapsed"], self.run["result"]["ticks"])
            self.frames += self.done_ticks
            self.run = None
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
        if self.armed and self.safety_ok and not self.fault:
            f |= FL_GATE_EN
        if self.corr_enabled:
            f |= FL_CORR
        m = self.cfg["status_mask"]
        if m == 0 or ((self.head_raw & m) == m and self.head_raw not in STUCK):
            f |= FL_HEAD_OK
        return f

    def _frame(self, frame: bytes) -> None:
        if self.corrupt_next > 0:
            self.corrupt_next -= 1
            frame = bytes([frame[0] ^ 0x5A]) + frame[1:] if len(frame) > 1 else frame
        try:
            ptype, seq, p = parse_packet(frame)
        except ValueError:
            self.rx_errors += 1
            return
        if ptype not in COMMANDS:
            self.rx_errors += 1
            return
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
        self._advance(self.ticks_per_status if (ptype == STATUS and self.ticks_per_status) else None)
        self._handle(ptype, seq, p)

    def _handle(self, t: int, seq: int, p: bytes) -> None:
        ack = lambda: self._reply(seq, R_ACK)                     # noqa: E731
        busy = self.run is not None
        if t == PING:
            self._reply(seq, R_PONG, PONG_FMT.pack(PROTO, 0x00010000, 0xF7C0DE, int((self.clock() - self.boot) * 1000)))
        elif t == CONFIG:
            if len(p) not in (11, 12):
                return self._nak(seq, BAD_ARG)
            v = CONFIG_FMT.unpack(p if len(p) == 12 else p + b"\x00")
            # as the firmware: flags are 0 or 1, the mask fits the 20-bit frame, and the gate is active high (the
            # polarity belongs on the board after the hardware AND, PROTOCOL.md §2.1)
            if not 50 <= v[0] <= 2000 or max(v[1], v[2], v[3], v[4], v[7]) > 1 or v[5] >> 20 or v[6] != 1:
                return self._nak(seq, BAD_ARG)
            self.cfg = dict(zip(("host_timeout_ms", "offset_binary", "swap_xy", "flip_x", "flip_y", "status_mask",
                                 "gate_active_high", "parity_data_only"), v))
            ack()
        elif t == STATUS:
            run = self.run
            x, y = self.pos
            self._reply(seq, R_STATUS, STATUS_FMT.pack(
                self._flags(), self.fault, run["list"] if run else 0, 0, run["elapsed"] if run else self.done_ticks,
                self.head_raw, x, y, self.frames & 0xFFFFFFFF, self.rx_errors & 0xFFFF, self.underruns))
        elif t == LIST_BEGIN:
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
            lst, first = struct.unpack_from("<BI", p)
            b = self.building.get(lst)
            data = p[5:]
            if b is None or len(data) % REC.size or first > b["got"] or first * REC.size + len(data) > len(b["data"]):
                return self._nak(seq, BAD_ARG)
            b["data"][first * REC.size:first * REC.size + len(data)] = data
            b["got"] = max(b["got"], first + len(data) // REC.size)
            ack()
        elif t == LIST_END:
            lst, n, crc = struct.unpack("<BII", p)
            b = self.building.pop(lst, None)
            done = self.lists.get(lst)
            if b is None and done is not None and len(done) == n * REC.size and zlib.crc32(done) == crc:
                return ack()                                       # a resend after a lost ACK
            if b is None or n != b["n"] or b["got"] != n or zlib.crc32(bytes(b["data"])) != crc:
                return self._nak(seq, LIST_CRC)
            self.lists[lst] = bytes(b["data"])
            ack()
        elif t == EXECUTE:
            (lst,) = struct.unpack("<B", p)
            if self.fault:
                return self._nak(seq, FAULT)
            if busy:
                return self._nak(seq, BUSY)
            if not self.armed:
                return self._nak(seq, NOT_ARMED)
            if lst not in (1, 2) or self.lists[lst] is None:
                return self._nak(seq, LIST_INVALID)
            try:
                res = run_records(self.lists[lst], start=self.pos)
            except Xy2Error:
                self._abort(F_LIST_ERROR)
                return self._nak(seq, LIST_INVALID)
            self.run = dict(list=lst, result=res, t0=self.clock(), elapsed=0)
            self.executed.append(dict(list=lst, blob=self.lists[lst], start=self.pos, result=res))
            ack()
        elif t == STOP:
            self._advance()
            self._abort(F_STOPPED)
            ack()
        elif t == GOTO:
            if busy:
                return self._nak(seq, BUSY)
            self.pos = struct.unpack("<hh", p)
            ack()
        elif t == ARM:
            if not self.safety_ok:
                return self._nak(seq, INTERLOCK)
            if self.fault:
                return self._nak(seq, FAULT)
            self.armed = True
            ack()
        elif t == DISARM:
            self.armed = False
            ack()
        elif t == RESET_FAULT:
            if self.fault == F_INTERLOCK and not self.safety_ok:
                return self._nak(seq, INTERLOCK)
            self.fault = 0
            ack()
        elif t == CORR_BEGIN:
            n, step = struct.unpack("<HH", p)
            if (n - 1) * step != 65536:
                return self._nak(seq, BAD_ARG)
            self.corr_build = dict(n=n, step=step, data=bytearray(4 * n * n))
            self.corr_enabled = False
            ack()
        elif t == CORR_DATA:
            (first,) = struct.unpack_from("<I", p)
            cb, data = self.corr_build, p[4:]
            if cb is None or len(data) % 4 or 4 * first + len(data) > len(cb["data"]):
                return self._nak(seq, BAD_ARG)
            cb["data"][4 * first:4 * first + len(data)] = data
            ack()
        elif t == CORR_END:
            crc, enable = struct.unpack("<IB", p)
            cb, self.corr_build = self.corr_build, None
            if cb is None and self.corr is not None and zlib.crc32(self.corr.blob()) == crc:
                self.corr_enabled = bool(enable)                   # a resend after a lost ACK
                return ack()
            if cb is None or zlib.crc32(bytes(cb["data"])) != crc:
                return self._nak(seq, CORR_CRC)
            pairs = np.frombuffer(bytes(cb["data"]), dtype="<i2").reshape(-1, 2)
            n = cb["n"]
            self.corr = CorrectionTable(pairs[:, 0].reshape(n, n), pairs[:, 1].reshape(n, n), cb["step"])
            self.corr_enabled = bool(enable)
            ack()
