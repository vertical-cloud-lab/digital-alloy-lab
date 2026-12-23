"""Taps on a touchscreen, read straight from Linux's input devices, and nothing else.

TapReader finds the touchscreens among /dev/input/event* (absolute X and Y and a touch button, and not a touchpad),
reads them in a thread, and queues each short tap as a position on the panel: fractions of its width and height,
0 to 1, in the panel's own orientation. It never opens a keyboard or a mouse, so with a program that turns its
other input off (Qt's QT_QPA_EGLFS_DISABLE_INPUT=1), a tap is the only thing that reaches it. Reading the device
needs the input group. Nothing here is specific to a screen or a lab.

    taps = TapReader()
    ...
    while taps.queue:
        fx, fy = taps.queue.popleft()
"""
import collections
import fcntl
import glob
import os
import select
import struct
import threading
import time

EV_SYN, EV_KEY, EV_ABS = 0, 1, 3
SYN_REPORT = 0
BTN_TOUCH = 0x14A
ABS_X, ABS_Y = 0x00, 0x01
ABS_MT_SLOT, ABS_MT_POSITION_X, ABS_MT_POSITION_Y = 0x2F, 0x35, 0x36
INPUT_PROP_POINTER, INPUT_PROP_DIRECT = 0, 1
EVENT = struct.Struct("llHHi")  # struct input_event: time (two longs), type, code, value


def _bits(text):
    """A sysfs capability bitmap ("400 0 0 0 0 0": longs, most significant first) as a set of bit numbers."""
    nbits = struct.calcsize("l") * 8
    out = set()
    for i, word in enumerate(reversed(text.split())):
        v = int(word, 16)
        out.update(i * nbits + b for b in range(nbits) if v >> b & 1)
    return out


def touchscreens():
    """(device path, name) for every touchscreen."""
    found = []
    for ev in sorted(glob.glob("/sys/class/input/event*"), key=lambda p: int(p.rsplit("event", 1)[1])):
        d = os.path.join(ev, "device")
        try:
            with open(os.path.join(d, "name")) as f:
                name = f.read().strip()
            with open(os.path.join(d, "capabilities", "key")) as f:
                keys = _bits(f.read())
            with open(os.path.join(d, "capabilities", "abs")) as f:
                axes = _bits(f.read())
            with open(os.path.join(d, "properties")) as f:
                props = _bits(f.read())
        except (OSError, ValueError):
            continue
        xy = {ABS_X, ABS_Y} <= axes or {ABS_MT_POSITION_X, ABS_MT_POSITION_Y} <= axes
        if xy and BTN_TOUCH in keys and (INPUT_PROP_DIRECT in props or INPUT_PROP_POINTER not in props):
            found.append(("/dev/input/" + os.path.basename(ev), name))
    return found


def _range(fd, code):
    """An axis's minimum and maximum (EVIOCGABS)."""
    buf = bytearray(24)
    fcntl.ioctl(fd, 0x80184540 + code, buf)  # _IOR('E', 0x40 + code, struct input_absinfo)
    _, lo, hi, _, _, _ = struct.unpack("6i", buf)
    return lo, hi


class _Device:
    def __init__(self, path, name):
        self.path, self.name = path, name
        self.fd = os.open(path, os.O_RDONLY | os.O_NONBLOCK)
        try:
            self.mt = False
            try:
                self.rx, self.ry = _range(self.fd, ABS_X), _range(self.fd, ABS_Y)
            except OSError:
                self.rx, self.ry = None, None
            if not self.rx or self.rx[1] <= self.rx[0]:  # multitouch only: follow the first slot
                self.mt = True
                self.rx, self.ry = _range(self.fd, ABS_MT_POSITION_X), _range(self.fd, ABS_MT_POSITION_Y)
        except OSError:
            os.close(self.fd)
            raise
        self.x = self.y = 0
        self.slot = 0
        self.down = None  # (time, fx, fy) while touching
        self.press = self.release = False
        self.buf = b""

    def frac(self):
        (x0, x1), (y0, y1) = self.rx, self.ry
        return (min(1.0, max(0.0, (self.x - x0) / max(1, x1 - x0))),
                min(1.0, max(0.0, (self.y - y0) / max(1, y1 - y0))))


class TapReader:
    """Short taps on any touchscreen, as (fx, fy) fractions of the panel, appended to self.queue (a deque).

    max_s: a touch held longer than this (resting a palm, wiping the screen) is no tap.
    max_move: nor is one that moves further than this share of the panel."""

    def __init__(self, max_s=0.8, max_move=0.05, log=print, rescan_s=10.0):
        self.queue = collections.deque(maxlen=16)
        self.max_s, self.max_move, self.log, self.rescan_s = max_s, max_move, log, rescan_s
        self.devices = {}
        self.taps = 0
        threading.Thread(target=self._run, name="touch", daemon=True).start()

    def _scan(self):
        for path, name in touchscreens():
            if any(d.path == path for d in self.devices.values()):
                continue
            try:
                d = _Device(path, name)
            except OSError as e:
                if getattr(self, "_warned", None) != (path, e.errno):
                    self.log(f"touch: can't read {name} ({path}): {e.strerror}")
                    self._warned = (path, e.errno)
                continue
            self.devices[d.fd] = d
            self.log(f"touch: reading taps from {name} ({path})")

    def _run(self):
        next_scan = 0.0
        while True:
            now = time.monotonic()
            if now >= next_scan:
                self._scan()
                next_scan = now + self.rescan_s
            if not self.devices:
                time.sleep(1.0)
                continue
            ready, _, _ = select.select(list(self.devices), [], [], 1.0)
            for fd in ready:
                d = self.devices[fd]
                try:
                    data = os.read(fd, EVENT.size * 64)
                except BlockingIOError:
                    continue
                except OSError:  # unplugged
                    self.log(f"touch: lost {d.name}")
                    os.close(fd)
                    del self.devices[fd]
                    continue
                d.buf += data
                n = len(d.buf) // EVENT.size
                for i in range(n):
                    self._event(d, *EVENT.unpack_from(d.buf, i * EVENT.size)[2:])
                d.buf = d.buf[n * EVENT.size:]

    def _event(self, d, kind, code, value):
        if kind == EV_ABS:
            if d.mt:
                if code == ABS_MT_SLOT:
                    d.slot = value
                elif d.slot == 0 and code == ABS_MT_POSITION_X:
                    d.x = value
                elif d.slot == 0 and code == ABS_MT_POSITION_Y:
                    d.y = value
            elif code == ABS_X:
                d.x = value
            elif code == ABS_Y:
                d.y = value
        elif kind == EV_KEY and code == BTN_TOUCH:
            d.press, d.release = value == 1, value == 0
        elif kind == EV_SYN and code == SYN_REPORT:  # the position comes with the press, in the same report
            fx, fy = d.frac()
            if d.press and d.down is None:
                d.down = (time.monotonic(), fx, fy)
            elif d.release and d.down is not None:
                t0, x0, y0 = d.down
                if time.monotonic() - t0 <= self.max_s and max(abs(fx - x0), abs(fy - y0)) <= self.max_move:
                    self.queue.append((x0, y0))
                    self.taps += 1
                d.down = None
            d.press = d.release = False
