"""The audit's rig (issue 666, audit 7 of 8: controls and software, end to end).

What runs here is the repository's own code, joined the way the machine would join it:

    ftctl's supervisor (PR 556, or PR 510 joined with PR 556)        unchanged, imported from a pinned worktree
      -> ftctl/hw/xy2.py, the host driver, through its own SerialLink  unchanged
        -> a USB port that costs time and can be pulled               this file (FakePort)
          -> the firmware's C core, xy2_core.c (PR 556)               unchanged, compiled into librig.so
            -> the board's gate chain, timed in 0.5 us cells          rig.c, written from design/spec.md sections 3, 3a
      -> ftctl/hw/beat.py, the host-beat feeder                       unchanged, stepped every 0.1 s of simulated time
        -> xy2-100/host-beat/main.py, the spare Pico's program        unchanged (its Beat class), on a 10 ms timer
          -> the board's IN4 (permit P2)                              rig.c
    ftctl/hw/sim.py's plant (gas, heat, stages, safety relay, laser) unchanged; the scan card in it is replaced
    the O2 analyzer's alarm relay -> IN1, the TRACE_SAMPLE coil -> IN2, the safety relay's X1 -> IN3   this file

What it is not: the repository's own test rig (tests/xy2rig.py), which models the board's latch in Python at a 0.1 s
step and the board's timers not at all. Nothing here is imported from the repository's tests, except that
join_pr510() runs tests/pr510_join.py to make the PR 510 + PR 556 copy of ftctl the same way PR 556 documents it.

Simplifications that matter when reading a result: the board's timers are single values passed in (corners are run
as separate cases), there is no analog behavior, the DMA block queue (0.64 ms) and the PIO's sub-frame timing are
left out, and USB is a fixed round-trip time per packet.
"""
from __future__ import annotations

import ctypes
import importlib
import importlib.util
import math
import os
import pathlib
import sys
import time as _time

HERE = pathlib.Path(__file__).resolve().parent
CONTROL = pathlib.Path(os.environ.get("FT_CONTROL", "/tmp/wt/pr556/desktop-lpbf/fast-track/control"))
LIB = pathlib.Path(os.environ.get("FT_RIG_LIB", "/tmp/rigbuild/librig.so"))
CELL = 0.5e-6

# rig.c's numbers
EV = {1: "boot", 2: "wd_reset", 3: "latch_set", 4: "latch_clear", 5: "gate_on", 6: "gate_off", 7: "input",
      8: "fw_fault", 9: "armed", 10: "disarmed", 11: "reset_refused"}
IN = dict(o2=1, valve=2, safety=3, reset=4, service=5, laser_power=6, logic_power=7, usb=8, head=9, core0_hang=10,
          core1_hang=11, jp2_dwell=12)
G = dict(now=1, gate_req_cells=2, gate_final_cells=3, blocked_cells=4, longest=5, last_on=6, resets=7, latch=8,
         latch_clears=9, last_cause=10, dac=11, aout=12, x=13, y=14, armed=15, fault=16, busy=17, hw_arm=18, p2=19,
         gate_final=20, frames=21, gate_edges=22, aout_gate_off_cells=23, flash_writes=24, lim_valid=25,
         peak_dac_gated=26, last_req_on=27, marker=28, booting=29, req_last_off=30)
CAUSE_BITS = {1: "IN1 O2 relay", 2: "IN2 sample valve", 4: "P2 host beat", 8: "P3 gate-on time", 16: "logic power"}

# The board's timers (spec.md section 3 and 3a, simulated ranges). "nom" is used unless a case says otherwise.
TIMERS = dict(
    nom=dict(tw_sync_us=30.0, tw_hb_ms=5.0, tw_p2_ms=250.0, t_dwell_ms=100.0, t_boot_ms=50.0),
    fast=dict(tw_sync_us=30.0, tw_hb_ms=3.3, tw_p2_ms=162.0, t_dwell_ms=75.3, t_boot_ms=50.0),
    slow=dict(tw_sync_us=30.0, tw_hb_ms=6.1, tw_p2_ms=333.0, t_dwell_ms=133.6, t_boot_ms=50.0),
)
DWELL_JP2_MS = dict(nom=430.0, fast=323.6, slow=574.4)


class _Event(ctypes.Structure):
    _fields_ = [("t", ctypes.c_int64), ("kind", ctypes.c_int32), ("a", ctypes.c_int32)]


