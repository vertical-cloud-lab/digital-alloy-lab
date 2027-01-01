"""Re-analysis of the FeNC-14 RRDE runs A (2026-10-28, station 1) and B (2026-12-15, station 2).

It imports fenc14_rrde/analysis/rrde_analysis.py by path and uses its readers and its analyse() pipeline
unchanged. Only the three constants that the original script fixes for every run are set per run: the disk
area, the collection efficiency N and the reference-to-RHE offset. The original main() is never called, so
fenc14_rrde/analysis/results_summary.csv is left alone.

Usage:  python -I rrde_reanalysis.py [path/to/rrde_analysis.py]
Writes results_corrected.csv next to this script and prints every check (saved as reanalysis_output.txt).
Standard library only, like the original.
"""
import csv
import importlib.util
import math
import os
import statistics as st
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "..", "fenc14_rrde", "analysis", "rrde_analysis.py")

sys.dont_write_bytecode = True  # leave no __pycache__ in the data folder
spec = importlib.util.spec_from_file_location("rrde_analysis", SRC)
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)
RUN_A, RUN_B = m.RUNS
EX = m.EXPORTS

# ---- per-run constants and where each comes from ----
# A: RRDE-1 on station 1 with RE-1 (Ag/AgCl, sat. KCl)
#    area  0.247 cm2: EC-Lab header "Electrode surface area : 0.247 cm2"; wiki RRDE-1 5.61 mm
#    N     0.37: the original script's value (wiki: 0.372 measured 2026-03-12, theory 0.371)
#    off   +0.267 V: notebook p. 42 and station 1 log, 2026-10-27 (A.S. got +0.266 on 2026-11-18)
# B: RRDE-3 on station 2 with SCE-3 (Hg/Hg2Cl2, sat. KCl)
#    area  0.196 cm2: BP-2 header "Disk geometric area: 0.196 cm2", "RRDE-3 ChangeDisk, GC insert 5.0 mm"
#    N     0.249 measured 2025-11-04 (theory 0.256), BEFORE the ring re-polish of 2026-09-22
#          (1, 0.3, 0.05 um; "N not re-measured yet"), so provisional
#    off   +0.302 V: station 2 log, SCE-3 vs RHE in 0.1 M HClO4 (H2/Pt), 2026-12-01
CONST = {
    "A": dict(area=0.247, N=0.37, off=0.267),
    "B": dict(area=0.196, N=0.249, off=0.302),
}
KEYS = ["E_onset_V_RHE(-0.1mA/cm2)", "E_half_V_RHE", "j_lim_0.2V_mA_cm2", "H2O2_pct_0.4V", "H2O2_pct_0.6V",
        "H2O2_pct_mean_0.2-0.6V", "n_mean_0.2-0.6V"]
MASS_MG = 0.150  # 15 uL of the 10.0 mg/mL ink on each disk (notebook p. 43 and p. 59)


def run_pipeline(run, area, N, off):
    m.AREA_CM2, m.N_COLL, m.E_TO_RHE = area, N, off
    return m.analyse(run)


def row(label, d):
    print(f"  {label:<50s}" + "".join(f"{d[k]:>9s}" for k in KEYS))


def header(title):
    print("\n" + title)
    print("  " + " " * 50 + "".join(f"{h:>9s}" for h in ["onset", "E1/2", "j_lim", "H2O2@.4", "H2O2@.6", "H2O2avg",
                                                           "n avg"]))


def raw(run):
    """Raw currents in mA (cathodic negative), E vs the run's own reference."""
    if run["fmt"] == "eclab":
        E, Io2 = m.read_eclab(os.path.join(EX, run["o2"]))
        _, Ir = m.read_eclab(os.path.join(EX, run["ring"]))
        En2, In2 = m.read_eclab(os.path.join(EX, run["n2"]))
    else:
        E, Io2, Ir = m.read_bp2(os.path.join(EX, run["o2"]))
        En2, In2, _ = m.read_bp2(os.path.join(EX, run["n2"]))
    return E, Io2, Ir, En2, In2


