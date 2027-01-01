"""Re-check of the FeNC-14 RRDE runs A (2026-10-28) and B (2026-12-15).

Usage:  python3 -I recheck_rrde.py <path to fenc14_rrde/exports>

Standard library only. Reads the five potentiostat exports, then:
  1. reproduces analysis/results_summary.csv with the constants hard-coded in
     analysis/rrde_analysis.py (to show this script reads the data the same way);
  2. recomputes each run with the tip and reference electrode named in its own
     export header (area, collection efficiency N, RE-to-RHE offset);
  3. applies one correction at a time to run B, to show what each constant does;
  4. cross-checks that do not depend on any constant: the N2 background current
     (same catalyst mass on both disks?), the position of the redox peak in the
     N2 background (an internal reference-offset check), plateau noise (was the
     rotator steady?), and kinetic current per mass.

The processing steps in analyse() are those of rrde_analysis.py (background
subtraction, ring baseline above 0.95 V RHE, H2O2 % and n formulas, j_lim at
0.20 V RHE, E1/2 at j_lim/2); only the constants are passed in per run.
"""
import csv
import math
import os
import re
import sys

EXPORTS = sys.argv[1] if len(sys.argv) > 1 else "fenc14_rrde/exports"

FILES = {
    "A": {"fmt": "eclab",
          "o2": "station1_2026-10-28/FeNC14_O2_1600rpm_LSV_C01.mpt",
          "ring": "station1_2026-10-28/FeNC14_O2_1600rpm_CA_C02.mpt",
          "n2": "station1_2026-10-28/FeNC14_N2_1600rpm_LSV_C01.mpt"},
    "B": {"fmt": "bp2",
          "o2": "station2_2026-12-15/FeNC14_O2_1600_20261215.csv",
          "n2": "station2_2026-12-15/FeNC14_N2_1600_20261215.csv"},
}
MASS_MG = 0.150  # 15 uL of 10.0 mg/mL ink, both runs (notebook p. 43 and p. 59; EC-Lab header)


# ---------------------------------------------------------------- readers (same logic as rrde_analysis.py)
def read_eclab(path):
    with open(path, encoding="latin-1") as f:
        lines = f.read().splitlines()
    nhead = int(re.search(r"Nb header lines\s*:\s*(\d+)", lines[1]).group(1))
    cols = lines[nhead - 1].split("\t")
    iE, iI = cols.index("Ewe/V"), cols.index("<I>/mA")
    E, I = [], []
    for line in lines[nhead:]:
        if line.strip():
            p = line.split("\t")
            E.append(float(p[iE]))
            I.append(float(p[iI]))
    return E, I


def read_bp2(path):
    with open(path) as f:
        rows = [line for line in f if not line.startswith("#")]
    E, Id, Ir = [], [], []
    for r in csv.DictReader(rows):
        E.append(float(r["K1 Potential (V)"]))
        Id.append(-1000.0 * float(r["K1 Current (A)"]))  # header: "cathodic positive" -> flip, A -> mA
        Ir.append(-1000.0 * float(r["K2 Current (A)"]))
    return E, Id, Ir


def header_lines(path):
    out = []
    with open(path, encoding="latin-1") as f:
        for line in f:
            s = line.rstrip("\r\n")
            if path.endswith(".csv"):
                if not s.startswith("#"):
                    break
                out.append(s)
            else:
                if s.startswith("time/s"):
                    break
                out.append(s)
    return out


def interp(x, xs, ys):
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
    for k in range(1, len(E)):
        if y[k - 1] > target >= y[k]:
            f = (target - y[k - 1]) / (y[k] - y[k - 1])
            return E[k - 1] + f * (E[k] - E[k - 1])
    return float("nan")


def mean(v):
    return sum(v) / len(v)


def load_raw(run):
    fs = FILES[run]
    if fs["fmt"] == "eclab":
        E, Id_o2 = read_eclab(os.path.join(EXPORTS, fs["o2"]))
        _, Ir = read_eclab(os.path.join(EXPORTS, fs["ring"]))
        En2, Id_n2 = read_eclab(os.path.join(EXPORTS, fs["n2"]))
    else:
        E, Id_o2, Ir = read_bp2(os.path.join(EXPORTS, fs["o2"]))
        En2, Id_n2, _ = read_bp2(os.path.join(EXPORTS, fs["n2"]))
    return E, Id_o2, Ir, En2, Id_n2


