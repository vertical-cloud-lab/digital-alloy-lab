# The host beat for the scan controller's IN4 (permit P2), for a spare Pico on USB (issue 549; the system review of
# issue 551's board, finding S1). MicroPython: copy this file to the Pico as main.py (README.md beside it).
#
# The board's permit P2 is true only while IN4 sees a falling edge at least every 162 ms (scan-controller/design/
# spec.md section 3a: 20 Hz or more). This Pico makes those edges on GP15, but only on a lease: the host program
# (ftctl/hw/beat.py) sends "F<ms>" lines over USB while the supervisor's own loop is checking in, and each line lets
# the beat run for that many milliseconds more, 1000 at most. When the lines stop, because the program ended, hung
# or lost USB, the lease runs out, the pin goes low and stays low, P2 drops and the board's latch clears.
#
# This is not a safety function. It tells the board that the control program is alive; the interlock chain does not
# pass through it.
#
# Lines from the host (ASCII, ended by a newline), and the replies:
#   F<ms>   beat for <ms> more milliseconds from now (clipped to MAX_LEASE_MS)      no reply
#   S       stop now: the lease is dropped and the pin goes low                     no reply
#   ?       report                                                                  "ft-beat 1 beating=<0|1> lease_ms=<n>
#                                                                                    edges=<n> feeds=<n> expired=<n> bad=<n>"
# Anything else is counted in bad= and ignored.

PIN = 15                # GP15, pin 20: to the board's J4-4 (IN4, 470 ohm into the opto LED); GND, pin 18, to J4-5
HALF_PERIOD_MS = 10     # 50 Hz: a falling edge every 20 ms, eight to the board's shortest window (162 ms)
MAX_LEASE_MS = 1000     # no single line from the host can keep the beat running longer than this
VERSION = 1


class Beat:
    """The lease and the square wave, as plain logic (the tests run this class under CPython).

    now_ms is a free-running millisecond count that may wrap (time.ticks_ms); diff(a, b) is a - b and add(a, b) is
    a + b across the wrap (time.ticks_diff, time.ticks_add)."""

    def __init__(self, diff=lambda a, b: a - b, add=lambda a, b: a + b):
        self.diff = diff
        self.add = add
        self.deadline = None        # the lease's end (ms), or None: never fed, stopped or expired
        self.level = 0
        self.edges = 0              # falling edges sent
        self.feeds = 0
        self.expired = 0            # leases that ran out (the host went quiet while the beat was running)
        self.bad = 0
        self.buf = ""
        self.skip = False           # inside an over-long line: drop what arrives, up to and including its newline

    def beating(self, now_ms) -> bool:
        deadline = self.deadline    # read once: the timer's tick() can end the lease (None) between two reads here
        return deadline is not None and self.diff(deadline, now_ms) > 0

    def feed(self, ms, now_ms) -> None:
        ms = max(0, min(int(ms), MAX_LEASE_MS))
        self.feeds += 1
        self.deadline = self.add(now_ms, ms) if ms > 0 else None

    def stop(self) -> None:
        self.deadline = None

    def tick(self, now_ms) -> int:
        """Called every HALF_PERIOD_MS: the pin's next level. Low whenever the lease is out."""
        if not self.beating(now_ms):
            if self.deadline is not None:
                self.deadline = None
                self.expired += 1
            self.level = 0
            return 0
        self.level ^= 1
        if self.level == 0:
            self.edges += 1
        return self.level

    def report(self, now_ms) -> str:
        deadline = self.deadline    # read once, as in beating(); beating= and lease_ms= come from the same read
        left = max(0, self.diff(deadline, now_ms)) if deadline is not None else 0
        return "ft-beat %d beating=%d lease_ms=%d edges=%d feeds=%d expired=%d bad=%d" % (
            VERSION, 1 if left > 0 else 0, left, self.edges, self.feeds, self.expired, self.bad)

    def line(self, text, now_ms):
        """One line from the host. Returns the reply, or None."""
        text = text.strip()
        if text == "?":
            return self.report(now_ms)
        if text == "S":
            self.stop()
            return None
        if text[:1] == "F" and text[1:].isdigit() and len(text) <= 6:
            self.feed(int(text[1:]), now_ms)
            return None
        if text:
            self.bad += 1
        return None

    def chars(self, data, now_ms):
        """Bytes as they arrive: complete lines are acted on. A line of more than 16 characters is dropped whole, up
        to and including its newline, and counted once in bad: its tail is never read as a line. Returns the replies."""
        out = []
        for ch in data:
            if ch in "\r\n":
                if self.skip:
                    self.skip = False
                elif self.buf:
                    r = self.line(self.buf, now_ms)
                    if r is not None:
                        out.append(r)
                self.buf = ""
            elif self.skip:
                pass
            elif len(self.buf) < 16:
                self.buf += ch
            else:
                self.buf = ""
                self.skip = True
                self.bad += 1
        return out


_timer = None           # main()'s Timer, also held here for as long as the program runs (the note in main())


def main():     # pragma: no cover  (the Pico's side: pins, the timer, USB and the watchdog)
    global _timer
    import sys
    import time

    import micropython
    import select
    from machine import WDT, Pin, Timer

    micropython.kbd_intr(-1)                    # a stray 0x03 on USB must not stop the program
    out = Pin(PIN, Pin.OUT, value=0)            # low: the opto's LED off, IN4 idle, no edges
    led = Pin("LED", Pin.OUT, value=0)
    beat = Beat(time.ticks_diff, time.ticks_add)

    def on_tick(_t):                            # the edges come from a timer, not from the loop that reads USB
        out.value(beat.tick(time.ticks_ms()))
    # The Timer has to stay referenced. On the rp2 port its __del__ is deinit, so a Timer that nothing refers to
    # is cancelled at the next garbage collection: the wave would stop for good with the LED and "?" still saying
    # it beats. This name lives as long as the loop below, and the module's _timer holds it as well.
    timer = Timer(period=HALF_PERIOD_MS, mode=Timer.PERIODIC, callback=on_tick)
    _timer = timer
    wdt = WDT(timeout=2000)                     # this loop hung: the Pico resets and its pin floats (no edges)
    poll = select.poll()
    poll.register(sys.stdin, select.POLLIN)
    while True:
        wdt.feed()
        now = time.ticks_ms()
        if poll.poll(20):
            data = sys.stdin.read(1)
            for reply in beat.chars(data, now):
                print(reply)
        led.value(1 if beat.beating(now) else 0)


if __name__ == "__main__":
    main()
