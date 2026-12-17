"""Sim 1: the isolated RS-422 link to the hurrySCAN 25 (XY2-100), eye diagrams and setup/hold margins.

Path per signal (design/spec.md §5): Pico 2 PIO pin -> CA-IS3741 isolator -> SP3485 driver (3.3 V) -> PSM712 ESD
(capacitance) -> DB-25 -> shielded twisted pair (lossy line, RLGC ladder) -> the head's termination (~120 ohm,
estimate: the hurrySCAN's receiver circuit is not published) and RS-422 receivers (+/-200 mV thresholds, 12 kohm).

XY2-100 (SCANLAB; issue 549 Q1): 2 MHz CLOCK; 20-bit frames at 100 kHz: 3 control bits (0 0 1), 16 data bits MSB
first, even parity; SYNC high for bits 1-19 and low for bit 20. Data and SYNC change on CLOCK's rising edge and the
head samples them on its falling edge, half a period (250 ns) later.

Model figures (data sheets read 2026-12-17):
- SP3485 (MaxLinear SP3485 rev): VOD >= 2 V into 2 x 50 ohm (RS-422) at 3.3 V; driver tPLH/tPHL 17 ns typ, 60 ns
  max; differential driver skew 2 ns typ, 10 ns max; rise/fall 5 ns typ, 20 ns max (10-90 %).
  Model: each output an ideal 0.15/3.15 V source behind 20 ohm (typ) or 0.25/3.05 V behind 28 ohm (weak: VOD = 2.0 V
  into 100 ohm).
- CA-IS3741 (Chipanalog data sheet, 5 V): tPLH/tPHL 5-16 ns, pulse-width distortion <= 4.5 ns, channel-to-channel
  skew <= 2.5 ns, part-to-part skew <= 4.5 ns.
- PSM712 (ProTek): ~75 pF per line (data sheet typ at 0 V); included at the driver end.
- Cable: 24 AWG shielded twisted pair, velocity 0.66 c; Z0 120 ohm (C 41.7 pF/m, L 600 nH/m) or 100 ohm (50 pF/m,
  500 nH/m); loop resistance taken at its 10 MHz skin-effect value, 1.0 ohm/m (estimate; DC 0.17 ohm/m), so the loss
  is overstated at the 2 MHz fundamental. The line is an RLGC ladder of 0.25 m sections (1.25 ns each, well under
  the 5 ns edges); ngspice's LTRA convolution was too slow for 120 us of 0.5 ns steps.
"""
from __future__ import annotations

import numpy as np

import common as C

TBIT = 500e-9          # 2 MHz clock: one bit per clock period
NFR = 12               # frames simulated (240 bits, 120 us)
RNG = np.random.default_rng(551)


def frames(n):
    """XY2-100 frames: returns per-bit arrays (data, sync) for n frames of pseudo-random 16-bit positions."""
    data, sync = [], []
    for _ in range(n):
        pos = int(RNG.integers(0, 65536))
        bits = [0, 0, 1] + [(pos >> (15 - k)) & 1 for k in range(16)]
        par = sum(bits) % 2                     # even parity over the 19 bits
        bits.append(par)
        data += bits
        sync += [1] * 19 + [0]
    return np.array(data), np.array(sync)


def pwl_from_levels(levels, t0, tr, lo, hi, period=TBIT, half=False):
    """PWL points for a logic sequence: one level per bit (or per half bit if half=True), edges of 10-90 % time tr."""
    ramp = tr / 0.8
    step = period / 2 if half else period
    pts = [(0.0, hi if levels[0] else lo)]
    prev = levels[0]
    for i, lv in enumerate(levels[1:], start=1):
        if lv != prev:
            t = t0 + i * step
            pts.append((t - ramp / 2, hi if prev else lo))
            pts.append((t + ramp / 2, hi if lv else lo))
            prev = lv
    return pts


def fmt_pwl(pts):
    s = " ".join(f"{t:.4e} {v:.4f}" for t, v in pts)
    # wrap long lines with continuations
    out, line = [], ""
    for tok in s.split(" "):
        if len(line) + len(tok) > 200:
            out.append(line)
            line = "+ "
        line += tok + " "
    out.append(line)
    return "\n".join(out)


