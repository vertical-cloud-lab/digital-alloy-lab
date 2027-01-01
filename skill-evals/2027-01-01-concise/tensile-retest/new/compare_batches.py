#!/usr/bin/env python3
"""Compare two tensile exports (W48, the last good batch, and W51) and check whether the change of
strain source explains the low modulus in size as well as direction.

Usage:
    python3 -I compare_batches.py tensile/batch_W48_export.csv tensile/batch_W51_export.csv

Inputs: the two exports, each with '#' header lines (method, strain source, chord, conditioning)
followed by one CSV row per specimen. Standard library only.

Assumptions, printed again in the output:
  * ISO 527-2 type 1A nominal shape outside the gauge section: parallel part 80 mm long, 24 mm
    radius, 20 mm end width, grips 115 mm apart (the W51 header gives 115 mm). Thickness and the
    narrow width come from the measured means.
  * Crosshead strain = crosshead travel / 115 mm, with no compliance correction (the W51 header
    mentions none).
  * The load train (frame, load cell, grips, specimen ends inside the grips) is lumped into one
    extra compliance C_m, found by asking what C_m turns W48's modulus into W51's reading.
  * For the yield check, the stress-strain curve is concave from the origin to the yield point, so
    at any stress below yield the strain lies between sigma/E (initial slope) and
    sigma * eps_y / sigma_y (secant to the yield point). No curve shape is assumed beyond that.
"""
import csv
import math
import statistics as st
import sys
from datetime import datetime, timedelta
from pathlib import Path


def read_export(path):
    header, data = {}, []
    for line in Path(path).read_text().splitlines():
        if line.startswith("#"):
            body = line[1:].strip()
            if ":" in body:
                key, value = body.split(":", 1)
                header[key.strip()] = value.strip()
        elif line.strip():
            data.append(line)
    rows = [{k: float(v) for k, v in r.items()} for r in csv.DictReader(data)]
    return header, rows


# --- Student t, for Welch intervals (no scipy on this machine) -------------------------------
def t_pdf(x, df):
    c = math.exp(math.lgamma((df + 1) / 2) - math.lgamma(df / 2)) / math.sqrt(df * math.pi)
    return c * (1 + x * x / df) ** (-(df + 1) / 2)


def t_cdf(x, df, n=4000):
    if x < 0:
        return 1 - t_cdf(-x, df, n)
    h = x / n
    s = t_pdf(0, df) + t_pdf(x, df)
    for i in range(1, n):
        s += (4 if i % 2 else 2) * t_pdf(i * h, df)
    return 0.5 + s * h / 3


def t_quantile(p, df):
    lo, hi = 0.0, 60.0
    for _ in range(80):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if t_cdf(mid, df) < p else (lo, mid)
    return (lo + hi) / 2


def welch(a, b):
    """Difference b - a with a 95 % Welch interval, t and two-sided p."""
    va, vb = st.variance(a) / len(a), st.variance(b) / len(b)
    se = math.sqrt(va + vb)
    df = (va + vb) ** 2 / (va ** 2 / (len(a) - 1) + vb ** 2 / (len(b) - 1))
    d = st.mean(b) - st.mean(a)
    tq = t_quantile(0.975, df)
    t = d / se
    p = 2 * (1 - t_cdf(abs(t), df))
    return d, d - tq * se, d + tq * se, t, df, p


# --- Type 1A shape between the grips --------------------------------------------------------
B1_NOM, B2, L1, R, LGRIP = 10.0, 20.0, 80.0, 24.0, 115.0
STEP = (B2 - B1_NOM) / 2
XT = math.sqrt(R ** 2 - (R - STEP) ** 2)  # axial length of each transition radius


def width(x):
    """Width (mm) at distance x (mm) from the specimen's center."""
    if x <= L1 / 2:
        return B1_NOM
    u = x - L1 / 2
    if u <= XT:
        return B1_NOM + 2 * (R - math.sqrt(R * R - u * u))
    return B2


def integrate(f, a, b, n=20000):
    h = (b - a) / n
    s = f(a) + f(b)
    for i in range(1, n):
        s += (4 if i % 2 else 2) * f(a + i * h)
    return s * h / 3


