"""The host beat for the scan controller board's IN4 (permit P2): a spare Pico on USB makes the edges
(xy2-100/host-beat/main.py), and this module feeds it only while the supervisor's own loop is checking in
(issue 549; the system review of issue 551's board, finding S1).

Why a lease and not a pin toggled from here, or a free-running thread:
- The supervisor's loop stops polling whenever it uploads a layer, so a pin toggled by the loop itself would stop
  there and clear the board's latch in every layer.
- A thread or a PWM that just runs keeps beating when the supervisor hangs, which is the case the permit is for.
- Linux can stall a thread for longer than the board's window (162 to 333 ms after the last edge, simulated).

So the Pico makes the edges from its own timer, on a lease. The supervisor's loop calls checkin() on every poll. A
thread here sends the Pico "F<lease_ms>" every period_s, but only while the last check-in is younger than stale_s.
After the loop stops, the last feed goes out at most stale_s later, the lease runs lease_ms more, and the board's
window closes 162 to 333 ms after the last edge: with the defaults, 2.0 + 0.1 + 0.4 + 0.33 = under 3 s.

When the Pico restarts or its cable is reseated it comes back as a new USB device, and the port opened before is
dead. The feeder then closes that port and looks for the Pico again, at most every REOPEN_S, by the rule open()
uses. Until it has answered by name nothing is fed, and after that it is fed under the same check-in rule.

This is not a safety function. It tells the board that the control program is alive.
"""
from __future__ import annotations

import math
import numbers
import threading
import time
from typing import Callable, Optional

try:
    from .interfaces import ScanCardError
except ImportError:                 # a supervisor without it (this file dropped into an older ftctl)
    class ScanCardError(RuntimeError):
        refusal = ""

IDENT = "ft-beat"
REOPEN_S = 1.0          # after its port fails, the feeder tries to open it again at most this often
STALE_MAX_S = 10.0      # the longest stale_s taken: with the loop hung, the feeds stop at most this much later


class BeatError(ScanCardError):
    """The beat Pico is missing, is not the beat Pico, or its port did not open. A ScanCardError, so the supervisor
    reports it as the scan path's own fault and not as an unexpected exception."""


def find_port(serial_number: str) -> str:
    """The serial port of the USB device with this serial number (the Pico's unique ID): the scan controller is a
    second USB serial device on the same host, and /dev/ttyACM numbers follow the order of plugging in."""
    from serial.tools import list_ports                     # pyserial: only needed on the real machine

    found = [p.device for p in list_ports.comports() if (p.serial_number or "").lower() == serial_number.lower()]
    if len(found) != 1:
        raise BeatError(f"{len(found)} USB serial devices have the serial number {serial_number!r}")
    return found[0]


class SerialLink:
    def __init__(self, port: str, timeout_s: float = 0.2):
        import serial

        self.s = serial.Serial(port, baudrate=115200, timeout=timeout_s, write_timeout=0.2)
        self.s.reset_input_buffer()

    def write(self, data: bytes) -> None:
        self.s.write(data)

    def readline(self) -> bytes:
        return self.s.readline()

    def close(self) -> None:
        self.s.close()


