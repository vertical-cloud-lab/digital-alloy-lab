"""Sim 3: laser gate and the two hardware watchdogs (design/spec.md §3, §4).

Logic side (3.3 V): U10 74LVC1G123 frame watchdog (B = XY_SYNC, one rising edge per 10 us frame; 30.1 k, 1.0 nF C0G)
-> SYNC_OK; U12 74LVC1G123 firmware watchdog (B = WD_HB, a rising edge every 2 ms; 49.9 k, 100 nF X7R) -> HB_OK;
U11 AND -> ARM; U13 AND (GATE_REQ, ARM) -> GATE_DRV. GATE_DRV and ARM each light a 6N137's LED through 150 ohm.
Laser side: U20 (gate opto) output with 1 k pull-up to +5V_L = /GATE -> UCC27517 IN-; U21 (arm opto) output with 1 k
pull-up = /ARM -> Q2 2N7002 (10 k pull-up) -> ARM_L -> UCC27517 IN+. UCC27517 at 12 V -> 100 ohm -> the laser's
MODULATION input (model: an opto LED, 1.2 V + 1.5 kohm, ~6.8 mA at 12 V, estimate from "5-24 V, 6 mA sink") with
470 pF of BNC cable and the board's 10 k pull-down.

Cases: normal gate edges; frames stop (PIO underrun: SYNC stalls high, or low) with GATE_REQ stuck high; a firmware
hang with frames still running (heartbeat stalls); logic-side power-up; each at typical and worst-case corners.
"""
from __future__ import annotations

import numpy as np

import common as C
import models as M

VCC = 3.3
F_PERIOD = 10e-6          # XY2-100 frame (20 bits at 2 MHz)
HB_HALF = 1e-3            # firmware toggles WD_HB every 1 ms


def corners():
    """tw corners for both one-shots: K (TI Fig. 5-6 ~1.2 at 1 nF, ~1.0 at 100 nF; +/-10 % estimate), R 1 %,
    C 5 % (C0G, frame) or -20/+10 % (X7R 10 % plus temperature and DC bias at 3.3 V, estimate, heartbeat)."""
    fr = dict(typ=(30.1e3, 1.0e-9, 1.20), short=(30.1e3 * 0.99, 1.0e-9 * 0.95, 1.08),
              long=(30.1e3 * 1.01, 1.0e-9 * 1.05, 1.32))
    hb = dict(typ=(49.9e3, 100e-9, 1.00), short=(49.9e3 * 0.99, 100e-9 * 0.80, 0.90),
              long=(49.9e3 * 1.01, 100e-9 * 1.10, 1.10))
    return fr, hb


