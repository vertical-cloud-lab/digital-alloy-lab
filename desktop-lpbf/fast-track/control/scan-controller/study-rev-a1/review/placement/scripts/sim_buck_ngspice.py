#!/usr/bin/env python3
"""A second, independent run of the buck's output ripple: ngspice, open loop, same extracted copper.

    python3 sim_buck_ngspice.py BOARD.kicad_pcb out/buck_ngspice_<name>.json

sim_buck.py uses its own solver and a model of the LM5164's control. This one shares only the copper extraction
(extract.py) and the part values. The switch node is a pulse source at the frequency and on-time the other model
settled at, behind the switch resistance, so the loop is not modeled at all: it answers only "with this inductor
current in this copper, what is the ripple at each point?", and it does that with ngspice's integration instead
of mine. It also solves the small-signal impedance of the rail seen from L1's pad.

Cases: "ideal" (one node), "routed", "fixed" (C4, C5 at L1's pad), "rework" (routed + 22 uF at D3's +5V pad).
"""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from extract import extract, to_spice  # noqa: E402
from kicad_board import Board  # noqa: E402
from sim_buck import P, PORTS  # noqa: E402


def cap(name, node, c, esr, esl):
    return f"L{name} {node} {name}_a {esl:g}\nR{name} {name}_a {name}_b {esr:g}\nC{name} {name}_b 0 {c:g}\n"


def deck(case, ex, f_sw, t_on, mode="tran"):
    p = P
    s = f"* buck output, open loop, case {case}\n"
    if case == "ideal":
        node = {q: "v5" for q in PORTS}
    else:
        txt, ports = to_spice(ex, "rail5")
        s += txt
        s += "X5 " + " ".join(ports) + " 0 rail5\n"
        node = {q: ex["pads"][q] for q in PORTS}
    out = node["L1.2"]
    if mode == "tran":
        s += f"Vsw swi 0 PULSE(0 {p['vin']} 0 5n 5n {t_on - 5e-9:g} {1 / f_sw:g})\n"
        s += f"Rsw swi sw {0.5 * (p['r_hs'] + p['r_ls']):g}\n"
        s += f"Csw sw 0 {p['c_sw']:g}\n"
        s += f"L1 sw l1m {p['l1']:g}\nRdcr l1m {out} {p['dcr']:g}\n"
        s += f"Rcp sw cpm {p['rcp']:g}\nCcp cpm {out} {p['cp']:g}\n"
    else:
        s += f"I1 0 {out} AC 1\nRdc {out} 0 1e6\n"
    c22, c10 = p["c22"], p["c10"]
    if case == "fixed":
        s += f"Llink {out} cout 1n\nRlink cout coutb 0.0015\n" + cap("co", "coutb", 2 * c22[0], c22[1] / 2, c22[2] / 2)
    else:
        s += cap("c4", node["C4.1"], *c22) + cap("c5", node["C5.1"], *c22)
    if case == "rework":
        s += cap("crw", node["D3.2"], c22[0], c22[1], 2.0e-9)
    s += cap("c33", node["C33.1"], *c10) + cap("c18", node["C18.1"], *c10)
    if mode == "tran":
        s += f"Ips2 {node['PS2.2']} 0 {p['i_ps2']:g}\nIps1 {node['PS1.2']} 0 {p['i_ps1']:g}\n"
        s += f".model dsch D(Is=3e-6 N=1.05 Rs={p['d_r']:g} Cjo=110p)\nD3 {node['D3.2']} vsys dsch\n"
        s += cap("c10", "vsys", *c10) + f"Ipico vsys 0 {p['i_pico']:g}\n"
        # what a 20 MHz-limited scope shows at each point
        watch = dict(l1=out, ps2=node["PS2.2"], ps1=node["PS1.2"], c4=node["C4.1"], vsys="vsys")
        for k, n in watch.items():
            s += f"Rf{k} {n} f_{k} 1k\nCf{k} f_{k} 0 7.96p\n"
        t_end, t0 = 3.2e-3, 3.0e-3
        s += ".options reltol=1e-4 abstol=1e-9 vntol=1e-7 method=gear\n.control\n"
        s += f"tran 1n {t_end:g} {t0:g} 1n uic\n"
        for k in watch:
            s += f"meas tran pp_{k} pp v(f_{k}) from={t0:g} to={t_end:g}\nmeas tran av_{k} avg v(f_{k}) from={t0:g} to={t_end:g}\n"
            s += f"meas tran raw_{k} pp v({watch[k]}) from={t0:g} to={t_end:g}\n"
        s += f"meas tran il_pp pp i(L1) from={t0:g} to={t_end:g}\n.endc\n"
    else:
        s += ".control\nac dec 40 1k 100meg\n"
        s += f"meas ac z_fsw find vm({out}) at={f_sw:g}\nmeas ac z_100k find vm({out}) at=100k\n"
        s += f"meas ac z_10meg find vm({out}) at=10meg\nmeas ac ph_fsw find vp({out}) at={f_sw:g}\n.endc\n"
    s += ".end\n"
    return s


def run(text):
    with tempfile.TemporaryDirectory() as d:
        f = os.path.join(d, "deck.cir")
        open(f, "w").write(text)
        r = subprocess.run(["ngspice", "-b", f], capture_output=True, text=True, timeout=3000)
    out = {}
    for m in re.finditer(r"^(\w+)\s*=\s*([-+0-9.eE]+)", r.stdout, re.M):
        out[m.group(1)] = float(m.group(2))
    if not out:
        raise RuntimeError(r.stdout[-2000:] + r.stderr[-2000:])
    return out


def main():
    board_path, out_path = sys.argv[1], sys.argv[2]
    ex = extract(Board.load(board_path, planes=["In1.Cu"]), "+5V")
    f_sw, t_on = 423e3, P["ron_k"] / (2500.0 * P["vin"]) * 1e-3
    res = dict(board=os.path.basename(board_path), f_sw=f_sw, t_on=t_on, cases={})
    for case in ("ideal", "routed", "fixed", "rework"):
        z = run(deck(case, ex, f_sw, t_on, "ac"))
        t = run(deck(case, ex, f_sw, t_on, "tran"))
        res["cases"][case] = dict(ac=z, tran=t)
        print(f"{case:7s} |Z| at L1's pad: {z['z_fsw'] * 1e3:.0f} mohm at {f_sw / 1e3:.0f} kHz ({z['ph_fsw'] * 57.3:.0f} deg), "
              f"{z['z_10meg'] * 1e3:.0f} mohm at 10 MHz; ripple L1 {t['pp_l1'] * 1e3:.1f} mV (raw {t['raw_l1'] * 1e3:.0f}), "
              f"PS2 {t['pp_ps2'] * 1e3:.1f}, PS1 {t['pp_ps1'] * 1e3:.1f}, VSYS {t['pp_vsys'] * 1e3:.1f} mV; "
              f"L1 {t['av_l1']:.3f} V, PS1 {t['av_ps1']:.3f} V; inductor ripple {t['il_pp']:.3f} A", flush=True)
    json.dump(res, open(out_path, "w"), indent=1)


if __name__ == "__main__":
    main()
