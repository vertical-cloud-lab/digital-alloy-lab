#!/usr/bin/env python3
"""The long logic lines from the Pico 2 as routed: XY_CLK, XY_SYNC, XY_X, XY_Y (A1 pins 4-7 -> U31 pins 3-6, about
145 mm, no series resistor), XY_Z, and GATE_REQ, WD_HB and DAC_SCLK.

    python3 xy_lines.py [round2|revA|all]        # writes ../out/xy_lines_<board>.json

Line: the net's copper from extract.py with every layer's nearest plane as its return (PLANES_ALL: In2.Cu runs
between In1.Cu and the B.Cu pour, 0.21 mm from the pour), so each piece of track is R-L-C in pieces of 10 mm or less
(70 ps each, against edges of 1 ns and more), with the vias, the test-point stubs and the branches as routed. The
strip formula puts Z0 at about 64 ohm on In2.Cu; sim/si's 2-D field solve gives 51 ohm there (stripline between two
planes), so each case also runs with L x 0.8 and C x 1.25 (Z0 51 ohm, the same delay): "zfs"; and "zin1", the
In2.Cu run with In1.Cu (1.07 mm away) as its only return, as if the B.Cu pour were missing under all of it (85-120
ohm). reference_cover() measures on the filled zones how much of each run really has a pour or plane beside it.
Driver (RP2350 pad, estimates: its data sheet gives only IOH/IOL at VOH = IOVDD - 0.4 V, so the drive setting's
current at 0.4 V sets the weakest pad): 4 mA setting 50 ohm typ, 100 ohm weak; 12 mA setting 20 ohm typ, 33 ohm weak;
slew: slow 4 ns, fast 1.5 ns (10-90 %), as sim/si/ringing.py; 3.3 V. A linear ramp behind a resistor.
Receivers: CA-IS3740 input 2 pF, VIT+ 2.0 V, VIT- 0.8 V, no hysteresis (its data sheet, rev 1.05: the hysteresis
line was deleted in rev 1.02), absolute maximum VDD + 0.5 V; 74LVC inputs 4 pF (U10, U12 B inputs have Schmitt
action, U13 does not; same 0.8-2.0 V band used for all); CA-IS3741 (U23) as CA-IS3740; test-point pads 0.3 pF;
R8 and R9 (100 k pull-downs) as drawn.
Reported per receiver and edge: overshoot past the rail (and past VDD + 0.5 V), whether the edge is monotonic while
inside 0.8-2.0 V (the largest step back, mV), and the ring-back after the edge has crossed the band (how close it
comes back to the band), for no series resistor and for 22 / 33 / 47 ohm at the Pico's pin.
"""
from __future__ import annotations

import copy
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import simlib as S  # noqa: E402

V = 3.3
VIL, VIH, VABS = 0.8, 2.0, 3.3 + 0.5
NETS = {  # net: (driver pad, {receiver pad: C}, extra lines (pad -> element))
    "XY_CLK": ("A1.4", {"U31.3": 2e-12, "TP10.1": 0.3e-12}),
    "XY_SYNC": ("A1.5", {"U31.4": 2e-12, "U10.2": 4e-12, "TP11.1": 0.3e-12}),
    "XY_X": ("A1.6", {"U31.5": 2e-12, "TP12.1": 0.3e-12}),
    "XY_Y": ("A1.7", {"U31.6": 2e-12, "TP13.1": 0.3e-12}),
    "XY_Z": ("A1.9", {"U32.3": 2e-12}),
    "GATE_REQ": ("A1.11", {"U13.1": 4e-12, "TP16.1": 0.3e-12, "R8.1": 0.2e-12}),
    "WD_HB": ("A1.12", {"U12.2": 4e-12, "TP14.1": 0.3e-12, "R9.1": 0.2e-12}),
    "DAC_SCLK": ("A1.14", {"U23.3": 2e-12}),
}
PULLDOWN = {"R8.1": 100e3, "R9.1": 100e3}
DRIVES = {"4mA_slow": (50.0, 4e-9), "4mA_fast": (50.0, 1.5e-9), "12mA_slow": (20.0, 4e-9), "12mA_fast": (20.0, 1.5e-9),
          "4mA_fast_weak": (100.0, 1.5e-9), "12mA_fast_weak": (33.0, 1.5e-9)}
T_RISE, T_FALL, T_END = 2e-9, 62e-9, 120e-9


