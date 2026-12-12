#!/usr/bin/env python
"""How much laser heat each plate can take before it runs 10 K hot, the dwell that forces at 300 W, and the build time
of the first coupons (issue 388). Scaled from the repo's finite-element thermal runs on its two beds.

Calibration (fast-track/analysis/out/configurations/thermal/README.md, mesh-checked; ft_thermal.py on the CAD):
  laser heat absorbed for +10 K (P10):  Ø40 14.5 W, three-bar 45.5 W with the well block at the plate's set point;
                                       26.6 W and 81.7 W with the block held 20 K below the plate.
  energy a layer at 300 W: Ø40 746 J (3.01 s on in a 6.46 s layer), three-bar 8,321 J (33 s on in a 39.9 s layer).
Plate-to-block gap conductance (thermal.json derived.pz0 G_gap 0.83 W/K for the Ø40; thermal_t3.json sens, block 20 K
low, plate_stack_to_block over plate-minus-block: 2.07-2.11 W/K for the three-bar bed) is 0.0066 and 0.0064 W/K per mm
of plate perimeter, so the gap scales with the perimeter. Block heater power at set point with no laser (Ø40 45.8 W,
thermal.json derived; three-bar 132.5 W, configurations README) gives the block's own loss to the box.

The scaling (an estimate for the plates the FE has not run):
  P10(setpoint) and P10(block 20 K low) = a x plate area + b x plate perimeter, a and b fitted to the two FE beds;
  cold well (block not heated, the plate heated by bought cartridges in a stock plate): the block settles where its gap
  gain equals its loss to the box, and P10 rises by k x G_gap x (set point - block), with k fitted to the -20 K runs.
Layer time = max(no-dwell layer, A x E_layer / P10); build = layers x layer time, for A = 0.30 / 0.45 / 0.60.
"""
import json
import math
import pathlib

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE / "out"
SRC = "desktop-lpbf/fast-track/analysis/out/configurations/thermal/README.md"
ALPHA_AL = 23.6e-6          # 1/K, 6061
T_SET, T_BOX = 200.0, 40.0  # plate set point; air near the box floor (estimate; the gas model has the bed at 56-63 °C)

FE = {  # the two calibrated beds
    "D40": dict(area=math.pi / 4 * 39.8 ** 2, perim=math.pi * 39.8, P10={"setpoint": 14.5, "minus20K": 26.6},
                E_layer=746.0, t_on=3.01, t_layer=6.46, G_gap=0.83, Q_block_base=45.83, Q_plate_base=11.03),
    "T3": dict(area=112 * 51, perim=2 * (112 + 51), P10={"setpoint": 45.5, "minus20K": 81.7},
               E_layer=8321.0, t_on=33.0, t_layer=39.9, G_gap=2.09, Q_block_base=132.5, Q_plate_base=31.8),
}
PLATES = {  # id: area mm2, perimeter mm, long side mm, scan mm2 a layer, stroke mm, height mm, block like
    "D25": dict(area=math.pi / 4 * 24.8 ** 2, perim=math.pi * 24.8, L=24.8, scan=100.0, stroke=66.6, h=10.0, block="D40"),
    "D40": dict(area=math.pi / 4 * 39.8 ** 2, perim=math.pi * 39.8, L=39.8, scan=367.0, stroke=66.6, h=10.0, block="D40"),
    "B1": dict(area=112 * 22, perim=2 * (112 + 22), L=112.0, scan=1352.0, stroke=140.5, h=11.0, block=0.55),
    "B2": dict(area=112 * 36, perim=2 * (112 + 36), L=112.0, scan=2704.0, stroke=140.5, h=11.0, block=0.80),
    "T3": dict(area=112 * 51, perim=2 * (112 + 51), L=112.0, scan=4056.0, stroke=140.5, h=11.0, block="T3"),
}


def fit(heat):
    (a1, p1, y1), (a2, p2, y2) = [(FE[k]["area"], FE[k]["perim"], FE[k]["P10"][heat]) for k in ("D40", "T3")]
    det = a1 * p2 - a2 * p1
    return (y1 * p2 - y2 * p1) / det, (a1 * y2 - a2 * y1) / det


