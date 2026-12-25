"""The firmware core (../core/xy2_core.c) on the host, through ctypes: a device with FakeXy2Device's interface, so the
same driver (ftctl.hw.xy2.Xy2Scan) and the same tests can talk to the C code that will run on the RP2350.

What this can't show: the PIO's timing, USB, flash, the two cores running at once, and the board's one-shots. Those
are the platform's (../pico/) and the bench's (PROTOCOL.md §6). What it does show: every packet, rule, list check and
frame the C core produces, compared with the Python reference (ftctl/hw/xy2.py).
"""
from __future__ import annotations

import ctypes as C
import pathlib
import shutil
import subprocess
import sys
import time
from typing import Optional

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
CONTROL = HERE.parents[2]
if str(CONTROL) not in sys.path:
    sys.path.insert(0, str(CONTROL))

from ftctl.hw import xy2  # noqa: E402


def available() -> bool:
    return shutil.which("cc") is not None and shutil.which("make") is not None


def build() -> C.CDLL:
    out = HERE / "build" / "libxy2core.so"
    srcs = [HERE.parent / "core" / "xy2_core.c", HERE.parent / "core" / "xy2_core.h", HERE / "host_plat.c",
            HERE / "Makefile"]
    # One build at a time: four pytest workers on a fresh checkout each found no library and ran make at once, and
    # some then loaded a file another was still writing. The others wait here and find it built.
    out.parent.mkdir(parents=True, exist_ok=True)
    with open(out.parent / ".lock", "w") as lock:
        try:
            import fcntl
            fcntl.flock(lock, fcntl.LOCK_EX)
        except ImportError:                                    # no fcntl (Windows): as before
            pass
        if not out.exists() or out.stat().st_mtime < max(s.stat().st_mtime for s in srcs):
            subprocess.run(["make", "-s", "-B", "-C", str(HERE)], check=True)
    lib = C.CDLL(str(out))
    P = C.c_void_p
    lib.t_new.restype = P
    lib.t_new.argtypes = [C.c_char_p, C.c_char_p, C.c_int, C.c_uint32]
    lib.t_free.argtypes = [P]
    lib.t_max_frame.restype = C.c_size_t
    lib.t_flash.restype = C.POINTER(C.c_uint8)
    lib.xy2_handle_frame.restype = C.c_size_t
    lib.xy2_handle_frame.argtypes = [P, C.c_char_p, C.c_size_t, C.c_void_p, C.c_size_t, C.c_uint32, C.c_void_p]
    lib.xy2_poll.argtypes = [P, C.c_uint32, C.c_void_p]
    lib.xy2_abort.argtypes = [P, C.c_uint16]
    lib.xy2_next_frame.argtypes = [P, C.c_void_p]
    lib.xy2_underrun.argtypes = [P, C.c_bool]
    lib.t_run.restype = C.c_uint32
    lib.t_run.argtypes = [P, C.c_uint32, C.c_void_p, C.c_uint32]
    lib.t_frame_words.argtypes = [P, C.c_void_p, C.c_void_p]
    for name in ("t_list_valid", "t_building"):
        getattr(lib, name).argtypes = [P, C.c_int]
    lib.t_list_n.argtypes = [P, C.c_int]
    lib.t_list_n.restype = C.c_uint32
    lib.t_list_ptr.argtypes = [P, C.c_int]
    lib.t_list_ptr.restype = C.POINTER(C.c_uint8)
    for name in ("t_armed", "t_fault", "t_run_list", "t_state", "t_corr_enabled"):
        getattr(lib, name).argtypes = [P]
    lib.t_rx_errors.argtypes = [P]
    lib.t_pos.argtypes = [P, C.POINTER(C.c_int32), C.POINTER(C.c_int32)]
    lib.t_cfg.argtypes = [P, C.c_void_p]
    lib.t_check_list.argtypes = [C.c_char_p, C.c_uint32, C.c_char_p, C.c_uint8, C.POINTER(C.c_uint32)]
    lib.t_limits_ok.argtypes = [C.c_char_p]
    lib.xy2_head_frame_ok.restype = C.c_bool
    lib.xy2_head_frame_ok.argtypes = [C.c_uint32, C.c_uint8]
    lib.t_head_rx.restype = None
    lib.t_head_rx.argtypes = [P, C.c_uint32, C.c_uint32]
    lib.xy2_crc32.restype = C.c_uint32
    lib.xy2_crc32.argtypes = [C.c_char_p, C.c_size_t]
    lib.xy2_cobs_encode.restype = C.c_size_t
    lib.xy2_cobs_encode.argtypes = [C.c_char_p, C.c_size_t, C.c_void_p]
    lib.xy2_cobs_decode.restype = C.c_long
    lib.xy2_cobs_decode.argtypes = [C.c_char_p, C.c_size_t, C.c_void_p, C.c_size_t]
    lib.xy2_move_ticks.restype = C.c_uint64
    lib.xy2_move_ticks.argtypes = [C.c_uint64, C.c_int32]
    lib.xy2_frame_bits.restype = C.c_uint32
    lib.xy2_frame_bits.argtypes = [C.c_uint16, C.c_bool]
    lib.xy2_correct.argtypes = [P, C.c_int32, C.c_int32, C.POINTER(C.c_int32), C.POINTER(C.c_int32)]
    lib.xy2_output_words.argtypes = [P, C.c_int16, C.c_int16, C.POINTER(C.c_uint16), C.POINTER(C.c_uint16)]
    return lib


