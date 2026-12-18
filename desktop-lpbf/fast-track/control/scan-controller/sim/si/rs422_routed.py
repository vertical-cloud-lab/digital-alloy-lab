"""(a) on the routed board: the six RS-422 pairs (CLK, SYNC, X, Y, Z, ST) between the SP3485s and the DB-25, as routed.

Freerouting routed each leg on its own, so the legs change layers and run side by side only for a few mm. This takes
each leg's length per layer and the P-N spacing where they do run together (routed_geometry.py, from the pcbnew
dump), solves the cross-sections those legs really have (fieldsolve2d, the JLC04161H-7628 stack, solder mask) and
reports Z0, the differential impedance, the delay, the P-N skew and how each pair compares with its critical length.

    /tmp/venv312/bin/python rs422_routed.py    # out/rs422_routed.json
"""
from __future__ import annotations

import json
import math
import pathlib

import fieldsolve2d as fs

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE / "out"
W = 0.25                                   # the RS422 net class's width (every RS-422 segment on the board is 0.25 mm)
FINE = 0.005
FULL = [(-1e9, 1e9)]
# the planes a trace on each layer sees (In1 carries each domain's ground plane; F, In2 and B carry ground pours)
REFS = {"F.Cu": {"In1.Cu": FULL},
        "In2.Cu": {"In1.Cu": FULL, "B.Cu": FULL},
        "B.Cu": {"In2.Cu": FULL, "In1.Cu": FULL}}
REFS_NO_POUR = {"In2.Cu": {"In1.Cu": FULL}, "B.Cu": {"In1.Cu": FULL}}   # if the adjacent pour is cut away there
EDGES_NS = {"SP3485 driver, fastest (data sheet, 10-90 %)": 5.0, "SP3485 driver, slowest (data sheet)": 20.0}
POUR_CLEAR = 0.3                           # mm, the ground pours' clearance (every pour zone on the board: 0.3 mm)


def with_coplanar(layer, planes):
    """The same reference planes plus the trace's own layer's ground pour, 0.3 mm from each edge of a lone trace."""
    q = dict(planes)
    q[layer] = [(-1e9, -W / 2 - POUR_CLEAR), (W / 2 + POUR_CLEAR, 1e9)]
    return q


def single(layer, planes):
    S = fs.stack_section([("t", layer, 0.0, W)], planes, air=4.0)
    S.grid(fine=FINE)
    return fs.line_params(S.capacitance(), S.capacitance(air=True))


def pair(layer, gap, planes):
    c = W + gap
    S = fs.stack_section([("p", layer, -c / 2, W), ("n", layer, c / 2, W)], planes, air=4.0)
    S.grid(fine=FINE)
    return fs.line_params(S.capacitance(), S.capacitance(air=True))