def deck(name, fr, hb, *, t_stop_sync=None, sync_stuck="low", t_stop_hb=None, hb_stuck="low", gate="on",
         tstop=150e-6, opto_td=40e-9, ucc_td=13e-9, and_td=3e-9, q_corner="typ", power_up=False, tmax="20n"):
    """Write one deck. gate: 'on' = GATE_REQ held high from 2 us; 'pulses' = 20 us on / 20 us off."""
    lines = [f"* gate and watchdogs: {name}", M.MONO, M.AND2, M.OPTO, M.UCC]
    # supplies
    if power_up:
        lines += ["VCC vcc 0 PWL(0 0 1m 3.3)"]                      # logic rail ramps 0 -> 3.3 V in 1 ms
    else:
        lines += ["VCC vcc 0 3.3"]
    lines += ["V5L v5l gl 5", "V12L v12l gl 12", "RGL gl 0 1G"]    # laser side, floating on 1 Gohm
    # power-on clear for both one-shots (10 k, 100 nF)
    lines += ["RCLR vcc clr 10k", "CCLR clr 0 100n IC=0"]
    # XY2-100 SYNC: high for bits 0-18 (9.5 us), low for bit 19 (0.5 us); starts at 1 us
    nfr = int(tstop / F_PERIOD) + 2
    pts = [(0.0, 0.0)]
    t0 = 1e-6
    for i in range(nfr):
        ts = t0 + i * F_PERIOD
        if t_stop_sync is not None and ts > t_stop_sync:
            if sync_stuck == "high":
                pts += [(ts + 1e-9, 0.0), (ts + 2e-9, VCC)]  # one last rise that never falls? no: stall high
                pts = pts[:-2]
                pts += [(ts - 0.5e-6, 0.0), (ts - 0.5e-6 + 1e-9, 0.0)]
            break
        pts += [(ts, 0.0), (ts + 1e-9, VCC), (ts + 9.5e-6, VCC), (ts + 9.5e-6 + 1e-9, 0.0)]
    if t_stop_sync is not None and sync_stuck == "high":
        # SYNC stays high from the start of the next frame's bit 0 onward, with no further rising edge... the PIO
        # stalls mid-frame: hold whatever level the last bit left (high during bits 0-18)
        last = max(p for p in range(len(pts)) if pts[p][1] == VCC)
        pts = pts[:last + 1]
    pts = sorted(set(pts))
    lines.append("VSYNC sync 0 PWL(" + " ".join(f"{t:.6e} {v:.3f}" for t, v in pts) + ")")
    # heartbeat: toggles every 1 ms from 0.5 ms
    hpts = [(0.0, 0.0)]
    nhb = int(tstop / HB_HALF) + 2
    lvl = 0.0
    for i in range(nhb):
        th = 0.5e-3 + i * HB_HALF
        if t_stop_hb is not None and th > t_stop_hb:
            break
        hpts += [(th, lvl), (th + 1e-9, VCC - lvl)]
        lvl = VCC - lvl
    if t_stop_hb is not None and hb_stuck == "high" and hpts[-1][1] < 1:
        th = hpts[-1][0] + HB_HALF
        hpts += [(th, 0.0), (th + 1e-9, VCC)]
    if t_stop_hb is None:
        pass
    lines.append("VHB hb 0 PWL(" + " ".join(f"{t:.6e} {v:.3f}" for t, v in hpts) + ")")
    # before the firmware starts (power-up case), the heartbeat and SYNC are idle low; the first HB edge is at 0.5 ms
    # GATE_REQ
    if gate == "on":
        lines.append("VGREQ greq 0 PWL(0 0 2u 0 2.001u 3.3)")
    elif gate == "pulses":
        lines.append("VGREQ greq 0 PULSE(0 3.3 20u 1n 1n 20u 40u)")
    else:
        lines.append("VGREQ greq 0 0")
    rf, cf, kf = fr
    rh, ch, kh = hb
    lines += [f"XU10 sync clr syncok vcc mono rext={rf:.5g} cext={cf:.5g} k={kf:.4g} tdis=30n",
              f"XU12 hb clr hbok vcc mono rext={rh:.5g} cext={ch:.5g} k={kh:.4g} tdis=500n",
              f"XU11 syncok hbok arm vcc and2 td={and_td:.3g}",
              f"XU13 greq arm gdrv vcc and2 td={and_td:.3g}",
              "R20 gdrv a20 150", f"XU20 a20 0 ngate gl opto td={opto_td:.3g}",
              "R21 arm a21 150", f"XU21 a21 0 narm gl opto td={opto_td:.3g}",
              "R20p v5l ngate 1k", "R21p v5l narm 1k",
              "R2p v5l arml 10k", M.nmos_inst("Q2", "arml", "narm", "gl", q_corner),
              f"XU27 v12l gl arml ngate gout ucc td={ucc_td:.3g}",
              "R13 gout gpin 100", "R13pd gpin gl 10k", "Ccab gpin gl 470p",
              "Dlas gpin las dlas", ".model dlas d is=1e-18 n=1.6", "Rlas las gl 1.5k"]
    lines.append(".options method=gear reltol=1e-4 abstol=1e-10")
    lines.append(C.ctrl(f"tran 1n {tstop:.6e} 0 {tmax} uic\n"
                        f"wrdata out/{name}.txt v(sync) v(hb) v(greq) v(syncok) v(hbok) v(arm) v(gdrv) "
                        f"v(ngate,gl) v(narm,gl) v(arml,gl) v(gpin,gl) v(clr) v(vcc)"))
    return "\n".join(lines)


