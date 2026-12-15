#!/usr/bin/env python
"""Issue #323, task 5: CALPHAD equilibria with pycalphad and the open MatCalc steel database.

Database: MatCalc mc_fe v2.062 (TU Wien, ODbL 1.0 / DbCL 1.0), rewritten for pycalphad by
sanitize_matcalc_tdb.py (not committed; download URL and sha256 in that script).
Run on the sanitized copy with -I:   python -I calphad_steels.py /tmp/data/matcalc/clean/mc_fe_clean.tdb
Writes calphad_results.json and fig_calphad_4340.png next to this script.
"""
import json
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
MASS = {"FE": 55.845, "C": 12.011, "MN": 54.938, "SI": 28.086, "NI": 58.693, "CR": 51.996, "MO": 95.95,
        "CO": 58.933, "TI": 47.867, "AL": 26.982, "V": 50.942}
ALLOYS = {
    "AISI 4340": {"C": 0.40, "MN": 0.70, "SI": 0.25, "NI": 1.80, "CR": 0.80, "MO": 0.25},
    "18Ni(300) maraging": {"NI": 18.5, "CO": 9.0, "MO": 4.8, "TI": 0.6, "AL": 0.1},
}
CANDIDATES = {
    # GRAPHITE suspended (metastable equilibrium, as usual for steels). With graphite the same run gave
    # Ae1 ~670 C, Ae3 ~730 C and 1.1 mol% graphite at 550 C, which does not form in Q&T 4340.
    "AISI 4340": ["FCC_A1", "BCC_A2", "CEMENTITE", "M23C6", "M7C3", "M6C", "HCP_A3", "KSI_CARBIDE",
                  "LAVES_PHASE", "SIGMA", "MU_PHASE"],
    "18Ni(300) maraging": ["FCC_A1", "BCC_A2", "ETA", "NI3TI", "MU_PHASE", "LAVES_PHASE", "NITI2", "GAMMA_PRIME",
                           "SIGMA", "BCC_B2", "HCP_A3", "CHI_A12", "R_PHASE"],
}


def mole_fractions(wt):
    w = dict(wt)
    w["FE"] = 100 - sum(w.values())
    n = {k: v / MASS[k] for k, v in w.items()}
    tot = sum(n.values())
    return {k: v / tot for k, v in n.items()}


def phase_amounts(eq):
    """Sum NP over composition sets, keyed by phase name -> array over T."""
    names = eq.Phase.values.squeeze()
    np_ = eq.NP.values.squeeze()
    out = {}
    for name in sorted({str(x) for x in np.ravel(names) if str(x)}):
        mask = names == name
        out[name] = np.where(mask, np.nan_to_num(np_), 0).sum(axis=-1)
    return out


def run(db, alloy, temps):
    from pycalphad import equilibrium, variables as v
    from pycalphad.core.utils import filter_phases
    x = mole_fractions(ALLOYS[alloy])
    comps = sorted(x) + ["VA"]
    cands = [p for p in CANDIDATES[alloy] if p in db.phases and db.phases[p].constituents is not None]
    phases = filter_phases(db, set(comps), cands)
    conds = {v.T: temps, v.P: 101325, v.N: 1}
    for el in sorted(x):
        if el != "FE":
            conds[v.X(el)] = x[el]
    t0 = time.time()
    eq = equilibrium(db, comps, phases, conds)
    dt = time.time() - t0
    return eq, phases, x, dt