def load_lib():
    lib = ctypes.CDLL(str(LIB))
    lib.rig_new.restype = ctypes.c_void_p
    lib.rig_new.argtypes = [ctypes.c_double] * 5
    lib.rig_free.argtypes = [ctypes.c_void_p]
    lib.rig_set.argtypes = [ctypes.c_void_p, ctypes.c_int, ctypes.c_int]
    lib.rig_schedule.argtypes = [ctypes.c_void_p, ctypes.c_int64, ctypes.c_int, ctypes.c_int]
    lib.rig_schedule.restype = ctypes.c_int
    lib.rig_beat_edges.argtypes = [ctypes.c_void_p, ctypes.POINTER(ctypes.c_int64), ctypes.c_int]
    lib.rig_beat_edges.restype = ctypes.c_int
    lib.rig_flash_load.argtypes = [ctypes.c_void_p, ctypes.c_char_p]
    lib.rig_flash_read.argtypes = [ctypes.c_void_p, ctypes.c_char_p]
    lib.rig_advance.argtypes = [ctypes.c_void_p, ctypes.c_int64]
    lib.rig_packet.argtypes = [ctypes.c_void_p, ctypes.c_char_p, ctypes.c_size_t, ctypes.c_char_p, ctypes.c_size_t]
    lib.rig_packet.restype = ctypes.c_size_t
    lib.rig_get.argtypes = [ctypes.c_void_p, ctypes.c_int]
    lib.rig_get.restype = ctypes.c_int64
    lib.rig_events.argtypes = [ctypes.c_void_p, ctypes.POINTER(_Event), ctypes.c_int, ctypes.POINTER(ctypes.c_int)]
    lib.rig_events.restype = ctypes.c_int
    lib.rig_check_list.argtypes = [ctypes.c_char_p, ctypes.c_uint32, ctypes.c_char_p, ctypes.c_uint8,
                                   ctypes.POINTER(ctypes.c_uint32)]
    lib.rig_check_list.restype = ctypes.c_int
    return lib


def use_control(path=None):
    """Put a control/ folder (the one holding ftctl/) first on the import path, and forget any ftctl loaded before."""
    global CONTROL
    if path is not None:
        CONTROL = pathlib.Path(path)
    for k in [k for k in sys.modules if k == "ftctl" or k.startswith("ftctl.")]:
        del sys.modules[k]
    sys.path[:] = [p for p in sys.path if not p.endswith("/control")]
    sys.path.insert(0, str(CONTROL))
    return CONTROL