def reference_cover(b, net, step=0.5):
    """Measured on the filled zones: how much of the net's track on each layer has its own ground's pour or plane on
    the adjacent layers (In2.Cu: B.Cu at 0.21 mm and In1.Cu at 1.07 mm; F.Cu: In1.Cu; B.Cu: In2.Cu)."""
    from kicad_board import pt_in_poly
    gnd = "GND"
    adj = {"F.Cu": ["In1.Cu"], "In2.Cu": ["B.Cu", "In1.Cu"], "B.Cu": ["In2.Cu", "In1.Cu"]}
    zones = {}
    for z in b.zones:
        if z["net"] == gnd:
            zones.setdefault(z["layer"], []).append(z)

    def covered(p, layer):
        for z in zones.get(layer, ()):
            x0, y0, x1, y1 = z["bbox"]
            if x0 <= p[0] <= x1 and y0 <= p[1] <= y1 and pt_in_poly(p, z["outer"]) and \
                    not any(pt_in_poly(p, h) for h in z["holes"]):
                return True
        return False
    out = {}
    for t in b.tracks:
        if t["net"] != net or t["layer"] not in adj:
            continue
        n = max(1, int(t["len"] / step))
        for k in range(n):
            u = (k + 0.5) / n
            p = (t["a"][0] + (t["b"][0] - t["a"][0]) * u, t["a"][1] + (t["b"][1] - t["a"][1]) * u)
            row = out.setdefault(t["layer"], {"mm": 0.0, **{f"over_{l}": 0.0 for l in adj[t["layer"]]}})
            row["mm"] += t["len"] / n
            for l in adj[t["layer"]]:
                if covered(p, l):
                    row[f"over_{l}"] += t["len"] / n
    return out


def deck(b, net, drive, rser, zmode="zex"):
    drv, rx = NETS[net]
    if zmode == "zin1":           # the B.Cu pour missing under the whole In2.Cu run: In1.Cu (1.07 mm away) is the return
        b = S.board(b._name, S.PLANES)
    ex = copy.deepcopy(S.extract(b, net))
    if zmode == "zfs":
        for br in ex["branches"]:
            if "In2.Cu" in br["kind"]:
                br["l_h"] *= 0.8
                br["c_f"] *= 1.25
    txt, ports = S.to_spice(ex, "line")
    node = {p: "n_" + ex["pads"][p] for p in ex["pads"]}
    rs, tr = DRIVES[drive]
    ramp = tr / 0.8
    s = f"* {net} as routed, drive {drive}, series {rser} ohm, line {zmode}\n" + txt
    s += "Xl " + " ".join("n_" + p for p in ports) + " 0 line\n"
    s += (f"Vd src 0 PULSE(0 {V} {T_RISE:g} {ramp:g} {ramp:g} {T_FALL - T_RISE - ramp:g} 200n)\n"
          f"Rd src pin {rs + rser:g}\nRpin pin {node[drv]} 1e-3\n")
    for p, c in rx.items():
        s += f"C_{p.replace('.', '_')} {node[p]} 0 {c:g}\n"
        if p in PULLDOWN:
            s += f"R_{p.replace('.', '_')} {node[p]} 0 {PULLDOWN[p]:g}\n"
    watch = [p for p in rx if not p.startswith(("TP", "R"))]
    s += (".options method=gear reltol=1e-4\n.control\nset wr_singlescale\nset wr_vecnames\n"
          f"tran 5p {T_END:g} 0 10p\nwrdata w.dat " + " ".join(f"v({node[p]})" for p in watch) + "\n.endc\n.end\n")
    return s, watch


