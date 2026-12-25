#!/usr/bin/env python3
"""Item 1: the supply rails as routed. DC drop, impedance at the IC supply pins, and the dips when loads switch.

    python3 rails.py [round2|revA|all] [--planes-all]       # writes ../out/rails_<board>.json

For each rail (+3V3, +3V3_H, +5V_H, +5V_L, +12V_L; +5V was the buck review) and each case ("ideal": every pad of
the rail is one node; "routed": the rail's tracks and vias from extract.py), with the models in simlib.py:

1. DC: every load at its nominal current (simlib.RAILS); the drop from the source pad to each load pad.
2. Impedance: 1 A AC into each IC supply pad, the source's voltage AC-grounded; |Z| at 1, 10, 100 MHz and its peak
   between 1 and 100 MHz (where it rises all the way, the peak is the 100 MHz value).
3. Transients (ngspice), the rail as above plus:
   (b) +3V3_H: the four SP3485 drivers (U33-U36) switching together every 250 ns (the 2 MHz XY2-100 clock's edges;
       data and SYNC change on the same edges, so all four at once is the worst case). Each output is a pair of
       switches of 20 ohm (VOD 2.5 V into 120 ohm, sim/spice/rs422.py's typical driver) whose conductance ramps
       over 5 ns (data sheet typical rise) with a square law, so the half-bridge conducts through for part of the
       edge (estimate); B lags A by 2 ns (typical skew); 75 pF of PSM712 on each line (data sheet typ at 0 V);
       a matched 120 ohm pair, which the driver sees as 120 ohm between A and B (a terminated line reflects nothing).
   (c) +3V3, three logic events, each a set of current pulses at the IC supply pads, the charge each output puts
       into the copper and the inputs of its net (copper C from the extraction, 4 pF per LVC input, 2 ns edges),
       plus Cpd x VCC / 2 per edge (Cpd 15 pF, 74LVC1G data sheets), plus DC steps:
       c1 gate on: U13 -> GATE_DRV, U52 -> DWELL_WIN (6 ns later), U57 -> GATE_FINAL (8 ns later) with U20's LED
          (10 mA through 150 ohm) and D5 (1.4 mA) switching on;
       c2 isolator side-1 steps: U31's four channels (1.5 mA each, CA-IS3740 OOK carrier, estimate) and U23's three
          SPI channels step together every 250 ns;
       c3 ARM on: U11 -> ARM, with U21's LED and D6 (11.4 mA).
   Each IC's dip is its own VCC pad minus its own ground node (simlib.GND_PIN in the routed case).
   (a) U27 switching the laser gate is in gate_path.py, which has +12V_L and +5V_L routed as well.
"""
from __future__ import annotations

import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import simlib as S  # noqa: E402

FPTS = (1e6, 10e6, 30e6, 100e6)


def ic_supply_pads(rname, cu):
    """The IC supply pins of the rail (simlib.RAILS[...]["supply"]: inputs tied to the rail, such as U51.2 or the
    SP3485s' DE and /RE, are left out), the pads whose impedance and dips are reported."""
    return [p for p in S.RAILS[rname]["supply"] if p in cu.pads]


# ---------------------------------------------------------------------------------------------- DC
def dc(bname, rname, planes):
    b = S.board(bname, planes)
    out = {}
    for case in ("ideal", "routed"):
        cu = S.CuNet(b, rname, case)
        txt = f"* {rname} DC, {case}\n" + S.rail_text(rname, case, cu)
        pads = sorted(set(list(S.RAILS[rname]["loads"]) + [S.RAILS[rname]["src"]]))
        lets = "".join(f"let v_{p.replace('.', '_').lower()} = v({cu.node(p)})\nprint v_{p.replace('.', '_').lower()}\n"
                       for p in pads)
        txt += ".control\nop\n" + lets + ".endc\n.end\n"
        r = S.run(txt)
        vs = r[f"v_{S.RAILS[rname]['src'].replace('.', '_').lower()}"]
        out[case] = {p: vs - r[f"v_{p.replace('.', '_').lower()}"] for p in pads}
        out[case]["_v_src"] = vs
    if not out:
        return None
    return out