class Inputs(C.Structure):
    _fields_ = [("safety_ok", C.c_bool), ("permit", C.c_bool), ("host_ok", C.c_bool), ("o2_ok", C.c_bool),
                ("valve_open", C.c_bool), ("service", C.c_bool), ("laser_pg", C.c_bool), ("hw_arm", C.c_bool),
                ("head_status", C.c_uint32)]


class Frame(C.Structure):
    _fields_ = [("x", C.c_int16), ("y", C.c_int16), ("xw", C.c_uint16), ("yw", C.c_uint16), ("gate", C.c_uint32),
                ("power", C.c_uint16), ("marker", C.c_uint8), ("in_list", C.c_uint8)]


class Cfg(C.Structure):
    _fields_ = [("host_timeout_ms", C.c_uint16), ("offset_binary", C.c_uint8), ("swap_xy", C.c_uint8),
                ("flip_x", C.c_uint8), ("flip_y", C.c_uint8), ("status_mask", C.c_uint32),
                ("parity_data_only", C.c_uint8), ("bed", C.c_uint8)]


FRAME_DT = np.dtype([("x", "<i2"), ("y", "<i2"), ("xw", "<u2"), ("yw", "<u2"), ("gate", "<u4"), ("power", "<u2"),
                     ("marker", "u1"), ("in_list", "u1")])
_INPUTS = ("safety_ok", "permit", "host_ok", "o2_ok", "valve_open", "service", "laser_pg", "hw_arm")
_LIB: Optional[C.CDLL] = None


def lib() -> C.CDLL:
    global _LIB
    if _LIB is None:
        _LIB = build()
    return _LIB


def check_list(blob: bytes, lim: "xy2.Limits", bed: int = 0):
    """The C core's LIST_END walk: None or (rule, index), as xy2.check_list."""
    L = lib()
    idx = C.c_uint32(0)
    n = len(blob) // xy2.REC.size
    r = L.t_check_list(blob, n, lim.pack(), bed, C.byref(idx))
    if r < 0:
        raise ValueError("limits block not well formed")
    return None if r == 0 else (r, idx.value)


