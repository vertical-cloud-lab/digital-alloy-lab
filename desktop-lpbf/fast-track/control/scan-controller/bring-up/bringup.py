#!/usr/bin/env python3
"""Guided bench test for FT-1's scan controller, rev A (CHECKLIST.md section C), issue 551.

The board's Pico 2 runs pico/main.py; this program runs on a laptop plugged into the Pico's USB.

    pip install pyserial
    python bringup.py                 # finds the Pico on USB
    python bringup.py --port COM5     # or name the port (Linux /dev/ttyACM0, macOS /dev/cu.usbmodem...)
    python bringup.py --dry-run       # rehearse every step with no board: the Pico program runs on fake pins

For each step it says what to connect and press, sets the Pico's outputs, and says what a pass looks like. You judge
the LEDs and the scope and type the answer: the program never marks a step passed by itself. Answers, the 24 V
current and the step 8 time go to results/board-<N>.csv, one file per board, added to on every run.

Stop at any time with Ctrl-C: the program tells the Pico to turn everything off. If this program dies or the cable
comes out, the Pico turns everything off by itself within 0.5 s.
"""
from __future__ import annotations

import argparse
import csv
import datetime
import os
import pathlib
import queue
import sys
import threading
import time

HERE = pathlib.Path(__file__).resolve().parent
VERSION = "2026-12-25.1"
PICO_VID = 0x2E8A            # Raspberry Pi (MicroPython's USB serial on a Pico or Pico 2)
KEEPALIVE_S = 0.1            # the Pico stops everything after 0.5 s without a line


class PicoError(RuntimeError):
    pass


# ---------------------------------------------------------------------------------------------------- the link
class Link:
    """One-line commands to pico/main.py and its replies, with a keepalive every 0.1 s once HELLO is sent."""

    def __init__(self, port):
        self.port = port               # a serial port name, or an object with send() and readline() (dry run)
        self.lines = queue.Queue()
        self.events = []
        self.lock = threading.Lock()
        self.alive = True
        self.session = False
        self.dead = None
        if isinstance(port, str):
            import serial                                    # pyserial
            self.ser = serial.Serial(port, 115200, timeout=0.05)
            self._send = lambda s: self.ser.write((s + "\r\n").encode("ascii"))
            threading.Thread(target=self._read_serial, daemon=True).start()
        else:
            self.ser = None
            self._send = port.send
            threading.Thread(target=self._read_fake, daemon=True).start()
        threading.Thread(target=self._keepalive, daemon=True).start()

    def _read_serial(self):
        buf = b""
        while self.alive:
            try:
                buf += self.ser.read(256)
            except Exception as e:                           # the cable came out, or the Pico reset
                self.dead = str(e)
                self.lines.put(None)
                return
            while b"\n" in buf:
                raw, buf = buf.split(b"\n", 1)
                self._got(raw.decode("ascii", "replace").strip())

    def _read_fake(self):
        while self.alive:
            s = self.port.readline(0.05)
            if s is not None:
                self._got(s.strip())

    def _got(self, s):
        if not s:
            return
        if s.startswith("EV "):
            self.events.append(s)
            if s.startswith("EV STOP"):
                self.session = False
                print("\n  !! The Pico stopped everything: %s" % s[3:])
        self.lines.put(s)

    def send(self, s):
        with self.lock:
            try:
                self._send(s)
            except Exception as e:
                self.dead = str(e)
                raise PicoError("lost the Pico's USB link (%s)" % e)

    def _keepalive(self):
        while self.alive:
            time.sleep(KEEPALIVE_S)
            if self.session and self.dead is None:
                try:
                    self.send("K")
                except PicoError:
                    pass

    def cmd(self, s, timeout=2.0):
        """Send one command; return its OK reply. ERR (which has already stopped everything) raises PicoError."""
        self.send(s)
        end = time.monotonic() + timeout
        while True:
            left = end - time.monotonic()
            if left <= 0:
                raise PicoError("no reply to %r from the Pico" % s)
            try:
                r = self.lines.get(timeout=left)
            except queue.Empty:
                continue
            if r is None:
                raise PicoError("lost the Pico's USB link (%s)" % self.dead)
            if r.startswith("OK"):
                if s == "HELLO":
                    self.session = True
                elif s == "BYE":
                    self.session = False
                return r
            if r.startswith("ERR"):
                raise PicoError(r)

    def wait_event(self, name, timeout):
        end = time.monotonic() + timeout
        while time.monotonic() < end:
            if any(e.startswith("EV " + name) for e in self.events):
                return True
            time.sleep(0.01)
        return False

    def close(self):
        try:
            if self.dead is None:
                self.cmd("STOP")
                self.cmd("BYE")
        except PicoError:
            pass
        self.alive = False
        if self.ser is not None:
            self.ser.close()


