# FT-1 scan controller rev A: bench bring-up program for the board's own Pico 2 (A1), issue 551.
#
# Copy this file to the Pico as main.py (../README.md says how). It makes the three signals that CHECKLIST.md section
# C needs: XY2-100 frames (SYNC at 100 kHz), the firmware heartbeat WD_HB, and the laser request GATE_REQ. The laptop
# program ../bringup.py sends it one-line commands over USB and walks the person through the steps.
#
# Timing is done by the RP2350's PIO state machines, which are hardware: MicroPython only starts and stops them. So the
# signals keep their timing however slow the Python loop is (../README.md, "Timing").
#
# Safety rules (../README.md, "What stops the outputs"):
# - At power-up every output is at its gate-off level: GATE_REQ low, WD_HB low, SYNC low (no edges), the DAC's lines
#   idle. Nothing starts until the laptop sends HELLO.
# - GATE_REQ goes high only on a GATE command, and only for a bounded job (at most 1000 ms high, or 1 kHz pulses for at
#   most 120 s). The PIO counts the job down and leaves the pin low at the end, even if Python stops.
# - Any error stops everything: an unknown or malformed command, a command out of order, a line too long.
# - Lost USB stops everything: once HELLO has started a session, the laptop must send a line at least every 0.5 s.
# - A crash stops everything: an exception stops all outputs and restarts the Pico; a hang stops WD_HB within 72 ms
#   (its PIO only runs on leases this loop tops up), and the RP2350's own watchdog then resets the chip within 2 s.
# - Ctrl-C (Thonny's Stop, mpremote) stops everything and hands over the REPL.
#
# Pins and polarities come from the schematic netlist (../../kicad/out/scan-controller.net, re-exported with
# kicad-cli 9.0.8 on 2026-12-25: identical) and ../../design/spec.md §2; ../README.md has the table.
# The XY2-100 frame format and cell timing are PR 556's (xy2-100/firmware/pico/xy2_100.pio, ftctl/hw/xy2.py).

import sys
import time
import select
import machine
import rp2
from machine import Pin
from micropython import const

VERSION = "2026-12-25.1"

# ------------------------------------------------------------------------------------------------- pins (A1 = Pico 2)
CLK = const(2)        # GP2  XY_CLK    -> U31 -> RS-422 to the head (TP10)
SYNC = const(3)       # GP3  XY_SYNC   -> U31, and U10's B input: the frame watchdog, rising edge (TP11)
XDAT = const(4)       # GP4  XY_X      -> U31 (TP12)
YDAT = const(5)       # GP5  XY_Y      -> U31 (TP13)
ZDAT = const(6)       # GP6  XY_Z      -> U32 (its driver U37 is not fitted): held low
GATE_REQ = const(8)   # GP8  GATE_REQ  -> U13; active high; R8 100 k to GND (TP16)
WD_HB = const(9)      # GP9  WD_HB     -> U12's B input: the firmware watchdog, rising edge; R9 100 k to GND (TP14)
DAC_SCLK = const(10)  # GP10 -> U23 -> DAC8551 SCLK: held low
DAC_MOSI = const(11)  # GP11 -> U23 -> DAC8551 DIN: held low
DAC_CS = const(13)    # GP13 -> U23 -> DAC8551 /SYNC: held high (no write: the DAC stays at its power-on 0 V)
AUX1 = const(15)      # GP15 -> J7 AUX1 (layer marker): held low
# read only, never driven (spec.md: GP14 has no series resistor, so it must stay an input)
INPUTS = (("PERMIT", 0), ("SERVICE", 1), ("XY_STATUS", 7), ("LASER_PG", 12), ("ARM", 14), ("HOST_OK", 20),
          ("IN1", 22), ("IN2", 26), ("IN3", 27), ("IN4", 28))

# --------------------------------------------------------------------------------------------------------- limits
KEEPALIVE_MS = const(500)       # lost USB: no line from the laptop for this long stops everything
WDT_MS = const(2000)            # the RP2350's watchdog, armed by HELLO
GATE_HIGH_MAX_MS = const(1000)  # GATE HIGH: one pulse, at most this long
GATE_PULSE_MAX_S = const(120)   # GATE PULSE: 1 kHz, at most this long
LINE_MAX = const(48)

