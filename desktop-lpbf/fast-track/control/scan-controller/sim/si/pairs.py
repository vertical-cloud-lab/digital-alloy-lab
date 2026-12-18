"""(a) The RS-422 pairs on the board: Z0, Zdiff, Zcm and eps_eff from fieldsolve2d, and whether impedance control
matters at XY2-100's rates (issue 551).

    python3 pairs.py          # out/pairs.json, img/pair_zdiff.png, img/pair_field.png (+ img/video/)
"""
from __future__ import annotations

import json
import math
import pathlib

import numpy as np

import fieldsolve2d as fs
import vizstyle as vz

HERE = pathlib.Path(__file__).resolve().parent
OUT, IMG = HERE / "out", HERE / "img"
OUT.mkdir(exist_ok=True)
FINE = 0.0025


def pair(w, s, mask=True):
    S = fs.microstrip_section([("p", s / 2 + w / 2, w), ("n", -s / 2 - w / 2, w)], soldermask=mask, top_air=4.0)
    S.grid(fine=FINE, coarse=0.1)
    return fs.line_params(S.capacitance(), S.capacitance(air=True)), S


def single(w, mask=True):
    S = fs.microstrip_section([("a", 0.0, w)], soldermask=mask, top_air=4.0)
    S.grid(fine=FINE, coarse=0.1)
    return fs.line_params(S.capacitance(), S.capacitance(air=True))