def crossing(t, v, level, direction, after=0.0):
    m = t >= after
    tt, vv = t[m], v[m]
    if direction > 0:
        k = np.where((vv[:-1] < level) & (vv[1:] >= level))[0]
    else:
        k = np.where((vv[:-1] > level) & (vv[1:] <= level))[0]
    if len(k) == 0:
        return None
    k = k[0]
    return float(tt[k] + (tt[k + 1] - tt[k]) * (vv[k] - level) / (vv[k] - vv[k + 1]))


def last_rise_before(t, v, tlim, level=1.65):
    k = np.where((v[:-1] < level) & (v[1:] >= level) & (t[1:] <= tlim))[0]
    return float(t[k[-1] + 1]) if len(k) else None


def main():
    fr, hb = corners()
    res = {}
    runs = []
    # 1. normal gate edges (typ, and max opto/driver delays)
    for corner, (otd, utd, atd) in dict(typ=(40e-9, 13e-9, 3e-9), max=(75e-9, 23e-9, 4e-9)).items():
        nm = f"gate_edges_{corner}"
        C.run(nm, deck(nm, fr["typ"], hb["typ"], gate="pulses", tstop=130e-6, opto_td=otd, ucc_td=utd, and_td=atd,
                       tmax="2n"))
        d = C.read_wrdata(f"{nm}.txt")
        t = d["time"]
        ons, offs = [], []
        for k in range(3):
            tr = 20e-6 + k * 40e-6
            t_req_on = crossing(t, d["v(greq)"], 1.65, +1, tr - 1e-6)
            t_out_on = crossing(t, d["v(gpin,gl)"], 6.0, +1, tr - 1e-6)
            t_req_off = crossing(t, d["v(greq)"], 1.65, -1, tr + 1e-6)
            t_out_off = crossing(t, d["v(gpin,gl)"], 6.0, -1, tr + 1e-6)
            if None not in (t_req_on, t_out_on, t_req_off, t_out_off):
                ons.append(t_out_on - t_req_on)
                offs.append(t_out_off - t_req_off)
        v_on = float(np.max(d["v(gpin,gl)"]))
        res[nm] = dict(on_delay_ns=round(np.mean(ons) * 1e9, 1), off_delay_ns=round(np.mean(offs) * 1e9, 1),
                       on_minus_off_ns=round((np.mean(ons) - np.mean(offs)) * 1e9, 1), gate_high_V=round(v_on, 2))
        runs.append((nm, d))
        print(nm, res[nm])
    # 2. frames stop (SYNC stalls low or high) with GATE_REQ stuck high, at the corners
    for stuck in ("low", "high"):
        for corner in ("short", "typ", "long"):
            otd, utd = (75e-9, 23e-9) if corner == "long" else ((40e-9, 13e-9) if corner == "typ" else (20e-9, 4e-9))
            nm = f"gate_sync_stop_{stuck}_{corner}"
            C.run(nm, deck(nm, fr[corner], hb["typ"], t_stop_sync=60e-6, sync_stuck=stuck, gate="on", tstop=130e-6,
                           opto_td=otd, ucc_td=utd, tmax="5n"))
            d = C.read_wrdata(f"{nm}.txt")
            t = d["time"]
            t_last = last_rise_before(t, d["v(sync)"], 200e-6)
            t_off = crossing(t, d["v(gpin,gl)"], 1.0, -1, 20e-6)
            t_syncok = crossing(t, d["v(syncok)"], 1.65, -1, 20e-6)
            r, c, k = fr[corner]
            res[nm] = dict(tw_model_us=round(k * r * c * 1e6, 2),
                           last_sync_edge_us=round(t_last * 1e6, 3),
                           syncok_low_after_last_edge_us=round((t_syncok - t_last) * 1e6, 3),
                           gate_below_1V_after_last_edge_us=round((t_off - t_last) * 1e6, 3),
                           gate_below_1V_after_syncok_ns=round((t_off - t_syncok) * 1e9, 1))
            runs.append((nm, d))
            print(nm, res[nm])
    # 3. firmware hang: heartbeat stops (low or high), frames keep running
    for stuck in ("low", "high"):
        for corner in ("short", "typ", "long"):
            nm = f"gate_hb_stop_{stuck}_{corner}"
            C.run(nm, deck(nm, fr["typ"], hb[corner], t_stop_hb=3.0e-3, hb_stuck=stuck, gate="on", tstop=11e-3,
                           tmax="200n"))
            d = C.read_wrdata(f"{nm}.txt")
            t = d["time"]
            t_last = last_rise_before(t, d["v(hb)"], 20e-3)
            t_off = crossing(t, d["v(gpin,gl)"], 1.0, -1, 1e-3)
            r, c, k = hb[corner]
            res[nm] = dict(tw_model_ms=round(k * r * c * 1e3, 3), last_hb_edge_ms=round(t_last * 1e3, 3),
                           gate_below_1V_after_last_edge_ms=round((t_off - t_last) * 1e3, 3) if t_off else None,
                           frames_running=True)
            runs.append((nm, d))
            print(nm, res[nm])
            (C.OUT / f"{nm}.txt").unlink()
    # 4. logic-side power-up: 3.3 V ramps in 1 ms; GATE_REQ held high by a fault (worst case); SYNC and HB idle
    nm = "gate_power_up"
    C.run(nm, deck(nm, fr["typ"], hb["typ"], gate="on", tstop=3e-3, t_stop_sync=0.0, sync_stuck="low",
                   t_stop_hb=0.0, hb_stuck="low", power_up=True, tmax="200n"))
    d = C.read_wrdata(f"{nm}.txt")
    res[nm] = dict(gate_max_V=round(float(np.max(d["v(gpin,gl)"])), 3), arm_max_V=round(float(np.max(d["v(arm)"])), 3),
                   note="SYNC and the heartbeat idle (firmware not started): ARM and the gate stay low")
    runs.append((nm, d))
    print(nm, res[nm])
    # Monte Carlo on tw (analytic: tw = K R C) + delays
    rng = np.random.default_rng(551)
    n = 20000
    kf = rng.uniform(1.08, 1.32, n)
    rf = 30.1e3 * (1 + rng.uniform(-0.01, 0.01, n))
    cf = 1.0e-9 * (1 + rng.uniform(-0.05, 0.05, n))
    dly = rng.uniform(20e-9, 75e-9, n) + rng.uniform(4e-9, 23e-9, n) + rng.uniform(1e-9, 4e-9, n) * 2 + 20e-9
    twf = kf * rf * cf + dly
    kh = rng.uniform(0.90, 1.10, n)
    rh = 49.9e3 * (1 + rng.uniform(-0.01, 0.01, n))
    chh = 100e-9 * (1 + rng.uniform(-0.20, 0.10, n))
    twh = kh * rh * chh
    mc = dict(n=n, frame_tw_us=dict(min=round(twf.min() * 1e6, 2), p50=round(np.median(twf) * 1e6, 2),
                                     max=round(twf.max() * 1e6, 2)),
              heartbeat_tw_ms=dict(min=round(twh.min() * 1e3, 3), p50=round(np.median(twh) * 1e3, 3),
                                   max=round(twh.max() * 1e3, 3)),
              frame_false_trip_margin=round(twf.min() / F_PERIOD, 2),
              heartbeat_false_trip_margin=round(twh.min() / (2 * HB_HALF), 2),
              assumptions="uniform: K 1.08-1.32 (1 nF) and 0.90-1.10 (100 nF), R +/-1 %, C +/-5 % (C0G) and "
                          "-20/+10 % (X7R incl. temperature and DC bias), delays 6N137 20-75 ns, UCC27517 4-23 ns")
    res["monte_carlo"] = mc
    print(mc)
    C.save_json("gate", dict(label="simulated (ngspice, behavioral models from the data sheets) and Monte Carlo on "
                                   "the data-sheet tolerances", results=res))
    plots(runs, res)
    for nm, _ in runs:
        p = C.OUT / f"{nm}.txt"
        if p.exists():
            p.unlink()
    return res