def main():
    geo = json.load(open(OUT / "routed_geometry.json"))
    pairs = geo["rs422_pairs"]
    layers = sorted({lay for p in pairs.values() for leg in p["legs"].values() for lay in leg if lay != "total"})
    z = {lay: single(lay, REFS[lay]) for lay in layers}
    z_np = {lay: single(lay, REFS_NO_POUR[lay]) for lay in layers if lay in REFS_NO_POUR}
    z_cp = {lay: single(lay, with_coplanar(lay, REFS[lay])) for lay in layers}
    for lay in layers:
        print(f"{lay:7s} w {W}: Z0 {z[lay]['Z0']:5.1f} ohm, eps_eff {z[lay]['eps_eff']:.2f}, "
              f"{z[lay]['tpd_ps_per_mm']:.2f} ps/mm; with the same layer's pour 0.3 mm away {z_cp[lay]['Z0']:5.1f} ohm"
              + (f"; without the adjacent pour {z_np[lay]['Z0']:5.1f} ohm" if lay in z_np else ""))
    res = {}
    for name, p in pairs.items():
        a, b = name.split("/")
        delay = {leg: sum(L * z[lay]["tpd_ps_per_mm"] for lay, L in p["legs"][leg].items() if lay != "total")
                 for leg in (a, b)}
        coupled = {}
        for lay, c in p["P_to_N_on_same_layer"].items():
            q = pair(lay, c["median_gap_mm"], REFS[lay])
            coupled[lay] = dict(coupled_mm=c["coupled_mm"], median_gap_mm=c["median_gap_mm"], Zdiff=q["Zdiff"],
                                Zodd=q["Zodd"], kC=q["kC"], kL=q["kL"])
        tot = {leg: p["legs"][leg]["total"] for leg in (a, b)}
        zs = [z[lay]["Z0"] for leg in (a, b) for lay in p["legs"][leg] if lay != "total"]
        zs_cp = [z_cp[lay]["Z0"] for leg in (a, b) for lay in p["legs"][leg] if lay != "total"]
        td = max(delay.values())
        res[name] = dict(
            legs_mm={leg: {k: v for k, v in p["legs"][leg].items()} for leg in (a, b)},
            Z0_range_ohm=[min(zs), max(zs)], Zdiff_uncoupled_ohm=[2 * min(zs), 2 * max(zs)],
            Z0_range_with_coplanar_pour_ohm=[min(zs_cp), max(zs_cp)],
            Zdiff_uncoupled_with_coplanar_pour_ohm=[2 * min(zs_cp), 2 * max(zs_cp)],
            coupled_sections=coupled,
            coupled_share=sum(c["coupled_mm"] for c in p["P_to_N_on_same_layer"].values()) / max(tot.values()),
            delay_ps=delay, skew_ps=abs(delay[a] - delay[b]), one_way_delay_ps=td,
            edge_over_delay={k: t * 1e3 / td for k, t in EDGES_NS.items()},
            layer_changes=p["layer_changes"])
        print(f"{name:13s} {tot[a]:5.1f}/{tot[b]:5.1f} mm, Z0 {min(zs):4.1f}-{max(zs):4.1f}, Zdiff ~"
              f"{2 * min(zs):5.1f}-{2 * max(zs):5.1f} uncoupled; coupled {res[name]['coupled_share'] * 100:3.0f} % "
              + ", ".join(f"{k} {v['Zdiff']:.0f} ohm at {v['median_gap_mm']:.2f}" for k, v in coupled.items())
              + f"; delay {td:5.0f} ps, skew {res[name]['skew_ps']:4.0f} ps, edge/delay "
              f"{EDGES_NS['SP3485 driver, fastest (data sheet, 10-90 %)'] * 1e3 / td:4.0f}x")
    lcrit = {k: t * 1e-9 * fs.C_LIGHT / math.sqrt(z["In2.Cu"]["eps_eff"]) / 6 * 1e3 for k, t in EDGES_NS.items()}
    out = dict(label="simulated cross-sections (fieldsolve2d) on lengths measured on the routed board",
               width_mm=W, single_ended={k: dict(Z0=v["Z0"], eps_eff=v["eps_eff"], tpd_ps_per_mm=v["tpd_ps_per_mm"])
                                         for k, v in z.items()},
               single_ended_without_adjacent_pour={k: dict(Z0=v["Z0"], eps_eff=v["eps_eff"]) for k, v in z_np.items()},
               single_ended_with_coplanar_pour_0p3mm={k: dict(Z0=v["Z0"], eps_eff=v["eps_eff"]) for k, v in z_cp.items()},
               critical_length_mm_on_In2=lcrit, pairs=res,
               xy2_100=dict(clock_MHz=2.0, note="one-way delays of 130-300 ps against 5-20 ns edges and a 250 ns "
                                                 "half-period: the board legs are lumped wires"))
    (OUT / "rs422_routed.json").write_text(json.dumps(out, indent=1))
    print("critical length on In2 (one-way delay = edge / 6):", {k: round(v) for k, v in lcrit.items()})


if __name__ == "__main__":
    main()