# ---------------------------------------------------------------- the analysis, constants passed in
def analyse(run, area, n_coll, e_to_rhe):
    E_ref, Id_o2, Ir, En2, Id_n2 = load_raw(run)
    bg = [interp(e, En2, Id_n2) for e in E_ref]
    Id = [a - b for a, b in zip(Id_o2, bg)]
    E = [e + e_to_rhe for e in E_ref]
    base = mean([ir for e, ir in zip(E, Ir) if e > 0.95])
    Ir = [ir - base for ir in Ir]
    j = [i / area for i in Id]
    h2o2, n = [], []
    for i_d, i_r in zip(Id, Ir):
        ir_n = i_r / n_coll
        h2o2.append(200.0 * ir_n / (abs(i_d) + ir_n))
        n.append(4.0 * abs(i_d) / (abs(i_d) + ir_n))
    jlim = interp(0.20, E, j)
    window = [k for k, e in enumerate(E) if 0.20 <= e <= 0.60]
    res = {
        "E_onset": crossing(-0.1, E, j),
        "E_half": crossing(jlim / 2, E, j),
        "j_lim": jlim,
        "H2O2_0.4": interp(0.40, E, h2o2),
        "H2O2_0.6": interp(0.60, E, h2o2),
        "H2O2_mean": mean([h2o2[k] for k in window]),
        "n_mean": mean([n[k] for k in window]),
    }
    # kinetic current (Koutecky-Levich correction against the 0.20 V plateau), per area and per mass
    loading = MASS_MG / area  # mg/cm2
    for ek in (0.85, 0.80):
        jj = interp(ek, E, j)
        jk = jj * jlim / (jlim - jj)  # mA/cm2, negative = cathodic
        res[f"jk_{ek:.2f}"] = jk
        res[f"MA_{ek:.2f}"] = abs(jk) / loading  # mA/mg = A/g
    res["loading"] = loading
    return res


def fmt(r):
    return (f"onset {r['E_onset']:.3f} V | E1/2 {r['E_half']:.3f} V | j_lim(0.2 V) {r['j_lim']:.2f} mA/cm2 | "
            f"H2O2 @0.4 V {r['H2O2_0.4']:.2f} % | @0.6 V {r['H2O2_0.6']:.2f} % | mean 0.2-0.6 V {r['H2O2_mean']:.2f} % | "
            f"n {r['n_mean']:.3f}")


