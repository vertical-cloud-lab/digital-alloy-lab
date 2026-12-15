#!/usr/bin/env python
"""Issue #323, task 1 post-processing: errors of the MLIP elastic constants vs experiment, parity figure.
Reads mlip_elastic_results.json; writes mlip_summary.csv, mlip_summary.json and fig_mlip_parity.png.
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
LABEL = {"mace-medium": "MACE-MP-0 medium", "mace-mpa": "MACE-MPA-0 medium", "mace-omat": "MACE-OMAT-0 medium",
         "chgnet": "CHGNet 0.3.0"}
ORDER = ["mace-medium", "mace-mpa", "mace-omat", "chgnet"]


def conv_a(name, a):
    return {"Fe": a * 2 / np.sqrt(3), "Ni": a * np.sqrt(2), "Al": a * np.sqrt(2)}.get(name, a)


def main():
    d = json.loads((HERE / "mlip_elastic_results.json").read_text())
    exp = d["experiment"]
    models = [m for m in ORDER if m in d]
    rows, summ = [], {}
    for m in models:
        errs, errsE = [], []
        for name, r in d[m]["elements"].items():
            e = exp[name]
            for k, v in r["independent"].items():
                if k in e:
                    rows.append({"model": LABEL[m], "material": name, "Cij": k, "model_GPa": round(v, 1),
                                 "exp_GPa": e[k], "err_pct": round(100 * (v / e[k] - 1), 1)})
                    errs.append(v - e[k])
            Em, Ee = r["vrh"]["E_VRH"], e["vrh"]["E_VRH"]
            rows.append({"model": LABEL[m], "material": name, "Cij": "E_VRH", "model_GPa": round(Em, 1),
                         "exp_GPa": round(Ee, 1), "err_pct": round(100 * (Em / Ee - 1), 1)})
            rows.append({"model": LABEL[m], "material": name, "Cij": "E/rho (MJ/kg)",
                         "model_GPa": round(r["vrh"]["E_over_rho_MJ_per_kg"], 2),
                         "exp_GPa": round(e["vrh"]["E_over_rho_MJ_per_kg"], 2),
                         "err_pct": round(100 * (r["vrh"]["E_over_rho_MJ_per_kg"] / e["vrh"]["E_over_rho_MJ_per_kg"] - 1), 1)})
            errsE.append(100 * (Em / Ee - 1))
            a_exp = d["experiment_lattice_A"][name][0]
            rows.append({"model": LABEL[m], "material": name, "Cij": "a (A)", "model_GPa": round(conv_a(name, r["a"]), 4),
                         "exp_GPa": a_exp, "err_pct": round(100 * (conv_a(name, r["a"]) / a_exp - 1), 2)})
        unstable = []
        for name, r in d[m]["elements"].items():
            ev = np.linalg.eigvalsh(np.array(r["C_voigt"]))
            if ev.min() <= 0:
                unstable.append("%s (min eigenvalue %.1f GPa)" % (name, ev.min()))
        summ[m] = {"label": LABEL[m], "MAE_Cij_GPa": float(np.mean(np.abs(errs))),
                   "MAPE_E_VRH_pct": float(np.mean(np.abs(errsE))),
                   "E_VRH_err_pct": {n: round(float(x), 1) for n, x in zip(d[m]["elements"], errsE)},
                   "mechanically_unstable": unstable,
                   "Fe_magmom_muB": d[m]["elements"]["Fe"]["magmoms"],
                   "Ni_magmom_muB": d[m]["elements"]["Ni"]["magmoms"]}
        if "alloys" in d[m]:
            al = d[m]["alloys"]
            base = al["Fe"]["vrh"]["E_VRH"]
            summ[m]["alloys"] = {k: {"E_VRH": round(v["vrh"]["E_VRH"], 1),
                                     "dE_pct_vs_Fe": round(100 * (v["vrh"]["E_VRH"] / base - 1), 1),
                                     "C11": round(v["independent"]["C11"], 1), "C12": round(v["independent"]["C12"], 1),
                                     "C44": round(v["independent"]["C44"], 1)} for k, v in al.items()}
    df = pd.DataFrame(rows)
    df.to_csv(HERE / "mlip_summary.csv", index=False)
    (HERE / "mlip_summary.json").write_text(json.dumps(summ, indent=1))
    print(json.dumps(summ, indent=1))
    plot(d, models)


def plot(d, models):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    sys.path.insert(0, str(HERE))
    from style import apply_style, COLORS, TEXT, TEXT2
    apply_style()
    exp = d["experiment"]
    fig, axes = plt.subplots(1, len(models), figsize=(3.3 * len(models), 3.7), sharex=True, sharey=True)
    lim = (-50, 800)
    for i, (ax, m) in enumerate(zip(np.atleast_1d(axes), models)):
        xs, ys = [], []
        for name, r in d[m]["elements"].items():
            for k, v in r["independent"].items():
                if k in exp[name]:
                    xs.append(exp[name][k])
                    ys.append(v)
        ax.plot(lim, lim, color=TEXT2, lw=1)
        ax.fill_between(lim, [0.8 * x for x in lim], [1.2 * x for x in lim], color="#999999", alpha=0.12, lw=0)
        ax.scatter(xs, ys, s=36, color=COLORS[i], edgecolor="white", linewidth=1.2, zorder=3)
        err = np.mean(np.abs(np.subtract(ys, xs)))
        ax.set_title("%s\nMAE %.0f GPa" % (LABEL[m], err), loc="left", fontsize=9.5)
        ax.set_xlim(lim)
        ax.set_ylim(lim)
        ax.set_xlabel("experiment C_ij (GPa)")
        # label the worst outlier only
        j = int(np.argmax(np.abs(np.subtract(ys, xs))))
        ax.annotate("worst", (xs[j], ys[j]), xytext=(6, -12), textcoords="offset points", fontsize=7.5, color=TEXT2)
    np.atleast_1d(axes)[0].set_ylabel("MLIP C_ij (GPa)")
    fig.suptitle("Universal MLIPs vs experiment: Fe, Ni, Al, alpha-Ti, TiB2 single-crystal constants (band = +-20 %)",
                 x=0.01, ha="left", fontsize=10.5, color=TEXT)
    fig.tight_layout()
    fig.savefig(HERE / "fig_mlip_parity.png", dpi=120, facecolor="white")


if __name__ == "__main__":
    main()
