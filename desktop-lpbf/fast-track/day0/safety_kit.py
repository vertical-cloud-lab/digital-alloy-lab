"""Numbers behind the fast-track machine's safety equipment (issue #412): eyewear, the strip-door barrier, the signs.

The laser is now the 300 W IPG YLR-300-AC (parts.csv L1v1, sourcing/2026-12-11-120v-lasers.md); the 400 W YLR-400-SM
(L1) is kept for comparison. The method and MPE values are lso_numbers.py's (PR 266's safety_calcs.py §1: ANSI Z136.1
via the NIU manual), with the beam diameters and divergence taken at the 1/e points that Z136.1 and EN 207 both use:
for a Gaussian beam the 1/e diameter, which holds 63 % of the power, is the 1/e² diameter / √2 (issue 386's nhz.py
makes the same correction to the NHZ). Estimates for the LSO; the LSO's evaluation decides.

    python desktop-lpbf/fast-track/day0/safety_kit.py        # writes day0/safety-kit-numbers.md

What it answers:
  A. the eyewear's optical density (ANSI Z136.1: OD = log10(H0 / MPE) through a 7 mm pupil), against Thorlabs LG1;
  B. the eyewear's EN 207 scale number for CW light (D LBn, n = ceil(log10(E) - 1) with E the power density in W/m²
     over the 1/e beam area; Thorlabs' "Specs Tutorial", Table 3.2), against LG1's D LB6, for the collimated beam
     (scan head off) and for the beam diverging past the f-theta's focus;
  C. the irradiance a barrier would see at a distance, for the three barrier options (strip-door curtain, portable
     barrier at the bench, film on the strips): direct beam past the focus, the collimated beam, and diffuse light;
  D. those beams against the barriers' ratings. EN 12254 tests a screen for 100 s with a 1 mm (1/e) beam; for wider
     beams the irradiance is multiplied by F(d) = d^1.2233 (d the 1/e diameter in mm, 1-15 mm), the beam-size factor
     used to choose EN 207/12254 filters (Gappenach et al. 2015, doi:10.1515/aot-2015-0043). That factor was fitted on
     eyewear plastics, so applying it to fabrics and panels is our estimate.
"""
from __future__ import annotations

import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
PI = math.pi

LAM = 1070e-9          # m
M2 = 1.1               # IPG single-mode, M² < 1.1
D_COL = 5e-3           # m, 1/e² diameter of IPG's 5 mm collimated beam (affixed collimator on the YLR-300-AC)
F_FT = 0.254           # m, LINOS f-theta
P_NEW = 300.0          # W, YLR-300-AC (L1v1)
P_OLD = 400.0          # W, YLR-400-SM-EOS (L1)
R_SPEC = 0.9           # bare Al specular reflectance (as lso_numbers.py)
MPE_EYE = 5.0e-3       # W/cm², 1070 nm, t >= 10 s (lso_numbers.py)
A7 = PI * 0.35 ** 2    # cm², 7 mm pupil

# Thorlabs LG1 (filter NoIR YG3), read 2026-12-12 on thorlabs.com: ">950 to 1080 nm, OD = 7+";
# ">950 to 1080 nm (D LB6 + IRM LB7)"; "59% Visible Light Transmission"; Universal style "can be worn over prescription
# glasses"; "should not be used more than five years from the production date".
LG1 = dict(od=7.0, lb_d=6, vlt=0.59)


def od_needed(p_w: float) -> float:
    """ANSI Z136.1 OD for a beam smaller than the pupil: log10(P / A7 / MPE)."""
    return math.log10(p_w / A7 / MPE_EYE)


def lb_needed(e_w_m2: float) -> int:
    """EN 207 scale number for CW (D) at 315-1400 nm: E <= 10^(n+1) W/m², so n = ceil(log10(E) - 1)."""
    return max(1, math.ceil(math.log10(e_w_m2) - 1 - 1e-9))


def d13_past_focus(z_m: float) -> float:
    """1/e² diameter (m) of the beam z meters past the f-theta's focus (Gaussian, M² 1.1)."""
    w_in = D_COL / 2
    w0 = M2 * LAM * F_FT / (PI * w_in)
    zr = PI * w0 ** 2 / (M2 * LAM)
    return 2 * w0 * math.sqrt(1 + (z_m / zr) ** 2)


def e63(p_w: float, d13_m: float) -> float:
    """Power density (W/m²) over the 1/e (63 %) beam area, as EN 207 takes it."""
    d63 = d13_m / math.sqrt(2)
    return p_w / (PI * d63 ** 2 / 4)


