"""bench_stroke.py: MicroPython for a Pico 2 (or RP2040) that runs the BYU-built recoater for bench tests T1 and T2.

It drives the CL42T closed-loop driver by step and direction, homes on the inductive switch, runs T1's stop-and-read
strokes (the operator reads the indicator, types the reading or presses the button) and T2's endurance loop (dose,
spread, return, a home check every 100 strokes, a pause for the powder every 300), and logs CSV rows in the formats of
data/t1_blade.csv and data/t2_endurance.csv: printed over USB and appended to a file on the Pico.

Copy it to the Pico as main.py (or run it from Thonny, which also sets the Pico's clock), then type commands at the
prompt ("help" lists them). Set everything in the CONFIG block first. Nothing here is a safety function.

Wiring (bare Pico on a breadboard, BOARD = False):
- PUL and DIR into the CL42T through a 5 V buffer (74AHCT125, or the SN74ACT126 the board uses), single-ended, each
  minus pin on the buffer's ground; the CL42T's S3 switch on 5 V. A 3.3 V pin can't drive its 5 V inputs directly.
- ENA left unconnected: the CL42T is then enabled and holds (custom-pcbs README, open check 1).
- The 24 V inductive switches and ALM through an opto module (PC817 class) or the board's ISO1212s, never straight
  into a Pico pin. Check every input's level with the "pins" command before the first move.
- A push button from the button pin to GND (the internal pull-up holds it high).
- Optional: an ACS724 carrier (5 V, +-5 A) in the CL42T's 48 V feed, its output through 10k/20k into the ADC pin.
"""
import gc
import sys
import time

import rp2
from machine import ADC, Pin

try:
    import select
except ImportError:          # older ports
    import uselect as select

# ------------------------------------------------------------------------------------------------- CONFIG
BOARD = False            # True: the piston and hopper board (custom-pcbs README pin map); False: a bare Pico
STAGE = "byu"            # the stage column in the logs
OPERATOR = "--"          # initials; or type "op XY"

PIN_STEP = 10            # GP10 STEP (board: through the SN74ACT126)
PIN_DIR = 11             # GP11 DIR
PIN_HOME = 6             # GP6 home switch, at the left (minus) end
PIN_OT = 8               # GP8 over-travel switch, at the right (plus) end; None if not fitted
PIN_ALM = 20             # GP20 the CL42T's ALM output; None to ignore it
PIN_BUTTON = 9           # GP9: the continue button (board: IN_SPARE, a 24 V input)
PIN_VIB = 16             # GP16 the hopper's vibrator: a MOSFET gate (bare Pico) or the DRV8876's IN1 (board)
PIN_VIB_IN2 = 17 if BOARD else None      # the DRV8876's IN2: with IN1 high, IN2 high brakes the motor
PIN_VIB_SLEEP = 18 if BOARD else None    # the DRV8876's nSLEEP, held high
PIN_I = 27               # GP27 (ADC1): the CL42T's 48 V feed current; None if there's no sensor
PIN_OUT_EN = 15 if BOARD else None       # the board's buffer enable
PIN_PWR_OK = 13 if BOARD else None       # the board's isolated 5 V: no output is enabled while it is low
PIN_WDI = 22 if BOARD else None          # the board's TPS3823 watchdog (with JP1 fitted it resets the Pico in 1.6 s)

HOME_ACTIVE = 1 if BOARD else 0      # pin level with the flag in front of the home switch (PNP N.O.; a PC817 inverts)
OT_ACTIVE = 0 if BOARD else 1        # pin level when the over-travel trips (PNP N.C., DW-AS-624)
ALM_ACTIVE = 0                       # pin level in alarm: CHECK IT (power up with the encoder cable unplugged)
BUTTON_ACTIVE = 1 if BOARD else 0
DIR_PLUS = 1                         # DIR level that moves the carriage to +x (toward the right park)

LEAD_MM = 10.0           # ball-screw lead: 10 (SFU1610, McMaster 4566N101) or 4 (SFU1204)
STEPS_PER_REV = 1600     # the CL42T's pulse/rev switches: set the same number on the driver
TRAVEL_MM = 160.0        # stage travel from the home edge (stage 0) to the over-travel side: measure it
X_OFFSET_MM = 69.95      # stage mm = machine x + this. Set with "setx0" (saved in x0.txt); 69.95 is the Zaber's
SOFT_MARGIN_MM = 1.0     # moves stay this far inside 0 .. TRAVEL_MM

