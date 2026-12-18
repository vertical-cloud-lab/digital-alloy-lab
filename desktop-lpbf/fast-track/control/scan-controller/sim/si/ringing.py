"""Reflections on the long single-ended lines of the routed scan controller board (issue 551): the XY2-100 lines from
the Pico 2 to the head's isolator (about 140 mm each, measured), and the other clock, gate and watchdog lines.

Each net is a chain of lossless lines, one per layer it uses (lengths measured on the routed board, rs422_routed.py's
Z0 and delay per layer, simulated), driven by an RP2350 pad and loaded by CMOS inputs. Two pad settings bracket it
(estimates from the RP2350's pad classes): the SDK default (4 mA, slow slew: ~50 ohm, ~4 ns) and the strongest
(12 mA, fast slew: ~25 ohm, ~1.5 ns). A clock edge that rings back through the receiver's threshold band
(0.8-2.0 V, LVCMOS at 3.3 V, data sheet) could clock the isolator twice.

    /tmp/venv312/bin/python ringing.py      # out/ringing.json
"""
from __future__ import annotations

import json
import pathlib
import subprocess
import tempfile

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE / "out"
V = 3.3
VIL, VIH = 0.8, 2.0
C_IN = 4e-12
PADS = {"default: 4 mA, slow slew (est. 50 ohm, 4 ns)": (50.0, 4e-9),
        "strongest: 12 mA, fast slew (est. 25 ohm, 1.5 ns)": (25.0, 1.5e-9)}
# net: (number of CMOS loads at the far end, what drives it)
NETS = {"XY_CLK": (1, "RP2350 GP2 -> U31"), "XY_SYNC": (2, "RP2350 GP3 -> U31 and U10"),
        "XY_X": (1, "RP2350 GP4 -> U31"), "XY_Y": (1, "RP2350 GP5 -> U31"), "XY_Z": (1, "RP2350 GP6 -> U32"),
        "DAC_SCLK": (1, "RP2350 GP10 -> U23"), "GATE_REQ": (1, "RP2350 GP8 -> U13"),
        "WD_HB": (1, "RP2350 GP9 -> U12")}


def run(segs, rs, tr, nload):
    lines = ["* line", f"V1 src 0 PULSE(0 {V} 1n {tr / 0.8:.4g} {tr / 0.8:.4g} 60n 120n)", f"R1 src n0 {rs}"]
    for i, (z0, td) in enumerate(segs):
        lines.append(f"T{i} n{i} 0 n{i + 1} 0 Z0={z0:.2f} TD={td:.4g}")
    k = len(segs)
    lines += [f"CL n{k} 0 {nload * C_IN}", f".tran {tr / 50:.4g} 50n 0 {tr / 50:.4g}", ".control", "run",
              f"wrdata {{OUT}} v(n{k})", "quit", ".endc", ".end"]
    with tempfile.TemporaryDirectory() as td:
        cir, dat = pathlib.Path(td) / "l.cir", pathlib.Path(td) / "l.dat"
        cir.write_text("\n".join(lines).replace("{OUT}", str(dat)))
        subprocess.run(["ngspice", "-b", str(cir)], capture_output=True, timeout=120)
        d = np.loadtxt(dat)
    t, v = d[:, 0], d[:, 1]
    hi = t < 55e-9                                       # the high half-period, before the falling edge
    i_pk = int(np.argmax(np.where(hi, v, -1.0)))         # the first overshoot's peak
    after = v[i_pk:][t[i_pk:] < 55e-9]
    ringback = float(after.min()) if len(after) else V   # the lowest the line rings back to after it
    return dict(overshoot_V=float(v.max() - V), undershoot_after_rise_V=float(V - ringback),
                ringback_min_V=ringback, recrosses_VIH=bool(ringback < VIH), t_ns=(t[::20] * 1e9).round(3).tolist(),
                v=v[::20].round(4).tolist())


def main():
    geo = json.load(open(OUT / "routed_geometry.json"))
    rs = json.load(open(OUT / "rs422_routed.json"))["single_ended"]
    res = {}
    for net, (nload, what) in NETS.items():
        layers = geo["reference"][net]["layers"]
        # escape on the outer layer first, then the inner run (order matters little: every piece is short)
        order = sorted(layers, key=lambda l: (l == "In2.Cu", l))
        segs = []
        for lay in order:
            z = rs.get(lay, rs["In2.Cu"])
            segs.append((z["Z0"], layers[lay] * z["tpd_ps_per_mm"] * 1e-12))
        # pieces shorter than 0.1 ns join their neighbor (delay-weighted Z0): ngspice's lossless line stalls on a
        # 20 ps section next to a 1 ns one
        merged = []
        for z0, tdl in segs:
            if merged and (tdl < 0.1e-9 or merged[-1][1] < 0.1e-9):
                z1, t1 = merged[-1]
                merged[-1] = ((z1 * t1 + z0 * tdl) / (t1 + tdl), t1 + tdl)
            else:
                merged.append((z0, tdl))
        segs = merged
        td = sum(s[1] for s in segs)
        res[net] = dict(what=what, length_mm=round(sum(layers.values()), 1), layers_mm=layers,
                        one_way_delay_ns=round(td * 1e9, 3), loads=nload, pads={})
        for pad, (r, tr) in PADS.items():
            o = run(segs, r, tr, nload)
            res[net]["pads"][pad] = o
            print(f"{net:9s} {res[net]['length_mm']:6.1f} mm, Td {td * 1e9:4.2f} ns, {pad[:9]}: overshoot "
                  f"{o['overshoot_V']:5.2f} V, ring-back to {o['ringback_min_V']:4.2f} V, re-crosses V_IH: "
                  f"{o['recrosses_VIH']}")
    out = dict(label="simulated (ngspice lossless lines; lengths measured on the routed board, Z0 and delay from "
                     "fieldsolve2d); pad resistance and edges are estimates", thresholds_V=dict(VIL=VIL, VIH=VIH),
               pads={k: dict(R_ohm=v[0], tr_s=v[1]) for k, v in PADS.items()}, nets=res)
    (OUT / "ringing.json").write_text(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
