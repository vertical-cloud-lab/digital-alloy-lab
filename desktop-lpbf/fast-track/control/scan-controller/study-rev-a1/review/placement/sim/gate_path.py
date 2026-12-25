#!/usr/bin/env python3
"""Item 2 (and item 1a): the laser gate from U20's output to the laser's input, with the copper as routed.

    python3 gate_path.py [round2|revA|all]        # writes ../out/gate_path_<board>.json

Circuit (kicad/design.py): U20 (6N137) output pulls NGATE low against R31 (1 k to +5V_L) -> U27 (UCC27517) IN-,
IN+ = ARM_L held high (armed) -> OUT (GATE_DRV_L, also R36 4.7 k + D9) -> R34 100 ohm -> GATE_OUT (D11 SMAJ15A, R35
10 k, TP44) -> J3.1 -> cable -> laser input. +12V_L (PS2 -> C34, U22, U26, U27 with C49/C50) and +5V_L (U22 -> R31,
the 6N137s, DAC, REF) are in the deck as well, routed or ideal with the rest, so the same run gives the dips of item
1a. Nets as copper: +12V_L, +5V_L, NGATE, GATE_DRV_L, GATE_OUT (extract.py); grounds as in simlib.py.

Models (data sheets, or estimates where marked):
- U20 output: a switch to GND_L whose conductance ramps to 1/20 ohm over 10 ns, 15 pF (sim/spice/models.py OPTO);
  the opto's own delay (35-75 ns, data sheet) is the same in both cases and is not in the delays below.
- U27: IN- thresholds 2.2 V rising, 1.2 V falling (data sheet), 13 ns delay (typ), output edges as an RC of 3.6 ns
  (8-9 ns 10-90 %, near the data sheet's 9 / 7 ns into 1.8 nF), pull-up 5 ohm and pull-down 0.5 ohm (estimates),
  break-before-make (no shoot-through; the real part's is small and not published), 20 pF on the output pin to its
  ground (estimate: without it the model discharges a bare 0.4 pF node in picoseconds, which is not a real edge).
- D11 SMAJ15A: junction capacitance 1 nF at 0 V, VJ 0.7 V, M 0.4 (about 310 pF at 12 V; estimate for a 400 W SMA
  TVS), breakdown 16.7 V. D9: red LED, 1.9 V.
- Cable: 1 m and 3 m, 5 ns/m, lossless; 100 ohm (the installed review's CABLES.md: two shielded pairs from J3 to the
  laser's BNC and DA-15) and 50 ohm (coax, the worse case for R34's match); laser input 2 kohm || 20 pF
  (spec.md: "5-24 V CMOS, 6 mA sink" at 12 V; estimate).
Measured: the delay from U20's output switching to 50 % at J3.1 and at the laser, the 10-90 % edge at the laser,
overshoot and ringing at J3.1 and the laser, the dip of +12V_L at U27's pins and of +5V_L at the DAC and REF, and
U27's ground bounce.
"""
from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import simlib as S  # noqa: E402

T_ON, T_OFF, T_END = 50e-9, 3.0e-6, 6.0e-6
V_TH_LASER = 2.5          # a 5 V CMOS input's threshold, for "could the laser see an extra edge" (estimate)