def deck(case):
    L, z0, drv, term, tr, dskew = case["L"], case["z0"], case["drv"], case["term"], case["tr"], case["dskew"]
    lo, hi, rout = (0.15, 3.15, 20.0) if drv == "typ" else (0.25, 3.05, 28.0)
    v = 0.66 * 2.998e8
    lpm, cpm = z0 / v, 1.0 / (v * z0)
    data, sync = frames(NFR)
    nbits = len(data)
    clk = np.tile([1, 0], nbits)                 # high first half (rising edge at bit start), low second half
    t0 = 100e-9                                   # start offset
    nsec = max(4, int(round(L / 0.25)))
    ls_, cs_, rs_ = lpm * L / nsec, cpm * L / nsec, 1.0 * L / nsec
    lines = [f"* XY2-100 RS-422 link, {case['name']}: {L} m of {z0} ohm STP, driver {drv} (tr {tr*1e9:.0f} ns), "
             f"termination {term}, differential driver skew {dskew*1e9:.0f} ns",
             f"* cable: RLGC ladder, {nsec} sections of {L/nsec:.3f} m (L {ls_:.3e} H, C {cs_:.3e} F, R {rs_:.3f} ohm "
             "loop, split between the two conductors)",
             ".subckt sec a b a2 b2",
             f"La a ax {ls_/2:.4e}", f"Ra ax a2 {rs_/2:.4e}",
             f"Lb b bx {ls_/2:.4e}", f"Rb bx b2 {rs_/2:.4e}",
             f"Cab a2 b2 {cs_:.4e}",
             ".ends",
             "VBIAS hb 0 2.5"]
    sigs = {"clk": (clk, True), "syn": (sync, False), "dat": (data, False)}
    for nm, (lv, half) in sigs.items():
        pa = pwl_from_levels(lv, t0, tr, lo, hi, half=half)
        pb = pwl_from_levels(1 - lv, t0 + dskew, tr, lo, hi, half=half)
        lines += [f"V{nm}a {nm}a0 0 PWL(" + fmt_pwl(pa) + ")",
                  f"V{nm}b {nm}b0 0 PWL(" + fmt_pwl(pb) + ")",
                  f"R{nm}a {nm}a0 {nm}a {rout}", f"R{nm}b {nm}b0 {nm}b {rout}",
                  f"C{nm}ea {nm}a 0 75p", f"C{nm}eb {nm}b 0 75p",          # PSM712 capacitance
                  *[f"X{nm}{k} {nm}{'a' if k == 0 else 'n'+str(k)+'a'} {nm}{'b' if k == 0 else 'n'+str(k)+'b'} "
                    f"{nm}{'ra' if k == nsec-1 else 'n'+str(k+1)+'a'} {nm}{'rb' if k == nsec-1 else 'n'+str(k+1)+'b'} sec"
                    for k in range(nsec)],
                  f"R{nm}ia {nm}ra hb 12k", f"R{nm}ib {nm}rb hb 12k",      # receiver input resistance
                  f"C{nm}ia {nm}ra 0 10p", f"C{nm}ib {nm}rb 0 10p"]        # receiver + connector capacitance (est.)
        if term == "120":
            lines.append(f"R{nm}t {nm}ra {nm}rb 120")
    tstop = t0 + nbits * TBIT + 200e-9
    lines.append(".options method=gear reltol=1e-4")
    lines.append(C.ctrl(f"tran 0.5n {tstop:.4e} 0 0.5n\n"
                        f"wrdata out/{case['name']}.txt v(clkra,clkrb) v(synra,synrb) v(datra,datrb) "
                        f"v(clka,clkb) v(data,datb)"))
    return "\n".join(lines), data, sync, t0


CASES = [
    dict(name="rs422_2m_typ", L=2.0, z0=120, drv="typ", term="120", tr=5e-9, dskew=2e-9),
    dict(name="rs422_3m5_typ", L=3.5, z0=120, drv="typ", term="120", tr=5e-9, dskew=2e-9),
    dict(name="rs422_5m_typ", L=5.0, z0=120, drv="typ", term="120", tr=5e-9, dskew=2e-9),
    dict(name="rs422_5m_worst", L=5.0, z0=100, drv="weak", term="120", tr=20e-9, dskew=10e-9),
    dict(name="rs422_5m_unterm", L=5.0, z0=120, drv="weak", term="none", tr=20e-9, dskew=10e-9),
]

