"""Python driver for the rp2040js MicroPython harness (run.mjs in this folder).

Typical use:

    import sys; sys.path.insert(0, "/tmp/emu")
    from emu_client import Emu

    with Emu.launch("main.py", extra=["lib.py"], pins=[2, 3], edges="/tmp/out.csv",
                    max_wall_s=120) as emu:
        emu.read_until(r"READY", timeout=30)        # wall-clock timeout, regex on device output
        emu.send_line("PING")
        print(emu.read_until(r"PONG\\r?\\n"))
        print("emulated ns:", emu.time_ns())
        emu.detach(); ...; emu.attach()            # USB unplug / replug
    # leaving the block quits the emulator and flushes the CSV

Everything that is "time" on the device side is emulated time (ns), read with time_ns().
Timeouts passed to read_until()/ctrl() are wall-clock seconds on the host.
"""
from __future__ import annotations

import csv
import json
import os
import re
import socket
import subprocess
import threading
import time
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_RUNNER = os.path.join(HERE, "run.mjs")

__all__ = ["Emu", "EmuError", "read_edges", "intervals"]


class EmuError(RuntimeError):
    pass


def _bytes_regex(pattern):
    """Compile a str/bytes/compiled regex as a bytes regex (str is mapped 1:1 via latin-1)."""
    p, flags = (pattern.pattern, pattern.flags) if hasattr(pattern, "search") else (pattern, 0)
    if isinstance(p, str):
        p, flags = p.encode("latin-1"), flags & ~re.UNICODE
    return re.compile(p, flags)


def _addr(s: str):
    host, _, port = s.rpartition(":")
    return host, int(port)


