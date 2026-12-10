"""Desktop LPBF doser line (issue #347): what the line has to carry, how fast the auger and gantry run, how well a
load cell can close the loop, and what heat the doser sees. Hand calculations, no DEM (the DEM is in dem/).

    /tmp/venv/bin/python desktop-lpbf/analysis/doser-line/line_budget.py      # -> out/budget.json, out/budget.md, figures

Two ways to count the powder a layer needs:
  * the repo's convention (budgets.py, fast_track.py): plate area x layer x rho x 0.50 bed packing, times a 1.8 dose;
  * the steady-state mass balance: over a part the blade fills a gap of t/phi (the melt shrinks), so a part takes
    rho x t per unit area, and only the loose powder elsewhere takes phi x rho x t. FT-1T3's three 104 x 13 mm blanks
    cover 71 % of its plate, so the two differ by 1.7x there.
"""
import json
import math
import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
RHO = 2.68e-3          # g/mm3, AlSi10Mg
PHI_BED = 0.50         # spread layer packing (budgets.py)
PHI_BULK = 0.55        # in a hopper or doser tube (budgets.py packing_hopper)
DOSE_CONV = 1.8        # budgets.py dose factor
LAYERS_UM = (30, 40, 50)

# beds: plate area, area that is part (melted every layer), line length (FT-1T3: 52 mm, the most a Ø11 tube can reach
# with 1 mm to spare between MK-27's nozzle and collector faces, 65 mm apart; the others: the blade's width less 1 mm a side)
BEDS = {
    "FT-1T3": dict(area=112.0 * 51.0, part=3 * 104.0 * 13.0, line=52.0, blade=57.0, stroke=112.0,
                   note="112 x 51 mm plate, three 104 x 13 mm blanks (71 % of the plate), 57 mm cord blade"),
    "FT-1 D40": dict(area=math.pi * 20.0 ** 2, part=math.pi * 15.0 ** 2 * 0.5, line=44.0, blade=46.0, stroke=40.0,
                     note="the Ø40 (hand swap): half the Ø30 build area as part"),
    "S25": dict(area=math.pi * 12.6 ** 2, part=0.3 * math.pi * 12.6 ** 2, line=45.0, blade=104.0, stroke=25.2,
                note="full machine, Ø25.2 plate, 30 % part (assumed), the S reservoir's 45 mm line"),
    "M50": dict(area=math.pi * 25.25 ** 2, part=0.3 * math.pi * 25.25 ** 2, line=70.0, blade=104.0, stroke=50.5,
                note="full machine, Ø50.5 plate, 30 % part (assumed), the M reservoir's 70 mm line"),
    "L75": dict(area=math.pi * 37.9 ** 2, part=0.3 * math.pi * 37.9 ** 2, line=95.0, blade=104.0, stroke=75.8,
                note="full machine, Ø75.8 plate, 30 % part (assumed), the L reservoir's 95 mm line"),
}

# the doser: powder-doser's rig tube with AlSi10Mg, measured (project page, Table 1 and Fig. 6, protocol C at 22.5 deg)
Q_RIG_225 = 231.0      # mg per revolution, AlSi10Mg, 22.5 deg tilt (protocol C)
Q_RIG_45 = 339.0       # mg/rev at 45 deg, CV 4.5 % (powder-doser sim/dem README, next steps)
RPM_EXP = -0.35        # mg/rev ~ rpm^-0.35 (the rig's own law, PR #166)
RPM_REF = 60.0
Q_LINE_120 = 133.0     # mg/rev, the line tube (Ø10 bore, 2 starts, Ø2.5 exit) at 120 rpm, once its funnel has filled:
                       # dem/ case L2, revolutions 7-15 (the first five climb 30, 63, 104, 118, 123 as the funnel fills;
                       # M1's 50 mg/rev was its first two revolutions, start-up only)