PARK_L, PARK_R = -64.0, 76.5                 # T3 hopper parks, machine x (config.py PARKS["t3"])
POINTS = {"L": -45.0, "C": 0.0, "R": 45.0, "E1": 0.0, "E2": 0.0}   # T1 read points (E1, E2: the roll check)
SPREAD = 40.0            # mm/s (config.py Motion.spread_speed); T1's like-for-like run uses 26
RETURN = 104.0           # mm/s (config.py Motion.return_speed)
ACCEL = 1000.0           # mm/s2 (config.py Motion.recoater_accel, an estimate)
V_START = 2.0            # mm/s, the speed each ramp starts from
SETTLE_S = 1.0           # T1: wait after each stop before reading
HOME_SEEK = 10.0         # mm/s, first homing: toward the switch
HOME_APPROACH = 1.0      # mm/s, the last approach that times the edge
HOME_BACKOFF = 3.0       # mm
HOME_TOL_MM = 0.10       # T2's mark: the edge stays within this of the first homing
DOSE_S = 0.15            # vibrator on-time a stroke (config.py DOSE_S["t3"]); 0: no dosing
DOSE_LEAD_S = 0.05       # the stroke starts this long after the vibrator (config.py Motion.dose_lead_s)
I_V_PER_A = 0.4 * 2 / 3  # ACS724-05AB: 400 mV/A, then the 10k/20k divider
I_ZERO_V = 2.5 * 2 / 3   # its zero (5 V / 2, divided); "zero" measures it with the 48 V off (saved in izero.txt)
PIO_FREQ = 5_000_000     # step generator clock: one count is 0.2 us
SEG_T = 0.002            # s, the ramp is cut into constant-speed pieces about this long
# -------------------------------------------------------------------------------------------- end of CONFIG

SPM = STEPS_PER_REV / LEAD_MM       # steps per mm
D_MIN, D_MAX, N_MAX = 10, 65535, 16384


class MoveError(Exception):
    pass


def _pin_in(n, pull=None):
    return None if n is None else Pin(n, Pin.IN, pull)


home_pin = _pin_in(PIN_HOME)
ot_pin = _pin_in(PIN_OT)
alm_pin = _pin_in(PIN_ALM, None if BOARD else Pin.PULL_UP)
btn_pin = _pin_in(PIN_BUTTON, None if BOARD else Pin.PULL_UP)
pwr_pin = _pin_in(PIN_PWR_OK)
adc = None if PIN_I is None else ADC(Pin(PIN_I))
wdi = None if PIN_WDI is None else Pin(PIN_WDI, Pin.OUT, value=0)
dir_pin = None
vib = vib2 = None
sm = None


# The step generator: each 30-bit word is one constant-speed piece (count - 1 in bits 0-13, half-period in bits 14-29),
# so a word always fits a MicroPython small int and feeding the FIFO allocates nothing. Period = (2 d + 7) counts.
@rp2.asm_pio(set_init=rp2.PIO.OUT_LOW, out_shiftdir=rp2.PIO.SHIFT_RIGHT)
def _step_pio():
    pull(block)
    out(x, 14)
    label("step")
    set(pins, 1)
    mov(y, osr)
    label("hi")
    jmp(y_dec, "hi")
    set(pins, 0)
    mov(y, osr)
    label("lo")
    jmp(y_dec, "lo")
    jmp(x_dec, "step")
    push(noblock)


def _sm_start():
    global sm
    sm = rp2.StateMachine(0, _step_pio, freq=PIO_FREQ, set_base=Pin(PIN_STEP))
    sm.active(1)


def _sm_abort():
    """Stop at once (the step pin is left low), then re-init: that clears both FIFOs."""
    sm.active(0)
    sm.exec("set(pins, 0)")
    sm.init(_step_pio, freq=PIO_FREQ, set_base=Pin(PIN_STEP))
    sm.active(1)


_wd_t = 0


def kick():
    global _wd_t
    if wdi is not None and time.ticks_diff(time.ticks_ms(), _wd_t) > 100:
        wdi.toggle()
        _wd_t = time.ticks_ms()


def nap(s):
    t_end = time.ticks_add(time.ticks_ms(), int(s * 1000))
    while time.ticks_diff(t_end, time.ticks_ms()) > 0:
        kick()
        time.sleep_ms(20)