class Emu:
    """Connection to a running harness: a raw serial byte stream plus a JSON control channel."""

    def __init__(self, serial_addr: str, ctrl_addr: str, proc: subprocess.Popen | None = None,
                 stderr_lines: list | None = None):
        self.proc = proc
        self.stderr_lines = stderr_lines if stderr_lines is not None else []
        self._rx = bytearray()           # unread device output
        self.transcript = bytearray()    # everything the device sent
        self._cv = threading.Condition()
        self._closed = False
        self.events: list[dict] = []     # async events pushed by the harness
        self._replies: dict[int, dict] = {}
        self._ccv = threading.Condition()
        self._next_id = 1
        self.ctrl_sock = socket.create_connection(_addr(ctrl_addr), timeout=30)
        self.ctrl_sock.settimeout(None)
        threading.Thread(target=self._ctrl_reader, daemon=True).start()
        self.serial_sock = None
        if serial_addr:
            self.serial_sock = socket.create_connection(_addr(serial_addr), timeout=30)
            self.serial_sock.settimeout(None)
            self.serial_sock.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
            threading.Thread(target=self._serial_reader, daemon=True).start()

    # ------------------------------------------------------------------ launching
    @classmethod
    def launch(cls, main: str | None = None, extra=(), pins=None, edges: str | None = None,
               edge_detail: bool = False, max_sim_ms: float | None = None,
               max_wall_s: float | None = 600, speed: float | None = None,
               start_paused: bool = False, uf2: str | None = None, fs_image: str | None = None,
               serial_log: str | None = None, transcript: str | None = None,
               events: str | None = None, args=(), runner: str = DEFAULT_RUNNER,
               node: str = "node", stderr_path: str | None = None, ready_timeout: float = 60,
               echo_stderr: bool = False) -> "Emu":
        """Start run.mjs as a subprocess (TCP serial + control on free ports) and connect.

        extra: host paths, optionally "host.py=dest/on/device.py".
        pins: iterable of GPIO numbers to record (default: all, when edges is given).
        """
        cmd = [node, runner, "--sock", "127.0.0.1:0", "--ctrl", "127.0.0.1:0"]
        if main:
            cmd += ["--main", main]
        for e in extra:
            cmd += ["--extra", e]
        if fs_image:
            cmd += ["--fs-image", fs_image]
        if uf2:
            cmd += ["--uf2", uf2]
        if edges:
            cmd += ["--edges", edges]
            if pins is not None:
                cmd += ["--pins", ",".join(str(p) for p in pins)]
            if edge_detail:
                cmd += ["--edge-detail"]
        if max_sim_ms is not None:
            cmd += ["--max-sim-ms", str(max_sim_ms)]
        if max_wall_s is not None:
            cmd += ["--max-wall-s", str(max_wall_s)]
        if speed:
            cmd += ["--speed", str(speed)]
        if start_paused:
            cmd += ["--start-paused"]
        if serial_log:
            cmd += ["--serial-log", serial_log]
        if transcript:
            cmd += ["--transcript", transcript]
        if events:
            cmd += ["--events", events]
        cmd += list(args)
        proc = subprocess.Popen(cmd, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                                stderr=subprocess.PIPE, text=True, bufsize=1)
        lines: list[str] = []
        ready = {}
        got = threading.Event()
        logf = open(stderr_path, "w") if stderr_path else None

        def drain():
            for line in proc.stderr:
                lines.append(line.rstrip("\n"))
                if logf:
                    logf.write(line)
                    logf.flush()
                if echo_stderr:
                    print(line, end="", flush=True)
                if line.startswith("EMU ") and not got.is_set():
                    try:
                        obj = json.loads(line[4:])
                    except ValueError:
                        continue
                    if obj.get("event") == "ready":
                        ready.update(obj)
                        got.set()
            got.set()
            if logf:
                logf.close()

        threading.Thread(target=drain, daemon=True).start()
        if not got.wait(ready_timeout) or not ready:
            proc.kill()
            raise EmuError("harness did not become ready:\n" + "\n".join(lines[-30:]))
        emu = cls(ready.get("serial"), ready["ctrl"], proc=proc, stderr_lines=lines)
        emu.ready_info = ready
        return emu

    # ------------------------------------------------------------------ readers
    def _serial_reader(self):
        try:
            while True:
                d = self.serial_sock.recv(65536)
                if not d:
                    break
                with self._cv:
                    self._rx += d
                    self.transcript += d
                    self._cv.notify_all()
        except OSError:
            pass
        with self._cv:
            self._closed = True
            self._cv.notify_all()

    def _ctrl_reader(self):
        buf = b""
        try:
            while True:
                d = self.ctrl_sock.recv(65536)
                if not d:
                    break
                buf += d
                while b"\n" in buf:
                    line, buf = buf.split(b"\n", 1)
                    if not line.strip():
                        continue
                    msg = json.loads(line)
                    with self._ccv:
                        if "id" in msg and msg.get("id") is not None:
                            self._replies[msg["id"]] = msg
                        else:
                            self.events.append(msg)
                        self._ccv.notify_all()
        except (OSError, ValueError):
            pass
        with self._ccv:
            self._ccv.notify_all()

    # ------------------------------------------------------------------ serial
    def write(self, data: bytes | str):
        if isinstance(data, str):
            data = data.encode()
        self.serial_sock.sendall(data)

    def send_line(self, line: str, eol: str = "\r\n"):
        """Send one line. MicroPython's REPL takes '\\r'; sys.stdin.readline() needs '\\n'."""
        self.write(line + eol)

    def interrupt(self):
        """Ctrl-C (KeyboardInterrupt in the running program)."""
        self.write(b"\x03")

    def soft_reboot(self):
        """Ctrl-D at the REPL (soft reset, re-runs main.py)."""
        self.write(b"\x04")

    def read_available(self) -> bytes:
        with self._cv:
            d = bytes(self._rx)
            self._rx.clear()
        return d

    def read_until(self, pattern, timeout: float = 10.0) -> str:
        """Wait (wall-clock seconds) until regex `pattern` matches the unread device output.

        Consumes and returns everything up to the end of the match (decoded as UTF-8).
        Raises TimeoutError (with the unread text) if it does not appear in time.
        """
        rx = _bytes_regex(pattern)
        deadline = time.monotonic() + timeout
        with self._cv:
            while True:
                m = rx.search(self._rx)
                if m:
                    out = bytes(self._rx[:m.end()])
                    del self._rx[:m.end()]
                    return out.decode("utf-8", "replace")
                left = deadline - time.monotonic()
                if left <= 0 or self._closed:
                    pending = bytes(self._rx).decode("utf-8", "replace")
                    why = "serial closed" if self._closed else f"timeout after {timeout}s"
                    raise TimeoutError(f"{why} waiting for {rx.pattern!r}; unread output:\n{pending}")
                self._cv.wait(min(left, 0.5))

    def expect(self, pattern, timeout: float = 10.0) -> re.Match:
        """Like read_until() but returns the match object (on the consumed text)."""
        text = self.read_until(pattern, timeout)
        return _bytes_regex(pattern).search(text.encode("utf-8"))

    # ------------------------------------------------------------------ raw REPL
    def enter_raw_repl(self, timeout: float = 10.0):
        self.write(b"\r\x03\x03")
        time.sleep(0.05)
        self.read_available()
        self.write(b"\r\x01")
        self.read_until(r"raw REPL; CTRL-B to exit\r\n>", timeout)

    def exec_raw(self, code: str, timeout: float = 10.0):
        """Run code in the raw REPL (must already be entered). Returns (stdout, stderr)."""
        self.write(code.encode() + b"\x04")
        self.read_until(r"OK", timeout)
        out = self.read_until("\x04", timeout)[:-1]
        err = self.read_until("\x04", timeout)[:-1]
        self.read_until(">", timeout)
        return out, err

    def exit_raw_repl(self):
        self.write(b"\x02")

    # ------------------------------------------------------------------ control
    def ctrl(self, cmd: str, timeout: float = 60.0, **kw) -> dict:
        with self._ccv:
            mid = self._next_id
            self._next_id += 1
        self.ctrl_sock.sendall((json.dumps({"id": mid, "cmd": cmd, **kw}) + "\n").encode())
        deadline = time.monotonic() + timeout
        with self._ccv:
            while mid not in self._replies:
                left = deadline - time.monotonic()
                if left <= 0:
                    raise TimeoutError(f"no reply to {cmd} within {timeout}s")
                self._ccv.wait(min(left, 0.5))
            r = self._replies.pop(mid)
        if not r.get("ok"):
            raise EmuError(f"{cmd}: {r.get('error')}")
        return r

    def time_ns(self) -> int:
        """Current emulated time in ns (continuous across chip resets)."""
        return self.ctrl("time")["t_ns"]

    def status(self) -> dict:
        return self.ctrl("time")

    def stats(self) -> dict:
        return self.ctrl("stats")

    def pause(self) -> int:
        return self.ctrl("pause")["t_ns"]

    def resume(self) -> int:
        return self.ctrl("resume")["t_ns"]

    def run_for(self, ns: int, timeout: float = 600.0) -> int:
        """Run exactly `ns` of emulated time from now, then pause. Returns the new time."""
        return self.ctrl("run_for", ns=int(ns), timeout=timeout)["t_ns"]

    def run_until(self, t_ns: int, timeout: float = 600.0) -> int:
        return self.ctrl("run_until", t_ns=int(t_ns), timeout=timeout)["t_ns"]

    def host_read(self, on: bool):
        """False: the host stops reading (device IN transfers are NAKed and its TX backs up)."""
        self.ctrl("host_read", on=bool(on))

    def dtr(self, on: bool, rts: bool | None = None):
        """Host sets/clears DTR (opening/closing the port in a terminal program)."""
        kw = {"on": bool(on)}
        if rts is not None:
            kw["rts"] = bool(rts)
        self.ctrl("dtr", **kw)

    def detach(self):
        """USB unplug: host traffic stops, bus suspends after 3 ms, GPIO24 (VBUS) goes low."""
        self.ctrl("detach")

    def attach(self):
        """USB replug: GPIO24 high, bus reset and full re-enumeration (DTR as last set)."""
        self.ctrl("attach")

    def reset(self):
        """Hard reset of the chip (like the RUN pin / power cycle)."""
        self.ctrl("reset")

    def set_input(self, pin: int, level: int | None):
        """Drive a pin from outside (0/1), or release it (None)."""
        return self.ctrl("set_input", pin=pin, level=level)

    def pins(self) -> dict:
        return self.ctrl("pins")

    def wait_event(self, name: str, timeout: float = 30.0, start: int = 0) -> dict:
        """Wait for an async event (e.g. 'usb_configured', 'chip_reset') at index >= start."""
        deadline = time.monotonic() + timeout
        with self._ccv:
            while True:
                for e in self.events[start:]:
                    if e.get("event") == name:
                        return e
                left = deadline - time.monotonic()
                if left <= 0:
                    raise TimeoutError(f"event {name} not seen within {timeout}s")
                self._ccv.wait(min(left, 0.5))

    def quit(self, timeout: float = 30.0) -> dict | None:
        """Stop the harness (flushes the edge CSV) and return its exit summary."""
        if self.proc is not None and self.proc.poll() is None:
            try:
                self.ctrl("quit", timeout=timeout)
            except (OSError, TimeoutError, EmuError):
                pass
            try:
                self.proc.wait(timeout)
            except subprocess.TimeoutExpired:
                self.proc.kill()
        self.close()
        return self.exit_summary()

    def exit_summary(self) -> dict | None:
        for line in reversed(self.stderr_lines):
            if line.startswith("EMU ") and '"event":"exit"' in line:
                return json.loads(line[4:])
        return None

    def close(self):
        for s in (self.serial_sock, self.ctrl_sock):
            try:
                if s:
                    s.close()
            except OSError:
                pass

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.quit()
        return False


# ---------------------------------------------------------------------- edge helpers
def read_edges(path: str) -> dict[int, list[tuple[int, int]]]:
    """Load an edge CSV into {pin: [(t_ns, level), ...]} (first row per pin = initial level)."""
    out: dict[int, list[tuple[int, int]]] = defaultdict(list)
    with open(path) as fh:
        for row in csv.DictReader(fh):
            out[int(row["pin"])].append((int(row["t_ns"]), int(row["level"])))
    return dict(out)


def intervals(rows, level=None, t_min=None, t_max=None):
    """Times (ns) between successive edges; with level=1, between rising edges (periods)."""
    ts = [t for t, l in rows[1:] if (level is None or l == level)
          and (t_min is None or t >= t_min) and (t_max is None or t <= t_max)]
    return [b - a for a, b in zip(ts, ts[1:])]