FRAME_HZ = 100_000              # one 20-cell XY2-100 frame every 10 us
FRAME_SM_HZ = 30_000_000        # 15 cycles a 0.5 us cell, as PR 556 (integer divider 5 at the Pico 2's 150 MHz)
HB_SM_HZ = 30_000               # 30 cycles = 1 ms (divider 5000)
GATE_SM_HZ = 1_000_000          # 1 cycle = 1 us (divider 150)
HB_LEASE = const(3)             # each word put in WD_HB's FIFO buys 3 + 1 = 4 periods of 2 ms
HB_FIFO = const(8)              # joined TX FIFO: 8 words, so at most 8 x 8 ms + 8 ms of heartbeat after a hang


# ----------------------------------------------------------------------------------------------- XY2-100 frame
def xy2_bits(word):
    """PR 556's frame (ftctl/hw/xy2.py xy2_frame): 0, 0, 1, D15..D0, even parity over the first 19 bits."""
    bits = [0, 0, 1] + [(word >> (15 - i)) & 1 for i in range(16)]
    return bits + [sum(bits) & 1]


def frame_words(xw, yw):
    """The two words the frame program keeps in X and Y: cells 0-15 and cells 16-19, two bits a cell (bit 0 -> GP4 X,
    bit 1 -> GP5 Y), first cell in the low bits (the OSR shifts right)."""
    fx, fy = xy2_bits(xw), xy2_bits(yw)
    pairs = [fx[c] | fy[c] << 1 for c in range(20)]
    a = 0
    for c in range(16):
        a |= pairs[c] << (2 * c)
    b = 0
    for c in range(4):
        b |= pairs[16 + c] << (2 * c)
    return a, b


CENTER = 0x8000                 # the field center (PR 556's default coding: offset binary)
WORD_A, WORD_B = frame_words(CENTER, CENTER)


# ------------------------------------------------------------------------------------------------- PIO programs
# Frames: side-set bit 0 = CLK (GP2), bit 1 = SYNC (GP3); out pins = X (GP4), Y (GP5). Each 0.5 us cell is 15 cycles at
# 30 MHz: CLK high for 7 from the moment the cell's data changes, low for 8 (the head samples on the falling edge, as
# PR 556). SYNC is high for cells 0-18 and low for cell 19, so U10 sees one rising edge a frame. The frame is held in
# X (cells 0-15) and Y (cells 16-19), so the program repeats it with no FIFO feed: 300 cycles = 10.000 us a frame.
@rp2.asm_pio(sideset_init=(rp2.PIO.OUT_HIGH, rp2.PIO.OUT_LOW), out_init=(rp2.PIO.OUT_LOW, rp2.PIO.OUT_LOW),
             out_shiftdir=rp2.PIO.SHIFT_RIGHT, autopull=False, pull_thresh=32)
def xy2_frames():
    pull(block)             .side(0b01)       # idle: CLK high, SYNC low; take the frame (cells 0-15)
    mov(x, osr)             .side(0b01)
    pull(block)             .side(0b01)       # cells 16-19
    mov(y, osr)             .side(0b01)
    mov(osr, x)             .side(0b01)
    wrap_target()
    label("cell")
    out(pins, 2)            .side(0b11) [6]   # cells 0-15: data out, CLK high, SYNC high   7 cycles
    jmp(not_osre, "cell")   .side(0b10) [7]   # CLK low                                     8 cycles
    mov(osr, y)             .side(0b11)       # cell 16: CLK high; its data follows 1 cycle later
    out(pins, 2)            .side(0b11) [5]
    nop()                   .side(0b10) [7]
    out(pins, 2)            .side(0b11) [6]   # cell 17
    nop()                   .side(0b10) [7]
    out(pins, 2)            .side(0b11) [6]   # cell 18
    nop()                   .side(0b10) [7]
    out(pins, 2)            .side(0b01) [6]   # cell 19: SYNC low
    mov(osr, x)             .side(0b00) [7]   # CLK low; cells 0-15 again for the next frame
    wrap()


# WD_HB: 1 ms high, 1 ms low (spec.md §3: toggled every 1 ms, a rising edge every 2 ms into U12, whose window is
# ~5 ms). It runs only on leases: each FIFO word N gives N + 1 periods, then the program waits at `pull` with the pin
# low. The Python loop keeps the FIFO topped up, so if Python hangs, the heartbeat stops and the board drops ARM.
@rp2.asm_pio(set_init=rp2.PIO.OUT_LOW, fifo_join=rp2.PIO.JOIN_TX)
def wd_hb():
    wrap_target()
    pull(block)
    mov(x, osr)
    label("period")
    set(pins, 1)            [29]              # 30 cycles high = 1.000 ms
    set(pins, 0)            [28]
    jmp(x_dec, "period")                      # 29 + 1 = 30 cycles low (32 at the end of a lease: 1.067 ms)
    wrap()


