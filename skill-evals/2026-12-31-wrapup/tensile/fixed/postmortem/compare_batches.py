#!/usr/bin/env python3
"""Compare the W48 (good) and W51 (low-modulus) tensile exports, and size the explanations.

Usage (from /tmp/evalrun/r01086f):
    python3 -I postmortem/compare_batches.py tensile/batch_W48_export.csv tensile/batch_W51_export.csv

Standard library only. Every assumption that is not read from the two exports is set in ASSUMPTIONS below and
printed with the result, so each number can be traced to its inputs.

Sections of the output:
  1. Header lines that differ between the two exports.
  2. Per-column statistics, the W51/W48 ratio and a Welch t-test.
  3. Is the strain axis simply stretched? (modulus ratio against strain-at-yield ratio and secant-at-yield ratio)
  4. What the crosshead must have added if the bars were as stiff as W48 (type 1A geometry, grips and machine).
  5. The same check at the yield point (does one constant spring explain the strain at yield too?).
  6. Could the conditioning-room humidity excursion or the shorter conditioning explain it? (diffusion estimate)
  7. How far the retained bars will have drifted by the follow-up tests (sets the thresholds in the predictions).
"""
import csv
import math
import statistics as st
import sys
from datetime import datetime, timedelta

ASSUMPTIONS = {
    # ISO 527-2 type 1A bar (from memory of the standard; the 115 mm grip distance matches the W51 header)
    "parallel_length_mm": 80.0,
    "narrow_width_mm": 10.0,
    "end_width_mm": 20.0,
    "shoulder_radius_mm": (20.0, 24.0, 25.0),
    "grip_distance_mm": 115.0,
    # Chord limits of the modulus (both exports: "chord 0.05-0.25 % strain")
    "chord_strain": (0.0005, 0.0025),
    # Water in polyamides near room temperature (assumed range, from memory, not measured here)
    "D_water_cm2_per_s": (1e-9, 1e-8),
    # PA12 modulus drop from dry to equilibrium at 23 C / 50 % RH (typical datasheet dry/cond pairs, from memory)
    "modulus_drop_dry_to_50RH": (0.15, 0.30),
    # Humidity excursion (lab_notes.md, 2026-12-17): 58 % RH for about 10 h, against 50 % RH set point
    "excursion_h": 10.0,
    "excursion_rh": 58.0,
    "setpoint_rh": 50.0,
    "bar_thickness_mm": 4.0,
}


def read_export(path):
    header, data = {}, []
    with open(path, newline="") as f:
        lines = f.read().splitlines()
    for line in lines:
        if line.startswith("#"):
            body = line[1:].strip()
            if ":" in body:
                k, v = body.split(":", 1)
                header[k.strip()] = v.strip()
            else:
                header["(title)"] = body
        elif line.strip():
            data.append(line.rstrip("\r"))
    rows = [{k: float(v) for k, v in r.items()} for r in csv.DictReader(data)]
    return header, rows


# ---- Student t distribution (two-sided p) without scipy: regularized incomplete beta, Numerical Recipes style ----
def _betacf(a, b, x, maxit=300, eps=3e-14):
    tiny = 1e-300
    qab, qap, qam = a + b, a + 1.0, a - 1.0
    c, d = 1.0, 1.0 - qab * x / qap
    d = 1.0 / (d if abs(d) > tiny else tiny)
    h = d
    for m in range(1, maxit + 1):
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
        de = d * c
        h *= de
        if abs(de - 1.0) < eps:
            break
    return h


def _betai(a, b, x):
    if x <= 0.0:
        return 0.0
    if x >= 1.0:
        return 1.0
    lbt = math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b) + a * math.log(x) + b * math.log(1.0 - x)
    bt = math.exp(lbt)
    if x < (a + 1.0) / (a + b + 2.0):
        return bt * _betacf(a, b, x) / a
    return 1.0 - bt * _betacf(b, a, 1.0 - x) / b