def outputs_on():
    """The board's rule: no output is driven until its isolated 5 V is up (PWR_OK)."""
    global dir_pin, vib, vib2
    if pwr_pin is not None:
        print("waiting for PWR_OK (24 V on?)")
        while not pwr_pin.value():
            kick()
            time.sleep_ms(50)
    dir_pin = Pin(PIN_DIR, Pin.OUT, value=0)
    vib = None if PIN_VIB is None else Pin(PIN_VIB, Pin.OUT, value=0)
    vib2 = None if PIN_VIB_IN2 is None else Pin(PIN_VIB_IN2, Pin.OUT, value=1 if BOARD else 0)
    if PIN_VIB_SLEEP is not None:
        Pin(PIN_VIB_SLEEP, Pin.OUT, value=1)
    if PIN_OUT_EN is not None:
        Pin(PIN_OUT_EN, Pin.OUT, value=1)
    _sm_start()


def vib_run():
    if vib is not None:
        vib.value(1)
        if vib2 is not None:
            vib2.value(0)


def vib_brake():
    if vib is not None:
        if vib2 is not None:
            vib.value(1)
            vib2.value(1)          # both high: the DRV8876 brakes
        else:
            vib.value(0)


def home_on():
    return home_pin is not None and home_pin.value() == HOME_ACTIVE


def ot_on():
    return ot_pin is not None and ot_pin.value() == OT_ACTIVE


def alm_on():
    return alm_pin is not None and ALM_ACTIVE is not None and alm_pin.value() == ALM_ACTIVE


def btn_on():
    return btn_pin is not None and btn_pin.value() == BUTTON_ACTIVE


# ---------------------------------------------------------------------------------------------- planning
def _delay(period_s):
    d = int((period_s * PIO_FREQ - 7) / 2 + 0.5)
    return D_MIN if d < D_MIN else (D_MAX if d > D_MAX else d)


def _word(count, period_s):
    return (_delay(period_s) << 14) | (count - 1)


_plans = {}


def plan(n, v, a=ACCEL, v0=V_START):
    """plan_move, cached: T1 and T2 repeat the same few moves, so each is planned once (and a dose's lead time
    isn't stretched by the planning)."""
    key = (n, v, a, v0)
    if key not in _plans:
        if len(_plans) > 24:
            _plans.clear()
        _plans[key] = plan_move(n, v, a, v0)
    return _plans[key]


def plan_move(n, v, a=ACCEL, v0=V_START):
    """A trapezoidal move of n steps (n > 0): cruise v mm/s, acceleration a mm/s2, starting and ending at v0 mm/s.
    Returns (words, seconds). The ramp is cut at whole steps, so the step times match the ideal ramp at every cut."""
    V, A = v * SPM, a * SPM
    V0 = min(v0, v) * SPM
    n_full = int((V * V - V0 * V0) / (2 * A))
    tri = 2 * n_full >= n
    n_acc = n // 2 if tri else n_full
    ramp, k = [], 0
    t_of = lambda s: ((V0 * V0 + 2 * A * s) ** 0.5 - V0) / A
    while k < n_acc:
        g = int((V0 * V0 + 2 * A * k) ** 0.5 * SEG_T)
        g = 1 if g < 1 else (n_acc - k if g > n_acc - k else g)
        g = N_MAX if g > N_MAX else g
        ramp.append((g, (t_of(k + g) - t_of(k)) / g))
        k += g
    vc = (V0 * V0 + 2 * A * n_acc) ** 0.5 if tri else V
    vc = vc if vc > 0 else V
    words, secs = [], 0.0
    for g, p in ramp:
        words.append(_word(g, p))
        secs += g * p
    left = n - 2 * n_acc
    while left > 0:
        c = N_MAX if left > N_MAX else left
        words.append(_word(c, 1.0 / vc))
        secs += c / vc
        left -= c
    for g, p in reversed(ramp):
        words.append(_word(g, p))
        secs += g * p
    return words, secs


# ------------------------------------------------------------------------------------------------ motion
pos = 0            # steps from the home edge
homed = False


def stage_of(x):
    return x + X_OFFSET_MM


def x_now():
    return pos / SPM - X_OFFSET_MM