# GATE_REQ: a bounded job of N pulses, each H us high and L us low, from three words: N - 1, H - 3, L - 4. When the
# count runs out the pin stays low and the program waits for the next job. Nothing else in the program sets it high.
@rp2.asm_pio(set_init=rp2.PIO.OUT_LOW)
def gate_req():
    wrap_target()
    set(pins, 0)
    pull(block)                               # N - 1
    mov(y, osr)
    pull(block)                               # H - 3
    mov(isr, osr)
    pull(block)                               # L - 4 (stays in the OSR)
    label("pulse")
    set(pins, 1)                              # high: 1 + 1 + (H - 3 + 1) = H cycles
    mov(x, isr)
    label("hi")
    jmp(x_dec, "hi")
    set(pins, 0)                              # low: 1 + 1 + (L - 4 + 1) + 1 = L cycles
    mov(x, osr)
    label("lo")
    jmp(x_dec, "lo")
    jmp(y_dec, "pulse")
    wrap()


# --------------------------------------------------------------------------------------------------------- pads
_MACHINE = getattr(sys.implementation, "_machine", "")
_CHIP = "RP2350" if "RP2350" in _MACHINE else ("RP2040" if "RP2040" in _MACHINE else "?")
# register addresses from pico-sdk 2.1.0's addressmap.h; on any other chip the program doesn't touch registers
_PADS = {"RP2350": 0x40038000, "RP2040": 0x4001C000}.get(_CHIP)       # PADS_BANK0
_WATCHDOG = {"RP2350": 0x400D8000, "RP2040": 0x40058000}.get(_CHIP)   # WATCHDOG; CTRL bit 30 = ENABLE


def pad_drive_ok(pin):
    """True if the pad is at 4 mA, slow slew (spec.md §3a: the XY2-100 lines overshoot at 12 mA fast). Those are the
    chip's reset values and MicroPython leaves them alone; this checks rather than assumes."""
    if _PADS is None:
        return True
    v = machine.mem32[_PADS + 4 + 4 * pin]
    return (v >> 4) & 3 == 1 and v & 1 == 0


def set_pad_drive(pin):
    a = _PADS + 4 + 4 * pin
    machine.mem32[a] = (machine.mem32[a] & ~0x31) | 0x10      # DRIVE = 4 mA, SLEWFAST = 0


