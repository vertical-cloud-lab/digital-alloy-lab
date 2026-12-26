"""A second look at one number in the guidance for round 4's item 6 (RESET as a fifth isolated 24 V input): how
short a 24 V pulse on the station's wire, and how little charge coupled onto that wire while the button is open,
would clock the permit latch, with and without a capacitor across the input's two LEDs.

    python reset_input_filter.py [out.json]

This is my own small time-stepping model, not SPICE and not the board's simulation. It has:

- the input as IN1 to IN3 are drawn: 4.7 kΩ, then a green LED and the optocoupler's LED in series to 0V_F (taken
  together as one exponential diode: 3.1 V at 4.4 mA, 0.104 V per e-fold, estimates), and an optional capacitor
  across the two LEDs;
- the optocoupler as a current source, CTR times the LED current, behind one first-order lag of 20 µs (between
  the 5 µs and 40 µs delays the board's own fault simulation uses for the EL357N). One time constant for both
  directions keeps the charge right: the collector passes CTR times the LED's charge, however short the pulse. My
  first version used 5 µs on and 40 µs off, which made charge out of nothing and let a 6 µs pulse clock the latch.
  CTR is constant at 0.5 or 1.6 (the spec gives 50 % as the least; 160 % is the A rank's top, from memory of the
  maker's sheet). Real parts lose CTR at low current, which this leaves out; that makes the model more easily
  clocked than the part;
- the logic side as drawn for SW2: R63 10 kΩ to 3.3 V, C64 100 nF, and the Schmitt inverter's falling threshold
  taken at 1.5 V (trips earliest) and 0.8 V (latest), estimates for a 74LVC part at 3.3 V.

The latch clocks when BTN_RC falls through that threshold. For the coupled charge, the wire is taken as open at
the button, so the charge can only leave through the two LEDs (or sit on the capacitor first); it arrives as a
10 µs block of current. Nothing here is measured.
"""
import json
import math
import pathlib
import sys

R_IN, R63, C64, VCC = 4700.0, 10e3, 100e-9, 3.3
V0, I0, NVT = 3.1, 4.4e-3, 0.104
TAU_OPTO = 20e-6


def i_led(v):
    return I0 * math.exp((v - V0) / NVT) if v > 0 else 0.0


def solve_no_cap(vin):
    """LED current with no capacitor: (vin - v) / R = i_led(v)."""
    if vin <= 0:
        return 0.0
    lo, hi = 0.0, min(vin, 4.5)
    for _ in range(60):
        mid = 0.5 * (lo + hi)
        if (vin - mid) / R_IN > i_led(mid):
            lo = mid
        else:
            hi = mid
    return i_led(lo)


def run(vin_fn, c_f, ctr, vth, t_end, i_inj_fn=None, dt=50e-9, wire_open=False):
    """Returns the time at which BTN_RC falls through vth, or None. wire_open: no path back through the 4.7 kΩ."""
    v_f, i_c, v_b, t = 0.0, 0.0, VCC, 0.0
    n = int(t_end / dt)
    for _ in range(n):
        vin = vin_fn(t)
        inj = i_inj_fn(t) if i_inj_fn else 0.0
        if c_f > 0:
            i_f = i_led(v_f)
            v_f += dt * ((0.0 if wire_open else (vin - v_f) / R_IN) + inj - i_f) / c_f
            v_f = max(v_f, -0.7)
        else:
            i_f = inj if wire_open else solve_no_cap(vin) + inj
        target = ctr * i_f
        i_c += dt * (target - i_c) / TAU_OPTO
        sink = i_c if v_b > 0.15 else min(i_c, (VCC - v_b) / R63)
        v_b += dt * ((VCC - v_b) / R63 - sink) / C64
        t += dt
        if v_b < vth:
            return t
    return None


def step_time(c_f, ctr, vth):
    return run(lambda t: 24.0, c_f, ctr, vth, 20e-3)


def shortest_pulse(c_f, ctr, vth):
    lo, hi = 0.0, 20e-3
    if run(lambda t: 24.0, c_f, ctr, vth, 25e-3) is None:
        return None
    for _ in range(22):
        mid = 0.5 * (lo + hi)
        hit = run(lambda t, w=mid: 24.0 if t < w else 0.0, c_f, ctr, vth, mid + 6e-3)
        if hit is None:
            lo = mid
        else:
            hi = mid
    return hi


def least_charge(c_f, ctr, vth, width=10e-6):
    """Least charge, in coulombs, coupled onto the open wire that clocks the latch."""
    lo, hi = 0.0, 20e-6
    for _ in range(20):
        mid = 0.5 * (lo + hi)
        hit = run(lambda t: 0.0, c_f, ctr, vth, 8e-3, i_inj_fn=lambda t, q=mid: q / width if t < width else 0.0,
                  wire_open=True)
        if hit is None:
            lo = mid
        else:
            hi = mid
    return hi


out = []
for c_f, label in ((0.0, "as IN1 to IN3 are drawn"), (100e-9, "100 nF across the two LEDs"), (1e-6, "1 µF across the two LEDs")):
    for ctr in (0.5, 1.6):
        for vth in (1.5, 0.8):
            s = step_time(c_f, ctr, vth)
            p = shortest_pulse(c_f, ctr, vth)
            q = least_charge(c_f, ctr, vth)
            out.append(dict(input=label, ctr=ctr, schmitt_falling_threshold_V=vth,
                            press_to_clock_ms=None if s is None else round(s * 1e3, 3),
                            shortest_24V_pulse_that_clocks_ms=None if p is None else round(p * 1e3, 3),
                            least_coupled_charge_that_clocks_uC=round(q * 1e6, 2)))
res = {"24 V applied to the wire": out,
       "hand arithmetic these were checked against (item 7, section 1, point e)": {
           "no capacitor": "30 to 100 µs on the wire sets the latch; so does 0.1 to 0.4 µC coupled into it",
           "1 µF": "about 0.6 ms before the LED lights; coupled noise has to bring about 3 µC"}}
text = json.dumps(res, indent=1, ensure_ascii=False)
print(text)
if len(sys.argv) > 1:
    pathlib.Path(sys.argv[1]).write_text(text + "\n")