# ---------------------------------------------------------------------------------------------- AC
def ac(bname, rname, planes):
    b = S.board(bname, planes)
    res = {}
    for case in ("ideal", "routed"):
        cu = S.CuNet(b, rname, case)
        res[case] = {}
        for pad in ic_supply_pads(rname, cu):
            txt = f"* {rname} impedance at {pad}, {case}\n" + S.rail_text(rname, case, cu, probe_ac=pad, extra_loads=False)
            txt += (".control\nset wr_singlescale\nset wr_vecnames\nac dec 40 100k 300meg\n"
                    f"wrdata z.dat vm({cu.node(pad)})\n.endc\n.end\n")
            r = S.run(txt)
            d = S.read_dat(r["_files"]["z.dat"])
            f, z = d["frequency"], d[list(d)[1]]
            row = {}
            for fp in FPTS:
                k = min(range(len(f)), key=lambda i: abs(math.log(f[i] / fp)))
                row[f"z_{fp / 1e6:g}MHz"] = z[k]
            band = [(z[i], f[i]) for i in range(len(f)) if 1e6 <= f[i] <= 1e8]
            zm, fm = max(band)
            row["z_peak"], row["f_peak"] = zm, fm
            res[case][pad] = row
    return res


# ---------------------------------------------------------------------------------------------- transients
def rs422_drivers(case, cu, tr=5e-9, skew=2e-9, period=500e-9, t0=50e-9, ron=20.0):
    s, gnd_for = "", {}
    for k, u in enumerate(("U33", "U34", "U35", "U36")):
        g, gl = S.gnd_node(case, u)
        s += gl
        gnd_for[f"{u}.8"] = g
        v = cu.node(f"{u}.8")
        a, bb, fa, fb = f"a_{u}", f"b_{u}", f"fa_{u}", f"fb_{u}"
        s += (f"Vctl_{u} ctl_{u} 0 PULSE(0 1 {t0:g} {tr:g} {tr:g} {period / 2 - tr:g} {period:g})\n"
              f"Vctb_{u} ctb_{u} 0 PULSE(0 1 {t0 + skew:g} {tr:g} {tr:g} {period / 2 - tr:g} {period:g})\n"
              f"BAh_{u} {v} {a} I = V({v},{a})*V(ctl_{u})*V(ctl_{u})/{ron}\n"
              f"BAl_{u} {a} {g} I = V({a},{g})*(1-V(ctl_{u}))*(1-V(ctl_{u}))/{ron}\n"
              f"BBh_{u} {v} {bb} I = V({v},{bb})*(1-V(ctb_{u}))*(1-V(ctb_{u}))/{ron}\n"
              f"BBl_{u} {bb} {g} I = V({bb},{g})*V(ctb_{u})*V(ctb_{u})/{ron}\n"
              f"Rla_{u} {a} 0 1meg\nRlb_{u} {bb} 0 1meg\n"
              f"Cesd_a_{u} {a} 0 75p\nCesd_b_{u} {bb} 0 75p\n"
              f"Rline_{u} {a} {bb} 120\n")          # a matched line: the driver sees Z0 until the far end, and the end is Z0
    return s, gnd_for


def pulse_pwl(events, t_end):
    """events: list of (t_start, t_rise, t_flat, amplitude, dc_after). -> PWL text of their sum."""
    ts = {0.0, t_end}
    for (t, r, w, a, dca) in events:
        ts |= {t, t + r, t + r + w, t + 2 * r + w}
    ts = sorted(ts)

    def val(x):
        v = 0.0
        for (t, r, w, a, dca) in events:
            if x <= t:
                continue
            if x < t + r:
                v += a * (x - t) / r + dca * (x - t) / r
            elif x <= t + r + w:
                v += a + dca
            elif x < t + 2 * r + w:
                v += a * (1 - (x - t - r - w) / r) + dca
            else:
                v += dca
        return v
    return "PWL(" + " ".join(f"{x:.4e} {val(x):.6e}" for x in ts) + ")"


def net_charge_c(b, net, driver):
    """Copper C of a net (extraction) plus 4 pF per IC input pad on it (not the driver, not test points)."""
    ex = S.extract(b, net)
    c = sum(x["c_f"] for x in ex["branches"])
    n_in = sum(1 for p in ex["pads"] if p != driver and p.split(".")[0][:1] in ("U", "A"))
    return c + 4e-12 * n_in, c, n_in


CPD, VCC, TEDGE = 15e-12, 3.3, 2e-9