class CoreDevice:
    """The C core behind FakeXy2Device's serial-port interface (write, read, close) and its test hooks.

    Core 1 runs on the calling thread: one frame after each packet (so a request takes effect), ticks_per_status frames
    before each STATUS (as the fake), or, without ticks_per_status, as many frames as the clock says have passed, in
    1 ms slices with core 0's poll between them (as the firmware's 1 ms poll). Every list frame is kept, so a test can
    hold it against render()."""

    def __init__(self, clock=time.monotonic, ticks_per_status: Optional[int] = None, flash: Optional[bytes] = b"default",
                 wd_reset: bool = False):
        self.L = lib()
        self.clock = clock
        self.t0 = clock()
        self.ticks_per_status = ticks_per_status
        defaults = xy2.default_limits().pack()
        fl = defaults if flash == b"default" else flash
        self.c = self.L.t_new(fl, defaults, int(wd_reset), 0)
        self.inp = Inputs(True, True, True, True, True, False, True, True, xy2.head_frame())
        self.tx = bytearray()
        self.rx = bytearray()
        self.out = C.create_string_buffer(self.L.t_max_frame())
        self.frames_run = 0
        self.corrupt_next = 0
        self.drop_replies = 0
        self.executed = []
        self._buf = np.zeros(1 << 16, FRAME_DT)

    def __del__(self):
        try:
            self.L.t_free(self.c)
        except Exception:
            pass

    # serial-port side
    def now_ms(self) -> int:
        return int((self.clock() - self.t0) * 1000) & 0xFFFFFFFF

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

    # core 1
    def run(self, n: int) -> None:
        """n frames of core 1, keeping the list's frames. The head answers each one with the frame in hand."""
        while n > 0:
            k = min(n, 100)
            got = self.L.t_run(self.c, k, self._buf.ctypes.data, len(self._buf))
            if got and self.executed:
                self.executed[-1]["frames"].append(self._buf[:got].copy())
            self.L.t_head_rx(self.c, self.inp.head_status, k)
            self.frames_run += k
            n -= k

    def head_rx(self, frames) -> None:
        """STATUS frames from the head that fall between two polls: core 1 reads each one, and no poll looks at
        them (the poll's frame, head_raw here, stays what it was)."""
        for raw in frames:
            self.L.t_head_rx(self.c, int(raw), 1)

    def _catch_up(self) -> None:
        """Without ticks_per_status: run the frames the clock says have passed, polling every 1 ms of them."""
        if self.ticks_per_status is not None:
            return
        due = int(round((self.clock() - self.t0) / xy2.TICK))
        while self.frames_run < due:
            k = min(100, due - self.frames_run)
            self.run(k)
            ms = int(self.frames_run * xy2.TICK * 1000) & 0xFFFFFFFF
            self.L.xy2_poll(self.c, ms, C.byref(self.inp))

    def _frame(self, frame: bytes) -> None:
        if self.corrupt_next > 0:
            self.corrupt_next -= 1
            frame = bytes([frame[0] ^ 0x5A]) + frame[1:] if len(frame) > 1 else frame
        self._catch_up()
        try:
            ptype = xy2.parse_packet(frame)[0]
        except ValueError:
            ptype = None
        if ptype == xy2.STATUS and self.ticks_per_status:
            self.run(self.ticks_per_status)
        before = self.pos
        n = self.L.xy2_handle_frame(self.c, frame, len(frame), self.out, len(self.out), self.now_ms(),
                                    C.byref(self.inp))
        rep = self.out.raw[:n]
        if ptype == xy2.EXECUTE and n:
            rtype = xy2.parse_packet(rep[:-1])[0]
            if rtype == xy2.R_ACK:
                lst = xy2.parse_packet(frame)[2][0]
                self.executed.append(dict(list=lst, blob=self.lists[lst], start=before, frames=[]))
        self.run(1)
        if n and self.drop_replies > 0:
            self.drop_replies -= 1
            return
        self.tx += rep

    # what tests look at
    @property
    def lists(self) -> dict:
        out = {}
        for i in (1, 2):
            if self.L.t_list_valid(self.c, i - 1):
                n = self.L.t_list_n(self.c, i - 1)
                out[i] = C.string_at(self.L.t_list_ptr(self.c, i - 1), n * xy2.REC.size)
            else:
                out[i] = None
        return out

    @property
    def armed(self) -> bool:
        return bool(self.L.t_armed(self.c))

    @property
    def fault(self) -> int:
        return self.L.t_fault(self.c)

    @property
    def run_list(self) -> int:
        return self.L.t_run_list(self.c)

    @property
    def pos(self):
        x, y = C.c_int32(), C.c_int32()
        self.L.t_pos(self.c, C.byref(x), C.byref(y))
        return (x.value, y.value)

    @property
    def cfg(self) -> dict:
        k = Cfg()
        self.L.t_cfg(self.c, C.byref(k))
        return {f: getattr(k, f) for f, _ in Cfg._fields_}

    @property
    def corr_enabled(self) -> bool:
        return bool(self.L.t_corr_enabled(self.c))

    @property
    def rx_errors(self) -> int:
        return self.L.t_rx_errors(self.c)

    @property
    def flash(self) -> bytes:
        return C.string_at(self.L.t_flash(), xy2.LIMITS_SIZE)

    @property
    def gate_allowed(self) -> int:
        return self.L.t_gate_allowed()

    def list_frames(self, i: int = -1) -> np.ndarray:
        """Every list frame of an execution (default: the last), as a structured array."""
        e = self.executed[i]
        return np.concatenate(e["frames"]) if e["frames"] else np.zeros(0, FRAME_DT)

    def __getattr__(self, name):
        if name in _INPUTS:
            return bool(getattr(self.inp, name))
        if name == "head_raw":
            return self.inp.head_status
        raise AttributeError(name)

    def __setattr__(self, name, value):
        if name in _INPUTS:
            setattr(self.inp, name, bool(value))
        elif name == "head_raw":
            self.inp.head_status = int(value)
        else:
            object.__setattr__(self, name, value)

    def set_inputs(self, **kw) -> None:
        """Change inputs and act on them as the firmware's 1 ms poll would."""
        for k, v in kw.items():
            if k not in _INPUTS and k != "head_raw":
                raise AttributeError(k)
            setattr(self, k, v)
        self.L.xy2_poll(self.c, self.now_ms(), C.byref(self.inp))
        self.run(1)

    def set_safety(self, ok: bool) -> None:
        self.set_inputs(safety_ok=ok)