def _feed(words, direction, homing=False, sample=False, vib_off=None):
    """Run a planned move. Polls the switches, ALM and the vibrator's off time; averages the current if asked.
    Returns (adc_sum, adc_n). On ALM, over-travel or an unexpected home switch it stops at once and raises."""
    gc.collect()
    dir_pin.value(DIR_PLUS if direction > 0 else 1 - DIR_PLUS)
    time.sleep_us(50)
    n, i, done, s_sum, s_n, why = len(words), 0, 0, 0, 0, None
    t_next = time.ticks_us()
    while done < n:
        while i < n and sm.tx_fifo() < 4:
            sm.put(words[i])
            i += 1
        while sm.rx_fifo():
            sm.get()
            done += 1
        if alm_on():
            why = "ALM"
        elif direction > 0 and ot_on():
            why = "OT"
        elif direction < 0 and not homing and home_on():
            why = "HOME"
        if why:
            break
        if sample and s_n < 15000 and time.ticks_diff(time.ticks_us(), t_next) >= 0:
            s_sum += adc.read_u16()
            s_n += 1
            t_next = time.ticks_add(t_next, 250)
        if vib_off is not None and time.ticks_diff(time.ticks_ms(), vib_off) >= 0:
            vib_brake()
            vib_off = None
        kick()
    if vib_off is not None:
        vib_brake()
    if why:
        _sm_abort()
        global homed
        homed = False
        raise MoveError(why)
    return s_sum, s_n


def move_steps(steps, v, sample=False, vib_off=None):
    global pos
    if steps == 0:
        return 0, 0
    words, _ = plan(abs(steps), v)
    r = _feed(words, 1 if steps > 0 else -1, sample=sample and adc is not None, vib_off=vib_off)
    pos += steps
    return r


def move_x(x, v, sample=False, vib_off=None):
    """Move the hopper's center to machine x at v mm/s. Needs a homed stage; keeps inside the soft limits."""
    if not homed:
        raise MoveError("not homed: type home")
    s = stage_of(x)
    if s < SOFT_MARGIN_MM or s > TRAVEL_MM - SOFT_MARGIN_MM:
        raise MoveError("x %.2f is stage %.2f mm, outside 0..%.1f: check X_OFFSET_MM and TRAVEL_MM" % (x, s, TRAVEL_MM))
    return move_steps(int(round(s * SPM)) - pos, v, sample, vib_off)


def _creep_to_edge(max_mm):
    """Step toward home one step at a time at HOME_APPROACH until the switch sees the flag. Exact count, no abort."""
    global pos
    word = _word(1, 1.0 / (HOME_APPROACH * SPM))
    dir_pin.value(1 - DIR_PLUS)
    time.sleep_us(50)
    for _ in range(int(max_mm * SPM)):
        if home_on():
            return True
        if alm_on():
            raise MoveError("ALM")
        sm.put(word)
        while not sm.rx_fifo():
            pass
        sm.get()
        pos -= 1
        kick()
    return home_on()


def home():
    """First homing: seek the switch, back off, creep onto its edge, and call the edge stage 0."""
    global pos, homed
    homed = False
    if home_on():                                   # start off the switch
        move_steps(int(HOME_BACKOFF * SPM), HOME_SEEK)
    try:                                            # seek: a long move toward home that the switch stops
        words, _ = plan(int(TRAVEL_MM * 1.1 * SPM), HOME_SEEK)
        dir_pin.value(1 - DIR_PLUS)
        time.sleep_us(50)
        i, n = 0, len(words)
        while not home_on():
            if i < n and sm.tx_fifo() < 4:
                sm.put(words[i])
                i += 1
            while sm.rx_fifo():
                sm.get()
            if alm_on():
                raise MoveError("ALM")
            if i >= n and sm.tx_fifo() == 0 and not home_on():
                nap(0.2)
                if not home_on():
                    raise MoveError("home switch not found in %.0f mm" % (TRAVEL_MM * 1.1))
            kick()
    finally:
        _sm_abort()
    move_steps(int(HOME_BACKOFF * SPM), HOME_SEEK)
    if home_on():
        raise MoveError("still on the switch after backing off %.1f mm" % HOME_BACKOFF)
    if not _creep_to_edge(HOME_BACKOFF * 2):
        raise MoveError("edge not found")
    pos = 0
    homed = True
    return 0.0