def main():
    res = {"stack": fs.STACK, "units": "ohm, mm, ps/mm", "label": "simulated (fieldsolve2d, quasi-static, lossless)"}
    planned, S = pair(0.25, 0.20)
    res["planned_pair_L1_over_L2"] = dict(w=0.25, s=0.20, soldermask=True, **{k: v for k, v in planned.items()
                                                                               if not k.endswith("per_m")},
                                          L_nH_per_m=planned["L_nH_per_m"], C_pF_per_m=planned["C_pF_per_m"])
    nomask, _ = pair(0.25, 0.20, mask=False)
    res["planned_pair_no_mask"] = {k: v for k, v in nomask.items() if not k.endswith("per_m")}
    res["single_0.20_L1"] = {k: v for k, v in single(0.20).items() if not k.endswith("per_m")}
    res["single_0.25_L1"] = {k: v for k, v in single(0.25).items() if not k.endswith("per_m")}
    # sweep: Zdiff against the gap for three widths
    sweep = []
    for w in (0.20, 0.25, 0.30):
        for s in (0.15, 0.20, 0.25, 0.30, 0.40, 0.50, 0.65, 0.80, 1.00):
            p, _ = pair(w, s)
            sweep.append(dict(w=w, s=s, Zdiff=p["Zdiff"], Zodd=p["Zodd"], Zeven=p["Zeven"], kC=p["kC"], kL=p["kL"],
                              eps_odd=p["eps_eff_odd"]))
    res["sweep"] = sweep

    def solve_s(w, target):
        xs = [r["s"] for r in sweep if r["w"] == w]
        zs = [r["Zdiff"] for r in sweep if r["w"] == w]
        if not (min(zs) <= target <= max(zs)):
            return None
        return float(np.interp(target, zs, xs))
    res["gap_for_target"] = {f"w{w}": {f"{t}ohm": solve_s(w, t) for t in (100, 120)} for w in (0.20, 0.25, 0.30)}

    # critical length: the line behaves as a lumped wire if its one-way delay is under ~1/6 of the edge
    tpd = planned["tpd_ps_per_mm"] if "tpd_ps_per_mm" in planned else None
    eps = planned["eps_eff_odd"]
    v = fs.C_LIGHT / math.sqrt(eps)                       # m/s, odd mode
    edges = {  # 10-90 % edge times, ns
        "SP3485 driver, fastest (data sheet 5-20 ns, 10-90 %)": 5.0,
        "SP3485 driver, slowest (data sheet)": 20.0,
        "CA-IS3741 isolator output (estimate, ~2.5 ns class)": 2.5,
        "RP2350 GPIO, fast slew, 12 mA (estimate)": 1.5,
        "RP2350 GPIO, slow slew (default), 4 mA (estimate)": 5.0,
    }
    res["critical_length_mm"] = {k: dict(tr_ns=t, l_crit_mm=round(t * 1e-9 * v / 6 * 1e3, 1)) for k, t in edges.items()}
    res["xy2_100"] = dict(clock_MHz=2.0, bit_ns=500, frame_us=10.0,
                          note="data clocked on the clock's edge; setup/hold windows are ~hundreds of ns")
    res["delay_ps_per_mm_odd"] = 1e12 / v / 1e3
    (OUT / "pairs.json").write_text(json.dumps(res, indent=1))

    # -- plots ------------------------------------------------------------------------------------
    for video in (False, True):
        fig = vz.figure(video)
        ax = fig.add_subplot(111)
        for k, w in enumerate((0.20, 0.25, 0.30)):
            xs = [r["s"] for r in sweep if r["w"] == w]
            zs = [r["Zdiff"] for r in sweep if r["w"] == w]
            ax.plot(xs, zs, color=vz.SERIES[k], marker="o")
            ax.annotate(f"{w:.2f} mm traces", (xs[-1], zs[-1]), xytext=(8, 0), textcoords="offset points",
                        va="center", color=vz.INK, fontsize=None)
        for t in (100, 120):
            ax.axhline(t, color=vz.AXIS, lw=1.0)
            ax.annotate(f"{t} Ω", (1.24, t), xytext=(0, 4), textcoords="offset points", color=vz.INK2, ha="right")
        p0 = res["planned_pair_L1_over_L2"]
        ax.plot([0.20], [p0["Zdiff"]], marker="o", ms=(18 if video else 9), mfc="white", mec=vz.SERIES[1], mew=2.5)
        ax.annotate(f"planned: 0.25 / 0.20 mm\n{p0['Zdiff']:.0f} Ω differential", (0.20, p0["Zdiff"]),
                    xytext=(30, -60 if video else -40), textcoords="offset points", color=vz.INK,
                    arrowprops=dict(arrowstyle="-", color=vz.INK2, lw=1))
        ax.set_xlabel("gap between the pair's traces (mm)")
        ax.set_ylabel("differential impedance (Ω)")
        ax.set_title("RS-422 pair impedance vs gap (simulated)" if video else
                     "RS-422 pairs on L1 over the head's ground plane (simulated)")
        ax.set_xlim(0.1, 1.25)
        vz.save(fig, IMG, "pair_zdiff", video)

    # field picture: odd-mode potential around the planned pair (|V| in volts with +1/-1 V on the traces)
    V1 = S.solve_field(1)
    V2 = S.solve_field(2)
    V = V1 - V2
    X, Y = np.meshgrid(S.x, S.y, indexing="ij")
    for video in (False, True):
        fig = vz.figure(video, w=8, h=3.6)
        ax = fig.add_subplot(111)
        ax.grid(False)
        sel = (np.abs(S.x) <= 1.0)
        ysel = S.y <= 0.9
        cs = ax.contourf(X[np.ix_(sel, ysel)], Y[np.ix_(sel, ysel)], V[np.ix_(sel, ysel)], levels=np.linspace(-1, 1, 21),
                         cmap=vz.DIVERGING)
        ax.contour(X[np.ix_(sel, ysel)], Y[np.ix_(sel, ysel)], V[np.ix_(sel, ysel)], levels=np.linspace(-0.9, 0.9, 10),
                   colors="white", linewidths=0.6, negative_linestyles="solid")
        h = fs.STACK["pp"]
        ax.axhline(h, color=vz.INK2, lw=0.8)
        ax.fill_between([S.x[sel].min(), S.x[sel].max()], -0.03, 0.0, color="#b87333")
        for (_, x0, x1, y0, y1) in S.cond:
            ax.fill_between([x0, x1], y0, y1, color="#b87333")
        cb = fig.colorbar(cs, ax=ax, shrink=0.85)
        cb.set_label("potential (V), +1 V / −1 V on the pair")
        ax.set_aspect("equal")
        ax.set_xlabel("mm")
        ax.set_ylabel("mm above L2")
        ax.set_title("Odd mode of the RS-422 pair (simulated)")
        ax.annotate("L2 ground plane (GND_H)", (S.x[sel].min(), -0.03), xytext=(0, -4), textcoords="offset points",
                    va="top", color=vz.INK)
        ax.annotate("prepreg 0.21 mm, εr 4.4", (S.x[sel].min() + 0.02, h * 0.45), color=vz.INK, va="center")
        ax.set_ylim(-0.12, 0.9)
        vz.save(fig, IMG, "pair_field", video)
    print(json.dumps({k: res[k] for k in ("planned_pair_L1_over_L2", "gap_for_target", "critical_length_mm")},
                     indent=1)[:3000])


if __name__ == "__main__":
    main()