# load cell under the doser on its shuttle (a 1 kg single-point cell on a NAU7802, as the full machine's dock uses a 3 kg one)
LC_NOISE_MG = 15.0     # RMS of one 10 SPS reading in still conditions (0.0015 % of a 1 kg cell: typical NAU7802 + cell)
LC_SETTLE_S = 0.7      # ring-down to 5 mg after a move: 0.55-0.67 s in gantry_mujoco.py (0.55 kg on the cell, 38 Hz, 3 %)
LC_DRIFT_MG_PER_K = 10.0  # zero drift (0.001 % FS/K) at the box air's ~39 C


def need_g(bed, t_um, convention):
    t = t_um * 1e-3
    if convention == "repo":
        return bed["area"] * t * RHO * PHI_BED
    return t * RHO * (bed["part"] + PHI_BED * (bed["area"] - bed["part"]))


def dose_factor_needed(cv, z=3.0, loss=0.10):
    """Dose factor so that the line's weakest stretch (mean - z * CV at the heap's mixing length) still feeds the
    layer, with `loss` lost to the blade's ends and the start of the stroke."""
    if z * cv >= 1:
        return float("inf")
    return (1.0 + loss) / (1.0 - z * cv)


def q_of_rpm(q_ref, rpm, rpm_ref=RPM_REF):
    return q_ref * (rpm / rpm_ref) ** RPM_EXP