class HostBeat:
    """Feeds the beat Pico while the supervisor's loop checks in.

    link: an object with write(bytes), readline() -> bytes and close() (a test's fake); otherwise the port is opened
    by serial number (preferred) or by name. clock: seconds, monotonic. threaded=False: start() starts no thread,
    and the caller runs step() itself every period_s (the tests, on a simulated clock).

    stale_s is a finite number of seconds, longer than period_s and at most STALE_MAX_S. Without the upper limit
    (float("inf") was taken) the feeder never withholds, and the beat goes on with the loop hung. At or below
    period_s it would withhold from a loop that checks in once a period.

    A port opened here is opened again after it fails (the module's note). A link passed in is the caller's: it is
    kept as it is, and a write that fails on it is only counted."""

    def __init__(self, link=None, port: Optional[str] = None, serial_number: Optional[str] = None,
                 stale_s: float = 2.0, period_s: float = 0.1, lease_ms: int = 400,
                 clock: Callable[[], float] = time.monotonic, threaded: bool = True):
        if not 0 < period_s * 1000.0 < lease_ms <= 1000:
            raise ValueError("lease_ms must be longer than the feed period and at most 1000 (the Pico's own cap)")
        if isinstance(stale_s, bool) or not isinstance(stale_s, numbers.Real) or not math.isfinite(stale_s) or \
                not period_s < stale_s <= STALE_MAX_S:
            raise ValueError(f"stale_s must be a number of seconds longer than the feed period and at most "
                             f"{STALE_MAX_S:g}: the feeds have to stop when the loop's check-ins do")
        self.link = link
        self._ours = link is None       # the port is opened here, so step() can open it again; a link passed in is kept
        self.port = port
        self.serial_number = serial_number
        self.stale_s = float(stale_s)
        self.period_s = float(period_s)
        self.lease_ms = int(lease_ms)
        self.clock = clock
        self.threaded = threaded
        self.running = False            # between start() and stop()
        self.identity = None
        self._last = None               # when the supervisor's loop last checked in
        self._last_feed = None
        self.fed = 0                    # feeds sent
        self.withheld = 0               # periods with no feed: no check-in yet, or the last one is stale
        self.errors = 0                 # periods whose feed did not go out because of the link: the write failed, or
        #                                 the port is closed until the Pico is found again. The lease runs out by itself
        self.reopen_tries = 0           # times the feeder tried to open the port again after it failed
        self.reopened = 0               # ... and found the beat Pico there
        self._last_try = None           # when it last tried
        self.worst_checkin_gap_s = 0.0  # the longest time between two check-ins, armed or not
        self.worst_checkin_gap_armed_s = 0.0   # ... and with the controller armed: the figure for sizing stale_s on a
        #                                 dry run (the cooldown and the vent poll every 2 s, after it is disarmed)
        self.worst_feed_gap_s = 0.0     # the longest time between two feeds while feeding, against lease_ms
        self._stop = threading.Event()
        self._thread = None
        self._lock = threading.Lock()       # which link is in use, and every write to it and read from it
        self._opening = threading.Lock()    # one thread at a time opens the port

    # ------------------------------------------------------------------ the link
    def open(self) -> str:
        """Open the port and check that the device there is the beat Pico (it answers "?" with its name), so the
        feed never goes to another USB serial device. A port this object opened before is closed and opened again:
        once the Pico has restarted or been replugged, the old one is dead."""
        if not self._ours:
            self.identity = self.query()
            return self.identity
        with self._opening:
            with self._lock:
                self._drop()
            link, identity = self._connect()
            with self._lock:
                self.link, self.identity = link, identity
        return identity

    def _connect(self):
        """A new link to the beat Pico and its answer to "?". The port is found by serial number (preferred) or
        taken by name. A device that does not answer as the beat Pico is closed again."""
        port = find_port(self.serial_number) if self.serial_number else self.port
        if not port:
            raise BeatError("the host beat needs a port or the Pico's USB serial number")
        try:
            link = SerialLink(port)
        except Exception as e:                                 # noqa: BLE001  (pyserial's, or a missing device)
            raise BeatError(f"the host beat's port {port} did not open: {e}") from None
        try:
            return link, self._ask(link)
        except OSError as e:                                       # unplugged
            self._close(link)
            raise BeatError(f"the host beat's Pico does not answer: {e}") from None
        except Exception:
            self._close(link)
            raise

    @staticmethod
    def _ask(link) -> str:
        """The device's answer to "?", if it is the beat Pico's. An OSError (unplugged) is left to the caller."""
        link.write(b"\n?\n")
        for _ in range(4):
            line = link.readline().decode("ascii", "replace").strip()
            if line.startswith(IDENT + " "):
                return line
        raise BeatError("the device on the host beat's port did not answer as the beat Pico")

    @staticmethod
    def _close(link) -> None:
        try:
            link.close()
        except Exception:                                          # noqa: BLE001  (a port that is already gone)
            pass

    def _drop(self) -> None:
        """Close the port this object opened and forget it (the caller holds the lock)."""
        link, self.link = self.link, None
        if link is not None:
            self._close(link)

    def query(self) -> str:
        with self._lock:
            if self.link is None:
                raise BeatError("the host beat's Pico does not answer: its port is closed until it is found again")
            try:
                return self._ask(self.link)
            except OSError as e:                                   # unplugged
                if self._ours:
                    self._drop()
                raise BeatError(f"the host beat's Pico does not answer: {e}") from None

    def report(self) -> dict:
        """The Pico's own counts: beating, lease_ms, edges, feeds, expired, bad."""
        parts = self.query().split()[2:]
        return {k: int(v) for k, v in (p.split("=", 1) for p in parts)}

    # ------------------------------------------------------------------ the supervisor's side
    def checkin(self, armed: bool = True) -> None:
        """The supervisor's loop is alive: called on every poll. armed: the controller was armed at its last status
        (the gap up to this check-in then counts toward worst_checkin_gap_armed_s)."""
        now = self.clock()
        if self._last is not None:
            self.worst_checkin_gap_s = max(self.worst_checkin_gap_s, now - self._last)
            if armed:
                self.worst_checkin_gap_armed_s = max(self.worst_checkin_gap_armed_s, now - self._last)
        self._last = now

    def alive(self, now: Optional[float] = None) -> bool:
        now = self.clock() if now is None else now
        return self._last is not None and now - self._last < self.stale_s

    # ------------------------------------------------------------------ the feeder
    def step(self, now: Optional[float] = None) -> bool:
        """One period of the feeder: feed the Pico if the loop checked in within stale_s. Returns whether it fed.

        A write that fails closes a port this object opened. The next periods feed nothing and try to open it again
        (_reopen); a period that opens it does not feed, so the first feed to it passes the check above anew."""
        now = self.clock() if now is None else now
        if not self.alive(now):
            self.withheld += 1
            self._last_feed = None
            return False
        with self._lock:
            link = self.link
            if link is not None:
                try:
                    link.write(b"F%d\n" % self.lease_ms)
                except Exception:                                  # noqa: BLE001  (unplugged: the lease runs out)
                    self.errors += 1
                    if self._ours:
                        self._drop()
                    return False
                if self._last_feed is not None:
                    self.worst_feed_gap_s = max(self.worst_feed_gap_s, now - self._last_feed)
                self._last_feed = now
                self.fed += 1
                return True
        self.errors += 1
        self._reopen(now)
        return False

    def _reopen(self, now: float) -> bool:
        """Try to open the port again, at most once every REOPEN_S. Called from step(), so it runs in the feeder's
        thread and the supervisor's loop never waits for it: the lock on the link is held only to put the new link
        in place, not while the port is looked for, opened and asked for its name."""
        if not self._ours or not self.running:
            return False
        if self._last_try is not None and now - self._last_try < REOPEN_S:
            return False
        if not self._opening.acquire(blocking=False):              # open() is doing it
            return False
        try:
            self._last_try = now
            self.reopen_tries += 1
            try:
                link, identity = self._connect()
            except Exception:                                      # noqa: BLE001  (not back yet, or not the beat Pico)
                return False
            with self._lock:
                if self.link is None and self.running:
                    self.link, self.identity = link, identity
                    self.reopened += 1
                    return True
            self._close(link)                                      # stop() or open() came first
            return False
        finally:
            self._opening.release()

    def start(self) -> None:
        self.running = True
        if not self.threaded or (self._thread is not None and self._thread.is_alive()):
            return
        # each thread gets its own event: a step that is opening the port can outlast stop()'s wait, and that
        # thread must still end after it, whatever start() does next
        self._stop = threading.Event()
        self._thread = threading.Thread(target=self._run, args=(self._stop,), name="host-beat", daemon=True)
        self._thread.start()

    def _run(self, stop: threading.Event) -> None:
        while not stop.wait(self.period_s):
            self.step()

    def stop(self) -> None:
        """Stop feeding and tell the Pico to stop at once (the end of a run)."""
        self.running = False
        self._stop.set()
        if self._thread is not None:
            self._thread.join(timeout=1.0)
        self._thread = None
        self._last = None
        with self._lock:
            if self.link is not None:
                try:
                    self.link.write(b"S\n")
                except Exception:                                  # noqa: BLE001
                    self.errors += 1
                    if self._ours:
                        self._drop()

    def close(self) -> None:
        self.stop()
        with self._lock:
            if self._ours:
                self._drop()
            elif self.link is not None:
                self.link.close()

    def stats(self) -> dict:
        return dict(identity=self.identity, fed=self.fed, withheld=self.withheld, errors=self.errors,
                    reopen_tries=self.reopen_tries, reopened=self.reopened,
                    worst_checkin_gap_s=self.worst_checkin_gap_s,
                    worst_checkin_gap_armed_s=self.worst_checkin_gap_armed_s, worst_feed_gap_s=self.worst_feed_gap_s,
                    stale_s=self.stale_s, period_s=self.period_s, lease_ms=self.lease_ms)