def deck(bname, case, cable_m, planes=S.PLANES, z0=50.0):
    b = S.board(bname, planes)
    nets = {n: S.CuNet(b, n, case) for n in ("+12V_L", "+5V_L", "NGATE", "GATE_DRV_L", "GATE_OUT")}
    g27, gl27 = S.gnd_node(case, "U27")
    g20, gl20 = S.gnd_node(case, "U20")
    if case == "ideal":                 # named nodes held at 0, so v(a, g) works in both cases
        g27, gl27, g20, gl20 = "g_U27", "Vg_U27 g_U27 0 0\n", "g_U20", "Vg_U20 g_U20 0 0\n"
    s = f"* laser gate path, {bname}, {case}, {cable_m} m of {z0:g} ohm cable\n" + gl27 + gl20
    v12, v5 = nets["+12V_L"], nets["+5V_L"]
    # rails: drop the DC loads this deck models itself (U27's output, R31's pull-up)
    saved12 = S.RAILS["+12V_L"]["loads"].pop("U27.1")
    saved5 = S.RAILS["+5V_L"]["loads"].pop("R31.1")
    s += S.rail_text("+12V_L", case, v12, gnd_for={})
    s += S.rail_text("+5V_L", case, v5, gnd_for={})
    S.RAILS["+12V_L"]["loads"]["U27.1"] = saved12
    S.RAILS["+5V_L"]["loads"]["R31.1"] = saved5
    ng, gd, go = nets["NGATE"], nets["GATE_DRV_L"], nets["GATE_OUT"]
    s += ng.text + gd.text + go.text
    # R31 pull-up, U20 output switch
    s += f"R31 {v5.node('R31.1')} {ng.node('R31.2')} 1k\n"
    s += (f"Vop opc 0 PWL(0 0 {T_ON:g} 0 {T_ON + 10e-9:g} 1 {T_OFF:g} 1 {T_OFF + 10e-9:g} 0)\n"
          f"Bop {ng.node('U20.6')} {g20} I = V({ng.node('U20.6')},{g20})*(V(opc)/20 + 1e-9)\n"
          f"Cop {ng.node('U20.6')} {g20} 15p\n")
    # U27: IN- comparator with hysteresis, IN+ high, 13 ns, output stage from its own VDD and ground pins
    vin, vdd, out = ng.node("U27.4"), v12.node("U27.1"), gd.node("U27.5")
    s += (f"Cin27 {vin} {g27} 3p\nRpu27 {vin} {vdd} 200k\n"
          # a smooth Schmitt trigger: the threshold is 2.2 V while the input reads low and 1.2 V while it reads high
          f"Bhn hn 0 V = 0.5*(1+tanh((V({vin},{g27}) - 2.2 + V(hnm))/0.03))\nRhn hn hnm 1k\nChn hnm 0 1p\n"
          f"Blg lg 0 V = 1 - V(hnm)\nTdl lg 0 lgd 0 Z0=50 TD=13n\nRdl lgd 0 50\n"
          f"Rsm lgd ctl 1k\nCsm ctl 0 3.6p IC=0\n"
          # break before make: the pull-up conducts only above ctl = 0.5, the pull-down only below
          f"Bup {vdd} {out} I = V({vdd},{out})*max(0, 2*V(ctl)-1)/5\n"
          f"Bdn {out} {g27} I = V({out},{g27})*max(0, 1-2*V(ctl))/0.5\n"
          f"Rleak27 {out} {g27} 1meg\nCout27 {out} {g27} 20p\n"
          f"Iq27 {vdd} {g27} 0.3m\n")
    # gate output network
    s += (f"R36 {gd.node('R36.1')} led9 4.7k\nD9 led9 0 dled\n.model dled d is=1e-18 n=2 rs=10\n"
          f"R34 {gd.node('R34.1')} {go.node('R34.2')} 100\n"
          f"D11 0 {go.node('D11.1')} dtvs\n.model dtvs d is=1e-12 n=1.1 cjo=1n vj=0.7 m=0.4 bv=16.7 ibv=1m\n"
          f"R35 {go.node('R35.1')} 0 10k\n")
    j31 = go.node("J3.1")
    td = 5e-9 * cable_m
    s += f"Tcab {j31} 0 las 0 Z0={z0:g} TD={td:g}\nRlas las 0 2k\nClas las 0 20p\n"
    vec = (f"v({j31}) v(las) v({out}) v({vin},{g27}) v({vdd},{g27}) v({v12.node('U26.7')}) v({v5.node('U24.1')}) "
           f"v({v5.node('U25.1')}) v({g27}) v({v12.node('U22.3')})")
    s += (".options method=gear reltol=1e-4 abstol=1e-10\n.control\nset wr_singlescale\nset wr_vecnames\n"
          f"tran 0.05n {T_END:g} 0 0.1n\nwrdata w.dat {vec}\n.endc\n.end\n")
    return s


def cross(t, v, level, t_from, rising=True):
    for i in range(1, len(t)):
        if t[i] < t_from:
            continue
        if (rising and v[i - 1] < level <= v[i]) or (not rising and v[i - 1] > level >= v[i]):
            return t[i - 1] + (level - v[i - 1]) / (v[i] - v[i - 1]) * (t[i] - t[i - 1])
    return None


