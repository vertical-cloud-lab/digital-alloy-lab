#!/usr/bin/env python3
"""Time-domain check of the scan head's 15 V rail: what a filter does to the voltage at the head on a current step.

Run:  python3 elec_head_filter_sim.py [out.json]   (needs numpy)

Why: an earlier review asks for "an LC filter per rail" against the HDR-150-15's ripple (84 to 120 mVp-p against
SCANLAB's 10 mVp-p). SCANLAB's window at the head is 15.0 to 16.5 V, and the head draws up to 6 A in pulses. A filter
that removes the ripple also rings on those pulses. This script puts numbers on that trade, so that nobody fits a
filter blind.

The circuit (one rail; the other is its mirror):

    Vset --[Ls || Rp]--A--(filter L, r)--B--(cable R, L)--H--> load current
                       |                 |                |
                     Cout,ESR          Cf,ESR           Ch,ESR

Method: modified nodal analysis with backward-Euler companion models, fixed 1 us steps (backward Euler does not
ring on a forced inductor current, which the trapezoidal rule does). No library but numpy.

Inputs and where they come from:
  - the supply's response to a load step: Mean Well's HDR-150-15 test report gives 450 to 560 mVp-p for a 4.75 A
    step, so 225 to 280 mV each way. The supply is modeled as an ideal source behind Ls || Rp with its output
    capacitor, and Ls is tuned until a 4.75 A step dips by 250 mV at the terminals (the middle). Cout (2,000 uF,
    15 mohm) is an estimate; the tuning absorbs it.
  - the cable: three 20 AWG cores a rail and three for the return over 2.4 m (PR 294 shop/jan4-changes/power.csv),
    53 mohm out and back; loop inductance 0.7 uH/m (estimate).
  - the load: 0.5 A at rest, 6 A pulses (SCANLAB's maximum for the 20 to 30 mm heads), 50 us edges. One 1 ms pulse,
    and a burst of ten pulses at 1 kHz (jump after jump), which is the worst case for a filter that rings near 1 kHz.
  - the head's own input capacitance is unknown: 0 and 470 uF are both run.
"""
import json, math, sys
import numpy as np

DT = 1e-6
R20 = 0.0333            # ohm/m, 20 AWG
LEN = 2.4               # m
R_CABLE = 2 * R20 * LEN / 3
L_CABLE = 0.7e-6 * LEN
I_REST, I_PEAK, EDGE = 0.5, 6.0, 50e-6
V_MIN, V_MAX = 15.0, 16.5