def irr_cm2(p_w: float, d13_m: float):
    """(average over the 1/e² area, Gaussian peak) irradiance in W/cm²."""
    a = PI * (d13_m * 100) ** 2 / 4
    return p_w / a, 2 * p_w / a


def lb_max_power(d13_m: float, n: int) -> float:
    """The largest CW power (W) a D LBn filter is rated for at this beam size."""
    d63 = d13_m / math.sqrt(2)
    return 10 ** (n + 1) * PI * d63 ** 2 / 4


def z_where_lb_holds(p_w: float, n: int) -> float:
    """Distance past the focus (m) beyond which a D LBn filter is rated for the full power."""
    lo, hi = 0.0, 50.0
    for _ in range(80):
        mid = (lo + hi) / 2
        if e63(p_w, d13_past_focus(mid)) > 10 ** (n + 1):
            lo = mid
        else:
            hi = mid
    return hi


def rows_a():
    out = []
    for lab, p in (("direct beam, 300 W", P_NEW), ("specular off bare Al, 0.9 x 300 W", R_SPEC * P_NEW),
                   ("10 % (30 W, the floor)", 0.1 * P_NEW), ("1 % (3 W)", 0.01 * P_NEW),
                   ("direct beam, 400 W (L1, for comparison)", P_OLD)):
        need = od_needed(p)
        out.append((lab, f"{need:.2f} (>= {math.ceil(need * 10) / 10:.1f})", f"7+ (margin {LG1['od'] - need:.1f})",
                    "yes" if LG1["od"] >= need else "NO"))
    return out


def rows_b():
    out = []
    for lab, p in (("collimated 5 mm beam (scan head off), 300 W", P_NEW),
                   ("collimated 5 mm beam at 10 % (30 W)", 0.1 * P_NEW),
                   ("collimated 5 mm beam at 1 % (3 W)", 0.01 * P_NEW)):
        e = e63(p, D_COL)
        n = lb_needed(e)
        out.append((lab, f"{D_COL / math.sqrt(2) * 1e3:.1f} mm", f"{e:.2e}", f"D LB{n}",
                    "yes" if LG1["lb_d"] >= n else "NO"))
    for z in (0.1, 0.2, 0.3, 0.5, 1.0, 2.0):
        d13 = d13_past_focus(z)
        e = e63(P_NEW, d13)
        n = lb_needed(e)
        out.append((f"300 W, {z:.1f} m past the f-theta's focus", f"{d13 / math.sqrt(2) * 1e3:.1f} mm", f"{e:.2e}",
                    f"D LB{n}", "yes" if LG1["lb_d"] >= n else "NO"))
    return out


def rows_c():
    out = []
    for z in (0.5, 1.0, 1.5, 2.0, 3.0, 5.0):
        d13 = d13_past_focus(z)
        a, pk = irr_cm2(P_NEW, d13)
        out.append((f"direct 300 W beam, {z:.1f} m past the focus", f"{d13 * 1e3:.0f} mm", f"{a:,.0f}", f"{pk:,.0f}"))
    a, pk = irr_cm2(P_NEW, D_COL)
    out.append(("collimated 5 mm beam (scan head off), any distance in the room", "5 mm", f"{a:,.0f}", f"{pk:,.0f}"))
    a, pk = irr_cm2(0.1 * P_NEW, D_COL)
    out.append(("collimated beam at 10 % (30 W)", "5 mm", f"{a:,.0f}", f"{pk:,.0f}"))
    return out


# D. the barriers' ratings, as the 1 mm (1/e) EN 12254 irradiance they hold for 100 s (W/cm²): barriers.csv reads,
# 2026-12-12. Phillips tested at 3 mm (1/e), so its 1 mm equivalent is 30 kW/cm² x F(3 mm).
RATINGS = (("D AB6 panels, curtain", "Laservision BFS and Newport PLSP panels, Thorlabs LPCP curtain (EN 12254 D AB6)",
            2500.0),
           ("LSI curtain", "Laser Safety Industries 2,250 W/cm² curtain", 2250.0),
           ("Phillips Rigid", "Phillips LaserEdge Rigid (30 kW/cm² at 3 mm for 100 s)", 30000.0 * 3.0 ** 1.2233))
# distances from the focus (the plate's center, x = y = 0) to #412's service ring as cad/ft_safety.py drew it until
# 2026-12-13 (its back, right, front and left panels) and to the strip doors (option a): where a fallback would stand
RING_M = (("service ring, back panel", 0.86), ("service ring, right and front panels", 1.63),
          ("service ring, left panel", 2.14), ("strip doors (option a)", 2.63))