def edge_metrics(t, v, t0, t1, rising):
    """Monotonic inside the band, overshoot, ring-back after the band, for the edge that starts at t0 (until t1)."""
    idx = [i for i in range(len(t)) if t0 <= t[i] < t1]
    w = [v[i] if rising else V - v[i] for i in idx]          # fold the falling edge onto a rising one
    tt = [t[i] for i in idx]
    lo, hi = (VIL, VIH) if rising else (V - VIH, V - VIL)
    # inside the band: from the first sample above lo to the first sample above hi
    k0 = next((k for k, x in enumerate(w) if x > lo), None)
    k1 = next((k for k, x in enumerate(w) if x >= hi), None)
    back = 0.0
    if k0 is not None and k1 is not None:
        run = w[k0]
        for x in w[k0:k1 + 1]:
            run = max(run, x)
            back = max(back, run - x)
    k_pk = max(range(len(w)), key=lambda k: w[k])
    after = w[k_pk:]
    ringback = min(after) if after else None              # the lowest the line rings back to after its first peak
    t_band = (tt[k1] - tt[k0]) if (k0 is not None and k1 is not None) else None
    settle = None
    for k in range(len(w) - 1, -1, -1):
        if abs(w[k] - V) > 0.05 * V:
            settle = tt[k] - t0 if k < len(w) - 1 else None
            break
    return dict(overshoot_V=max(w) - V, peak_V=(max(w) if rising else V - max(w)),
                past_abs_max=max(w) > VABS, back_in_band_mV=back * 1e3, monotonic_in_band=back < 0.005,
                ringback_V=(ringback if rising else (V - ringback if ringback is not None else None)),
                ringback_margin_to_band_V=(ringback - hi) if ringback is not None else None,
                time_in_band_ns=t_band * 1e9 if t_band else None, settle_5pct_ns=settle * 1e9 if settle else None,
                t_peak_ns=(tt[k_pk] - t0) * 1e9)


def main():
    S.init()
    which = sys.argv[1] if len(sys.argv) > 1 else "round2"
    for bname in (["round2", "revA"] if which == "all" else [which]):
        b = S.board(bname, S.PLANES_ALL)
        b._name = bname
        out = dict(board=bname, thresholds=dict(VIL=VIL, VIH=VIH, abs_max=VABS), drives=DRIVES, nets={})
        for net in NETS:
            ex = S.extract(b, net)
            Lt, Ct = sum(x["l_h"] for x in ex["branches"]), sum(x["c_f"] for x in ex["branches"])
            ex1 = S.extract(S.board(bname, S.PLANES), net)
            L1, C1 = sum(x["l_h"] for x in ex1["branches"]), sum(x["c_f"] for x in ex1["branches"])
            out["nets"][net] = dict(len_mm=ex["total_len_mm"], z0_extract=(Lt / Ct) ** 0.5, td_ns=(Lt * Ct) ** 0.5 * 1e9,
                                    z0_in1_only=(L1 / C1) ** 0.5, reference=reference_cover(b, net), cases={})
            print(f"[{bname}] {net}: {ex['total_len_mm']:.0f} mm, Z0 {(Lt / Ct) ** 0.5:.0f} ohm (extracted), "
                  f"{(L1 / C1) ** 0.5:.0f} ohm with no B.Cu pour; reference {out['nets'][net]['reference']}", flush=True)
            rsers = (0, 22, 33, 47)
            for zmode in ("zex", "zfs", "zin1"):
                for drive in DRIVES:
                    for rser in rsers:
                        if zmode != "zex" and rser not in (0, 33):
                            continue
                        txt, watch = deck(b, net, drive, rser, zmode)
                        r = S.run(txt)
                        d = S.read_dat(r["_files"]["w.dat"])
                        t = d["time"]
                        res = {}
                        for p, col in zip(watch, list(d)[1:]):
                            v = d[col]
                            res[p] = dict(rise=edge_metrics(t, v, T_RISE, T_FALL, True),
                                          fall=edge_metrics(t, v, T_FALL, T_END, False))
                        out["nets"][net]["cases"][f"{drive}|R{rser}|{zmode}"] = res
            # one line per drive: the worst receiver, no series resistor and 33 ohm, extracted Z0 and field-solver Z0
            for drive in DRIVES:
                for rser in (0, 33):
                    row = []
                    for z in ("zex", "zfs", "zin1"):
                        res = out["nets"][net]["cases"][f"{drive}|R{rser}|{z}"]
                        ov = max(max(e["rise"]["overshoot_V"], e["fall"]["overshoot_V"]) for e in res.values())
                        bk = max(max(e["rise"]["back_in_band_mV"], e["fall"]["back_in_band_mV"]) for e in res.values())
                        rb = min(min(e["rise"]["ringback_margin_to_band_V"] or 9, e["fall"]["ringback_margin_to_band_V"] or 9)
                                 for e in res.values())
                        row.append(f"{z}: over {ov * 1e3:4.0f} back {bk:5.1f} rb {rb * 1e3:5.0f}")
                    print(f"[{bname}] {net:8s} {drive:14s} R{rser:<2d} " + " | ".join(row), flush=True)
        print("wrote", S.save(f"xy_lines_{bname}.json", out))


if __name__ == "__main__":
    main()
