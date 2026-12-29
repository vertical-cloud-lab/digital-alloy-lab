#!/usr/bin/env python3
"""Independent re-check of E3's time-domain result, written in the retry run (Dec 29).

Run:  python3 elec_head_statespace_recheck.py > out/elec_head_statespace_recheck.txt   (pure Python, about 30 s)

The last three sections (added later the same night) print what the head-end capacitor itself carries, for
choosing its ripple-current rating, the set-point window with the fix as ordered (two 2,200 uF a rail in
parallel, 4,400 uF at 15 mohm), and what each of those two capacitors carries.

The same circuit as elec_head_filter_sim.py (an ideal source behind Ls || Rp with a 2,000 uF, 15 mohm output
capacitor; the cable's R and L; a 0.5 A rest load with 6 A pulses on 50 us edges, one 1 ms pulse and a burst of
ten at 1 kHz), written from scratch as a state-space model and integrated with fourth-order Runge-Kutta at
0.05 us, with its own tuning loop for the supply (250 mV on a 4.75 A step, damping 0.7). It shares that file's
inputs, so it checks the solver and the arithmetic, not the assumptions: the supply's dip, the cable's
resistance (20 AWG at 33.3 mohm/m, three cores a rail and three for GND; 14 AWG panel wire at 8.28 mohm/m) and
the head's own capacitance (none, or 2,200 uF at 30 mohm at the head's end).
"""
import math

C_OUT, ESR_OUT = 2000e-6, 0.015
I_REST, I_PEAK, EDGE = 0.5, 6.0, 50e-6

def load(t, t0, width):
    if t < t0: return I_REST, 0.0
    if t < t0 + EDGE: return I_REST + (I_PEAK - I_REST) * (t - t0) / EDGE, (I_PEAK - I_REST) / EDGE
    if t < t0 + width: return I_PEAK, 0.0
    if t < t0 + width + EDGE: return I_PEAK - (I_PEAK - I_REST) * (t - t0 - width) / EDGE, -(I_PEAK - I_REST) / EDGE
    return I_REST, 0.0

def burst(t, t0, n=10, period=1e-3):
    k = int((t - t0) / period) if t >= t0 else 0
    k = min(max(k, 0), n - 1)
    return load(t, t0 + k * period, period / 2)

def simulate(ls, rp, rc, lc, head=None, loadf=None, t_end=9e-3, dt=0.05e-6, vs=0.0):
    """Return min and max of the head's voltage (relative to vs) after 3 ms."""
    g = 1 / rp + 1 / ESR_OUT
    # start at the resting DC state
    i0 = I_REST
    x = [i0, vs, i0, vs - rc * i0] if head else [i0, vs]   # iL, vc, (iLc, vch)
    def deriv(t, x):
        I, dI = loadf(t)
        if head:
            ch, esrh = head
            iL, vc, ilc, vch = x
            vA = (iL + vs / rp + vc / ESR_OUT - ilc) / g
            vH = vch + esrh * (ilc - I)
            return [(vs - vA) / ls, (vA - vc) / (ESR_OUT * C_OUT), (vA - vH - rc * ilc) / lc, (ilc - I) / ch], vH
        iL, vc = x
        vA = (iL + vs / rp + vc / ESR_OUT - I) / g
        vH = vA - rc * I - lc * dI
        return [(vs - vA) / ls, (vA - vc) / (ESR_OUT * C_OUT)], vH
    t, lo, hi = 0.0, 1e9, -1e9
    n = int(t_end / dt)
    for _ in range(n):
        k1, vh = deriv(t, x)
        if t >= 3e-3:
            lo, hi = min(lo, vh), max(hi, vh)
        k2, _ = deriv(t + dt / 2, [a + dt / 2 * b for a, b in zip(x, k1)])
        k3, _ = deriv(t + dt / 2, [a + dt / 2 * b for a, b in zip(x, k2)])
        k4, _ = deriv(t + dt, [a + dt * b for a, b in zip(x, k3)])
        x = [a + dt / 6 * (b + 2 * c + 2 * d + e) for a, b, c, d, e in zip(x, k1, k2, k3, k4)]
        t += dt
    return lo, hi

def dip_at_terminals(ls, rp):
    # 0 -> 4.75 A step with a 50 us edge, at the supply's terminals (no cable)
    def f(t):
        if t < 2e-3: return 0.0, 0.0
        if t < 2e-3 + EDGE: return 4.75 * (t - 2e-3) / EDGE, 4.75 / EDGE
        return 4.75, 0.0
    g = 1 / rp + 1 / ESR_OUT
    x = [0.0, 0.0]; t = 0.0; dt = 0.1e-6; lo = 0.0
    for _ in range(int(8e-3 / dt)):
        def d(t, x):
            I, _ = f(t)
            vA = (x[0] + x[1] / ESR_OUT - I) / g
            return [(-vA) / ls, (vA - x[1]) / (ESR_OUT * C_OUT)], vA
        k1, vA = d(t, x); lo = min(lo, vA)
        k2, _ = d(t + dt / 2, [a + dt / 2 * b for a, b in zip(x, k1)])
        k3, _ = d(t + dt / 2, [a + dt / 2 * b for a, b in zip(x, k2)])
        k4, _ = d(t + dt, [a + dt * b for a, b in zip(x, k3)])
        x = [a + dt / 6 * (b + 2 * c + 2 * e + h) for a, b, c, e, h in zip(x, k1, k2, k3, k4)]
        t += dt
    return -lo

