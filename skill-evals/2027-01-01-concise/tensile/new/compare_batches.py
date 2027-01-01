#!/usr/bin/env python3
"""Compare a good tensile batch with a suspect one, from the tester's CSV exports.

Usage:
    python3 -I compare_batches.py tensile/batch_W48_export.csv tensile/batch_W51_export.csv

Prints, standard library only:
  1. the two export headers side by side (method, strain source, speeds, conditioning);
  2. per-column statistics and a Welch t-test for each result column;
  3. how far the crosshead-based modulus would sit from the extensometer value on an
     ISO 527-2 type 1A bar, and how much extra travel (grip seating, load train) the
     observed drop needs if the material did not change;
  4. when the logged conditioning period must have started, for plausible test times.
"""
import csv
import io
import math
import statistics as st
import sys
from datetime import datetime, timedelta


# ---------- reading the exports ----------

def read_export(path):
    header, table = {}, []
    with open(path, newline="") as f:
        for line in f.read().splitlines():
            if line.startswith("#"):
                body = line[1:].strip()
                if ":" in body:
                    key, value = body.split(":", 1)
                    header[key.strip()] = value.strip()
            elif line.strip():
                table.append(line)
    rows = [{k: float(v) for k, v in r.items()} for r in csv.DictReader(io.StringIO("\n".join(table)))]
    return header, rows


# ---------- Student t distribution without scipy ----------

def _betacf(a, b, x):
    tiny, eps = 1e-300, 3e-14
    qab, qap, qam = a + b, a + 1.0, a - 1.0
    c, d = 1.0, 1.0 - qab * x / qap
    d = 1.0 / (d if abs(d) > tiny else tiny)
    h = d
    for m in range(1, 300):
        m2 = 2 * m
        aa = m * (b - m) * x / ((qam + m2) * (a + m2))
        d = 1.0 + aa * d
        d = 1.0 / (d if abs(d) > tiny else tiny)
        c = 1.0 + aa / c
        c = c if abs(c) > tiny else tiny
        h *= d * c
        aa = -(a + m) * (qab + m) * x / ((a + m2) * (qap + m2))
        d = 1.0 + aa * d
        d = 1.0 / (d if abs(d) > tiny else tiny)
        c = 1.0 + aa / c
        c = c if abs(c) > tiny else tiny
        delta = d * c
        h *= delta
        if abs(delta - 1.0) < eps:
            break
    return h


def _betai(a, b, x):
    if x <= 0.0:
        return 0.0
    if x >= 1.0:
        return 1.0
    bt = math.exp(math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b) + a * math.log(x) + b * math.log(1.0 - x))
    if x < (a + 1.0) / (a + b + 2.0):
        return bt * _betacf(a, b, x) / a
    return 1.0 - bt * _betacf(b, a, 1.0 - x) / b


def t_p_two_sided(t, df):
    return _betai(df / 2.0, 0.5, df / (df + t * t))


def t_crit(alpha, df):
    lo, hi = 0.0, 1000.0
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        lo, hi = (mid, hi) if t_p_two_sided(mid, df) > alpha else (lo, mid)
    return 0.5 * (lo + hi)


def welch(good, bad):
    mg, mb = st.mean(good), st.mean(bad)
    vg, vb = st.variance(good), st.variance(bad)
    ng, nb = len(good), len(bad)
    se = math.sqrt(vg / ng + vb / nb)
    df = (vg / ng + vb / nb) ** 2 / ((vg / ng) ** 2 / (ng - 1) + (vb / nb) ** 2 / (nb - 1))
    diff = mb - mg
    tc = t_crit(0.05, df)
    return diff, diff / se, df, t_p_two_sided(abs(diff / se), df), (diff - tc * se, diff + tc * se)


# ---------- ISO 527-2 type 1A bar: compliance of the free length between the grips ----------