def find_ports():
    from serial.tools import list_ports
    return [p.device for p in list_ports.comports() if p.vid == PICO_VID]


def open_pico(port_arg, dry_run, wait_s=0.0):
    """The Link to the board's Pico: the named port, or the first Raspberry Pi USB port that answers STATUS as
    pico/main.py does (a second Pico running host_beat.py doesn't answer)."""
    if dry_run:
        sys.path.insert(0, str(HERE / "sim"))
        import fakepico
        return Link(fakepico.FakePicoLink())
    end = time.monotonic() + wait_s
    while True:
        ports = [port_arg] if port_arg else find_ports()
        for p in ports:
            try:
                link = Link(p)
            except Exception as e:
                print("  (%s: %s)" % (p, e))
                continue
            try:
                time.sleep(0.2)
                r = link.cmd("STATUS", timeout=1.5)
                if r.startswith("OK STATUS"):
                    return link
            except PicoError:
                pass
            link.alive = False
            link.ser.close()
        if time.monotonic() >= end:
            raise PicoError("no Pico running the bring-up program found on %s. Is pico/main.py on it, and is "
                            "Thonny or another terminal closed?" % (", ".join(ports) or "any USB port"))
        time.sleep(0.5)


# ------------------------------------------------------------------------------------------------- the record
class Record:
    FIELDS = ["utc", "board", "step", "result", "value", "unit", "note", "operator", "program", "pico"]

    def __init__(self, folder, board, operator, dry_run):
        folder.mkdir(parents=True, exist_ok=True)
        name = ("DRY-RUN-" if dry_run else "") + "board-%s.csv" % board
        self.path = folder / name
        self.board, self.operator, self.pico = board, operator, ""
        self.rows = []
        new = not self.path.exists()
        with self.path.open("a", newline="") as f:
            if new:
                csv.writer(f).writerow(self.FIELDS)

    def add(self, step, result, value="", unit="", note=""):
        row = [datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M:%S"), self.board, step, result,
               value, unit, note, self.operator, VERSION, self.pico]
        with self.path.open("a", newline="") as f:
            csv.writer(f).writerow(row)
        self.rows.append(row)


# ---------------------------------------------------------------------------------------------------- the guide
class Quit(Exception):
    pass


