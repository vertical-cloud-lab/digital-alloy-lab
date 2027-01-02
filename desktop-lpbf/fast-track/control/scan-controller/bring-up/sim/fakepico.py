"""A fake Pico 2 for running ../pico/main.py under CPython, with no board.

It supplies the MicroPython modules main.py imports (machine, rp2, micropython, time's ticks, select) and records
what the program does to each pin and state machine. The PIO programs are assembled by MicroPython's own assembler
(mp_rp2_asm.py, copied from MicroPython v1.24.1), so the opcodes are the ones the Pico would load; the state machines
themselves don't run here (../tests/test_pio_timing.py runs the opcodes in a cycle-accurate PIO emulator).

Two users:
- ../tests: the stop conditions and the commands, on a clock the test moves by hand;
- ../bringup.py --dry-run: FakePicoLink runs the same command handler in real time behind the serial-link interface,
  so the whole walk-through can be rehearsed with no board.

This is a model of the program's logic, not of the hardware: a fake pin owned by a running state machine reads as
"PIO", with no level.
"""
from __future__ import annotations

import importlib.util
import pathlib
import queue
import sys
import threading
import time as _time
import types

HERE = pathlib.Path(__file__).resolve().parent
MAIN = HERE.parent / "pico" / "main.py"
ASM = HERE / "mp_rp2_asm.py"

# pads after MicroPython has given a pin to SIO or PIO on an RP2350: reset 0x116 with ISO cleared and IE set
PAD_AFTER_INIT = 0x56


class Clock:
    """Milliseconds, moved by hand (tests) or following the wall clock (real=True)."""

    def __init__(self, t: int = 0, real: bool = False):
        self.t = t
        self.real = real
        self.t0 = _time.monotonic()

    def __call__(self) -> int:
        if self.real:
            return int((_time.monotonic() - self.t0) * 1000)
        return self.t

    def advance(self, ms: int) -> None:
        self.t += ms


class FakeHW:
    def __init__(self, clock: Clock):
        self.clock = clock
        self.pins = {}          # gpio -> {"func": "NULL"|"SIO"|"PIO0"|"PIO1", "out": bool, "value": 0/1}
        self.sms = {}           # state machine id -> FakeSM
        self.inputs = {}        # gpio -> level read by Pin.value() on an input
        self.wdt = None
        self.mem = {}
        self.log = []

    def pin(self, n):
        return self.pins.setdefault(n, {"func": "NULL", "out": False, "value": 0})

    def level(self, n):
        """What a plain GPIO pin drives: its value if SIO owns it as an output, "PIO" if a state machine does,
        None if nothing drives it."""
        st = self.pin(n)
        if st["func"] == "SIO":
            return st["value"] if st["out"] else None
        if st["func"].startswith("PIO"):
            return "PIO"
        return None

    def active_sms(self):
        return sorted(i for i, sm in self.sms.items() if sm.is_active)