# Data-vs-clock skew budget (ns): what can shift the data edge relative to the sampling clock edge at the head.
SKEW_WC = {
    "CA-IS3741 channel-to-channel (data sheet max)": 2.5,
    "CA-IS3741 pulse-width distortion on CLOCK (data sheet max)": 4.5,
    "SP3485 part-to-part delay (data sheet: 17 ns typ, 60 ns max; 5 ns min assumed, estimate)": 55.0,
    "SP3485 differential skew on CLOCK, as pulse-width distortion (data sheet max)": 10.0,
    "cable pair-to-pair delay skew, 1 ns/m at 5 m (estimate)": 5.0,
    "head receivers, channel-to-channel (estimate; not published)": 10.0,
    "RP2350 GPIO pin-to-pin skew (estimate)": 2.0,
}
SKEW_TYP = {
    "CA-IS3741 channel-to-channel (data sheet typ)": 0.4,
    "CA-IS3741 pulse-width distortion (data sheet typ)": 0.2,
    "SP3485 part-to-part delay, same reel (estimate)": 5.0,
    "SP3485 differential skew (data sheet typ)": 2.0,
    "cable pair-to-pair skew (estimate)": 2.0,
    "head receivers (estimate)": 3.0,
    "RP2350 GPIO pin-to-pin (estimate)": 1.0,
}


def analyze(case, d, data, t0, vth=0.2):
    t = d["time"]
    vc = d["v(clkra,clkrb)"]
    vd = d["v(datra,datrb)"]
    vs = d["v(synra,synrb)"]
    nb = len(data)
    # sampling instants: CLOCK falling-edge crossings of 0 V at the receiver
    s = np.sign(vc)
    idx = np.where((s[:-1] > 0) & (s[1:] <= 0))[0]
    tf = t[idx] + (t[idx + 1] - t[idx]) * vc[idx] / (vc[idx] - vc[idx + 1])
    # the clock's own threshold band: when it leaves +200 mV and reaches -200 mV around each falling edge
    def cross(v, level, direction):
        if direction < 0:
            k = np.where((v[:-1] > level) & (v[1:] <= level))[0]
        else:
            k = np.where((v[:-1] < level) & (v[1:] >= level))[0]
        return t[k] + (t[k + 1] - t[k]) * (v[k] - level) / (v[k] - v[k + 1])
    c_hi = cross(vc, vth, -1)
    c_lo = cross(vc, -vth, -1)
    clk_band = float(np.median(c_lo[:len(c_hi)] - c_hi[:len(c_lo)]))
    # fold data around each sampling instant (skip the first 2 bits: settling)
    win = np.arange(-300e-9, 300e-9 + 1e-12, 0.25e-9)
    traces_d, traces_s = [], []
    setup, hold, height = [], [], []
    for k, tk in enumerate(tf):
        if k < 2 or tk + 300e-9 > t[-1]:
            continue
        seg = np.interp(tk + win, t, vd)
        segs = np.interp(tk + win, t, vs)
        traces_d.append(seg)
        traces_s.append(segs)
    traces = np.array(traces_d + traces_s)
    # eye opening: over all traces, the window around t = 0 where every trace is beyond +/- vth with its sign
    sgn = np.sign(traces[:, int(np.argmin(np.abs(win)))])
    ok = (traces * sgn[:, None]) >= vth
    centre = int(np.argmin(np.abs(win)))
    lo_i = centre
    while lo_i > 0 and ok[:, lo_i - 1].all():
        lo_i -= 1
    hi_i = centre
    while hi_i < len(win) - 1 and ok[:, hi_i + 1].all():
        hi_i += 1
    setup_ns = -win[lo_i] * 1e9            # time the data is valid before the sampling instant
    hold_ns = win[hi_i] * 1e9              # and after it
    eye_h = float(np.min(np.abs(traces[:, centre])) * 2)   # inner eye height at the sampling instant (both sides)
    vmin = float(np.min(np.abs(traces[:, centre])))
    # margins against the clock's threshold band (the head may trigger anywhere in it)
    setup_m = setup_ns - clk_band * 1e9
    hold_m = hold_ns - clk_band * 1e9
    return dict(win=win, traces=traces, setup_ns=setup_ns, hold_ns=hold_ns, eye_height_V=eye_h,
                min_level_V=vmin, clk_band_ns=clk_band * 1e9, setup_margin_ns=setup_m, hold_margin_ns=hold_m,
                vdiff_clock_pp=float(np.max(vc) - np.min(vc)), n_traces=len(traces))