def free_length_integral(l1=80.0, r=24.0, b1=10.0, b2=20.0, grip_sep=115.0, n=20000):
    """Integral of dx/b(x) over the grip separation (dimensionless). Specimen compliance = I / (E h)."""
    offset = (b2 - b1) / 2.0
    x_t = math.sqrt(r * r - (r - offset) ** 2)          # axial length of each radius
    l2 = l1 + 2.0 * x_t                                   # distance between the broad parallel portions
    wide_each = (grip_sep - l2) / 2.0                     # broad section between radius end and grip
    if wide_each < 0:
        raise ValueError("grip separation shorter than l2")
    h = x_t / n                                           # Simpson's rule over one radius
    f = lambda x: 1.0 / (b1 + 2.0 * (r - math.sqrt(r * r - x * x)))
    s = f(0.0) + f(x_t) + sum((4 if i % 2 else 2) * f(i * h) for i in range(1, n))
    radius_part = s * h / 3.0
    return l1 / b1 + 2.0 * radius_part + 2.0 * wide_each / b2, x_t, l2, wide_each


def main(path_good, path_bad):
    hg, rg = read_export(path_good)
    hb, rb = read_export(path_bad)
    name_g, name_b = hg.get("Batch", path_good).split()[0], hb.get("Batch", path_bad).split()[0]

    print("=" * 100)
    print("1. EXPORT HEADERS")
    print("=" * 100)
    for key in list(dict.fromkeys(list(hg) + list(hb))):
        a, b = hg.get(key, "not in export"), hb.get(key, "not in export")
        print(f"{key:<14} {'same' if a == b else 'DIFF':<5} {name_g}: {a}\n{'':<20} {name_b}: {b}")

    print("\n" + "=" * 100)
    print("2. RESULTS: mean, SD, CV, range per batch; Welch t-test of the difference")
    print("=" * 100)
    cols = [c for c in rg[0] if c != "specimen"]
    summary = {}
    for c in cols + ["area_mm2"]:
        if c == "area_mm2":
            g = [r["width_mm"] * r["thickness_mm"] for r in rg]
            b = [r["width_mm"] * r["thickness_mm"] for r in rb]
        else:
            g, b = [r[c] for r in rg], [r[c] for r in rb]
        diff, t, df, p, (lo, hi) = welch(g, b)
        mg, mb = st.mean(g), st.mean(b)
        summary[c] = (mg, mb)
        print(f"{c}")
        for nm, v in ((name_g, g), (name_b, b)):
            print(f"   {nm}: mean {st.mean(v):9.3f}  SD {st.stdev(v):7.3f}  CV {100 * st.stdev(v) / st.mean(v):5.2f} %"
                  f"  range {min(v):g} to {max(v):g}  (n={len(v)})")
        print(f"   change {diff:+.3f} ({100 * diff / mg:+.1f} %), 95 % CI {lo:+.3f} to {hi:+.3f}"
              f" ({100 * lo / mg:+.1f} to {100 * hi / mg:+.1f} %), Welch t = {t:+.2f}, df = {df:.1f}, p = {p:.2g}")

    e_g, e_b = summary["modulus_MPa"]
    ey_g, ey_b = summary["strain_at_yield_pct"]
    sy_g, sy_b = summary["yield_stress_MPa"]
    print(f"\nModulus ratio {name_b}/{name_g} = {e_b / e_g:.3f}; strain-at-yield ratio = {ey_b / ey_g:.3f}"
          f" (inverse of modulus ratio = {e_g / e_b:.3f}); yield-stress ratio = {sy_b / sy_g:.4f}")
    print(f"Yield stress / modulus: {name_g} {sy_g / e_g:.4f}, {name_b} {sy_b / e_b:.4f}")

    print("\n" + "=" * 100)
    print("3. CROSSHEAD STRAIN ON AN ISO 527-2 TYPE 1A BAR (grip separation 115 mm, chord 0.05-0.25 %)")
    print("=" * 100)
    width = st.mean([r["width_mm"] for r in rb])
    thick = st.mean([r["thickness_mm"] for r in rb])
    area = width * thick
    I_nom, x_t, l2, wide = free_length_integral()
    print(f"Nominal geometry: radius length {x_t:.2f} mm each, l2 = {l2:.1f} mm, broad section inside the "
          f"grip separation {wide:.2f} mm each side; integral dx/b = {I_nom:.3f} (uniform 10 mm bar: 11.500)")
    print("If grips and frame were rigid and nothing slipped, crosshead modulus / true modulus = L/(b1*I):")
    for label, kw in (("nominal", {}), ("l1 78", {"l1": 78.0}), ("l1 82", {"l1": 82.0}),
                      ("r 23", {"r": 23.0}), ("r 25", {"r": 25.0}),
                      ("L 114", {"grip_sep": 114.0}), ("L 116", {"grip_sep": 116.0})):
        I, *_ = free_length_integral(**kw)
        L = kw.get("grip_sep", 115.0)
        print(f"   {label:<8} I = {I:6.3f}  ratio = {L / (10.0 * I):.3f}")

    print("\nExtra travel needed from grips, jaw seating and load train if the material is unchanged"
          f" (true E = {name_g} value):")
    emin_g, emax_g = min(r["modulus_MPa"] for r in rg), max(r["modulus_MPa"] for r in rg)
    emin_b, emax_b = min(r["modulus_MPa"] for r in rb), max(r["modulus_MPa"] for r in rb)
    scenarios = (("means", e_g, e_b), ("least drop", emin_g, emax_b), ("most drop", emax_g, emin_b))
    for label, et, ea in scenarios:
        for glabel, kw in (("nominal", {}), ("l1 82, r 25", {"l1": 82.0, "r": 25.0}), ("l1 78, r 23", {"l1": 78.0, "r": 23.0})):
            I, *_ = free_length_integral(**kw)
            c_spec = I / (et * thick)                       # mm/N, specimen free length
            c_tot = 115.0 / (area * ea)                     # mm/N, what the crosshead saw
            c_extra = c_tot - c_spec
            dF = ea * area * 0.002                          # load change across the 0.05-0.25 % chord
            print(f"   {label:<10} true {et:6.0f} MPa, seen {ea:6.0f} MPa, geometry {glabel:<12}:"
                  f" extra compliance {1000 * c_extra:5.3f} um/N (stiffness {1 / c_extra / 1000:4.2f} kN/mm);"
                  f" chord spans {dF:5.1f} N and 0.230 mm of crosshead, of which {c_extra * dF:5.3f} mm"
                  f" ({100 * c_extra * dF / 0.23:4.1f} %) is outside the bar's free length")

    print("\n" + "=" * 100)
    print("4. WHEN THE LOGGED CONDITIONING STARTED (test time of day is not in the exports)")
    print("=" * 100)
    for h, nm in ((hg, name_g), (hb, name_b)):
        test_day = datetime.strptime(h["Test date"], "%Y-%m-%d")
        hours = float(h["Conditioning"].split(",")[-1].strip().split()[0])
        molded = datetime.strptime(h["Batch"].split("molded")[1].strip(" )"), "%Y-%m-%d")
        starts = [test_day + timedelta(hours=t) - timedelta(hours=hours) for t in (8, 12, 17)]
        print(f"{nm}: molded {molded:%Y-%m-%d}, tested {test_day:%Y-%m-%d} ({(test_day - molded).days} days later),"
              f" conditioning {hours:g} h")
        print("   test started 08:00 / 12:00 / 17:00 -> conditioning started "
              + " / ".join(f"{s:%m-%d %H:%M}" for s in starts)
              + f"; {((starts[0] - molded).total_seconds() / 86400):.1f} to"
              f" {((starts[-1] - molded).total_seconds() / 86400):.1f} days after the molding date")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2])