def _make_modules(hw: FakeHW):
    micropython = types.ModuleType("micropython")
    micropython.const = lambda x: x

    machine = types.ModuleType("machine")

    class Pin:
        IN, OUT, OPEN_DRAIN = 0, 1, 2
        PULL_UP, PULL_DOWN = 1, 2

        def __init__(self, id, mode=None, pull=None, *, value=None):
            self.id = id
            if mode is not None:
                self.init(mode, pull, value=value)

        def init(self, mode, pull=None, *, value=None):
            st = hw.pin(self.id)
            if mode == Pin.OUT:
                if value is not None:              # MicroPython sets the value before the direction and function
                    st["value"] = int(bool(value))
                st["out"] = True
            else:
                st["out"] = False
            st["func"] = "SIO"
            st["pull"] = pull
            hw.log.append((hw.clock(), "pin", self.id, st["out"], st["value"]))

        def value(self, v=None):
            st = hw.pin(self.id)
            if v is None:
                return hw.inputs.get(self.id, 0) if not st["out"] else st["value"]
            st["value"] = int(bool(v))

    class WDT:
        def __init__(self, id=0, timeout=5000):
            hw.wdt = {"timeout": timeout, "fed": hw.clock()}

        def feed(self):
            hw.wdt["fed"] = hw.clock()

    class Mem32:
        def __getitem__(self, a):
            return hw.mem.get(a, PAD_AFTER_INIT)

        def __setitem__(self, a, v):
            hw.mem[a] = v & 0xFFFFFFFF

    class Reset(SystemExit):
        pass

    def reset():
        hw.log.append((hw.clock(), "reset"))
        raise Reset("machine.reset()")

    machine.Pin = Pin
    machine.WDT = WDT
    machine.mem32 = Mem32()
    machine.freq = lambda *a: 150_000_000
    machine.reset = reset
    machine.Reset = Reset

    rp2 = types.ModuleType("rp2")

    class PIO:
        IN_LOW, IN_HIGH, OUT_LOW, OUT_HIGH = 0, 1, 2, 3
        SHIFT_LEFT, SHIFT_RIGHT = 0, 1
        JOIN_NONE, JOIN_TX, JOIN_RX = 0, 1, 2

    rp2.PIO = PIO

    class FakeSM:
        def __init__(self, id, prog=None, freq=-1, **kw):
            self.id = id
            self.is_active = False
            self.prog = None
            hw.sms[id] = self
            if prog is not None:
                self.init(prog, freq, **kw)

        def init(self, prog, freq=-1, *, sideset_base=None, out_base=None, set_base=None, **kw):
            self.prog = prog
            self.freq = freq
            self.fifo = []
            self.execs = []
            self.is_active = False
            self.depth = 8 if (prog[4] >> 30) & 3 else 4      # a joined FIFO is 8 deep
            self.bases = {"sideset": sideset_base.id if sideset_base else None,
                          "out": out_base.id if out_base else None,
                          "set": set_base.id if set_base else None}
            pio = "PIO%d" % (self.id // 4)
            # MicroPython's asm_pio_init_gpio: the init values and directions, then the pin goes to the PIO
            for base, init in ((out_base, prog[5]), (set_base, prog[6]), (sideset_base, prog[7])):
                if base is None or init is None:
                    continue
                for i, v in enumerate(init if isinstance(init, tuple) else (init,)):
                    st = hw.pin(base.id + i)
                    st["func"] = pio
                    st["pio_init"] = v
            hw.log.append((hw.clock(), "sm_init", self.id))

        def active(self, v=None):
            if v is None:
                return self.is_active
            self.is_active = bool(v)
            hw.log.append((hw.clock(), "sm_active", self.id, self.is_active))

        def put(self, w, shift=0):
            if len(self.fifo) >= self.depth:
                raise RuntimeError("put() into a full FIFO: the real Pico would block here")
            self.fifo.append(w)

        def tx_fifo(self):
            return len(self.fifo)

        def exec(self, instr):
            self.execs.append(instr)

        def drain(self, n=1):
            """Test helper: the PIO takes n words."""
            del self.fifo[:n]

    rp2.StateMachine = FakeSM
    sys.modules["micropython"] = micropython          # the assembler imports const from it
    exec(compile(ASM.read_text(), str(ASM), "exec"), rp2.__dict__)

    time_mod = types.ModuleType("time")
    time_mod.ticks_ms = hw.clock
    time_mod.ticks_diff = lambda a, b: a - b
    time_mod.ticks_add = lambda a, d: a + d
    time_mod.sleep_ms = lambda ms: hw.clock.advance(ms) if not hw.clock.real else _time.sleep(ms / 1000)

    select = types.ModuleType("select")
    select.POLLIN = 1
    select.poll = lambda: None

    return {"micropython": micropython, "machine": machine, "rp2": rp2, "time": time_mod, "select": select}


def load_main(clock: Clock | None = None, chip: str = "Raspberry Pi Pico 2 with RP2350"):
    """Import ../pico/main.py against the fake modules. Returns (module, hw)."""
    hw = FakeHW(clock or Clock())
    names = ("micropython", "machine", "rp2", "time", "select")
    saved = {k: sys.modules.get(k) for k in names}
    had_machine_attr = hasattr(sys.implementation, "_machine")
    try:
        mods = _make_modules(hw)
        sys.modules.update(mods)
        sys.implementation._machine = chip
        spec = importlib.util.spec_from_file_location("bringup_pico_main", MAIN)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
    finally:
        for k, v in saved.items():
            if v is None:
                sys.modules.pop(k, None)
            else:
                sys.modules[k] = v
        if not had_machine_attr:
            del sys.implementation._machine
    mod._fake_modules = mods
    return mod, hw


class FakePicoLink:
    """The serial link to a Pico running main.py, but in-process: same handler, real time, real keepalive timeout.
    send() and readline() behave like the serial link's."""

    def __init__(self):
        self.clock = Clock(real=True)
        self.mod, self.hw = load_main(self.clock)
        self.rx = queue.Queue()
        self.tx = queue.Queue()
        self.out = self.mod.Outputs()
        self.b = self.mod.Bringup(self.out, self.clock, self.rx.put)
        self.rx.put("bringup %s ready: all outputs off; waiting for HELLO (dry run: no board)" % self.mod.VERSION)
        self.alive = True
        self.thread = threading.Thread(target=self._loop, daemon=True)
        self.thread.start()

    def _loop(self):
        while self.alive:
            try:
                line = self.tx.get(timeout=0.002)
                self.b.line(line)
            except queue.Empty:
                pass
            self.b.tick()
            for sm in self.hw.sms.values():          # the PIO takes WD_HB leases as time goes by
                if sm.is_active and sm.prog is self.mod.wd_hb and sm.fifo and self.clock() % 8 == 0:
                    sm.drain(1)

    def send(self, line: str) -> None:
        self.tx.put(line)

    def readline(self, timeout: float) -> str | None:
        try:
            return self.rx.get(timeout=timeout)
        except queue.Empty:
            return None

    def close(self) -> None:
        self.alive = False