def join_pr510(dest, pr556_control="/tmp/wt/pr556/desktop-lpbf/fast-track/control"):
    """PR 510's ftctl joined with PR 556's, made by PR 556's own tests/pr510_join.py (the only documented join)."""
    spec = importlib.util.spec_from_file_location("pr510_join", pathlib.Path(pr556_control) / "tests" / "pr510_join.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.join(pathlib.Path(dest))


class Board:
    """The scan controller board: PR 556's firmware core inside rig.c's model of the gate chain."""

    def __init__(self, lib, timers="nom", jp2=False, flash=None):
        t = dict(TIMERS[timers] if isinstance(timers, str) else timers)
        if jp2:
            t["t_dwell_ms"] = DWELL_JP2_MS[timers] if isinstance(timers, str) else t["t_dwell_ms"]
        self.timers = t
        self.lib = lib
        self.r = lib.rig_new(t["tw_sync_us"], t["tw_hb_ms"], t["tw_p2_ms"], t["t_dwell_ms"], t["t_boot_ms"])
        if flash is not None:
            lib.rig_flash_load(self.r, bytes(flash))
        self.log = []                     # (t_s, kind, a)
        self.lost = 0
        self.set("logic_power", 1)        # the machine's 24 V is on: the board's own 5 V, and the laser side's supply
        self.set("laser_power", 1)

    def set(self, which, value):
        self.lib.rig_set(self.r, IN[which], int(value))

    def schedule(self, t_s, which, value):
        if self.lib.rig_schedule(self.r, int(round(t_s / CELL)), IN[which], int(value)) != 0:
            raise RuntimeError("rig.c's schedule is full")

    def beat_edges(self, times_s):
        if not times_s:
            return
        arr = (ctypes.c_int64 * len(times_s))(*[int(round(t / CELL)) for t in times_s])
        if self.lib.rig_beat_edges(self.r, arr, len(times_s)) != 0:
            raise RuntimeError("rig.c's edge ring is full")

    def advance(self, t_s):
        self.lib.rig_advance(self.r, int(round(t_s / CELL)))
        self.drain()

    def drain(self):
        buf = (_Event * 4096)()
        lost = ctypes.c_int(0)
        while True:
            n = self.lib.rig_events(self.r, buf, 4096, ctypes.byref(lost))
            self.lost += lost.value
            for i in range(n):
                self.log.append((buf[i].t * CELL, EV.get(buf[i].kind, str(buf[i].kind)), buf[i].a))
            if n < 4096:
                break

    def packet(self, frame: bytes) -> bytes:
        out = ctypes.create_string_buffer(4096)
        n = self.lib.rig_packet(self.r, frame, len(frame), out, 4096)
        return out.raw[:n]

    def get(self, what):
        return self.lib.rig_get(self.r, G[what])

    def now(self):
        return self.get("now") * CELL

    def flash(self) -> bytes:
        buf = ctypes.create_string_buffer(128)
        self.lib.rig_flash_read(self.r, buf)
        return buf.raw

    def events(self, kind=None, since=0.0):
        return [e for e in self.log if (kind is None or e[1] == kind) and e[0] >= since]

    def measures(self):
        g = self.get
        return dict(gate_requested_s=g("gate_req_cells") * CELL, gate_out_s=g("gate_final_cells") * CELL,
                    gate_blocked_s=g("blocked_cells") * CELL, longest_gate_s=g("longest") * CELL,
                    latch_clears=g("latch_clears"), resets=g("resets"), gate_edges=g("gate_edges"),
                    aout_with_gate_off_s=g("aout_gate_off_cells") * CELL, flash_writes=g("flash_writes"),
                    peak_dac_gated=g("peak_dac_gated"), frames=g("frames"))


class FakePort:
    """A pyserial-like port to the scan board's USB CDC, for the driver's own SerialLink(serial_port=...).

    Each packet costs latency_s of simulated time before its reply can be read. A pulled cable makes write() and
    read() raise OSError, as pyserial's SerialException does. A board that restarted (its watchdog) comes back as a
    new USB device, so a port opened before the restart is dead in the same way."""

    def __init__(self, rig, latency_s=0.001):
        self.rig = rig
        self.latency_s = latency_s
        self.rx = bytearray()
        self.due = []                     # (t_ready, bytes)
        self.txbuf = bytearray()
        self.opened_resets = rig.board.get("resets")
        self.opened_plugs = rig.scan_unplugs
        self.closed = False
        self.packets = 0

    def _alive(self):
        if self.closed:
            raise OSError("port is closed")
        if not self.rig.usb_scan:
            self.rig.scan_unplugs = max(self.rig.scan_unplugs, self.opened_plugs + 1)
            raise OSError("[Errno 5] Input/output error (the scan board's cable is out)")
        if self.rig.scan_unplugs != self.opened_plugs:
            # put back, the board is a new USB device: a port opened before it was pulled stays dead
            raise OSError("[Errno 5] Input/output error (the device was unplugged and is a new device now)")
        if self.rig.board.get("resets") != self.opened_resets:
            raise OSError("[Errno 5] Input/output error (the device restarted and re-enumerated)")
        if not self.rig.process_alive:
            raise ProcessKilled()

    @property
    def in_waiting(self):
        self._collect()
        return len(self.rx)

    def _collect(self):
        now = self.rig.clock.now()
        while self.due and self.due[0][0] <= now + 1e-12:
            self.rx += self.due.pop(0)[1]

    def reset_input_buffer(self):
        self.rx.clear()
        self.due.clear()

    def write(self, data: bytes):
        self._alive()
        self.txbuf += data
        while True:
            k = self.txbuf.find(0)
            if k < 0:
                break
            frame = bytes(self.txbuf[:k])
            del self.txbuf[:k + 1]
            if not frame:
                continue
            self.packets += 1
            self.rig.clock.sleep(self.latency_s / 2)           # host to board
            self._alive()
            rep = self.rig.board.packet(frame)
            if rep:
                self.due.append((self.rig.clock.now() + self.latency_s / 2, rep + b"\x00"))
        return len(data)

    def read(self, n=1):
        self._alive()
        self._collect()
        if not self.rx:
            wait = 0.01                                        # the driver opens its port with a 10 ms read timeout
            if self.due:
                wait = min(wait, max(0.0, self.due[0][0] - self.rig.clock.now()))
            self.rig.clock.sleep(max(wait, 1e-5))
            self._alive()
            self._collect()
        out = bytes(self.rx[:n])
        del self.rx[:n]
        return out

    def close(self):
        self.closed = True


def _axis_snap(a):
    """What a dying program's handlers could change on a simulated axis. ftctl's simulated Zaber axis: its move, flags,
    homed and run current. PR 510's screw piston (hw/stepdir.py FakeController, the as-bought set) has no _flags: keep
    every attribute it has (the first as-bought runs failed here, and their kill cases were not kills)."""
    if hasattr(a, "_flags"):
        return ("zaber", (a.move, set(a._flags), a.homed, a.run_current))
    return ("all", {k: (v.copy() if isinstance(v, (set, list, dict)) else v) for k, v in vars(a).items()})


def _axis_restore(a, saved):
    kind, v = saved
    if kind == "zaber":
        a.move, a._flags, a.homed, a.run_current = v
    else:
        for k, x in v.items():
            setattr(a, k, x.copy() if isinstance(x, (set, list, dict)) else x)


class ProcessKilled(BaseException):
    """The control program was killed (kill -9, power cut to the Pi, an out-of-memory kill): nothing in it runs again.
    A BaseException that the rig raises through the supervisor so that no handler in it can run, and catches itself."""


class BeatPico:
    """The spare Pico that makes the host beat: the repository's main.py (its Beat class) on a 10 ms timer, powered
    from the same USB cable its data uses. Falling edges go to the board's IN4."""

    def __init__(self, rig):
        self.rig = rig
        spec = importlib.util.spec_from_file_location("host_beat_main", CONTROL / "xy2-100" / "host-beat" / "main.py")
        self.prog = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(self.prog)
        self.boots = 0
        self.falls = 0
        self.hung = False                # its USB loop hung: the timer still runs, the 2 s watchdog resets it
        self._boot(0.0)

    def _boot(self, t):
        self.beat = self.prog.Beat()
        self.level = 0
        self.next_tick = t + self.prog.HALF_PERIOD_MS / 1000.0
        self.boots += 1

    def advance(self, t):
        """Run the timer up to t; the falling edges it made, as times."""
        out = []
        if not self.rig.usb_beat:
            self.level = 0
            self.next_tick = None
            return out
        if self.next_tick is None:                             # plugged back in: a fresh start, no lease
            self._boot(t)
        hp = self.prog.HALF_PERIOD_MS / 1000.0
        while self.next_tick <= t + 1e-12:
            new = self.beat.tick(int(round(self.next_tick * 1000)))
            if self.level and not new:
                out.append(self.next_tick)
                self.falls += 1
            self.level = new
            self.next_tick += hp
        return out

    def open_port(self):
        if not self.rig.usb_beat:
            raise OSError("no such device (the beat Pico's cable is out)")
        return _BeatPort(self, self.boots)


class _BeatPort:
    def __init__(self, pico, boots):
        self.pico = pico
        self.boots = boots
        self.replies = []

    def _alive(self):
        if not self.pico.rig.usb_beat or self.pico.boots != self.boots:
            raise OSError("[Errno 5] Input/output error (the beat Pico's port is gone)")

    def write(self, data: bytes):
        self._alive()
        now_ms = int(round(self.pico.rig.clock.now() * 1000))
        if not self.pico.hung:
            self.replies += self.pico.beat.chars(data.decode("ascii"), now_ms)

    def readline(self) -> bytes:
        self._alive()
        return (self.replies.pop(0) + "\r\n").encode() if self.replies else b""

    def close(self):
        pass


class _TimeShim:
    """What ftctl.hw.xy2 gets in place of the time module: the simulated clock, so that a reply timeout costs
    simulated time and the board goes on running while the driver waits."""

    def __init__(self, clock):
        self._clock = clock

    def monotonic(self):
        return self._clock.now()

    def sleep(self, dt):
        self._clock.sleep(dt)

    def __getattr__(self, name):
        return getattr(_time, name)


class Rig:
    """One machine: plant, board, beat Pico, analyzer relay, operator. supervisor() makes a new program run on it."""

    def __init__(self, program, out_dir, cfg=None, timers="nom", jp2=False, flash="written", latency_s=0.001,
                 relay_ppm=1500.0, relay_failsafe=True, press_reset=True, beat=True, seed=1, stale_s=2.0,
                 supervisor_cls=None, verbose=False):
        from ftctl.clock import SimClock
        from ftctl.config import Config
        from ftctl.hw import beat as beat_mod
        from ftctl.hw import xy2
        from ftctl.hw.sim import make_sim_machine
        self.xy2 = xy2
        self.beat_mod = beat_mod
        self.cfg = cfg or Config()
        if os.environ.get("AUDIT_NOW_SET") == "1":        # --now-set: FT-1 as bought (PR 510's Config.now_set():
            if not hasattr(self.cfg, "now_set"):          # the screw piston on its Teensy, the used X-LSM150A)
                raise RuntimeError("--now-set needs PR 510's config: use --control /tmp/joined510")
            self.cfg = self.cfg.now_set()
        self.prog = program
        self.out_dir = pathlib.Path(out_dir)
        self.clock = SimClock()
        self.m = make_sim_machine(self.cfg, self.clock, program.timing(), seed=seed)
        self.w = self.m.world
        self.lib = load_lib()
        self.timers = timers
        # a new board has an erased limits sector; "written" is the block the bench step would write for this config
        blk = None if flash == "new" else (flash if isinstance(flash, (bytes, bytearray)) else self.bench_limits(jp2, timers))
        self.board = Board(self.lib, timers, jp2, blk)
        self.jp2 = jp2
        self.latency_s = latency_s
        self.usb_scan = True
        self.scan_unplugs = 0             # times the scan board's USB went away (each makes it a new device)
        self.usb_beat = True
        self.process_alive = True
        self.loop_hung_until = -1.0
        self.status_thread = False        # the driver's 20 Hz STATUS thread: from the first arm() to close()
        self.t_status = 0.0
        self.t_feed = 0.0
        self.relay_ppm = relay_ppm
        self.relay_failsafe = relay_failsafe
        self.analyzer_power = True
        self.analyzer_frozen = None       # (ppm): its display, output and relay stay where they were
        self.pct_frozen = None
        self.relay_stuck_closed = False   # welded contact, or the input shorted to 24 V
        self.in1_wire_open = False
        self.in2_wire_open = False
        self.in3_wire_open = False
        self.in3_stuck_closed = False
        self.other_beat = False           # something else drives IN4 (a bench generator left connected)
        self.press_reset = press_reset
        self.presses = []
        self.prompts = []
        self.use_beat = beat
        self.stale_s = stale_s
        self.pico = BeatPico(self)
        self.Supervisor = supervisor_cls
        self.scan = self.sup = self.beat = self.port = None
        self.n_runs = 0
        self.timeline = []                # (t, text)
        self.verbose = verbose
        self._hooks = []                  # (predicate, fn, once)
        self.list_log = []                # (t, layer index, piston mm) of every list started
        self.lists_started = 0            # lists the supervisor has started, over every program run on this machine
        self.t_list_start = None
        self.o2_max_scanning = 0.0        # the box's true O2 at its highest while a list was running
        self.p_scan = None                # the piston's position when the last list started: that surface is solid
        self.proud = []                   # (t, mm): the recoater moved with that surface above the blade's plane
        self._rec_prev = None
        self._sub = 0.005
        self.head(True)                   # the head's two 15 V supplies are on and it reports PowerOK, TempOK, PosAck
        plain = self.clock.sleep

        def sleep(dt):
            plain(dt)
            if not self.process_alive and self._in_program:
                raise ProcessKilled()
        self.clock.sleep = sleep
        self._in_program = False
        self._snap = None
        self.outputs_on_death = "hold"    # "hold": the Pi's lines keep their last levels; "drop": they all go low
        xy2.time = _TimeShim(self.clock)
        beat_mod.SerialLink = lambda port, timeout_s=0.2: self.pico.open_port()
        self.clock.on_advance(self._advance)

    def head(self, ok=True, word=None):
        """The scan head's status frame on the XY2-100 STATUS line: its normal word, a word given, or no head at
        all (every bit 1: the line idles high with the head off or unplugged)."""
        xy2 = self.xy2
        if word is not None:
            raw = xy2.head_frame(word)
        else:
            raw = xy2.head_frame() if ok else 0xFFFFF
        self.board.set("head", raw)

    # ------------------------------------------------------------------ the bench step: a limits block
    def bench_limits(self, jp2, timers):
        """The limits block the bench step would write: the driver's default_limits() for this config, with the
        board's gate-on time measured (here: the timer value this case runs with)."""
        xy2 = self.xy2
        t = TIMERS[timers] if isinstance(timers, str) else timers
        dwell_ms = (DWELL_JP2_MS[timers] if isinstance(timers, str) else t["t_dwell_ms"]) if jp2 else t["t_dwell_ms"]
        try:
            lim = xy2.default_limits(self.cfg, board_dwell_s=dwell_ms / 1000.0)
        except TypeError:
            lim = xy2.default_limits(self.cfg)
        return xy2.Limits(**{k: v for k, v in lim.as_dict().items() if k not in ("hash", "writes")}, writes=1).pack()

    # ------------------------------------------------------------------ time
    def note(self, text):
        self.timeline.append((round(self.clock.now(), 4), text))
        if self.verbose:
            print(f"[{self.clock.now():10.3f}] {text}", flush=True)

    def _wires(self):
        w = self.w
        ppm = float(w.o2_reading)
        if self.analyzer_frozen is not None:
            ppm = self.analyzer_frozen
            w.o2_reading = ppm                                 # what the supervisor's analog input reads as well
        if self.pct_frozen is not None:
            w.o2_pct_reading = self.pct_frozen
        relay = self.analyzer_power and ppm < self.relay_ppm
        if not self.relay_failsafe:
            relay = (not self.analyzer_power) or ppm < self.relay_ppm      # a relay that only opens on alarm
        in1 = (relay or self.relay_stuck_closed) and not self.in1_wire_open
        out = self.m.io.out
        coil = out.commanded("TRACE_SAMPLE") if isinstance(out, _StuckDict) else out.get("TRACE_SAMPLE")
        in2 = bool(coil) and not self.in2_wire_open               # IN2 reads the coil's 24 V, not the valve
        in3 = (bool(w.g9se) or self.in3_stuck_closed) and not self.in3_wire_open
        b = self.board
        for name, v in (("o2", in1), ("valve", in2), ("safety", in3)):
            if getattr(self, "_w_" + name, None) != v:
                setattr(self, "_w_" + name, v)
                b.set(name, v)

    def _host(self, t):
        """The host's own threads, which run whatever the supervisor's loop is doing, for as long as the process
        lives: the driver's STATUS thread (20 Hz, one try) and the beat feeder (every 0.1 s)."""
        if not self.process_alive:
            return
        if self.status_thread and t - self.t_status >= 0.05 - 1e-9:
            self.t_status = t
            if not self.usb_scan and self.port is not None:
                self.scan_unplugs = max(self.scan_unplugs, self.port.opened_plugs + 1)
            if self.usb_scan and self.port is not None and not self.port.closed and \
                    self.board.get("resets") == self.port.opened_resets and self.scan_unplugs == self.port.opened_plugs:
                self.scan.seq = (self.scan.seq + 1) & 0xFFFF
                rep = self.board.packet(self.xy2.cobs_encode_packet(self.scan.seq)) if hasattr(self.xy2, "cobs_encode_packet") \
                    else self.board.packet(self.xy2.make_packet(self.xy2.STATUS, self.scan.seq)[:-1])
                if rep:
                    try:
                        rtype, rseq, payload = self.xy2.parse_packet(rep)
                        if rtype != self.xy2.R_NAK:
                            f = self.xy2.STATUS_FMT.unpack_from(payload)
                            keys = ("flags", "fault", "list", "pos", "ticks", "head_status", "x", "y", "frames",
                                    "rx_errors", "underruns", "limits_hash", "permit_drop")
                            st = dict(zip(keys, f))
                            st.update(head_frames=None, head_bad_frames=None, head_bad_raw=None)
                            if self.scan.st:
                                for k in ("head_frames", "head_bad_frames", "head_bad_raw"):
                                    st[k] = self.scan.st.get(k)
                            self.scan.st = st
                    except Exception:                          # noqa: BLE001
                        pass
        if self.beat is not None and self.beat.running and t - self.t_feed >= self.beat.period_s - 1e-9:
            self.t_feed = t
            self.beat.step(t)

    def _advance(self, t0, t1):
        t = t0
        sub = self._sub
        while t < t1 - 1e-12:
            tn = min(t1, (math.floor(t / sub + 1e-9) + 1) * sub)
            self._wires()
            edges = self.pico.advance(tn)
            if self.other_beat:
                edges = [tn]
            if edges:
                self.board.beat_edges(edges)
            self.board.advance(tn)
            self._host(tn)
            t = tn
        if self.board.get("busy") and self.w.o2 > self.o2_max_scanning:
            self.o2_max_scanning = self.w.o2
        ax = self.w.axes
        rec, pis = ax["recoater"].pos, self.piston_mm()
        if self.p_scan is not None and self._rec_prev is not None and abs(rec - self._rec_prev) > 1e-9 and \
                pis > self.p_scan + 0.005:
            if not self.proud or t1 - self.proud[-1][0] > 1.0:
                self.proud.append((round(t1, 2), round(pis - self.p_scan, 3)))
        self._rec_prev = rec
        for h in list(self._hooks):
            pred, fn, once = h
            if pred(self):
                if once:
                    self._hooks.remove(h)
                fn(self)

    def piston_mm(self):
        """Where the platen really is, in mm. ftctl's simulated Zaber piston keeps mm in .pos; PR 510's screw piston
        (hw/stepdir.py FakeController, the as-bought set) keeps pulses in .pos and the platen in .true_um."""
        ax = self.w.axes["piston"]
        return ax.true_um / 1000.0 if hasattr(ax, "true_um") else ax.pos

    def when(self, pred, fn, once=True):
        """Call fn(rig) at the first clock step where pred(rig) is true (a fault injected at a machine state)."""
        self._hooks.append((pred, fn, once))

    def at(self, t, fn):
        self.w.at(t, lambda w: fn(self))

    # ------------------------------------------------------------------ people
    def press(self, hold_s=0.3):
        """A press of the board's RESET (SW2, or the panel button on J9)."""
        t = self.clock.now()
        self.board.schedule(t + 0.001, "reset", 1)
        self.board.schedule(t + 0.001 + hold_s, "reset", 0)
        self.presses.append(t)
        self.note("operator presses the board's RESET")

    def operator(self, kind: str) -> None:
        self.prompts.append((round(self.clock.now(), 3), kind))
        self.note(f"prompt: {kind}")
        if kind == "scan_reset":
            if self.press_reset:
                self.w.at(self.clock.now() + self.w.operator_delay_s, lambda w: self.press())
        elif not kind.startswith("scan_"):
            self.w.operator(kind)                              # the plant's own operator: SAFETY RESET, LASER START, ...

    # ------------------------------------------------------------------ a program run
    def supervisor(self, **kw):
        """A new program run on the same machine: a new port, a new driver object, a new beat feeder, a new
        supervisor (what starting the program again does)."""
        from ftctl.logger import BuildLog
        xy2 = self.xy2
        self.n_runs += 1
        self.process_alive = True
        self.status_thread = False
        if not self.usb_scan:
            port = None
        else:
            self.port = FakePort(self, self.latency_s)
            port = self.port
        link = xy2.SerialLink("/dev/ttyACM0", serial_port=port) if port is not None else _DeadLink(xy2)
        scan_kw = dict(kw.pop("scan_kw", {}))
        self.beat = None
        if self.use_beat:
            self.beat = self.beat_mod.HostBeat(port="/dev/ttyACM1", clock=self.clock.now, threaded=False,
                                               stale_s=self.stale_s)
            scan_kw["beat"] = self.beat
        self.scan = self.m.scan = xy2.Xy2Scan(self.cfg, self.prog.timing(), link=link, heartbeat_hz=0, **scan_kw)
        arm = self.scan.arm

        def armed():
            arm()
            self.status_thread = True      # the driver starts its STATUS thread here (heartbeat_hz=20 on the machine)
            self.t_status = self.clock.now()
        self.scan.arm = armed
        start = self.scan.start

        def started():
            start()
            self.lists_started += 1
            self.t_list_start = self.clock.now()
            self.p_scan = self.piston_mm()
            self.list_log.append((round(self.clock.now(), 2), (self.sup.row or {}).get("layer"),
                                  round(self.p_scan, 3)))
        self.scan.start = started
        close = self.scan.close

        def closed():
            self.status_thread = False
            close()
        self.scan.close = closed
        out = self.out_dir / f"run{self.n_runs}"
        out.mkdir(parents=True, exist_ok=True)
        self.log = BuildLog(out, self.clock)
        cls = self.Supervisor
        if cls is None:
            from ftctl.supervisor import Supervisor as cls
        self.sup = cls(self.m, self.cfg, self.prog, self.log, self.clock, operator=self.operator, **kw)
        return self.sup

    def run(self, layers, **kw):
        sup_kw = kw.pop("sup_kw", {})
        method = kw.pop("method", "run")
        self.supervisor(**sup_kw)
        self._in_program = True
        try:
            self.summary = getattr(self.sup, method)(list(layers), **kw)
            if not self.process_alive:                         # a handler in the dying program swallowed the kill
                raise ProcessKilled()
        except ProcessKilled:
            self.summary = dict(result="killed", t=self.clock.now(), layers_done=len(getattr(self.sup, "rows", []) or []))
            self._restore()
            self.note("the control program is dead")
        finally:
            self._in_program = False
        return self.summary

    def kill_process(self):
        """kill -9, an out-of-memory kill, a Python crash in a thread that takes the interpreter down, or the Pi
        losing power: the program stops between two instructions and runs no handler. Its threads stop with it.
        What the Pi's output lines do then is outputs_on_death: the design does not say (FINDINGS)."""
        self.process_alive = False
        self.status_thread = False
        w = self.w
        self._snap = dict(out=dict(self.m.io.out), emission=w.emission, laser_cfg=set(w.laser_cfg),
                          zones={k: (z.sv, z.running, z.integ) for k, z in w.zones.items()},
                          axes={k: _axis_snap(a) for k, a in w.axes.items()})
        self.t_killed = self.clock.now()
        self.note("the control program is killed")

    def _restore(self):
        """Undo whatever the dying program's handlers did after the kill (none of it happened: no time passed)."""
        s, w = self._snap, self.w
        if s is None:
            return
        self.m.io.out.clear()
        self.m.io.out.update(s["out"])
        if self.outputs_on_death == "drop":
            for k in self.m.io.out:
                self.m.io.out[k] = False
        elif self.outputs_on_death == "watchdog":
            # ftctl/hw/pinode.py's server on the Pi, still running: 5 s after the last request it drops these four and
            # leaves the argon and the valves as they are
            def trip(w):
                for k in ("HEAT_EN", "VIBRATOR", "LEDS", "BLOWER"):
                    if k in self.m.io.out:
                        self.m.io.out[k] = False
                self.note("the Pi I/O node's watchdog drops HEAT_EN, VIBRATOR, LEDS and BLOWER")
            self.w.at(self.t_killed + 5.0, trip)
        w.emission, w.laser_cfg = s["emission"], s["laser_cfg"]
        for k, (sv, running, integ) in s["zones"].items():
            w.zones[k].sv, w.zones[k].running, w.zones[k].integ = sv, running, integ
        for k, saved in s["axes"].items():
            _axis_restore(w.axes[k], saved)
        self._snap = None

    def hang_loop(self, seconds):
        """The supervisor's loop is stuck in one call for this long (a slow disk, a camera that does not answer, a
        blocked log write). Simulated time goes on; the program's threads go on."""
        self.note(f"the supervisor's loop hangs for {seconds:g} s")
        self.clock.sleep(seconds)

    def stick(self, name, value):
        """A valve or relay that no longer follows its coil: the plant sees `value` whatever the program commands."""
        out = self.m.io.out
        if not isinstance(out, _StuckDict):
            out = self.m.io.out = _StuckDict(out)
        out.stuck[name] = value
        self.note(f"{name} is stuck {'open/on' if value else 'shut/off'}")

    def idle(self, seconds):
        """Time passes with no control program running."""
        self.clock.sleep(seconds)

    # ------------------------------------------------------------------ reading the result
    def log_events(self, kind=None, code=None):
        return [e for e in self.log.events if (kind is None or e["kind"] == kind) and (code is None or e["code"] == code)]

    def state(self):
        b = self.board
        return dict(t=round(self.clock.now(), 3), latch=b.get("latch"), armed=b.get("armed"), fault=b.get("fault"),
                    busy=b.get("busy"), hw_arm=b.get("hw_arm"), p2=b.get("p2"), gate=b.get("gate_final"),
                    outputs={k: v for k, v in self.m.io.out.items() if v}, g9se=self.w.g9se, emission=self.w.emission,
                    o2=round(self.w.o2, 1), o2_reading=round(self.w.o2_reading, 1), Tp=round(self.w.Tp, 1))


class _StuckDict(dict):
    """The outputs as the plant sees them: a stuck valve does not follow its coil. commanded() is the coil."""

    def __init__(self, d):
        super().__init__(d)
        self.stuck = {}

    def __getitem__(self, k):
        return self.stuck[k] if k in self.stuck else super().__getitem__(k)

    def get(self, k, default=None):
        return self.stuck[k] if k in self.stuck else super().get(k, default)

    def commanded(self, k):
        return super().get(k)


class _DeadLink:
    def __init__(self, xy2):
        self.xy2 = xy2

    def write(self, data):
        raise self.xy2.Xy2Error("the scan controller's port /dev/ttyACM0 did not open: no such device")

    read = write

    def close(self):
        pass


def load_program(path):
    from ftctl.scanprog import load_npz
    return load_npz(path)