def home_check():
    """T2's lost-position check: go to 2 mm inside the edge in the current frame, creep onto it, return the edge in
    mm of that frame (0 if nothing slipped). Keeps the frame, so slips anywhere in the chain add up."""
    global homed
    if not homed:
        raise MoveError("not homed")
    move_steps(int(2.0 * SPM) - pos, RETURN)
    if home_on():
        homed = False
        raise MoveError("home switch already on 2 mm inside its edge: position lost by more than 2 mm")
    if not _creep_to_edge(4.0):
        homed = False
        raise MoveError("edge not within 2 mm of where it was: position lost")
    return pos / SPM


# --------------------------------------------------------------------------------------------------- I/O
_poll = select.poll()
_poll.register(sys.stdin, select.POLLIN)
_logf = None


def stamp():
    t = time.localtime()
    return "%02d:%02d:%02d" % (t[3], t[4], t[5])


def log_open(name, header):
    global _logf
    if _logf:
        _logf.close()
    new = True
    try:
        open(name).close()
        new = False
    except OSError:
        pass
    _logf = open(name, "a")
    if new:
        _logf.write(header + "\n")
    print(header)


def log(row):
    """Only call at rest: a flash write stalls the CPU, which would starve the step FIFO mid-move."""
    print(row)
    if _logf:
        _logf.write(row + "\n")
        _logf.flush()


_last_ch = ""   # the last character read, kept between prompts: a terminal may end a line with CR LF


def wait_continue(prompt):
    """Wait for the button (returns '') or a typed line (returns it, stripped). Kicks the watchdog meanwhile.
    CR, LF or CR LF ends a line; the LF of a CR LF pair is skipped even when it arrives at the next prompt."""
    global _last_ch
    print(prompt)
    buf = ""
    while True:
        kick()
        if btn_on():
            time.sleep_ms(30)
            if btn_on():
                while btn_on():
                    kick()
                    time.sleep_ms(10)
                return ""
        if _poll.poll(0):
            ch = sys.stdin.read(1)
            if not ch:              # an empty read (a closed stream) isn't Enter: keep waiting for the button
                time.sleep_ms(5)
                continue
            prev, _last_ch = _last_ch, ch
            if ch == "\n" and prev == "\r":
                continue
            if ch in "\r\n":
                print()
                return buf.strip()
            if ch in "\x08\x7f":
                buf = buf[:-1]
            else:
                buf += ch
                sys.stdout.write(ch)
        time.sleep_ms(5)


def ask_reading(prompt):
    """A typed number is the reading in um; Enter or the button means 'written on paper'; q aborts."""
    while True:
        s = wait_continue(prompt)
        if s.lower() == "q":
            raise KeyboardInterrupt
        if s == "":
            return ""
        try:
            return "%g" % float(s)
        except ValueError:
            print("type a number in um, Enter, or q")


def read_current(seconds=0.2):
    if adc is None:
        return ""
    s, n, t_end = 0, 0, time.ticks_add(time.ticks_ms(), int(seconds * 1000))
    while time.ticks_diff(t_end, time.ticks_ms()) > 0:
        s += adc.read_u16()
        n += 1
        time.sleep_us(250)
    return amps(s, n)


def amps(s, n):
    if not n:
        return ""
    return "%.4f" % ((s / n * 3.3 / 65535 - I_ZERO_V) / I_V_PER_A)


# ------------------------------------------------------------------------------------------------- tests
T1_HEADER = "test,stage,run,point,kind,stroke,reading_um,stop_mm,time,operator,notes"
T2_HEADER = "test,stage,run,stroke,event,t_s,x_mm,home_edge_mm,i_rest_A,i_spread_A,i_return_A,alarm,time,operator,notes"


def stroke(spread=SPREAD, ret=RETURN, stop_at=None, dose=False):
    """One stroke from the left park: (stop at x, return), on to the right park, back at ret. dose: the vibrator runs
    DOSE_S at the left park first and brakes during the move out, as in FT-1 and T2 (T1b's dosing run)."""
    move_x(PARK_L, ret)
    off = None
    if dose and DOSE_S > 0:
        vib_run()
        off = time.ticks_add(time.ticks_ms(), int(DOSE_S * 1000))
        time.sleep_ms(int(DOSE_LEAD_S * 1000))
    if stop_at is not None:
        move_x(stop_at, spread, vib_off=off)
        return
    move_x(PARK_R, spread, vib_off=off)
    move_x(PARK_L, ret)