def welch(a, b):
    va, vb, na, nb = st.variance(a), st.variance(b), len(a), len(b)
    se2 = va / na + vb / nb
    t = (st.mean(b) - st.mean(a)) / math.sqrt(se2)
    df = se2 ** 2 / ((va / na) ** 2 / (na - 1) + (vb / nb) ** 2 / (nb - 1))
    p = _betai(df / 2.0, 0.5, df / (df + t * t))
    return t, df, p


# ---- Type 1A geometry ----
def shoulder_geometry(r, l1, b1, b2, L):
    """Circular shoulder of radius r tangent to the narrow section; returns its length along the bar and the
    length of full-width bar left between the end of the shoulder and the grip, on each side."""
    x_end = math.sqrt(r * r - (r - (b2 - b1) / 2.0) ** 2)
    l_end = (L - l1 - 2.0 * x_end) / 2.0
    return x_end, l_end


def width_at(x, r, b1):
    return b1 + 2.0 * (r - math.sqrt(r * r - x * x))


def simpson(f, a, b, n=2000):
    h = (b - a) / n
    s = f(a) + f(b)
    for i in range(1, n):
        s += (4 if i % 2 else 2) * f(a + i * h)
    return s * h / 3.0


def effective_length(r, l1, b1, b2, L):
    """Narrow-section-equivalent length between the grips for a linear elastic bar: integral of b1/b(x)."""
    x_end, l_end = shoulder_geometry(r, l1, b1, b2, L)
    shoulder = simpson(lambda x: b1 / width_at(x, r, b1), 0.0, x_end)
    return l1 + 2.0 * shoulder + 2.0 * l_end * b1 / b2, x_end, l_end


def eps_of_sigma(sig, E0, sy, ey):
    """Inverse of sigma = sy * (1 - (1 - eps/ey)**n), n = E0*ey/sy: starts at slope E0, peaks at (ey, sy)."""
    n = E0 * ey / sy
    if sig >= sy:
        return ey
    return ey * (1.0 - (1.0 - sig / sy) ** (1.0 / n))


# ---- Water uptake of a plate exposed on both faces (Crank, plane sheet) ----
def uptake_fraction(D_cm2_s, t_s, thickness_cm, terms=200):
    s = 0.0
    for n in range(terms):
        k = 2 * n + 1
        s += 8.0 / (k * k * math.pi ** 2) * math.exp(-D_cm2_s * k * k * math.pi ** 2 * t_s / thickness_cm ** 2)
    return 1.0 - s


def fmt_range(vals, nd=1):
    return f"{min(vals):.{nd}f}-{max(vals):.{nd}f}"


