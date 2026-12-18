"""The UPS on the controls, read over NUT (Network UPS Tools), for the Pi node (issue 490).

The Eaton 5PX G2 drawn for PR 266 (electrical-bom.csv E9-12) has a USB port that is a USB HID power device. NUT's
`usbhid-ups` driver reads it on the Pi, and `upsd` serves it on 127.0.0.1:3493 (setup in control/recovery.md §7.1).
That tells the supervisor the mains are off for nothing. The alternative, Eaton's Industrial Relay Card-MS in the
UPS's slot with a dry contact into the input module (io-list U-01), costs about $760-1,200 (US retailers in a search
snapshot, 2026-12-17) and has no low-battery input left on the module.

The protocol is NUT's network protocol: send `GET VAR <ups> <var>`, read back `VAR <ups> <var> "<value>"`, or
`ERR <reason>` (UNKNOWN-UPS, VAR-NOT-SUPPORTED, DATA-STALE, DRIVER-NOT-CONNECTED). `ups.status` holds space-separated
flags: OL on line, OB on battery, LB low battery, plus CHRG, DISCHRG and others. `battery.runtime` is in seconds.

A UPS that can't be read gives on_battery False and ok False: the Pi node reports UPS_OK False and the supervisor
warns (UPS_LINK). Holding a build for a USB glitch would cost more than it saves, and a power cut the UPS can't
report is the same as having no UPS: the state file written after every layer is what the resume starts from."""
from __future__ import annotations

import math
import socket
import time
from typing import Callable, Optional

PORT = 3493


class NutError(RuntimeError):
    pass


class NutUps:
    def __init__(self, ups: str = "eaton", host: str = "127.0.0.1", port: int = PORT, timeout_s: float = 1.0,
                 min_period_s: float = 1.0, connect: Optional[Callable[[], socket.socket]] = None):
        self.ups, self.host, self.port = ups, host, port
        self.timeout_s, self.min_period_s = timeout_s, min_period_s
        self._connect = connect or (lambda: socket.create_connection((host, port), timeout=timeout_s))
        self._sock = None
        self._buf = b""
        self._t = -math.inf
        self._last = self._lost("not read yet")

    @staticmethod
    def _lost(why: str) -> dict:
        return dict(ok=False, on_battery=False, low_battery=False, runtime_s=math.nan, status=f"error: {why}")

    @classmethod
    def from_spec(cls, spec: str, **kw) -> "NutUps":
        """'eaton', 'eaton@127.0.0.1' or 'eaton@127.0.0.1:3493', as upsc takes it."""
        ups, _, where = spec.partition("@")
        host, _, port = where.partition(":")
        return cls(ups=ups or "eaton", host=host or "127.0.0.1", port=int(port) if port else PORT, **kw)

    def _line(self) -> str:
        while b"\n" not in self._buf:
            chunk = self._sock.recv(4096)
            if not chunk:
                raise ConnectionError("upsd closed the connection")
            self._buf += chunk
            if len(self._buf) > 65536:
                raise NutError("no line end from upsd")
        line, _, self._buf = self._buf.partition(b"\n")
        return line.decode("ascii", "replace").strip()

    def get(self, var: str) -> str:
        if self._sock is None:
            self._sock = self._connect()
            self._buf = b""
        self._sock.sendall(f"GET VAR {self.ups} {var}\n".encode("ascii"))
        line = self._line()
        if line.startswith("ERR"):
            raise NutError(line)
        prefix = f"VAR {self.ups} {var} "
        if not line.startswith(prefix):
            raise NutError(f"unexpected answer to GET VAR {var}: {line[:80]!r}")
        val = line[len(prefix):]
        return val[1:-1] if len(val) >= 2 and val[0] == val[-1] == '"' else val

    def read(self, now: Optional[float] = None) -> dict:
        """dict(ok, on_battery, low_battery, runtime_s, status), read at most once every min_period_s."""
        now = time.monotonic() if now is None else now
        if now - self._t < self.min_period_s:
            return dict(self._last)
        self._t = now
        try:
            status = self.get("ups.status")
            flags = status.split()
            try:
                runtime = float(self.get("battery.runtime"))
            except (NutError, ValueError):
                runtime = math.nan
            self._last = dict(ok=True, on_battery="OB" in flags, low_battery="LB" in flags, runtime_s=runtime,
                              status=status)
        except (OSError, NutError) as e:
            self.close()
            self._last = self._lost(str(e))
        return dict(self._last)

    def close(self) -> None:
        if self._sock is not None:
            try:
                self._sock.sendall(b"LOGOUT\n")
            except OSError:
                pass
            try:
                self._sock.close()
            except OSError:
                pass
        self._sock = None
        self._buf = b""