def warmup(n=50, spread=SPREAD, ret=RETURN):
    print("warm-up: %d strokes at %g/%g mm/s" % (n, spread, ret))
    for k in range(n):
        stroke(spread, ret)
        if k % 10 == 9:
            print("  %d" % (k + 1))


def every(n=60, period=30.0, spread=SPREAD, ret=RETURN):
    """T3's hold: one full stroke every period seconds, n times (60 x 30 s = the 30 min hold)."""
    for k in range(n):
        t = time.ticks_ms()
        stroke(spread, ret)
        print("stroke %d/%d at %s" % (k + 1, n, stamp()))
        rest = period - time.ticks_diff(time.ticks_ms(), t) / 1000
        if rest > 0:
            nap(rest)


def t1(run, points="L C R E1 E2", n=20, spread=SPREAD, ret=RETURN, warm=50, masters=3, dose=False):
    """T1: per point, the master read before and after, and n stop-and-read strokes approached from the left.
    dose: a dose at the left park before each stroke (T1b's dosing run: does the seat come back after the vibrator?)."""
    log_open("t1_%s.csv" % run, T1_HEADER)
    if warm:
        warmup(warm, spread, ret)
    for p in points.split():
        x = POINTS[p]
        move_x(PARK_L, ret)
        wait_continue("\nPOINT %s (x = %+.1f): %sset the indicator under it, then press the button" % (
            p, x, {"E1": "move the gauge block to the cord's first end, ", "E2": "move the gauge block to the "
                   "cord's other end (back to the middle after this point), "}.get(p, "")))
        for k in range(masters):
            r = ask_reading("  master %s before, read %d/%d: type um (or Enter)" % (p, k + 1, masters))
            log("T1,%s,%s,%s,master,0,%s,,%s,%s," % (STAGE, run, p, r, stamp(), OPERATOR))
        wait_continue("  remove the master and retract the tip, then press the button: the strokes start")
        for k in range(1, n + 1):
            stroke(spread, ret, stop_at=x, dose=dose)
            nap(SETTLE_S)
            r = ask_reading("  %s stroke %d/%d at x %+.1f: tip onto the target, read, retract; type um" % (p, k, n, x))
            log("T1,%s,%s,%s,target,%d,%s,%.4f,%s,%s,%g/%g mm/s%s" % (STAGE, run, p, k, r, pos / SPM, stamp(),
                                                                        OPERATOR, spread, ret,
                                                                        "; dose %gs" % DOSE_S if dose else ""))
            move_x(PARK_R, spread)
            move_x(PARK_L, ret)
        for k in range(masters):
            r = ask_reading("  master %s after, read %d/%d: type um (or Enter)" % (p, k + 1, masters))
            log("T1,%s,%s,%s,master,%d,%s,,%s,%s," % (STAGE, run, p, n, r, stamp(), OPERATOR))
    print("T1 %s done: copy t1_%s.csv off the Pico into data/" % (run, run))