class Net:
    """A small transient solver: node 0 is ground, node 1 is the ideal source."""

    def __init__(self, n):
        self.n = n
        self.R, self.L, self.C = [], [], []

    def res(self, a, b, r):
        self.R.append((a, b, r))

    def ind(self, a, b, l, r=0.0):
        self.L.append([a, b, l, r, 0.0])          # last: current a -> b

    def cap(self, a, c, esr, v0):
        m = self.n + 1                            # internal node between the ESR and the capacitor
        self.n = m
        self.R.append((a, m, esr))
        self.C.append([m, c, v0, 0.0])            # voltage, current into the capacitor

    def run(self, vset, load_node, i_load, t_end, probe):
        n = self.n
        G = np.zeros((n + 1, n + 1))

        def stamp(a, b, g):
            G[a, a] += g; G[b, b] += g; G[a, b] -= g; G[b, a] -= g

        for a, b, r in self.R:
            stamp(a, b, 1.0 / r)
        gl = []
        for a, b, l, r, _ in self.L:
            g = 1.0 / (l / DT + r)                 # backward Euler: v = L di/dt + r i
            gl.append((g, l / DT, r))
            stamp(a, b, g)
        gc = []
        for m, c, _, _ in self.C:
            g = c / DT
            gc.append(g)
            G[m, m] += g
        keep = [i for i in range(2, n + 1)]       # unknown nodes (0 = ground, 1 = source)
        A = G[np.ix_(keep, keep)]
        Ainv = np.linalg.inv(A)
        g1 = G[np.ix_(keep, [1])][:, 0]           # coupling to the source node
        v = np.zeros(n + 1)
        v[1] = vset
        # start at DC: every node at vset minus the resting drop is close enough; let it settle before the pulse
        v[2:] = vset
        for cap in self.C:
            cap[2] = vset
        steps = int(t_end / DT)
        out = np.empty(steps)
        for s in range(steps):
            t = s * DT
            b = np.zeros(n + 1)
            for (a, bb, l, r, i), (g, k, rr) in zip(self.L, gl):
                ieq = i * k * g                    # the history term of the inductor
                b[a] -= ieq; b[bb] += ieq
            for (m, c, vc, ic), g in zip(self.C, gc):
                b[m] += g * vc
            b[load_node] -= i_load(t)
            rhs = b[keep] - g1 * vset
            vn = np.zeros(n + 1)
            vn[1] = vset
            vn[keep] = Ainv @ rhs
            for L_, (g, k, rr) in zip(self.L, gl):
                a, bb, l, r, i = L_
                L_[4] = g * (i * k + vn[a] - vn[bb])
            for C_, g in zip(self.C, gc):
                m, c, vc, ic = C_
                C_[3] = g * (vn[m] - vc)
                C_[2] = vn[m]
            v = vn
            out[s] = v[probe]
        return out


def build(ls, rp, filt=None, c_head=None, cout=2000e-6, esr_out=0.015, cable=None):
    """Return (net, head node). filt = (L, r, C, esr) at the cabinet; c_head = (C, esr) at the head;
    cable = (R, L) out and back, in place of the change list's 2.4 m."""
    r_cable, l_cable = cable if cable else (R_CABLE, L_CABLE)
    net = Net(2)                                   # node 2 = A, the supply's terminal
    net.ind(1, 2, ls)
    net.res(1, 2, rp)
    net.cap(2, cout, esr_out, 0.0)
    nxt = 2
    if filt:
        lf, rf, cf, esrf = filt
        b = net.n + 1; net.n = b
        net.ind(nxt, b, lf, rf)
        net.cap(b, cf, esrf, 0.0)
        nxt = b
    h = net.n + 1; net.n = h
    net.ind(nxt, h, l_cable, r_cable)
    if c_head:
        net.cap(h, c_head[0], c_head[1], 0.0)
    else:
        net.res(h, 0, 1e6)                         # keeps the matrix well posed with no capacitor at the head
    return net, h


def pulse(t0, width):
    def f(t):
        if t < t0: return I_REST
        if t < t0 + EDGE: return I_REST + (I_PEAK - I_REST) * (t - t0) / EDGE
        if t < t0 + width: return I_PEAK
        if t < t0 + width + EDGE: return I_PEAK - (I_PEAK - I_REST) * (t - t0 - width) / EDGE
        return I_REST
    return f


def burst(t0, n=10, period=1e-3):
    ps = [pulse(t0 + k * period, period / 2) for k in range(n)]
    def f(t):
        k = int((t - t0) / period) if t >= t0 else 0
        k = min(max(k, 0), n - 1)
        return ps[k](t)
    return f


def supply_dip(ls, rp):
    """Dip at the supply's own terminals for Mean Well's 4.75 A step (4.75 -> 9.5 A is not possible at 115 VAC;
    the size of the step is what matters to a linear model)."""
    net = Net(2)
    net.ind(1, 2, ls); net.res(1, 2, rp)
    net.cap(2, 2000e-6, 0.015, 0.0)
    def il(t):
        return 0.0 if t < 2e-3 else min(4.75, 4.75 * (t - 2e-3) / EDGE)
    v = net.run(15.0, 2, il, 8e-3, 2)
    return 15.0 - v.min()