def main(tdb):
    from pycalphad import Database
    t0 = time.time()
    db = Database(tdb)
    broken = [k for k, p in db.phases.items() if p.constituents is None]  # MNB4 lost its CONSTITUENT line
    for k in broken:
        del db.phases[k]
    res = {"dropped_phases_without_constituents": broken, "database": "MatCalc mc_fe v2.062 (ODbL 1.0), sanitized", "load_s": round(time.time() - t0, 1)}
    for ph in ("ETA", "GAMMA_PRIME", "MU_PHASE", "NITI2"):
        if ph in db.phases:
            p = db.phases[ph]
            res.setdefault("phase_models", {})[ph] = {"sites": list(p.sublattices),
                                                      "constituents": [sorted(str(s) for s in sub) for sub in p.constituents]}
    # 4340: phase fractions vs T
    temps = np.arange(773.15, 1133.15, 10.0)
    eq, phases, x, dt = run(db, "AISI 4340", temps)
    amts = phase_amounts(eq)
    TC = temps - 273.15
    bcc = amts.get("BCC_A2", np.zeros_like(temps))
    fcc = amts.get("FCC_A1", np.zeros_like(temps))
    ae3 = float(TC[np.where(bcc > 1e-4)[0].max()]) if (bcc > 1e-4).any() else None
    ae1 = float(TC[np.where(fcc > 1e-4)[0].min()]) if (fcc > 1e-4).any() else None
    res["AISI 4340"] = {"x": x, "phases_considered": sorted(phases), "seconds": round(dt, 1),
                        "T_C": TC.tolist(), "phase_fractions": {k: np.round(v, 5).tolist() for k, v in amts.items()},
                        "Ae3_C_approx": ae3, "Ae1_C_approx": ae1,
                        "note": "Ae3 = highest grid T with ferrite; Ae1 = lowest grid T with austenite (10 K grid)"}
    i550 = int(np.argmin(np.abs(TC - 550)))
    res["AISI 4340"]["at_550C"] = {k: float(v[i550]) for k, v in amts.items() if v[i550] > 1e-5}
    print("4340 done in %.0f s; Ae1~%s Ae3~%s; 550 C:" % (dt, ae1, ae3), res["AISI 4340"]["at_550C"], flush=True)
    (HERE / "calphad_results.json").write_text(json.dumps(res, indent=1))
    plot(res)
    # maraging at 480 C (aging) and 820 C (solution treatment)
    try:
        eqm, phm, xm, dtm = run(db, "18Ni(300) maraging", np.array([753.15, 1093.15]))
        am = phase_amounts(eqm)
        res["18Ni(300) maraging"] = {"x": xm, "phases_considered": sorted(phm), "seconds": round(dtm, 1),
                                     "T_C": [480, 820],
                                     "phase_fractions": {k: np.round(v, 5).tolist() for k, v in am.items()}}
        print("maraging done in %.0f s:" % dtm, res["18Ni(300) maraging"]["phase_fractions"], flush=True)
    except Exception as e:  # report, don't hide
        res["18Ni(300) maraging"] = {"error": repr(e)[:500]}
        print("maraging failed:", repr(e)[:500], flush=True)
    (HERE / "calphad_results.json").write_text(json.dumps(res, indent=1))


def plot(res):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    sys.path.insert(0, str(HERE))
    from style import apply_style, COLORS, TEXT, TEXT2
    apply_style()
    r = res["AISI 4340"]
    T = np.array(r["T_C"])
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.3))
    order = sorted(r["phase_fractions"], key=lambda k: -max(r["phase_fractions"][k]))
    major = [k for k in order if k in ("FCC_A1", "BCC_A2")]
    minor = [k for k in order if k not in major and max(r["phase_fractions"][k]) > 1e-4]
    names = {"FCC_A1": "austenite (FCC_A1)", "BCC_A2": "ferrite (BCC_A2)"}
    for i, k in enumerate(major):
        axes[0].plot(T, r["phase_fractions"][k], color=COLORS[i], label=names.get(k, k))
    for i, k in enumerate(minor[:3]):
        axes[1].plot(T, 100 * np.array(r["phase_fractions"][k]), color=COLORS[2 + i], label=k)
    for ax in axes:
        for key, lab in (("Ae1_C_approx", "Ae1"), ("Ae3_C_approx", "Ae3")):
            if r[key] is not None:
                ax.axvline(r[key], color=TEXT2, lw=1, ls=(0, (2, 2)))
                ax.text(r[key], 1.01, "%s %.0f" % (lab, r[key]), transform=ax.get_xaxis_transform(),
                        ha="center", va="bottom", fontsize=8, color=TEXT2)
        ax.axvline(550, color=TEXT2, lw=1, ls=(0, (1, 2)))
        ax.set_xlabel("Temperature (C)")
        ax.legend(fontsize=8.5, loc="center left")
    axes[0].set_ylabel("Phase fraction (mole of atoms)")
    axes[1].set_ylabel("Carbide fraction (mol %)")
    axes[0].set_title("AISI 4340 matrix phases", loc="left", fontsize=11, pad=16)
    axes[1].set_title("Carbides (dotted line: 550 C temper)", loc="left", fontsize=11, pad=16)
    fig.tight_layout()
    fig.savefig(HERE / "fig_calphad_4340.png", dpi=120, facecolor="white")


if __name__ == "__main__":
    main(sys.argv[1])