def t2(run, strokes=3000, home_every=100, pause_every=300, spread=SPREAD, ret=RETURN, dose=True, start=1):
    """T2: the endurance loop. start > 1 resumes a run (the file is appended). Typing q at any pause stops it for the
    day; it prints the command that resumes it."""
    log_open("t2_%s.csv" % run, T2_HEADER)
    t0 = time.ticks_ms()
    ts = lambda: "%.1f" % (time.ticks_diff(time.ticks_ms(), t0) / 1000)

    def stop(answer, k):
        if answer.lower() not in ("q", "quit"):
            return False
        log("T2,%s,%s,%d,pause,%s,%.3f,,,,,0,%s,%s,stopped for the day" % (STAGE, run, k, ts(), x_now(), stamp(),
                                                                           OPERATOR))
        print("T2 stopped after stroke %d. To resume: t2 %s %d %d %d%s" % (k, run, strokes, k + 1, pause_every,
                                                                          "" if dose else " nodose"))
        return True

    edge = home() if start == 1 else home_check()
    log("T2,%s,%s,%d,home,%s,%.3f,%.4f,,,,0,%s,%s,%s" % (STAGE, run, start - 1, ts(), x_now(), edge, stamp(),
                                                         OPERATOR, "first homing" if start == 1 else "resume"))
    k = start
    while k <= strokes:
        try:
            move_x(PARK_L, ret)
            i_rest = read_current()
            off = None
            if dose and DOSE_S > 0:
                vib_run()
                off = time.ticks_add(time.ticks_ms(), int(DOSE_S * 1000))
                time.sleep_ms(int(DOSE_LEAD_S * 1000))
            sa = move_x(PARK_R, spread, sample=True, vib_off=off)
            sb = move_x(PARK_L, ret, sample=True)
            log("T2,%s,%s,%d,stroke,%s,%.3f,,%s,%s,%s,0,%s,%s," % (STAGE, run, k, ts(), x_now(), i_rest, amps(*sa),
                                                                   amps(*sb), stamp(), OPERATOR))
            if k % home_every == 0:
                e = home_check()
                bad = abs(e) > HOME_TOL_MM
                log("T2,%s,%s,%d,home,%s,%.3f,%.4f,,,,0,%s,%s,%s" % (STAGE, run, k, ts(), x_now(), e, stamp(),
                                                                     OPERATOR, "OVER TOLERANCE" if bad else ""))
                if bad and stop(wait_continue("home edge %.4f mm off: inspect, then press the button to go on "
                                              "(or type q to stop)" % e), k):
                    return
            if k % pause_every == 0 and k < strokes:
                log("T2,%s,%s,%d,pause,%s,%.3f,,,,,0,%s,%s,powder back" % (STAGE, run, k, ts(), x_now(), stamp(),
                                                                         OPERATOR))
                if stop(wait_continue("stroke %d: put the powder back (%s), close the box, press the button (or type "
                                      "q to stop for the day)" % (k, "the hopper" if dose else "the tray's left end")),
                        k):
                    return
            if _poll.poll(0) and sys.stdin.read(1) in ("p", "P"):   # not "pP": an empty read is in every string
                nap(0.05)
                while _poll.poll(0):            # drop the line end the terminal sends after the p (Thonny: CR LF)
                    if not sys.stdin.read(1):
                        break
                if stop(wait_continue("paused at stroke %d: press the button to go on (or type q to stop for the "
                                      "day)" % k), k):
                    return
            k += 1
        except MoveError as e:
            vib_brake()
            log("T2,%s,%s,%d,alarm,%s,,,,,,1,%s,%s,%s" % (STAGE, run, k, ts(), stamp(), OPERATOR,
                                                           str(e).replace(",", ";")))
            wait_continue("STOPPED at stroke %d (%s). Fix it, then press the button to home and go on" % (k, e))
            edge = home()
            log("T2,%s,%s,%d,home,%s,%.3f,%.4f,,,,0,%s,%s,re-homed after the stop" % (STAGE, run, k, ts(),
                                                                                      x_now(), edge, stamp(), OPERATOR))
    log("T2,%s,%s,%d,end,%s,%.3f,,,,,0,%s,%s," % (STAGE, run, strokes, ts(), x_now(), stamp(), OPERATOR))


# ------------------------------------------------------------------------------------------------- shell
def _load(name, default):
    try:
        with open(name) as f:
            return float(f.read())
    except (OSError, ValueError):
        return default


def _save(name, value):
    with open(name, "w") as f:
        f.write("%.4f" % value)


HELP = """commands:
  pins                 print the inputs (check each switch's level with the flag in front of it)
  home                 first homing (edge = stage 0)
  setx0                with the hopper's center over the x = 0 mark: save X_OFFSET_MM
  goto X [V]           hopper center to machine x (mm) at V mm/s
  jog D                move D mm at 5 mm/s
  zero                 with the 48 V OFF: save the current sensor's zero
  warm [N] [S] [R]     N full strokes (default 50) at S/R mm/s
  t1 RUN [S] [R]       T1, points L C R E1 E2, 20 strokes each (S/R default 40/104; 26 26 for the slow run)
  t1p RUN L,C [S] [R] [dose]  T1 at the points named, no warm-up (to redo a point); dose: the vibrator's
                       dose at the left park before each stroke (T1b: t1p byu-dose C 40 104 dose)
  t2 RUN [N] [START] [PAUSE] [nodose]  T2, N strokes (3000); START > 1 resumes; a pause every PAUSE strokes
                       (300); nodose: the vibrator stays off (AlSi10Mg in air: dose by hand at each pause)
  every N P            N full strokes, one every P s (T3's hold: every 60 30)
  vib [S] [N] [P]      run the hopper's vibrator S s (default DOSE_S), then brake; N times, one every P s
                       (T1b's early seat check: vib for one dose, vib 0.15 3000 0.6 for 3,000)
  op XY                operator initials
  quit"""