def main():
    OUT.mkdir(exist_ok=True)
    coef = {h: fit(h) for h in ("setpoint", "minus20K")}
    g_per_mm = sum(FE[k]["G_gap"] / FE[k]["perim"] for k in FE) / 2
    ks = [(FE[k]["P10"]["minus20K"] - FE[k]["P10"]["setpoint"]) / (FE[k]["G_gap"] * 20.0) for k in FE]
    k_cold = sum(ks) / 2
    J_per_mm2 = sum(FE[k]["E_layer"] for k in FE) / (367.0 + 4056.0)
    rate = (367.0 + 4056.0) / (FE["D40"]["t_on"] + FE["T3"]["t_on"])          # mm2/s at 300 W
    # recoat time: a + b x stroke through the two FE beds' no-dwell layers
    r40, rt3 = FE["D40"]["t_layer"] - FE["D40"]["t_on"], FE["T3"]["t_layer"] - FE["T3"]["t_on"]
    rb = (rt3 - r40) / (140.5 - 66.6)
    ra = r40 - rb * 66.6
    res = dict(source=SRC, method=__doc__.split("The scaling")[1].strip(), status="estimate (scaled from FE)",
               fit=dict(setpoint=dict(a_W_per_mm2=coef["setpoint"][0], b_W_per_mm=coef["setpoint"][1]),
                        minus20K=dict(a_W_per_mm2=coef["minus20K"][0], b_W_per_mm=coef["minus20K"][1]),
                        G_gap_W_per_K_per_mm=g_per_mm, k_cold=k_cold, J_per_mm2=J_per_mm2, scan_mm2_per_s=rate,
                        recoat_s=dict(a=ra, b_per_mm=rb)),
               P10_W={}, plates={})
    for pid, p in PLATES.items():
        blk = p["block"]
        if isinstance(blk, str):
            Qb = FE[blk]["Q_block_base"]
        else:   # a narrowed T3 block: its loss scales between the Ø40 and T3 blocks (estimate)
            Qb = FE["D40"]["Q_block_base"] + blk * (FE["T3"]["Q_block_base"] - FE["D40"]["Q_block_base"])
        G_out = Qb / (T_SET - T_BOX)
        G_gap = g_per_mm * p["perim"]
        T_w = (G_gap * T_SET + G_out * T_BOX) / (G_gap + G_out)
        P = {h: coef[h][0] * p["area"] + coef[h][1] * p["perim"] for h in coef}
        P["cold"] = P["setpoint"] + k_cold * G_gap * (T_SET - T_w)
        if pid in FE:
            P["setpoint"], P["minus20K"] = FE[pid]["P10"]["setpoint"], FE[pid]["P10"]["minus20K"]
        E = FE[pid]["E_layer"] if pid in FE else J_per_mm2 * p["scan"]
        t_on = FE[pid]["t_on"] if pid in FE else p["scan"] / rate
        t0 = FE[pid]["t_layer"] if pid in FE else t_on + ra + rb * p["stroke"]
        n = p["h"] / 0.030
        rows = {}
        for h, P10 in P.items():
            rows[h] = {}
            for A in (0.30, 0.45, 0.60):
                tl = max(t0, A * E / P10)
                rows[h][f"A{A:.2f}"] = dict(layer_s=round(tl, 2), dwell_s=round(tl - t0, 2),
                                            build_h=round(n * tl / 3600, 2))
        Qp_idle = (FE[pid]["Q_plate_base"] if pid in FE else 0) + G_gap * (T_SET - T_w)
        res["P10_W"][pid] = {h: round(v, 2) for h, v in P.items()}
        res["plates"][pid] = dict(area_mm2=round(p["area"], 1), perimeter_mm=round(p["perim"], 1), E_layer_J=round(E, 1),
                                  t_on_s=round(t_on, 2), nodwell_layer_s=round(t0, 2), layers=round(n),
                                  nodwell_build_h=round(n * t0 / 3600, 2), G_gap_W_K=round(G_gap, 3),
                                  block_loss_W_K=round(G_out, 3), cold_block_C=round(T_w, 1),
                                  cold_gap_close_um=round(ALPHA_AL * (T_SET - T_w) * p["L"] * 1000, 1),
                                  cold_plate_heater_idle_W=round(Qp_idle, 1), by_heat=rows,
                                  calibrated=pid in FE)
    (OUT / "thermal_scaling.json").write_text(json.dumps(res, indent=1))
    L = ["| plate | P10 set point (W) | P10 block -20 K (W) | P10 cold block (W) | cold block (°C) | gap closes (µm) | "
         "no-dwell build (h) | build at A 0.45: set point / -20 K / cold (h) |", "|---|---|---|---|---|---|---|---|"]
    for pid, r in res["plates"].items():
        P = res["P10_W"][pid]
        b = [r["by_heat"][h]["A0.45"]["build_h"] for h in ("setpoint", "minus20K", "cold")]
        L.append(f"| {pid}{' (FE)' if r['calibrated'] else ''} | {P['setpoint']:.1f} | {P['minus20K']:.1f} | "
                 f"{P['cold']:.1f} | {r['cold_block_C']} | {r['cold_gap_close_um']} | {r['nodwell_build_h']} | "
                 f"{b[0]} / {b[1]} / {b[2]} |")
    (OUT / "thermal_scaling.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