def over_span(f):
    """2 x integral of f(x) from the center to one grip face, split at the shape's kinks."""
    edges = [0.0, L1 / 2, L1 / 2 + XT, LGRIP / 2]
    return 2 * sum(integrate(f, edges[i], edges[i + 1]) for i in range(3))


def main(p48, p51):
    h48, r48 = read_export(p48)
    h51, r51 = read_export(p51)
    out = []
    say = out.append

    say("== Export headers (W48 | W51) ==")
    for k in sorted(set(h48) | set(h51)):
        a, b = h48.get(k, "(absent)"), h51.get(k, "(absent)")
        say(f"{'SAME' if a == b else 'DIFF'}  {k}: {a}  |  {b}")

    say("\n== Per-batch statistics: mean, SD, min-max (n = 6 each) ==")
    cols = list(r48[0].keys())[1:]
    stats = {}
    for c in cols:
        a = [r[c] for r in r48]
        b = [r[c] for r in r51]
        stats[c] = (a, b)
        d, lo, hi, t, df, p = welch(a, b)
        say(f"{c:22s} W48 {st.mean(a):8.3f} (SD {st.stdev(a):6.3f}, {min(a)}-{max(a)})   "
            f"W51 {st.mean(b):8.3f} (SD {st.stdev(b):6.3f}, {min(b)}-{max(b)})   "
            f"W51-W48 {d:+.3f} ({100 * d / st.mean(a):+.1f} %), 95 % CI {lo:+.3f} to {hi:+.3f}, "
            f"Welch t {t:+.2f}, df {df:.1f}, p {p:.2g}")

    area48 = [r["width_mm"] * r["thickness_mm"] for r in r48]
    area51 = [r["width_mm"] * r["thickness_mm"] for r in r51]
    say(f"{'cross-section mm2':22s} W48 {st.mean(area48):.2f}   W51 {st.mean(area51):.2f}")

    E48, E51 = stats["modulus_MPa"]
    ratio_mean = st.mean(E51) / st.mean(E48)
    say(f"\nModulus ratio W51/W48: mean {ratio_mean:.3f} ({100 * (ratio_mean - 1):+.1f} %); "
        f"specimen extremes {min(E51) / max(E48):.3f} to {max(E51) / min(E48):.3f}")
    sy48, sy51 = stats["yield_stress_MPa"]
    ey48, ey51 = stats["strain_at_yield_pct"]
    sec48 = st.mean(sy48) / (st.mean(ey48) / 100)
    sec51 = st.mean(sy51) / (st.mean(ey51) / 100)
    say(f"Secant modulus at yield (sigma_y / eps_y): W48 {sec48:.0f} MPa, W51 {sec51:.0f} MPa, "
        f"ratio {sec51 / sec48:.3f}")

    # --- Geometry ----------------------------------------------------------------------------
    h = st.mean([r["thickness_mm"] for r in r48])
    A = st.mean(area48)
    l_eff = over_span(lambda x: B1_NOM / width(x))
    say("\n== Type 1A between 115 mm grips (nominal shape) ==")
    say(f"transition length each side {XT:.2f} mm -> distance between wide ends {L1 + 2 * XT:.1f} mm "
        f"(ISO 527-2 gives 109.3 mm); wide end inside the span {(LGRIP - L1 - 2 * XT) / 2:.2f} mm each side")
    say(f"effective length (travel / narrow-section strain, elastic): {l_eff:.1f} mm of the 115 mm span")
    say(f"-> with a perfectly stiff machine, crosshead modulus = {LGRIP / l_eff:.3f} x true modulus "
        f"(reads HIGH, about {st.mean(E48) * LGRIP / l_eff:.0f} MPa for W48)")

    # --- Load-train compliance needed to turn W48's modulus into W51's reading --------------------
    say("\n== Extra load-train compliance needed for a crosshead reading of W51's value ==")
    say("true E (W48) | crosshead E (W51) | extra travel um/N | load-train stiffness kN/mm | extra / specimen compliance")
    grid = []
    for Et in (min(E48), st.mean(E48), max(E48)):
        for Ea in (min(E51), st.mean(E51), max(E51)):
            c_spec = l_eff / (Et * A)
            c_m = (LGRIP / Ea - l_eff / Et) / A
            grid.append(c_m)
            say(f"{Et:8.0f} | {Ea:8.0f} | {1000 * c_m:6.3f} | {1 / c_m / 1000:5.2f} | {c_m / c_spec:5.2f}")
    c_m = (LGRIP / st.mean(E51) - l_eff / st.mean(E48)) / A
    say(f"central value: {1000 * c_m:.3f} um/N (range {1000 * min(grid):.3f}-{1000 * max(grid):.3f}), "
        f"stiffness {1 / c_m / 1000:.2f} kN/mm (range {1 / max(grid) / 1000:.2f}-{1 / min(grid) / 1000:.2f})")

    # --- Does the same compliance account for the shift in strain at yield? -----------------------
    E, sy, ey = st.mean(E48), st.mean(sy48), st.mean(ey48) / 100
    Fy = sy * A
    def travel(eps_of_sigma):
        def f(x):
            s = Fy / (width(x) * h)
            return ey if width(x) <= B1_NOM + 1e-12 else eps_of_sigma(s)
        return over_span(f)
    d_lo = travel(lambda s: s / E)          # strain at the initial slope: least travel
    d_hi = travel(lambda s: s * ey / sy)    # strain on the secant to yield: most travel
    say("\n== Strain at yield if W48's bars had been pulled on crosshead strain ==")
    say(f"yield load {Fy:.0f} N; specimen travel at yield {d_lo:.2f}-{d_hi:.2f} mm "
        f"(narrow part {L1 * ey:.2f} mm, rest between grips {d_lo - L1 * ey:.2f}-{d_hi - L1 * ey:.2f} mm)")
    for label, cm in (("central", c_m), ("softest", max(grid)), ("stiffest", min(grid))):
        lo = 100 * (d_lo + cm * Fy) / LGRIP
        hi = 100 * (d_hi + cm * Fy) / LGRIP
        say(f"  {label:8s} compliance {1000 * cm:.3f} um/N adds {cm * Fy:.2f} mm -> crosshead strain at yield "
            f"{lo:.2f}-{hi:.2f} %")
    say(f"  perfectly stiff machine -> {100 * d_lo / LGRIP:.2f}-{100 * d_hi / LGRIP:.2f} %")
    need = st.mean(ey51) / 100 * LGRIP
    say(f"W51 observed {st.mean(ey51):.2f} % = {need:.2f} mm of crosshead travel; extra load-train travel needed "
        f"{need - d_hi:.2f}-{need - d_lo:.2f} mm, i.e. {1000 * (need - d_hi) / Fy:.3f}-{1000 * (need - d_lo) / Fy:.3f} um/N "
        f"at yield against {1000 * c_m:.3f} um/N in the modulus chord")

    # True strain in the narrow part over W51's chord
    f = st.mean(E51) / E
    say(f"\nW51 chord 0.05-0.25 % crosshead strain corresponds to about {0.05 * f:.3f}-{0.25 * f:.3f} % "
        f"in the narrow part (if the material is W48's)")

    # --- Timeline ---------------------------------------------------------------------------------
    say("\n== Timeline (calendar dates from notes and headers; times of day not logged) ==")
    def day(s):
        return datetime.strptime(s, "%Y-%m-%d")
    for name, hdr, molded in (("W48", h48, "2026-11-25"), ("W51", h51, "2026-12-16")):
        test = day(hdr["Test date"])
        hours = float(hdr["Conditioning"].split(",")[1].strip().split()[0])
        start_early = test + timedelta(hours=8) - timedelta(hours=hours)
        start_late = test + timedelta(hours=18) - timedelta(hours=hours)
        say(f"{name}: molded {molded}, tested {hdr['Test date']} ({(test - day(molded)).days} days after molding); "
            f"{hours:.0f} h conditioning -> started between {start_early:%Y-%m-%d %H:%M} and "
            f"{start_late:%Y-%m-%d %H:%M} if the test ran 08:00-18:00")
    print("\n".join(out))


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2])