def plots(runs, res):
    d_stop = dict(runs)["gate_sync_stop_low_long"]
    d_edge = dict(runs)["gate_edges_max"]

    def fn_stop(st):
        fig, axes = C.figure(st, 3, 1, sharex=True)
        t = d_stop["time"] * 1e6
        rows = [("v(sync)", "XY2-100 SYNC (3.3 V logic)", C.SERIES[0]),
                ("v(syncok)", "frame watchdog SYNC_OK", C.SERIES[1]),
                ("v(gpin,gl)", "gate at the laser input (V)", C.SERIES[2])]
        for ax, (key, lab, col) in zip(axes, rows):
            C.style_axes(ax, st)
            ax.plot(t, d_stop[key], color=col, lw=st["lw"])
            ax.set_ylabel(lab, rotation=0, ha="left", va="bottom", fontsize=st["label"])
            ax.yaxis.set_label_coords(0.0, 1.02)
        r = res["gate_sync_stop_low_long"]
        t_last = r["last_sync_edge_us"]
        t_off = t_last + r["gate_below_1V_after_last_edge_us"]
        for ax in axes:
            ax.axvline(t_last, color=C.INK2, lw=st["ref_lw"], ls=(0, (6, 4)))
            ax.axvline(t_off, color=C.INK2, lw=st["ref_lw"], ls=(0, (6, 4)))
        axes[2].annotate("", xy=(t_off, 6), xytext=(t_last, 6),
                         arrowprops=dict(arrowstyle="<->", color=C.INK, lw=st["ref_lw"]))
        axes[2].text((t_last + t_off) / 2, 7.0, f"{r['gate_below_1V_after_last_edge_us']:.1f} µs (worst corner)",
                     ha="center", va="bottom", fontsize=st["note"], color=C.INK)
        axes[2].set_xlabel("time (µs)")
        axes[2].set_ylim(-1, 14.5)
        axes[0].set_xlim(30, 120)
        C.title(fig, st, "Frames stop: the gate drops in ~42 µs (simulated, worst-case corner)",
                "GATE_REQ held high (hung firmware); the PIO stalls at 60 µs; K, R, C at their long limits, "
                "slowest optocoupler and driver")
        fig.subplots_adjust(left=0.07, right=0.98, bottom=0.10, top=0.82, hspace=0.55)
        return fig

    def fn_edges(st):
        fig, ax = C.figure(st)
        C.style_axes(ax, st)
        t = d_edge["time"] * 1e6
        m = (t > 59.85) & (t < 60.35)
        ax.plot((t[m] - 60) * 1e3, d_edge["v(greq)"][m], color=C.SERIES[0], lw=st["lw"], label="GATE_REQ (Pico, 3.3 V)")
        ax.plot((t[m] - 60) * 1e3, d_edge["v(gpin,gl)"][m], color=C.SERIES[1], lw=st["lw"],
                label="gate at the laser (12 V)")
        ax.set_xlabel("time from GATE_REQ falling (ns)")
        ax.set_ylabel("V")
        ax.legend(fontsize=st["legend"], frameon=False, loc="center right")
        r = res["gate_edges_max"]
        C.title(fig, st, f"Gate off delay {r['off_delay_ns']:.0f} ns, on delay {r['on_delay_ns']:.0f} ns "
                         "(simulated, slowest parts)",
                "AND gate, 6N137 optocoupler (75 ns max), UCC27517 driver (23 ns max), 100 ohm, 470 pF of cable")
        fig.subplots_adjust(left=0.08, right=0.98, bottom=0.14, top=0.82)
        return fig

    C.save_both("gate_frames_stop", fn_stop)
    C.save_both("gate_edges", fn_edges)


if __name__ == "__main__":
    main()