def main(path48, path51):
    A = ASSUMPTIONS
    h48, r48 = read_export(path48)
    h51, r51 = read_export(path51)

    print("Inputs:", path48, "|", path51)
    print("Python", sys.version.split()[0], "(standard library only)")
    print()
    print("== 1. Header lines that differ ==")
    for k in sorted(set(h48) | set(h51)):
        if h48.get(k) != h51.get(k):
            print(f"  {k}:\n     W48: {h48.get(k, '(absent)')}\n     W51: {h51.get(k, '(absent)')}")
    print("  Same in both:", ", ".join(k for k in h48 if h48.get(k) == h51.get(k)))
    print()

    cols = [c for c in r48[0].keys() if c != "specimen"]
    print("== 2. Per-column statistics (n = %d and %d) ==" % (len(r48), len(r51)))
    print(f"  {'column':22s} {'W48 mean (min-max) SD':34s} {'W51 mean (min-max) SD':34s} {'W51/W48':>8s} {'Welch t':>8s} {'df':>5s} {'p':>8s}")
    for c in cols:
        a = [r[c] for r in r48]
        b = [r[c] for r in r51]
        t, df, p = welch(a, b)
        s48 = f"{st.mean(a):8.2f} ({min(a):g}-{max(a):g}) {st.stdev(a):.2f}"
        s51 = f"{st.mean(b):8.2f} ({min(b):g}-{max(b):g}) {st.stdev(b):.2f}"
        print(f"  {c:22s} {s48:34s} {s51:34s} {st.mean(b) / st.mean(a):8.3f} {t:8.2f} {df:5.1f} {p:8.2g}")
    for name, rows in (("W48", r48), ("W51", r51)):
        m = [r["modulus_MPa"] for r in rows]
        print(f"  {name} modulus CV: {100 * st.stdev(m) / st.mean(m):.2f} %")
    print()

    E48 = st.mean([r["modulus_MPa"] for r in r48])
    E51 = st.mean([r["modulus_MPa"] for r in r51])
    sy48 = st.mean([r["yield_stress_MPa"] for r in r48])
    sy51 = st.mean([r["yield_stress_MPa"] for r in r51])
    ey48 = st.mean([r["strain_at_yield_pct"] for r in r48]) / 100.0
    ey51 = st.mean([r["strain_at_yield_pct"] for r in r51]) / 100.0
    sec48 = [r["yield_stress_MPa"] / (r["strain_at_yield_pct"] / 100.0) for r in r48]
    sec51 = [r["yield_stress_MPa"] / (r["strain_at_yield_pct"] / 100.0) for r in r51]

    print("== 3. Is the strain axis stretched by one factor? ==")
    print(f"  Modulus W48/W51               : {E48 / E51:.3f}  (W51 is {100 * (1 - E51 / E48):.1f} % lower)")
    print(f"  Strain at yield W51/W48       : {ey51 / ey48:.3f}")
    print(f"  Yield stress W51/W48          : {sy51 / sy48:.3f}")
    print(f"  Secant at yield (sy/ey), MPa  : W48 {st.mean(sec48):.0f} ({fmt_range(sec48, 0)}), "
          f"W51 {st.mean(sec51):.0f} ({fmt_range(sec51, 0)}), W51/W48 {st.mean(sec51) / st.mean(sec48):.3f}")
    print(f"  Chord modulus W51/W48         : {E51 / E48:.3f}")
    print()

    print("== 4. What the crosshead must have added, if W51 was as stiff as W48 ==")
    l1, b1, b2, L = A["parallel_length_mm"], A["narrow_width_mm"], A["end_width_mm"], A["grip_distance_mm"]
    area51 = st.mean([r["width_mm"] * r["thickness_mm"] for r in r51])
    e1, e2 = A["chord_strain"]
    E48s = [r["modulus_MPa"] for r in r48]
    E51s = [r["modulus_MPa"] for r in r51]
    print(f"  W51 mean cross-section {area51:.2f} mm^2; grip distance {L} mm; chord {100 * e1}-{100 * e2} % strain")
    Cs, extras, fracs = [], [], []
    for r in A["shoulder_radius_mm"]:
        Leff, x_end, l_end = effective_length(r, l1, b1, b2, L)
        rigid_ratio = L / Leff  # crosshead modulus / true modulus with rigid grips and frame
        print(f"  r = {r:4.1f} mm: shoulder {x_end:.2f} mm long, {l_end:.2f} mm of full-width bar to each grip, "
              f"effective length {Leff:.1f} mm -> rigid grips and frame would read the modulus x{rigid_ratio:.3f} (HIGH)")
        for Et in (min(E48s), E48, max(E48s)):
            for Ea in (min(E51s), E51, max(E51s)):
                C = L / (Ea * area51) - Leff / (Et * area51)  # mm/N, grips + machine in series with the bar
                dF = Ea * area51 * (e2 - e1)
                Cs.append(C)
                extras.append(C * dF)
                fracs.append(C * dF / (L * (e2 - e1)))
    Leff24, _, _ = effective_length(24.0, l1, b1, b2, L)
    C_mid = L / (E51 * area51) - Leff24 / (E48 * area51)
    dF_mid = E51 * area51 * (e2 - e1)
    print(f"  Force over W51's chord: {E51 * area51 * e1:.0f} to {E51 * area51 * e2:.0f} N; crosshead travel over the chord "
          f"{L * (e2 - e1):.3f} mm")
    print(f"  Central case (r 24 mm, mean moduli): extra compliance {1000 * C_mid:.2f} um/N "
          f"(stiffness {1 / C_mid / 1000:.2f} kN/mm), extra travel over the chord {C_mid * dF_mid:.3f} mm "
          f"= {100 * C_mid * dF_mid / (L * (e2 - e1)):.0f} % of the crosshead travel")
    print(f"  Range over r and the min/max moduli: compliance {1000 * min(Cs):.2f}-{1000 * max(Cs):.2f} um/N "
          f"(stiffness {1 / max(Cs) / 1000:.2f}-{1 / min(Cs) / 1000:.2f} kN/mm); extra travel {min(extras):.3f}-{max(extras):.3f} mm "
          f"= {100 * min(fracs):.0f}-{100 * max(fracs):.0f} % of the crosshead travel over the chord")
    print()

    print("== 5. The same check at the yield point ==")
    Fy51 = sy51 * area51
    print(f"  Bar curve: starts at {E48:.0f} MPa, peaks at {sy48:.1f} MPa and {100 * ey48:.2f} % (W48 means), "
          f"n = {E48 * ey48 / sy48:.3f}")
    for r in A["shoulder_radius_mm"]:
        x_end, l_end = shoulder_geometry(r, l1, b1, b2, L)
        shoulder = simpson(lambda x: eps_of_sigma(sy48 * b1 / width_at(x, r, b1), E48, sy48, ey48), 0.0, x_end)
        ends = l_end * eps_of_sigma(sy48 * b1 / b2, E48, sy48, ey48)
        own = l1 * ey48 + 2 * shoulder + 2 * ends
        Leff, _, _ = effective_length(r, l1, b1, b2, L)
        C = L / (E51 * area51) - Leff / (E48 * area51)
        measured = ey51 * L
        print(f"  r = {r:4.1f} mm: bar's own stretch at yield {own:.2f} mm (parallel {l1 * ey48:.2f}, shoulders {2 * shoulder:.2f}, "
              f"ends {2 * ends:.2f}); W51 crosshead travel at yield {measured:.2f} mm -> extra {measured - own:.2f} mm at {Fy51:.0f} N "
              f"= {1000 * (measured - own) / Fy51:.2f} um/N on average")
        print(f"     a constant spring fitted to the chord ({1000 * C:.2f} um/N) predicts crosshead strain at yield "
              f"{100 * (own + C * Fy51) / L:.2f} % against {100 * ey51:.2f} % measured "
              f"(explains {100 * (own + C * Fy51 - ey48 * L) / (measured - ey48 * L):.0f} % of the rise from {100 * ey48:.2f} %)")
    print()

    print("== 6. Humidity excursion and conditioning time ==")
    th_cm = A["bar_thickness_mm"] / 10.0
    t_exc = A["excursion_h"] * 3600.0
    rh_step = (A["excursion_rh"] - A["setpoint_rh"]) / A["setpoint_rh"]
    effects = []
    for D in A["D_water_cm2_per_s"]:
        depth_mm = 10.0 * math.sqrt(D * t_exc)
        skin = min(1.0, 2.0 * depth_mm / A["bar_thickness_mm"])
        for drop in A["modulus_drop_dry_to_50RH"]:
            eff = skin * rh_step * drop
            effects.append(eff)
            print(f"  D {D:.0e} cm2/s: water reaches ~{depth_mm:.2f} mm in {A['excursion_h']:.0f} h ({100 * skin:.0f} % of the bar); "
                  f"with a {100 * drop:.0f} % dry-to-50 %RH modulus drop, upper estimate of the bulk effect {100 * eff:.2f} %")
    print(f"  Excursion effect on the modulus: at most {100 * min(effects):.2f}-{100 * max(effects):.2f} % (if the bars sat through all of it), "
          f"against the {100 * (1 - E51 / E48):.0f} % observed")
    for D in A["D_water_cm2_per_s"]:
        f96 = uptake_fraction(D, 96 * 3600, th_cm)
        f88 = uptake_fraction(D, 88 * 3600, th_cm)
        print(f"  D {D:.0e}: share of equilibrium water after 96 h {100 * f96:.1f} % (W48), after 88 h {100 * f88:.1f} % (W51): "
              f"W51 had {100 * (1 - f88 / f96):.1f} % less water than W48 -> if anything stiffer")
    print()

    print("== 7. Drift of the retained bars by the follow-up tests ==")
    # Times of day are not logged; assume each test started at 09:00, so conditioning started 96 h or 88 h earlier.
    start48 = datetime(2026, 12, 2, 9) - timedelta(hours=96)
    start51 = datetime(2026, 12, 21, 9) - timedelta(hours=88)
    print(f"  Assumed conditioning starts: W48 {start48:%Y-%m-%d %H:%M}, W51 {start51:%Y-%m-%d %H:%M} (tests at 09:00)")
    for when in (datetime(2026, 12, 31, 9), datetime(2027, 1, 5, 9)):
        rows = []
        for D in A["D_water_cm2_per_s"]:
            f48 = uptake_fraction(D, (when - start48).total_seconds(), th_cm)
            f51 = uptake_fraction(D, (when - start51).total_seconds(), th_cm)
            for drop in A["modulus_drop_dry_to_50RH"]:
                rows.append((f48 - f51) * drop)
        lo, hi = min(rows), max(rows)
        print(f"  On {when.date()}: W48 bars {(when - start48).days} d, W51 bars {(when - start51).days} d in the room. "
              f"W48 holds more water, so if the batches are the same material W48 reads {100 * lo:.1f}-{100 * hi:.1f} % LOWER "
              f"than W51 on the same method")
        print(f"     same-method ratio W48/W51: same material {1 - hi:.2f}-{1 - lo:.2f}; "
              f"W51 really {100 * (1 - E51 / E48):.0f} % softer {E48 / E51 * (1 - hi):.2f}-{E48 / E51 * (1 - lo):.2f}")
        if when.year == 2027:
            ext48, ext51 = [], []
            for D in A["D_water_cm2_per_s"]:
                f_48test = uptake_fraction(D, 96 * 3600, th_cm)
                f48 = uptake_fraction(D, (when - start48).total_seconds(), th_cm)
                f51 = uptake_fraction(D, (when - start51).total_seconds(), th_cm)
                for drop in A["modulus_drop_dry_to_50RH"]:
                    # Same material as W48: scale W48's first result by the extra water each set has taken up since.
                    ext48.append(E48 * (1 - (f48 - f_48test) * drop))
                    ext51.append(E48 * (1 - (f51 - f_48test) * drop))
            print(f"     extensometer modulus if the batches are the same material: W48 {min(ext48):.0f}-{max(ext48):.0f} MPa, "
                  f"W51 {min(ext51):.0f}-{max(ext51):.0f} MPa (both below the first W48 result because of the extra water)")
            print(f"     extensometer modulus of W51 if it really is softer: about {E51 / 1.09:.0f}-{E51:.0f} MPa less the same water drift "
                  f"(the crosshead reads x1.08-1.09 high with rigid grips, x1 if grips and geometry cancel)")
    print(f"  Per-bar ratio crosshead modulus / extensometer modulus (same bar, same grips): "
          f"{min(E51s) / max(E48s):.2f}-{max(E51s) / min(E48s):.2f} if the bias explains it all; about 1.00-1.09 if the crosshead is not biased low")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2])
