"""Oxygen at the melt pool: fit and checks against published measurements, then the lab's head (issue 469).

    python run_shield.py     # < 10 s; writes out/shield.json and figures/shield_o2.png
"""
from __future__ import annotations

import json
import os

import numpy as np

import shield as SH

HERE = os.path.dirname(os.path.abspath(__file__))
OUT, FIG = os.path.join(HERE, "out"), os.path.join(HERE, "figures")

# The lab's head: generic Chinese coaxial 4-jet head (design/architecture.md section 3), dimensions estimates.
LAB = SH.Head(kind="4jet", n_jets=4, d_jet=1.2e-3, theta_deg=27.5, D_c=5e-3)
SUPPLY_PPM = 5.0  # welding-grade argon, 99.996 % (estimate)
POWDER_O_PPM = 300.0  # "a few hundred ppm is a common working target" (../../lab-fit/feedstock.md section 2)

# Upper bound on oxygen pickup from the gas (mass-transfer limited): k_m = D/delta with D(O2-Ar) about
# 2.0e-5 m2/s at 293 K and 1 atm scaled as T^1.75 to a 1000 K film, delta about 0.6 mm for stagnation flow under
# a 5 mm, 10 m/s jet (estimates); hot area = the pool (pi x 1 mm^2) plus the deposit above about 500 C behind it
# (50 mm^2, estimate); deposition 2 x 0.5 mm bead at 10 mm/s (7.64 g/cm3 NAB).
T_FILM, DELTA, A_POOL, A_HOT = 1000.0, 0.6e-3, np.pi * 1e-6, 50e-6
DEP_KG_S = 2e-3 * 0.5e-3 * 10e-3 * 7640.0


def pickup_ppm_per_1000(area):
    D = 2.0e-5 * (T_FILM / 293.0) ** 1.75 * (101.325e3 / 86e3)
    km = D / DELTA
    C = 1e-3 * 86e3 / (8.314 * T_FILM) * 0.032  # kg O2 per m3 at 1000 ppm
    return km * C * area / DEP_KG_S * 1e6


def main():
    Re_t, n, loss = SH.fit_keller(SUPPLY_PPM)
    res = dict(fit=dict(Re_t=Re_t, n=n, rms_log_err=float(np.sqrt(loss / len(SH.KELLER_PTS)))))
    kel = []
    for qc, qs, meas in SH.KELLER_PTS:
        X = SH.model(SH.KELLER_HEAD, qc, qs, 7e-3, P=SH.KELLER_P, Re_t=Re_t, n=n)
        o2 = SH.pool_o2(X, SH.O2_AIR, SUPPLY_PPM)
        kel.append(dict(carrier=qc, shield=qs, model_ppm=o2, meas_ppm=meas, err_pct=100 * (o2 - meas) / meas, use="fit"))
    for qc, qs, meas in SH.KELLER_CHECK:
        X = SH.model(SH.KELLER_HEAD, qc, qs, 7e-3, P=SH.KELLER_P, Re_t=Re_t, n=n)
        kel.append(dict(carrier=qc, shield=qs, model_ppm=SH.pool_o2(X, SH.O2_AIR, SUPPLY_PPM), meas=meas, use="check"))
    cham = []
    for qs, meas in SH.KELLER_CHAMBER:
        X = SH.model(SH.KELLER_HEAD, 4.0, qs, 7e-3, P=SH.KELLER_P, Re_t=Re_t, n=n)
        cham.append(dict(shield=qs, model_ppm_at_150ppm_chamber=SH.pool_o2(X, 150.0, SUPPLY_PPM), meas_ppm=meas))
    res["keller_open_air"] = kel
    res["keller_chamber"] = cham
    zh = []
    for (qi, qe), meas in SH.ZHANG:
        hd = SH.Head(kind="4jet", n_jets=1, d_jet=1e-3, D_c=16.5e-3)  # carrier unknown: shield-only
        X = SH.model(hd, 0.0, qi + qe, 20.5e-3, Re_t=Re_t, n=n)
        zh.append(dict(flow_in=qi, flow_out=qe, model_ppm=SH.pool_o2(X, SH.O2_AIR, SUPPLY_PPM), meas_ppm=meas,
                       U_inner_m_s=SH.actual(qi, 101e3) / (np.pi * 16.5e-3 ** 2 / 4)))
    res["zhang"] = zh

    # the lab's head
    Hs = np.array([8, 10, 12, 14, 16, 18, 20]) * 1e-3
    lab = {}
    for qc in (3.0, 4.5, 6.0):
        for qs in (5.0, 10.0, 15.0):
            row = []
            for H in Hs:
                d = SH.model(LAB, qc, qs, H, Re_t=Re_t, n=n, detail=True)
                lo = SH.model(LAB, qc, qs, H, Re_t=Re_t * 1.3, n=n, phi=0.25)
                hi = SH.model(LAB, qc, qs, H, Re_t=Re_t / 1.3, n=n, phi=0.75)
                row.append(dict(H_mm=H * 1e3, X=d["X"], open_air_ppm=SH.pool_o2(d["X"], SH.O2_AIR, SUPPLY_PPM),
                                open_air_lo=SH.pool_o2(lo, SH.O2_AIR, SUPPLY_PPM),
                                open_air_hi=SH.pool_o2(hi, SH.O2_AIR, SUPPLY_PPM),
                                chamber500_ppm=SH.pool_o2(d["X"], 500.0, SUPPLY_PPM),
                                chamber100_ppm=SH.pool_o2(d["X"], 100.0, SUPPLY_PPM),
                                Re_carrier=d["Re_carrier"], eta=d["eta"], wc=d["wc"], core_mm=d["core_len_mm"]))
            lab[f"c{qc}_s{qs}"] = row
    res["lab"] = lab
    res["pickup"] = dict(pool_ppm_per_1000ppm_O2=pickup_ppm_per_1000(A_POOL),
                         pool_and_hot_ppm_per_1000ppm_O2=pickup_ppm_per_1000(A_POOL + A_HOT),
                         powder_O_ppm=POWDER_O_PPM)
    os.makedirs(OUT, exist_ok=True)
    json.dump(res, open(os.path.join(OUT, "shield.json"), "w"), indent=1)
    return res