def nums(words):
    out = []
    for w in words:
        try:
            out.append(float(w))
        except ValueError:
            pass
    return out


def main():
    global X_OFFSET_MM, I_ZERO_V, OPERATOR, pos
    X_OFFSET_MM = _load("x0.txt", X_OFFSET_MM)
    I_ZERO_V = _load("izero.txt", I_ZERO_V)
    outputs_on()
    print("bench_stroke: %s, lead %g mm, %d steps/rev (%.1f steps/mm), X_OFFSET_MM %.3f" %
          (STAGE, LEAD_MM, STEPS_PER_REV, SPM, X_OFFSET_MM))
    print(HELP)
    while True:
        line = wait_continue("> ")
        a = line.split()
        if not a:
            continue
        c, f = a[0], nums(a[1:])
        try:
            if c == "pins":
                print("home %s  ot %s  alm %s  button %s  current %s A" % (
                    home_pin and home_pin.value(), ot_pin and ot_pin.value(), alm_pin and alm_pin.value(),
                    btn_pin and btn_pin.value(), read_current()))
            elif c == "home":
                home()
                print("homed: edge = stage 0")
            elif c == "setx0":
                X_OFFSET_MM = pos / SPM
                _save("x0.txt", X_OFFSET_MM)
                print("X_OFFSET_MM = %.3f (saved)" % X_OFFSET_MM)
            elif c == "goto":
                move_x(f[0], f[1] if len(f) > 1 else 20.0)
            elif c == "jog":
                move_steps(int(round(f[0] * SPM)), 5.0)
            elif c == "zero":
                s, n = 0, 0
                for _ in range(2000):
                    s += adc.read_u16()
                    n += 1
                I_ZERO_V = s / n * 3.3 / 65535
                _save("izero.txt", I_ZERO_V)
                print("zero %.4f V (saved)" % I_ZERO_V)
            elif c == "warm":
                warmup(int(f[0]) if f else 50, f[1] if len(f) > 1 else SPREAD, f[2] if len(f) > 2 else RETURN)
            elif c == "t1":                    # the numbers after the run name only (MicroPython reads "E1" as 0)
                g = nums(a[2:])
                t1(a[1], spread=g[0] if g else SPREAD, ret=g[1] if len(g) > 1 else RETURN)
            elif c == "t1p":                   # t1p RUN POINTS [SPREAD RETURN] [dose]
                g = nums(a[3:])
                t1(a[1], points=a[2].replace(",", " "), spread=g[0] if g else SPREAD,
                   ret=g[1] if len(g) > 1 else RETURN, warm=0, dose="dose" in a[3:])
            elif c == "t2":
                g = nums(a[2:])
                t2(a[1], strokes=int(g[0]) if g else 3000, start=int(g[1]) if len(g) > 1 else 1,
                   pause_every=int(g[2]) if len(g) > 2 else 300, dose="nodose" not in a[2:])
            elif c == "every":
                every(int(f[0]) if f else 60, f[1] if len(f) > 1 else 30.0)
            elif c == "vib":
                on = f[0] if f else DOSE_S
                reps = int(f[1]) if len(f) > 1 else 1
                period = max(f[2] if len(f) > 2 else 1.0, on + 0.1)
                for k in range(reps):
                    t = time.ticks_ms()
                    vib_run()
                    nap(on)                        # nap() keeps the board's watchdog fed
                    vib_brake()
                    if reps > 1 and (k + 1) % 100 == 0:
                        print("dose %d/%d at %s" % (k + 1, reps, stamp()))
                    rest = period - time.ticks_diff(time.ticks_ms(), t) / 1000
                    if reps > 1 and rest > 0:
                        nap(rest)
            elif c == "op":
                OPERATOR = a[1]
            elif c == "quit":
                break
            else:
                print(HELP)
            print("x = %+.3f mm (stage %.3f), homed %s" % (x_now(), pos / SPM, homed))
        except MoveError as e:
            vib_brake()
            print("STOPPED: %s. Type home before the next move." % e)
        except KeyboardInterrupt:
            vib_brake()
            print("aborted by the operator")
        except (IndexError, ValueError, KeyError) as e:
            print("bad command (%s): %s" % (e, line))


if __name__ == "__main__":
    main()