def logic_events(b, which, t0=20e-9, period=500e-9, t_end=1.2e-6):
    """Per-pad lists of (t, rise, flat, amplitude, dc_after) for event c1/c2/c3, and the charges used."""
    ev, info = {}, {}

    def edge(pad, net, driver, t, dc_after=0.0):
        c, ccu, nin = net_charge_c(b, net, driver)
        q = c * VCC + CPD * VCC / 2
        a = q / (TEDGE + 0.5e-9)           # trapezoid: 0.5 ns ramps, 2 ns flat
        ev.setdefault(pad, []).append((t, 0.5e-9, TEDGE - 0.5e-9, a, dc_after))
        info[net] = dict(c_copper_pF=ccu * 1e12, inputs=nin, c_total_pF=c * 1e12, charge_pC=q * 1e12, peak_mA=a * 1e3)
    if which == "c1":
        edge("U13.5", "GATE_DRV", "U13.4", t0)
        edge("U52.8", "DWELL_WIN", "U52.5", t0 + 6e-9)
        edge("U57.5", "GATE_FINAL", "U57.4", t0 + 8e-9, dc_after=11.4e-3)
    elif which == "c3":
        edge("U11.5", "ARM", "U11.4", t0, dc_after=11.4e-3)
    elif which == "c2":
        n = int(t_end / (period / 2))
        for k in range(n):
            sgn = 1 if k % 2 == 0 else -1
            t = t0 + k * period / 2
            ev.setdefault("U31.1", []).append((t, 2e-9, 0.0, 0.0, sgn * 6e-3))
            ev.setdefault("U23.1", []).append((t, 2e-9, 0.0, 0.0, sgn * 4.5e-3))
        info["U31.1"] = "4 x 1.5 mA steps"
        info["U23.1"] = "3 x 1.5 mA steps"
    return ev, info


def tran_3v3(bname, which, planes):
    b = S.board(bname, planes)
    out = {}
    t_end = 1.2e-6
    for case in ("ideal", "routed"):
        cu = S.CuNet(b, "+3V3", case)
        ev, info = logic_events(b, which, t_end=t_end)
        s, gnd_for = f"* +3V3 logic event {which}, {case}\n", {}
        pads = ic_supply_pads("+3V3", cu)
        for pad in pads:
            ref = pad.split(".")[0]
            g, gl = S.gnd_node(case, ref)
            if pad in ev or pad in S.RAILS["+3V3"]["loads"]:
                s += gl
                gnd_for[pad] = g
        s += S.rail_text("+3V3", case, cu, gnd_for=gnd_for)
        for pad, evs in ev.items():
            s += f"Iev_{pad.replace('.', '_')} {cu.node(pad)} {gnd_for.get(pad, '0')} {pulse_pwl(evs, t_end)}\n"
        vec = " ".join(f"v({cu.node(p)},{gnd_for.get(p, '0')})" if gnd_for.get(p, "0") != "0" else f"v({cu.node(p)})"
                       for p in pads)
        s += (".options method=gear reltol=1e-4\n.control\nset wr_singlescale\nset wr_vecnames\n"
              f"tran 0.05n {t_end:g} 0 0.1n\nwrdata w.dat {vec}\n.endc\n.end\n")
        r = S.run(s)
        d = S.read_dat(r["_files"]["w.dat"])
        t = d["time"]
        cols = list(d)[1:]
        res = {}
        for p, col in zip(pads, cols):
            v = d[col]
            k0 = max(i for i in range(len(t)) if t[i] <= 15e-9)
            v0 = v[k0]
            res[p] = dict(v0=v0, dip=v0 - min(v[k0:]), over=max(v[k0:]) - v0, pp=max(v[k0:]) - min(v[k0:]))
        out[case] = res
        out["charges"] = info
    return out