def analyze(d):
    t = d["time"]
    cols = list(d)[1:]
    j, las, out, vin, vdd, v26, vdac, vref, g27, v22 = (d[c] for c in cols)

    def at(v, tt):
        k = min(range(len(t)), key=lambda i: abs(t[i] - tt))
        return v[k]

    def win(v, a, b_):
        return [v[i] for i in range(len(t)) if a <= t[i] <= b_]
    res = {}
    for name, v in (("j31", j), ("laser", las)):
        hi = at(v, T_OFF - 50e-9)
        lo = at(v, T_ON - 10e-9)
        r = {"v_high": hi, "v_low_before": lo}
        t50 = cross(t, v, 0.5 * hi, T_ON, True)
        r["on_delay_ns"] = (t50 - T_ON) * 1e9 if t50 else None
        t10, t90 = cross(t, v, 0.1 * hi, T_ON, True), cross(t, v, 0.9 * hi, T_ON, True)
        r["on_rise_10_90_ns"] = (t90 - t10) * 1e9 if (t10 and t90) else None
        r["on_overshoot_V"] = max(win(v, T_ON, T_OFF)) - hi
        r["on_min_after_90_V"] = min(win(v, t90, T_OFF)) if t90 else None
        t50f = cross(t, v, 0.5 * hi, T_OFF, False)
        r["off_delay_ns"] = (t50f - T_OFF) * 1e9 if t50f else None
        f90, f10 = cross(t, v, 0.9 * hi, T_OFF, False), cross(t, v, 0.1 * hi, T_OFF, False)
        r["off_fall_90_10_ns"] = (f10 - f90) * 1e9 if (f10 and f90) else None
        r["off_undershoot_V"] = min(win(v, T_OFF, T_END))
        f02 = cross(t, v, 0.02 * hi, T_OFF, False)
        r["off_rebound_max_V"] = max(win(v, f02, T_END)) if f02 else None
        r["stretch_ns_vs_input"] = None
        res[name] = r
    res["u27_out"] = dict(on_delay_ns=((cross(t, out, 6.0, T_ON, True) or 0) - T_ON) * 1e9,
                          off_delay_ns=((cross(t, out, 6.0, T_OFF, False) or 0) - T_OFF) * 1e9)
    res["ngate_at_u27"] = dict(
        fall_to_1v2_ns=((cross(t, vin, 1.2, T_ON, False) or 0) - T_ON) * 1e9,
        rise_to_2v2_ns=((cross(t, vin, 2.2, T_OFF, True) or 0) - T_OFF) * 1e9,
        min_while_off_V=min(win(vin, 0, T_ON) + win(vin, T_OFF + 200e-9, T_END)),
        max_while_on_V=max(win(vin, T_ON + 100e-9, T_OFF)))

    def dip(v, edges):
        out_ = {}
        for nm, te in edges:
            v0 = at(v, te - 5e-9)
            w = win(v, te, te + 1.0e-6)
            out_[nm] = dict(v0=v0, dip=v0 - min(w), over=max(w) - v0)
        return out_
    edges = (("on", T_ON), ("off", T_OFF))
    res["rail_dips"] = {"U27 VDD-GND (U27.1)": dip(vdd, edges), "U26.7 (OPA197 V+)": dip(v26, edges),
                        "U22.3 (78L05 in)": dip(v22, edges), "U24.1 (DAC VDD)": dip(vdac, edges),
                        "U25.1 (REF in)": dip(vref, edges)}
    res["u27_gnd_bounce_mV"] = 1e3 * max(abs(x) for x in g27)
    return res


def main():
    S.init()
    which = sys.argv[1] if len(sys.argv) > 1 else "all"
    for bname in (["round2", "revA"] if which == "all" else [which]):
        out = dict(board=bname, cases={})
        for cable, z0 in ((1.0, 50.0), (3.0, 50.0), (1.0, 100.0), (3.0, 100.0)):
            for case in ("ideal", "routed"):
                try:
                    r = S.run(deck(bname, case, cable, z0=z0), timeout=90)
                except Exception as e:          # record and go on: one stuck run must not cost the rest
                    print(f"[{bname}] {case} {cable:g} m {z0:g} ohm: FAILED ({str(e)[-120:]})", flush=True)
                    out["cases"][f"{case}_{cable:g}m_{z0:g}ohm"] = dict(failed=str(e)[-300:])
                    continue
                d = S.read_dat(r["_files"]["w.dat"])
                a = analyze(d)
                out["cases"][f"{case}_{cable:g}m_{z0:g}ohm"] = a
                L = a["laser"]
                print(f"[{bname}] {case:6s} {cable:g} m {z0:g} ohm: laser on {L['on_delay_ns']:.1f} ns (rise {L['on_rise_10_90_ns']:.1f}), "
                      f"off {L['off_delay_ns']:.1f} ns (fall {L['off_fall_90_10_ns']:.1f}); J3.1 overshoot "
                      f"{a['j31']['on_overshoot_V'] * 1e3:.0f} mV, undershoot {a['j31']['off_undershoot_V'] * 1e3:.0f} mV, "
                      f"rebound {a['j31']['off_rebound_max_V'] * 1e3:.0f} mV; U27 VDD dip on/off "
                      f"{a['rail_dips']['U27 VDD-GND (U27.1)']['on']['dip'] * 1e3:.0f}/"
                      f"{a['rail_dips']['U27 VDD-GND (U27.1)']['off']['dip'] * 1e3:.0f} mV; "
                      f"DAC VDD dip {a['rail_dips']['U24.1 (DAC VDD)']['on']['dip'] * 1e3:.2f} mV; "
                      f"gnd bounce {a['u27_gnd_bounce_mV']:.0f} mV", flush=True)
        print("wrote", S.save(f"gate_path_{bname}.json", out))


if __name__ == "__main__":
    main()