def figure(res):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    os.makedirs(FIG, exist_ok=True)
    fig, axs = plt.subplots(1, 2, figsize=(10, 4.0), dpi=110)
    ax = axs[0]
    cols = {3.0: "#4C78A8", 4.5: "#F58518", 6.0: "#54A24B"}
    for qc in (3.0, 4.5, 6.0):
        r = res["lab"][f"c{qc}_s10.0"]
        H = [x["H_mm"] for x in r]
        ax.plot(H, [x["open_air_ppm"] for x in r], color=cols[qc], label=f"open air, carrier {qc:g} L/min")
        ax.fill_between(H, [x["open_air_lo"] for x in r], [x["open_air_hi"] for x in r], color=cols[qc], alpha=0.15)
        ax.plot(H, [x["chamber500_ppm"] for x in r], color=cols[qc], ls="--", lw=1)
        ax.plot(H, [x["chamber100_ppm"] for x in r], color=cols[qc], ls=":", lw=1)
    ax.axhline(500, color="0.3", lw=0.8)
    ax.axhline(100, color="0.3", lw=0.8)
    ax.text(8.2, 560, "CuNi target 500 ppm (estimate)", fontsize=7)
    ax.text(8.2, 112, "NAB target 100 ppm (estimate)", fontsize=7)
    ax.set_yscale("log")
    ax.set_xlabel("stand-off (mm)")
    ax.set_ylabel("O2 at the melt pool (ppm)")
    ax.set_title("Lab 4-jet head, shield gas 10 L/min\nsolid: open air; dashed: 500 ppm chamber; dotted: 100 ppm",
                 fontsize=9)
    ax.legend(fontsize=7, loc="center right")
    ax.grid(alpha=0.3, which="both")
    ax = axs[1]
    k = [x for x in res["keller_open_air"] if x["use"] == "fit"]
    ax.plot([x["carrier"] for x in k], [x["meas_ppm"] for x in k], "ko", label="Keller et al. 2023, measured (shield 7.5 L/min)")
    ax.plot([x["carrier"] for x in k], [x["model_ppm"] for x in k], "s--", color="#E45756", label="model (2 fitted constants)")
    chk = [x for x in res["keller_open_air"] if x["use"] == "check"]
    ax.plot([4.0] * len(chk), [x["model_ppm"] for x in chk], "v", color="#72B7B2",
            label="model at shield 15-30 L/min (measured: near zero)")
    ax.set_yscale("log")
    ax.set_xlabel("carrier gas (L/min)")
    ax.set_ylabel("O2 at the work plane center (ppm)")
    ax.set_title("Check against a measured annular nozzle (Coax 40S, 7 mm)", fontsize=9)
    ax.legend(fontsize=7)
    ax.grid(alpha=0.3, which="both")
    fig.tight_layout()
    fig.savefig(os.path.join(FIG, "shield_o2.png"))
    plt.close(fig)


if __name__ == "__main__":
    r = main()
    figure(r)
    print(json.dumps({k: r[k] for k in ("fit", "keller_open_air", "keller_chamber", "zhang", "pickup")}, indent=1))
    for key in ("c3.0_s15.0", "c3.0_s10.0", "c4.5_s10.0", "c6.0_s10.0", "c4.5_s15.0"):
        print(key, [(x["H_mm"], round(x["open_air_ppm"]), round(x["chamber500_ppm"]), round(x["chamber100_ppm"]))
                    for x in r["lab"][key]])