def tran_3v3h(bname, planes):
    b = S.board(bname, planes)
    out = {}
    t_end = 2.0e-6
    for case in ("ideal", "routed"):
        cu = S.CuNet(b, "+3V3_H", case)
        drv, gnd_for = rs422_drivers(case, cu)
        loads = dict(S.RAILS["+3V3_H"]["loads"])
        s = f"* +3V3_H, four SP3485 drivers switching together, {case}\n" + drv
        # the drivers' DC current is in the driver model: drop their DC loads from the rail's load list
        saved = {p: S.RAILS["+3V3_H"]["loads"].pop(p) for p in ("U33.8", "U34.8", "U35.8", "U36.8")}
        s += S.rail_text("+3V3_H", case, cu, gnd_for=gnd_for)
        S.RAILS["+3V3_H"]["loads"].update(saved)
        pads = ic_supply_pads("+3V3_H", cu)
        vec = " ".join(f"v({cu.node(p)},{gnd_for[p]})" if gnd_for.get(p, "0") != "0" else f"v({cu.node(p)})" for p in pads)
        vec += f" i(Vsrc_{S.tag_of('+3V3_H')})"
        s += (".options method=gear reltol=1e-4\n.control\nset wr_singlescale\nset wr_vecnames\n"
              f"tran 0.05n {t_end:g} 0 0.1n\nwrdata w.dat {vec} v(a_U33,b_U33) v(a_U33,b_U33)\n.endc\n.end\n")
        r = S.run(s)
        d = S.read_dat(r["_files"]["w.dat"])
        t = d["time"]
        cols = list(d)[1:]
        k1 = min(i for i in range(len(t)) if t[i] >= 1.0e-6)
        res = {}
        for p, col in zip(pads, cols):
            v = d[col][k1:]
            vm = sum(v) / len(v)
            res[p] = dict(v_avg=vm, dip=vm - min(v), over=max(v) - vm, pp=max(v) - min(v))
        isrc = d[cols[len(pads)]][k1:]
        vod = d[cols[len(pads) + 2]][k1:]
        res["_i_src_avg_mA"] = -1e3 * sum(isrc) / len(isrc)
        res["_vod_U33"] = max(vod)
        out[case] = res
    del loads
    return out


def main():
    S.init()
    which = sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith("-") else "all"
    planes = S.PLANES_ALL if "--planes-all" in sys.argv else S.PLANES
    boards = ["round2", "revA"] if which == "all" else [which]
    for bname in boards:
        res = dict(board=bname, planes=list(planes), rails={})
        for rname in S.RAILS:
            cu = S.CuNet(S.board(bname, planes), rname, "routed")
            print(f"[{bname}] {rname}: {len(cu.pads)} pads, {cu.len_total:.0f} mm of track, R {cu.r_total * 1e3:.0f} mohm, "
                  f"L {cu.l_total * 1e9:.0f} nH, C {cu.c_total * 1e12:.1f} pF", flush=True)
            rr = dict(copper=dict(pads=len(cu.pads), len_mm=cu.len_total, r_total_mohm=cu.r_total * 1e3,
                                  l_total_nH=cu.l_total * 1e9, c_total_pF=cu.c_total * 1e12))
            rr["dc"] = dc(bname, rname, planes)
            worst = max((v, p) for p, v in rr["dc"]["routed"].items() if not p.startswith("_"))
            print(f"    DC: worst drop {worst[0] * 1e3:.2f} mV at {worst[1]}", flush=True)
            rr["ac"] = ac(bname, rname, planes)
            top = sorted(rr["ac"]["routed"].items(), key=lambda kv: -kv[1]["z_peak"])[:3]
            for p, row in top:
                ide = rr["ac"]["ideal"][p]
                print(f"    Z at {p}: routed peak {row['z_peak'] * 1e3:.0f} mohm at {row['f_peak'] / 1e6:.0f} MHz, "
                      f"10 MHz {row['z_10MHz'] * 1e3:.0f} (ideal {ide['z_10MHz'] * 1e3:.0f}), "
                      f"100 MHz {row['z_100MHz'] * 1e3:.0f} (ideal {ide['z_100MHz'] * 1e3:.0f}) mohm", flush=True)
            res["rails"][rname] = rr
        res["rails"]["+3V3_H"]["tran_b"] = tran_3v3h(bname, planes)
        for case in ("ideal", "routed"):
            t = res["rails"]["+3V3_H"]["tran_b"][case]
            w = max(((v["pp"], p) for p, v in t.items() if not p.startswith("_")))
            print(f"    (b) RS-422 {case}: worst p-p {w[0] * 1e3:.0f} mV at {w[1]}; source {t['_i_src_avg_mA']:.0f} mA; "
                  f"VOD {t['_vod_U33']:.2f} V", flush=True)
        res["rails"]["+3V3"]["tran_c"] = {}
        for ev in ("c1", "c2", "c3"):
            r = tran_3v3(bname, ev, planes)
            res["rails"]["+3V3"]["tran_c"][ev] = r
            for case in ("ideal", "routed"):
                w = max(((v["dip"], p) for p, v in r[case].items()))
                print(f"    ({ev}) {case}: worst dip {w[0] * 1e3:.1f} mV at {w[1]}", flush=True)
        tag = bname + ("_planes_all" if planes == S.PLANES_ALL else "")
        print("wrote", S.save(f"rails_{tag}.json", res))


if __name__ == "__main__":
    main()