def f_beam(d63_mm: float) -> float:
    """EN 207/12254 beam-size factor for plastics, F(d) = d^1.2233, d the 1/e diameter in mm, held to 1-15 mm."""
    return min(max(d63_mm, 1.0), 15.0) ** 1.2233


def e_equiv(p_w: float, d13_m: float):
    """(1/e diameter in mm, irradiance over the 1/e area in W/cm², times F(d): the 1 mm-equivalent in W/cm²)."""
    d63 = d13_m / math.sqrt(2) * 1e3
    e = e63(p_w, d13_m) / 1e4
    return d63, e, e * f_beam(d63)


def z_where_holds(p_w: float, rating: float) -> float:
    """Distance past the focus (m) from which the f-theta beam's 1 mm equivalent is within rating (bisection)."""
    lo, hi = 0.05, 20.0
    for _ in range(80):
        mid = (lo + hi) / 2
        if e_equiv(p_w, d13_past_focus(mid))[2] > rating:
            lo = mid
        else:
            hi = mid
    return hi


def rows_d():
    out = []
    for p in (P_NEW, 0.1 * P_NEW):
        for name, z in RING_M:
            d63, e, eq = e_equiv(p, d13_past_focus(z))
            out.append((f"{p:.0f} W, f-theta beam at the {name} ({z:.2f} m)", d63, e, eq))
        d63, e, eq = e_equiv(p, D_COL)
        out.append((f"{p:.0f} W, collimated beam (scan head off), any distance", d63, e, eq))
    return out


def diffuse(rho: float, p_w: float, d_m: float) -> float:
    """Lambertian irradiance (W/cm²) at d meters, normal viewing: rho P / (pi d²)."""
    return rho * p_w / (PI * (d_m * 100) ** 2)


def rng(z_near: float, z_far: float) -> str:
    """'a-b W/cm² average (c-d peak)' for the direct beam between two distances past the focus."""
    an, pn = irr_cm2(P_NEW, d13_past_focus(z_near))
    af, pf = irr_cm2(P_NEW, d13_past_focus(z_far))
    return f"{af:,.0f}–{an:,.0f} W/cm² average ({pf:,.0f}–{pn:,.0f} peak)"