def main():
    os.makedirs(OUT, exist_ok=True)
    res = {"beds": {}, "inputs": dict(rho_g_mm3=RHO, phi_bed=PHI_BED, phi_bulk=PHI_BULK, dose_conv=DOSE_CONV,
                                      q_rig_225=Q_RIG_225, q_rig_45=Q_RIG_45, rpm_exp=RPM_EXP)}
    for name, bed in BEDS.items():
        rows = []
        for t in LAYERS_UM:
            g_repo = need_g(bed, t, "repo")
            g_ss = need_g(bed, t, "steady")
            for D in (1.2, 1.3, 1.5):
                rows.append(dict(t_um=t, need_repo_g=g_repo, need_steady_g=g_ss, dose=D,
                                 line_g=g_ss * D, mg_per_mm=g_ss * D * 1e3 / bed["line"],
                                 repo_dose_g=g_repo * DOSE_CONV,
                                 repo_dose_over_steady=g_repo * DOSE_CONV / g_ss))
        res["beds"][name] = dict(bed, rows=rows)

    # auger speed against traverse speed for FT-1T3 at 40 um, D 1.3
    bed = BEDS["FT-1T3"]
    lam = need_g(bed, 40, "steady") * 1.3 * 1e3 / bed["line"]
    sweep = []
    for rpm in (15, 30, 60, 90, 120):
        for q_ref, r_ref, label, starts in ((Q_RIG_225, RPM_REF, "rig tube, 22.5 deg, 1 start", 1),
                                            (Q_LINE_120, 120.0, "line tube (DEM L2), 22.5 deg, 2 starts", 2)):
            q = q_of_rpm(q_ref, rpm, r_ref)
            v = q * rpm / 60.0 / lam
            sweep.append(dict(rpm=rpm, doser=label, mg_per_rev=q, mg_per_s=q * rpm / 60, v_mm_s=v,
                              pulse_mm=q / lam / starts, line_s=bed["line"] / v))
    res["ft1t3_40um_D1.3"] = dict(mg_per_mm=lam, sweep=sweep)

    # load cell: weigh before and after the line, stationary
    dose = need_g(bed, 40, "steady") * 1.3 * 1e3
    for n in (5, 10, 20):
        pass
    lc = []
    for n_avg in (5, 10, 20):
        sig = LC_NOISE_MG / math.sqrt(n_avg) * math.sqrt(2)      # difference of two averaged readings
        lc.append(dict(samples=n_avg, seconds=LC_SETTLE_S * 2 + n_avg / 10 * 2, sigma_mg=sig,
                       sigma_pct_of_dose=100 * sig / dose))
    res["load_cell"] = dict(dose_mg=dose, rows=lc, drift_mg_per_K=LC_DRIFT_MG_PER_K,
                            note="per-layer loss-in-weight; drift cancels in a before/after pair taken 5-10 s apart")

    # heat: radiation from the 200 C bed to the doser while it is over the plate (on the bridge: only while it lays the
    # line, ~2.6 s, and crosses back, ~1 s, so ~5 s with margin; parked at y -82 it is in front of the gas nozzle, out
    # of the plate's view)
    sig_sb = 5.670e-8
    T_bed, T_air = 473.15, 312.15
    e_bed = 0.5
    out_heat = []
    for mat, e_d, mass_g, cp in (("304 or 6061 tube, bare", 0.10, 60.0, 0.90), ("PC / PA-CF tube", 0.90, 25.0, 1.20)):
        e_eff = 1.0 / (1.0 / e_bed + 1.0 / e_d - 1.0)
        A = 0.025 * 0.10                        # m2, the tube's underside over the plate
        F = 0.5                                 # view factor of that underside to the bed (half its view)
        q_over = e_eff * sig_sb * (T_bed ** 4 - T_air ** 4) * A * F
        T_OVER = 5.0                            # s over the plate per layer
        duty = T_OVER / 80.0                    # of a 54-108 s layer
        hA = 8.0 * 0.012                        # W/K, natural convection on ~120 cm2 in argon
        out_heat.append(dict(material=mat, eps_eff=e_eff, W_over_plate=q_over, W_mean=q_over * duty,
                             dT_mean_K=q_over * duty / hA, dT_per_pass_K=q_over * T_OVER / (mass_g * cp)))
    res["heat"] = dict(rows=out_heat, box_air_C=(39, 71), note="box air 39 C with the fan, 71 C still (fast-track README)")

    # refill: tube capacity against one build
    caps = []
    for bore, length in ((21.0, 250.0), (25.0, 120.0), (32.0, 150.0)):
        v = math.pi * (bore / 2) ** 2 * length * 0.80          # 80 % of the bore is free (core, flight)
        caps.append(dict(bore_mm=bore, length_mm=length, ml=v / 1e3, g=v * RHO * PHI_BULK))
    build_g = 11.0 / 0.04 * need_g(bed, 40, "steady") * 1.3
    res["refill"] = dict(tubes=caps, ft1t3_build_g=build_g, layers=11.0 / 0.04)

    with open(os.path.join(OUT, "budget.json"), "w") as f:
        json.dump(res, f, indent=1)

    # ---------------------------------------------------------------- markdown
    L = ["# Doser line budget (line_budget.py)", "",
         "Per layer, AlSi10Mg. *need (repo)* is budgets.py's area x t x rho x 0.50; *need (steady)* counts the melted "
         "area at full density (the gap over a part settles at t/phi). The line carries need (steady) x D.", "",
         "| bed | t (µm) | need, repo (g) | need, steady (g) | repo's 1.8 dose / steady need | line at D 1.3 (g) | mg/mm at D 1.2 / 1.3 / 1.5 |",
         "|---|---|---|---|---|---|---|"]
    for name, b in res["beds"].items():
        for t in LAYERS_UM:
            r = [x for x in b["rows"] if x["t_um"] == t]
            r13 = [x for x in r if x["dose"] == 1.3][0]
            L.append(f"| {name} | {t} | {r[0]['need_repo_g']:.3f} | {r[0]['need_steady_g']:.3f} | "
                     f"{r[0]['repo_dose_over_steady']:.2f} | {r13['line_g']:.3f} | "
                     + " / ".join(f"{x['mg_per_mm']:.1f}" for x in r) + " |")
    L += ["", f"FT-1T3 at 40 µm and D 1.3 needs **{lam:.1f} mg/mm** over {bed['line']:.0f} mm.", "",
          "| doser | rpm | mg/rev | mg/s | gantry (mm/s) | pulse spacing (mm) | line time (s) |", "|---|---|---|---|---|---|---|"]
    for s in sweep:
        L.append(f"| {s['doser']} | {s['rpm']} | {s['mg_per_rev']:.0f} | {s['mg_per_s']:.0f} | {s['v_mm_s']:.1f} | "
                 f"{s['pulse_mm']:.1f} | {s['line_s']:.1f} |")
    L += ["", "Load cell, before-and-after weighing of one line (dose "
          f"{dose:.0f} mg):", "", "| readings averaged | time (s) | σ of the dose (mg) | σ / dose |", "|---|---|---|---|"]
    for r in lc:
        L.append(f"| {r['samples']} | {r['seconds']:.1f} | {r['sigma_mg']:.1f} | {r['sigma_pct_of_dose']:.1f} % |")
    L += ["", "Heat while over the 200 °C bed (box air 39 °C):", "",
          "| doser body | ε eff. | W over the plate | mean W | mean rise (K) | rise per 5 s pass (K) |", "|---|---|---|---|---|---|"]
    for r in out_heat:
        L.append(f"| {r['material']} | {r['eps_eff']:.2f} | {r['W_over_plate']:.2f} | {r['W_mean']:.2f} | "
                 f"{r['dT_mean_K']:.1f} | {r['dT_per_pass_K']:.2f} |")
    L += ["", f"One FT-1T3 build (11 mm at 40 µm, D 1.3): **{build_g:.0f} g**.", "",
          "| tube | free volume (mL) | AlSi10Mg (g) |", "|---|---|---|"]
    for c in caps:
        L.append(f"| Ø{c['bore_mm']:.0f} × {c['length_mm']:.0f} mm | {c['ml']:.0f} | {c['g']:.0f} |")
    L += ["", "Dose factor needed against the line's CV at the heap's mixing length (10 % lost at the blade's ends):", "",
          "| CV | z = 2 | z = 3 |", "|---|---|---|"]
    for cv in (0.02, 0.05, 0.10, 0.15, 0.20, 0.30):
        L.append(f"| {cv:.2f} | {dose_factor_needed(cv, 2):.2f} | {dose_factor_needed(cv, 3):.2f} |")
    with open(os.path.join(OUT, "budget.md"), "w") as f:
        f.write("\n".join(L) + "\n")
    print("\n".join(L))

    # ---------------------------------------------------------------- figure: rpm vs gantry speed
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(1, 2, figsize=(10.5, 4.0))
    rpm = np.linspace(10, 150, 200)
    for t, c in zip(LAYERS_UM, ("#4C78A8", "#F58518", "#54A24B")):
        lam_t = need_g(bed, t, "steady") * 1.3 * 1e3 / bed["line"]
        for q_ref, r_ref, ls, lab in ((Q_RIG_225, RPM_REF, "-", "rig tube"), (Q_LINE_120, 120.0, "--", "line tube")):
            q = q_of_rpm(q_ref, rpm, r_ref)
            ax[0].plot(rpm, q * rpm / 60 / lam_t, ls, color=c, label=f"{t} µm, {lab}")
    ax[0].axhspan(0, 5, color="0.92", zorder=0)
    ax[0].set_xlabel("auger speed (rpm)")
    ax[0].set_ylabel("gantry speed along the line (mm/s)")
    ax[0].set_title("FT-1T3, D 1.3: speed that lays the right mg/mm", fontsize=10)
    ax[0].legend(fontsize=7, ncol=2)
    ax[0].grid(alpha=0.3)
    cv = np.linspace(0, 0.3, 100)
    for z, ls in ((2, "--"), (3, "-")):
        ax[1].plot(cv * 100, [dose_factor_needed(c, z) for c in cv], ls, color="#333", label=f"z = {z}")
    ax[1].axhline(DOSE_CONV, color="#E45756", lw=1)
    ax[1].text(1, DOSE_CONV + 0.03, "repo's 1.8", color="#E45756", fontsize=8)
    ax[1].set_ylim(1, 3)
    ax[1].set_xlabel("line CV at the heap's mixing length (%)")
    ax[1].set_ylabel("dose factor needed")
    ax[1].set_title("Overdose the line needs against its evenness", fontsize=10)
    ax[1].legend(fontsize=8)
    ax[1].grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "budget_speed_margin.png"), dpi=150)
    return res


if __name__ == "__main__":
    main()
