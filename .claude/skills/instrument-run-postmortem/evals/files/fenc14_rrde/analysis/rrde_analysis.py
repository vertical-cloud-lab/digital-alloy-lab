"""RRDE ORR analysis for the FeNC series (disk LSV + ring at constant potential).

Run from this folder:  python rrde_analysis.py
Reads ../exports/, writes results_summary.csv next to this script.
Standard library only, so it also runs on the station PCs (no numpy there).

Steps per run:
  1. convert disk potential to RHE
  2. subtract the N2 background (same sweep, same rpm) from the O2 disk current
  3. subtract the ring baseline (mean ring current while the disk is above 0.95 V RHE)
  4. j = I_disk / area; H2O2 % and n from disk and ring currents
"""
import csv
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
EXPORTS = os.path.join(HERE, "..", "exports")

# ---- constants (same tip and reference for every run) ----
AREA_CM2 = 0.247       # RRDE-1 GC disk, 5.61 mm
N_COLL = 0.37          # RRDE-1 collection efficiency, ferricyanide cal 2026-03
E_TO_RHE = 0.267       # E(RHE) = E(ref) + 0.267 V, H2 cal in 0.1 M HClO4 2026-10-27

RUNS = [
    {"run": "A", "date": "2026-10-28", "fmt": "eclab",
     "o2": "station1_2026-10-28/FeNC14_O2_1600rpm_LSV_C01.mpt",
     "ring": "station1_2026-10-28/FeNC14_O2_1600rpm_CA_C02.mpt",
     "n2": "station1_2026-10-28/FeNC14_N2_1600rpm_LSV_C01.mpt"},
    {"run": "B", "date": "2026-12-15", "fmt": "bp2",
     "o2": "station2_2026-12-15/FeNC14_O2_1600_20261215.csv",
     "n2": "station2_2026-12-15/FeNC14_N2_1600_20261215.csv"},
]


def read_eclab(path):
    """EC-Lab text export -> (E vs ref in V, I in mA, cathodic negative)."""
    with open(path, encoding="latin-1") as f:
        lines = f.read().splitlines()
    nhead = int(re.search(r"Nb header lines\s*:\s*(\d+)", lines[1]).group(1))
    cols = lines[nhead - 1].split("\t")
    iE, iI = cols.index("Ewe/V"), cols.index("<I>/mA")
    E, I = [], []
    for line in lines[nhead:]:
        if line.strip():
            parts = line.split("\t")
            E.append(float(parts[iE]))
            I.append(float(parts[iI]))
    return E, I


def read_bp2(path):
    """BP-2 csv -> (E disk vs ref in V, I disk in mA, I ring in mA), IUPAC sign."""
    with open(path) as f:
        rows = [line for line in f if not line.startswith("#")]
    E, Id, Ir = [], [], []
    for r in csv.DictReader(rows):
        E.append(float(r["K1 Potential (V)"]))
        # BP-2 writes cathodic current as positive: flip, and A -> mA
        Id.append(-1000.0 * float(r["K1 Current (A)"]))
        Ir.append(-1000.0 * float(r["K2 Current (A)"]))
    return E, Id, Ir


def interp(x, xs, ys):
    """Linear interpolation; xs may be ascending or descending. Clamps at the ends."""
    pts = sorted(zip(xs, ys))
    if x <= pts[0][0]:
        return pts[0][1]
    if x >= pts[-1][0]:
        return pts[-1][1]
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        if x0 <= x <= x1:
            return y0 if x1 == x0 else y0 + (y1 - y0) * (x - x0) / (x1 - x0)
    return float("nan")


def crossing(target, E, y):
    """First potential (sweeping negative) where y falls to target."""
    for k in range(1, len(E)):
        if y[k - 1] > target >= y[k]:
            f = (target - y[k - 1]) / (y[k] - y[k - 1])
            return E[k - 1] + f * (E[k] - E[k - 1])
    return float("nan")


def mean(v):
    return sum(v) / len(v)


def load(run):
    if run["fmt"] == "eclab":
        E, Id_o2 = read_eclab(os.path.join(EXPORTS, run["o2"]))
        _, Ir = read_eclab(os.path.join(EXPORTS, run["ring"]))
        En2, Id_n2 = read_eclab(os.path.join(EXPORTS, run["n2"]))
    else:
        E, Id_o2, Ir = read_bp2(os.path.join(EXPORTS, run["o2"]))
        En2, Id_n2, _ = read_bp2(os.path.join(EXPORTS, run["n2"]))
    bg = [interp(e, En2, Id_n2) for e in E]
    return E, [a - b for a, b in zip(Id_o2, bg)], Ir


def analyse(run):
    E_ref, Id, Ir = load(run)
    E = [e + E_TO_RHE for e in E_ref]
    base = mean([ir for e, ir in zip(E, Ir) if e > 0.95])
    Ir = [ir - base for ir in Ir]
    j = [i / AREA_CM2 for i in Id]
    h2o2, n = [], []
    for i_d, i_r in zip(Id, Ir):
        ir_n = i_r / N_COLL
        h2o2.append(200.0 * ir_n / (abs(i_d) + ir_n))
        n.append(4.0 * abs(i_d) / (abs(i_d) + ir_n))
    jlim = interp(0.20, E, j)
    window = [k for k, e in enumerate(E) if 0.20 <= e <= 0.60]
    return {
        "run": run["run"],
        "date": run["date"],
        "E_onset_V_RHE(-0.1mA/cm2)": f"{crossing(-0.1, E, j):.3f}",
        "E_half_V_RHE": f"{crossing(jlim / 2, E, j):.3f}",
        "j_lim_0.2V_mA_cm2": f"{jlim:.2f}",
        "H2O2_pct_0.4V": f"{interp(0.40, E, h2o2):.2f}",
        "H2O2_pct_0.6V": f"{interp(0.60, E, h2o2):.2f}",
        "H2O2_pct_mean_0.2-0.6V": f"{mean([h2o2[k] for k in window]):.2f}",
        "n_mean_0.2-0.6V": f"{mean([n[k] for k in window]):.3f}",
    }


def main():
    results = [analyse(r) for r in RUNS]
    out = os.path.join(HERE, "results_summary.csv")
    with open(out, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(results[0]))
        w.writeheader()
        w.writerows(results)
    for r in results:
        print(r)


if __name__ == "__main__":
    main()