# tune Ls to a 250 mV dip with zeta 0.7, bisection on a log scale (my own loop)
lo_l, hi_l = 0.2e-6, 200e-6
for _ in range(36):
    ls = math.sqrt(lo_l * hi_l)
    rp = math.sqrt(ls / C_OUT) / (2 * 0.7)
    if dip_at_terminals(ls, rp) > 0.250: hi_l = ls
    else: lo_l = ls
print(f"tuned supply: Ls {ls*1e6:.2f} uH, Rp {rp*1e3:.1f} mohm, dip {1e3*dip_at_terminals(ls, rp):.0f} mV")

R20, R14 = 0.0333, 0.00828
cases = [("change list 2.4 m", 2 * R20 * 2.4 / 3, 0.7e-6 * 2.4),
         ("PR 506 as routed", 2 * R20 * 2.53 / 3 + R14 * 2.26, 0.7e-6 * 2.53 + 1.0e-6 * 2.26 / 2),
         ("PR 506 3.0 m cut", 2 * R20 * 3.0 / 3 + R14 * 2.26, 0.7e-6 * 3.0 + 1.0e-6 * 2.26 / 2)]
for name, rc, lc in cases:
    for hname, head in (("nothing at head", None), ("2200 uF at head", (2200e-6, 0.030))):
        lows, highs = [], []
        for lf, tend in ((lambda t: load(t, 3e-3, 1e-3), 9e-3), (lambda t: burst(t, 3e-3), 18e-3)):
            a, b = simulate(ls, rp, rc, lc, head, lf, tend)
            lows.append(a); highs.append(b)
        low, high = min(lows), max(highs)
        v_lo = (15.0 - low) / 0.99; v_hi = (16.5 - high) / 1.01
        print(f"{name:18s} {hname:16s} loop {rc*1e3:5.1f} mohm: lowest {1e3*low:+5.0f} mV, highest {1e3*high:+4.0f} mV;"
              f" 15.90 V -> {15.9*0.99+low:.2f} to {15.9*1.01+high:.2f} V; set point window {v_lo:.2f} to {v_hi:.2f} V")

# ---- added later in the retry run: what the head-end capacitor itself carries (for choosing its ripple rating) ----
def cap_current(ls, rp, rc, lc, head, t0=3e-3, n=10, period=1e-3, dt=0.05e-6):
    """RMS and peak current in the head-end capacitor over a burst of n pulses (6 A, half the period each)."""
    ch, esrh = head
    g = 1 / rp + 1 / ESR_OUT
    x = [I_REST, 0.0, I_REST, -rc * I_REST]
    loadf = lambda t: burst(t, t0, n, period)
    def deriv(t, x):
        I, _ = loadf(t)
        iL, vc, ilc, vch = x
        vA = (iL + vc / ESR_OUT - ilc) / g
        vH = vch + esrh * (ilc - I)
        return [(-vA) / ls, (vA - vc) / (ESR_OUT * C_OUT), (vA - vH - rc * ilc) / lc, (ilc - I) / ch], ilc - I
    t, s2, cnt, pk = 0.0, 0.0, 0, 0.0
    for _ in range(int((t0 + n * period) / dt)):
        k1, ic = deriv(t, x)
        if t >= t0:
            s2 += ic * ic; cnt += 1; pk = max(pk, abs(ic))
        k2, _ = deriv(t + dt / 2, [a + dt / 2 * b for a, b in zip(x, k1)])
        k3, _ = deriv(t + dt / 2, [a + dt / 2 * b for a, b in zip(x, k2)])
        k4, _ = deriv(t + dt, [a + dt * b for a, b in zip(x, k3)])
        x = [a + dt / 6 * (b + 2 * c + 2 * d + e) for a, b, c, d, e in zip(x, k1, k2, k3, k4)]
        t += dt
    return math.sqrt(s2 / cnt), pk

print("\nThe head-end capacitor's own current during the 1 kHz burst of 6 A pulses (the hardest case above):")
for name, rc, lc in cases:
    for cap in ((2200e-6, 0.030), (4700e-6, 0.020)):
        rms, pk = cap_current(ls, rp, rc, lc, cap)
        print(f"   {name:18s} {cap[0]*1e6:5.0f} uF, {cap[1]*1e3:2.0f} mohm: {rms:.2f} A rms, {pk:.2f} A peak")

# ---- added later still: the fix as ordered, two 2,200 uF a rail in parallel (4,400 uF at 15 mohm) ----
print("\nThe fix as ordered: two 2,200 uF a rail in parallel at the head's end (4,400 uF, 15 mohm):")
for name, rc, lc in cases:
    head = (4400e-6, 0.015)
    lows, highs = [], []
    for lf, tend in ((lambda t: load(t, 3e-3, 1e-3), 9e-3), (lambda t: burst(t, 3e-3), 18e-3)):
        a, b = simulate(ls, rp, rc, lc, head, lf, tend)
        lows.append(a); highs.append(b)
    low, high = min(lows), max(highs)
    v_lo = (15.0 - low) / 0.99; v_hi = (16.5 - high) / 1.01
    print(f"{name:18s} 4400 uF at head  loop {rc*1e3:5.1f} mohm: lowest {1e3*low:+5.0f} mV, highest {1e3*high:+4.0f} mV;"
          f" 15.90 V -> {15.9*0.99+low:.2f} to {15.9*1.01+high:.2f} V; set point window {v_lo:.2f} to {v_hi:.2f} V")
print("\nWhat each of the two capacitors carries in the 1 kHz burst (the pair's current, halved):")
for name, rc, lc in cases:
    rms, pk = cap_current(ls, rp, rc, lc, (4400e-6, 0.015))
    print(f"   {name:18s} pair {rms:.2f} A rms, {pk:.2f} A peak; each {rms/2:.2f} A rms, {pk/2:.2f} A peak")