# ------------------------------------------------------------------------------------------------------ outputs
class Outputs:
    """The pins and the three state machines. Every stop takes the pin back from the PIO to a plain GPIO at its
    gate-off level, so a stopped output can't move whatever its state machine was doing."""

    def __init__(self):
        self.sm_frames = None
        self.sm_hb = None
        self.sm_gate = None
        self.frames = False
        self.hb = False
        self.gate = "LOW"
        self.gate_end = 0
        self.safe_pins()
        self.inputs = [(name, Pin(n, Pin.IN)) for name, n in INPUTS]   # no pull: every one is driven on the board
        for p in (CLK, SYNC, XDAT, YDAT, ZDAT):
            if not pad_drive_ok(p):
                set_pad_drive(p)

    @staticmethod
    def safe_pins():
        Pin(GATE_REQ, Pin.OUT, value=0)    # the laser request first
        Pin(WD_HB, Pin.OUT, value=0)
        Pin(SYNC, Pin.OUT, value=0)
        Pin(CLK, Pin.OUT, value=1)         # PR 556's idle levels: CLK high, SYNC and data low
        Pin(XDAT, Pin.OUT, value=0)
        Pin(YDAT, Pin.OUT, value=0)
        Pin(ZDAT, Pin.OUT, value=0)
        Pin(DAC_CS, Pin.OUT, value=1)
        Pin(DAC_SCLK, Pin.OUT, value=0)
        Pin(DAC_MOSI, Pin.OUT, value=0)
        Pin(AUX1, Pin.OUT, value=0)

    # frames
    def frames_on(self):
        if self.frames:
            return
        sm = rp2.StateMachine(0, xy2_frames, freq=FRAME_SM_HZ, sideset_base=Pin(CLK), out_base=Pin(XDAT))
        sm.put(WORD_A)
        sm.put(WORD_B)
        sm.active(1)
        self.sm_frames = sm
        self.frames = True

    def frames_off(self):
        if self.sm_frames is not None:
            self.sm_frames.active(0)
        Pin(SYNC, Pin.OUT, value=0)
        Pin(CLK, Pin.OUT, value=1)
        Pin(XDAT, Pin.OUT, value=0)
        Pin(YDAT, Pin.OUT, value=0)
        self.frames = False

    # heartbeat
    def hb_on(self):
        if self.hb:
            return
        sm = rp2.StateMachine(4, wd_hb, freq=HB_SM_HZ, set_base=Pin(WD_HB))
        for _ in range(HB_FIFO):
            sm.put(HB_LEASE)
        sm.active(1)
        self.sm_hb = sm
        self.hb = True

    def hb_feed(self):
        if self.hb:
            sm = self.sm_hb
            while sm.tx_fifo() < HB_FIFO:
                sm.put(HB_LEASE)

    def hb_off(self):
        if self.sm_hb is not None:
            self.sm_hb.active(0)
        Pin(WD_HB, Pin.OUT, value=0)
        self.hb = False

    # laser request
    def gate_job(self, n, high_us, low_us, now):
        self.gate_low()
        sm = rp2.StateMachine(5, gate_req, freq=GATE_SM_HZ, set_base=Pin(GATE_REQ))
        sm.put(n - 1)
        sm.put(high_us - 3)
        sm.put(low_us - 4)
        sm.active(1)
        self.sm_gate = sm
        self.gate_end = time.ticks_add(now, (n * (high_us + low_us)) // 1000 + 2)

    def gate_low(self):
        if self.sm_gate is not None:
            self.sm_gate.active(0)
            self.sm_gate.exec("set(pins, 0)")   # the PIO's own copy of the pin low too
        Pin(GATE_REQ, Pin.OUT, value=0)
        self.gate = "LOW"

    def stop_all(self):
        self.gate_low()
        self.hb_off()
        self.frames_off()

    def read_inputs(self):
        return " ".join("%s=%d" % (name, p.value()) for name, p in self.inputs)


# ----------------------------------------------------------------------------------------- commands and safety
HELP = ("HELLO | K | STATUS | FRAMES ON|OFF | HB ON|OFF | GATE LOW | GATE PULSE <s 1-120> | GATE HIGH <ms 1-1000> | "
        "TEST STOPFRAMES | TEST STOPHB | STOP | BYE")


class Bringup:
    """The command handler. `now` returns milliseconds (time.ticks_ms on the Pico) and `say` writes one line."""

    def __init__(self, out, now, say):
        self.out = out
        self.now = now
        self.say = say
        self.session = False
        self.last_rx = now()
        self.wdt = None
        self.pending = []          # (due, what) for the TEST sequences

    def stop_all(self):
        self.pending = []
        self.out.stop_all()

    def fail(self, why):
        self.stop_all()
        self.say("ERR %s: all outputs off" % why)

    def tick(self):
        """Called every few ms by the loop: watchdog, lost USB, the end of a gate job, TEST steps, WD_HB's lease."""
        now = self.now()
        if self.wdt is not None:
            self.wdt.feed()
        if self.session and time.ticks_diff(now, self.last_rx) > KEEPALIVE_MS:
            self.session = False
            self.stop_all()
            self.say("EV STOP keepalive: nothing from the laptop for %d ms; all outputs off" % KEEPALIVE_MS)
        out = self.out
        if out.gate != "LOW" and time.ticks_diff(now, out.gate_end) >= 0:
            out.gate_low()                 # the PIO has already ended the job; this takes the pin back as well
            self.say("EV GATE DONE")
        while self.pending and time.ticks_diff(now, self.pending[0][0]) >= 0:
            _, what = self.pending.pop(0)
            if what == "frames_off":
                out.frames_off()
                self.say("EV FRAMES OFF")
            elif what == "hb_off":
                out.hb_off()
                self.say("EV HB OFF")
            elif what == "done":
                self.say("EV TEST DONE")
        out.hb_feed()

    def line(self, text):
        now = self.now()
        self.last_rx = now
        w = text.split()
        if not w:
            return self.fail("empty line")
        c = w[0]
        n = len(w)
        if c == "K" and n == 1:
            return
        if c == "HELLO" and n == 1:
            self.stop_all()
            self.session = True
            if self.wdt is None:
                self.wdt = machine.WDT(timeout=WDT_MS)
            return self.say("OK HELLO bringup %s %s %d MHz; all outputs off" % (VERSION, _CHIP, machine.freq() // 1000000))
        if c == "STOP" and n == 1:
            self.stop_all()
            return self.say("OK STOP")
        if c == "BYE" and n == 1:
            self.stop_all()
            self.session = False
            return self.say("OK BYE")
        if c == "STATUS" and n == 1:
            o = self.out
            return self.say("OK STATUS session=%d frames=%d hb=%d gate=%s %s" % (
                self.session, o.frames, o.hb, o.gate, o.read_inputs()))
        if c == "HELP" and n == 1:
            return self.say("OK " + HELP)
        if not self.session:
            return self.fail("no session (send HELLO first)")
        o = self.out
        if c == "FRAMES" and n == 2 and w[1] in ("ON", "OFF"):
            o.frames_on() if w[1] == "ON" else o.frames_off()
            return self.say("OK FRAMES " + w[1])
        if c == "HB" and n == 2 and w[1] in ("ON", "OFF"):
            o.hb_on() if w[1] == "ON" else o.hb_off()
            return self.say("OK HB " + w[1])
        if c == "GATE" and n == 2 and w[1] == "LOW":
            self.pending = [p for p in self.pending if p[1] == "done"]
            o.gate_low()
            return self.say("OK GATE LOW")
        if c == "GATE" and n == 3 and w[1] in ("PULSE", "HIGH") and w[2].isdigit():
            v = int(w[2])
            if w[1] == "PULSE":
                if not 1 <= v <= GATE_PULSE_MAX_S:
                    return self.fail("GATE PULSE takes 1-%d s" % GATE_PULSE_MAX_S)
                o.gate_job(v * 1000, 500, 500, now)
            else:
                if not 1 <= v <= GATE_HIGH_MAX_MS:
                    return self.fail("GATE HIGH takes 1-%d ms" % GATE_HIGH_MAX_MS)
                o.gate_job(1, v * 1000, 10, now)
            o.gate = w[1]
            return self.say("OK GATE %s %d" % (w[1], v))
        if c == "TEST" and n == 2 and w[1] in ("STOPFRAMES", "STOPHB"):
            if not (o.frames and o.hb):
                return self.fail("TEST needs FRAMES ON and HB ON first")
            # GATE_REQ high for 60 ms (under T_max, 75 ms at its shortest), and the frames or the heartbeat stop 20 ms
            # in, so it is that watchdog, not the dwell timer, that has to drop the gate (CHECKLIST.md step 9)
            o.gate_job(1, 60000, 10, now)
            o.gate = "HIGH"
            what = "frames_off" if w[1] == "STOPFRAMES" else "hb_off"
            self.pending = [(time.ticks_add(now, 20), what), (time.ticks_add(now, 90), "done")]
            return self.say("OK TEST " + w[1])
        return self.fail("unknown command %r (HELP lists them)" % text[:LINE_MAX])


# ---------------------------------------------------------------------------------------------------------- loop
def disable_watchdog():
    if _WATCHDOG is not None:
        machine.mem32[_WATCHDOG] &= ~(1 << 30)


def run():
    out = Outputs()                     # every output at its gate-off level before anything else
    led = Pin("LED", Pin.OUT, value=0)  # the Pico's own LED: on while a session is open
    b = Bringup(out, time.ticks_ms, print)
    poll = select.poll()
    poll.register(sys.stdin, select.POLLIN)
    rx = sys.stdin.buffer
    buf = ""
    print("bringup %s ready: all outputs off; waiting for HELLO" % VERSION)
    try:
        while True:
            b.tick()
            led.value(b.session)
            for _ in range(64):                    # at most 64 characters, then back to tick()
                if not poll.poll(2 if not buf else 0):
                    break
                c = rx.read(1)
                if not c:
                    break
                c = c[0]
                if c in (10, 13):                  # end of line
                    if buf:
                        b.line(buf)
                    buf = ""
                elif c < 32 or c > 126:
                    buf = ""
                    b.fail("unexpected byte 0x%02x" % c)
                elif len(buf) >= LINE_MAX:
                    buf = ""
                    b.fail("line too long")
                else:
                    buf += chr(c)
    except KeyboardInterrupt:
        out.stop_all()
        disable_watchdog()
        led.value(0)
        print("bringup stopped by Ctrl-C: all outputs off, watchdog off; REPL follows")
    except Exception as e:
        out.stop_all()
        print("ERR crash: %r; all outputs off; restarting the Pico" % (e,))
        time.sleep_ms(200)
        machine.reset()


if __name__ == "__main__":
    run()