def main():
    print("Python", sys.version.split()[0], "| exports:", os.path.abspath(EXPORTS))

    print("\n== 0. What each export header says (instrument's own record)")
    keys = ("Acquisition started", "Started", "Reference electrode", "Electrode surface area",
            "Disk geometric area", "Working electrode", "Compensation", "iR compensation", "Rotator",
            "K1:", "K2:", "Ei (V)", "EL (V)", "dE/dt  ", "Current sign", "Characteristic mass",
            "Loaded Setting File", "Method file", "Gas:", "software")
    for run, fs in FILES.items():
        for kind in ("o2", "ring", "n2"):
            if kind not in fs:
                continue
            p = os.path.join(EXPORTS, fs[kind])
            print(f"-- run {run}, {fs[kind]}")
            for h in header_lines(p):
                if any(k in h for k in keys):
                    print("   ", h.strip().replace("\t", " "))

    print("\n== 1. Reproduce results_summary.csv with the script's hard-coded constants")
    print("   (AREA_CM2 = 0.247, N_COLL = 0.37, E_TO_RHE = 0.267 for BOTH runs)")
    orig = {r: analyse(r, 0.247, 0.37, 0.267) for r in ("A", "B")}
    for r in ("A", "B"):
        print(f"   run {r}: {fmt(orig[r])}")

    print("\n== 2. Each run with its own tip and reference (from the export headers + wiki/station logs)")
    print("   run A: RRDE-1 (0.247 cm2, N 0.372 measured 2026-03-12), RE-1 Ag/AgCl +0.267 V (2026-10-27)")
    print("   run B: RRDE-3 (0.196 cm2, N 0.249 measured 2025-11-04, ring re-polished 2026-09-22, N NOT re-measured;")
    print("          theory 0.256), SCE-3 +0.302 V (M.K., 2026-12-01, 0.1 M HClO4, H2/Pt)")
    corrA = analyse("A", 0.247, 0.37, 0.267)
    print(f"   run A (as before)                       : {fmt(corrA)}")
    print(f"   run A, RE-1 at +0.266 V (A.S. 11-18)    : {fmt(analyse('A', 0.247, 0.37, 0.266))}")
    for N in (0.249, 0.256):
        print(f"   run B, N={N}, +0.302 V                 : {fmt(analyse('B', 0.196, N, 0.302))}")
    print("   offset taken from the N2-background redox peak instead (section 5b: RE-1 + 0.033 V):")
    print(f"   run B, N=0.249, +0.300 V                 : {fmt(analyse('B', 0.196, 0.249, 0.300))}")
    print("   bracket on the SCE-3 offset (textbook SCE - Ag/AgCl(sat. KCl) = +0.044 V on top of RE-1's +0.267 V):")
    print(f"   run B, N=0.249, +0.311 V                 : {fmt(analyse('B', 0.196, 0.249, 0.311))}")

    print("\n== 3. Run B, one correction at a time (all other constants as in the original script)")
    for label, a, N, off in (("original constants      ", 0.247, 0.37, 0.267),
                             ("reference offset only   ", 0.247, 0.37, 0.302),
                             ("disk area only          ", 0.196, 0.37, 0.267),
                             ("collection eff. only    ", 0.247, 0.249, 0.267),
                             ("all three (N = 0.249)   ", 0.196, 0.249, 0.302)):
        print(f"   {label}: {fmt(analyse('B', a, N, off))}")
    print(f"   area ratio 0.196/0.247 = {0.196/0.247:.3f}; reported j_lim ratio B/A = {-4.48/-5.62:.3f}")
    print(f"   offset difference 0.302 - 0.267 = {0.302-0.267:.3f} V; reported E1/2 drop = 0.030 V")

    print("\n== 4. Peroxide in run B against the unknown N of RRDE-3 (area 0.196, offset 0.302)")
    for N in (0.20, 0.22, 0.24, 0.249, 0.256, 0.27):
        r = analyse("B", 0.196, N, 0.302)
        print(f"   N = {N:.3f}: H2O2 @0.4 V {r['H2O2_0.4']:.2f} %, mean 0.2-0.6 V {r['H2O2_mean']:.2f} %, n {r['n_mean']:.3f}")
    lo, hi = 0.05, 0.40  # bisection: N at which run B's mean H2O2 equals run A's
    target = corrA["H2O2_mean"]
    for _ in range(60):
        mid = 0.5 * (lo + hi)
        if analyse("B", 0.196, mid, 0.302)["H2O2_mean"] > target:
            lo = mid
        else:
            hi = mid
    print(f"   N that would make run B's mean H2O2 equal run A's {target:.2f} %: {0.5*(lo+hi):.3f}")

    print("\n== 5. Cross-checks that use no tip or reference constant")
    EA, IA, IrA, EnA, InA = load_raw("A")
    EB, IB, IrB, EnB, InB = load_raw("B")
    # 5a. N2 background in the double-layer region, by potential vs each run's own reference
    def dl(En, In, e_to_rhe, lo=0.75, hi=1.00):
        v = [i for e, i in zip(En, In) if lo <= e + e_to_rhe <= hi]
        return mean(v), len(v)
    mA, nA = dl(EnA, InA, 0.267)
    mB, nB = dl(EnB, InB, 0.302)
    print(f"   5a. N2 background, mean current 0.75-1.00 V RHE: run A {mA:.4f} mA ({nA} pts), run B {mB:.4f} mA ({nB} pts)")
    print(f"       ratio B/A = {mB/mA:.3f}; per cm2: A {mA/0.247:.3f}, B {mB/0.196:.3f} mA/cm2 (ratio {mB/0.196/(mA/0.247):.2f});"
          f" capacitance at 5 mV/s: A {abs(mA)/5e-3/MASS_MG:.0f} F/g, B {abs(mB)/5e-3/MASS_MG:.0f} F/g")

    # 5b. Redox peak in the N2 background (cathodic sweep): position on each run's own reference scale
    def peak(En, In, lo, hi):
        pts = [(e, i) for e, i in zip(En, In) if lo <= e <= hi]
        # linear baseline through the window ends, then the most cathodic point, refined by a parabola
        (e0, i0), (e1, i1) = pts[0], pts[-1]
        res = [(e, i - (i0 + (i1 - i0) * (e - e0) / (e1 - e0))) for e, i in pts]
        k = min(range(len(res)), key=lambda q: res[q][1])
        if 0 < k < len(res) - 1:
            (xa, ya), (xb, yb), (xc, yc) = res[k - 1], res[k], res[k + 1]
            den = (xa - xb) * (xa - xc) * (xb - xc)
            A_ = (xc * (yb - ya) + xb * (ya - yc) + xa * (yc - yb)) / den
            B_ = (xc * xc * (ya - yb) + xb * xb * (yc - ya) + xa * xa * (yb - yc)) / den
            return -B_ / (2 * A_), res[k][1]
        return res[k][0], res[k][1]
    for (lo, hi) in ((0.18, 0.48), (0.15, 0.50)):
        pA, hA = peak(EnA, InA, lo, hi)
        pB, hB = peak(EnB, InB, lo - 0.035, hi - 0.035)
        print(f"   5b. N2 background redox peak (window {lo:.2f}-{hi:.2f} V vs ref for A, shifted 35 mV for B):")
        print(f"       run A {pA:.3f} V vs RE-1 ({hA*1000:.1f} uA above baseline) -> {pA+0.267:.3f} V RHE with +0.267")
        print(f"       run B {pB:.3f} V vs SCE-3 ({hB*1000:.1f} uA)            -> {pB+0.302:.3f} V RHE with +0.302,"
              f" {pB+0.267:.3f} V 'RHE' with +0.267")
        print(f"       implied offset between the two references: {pA-pB:+.3f} V (cal values give +0.035 V)")

    # 5c. Plateau noise (station 1's rotator was found hunting +/-80 rpm on 12-09: was it already on 10-28?)
    def plateau_noise(E_ref, I, e_to_rhe, lo=0.05, hi=0.30):
        pts = [(e + e_to_rhe, i) for e, i in zip(E_ref, I) if lo <= e + e_to_rhe <= hi]
        xs, ys = [p[0] for p in pts], [p[1] for p in pts]
        mx, my = mean(xs), mean(ys)
        b = sum((x - mx) * (y - my) for x, y in pts) / sum((x - mx) ** 2 for x in xs)
        r = [y - (my + b * (x - mx)) for x, y in pts]
        sd = math.sqrt(sum(q * q for q in r) / (len(r) - 2))
        d = [r[q + 1] - r[q] for q in range(len(r) - 1)]
        return sd, abs(my), len(pts), max(abs(q) for q in r)
    for run, E_ref, I, off in (("A", EA, IA, 0.267), ("B", EB, IB, 0.302)):
        sd, m, npts, mx = plateau_noise(E_ref, I, off)
        print(f"   5c. run {run} O2 plateau 0.05-0.30 V RHE: residual sd {sd*1000:.1f} uA on {m:.3f} mA"
              f" ({100*sd/m:.2f} %), max {100*mx/m:.2f} %, {npts} pts."
              f" +/-80 rpm at 1600 would swing the plateau by about +/-{100*(math.sqrt(1680/1600)-1):.1f} %")

    # 5d. Kinetic current and mass activity (K-L corrected; thick-film caveats apply)
    corrB = analyse("B", 0.196, 0.249, 0.302)
    print("   5d. Kinetic current (Koutecky-Levich corrected), per area and per mass:")
    for r, lab in ((corrA, "A"), (corrB, "B")):
        print(f"       run {lab}: loading {r['loading']:.3f} mg/cm2 | jk(0.85 V) {r['jk_0.85']:.3f} mA/cm2,"
              f" {r['MA_0.85']:.2f} A/g | jk(0.80 V) {r['jk_0.80']:.2f} mA/cm2, {r['MA_0.80']:.2f} A/g")
    print(f"       ratio B/A: jk per area {corrB['jk_0.85']/corrA['jk_0.85']:.2f} (0.85 V), "
          f"{corrB['jk_0.80']/corrA['jk_0.80']:.2f} (0.80 V); per mass {corrB['MA_0.85']/corrA['MA_0.85']:.2f}, "
          f"{corrB['MA_0.80']/corrA['MA_0.80']:.2f}; loading ratio {corrB['loading']/corrA['loading']:.2f}")

    # 5e. Tafel slope from the K-L corrected kinetic current, 0.84-0.90 V RHE
    slopes = {}
    for run, area, N, off in (("A", 0.247, 0.37, 0.267), ("B", 0.196, 0.249, 0.302)):
        E_ref, Io2, Ir, En, In = load_raw(run)
        bg = [interp(e, En, In) for e in E_ref]
        Id = [a - b for a, b in zip(Io2, bg)]
        E = [e + off for e in E_ref]
        j = [i / area for i in Id]
        jl = interp(0.20, E, j)
        pts = []
        for e in (0.84, 0.85, 0.86, 0.87, 0.88, 0.89, 0.90):
            jj = interp(e, E, j)
            pts.append((e, math.log10(abs(jj * jl / (jl - jj)))))
        mx, my = mean([p[0] for p in pts]), mean([p[1] for p in pts])
        b = sum((x - mx) * (y - my) for x, y in pts) / sum((x - mx) ** 2 for x, _ in pts)
        slopes[run] = -1000.0 / b
        plateau = mean([i for e, i in zip(E, Id) if 0.05 <= e <= 0.30])
        print(f"   5e. run {run}: Tafel slope (jk, 0.84-0.90 V RHE) {slopes[run]:.0f} mV/dec;"
              f" background-subtracted plateau 0.05-0.30 V RHE {abs(plateau):.3f} mA")
    ratio = corrB["loading"] / corrA["loading"]
    for b in (60, round(slopes["A"])):
        print(f"       E1/2 gain expected from {100*(ratio-1):.0f} % more catalyst per area at {b} mV/dec:"
              f" {b*math.log10(ratio):.1f} mV (observed {1000*(corrB['E_half']-corrA['E_half']):+.0f} mV E1/2,"
              f" {1000*(corrB['E_onset']-corrA['E_onset']):+.0f} mV onset)")
    print(f"       per-mass gap B/A {corrB['MA_0.85']/corrA['MA_0.85']:.2f} expressed as potential at {slopes['A']:.0f} mV/dec:"
          f" {slopes['A']*math.log10(corrA['MA_0.85']/corrB['MA_0.85']):.1f} mV")
    print(f"       a 30 mV loss at {slopes['A']:.0f} mV/dec would mean kinetic current x{10**(-30/slopes['A']):.2f}"
          f" (a {100*(1-10**(-30/slopes['A'])):.0f} % loss)")
    print(f"       film-to-film scatter of 5-10 mV (typical for drop-cast films, not measured here) at {slopes['A']:.0f} mV/dec:"
          f" {100*(1-10**(-5/slopes['A'])):.1f}-{100*(1-10**(-10/slopes['A'])):.1f} % of the kinetic current")

    # 5f. Residual (uncompensated) iR at E1/2, from the headers' Ru and 85 % compensation
    for lab, ru, r, area in (("A", 24.6, corrA, 0.247), ("B", 27.1, corrB, 0.196)):
        i_half = abs(r["j_lim"]) / 2 * area  # mA
        print(f"   5f. run {lab}: Ru {ru} ohm, 15 % uncompensated, I at E1/2 {i_half:.3f} mA -> {0.15*ru*i_half:.1f} mV")

    print("\n== 6. Timing on each instrument's own clock (sweeps are 200 s at 5 mV/s)")
    from datetime import datetime as dt
    for lab, n2, o2 in (("A", dt(2026, 10, 28, 14, 31, 52), dt(2026, 10, 28, 15, 12, 4)),
                        ("B", dt(2026, 12, 15, 15, 58, 40), dt(2026, 12, 15, 16, 42, 7))):
        gap = ((o2 - n2).total_seconds() - 200) / 60
        print(f"   run {lab}: N2 sweep {n2.time()}, O2 sweep {o2.time()}; end of N2 sweep to start of O2 sweep {gap:.1f} min")
    print(f"   powder age at run A {(dt(2026,10,28)-dt(2026,10,20)).days} d, at run B {(dt(2026,12,15)-dt(2026,10,20)).days} d"
          f" (synthesis 2026-10-20)")
    print(f"   loading: 15 uL x 10.0 mg/mL = 0.150 mg -> {0.150/0.247:.3f} mg/cm2 on RRDE-1, {0.150/0.196:.3f} on RRDE-3;"
          f" 12 uL on RRDE-3 -> {0.120/0.196:.3f} mg/cm2")


if __name__ == "__main__":
    main()