def net_disk(E, Io2, En2, In2):
    return [a - m.interp(e, En2, In2) for a, e in zip(Io2, E)]


def quad_resid(x, y):
    """Residuals of a least-squares quadratic fit."""
    s = [sum(xi ** k for xi in x) for k in range(5)]
    t = [sum((xi ** k) * yi for xi, yi in zip(x, y)) for k in range(3)]
    M = [[s[0], s[1], s[2], t[0]], [s[1], s[2], s[3], t[1]], [s[2], s[3], s[4], t[2]]]
    for i in range(3):
        p = M[i][i]
        M[i] = [v / p for v in M[i]]
        for k in range(3):
            if k != i:
                f = M[k][i]
                M[k] = [vk - f * vi for vk, vi in zip(M[k], M[i])]
    a, b, c = M[0][3], M[1][3], M[2][3]
    return [yi - (a + b * xi + c * xi * xi) for xi, yi in zip(x, y)]


def main():
    out_rows = []

    # 1. the reported numbers, reproduced
    header("1. As reported: both runs with RRDE-1's area and N and RE-1's offset (must match results_summary.csv)")
    rep = {}
    for r in (RUN_A, RUN_B):
        rep[r["run"]] = run_pipeline(r, 0.247, 0.37, 0.267)
        row(f"{r['run']} (0.247 cm2, N 0.37, +0.267 V)", rep[r["run"]])
    with open(os.path.join(os.path.dirname(SRC), "results_summary.csv"), newline="") as f:
        saved = {d["run"]: d for d in csv.DictReader(f)}
    same = all(rep[k][c].strip() == saved[k][c].strip() for k in rep for c in KEYS)
    print(f"  identical to results_summary.csv: {same}")

    # 2. each run with its own constants
    header("2. Each run with its own constants")
    cor = {}
    for r in (RUN_A, RUN_B):
        c = CONST[r["run"]]
        cor[r["run"]] = run_pipeline(r, **c)
        row(f"{r['run']} ({c['area']} cm2, N {c['N']}, +{c['off']} V)", cor[r["run"]])
        out_rows.append({**cor[r["run"]], "area_cm2": c["area"], "N": c["N"], "E_to_RHE_V": c["off"],
                         "loading_mg_cm2": round(MASS_MG / c["area"], 3)})
    bt = run_pipeline(RUN_B, 0.196, 0.256, 0.302)
    row("B with N = 0.256 (theory for RRDE-3)", bt)
    out_rows.append({**bt, "run": "B_Ntheory", "area_cm2": 0.196, "N": 0.256, "E_to_RHE_V": 0.302,
                     "loading_mg_cm2": round(MASS_MG / 0.196, 3)})

    # 3. which constant moves which number
    header("3. Run B, one constant at a time")
    row("area only (0.196)", run_pipeline(RUN_B, 0.196, 0.37, 0.267))
    row("offset only (+0.302)", run_pipeline(RUN_B, 0.247, 0.37, 0.302))
    row("N only (0.249)", run_pipeline(RUN_B, 0.247, 0.249, 0.267))
    print(f"  area ratio 0.196/0.247 = {0.196 / 0.247:.3f}; reported j_lim ratio B/A = "
          f"{float(rep['B']['j_lim_0.2V_mA_cm2']) / float(rep['A']['j_lim_0.2V_mA_cm2']):.3f}")
    print(f"  offset difference 0.302 - 0.267 = {1000 * (0.302 - 0.267):.0f} mV; reported E1/2 difference = "
          f"{1000 * (float(rep['A']['E_half_V_RHE']) - float(rep['B']['E_half_V_RHE'])):.0f} mV")

    # 4. sensitivity of run B to the uncertain constants
    header("4. Run B sensitivity (area 0.196 throughout)")
    for off in (0.292, 0.302, 0.305, 0.311):
        row(f"offset +{off:.3f} V, N 0.249", run_pipeline(RUN_B, 0.196, 0.249, off))
    print("  N that would make B's mean H2O2 (0.2-0.6 V) equal A's "
          f"({cor['A']['H2O2_pct_mean_0.2-0.6V']} %):")
    for N in (0.16, 0.17, 0.18, 0.20, 0.249):
        print(f"    N = {N:.3f}: {run_pipeline(RUN_B, 0.196, N, 0.302)['H2O2_pct_mean_0.2-0.6V']} %")

    EA, IA, IrA, EA2, IA2 = raw(RUN_A)
    EB, IB, IrB, EB2, IB2 = raw(RUN_B)
    oA, oB = CONST["A"]["off"], CONST["B"]["off"]

    # 5. the catalyst's own N2 background as a second check on the reference offset
    print("\n5. N2 backgrounds (total mA; both disks carry 0.150 mg, so capacitive currents compare directly)")
    grid = [k / 1000 for k in range(round((0.45 - oA) * 1000), round((0.75 - oA) * 1000) + 1)]  # A's vs-ref scale
    fits = sorted((sum((m.interp(e, EA2, IA2) - m.interp(e - s / 1000, EB2, IB2)) ** 2 for e in grid), s)
                  for s in range(0, 81))
    print(f"  whole-curve match over 0.45-0.75 V RHE: best shift of B against A = {fits[0][1]} mV "
          f"(next best {[f[1] for f in fits[1:5]]}); H2/Pt calibrations differ by {1000 * (oB - oA):.0f} mV")

    def n2_peak(E, I):
        # same vs-ref windows for both runs, no offset used: baseline 0.45-0.53 and 0.13-0.20 V vs ref
        bl = [(e, i) for e, i in zip(E, I) if 0.45 <= e <= 0.53 or 0.13 <= e <= 0.20]
        mx, my = st.mean(e for e, _ in bl), st.mean(i for _, i in bl)
        s = sum((e - mx) * (i - my) for e, i in bl) / sum((e - mx) ** 2 for e, _ in bl)
        ex = [(e, -(i - (my + s * (e - mx)))) for e, i in zip(E, I) if 0.20 < e < 0.45]
        k = max(range(len(ex)), key=lambda j: ex[j][1])
        (e0, y0), (e1, y1), (e2, y2) = ex[k - 1], ex[k], ex[k + 1]
        epk = e1 + (e1 - e0) * (y0 - y2) / (2 * (y0 - 2 * y1 + y2))
        q = sum(y for _, y in ex if y > 0)  # 1 s per point, so mA*s = mC
        return epk, y1, q

    pa, pb = n2_peak(EA2, IA2), n2_peak(EB2, IB2)
    print(f"  N2 redox peak: A {pa[0]:.4f} V vs RE-1, B {pb[0]:.4f} V vs SCE-3 -> {1000 * (pa[0] - pb[0]):.0f} mV apart; "
          f"on each run's own offset {pa[0] + oA:.3f} and {pb[0] + oB:.3f} V RHE")
    print(f"  peak height {1000 * pa[1]:.1f} vs {1000 * pb[1]:.1f} uA; peak charge {pa[2]:.3f} vs {pb[2]:.3f} mC")
    ratios = [m.interp(e - oB, EB2, IB2) / m.interp(e - oA, EA2, IA2) for e in
              [x / 100 for x in range(10, 106, 5)]]
    print(f"  B/A N2 current at the same true potential, 0.10-1.05 V RHE: {min(ratios):.2f} to {max(ratios):.2f}")

    # 6. mass activity (Koutecky-Levich), per mg, same mass on both disks
    print("\n6. Kinetic current per mg (K-L with each run's own plateau at 0.2 V RHE), 0.150 mg on each disk")
    ErA = [e + oA for e in EA]
    InA = net_disk(EA, IA, EA2, IA2)
    IlA = m.interp(0.20, ErA, InA)
    ikA = {e: m.interp(e, ErA, InA) * IlA / (IlA - m.interp(e, ErA, InA)) for e in (0.90, 0.85, 0.80)}
    tafel = 1000 * 0.10 / math.log10(ikA[0.80] / ikA[0.90])
    print(f"  run A Tafel slope 0.80-0.90 V: {tafel:.0f} mV/dec")
    for off in (0.302, 0.305):
        ErB = [e + off for e in EB]
        InB = net_disk(EB, IB, EB2, IB2)
        IlB = m.interp(0.20, ErB, InB)
        cells = []
        for e in (0.90, 0.85, 0.80):
            ikB = m.interp(e, ErB, InB) * IlB / (IlB - m.interp(e, ErB, InB))
            r = ikB / ikA[e]
            cells.append(f"{e:.2f} V: A {abs(ikA[e]) / MASS_MG:.2f}, B {abs(ikB) / MASS_MG:.2f} A/g "
                         f"(B/A {r:.2f}, {tafel * math.log10(r):+.1f} mV)")
        print(f"  B offset +{off:.3f}: plateau A {IlA / 0.247:.2f}, B {IlB / 0.196:.2f} mA/cm2")
        for c in cells:
            print("     " + c)

    # 7. plateau noise: was the station 1 rotator already hunting on 10-28?
    print("\n7. Plateau flatness, 0.06-0.35 V RHE (residual SD of a quadratic fit)")
    for lab, E, Io2, En2, In2, Ir, off in (("A", EA, IA, EA2, IA2, IrA, oA), ("B", EB, IB, EB2, IB2, IrB, oB)):
        Er = [e + off for e in E]
        Id = net_disk(E, Io2, En2, In2)
        idx = [k for k, e in enumerate(Er) if 0.06 <= e <= 0.35]
        x = [Er[k] for k in idx]
        rd = quad_resid(x, [Id[k] for k in idx])
        rr = quad_resid(x, [Ir[k] for k in idx])
        mid = abs(st.mean(Id[k] for k in idx))
        print(f"  {lab}: disk {1000 * st.pstdev(rd):.2f} uA ({100 * st.pstdev(rd) / mid:.2f} % of {mid:.3f} mA); "
              f"ring {1e6 * st.pstdev(rr):.0f} nA")
    print("  (+/-80 rpm at 1600 rpm would move a Levich plateau by about +/-2.5 %)")

    # 8. peroxide profile on the true RHE scale
    print("\n8. Ring/disk current ratio and H2O2 on each run's own scale (B with N 0.249)")
    prof = {}
    for lab, E, Io2, En2, In2, Ir, off, N in (("A", EA, IA, EA2, IA2, IrA, oA, CONST["A"]["N"]),
                                              ("B", EB, IB, EB2, IB2, IrB, oB, CONST["B"]["N"])):
        Er = [e + off for e in E]
        Id = net_disk(E, Io2, En2, In2)
        base = st.mean(ir for e, ir in zip(Er, Ir) if e > 0.95)
        Irc = [ir - base for ir in Ir]
        prof[lab] = (Er, [irc / abs(i) if abs(i) > 0.05 else float("nan") for i, irc in zip(Id, Irc)],
                     [200 * (irc / N) / (abs(i) + irc / N) for i, irc in zip(Id, Irc)])
    print("   E_RHE  ring/disk B/A   H2O2 A %   H2O2 B %")
    for e in (0.70, 0.60, 0.50, 0.40, 0.30, 0.20, 0.10):
        (Ea, ra, ha), (Eb, rb, hb) = prof["A"], prof["B"]
        print(f"   {e:.2f}      {m.interp(e, Eb, rb) / m.interp(e, Ea, ra):.2f}         "
              f"{m.interp(e, Ea, ha):.2f}       {m.interp(e, Eb, hb):.2f}")

    out = os.path.join(HERE, "results_corrected.csv")
    with open(out, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(out_rows[0]))
        w.writeheader()
        w.writerows(out_rows)
    print(f"\nwrote {out}")


if __name__ == "__main__":
    main()