def plot_eye(res, cases):
    def fn(st):
        fig, axes = C.figure(st, 1, len(cases), sharey=True)
        axes = np.atleast_1d(axes)
        for ax, case in zip(axes, cases):
            r = res[case["name"]]
            C.style_axes(ax, st)
            for tr in r["traces"]:
                ax.plot(r["win"] * 1e9, tr, color=C.SERIES[0], lw=st["lw"] * 0.35, alpha=0.35)
            ax.axhspan(-0.2, 0.2, color=C.CRITICAL, alpha=0.08, lw=0)
            ax.axhline(0.2, color=C.INK2, lw=st["ref_lw"] * 0.7, ls=(0, (6, 4)))
            ax.axhline(-0.2, color=C.INK2, lw=st["ref_lw"] * 0.7, ls=(0, (6, 4)))
            ax.axvline(0, color=C.INK2, lw=st["ref_lw"] * 0.7, ls=(0, (6, 4)))
            ax.set_xlim(-300, 300)
            ax.set_xticks([-250, 0, 250])
            lab = f"{case['L']:g} m" + (", worst" if "worst" in case["name"] else "") + \
                  (", no termination" if case["term"] == "none" else "")
            ax.set_title(lab, fontsize=st["label"], color=C.INK, loc="left")
            ax.text(-235, 0.55 * r['min_level_V'], f"eye {r['setup_ns'] + r['hold_ns']:.0f} ns\n"
                                f"±{r['min_level_V']:.2f} V",
                    fontsize=st["note"], color=C.INK2, va="center", ha="left",
                    bbox=dict(fc=C.SURFACE, ec="none", pad=2), zorder=5)
        axes[0].set_ylabel("data at the head, differential (V)")
        fig.supxlabel("time from the clock's sampling (falling) edge, ns", fontsize=st["label"], color=C.INK2)
        C.title(fig, st, "XY2-100 data eye at the hurrySCAN 25 (simulated, ngspice)",
                "SYNC and CHAN1 folded on the CLOCK's falling edge; shaded band: the receiver's ±200 mV threshold")
        fig.subplots_adjust(left=0.07, right=0.98, bottom=0.16, top=0.80 if st["dpi"] == 150 else 0.78, wspace=0.08)
        return fig
    return fn


def main():
    res, summary = {}, {}
    for case in CASES:
        dk, data, sync, t0 = deck(case)
        C.run(case["name"], dk)
        d = C.read_wrdata(f"{case['name']}.txt")
        r = analyze(case, d, data, t0)
        res[case["name"]] = r
        summary[case["name"]] = {k: (round(v, 2) if isinstance(v, float) else v) for k, v in r.items()
                                 if k not in ("win", "traces")}
        summary[case["name"]].update(dict(length_m=case["L"], z0_ohm=case["z0"], driver=case["drv"],
                                          termination=case["term"], driver_rise_ns=case["tr"] * 1e9,
                                          driver_diff_skew_ns=case["dskew"] * 1e9))
        print(case["name"], summary[case["name"]])
        (C.OUT / f"{case['name']}.txt").unlink()          # big; the JSON keeps the numbers
    wc, ty = sum(SKEW_WC.values()), sum(SKEW_TYP.values())
    w5 = summary["rs422_5m_worst"]
    budget = dict(skew_worst_case_ns=wc, skew_typical_ns=ty, skew_items_worst=SKEW_WC, skew_items_typ=SKEW_TYP,
                  setup_margin_5m_worst_after_skew_ns=round(w5["setup_margin_ns"] - wc, 1),
                  hold_margin_5m_worst_after_skew_ns=round(w5["hold_margin_ns"] - wc, 1),
                  setup_margin_5m_typ_after_skew_ns=round(summary["rs422_5m_typ"]["setup_margin_ns"] - ty, 1),
                  hold_margin_5m_typ_after_skew_ns=round(summary["rs422_5m_typ"]["hold_margin_ns"] - ty, 1))
    C.save_json("rs422", dict(label="simulated (ngspice 45, RLGC ladder line); skews: data sheet maxima and estimates as listed",
                              cases=summary, budget=budget))
    figs = C.save_both("rs422_eyes", plot_eye(res, CASES[:4]))
    figs += C.save_both("rs422_eye_5m_unterminated", plot_eye(res, CASES[4:]))
    print(budget)
    return summary, budget, figs


if __name__ == "__main__":
    main()