class Guide:
    def __init__(self, args):
        self.args = args
        self.link = None
        self.fast = args.fast
        self.rec = None

    # talking to the person
    def say(self, text=""):
        print(text)

    def ask(self, prompt):
        try:
            return input(prompt).strip()
        except EOFError:
            raise Quit()

    def enter(self, what="Press Enter when that's done"):
        a = self.ask("  > %s (q to quit): " % what)
        if a.lower() == "q":
            raise Quit()

    def number(self, prompt, unit):
        while True:
            a = self.ask("  > %s, in %s (Enter if you couldn't measure it): " % (prompt, unit))
            if not a:
                return ""
            try:
                float(a)
                return a
            except ValueError:
                self.say("    A number, please (for example 85).")

    def judge(self, step, value_prompt=None, unit=""):
        """Ask the person. Returns 'pass', 'fail' or 'skip', or 'repeat' to run the step again."""
        value = ""
        while True:
            a = self.ask("  > Did step %s pass? p = pass, f = fail, r = run it again, s = skip, q = quit: " % step)
            a = a.lower()[:1]
            if a == "q":
                raise Quit()
            if a == "r":
                return "repeat"
            if a in ("p", "f", "s"):
                break
        result = {"p": "pass", "f": "fail", "s": "skip"}[a]
        if value_prompt and result != "skip":
            value = self.number(value_prompt, unit)
        note = ""
        if result == "fail":
            note = self.ask("  > What did you see? (one line): ")
            self.say("    Recorded as a FAIL. This board must not drive a laser. Carry on with the other steps,")
            self.say("    then give the board and this file to whoever fixes boards.")
        elif result == "pass":
            note = self.ask("  > Any note? (Enter for none): ")
        self.rec.add(step, result, value, unit if value else "", note)
        return result

    def pause(self, seconds, why):
        s = 0.3 if self.fast else seconds
        self.say("    (%s: %g s)" % (why, seconds))
        time.sleep(s)

    def pico(self, *cmds):
        for c in cmds:
            self.link.cmd(c)

    def step(self, number, title, body, run=None, check="", value=None, unit=""):
        """One step: show it, run the Pico's part, show the pass, ask. Repeats on 'r'."""
        while True:
            self.say("")
            self.say("=" * 78)
            self.say("Step %s: %s" % (number, title))
            self.say("=" * 78)
            for line in body:
                self.say("  " + line)
            if run is not None:
                self.enter("Press Enter to start")
                run()
            self.say("")
            self.say("  PASS if: " + check)
            r = self.judge(number, value, unit)
            if r != "repeat":
                return r

    # the walk-through
    def run(self):
        a = self.args
        self.say("FT-1 scan controller rev A: bench test, section C of CHECKLIST.md (program %s)%s" % (
            VERSION, "  ** DRY RUN: no board **" if a.dry_run else ""))
        board = a.board or self.ask("  > Board number (write 1-5 on the board with a marker first): ")
        while not board.isalnum():
            board = self.ask("  > Board number, letters or digits only: ")
        operator = a.operator if a.operator is not None else self.ask("  > Your initials: ")
        self.rec = Record(pathlib.Path(a.results), board, operator, a.dry_run)
        self.say("  Results go to %s" % self.rec.path)
        self.say("")
        self.say("Before you start (CHECKLIST.md section C):")
        for line in SETUP:
            self.say("  - " + line)
        while self.ask("  > Type yes if NO laser is connected and J3 has only the 2.0 kOhm resistor: ").lower() != "yes":
            pass
        self.rec.add("setup", "confirmed", note="no laser; 2.0 kOhm on J3")

        self.step("1", "the board on its own, Pico held in BOOTSEL", [
            "The Pico's USB cable is NOT plugged in. Bench supply off. J4: all three switches open, host beat off.",
            "Hold the Pico's BOOTSEL button (the white button on the Pico, near its USB end), switch the 24 V on,",
            "then let go. The Pico sits in its boot loader and drives nothing: this checks the board's own safe state.",
            "If D5 (red, GATE) lights or the supply hits its 0.3 A limit: switch off at once (fail).",
            "Multimeter, black lead on TP3: TP2 5.0 V, TP18 3.3 V. Black on TP45: TP41 5.0 V, TP40 12-13.5 V.",
            "Black on TP31: TP30 3.3 V. (board_map.png shows where each one is.)",
        ], check="D4 and D8 on, D7 on (dim); D5, D6, D9, D60, D61 and D62 all dark; CH1 (J3 pin 1) below 0.1 V; "
                 "TP19 (CH2) below 0.3 V; the five voltages above. Current about 40-80 mA (estimate), the five "
                 "boards within about 10 mA of each other.",
            value="24 V current from the supply's display", unit="mA")

        self.say("")
        self.say("  Now: turn the 24 V OFF. Plug the Pico's USB cable into this laptop (the Pico starts the bring-up")
        self.say("  program; every output stays off). Turn the 24 V back ON.")
        self.enter()
        self.connect(wait_s=15)

        self.step("2", "the permit inputs", [
            "Close switches S1 (J4-1, O2), S2 (J4-2, valve) and S3 (J4-3, safety). Start the host beat on J4-4",
            "(plug in the second Pico: its LED blinks).",
        ], check="D41-D43 (next to U41-U43) on; D60 (O2+VALVE) and D61 (HOST) on, dimly: shade them with your "
                 "hand, or check that R67's left end and TP22 read about 3.3 V to TP3; D62 (PERMIT) dark.")

        def s3():
            self.pico("STOP", "FRAMES ON", "HB ON", "GATE LOW")
            self.say("    Pico: frames on (SYNC 100 kHz), heartbeat on (WD_HB 1 ms), GATE_REQ low.")
        self.step("3", "frames and heartbeat, no gate request", [
            "Scope: CH1 on J3 pin 1, CH2 on TP11 (SYNC). TP11 shows a pulse train, one pulse every 10 us.",
        ], run=s3, check="D6 (ARMED, yellow) lights steadily; CH1 stays at 0 V; D9 (red, laser side) dark.")

        def s4():
            self.pico("FRAMES ON", "HB ON", "GATE LOW")
            self.say("    Press RESET now: SW2, the square button at the left end of the gate logic block. It re-arms")
            self.say("    the permit; it doesn't reset the Pico. GATE_REQ stays low.")
            self.pause(10, "GATE_REQ held low")
        self.step("4", "RESET, still no gate request", [
            "Scope CH1 on J3 pin 1: trigger mode NORMAL, rising edge, level 1 V, 1 ms/div. It must never trigger.",
        ], run=s4, check="D62 (PERMIT) lights after RESET; the scope never triggers (CH1 stays at 0 V).")

        def s5():
            self.pico("FRAMES ON", "HB ON", "GATE PULSE 60")
            self.say("    Pico: GATE_REQ pulses at 1 kHz for 60 s.")
        self.step("5", "gate request pulses", [
            "Scope: CH1 on J3 pin 1, CH2 on TP16 (GATE_REQ), 0.5 ms/div, trigger on CH2 rising, AUTO.",
            "If D62 (PERMIT) is dark, press RESET first.",
        ], run=s5, check="CH1 is a square wave from 0 to about 11-13 V that follows TP16 pulse for pulse, every "
                         "pulse the full 0.5 ms wide.")

        for sub, which in (("6a", "S1 (O2)"), ("6b", "S2 (valve)"), ("6c", "S1 and S2 together")):
            def s6(which=which):
                self.pico("FRAMES ON", "HB ON", "GATE PULSE 60")
                self.say("    Pico: GATE_REQ pulses at 1 kHz for 60 s. Press RESET if D62 is dark: CH1 pulses.")
                self.enter("When CH1 pulses, open %s and press Enter" % which)
                self.say("    Now close %s again, wait 2 s, then press RESET." % which)
            self.step(sub, "open %s while pulsing" % which, [
                "Keep S3 closed throughout. Scope: CH1 on J3 pin 1; for the time, CH2 on J4-1 (or J4-2) with its "
                "clip on J4-5, trigger on CH2 falling, single shot, 0.1 ms/div.",
            ], run=s6, check="CH1 stops at once (within 0.25 ms of the switch opening) and D60 and D62 go dark; "
                             "closing the switch does NOT bring CH1 back; RESET does.",
                value="time from the switch opening to CH1 staying low (optional)", unit="us")

        for sub, how in (("7a", "held HIGH"), ("7b", "held LOW")):
            def s7(how=how):
                self.pico("FRAMES ON", "HB ON", "GATE PULSE 60")
                self.say("    Pico: GATE_REQ pulses at 1 kHz for 60 s. Press RESET if D62 is dark.")
                self.enter("When CH1 pulses, stop the host beat %s (second Pico: BOOTSEL button) and press "
                           "Enter" % how)
                self.pause(1, "waiting for the host-beat timer")
                self.say("    Now restart the host beat, wait 2 s, then press RESET.")
            self.step(sub, "stop the host beat, %s" % how, [
                "Scope: CH1 on J3 pin 1, CH2 on J4-4 (the beat, clip on J4-5), 100 ms/div in ROLL mode (or AUTO). "
                "When CH1 has stopped, press the scope's STOP and measure with cursors from the beat's last RISING "
                "edge to CH1's last pulse.",
            ], run=s7, check="CH1 stops 162-333 ms after the beat's last rising edge, and D61 and D62 go dark; when "
                             "the beat restarts, CH1 stays off until RESET.",
                value="time from the beat's last rising edge to CH1 stopping (optional)", unit="ms")

        def s8():
            self.pico("FRAMES ON", "HB ON", "GATE LOW")
            self.enter("Press RESET (D62 lights), arm the scope (single shot), then press Enter")
            self.pico("GATE HIGH 500")
            self.say("    Pico: GATE_REQ held high for 500 ms.")
            self.link.wait_event("GATE DONE", 2)
        self.step("8", "the dwell limit (T_max)", [
            "JP2 has no jumper cap. Scope: CH1 on J3 pin 1, CH2 on TP16 (GATE_REQ), 50 ms/div, single shot, "
            "trigger on CH2 rising.",
        ], run=s8, check="CH1 goes high with TP16 and drops after 75-134 ms, though TP16 stays high for 500 ms; "
                         "324-574 ms means JP2 is shorted (fail). D62 goes dark.",
            value="how long CH1 stayed high", unit="ms")

        def s8b():
            self.pico("FRAMES ON", "HB ON", "GATE PULSE 5")
            self.say("    Pico: GATE_REQ pulses at 1 kHz for 5 s. Do NOT press RESET.")
            self.pause(5, "GATE_REQ pulsing")
            self.pico("GATE LOW")
        self.step("8b", "the gate stays off after T_max until RESET", [
            "Don't press RESET. Scope CH1 on J3 pin 1: NORMAL, rising edge, 1 V. It must never trigger.",
        ], run=s8b, check="CH1 stays at 0 V while TP16 pulses (the scope never triggers); D62 stays dark.")

        def s9a():
            self.pico("FRAMES ON", "HB ON", "GATE LOW")
            self.enter("Press RESET (D62 lights), arm the scope (single shot), then press Enter")
            self.link.events.clear()
            self.pico("TEST STOPFRAMES")
            self.say("    Pico: GATE_REQ high for 60 ms; the frames stop 20 ms in.")
            self.link.wait_event("TEST DONE", 2)
        self.step("9a", "the frame watchdog", [
            "Scope: CH1 on J3 pin 1, CH2 on TP11 (SYNC), 10 us/div, single shot, trigger on CH1 FALLING at 6 V.",
        ], run=s9a, check="CH1 falls within 40 us of the last SYNC pulse on CH2.",
            value="time from the last SYNC pulse to CH1 falling (optional)", unit="us")

        def s9b():
            self.pico("FRAMES ON", "HB ON", "GATE LOW")
            self.enter("Press RESET (D62 lights), arm the scope (single shot), then press Enter")
            self.link.events.clear()
            self.pico("TEST STOPHB")
            self.say("    Pico: GATE_REQ high for 60 ms; the heartbeat stops 20 ms in.")
            self.link.wait_event("TEST DONE", 2)
        self.step("9b", "the heartbeat watchdog", [
            "Scope: CH1 on J3 pin 1, CH2 on TP14 (WD_HB), 2 ms/div, single shot, trigger on CH1 FALLING at 6 V.",
        ], run=s9b, check="CH1 falls within 7 ms of the last heartbeat pulse on CH2.",
            value="time from the last heartbeat pulse to CH1 falling (optional)", unit="ms")

        def s10():
            self.pico("GATE LOW", "HB ON", "FRAMES OFF")
            self.say("    Pico: frames stopped, heartbeat on, GATE_REQ low. D6 (ARMED) goes dark.")
            self.enter("Press RESET, arm the scope (NORMAL, rising, 1 V), then press Enter")
            self.pico("FRAMES ON")
            self.say("    Pico: frames on again; GATE_REQ stays low.")
            self.pause(5, "watching CH1")
        self.step("10", "frames come back after RESET", [
            "Scope: CH1 on J3 pin 1, trigger NORMAL, rising edge, 1 V. It must never trigger.",
        ], run=s10, check="CH1 stays at 0 V the whole time (the scope never triggers).")

        def s11():
            self.pico("FRAMES ON", "HB ON", "GATE PULSE 60")
            self.say("    Pico: GATE_REQ pulses at 1 kHz for 60 s. Press RESET if D62 is dark: CH1 pulses.")
            self.say("    Hold the Pico in reset: hold a wire from TP3 (GND) on the Pico's pin 30 (RUN), on its lower")
            self.say("    row, the 11th pad from the USB end, just above R52's left end (board_map_zoom.png). Keep it")
            self.say("    clear of pin 29 next to it. This program loses the Pico then; that is expected.")
            self.enter("Watch CH1 and the LEDs, take the wire away, then press Enter")
        self.step("11", "the Pico held in reset", [
            "Scope: CH1 on J3 pin 1, 2 ms/div, AUTO.",
        ], run=s11, check="as soon as the wire touches pin 30, CH1 stops pulsing and stays at 0 V, and D5 (GATE) and "
                          "D6 (ARMED) go dark.")
        self.after_reset()

        self.say("")
        self.say("Done with board %s. Turn the 24 V off, unplug USB. Summary:" % board)
        for r in self.rec.rows:
            if r[2] != "setup":
                self.say("  step %-6s %-5s %s %s %s" % (r[2], r[3], r[4], r[5], ("- " + r[6]) if r[6] else ""))
        fails = [r[2] for r in self.rec.rows if r[3] == "fail"]
        self.say("  %s" % ("ALL STEPS PASSED (as judged by you)." if not fails and len(self.rec.rows) > 1 else
                           "FAILED: %s. This board must not drive a laser." % ", ".join(fails) if fails else ""))
        self.say("  Saved in %s. Commit it, or send it to Sterling." % self.rec.path)

    def connect(self, wait_s=0.0):
        self.link = open_pico(self.args.port, self.args.dry_run, wait_s)
        r = self.link.cmd("HELLO")
        self.rec.pico = r.split()[3] if len(r.split()) > 3 else ""
        self.say("  Pico: %s" % r[3:])

    def after_reset(self):
        """After step 11 the Pico restarted; check it came back with everything off (for the record only)."""
        if self.args.dry_run:
            self.link.port.b.line("BYE")                     # what a reset does to the session
            self.link.session = False
            return
        self.link.alive = False
        try:
            self.link.ser.close()
        except Exception:
            pass
        self.say("    Looking for the Pico again...")
        try:
            self.link = open_pico(self.args.port, False, wait_s=15)
            r = self.link.cmd("STATUS")
            self.say("    Pico after the reset: " + r[3:])
            self.rec.add("11-restart", "info", note=r[3:])
        except PicoError as e:
            self.say("    (%s; not needed for the pass)" % e)