def tune(target=0.250, zeta=0.7):
    lo, hi = 0.2e-6, 200e-6
    for _ in range(40):
        ls = math.sqrt(lo * hi)
        rp = math.sqrt(ls / 2000e-6) / (2 * zeta)
        if supply_dip(ls, rp) > target: hi = ls
        else: lo = ls
    return ls, rp


def main():
    out_path = sys.argv[1] if len(sys.argv) > 1 else None
    res = {}
    ls, rp = tune()
    res["supply_model"] = dict(Ls_uH=round(ls * 1e6, 2), Rp_mohm=round(rp * 1e3, 1),
                               dip_on_4p75A_step_mV=round(1e3 * supply_dip(ls, rp), 0))
    print("supply model: Ls %.2f uH || Rp %.1f mohm, Cout 2000 uF: a 4.75 A step dips %.0f mV at the terminals"
          % (ls * 1e6, rp * 1e3, 1e3 * supply_dip(ls, rp)))
    print("cable: %.1f mohm, %.2f uH out and back" % (R_CABLE * 1e3, L_CABLE * 1e6))
    cases = [
        ("as drawn, nothing inside the head", None, None),
        ("as drawn, 470 uF inside the head", None, (470e-6, 0.05)),
        ("filter at the cabinet: 4.7 uH + 4700 uF", (4.7e-6, 0.005, 4700e-6, 0.020), None),
        ("filter at the cabinet: 4.7 uH + 4700 uF, 470 uF in the head", (4.7e-6, 0.005, 4700e-6, 0.020), (470e-6, 0.05)),
        ("filter at the cabinet: 22 uH + 2200 uF", (22e-6, 0.010, 2200e-6, 0.030), None),
        ("filter at the cabinet: 100 uH + 1000 uF (a catalog 'DC filter' size)", (100e-6, 0.030, 1000e-6, 0.040), None),
        ("no inductor: 2200 uF at the head's end of the cable", None, (2200e-6, 0.030)),
        ("no inductor: 4700 uF at the head's end of the cable", None, (4700e-6, 0.020)),
    ]
    rows = []
    for name, filt, ch in cases:
        row = dict(case=name)
        for label, load, t_end in (("one 1 ms pulse", pulse(3e-3, 1e-3), 9e-3),
                                   ("ten pulses at 1 kHz", burst(3e-3), 18e-3)):
            net, h = build(ls, rp, filt, ch)
            v = net.run(0.0, h, load, t_end, h)          # deviation from the set point (linear circuit)
            rest = v[int(2.9e-3 / DT)]                    # settled value at rest, before the first pulse
            row[label] = dict(lowest_mV=round(1e3 * v[int(3e-3 / DT):].min(), 0),
                              highest_mV=round(1e3 * v[int(3e-3 / DT):].max(), 0),
                              at_rest_mV=round(1e3 * rest, 0))
        # worst of both, plus the supply's 1 % setting tolerance each way
        low = min(row["one 1 ms pulse"]["lowest_mV"], row["ten pulses at 1 kHz"]["lowest_mV"]) / 1e3
        high = max(row["one 1 ms pulse"]["highest_mV"], row["ten pulses at 1 kHz"]["highest_mV"]) / 1e3
        row["spread_V"] = round(high - low, 3)
        fits = {}
        for vset in (15.9, 16.0, 16.1):
            vmin = vset * 0.99 + low
            vmax = vset * 1.01 + high
            fits["%.1f" % vset] = dict(min_V=round(vmin, 2), max_V=round(vmax, 2), ok=bool(vmin >= V_MIN and vmax <= V_MAX))
        row["at_set_point"] = fits
        row["window_left_V"] = round((V_MAX - V_MIN) - (high - low) - 0.02 * 16.0, 3)
        rows.append(row)
        print("\n%s" % name)
        for label in ("one 1 ms pulse", "ten pulses at 1 kHz"):
            r = row[label]
            print("   %-20s lowest %+5.0f mV, highest %+5.0f mV (rest %+.0f mV)" % (label, r["lowest_mV"], r["highest_mV"], r["at_rest_mV"]))
        print("   spread %.2f V of the 1.5 V window; with the supply's +-1 %%: %s" % (
            row["spread_V"], "; ".join("set %s V -> %.2f to %.2f V %s" % (k, f["min_V"], f["max_V"], "fits" if f["ok"] else "OUT")
                                       for k, f in fits.items())))
    res["cases"] = rows

    # ---- the cable's real length ---------------------------------------------------------------------------------
    # The change list's 2.4 m is one of three lengths in the files. PR 506's field-cables.csv routes the cable at
    # 2.53 m and cuts 3.0 m, and its wire list adds 14 AWG panel wires between each supply and the terminal strip
    # (900-1 1.14 m and 901-1 1.12 m for the +15 V rail). 14 AWG is 8.28 mohm/m; loose panel wires about 1 uH/m.
    # The cable is the Jan 4 list's A3092012-1 (12 x 20 AWG, three cores a rail); PR 506's row pm15 still says
    # 3 x 1.5 mm2, which would be worse again (see elec_head_supply.py).
    R14, PANEL = 0.00828, 1.14 + 1.12
    lengths = [
        ("the change list: 2.4 m of cable, no panel wires", 2 * R20 * 2.4 / 3, 0.7e-6 * 2.4),
        ("PR 506 as routed: 2.53 m of cable and 2.26 m of 14 AWG in the panel", 2 * R20 * 2.53 / 3 + R14 * PANEL,
         0.7e-6 * 2.53 + 1.0e-6 * PANEL / 2),
        ("PR 506's cut length used whole: 3.0 m of cable and the panel wires", 2 * R20 * 3.0 / 3 + R14 * PANEL,
         0.7e-6 * 3.0 + 1.0e-6 * PANEL / 2),
    ]
    print("\nThe cable's real length (contacts and terminals not counted; they add a few mohm more)")
    res["by_cable_length"] = []
    for name, r_c, l_c in lengths:
        # The third case (added in the retry run) is the fix as ordered: two 2200 uF a rail in parallel.
        for what, ch in (("nothing at the head", None), ("2200 uF at the head's end", (2200e-6, 0.030)),
                         ("two 2200 uF a rail (4400 uF)", (4400e-6, 0.015))):
            lows, highs = [], []
            for load, t_end in ((pulse(3e-3, 1e-3), 9e-3), (burst(3e-3), 18e-3)):
                net, h = build(ls, rp, None, ch, cable=(r_c, l_c))
                v = net.run(0.0, h, load, t_end, h)
                lows.append(v[int(3e-3 / DT):].min()); highs.append(v[int(3e-3 / DT):].max())
            low, high = min(lows), max(highs)
            v_lo = (V_MIN - low) / 0.99            # lowest set point that keeps the head at 15.0 V
            v_hi = (V_MAX - high) / 1.01           # highest set point that keeps it at 16.5 V
            row = dict(cable=name, at_head=what, loop_mohm=round(1e3 * r_c, 1), loop_uH=round(1e6 * l_c, 2),
                       lowest_mV=round(1e3 * low), highest_mV=round(1e3 * high),
                       head_at_15p90=[round(15.9 * 0.99 + low, 2), round(15.9 * 1.01 + high, 2)],
                       set_point_window_V=[round(v_lo, 2), round(v_hi, 2)])
            res["by_cable_length"].append(row)
            print("   %-70s %-26s %5.1f mohm: lowest %+5.0f mV; set 15.90 V -> %.2f to %.2f V; set point may be %.2f to %.2f V"
                  % (name, what, 1e3 * r_c, 1e3 * low, row["head_at_15p90"][0], row["head_at_15p90"][1], v_lo, v_hi))
    if out_path:
        json.dump(res, open(out_path, "w"), indent=1)


if __name__ == "__main__":
    main()
