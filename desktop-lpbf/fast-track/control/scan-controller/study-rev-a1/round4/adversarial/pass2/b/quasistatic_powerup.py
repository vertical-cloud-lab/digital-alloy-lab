"""Independent quasi-static check of the laser-side power-up / drop-out (round 4: BSS138P, Lite-On 6N137-L).
Not the builders' deck: node RCs here are <= ~1 us (R32 1k x ~100 pF, R33 10k x ~50 pF), ramps >= 0.2 ms, so every node
is solved as DC at each instant and U27 is applied as a hysteretic threshold machine in Python.
Rails: +12V_L follows a waveform; +5V_L = clamp(V12 - drop, 0, 5) (78L05 dropout), or decays alone (tau) with V12 = 12.4 V.
Optos (LEDs dark): output open, unless the what-if says it conducts in a supply window (V5 in [lo, hi)).
Q2: square-law, I = 250 uA at Vgs = Vth (data sheet test point), 2 ohm at Vgs = 5 V; U27 IN+ pull-down 230k, IN- pull-up 200k to VDD.
U27 (data sheet values as the builders typed them): IN+/IN- high 2.2 V (grid), low = high - 1.0 V, UVLO 4.2/3.9 (grid).
Simulated (Python, quasi-static).
"""
import itertools, math, json, sys
import numpy as np

_FIT = {}
def fit(vth):
    if vth not in _FIT:
        vto = vth
        for _ in range(40):
            kp = 1.0 / (2.0 * (5.0 - vto))
            vto = vth - math.sqrt(2 * 250e-6 / kp)
        _FIT[vth] = (vto, kp)
    return _FIT[vth]

def q2_id(vgs, vds, vth):
    # level-1 fitted like cc_scratch.fet_level1: 250 uA at vgs = vth, Rds 2 ohm at vgs 5 V (vectorized)
    vto, kp = fit(vth)
    vov = np.maximum(vgs - vto, 0.0)
    return np.where(vds < vov, kp * (vov * vds - vds * vds / 2), kp / 2 * vov * vov)

def arml(v5, narm, vth, r33=10e3):
    lo, hi = np.zeros_like(v5), np.maximum(v5, 0.0)
    for _ in range(50):                       # bisection on KCL at ARM_L, all instants at once
        a = (lo + hi) / 2
        f = (v5 - a) / r33 - q2_id(narm, a, vth) - a / 230e3
        lo, hi = np.where(f > 0, a, lo), np.where(f > 0, hi, a)
    return (lo + hi) / 2

def run(t, v12, v5, vth, vih_p, vih_n, von, voff, win20=None, win21=None):
    uv = ip = 0; inn = 1 if v12[0] > 6 else 0
    ip = 0
    on_t = 0.0; peak = 0.0
    c20v = np.zeros_like(v5, bool) if win20 is None else (v5 >= win20[0]) & (v5 < win20[1])
    c21v = np.zeros_like(v5, bool) if win21 is None else (v5 >= win21[0]) & (v5 < win21[1])
    NG = np.where(c20v, 0.05, (v5 / 1e3 + v12 / 200e3) / (1 / 1e3 + 1 / 200e3))
    NA = np.where(c21v, 0.05, v5)
    AL = arml(v5, NA, vth)
    for k in range(len(t)):
        a12 = v12[k]; ngate = NG[k]; al = AL[k]
        uv = 1 if a12 > von else (0 if a12 < voff else uv)
        ip = 1 if al > vih_p else (0 if al < vih_p - 1.0 else ip)
        inn = 1 if ngate > vih_n else (0 if ngate < vih_n - 1.0 else inn)
        g = a12 if (uv and ip and not inn) else 0.0
        if g > 2.0 and k:
            on_t += t[k] - t[k - 1]
        peak = max(peak, g)
    return on_t, peak

def waves():
    W = {}
    for tr in (0.2e-3, 2e-3, 20e-3):
        t = np.linspace(0, tr * 1.5, 600); v = np.clip(t / tr * 12.4, 0, 12.4); W[f"up {tr*1e3:g} ms"] = (t, v, None)
        t = np.linspace(0, tr * 2.5, 600); v = np.clip(12.4 - (t - 0.2 * tr) / tr * 12.4, 0, 12.4); W[f"down {tr*1e3:g} ms"] = (t, v, None)
    for vb in (3.6, 4.2, 4.8, 5.4, 6.0):
        t = np.linspace(0, 36e-3, 900); v = np.interp(t, [0, 5e-3, 25e-3, 30e-3, 36e-3], [0, vb, vb, 12.4, 12.4]); W[f"stall {vb} V"] = (t, v, None)
    for tau in (0.05e-3, 0.5e-3, 5e-3):
        t = np.linspace(0, 3e-3 + 12 * tau, 900); v = np.full_like(t, 12.4)
        v5 = np.where(t < 2e-3, 5.0, 5.0 * np.exp(-(t - 2e-3) / tau)); W[f"+5V_L lost alone tau {tau*1e3:g} ms"] = (t, v, v5)
    return W

def main():
    W = waves()
    grid = list(itertools.product((0.71, 0.9, 1.2, 1.5, 1.68), ((2.2, 2.2), (2.15, 2.25), (2.0, 2.4), (2.4, 2.0)),
                                  ((3.7, 3.45), (4.2, 3.9), (4.65, 4.35)), (1.0, 1.7, 2.0)))
    cases = {"ideal optos (as the 6,210 runs)": (None, None),
             "what-if: both outputs conduct below 2.7 V": ((0, 2.7), (0, 2.7)),
             "what-if: both outputs conduct in 3.6-4.5 V (between Lite-On's two tables)": ((3.6, 4.5), (3.6, 4.5)),
             "what-if: only U20 conducts below 2.7 V": ((0, 2.7), None),
             "what-if: only U21 conducts below 2.7 V": (None, (0, 2.7))}
    out = {}
    for cname, (w20, w21) in cases.items():
        n = bad = 0; worst = []
        for (wn, (t, v12, v5x)) in W.items():
            for vth, (vp, vn), (von, voff), drop in grid:
                v5 = v5x if v5x is not None else np.clip(v12 - drop, 0, 5)
                on_t, pk = run(t, v12, v5, vth, vp, vn, von, voff, w20, w21)
                n += 1
                if on_t > 0:
                    bad += 1; worst.append((round(on_t * 1e6, 1), round(pk, 2), wn, vth, vp, vn, von, drop))
        worst.sort(reverse=True)
        out[cname] = dict(runs=n, gate_above_2V=bad, worst=worst[:4])
        print(cname, n, bad, worst[:3], flush=True)
    json.dump(out, open("/tmp/pass2/b/quasistatic_powerup.json", "w"), indent=1)

if __name__ == "__main__":
    main()