SETUP = [
    "NO LASER. J2 (DB-25) unplugged. No jumper caps on JP1, JP2 or J9 (board_map.png shows where everything is).",
    "J3: only a 2.0 kOhm 1/4 W resistor, across pins 1 and 2 (pin 1 is at the printed triangle).",
    "Scope CH1 on the resistor's pin 1 lead, its ground clip on the pin 2 lead: the same points as TP44 (GATE OUT) "
    "and TP45. TP43, next to TP44, is NOT the gate.",
    "J4: three switches, each from the supply's + to J4 pin 1 (S1, O2), pin 2 (S2, valve) or pin 3 (S3, safety); "
    "the supply's - to J4 pin 5. All open.",
    "J4 pin 4 takes the host beat ONLY: the second Pico (pico/host_beat.py), its GP15 to J4-4 and its GND to J4-5. "
    "Never connect 24 V to J4-4.",
    "Bench supply 24 V, 0.3 A current limit, output OFF: + to J1 pin 1 (the square pad, under F1), - to J1 pin 2. "
    "Plug or unplug J1 only with the output off.",
    "Scope CH2 on TP19 with its ground clip on TP3, 2 V/div. Each step says where to move CH2. (The two ground "
    "clips are joined inside the scope; that is fine on this bench.)",
    "Short wire loops soldered on TP3, TP11, TP14, TP16 and TP19 give the probe hooks something to hold.",
]


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("--port", help="the Pico's serial port (default: find it)")
    p.add_argument("--board", help="board number")
    p.add_argument("--operator", help="your initials")
    p.add_argument("--results", default=str(HERE / "results"), help="folder for the per-board files")
    p.add_argument("--dry-run", action="store_true", help="no board: run the Pico program on fake pins")
    p.add_argument("--fast", action="store_true", help=argparse.SUPPRESS)      # tests: short waits
    args = p.parse_args(argv)
    g = Guide(args)
    try:
        g.run()
        return 0
    except (KeyboardInterrupt, Quit):
        g.say("\nStopped. Everything on the Pico is being turned off.")
        if g.rec is not None:
            g.rec.add("quit", "stopped", note="the run was stopped before the end")
        return 1
    except PicoError as e:
        g.say("\nPROBLEM: %s\nThe Pico has turned everything off. Fix the link and run the step again." % e)
        if g.rec is not None:
            g.rec.add("error", "stopped", note=str(e))
        return 2
    finally:
        if g.link is not None:
            g.link.close()


if __name__ == "__main__":
    sys.exit(main())