def main():
    z6 = z_where_lb_holds(P_NEW, LG1["lb_d"])
    p6 = lb_max_power(D_COL, LG1["lb_d"])
    win = math.log10(P_NEW / (MPE_EYE * A7))
    L = ["# Safety-equipment numbers at 300 W (`safety_kit.py`)", "",
         "Inputs: IPG YLR-300-AC (parts.csv L1v1), 300 W CW at 1070 nm, M² 1.1, 5 mm collimated beam (1/e²), "
         "f = 254 mm; MPE and method as [`lso_numbers.py`](lso_numbers.py) (ANSI Z136.1 via the NIU manual). Beam sizes "
         "for EN 207 are the 1/e (63 % power) diameters, 1/e² ÷ √2. The eyewear is Thorlabs LG1 (NoIR YG3 filter, read "
         "2026-12-12): OD 7+ and D LB6 + IRM LB7 at >950–1080 nm, 59 % visible light transmission. Estimates for the "
         "LSO; the LSO's evaluation decides.", "",
         "## A. Optical density (ANSI Z136.1)", "",
         "| Exposure | OD needed | LG1 | LG1 enough? |", "|---|---|---|---|"]
    L += [f"| {a} | {b} | {c} | {d} |" for a, b, c, d in rows_a()]
    L += ["", "## B. EN 207 damage rating for CW light (scale number D LBn: the filter and frame hold 10^(n+1) W/m² "
          "for 5 s; Thorlabs quotes 10 s)", "",
          "| Beam at the eyewear | 1/e diameter | Power density (W/m²) | Needed | LG1 (D LB6) enough? |",
          "|---|---|---|---|---|"]
    L += [f"| {a} | {b} | {c} | {d} | {e} |" for a, b, c, d, e in rows_b()]
    L += ["", f"- **LG1's D LB6 covers the collimated beam up to {p6:.0f} W**, and the full 300 W once the beam is "
          f"**{z6:.2f} m** or more past the f-theta's focus.",
          "- So LG1 is rated for the diverging beam past the lens at a working distance, for diffuse and specular "
          f"light, and for the collimated beam up to {p6:.0f} W.",
          "- It is not rated for the collimated beam at full power. None of the 1 µm eyewear read on 2026-12-12 is "
          "rated above D LB6 at 1070 nm (NoIR YG3, which is Thorlabs LG1 and Newport N-YG3-34; Laservision P1M02; "
          "MSE LSADY-3A, OD 8+; issue 386's reads). The rule that follows (2026-12-13, "
          "[`safety-equipment.md`](safety-equipment.md) §2): **with the box open or the beam tube off, the guide "
          "laser only.** Every step above it runs in the closed, interlocked box. This replaces #412's \"30 W at "
          "most\" with the path open: `ftctl`'s floor on the 400 W L1 is 40 W, and nothing in the plan needs power "
          "with the box open.", "",
          "## C. What a barrier sees (300 W)", "",
          "| Beam at the barrier | 1/e² diameter | Average (W/cm²) | Peak (W/cm²) |", "|---|---|---:|---:|"]
    L += [f"| {a} | {b} | {c} | {d} |" for a, b, c, d in rows_c()]
    L += ["", "| Diffuse reflection off powder or a matte plate (ρ 0.5), normal viewing | 300 W | vs MPE 5 mW/cm² |",
          "|---|---:|---|"]
    for d in (0.5, 1.0, 2.0, 3.0):
        e = diffuse(0.5, P_NEW, d)
        L.append(f"| at {d:.1f} m | {e * 1e3:.2f} mW/cm² | {'above' if e > MPE_EYE else 'below'} the MPE |")
    L += ["", f"- A window, film or panel that should leave Class 1 behind it with the full beam on it needs OD ≥ "
          f"{math.ceil(win * 10) / 10:.1f} at 1070 nm **and** must survive the beam: the OD alone says nothing about "
          "burn-through.",
          f"- **(a) Curtain at the strip doors, 2–5 m from the machine:** {rng(2.0, 5.0)} from the direct beam past "
          f"the lens; {irr_cm2(P_NEW, D_COL)[0]:,.0f} W/cm² average from the collimated beam, which no curtain holds "
          "for long. Diffuse light is below the MPE there.",
          f"- **(b) Portable barrier at the bench, 0.5–1.5 m away:** {rng(0.5, 1.5)}. The barrier must be rated for "
          "this at our beam size, not only at a 1 mm test spot.",
          "- **(c) Film on the clear strips:** sees only diffuse light in normal work (below the MPE beyond about 1 m). "
          "Clear PVC passes 1070 nm light, so a film that blocks it absorbs the whole beam, at the irradiances in (a), "
          "and none of the films read has a damage rating. So (c) is not a Class 4 barrier.", "",
          "## D. Those beams against the barriers' ratings", "",
          "EN 12254 holds a screen to its rating for 100 s with a 1 mm (1/e) beam. A wider beam is harder on a screen than "
          "its irradiance says, so the irradiance over the 1/e area is multiplied by F(d) = d^1.2233 (d in mm, 1–15 mm; "
          "Gappenach et al. 2015, [doi:10.1515/aot-2015-0043](https://doi.org/10.1515/aot-2015-0043)), then compared "
          "with the rating. F(d) was fitted on eyewear plastics; using it for fabrics and panels is our estimate, and "
          "the makers' test reports at our beam sizes decide.", "",
          "| Beam at the barrier | 1/e diameter | W/cm² over the 1/e area | × F(d): 1 mm equivalent | "
          + " | ".join(n for n, _, _ in RATINGS) + " |",
          "|---|---:|---:|---:|" + "---|" * len(RATINGS)]
    for name, d63, e, eq in rows_d():
        L.append(f"| {name} | {d63:.1f} mm | {e:,.0f} | {eq:,.0f} | "
                 + " | ".join("holds" if eq <= r else "**exceeds**" for _, _, r in RATINGS) + " |")
    z_ab6 = z_where_holds(P_NEW, RATINGS[0][2])
    L += ["", "Ratings as 1 mm equivalents: " + "; ".join(f"{n}: {r:,.0f} W/cm²" for _, n, r in RATINGS) + ".", "",
          "- **At 30 W (the YLR-300's 10 % floor) every barrier read holds every case**, and at 40 W (the L1's "
          "floor, 1,910 W/cm² for the collimated beam) too. At 300 W "
          "only the rigid Phillips panels hold the collimated beam, and the D AB6 panels and curtains hold the f-theta "
          f"beam only from {z_ab6:.1f} m past the focus.",
          "- Since 2026-12-13 the kit has no barrier: **with the box open or the beam tube off, the guide laser "
          "only; every step above it runs with the machine closed and interlocked** (Class 1), as the calorimetric "
          "power check (parts.csv L9) does. The panels and curtain here are the LSO's fallbacks (S9a, S9b; "
          "[`safety-equipment.md`](safety-equipment.md) §4), sized for a step the LSO approves at the 40 W floor.", ""]
    (HERE / "safety-kit-numbers.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
