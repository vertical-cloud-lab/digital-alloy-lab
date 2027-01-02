"""Copper-alloy feedstock for the custom DED (issue 469): can the lab's rePOWDER make it, how much of its powder lands
in the DED size window against the LPBF window, and how much powder or wire each test build uses and wastes.

Run:    /tmp/venv312/bin/python custom-ded/lab-fit/feedstock_use.py
Writes: custom-ded/lab-fit/feedstock_use.csv  (every number with its basis: a source, this model, or "estimate")
Prints: the same tables, shortened, for feedstock.md.

Three parts:
  1. Superheat. The rePOWDER induction module's controller tops out at 1,300 C on the crucible-wall thermocouple
     (the lab's run log and run plan; the Type N thermocouple's rating). Margin = 1,300 C - liquidus. Liquidus values
     are from CDA/supplier sheets (URLs below). For the Cu-Ni-Al-Fe-Mn design space, a Cu-Ni ideal-solution liquidus
     (handbook melting points and heats of fusion) plus linear Al, Fe and Mn slopes (estimates read off the binary
     diagrams) maps the margin over the whole box. The ideal model is checked against C70600, C71500 and C95800.
  2. Size windows. Each powder is a split lognormal through its reported D10/D50/D90 by volume (the same interpolation
     as desktop-lpbf/200w-induction/models/atomizer_powder.py on branch claude/desktop-lpbf-fast-track, PR 294), and
     the mass fraction in a window is the difference of two CDF values. Tails beyond D10 and D90 are least certain.
  3. Builds. Deposited mass from the shared as-deposited geometries (estimates agreed with library_throughput.py),
     powder fed = deposited / catchment efficiency, plus a 2 min feed-stabilization purge at 2 g/min per start or
     composition change, plus a 30 g heel per hopper (estimates; no vendor publishes a minimum charge, PR 245
     survey section 9). Wire: deposited / wire deposition efficiency. LPBF: bed fill scaled from the desktop LPBF.
"""
from __future__ import annotations

import csv
import itertools
import math
import pathlib

import numpy as np
from scipy.optimize import brentq

HERE = pathlib.Path(__file__).resolve().parent
CSV_OUT = HERE / "feedstock_use.csv"

ROWS: list[dict] = []


def row(section, item, case, quantity, value, unit, basis):
    ROWS.append(dict(section=section, item=item, case=case, quantity=quantity,
                     value=(round(value, 4) if isinstance(value, float) else value), unit=unit, basis=basis))


# ----------------------------------------------------------------------------------------------------------------
# 1. Superheat at the 1,300 C ceiling
# ----------------------------------------------------------------------------------------------------------------
T_MAX_C = 1300.0
T_MAX_BASIS = ("lab run log: 1,300 C on the wall thermocouple is the controller's ceiling (atomizer-runs/2026-10-27-nab-"
               "k7m2q9/provenance.md, branch claude/issue-219-20261125-2156); run plan 25cc027: the manual gives 1,300 C "
               "as the maximum, the Type N thermocouple's rating; 1,600 and 1,850 C versions are manual options")
# What has worked on this kind of machine: the two published NAB runs and AMAZEMET's CuSn8 runs melted at about
# 1,300 C (doi:10.1088/1757-899X/1296/1/012036, doi:10.3390/ma17143396, doi:10.3390/ma19132803), and so did the lab's
# one good C63000 run (Oct 27). Against C63000/C95800 liquidus that is 240-250 C of superheat.
DEMONSTRATED_SUPERHEAT_C = 1300.0 - 1054.0
# The lab's run plan treats 1,200-1,250 C (150-200 C over the C63000 liquidus) as the lowest it would try.
LOWEST_TRIED_PLAN_C = 150.0

ALLOYS = {
    # name: (liquidus C, solidus C, basis)
    "pure Cu (C10100)": (1084.6, 1084.6, "melting point 1,357.77 K (1,084.62 C), the ITS-90 copper "
                                         "fixed point (https://en.wikipedia.org/wiki/Copper)"),
    "CuNi 90/10 (C70600)": (1150.0, 1100.0, "Aviva Metals C70600 sheet, 2100/2010 F "
                                            "(https://www.avivametals.com/products/c70600-copper-nickel-90-10)"),
    "CuNi 70/30 (C71500)": (1240.0, 1170.0, "Aviva Metals C71500 sheet, 2260/2140 F (1238/1171 C) "
                                            "(https://avivametals.com/products/c71500-copper-nickel-70-30); Wieland "
                                            "1170-1240 C (https://www.wieland-diversified.com/copper-nickel/copper-"
                                            "nickel-c71500/)"),
    "NAB cast (C95800)": (1060.0, 1043.0, "Concast C95800 (CDA data), 1940/1910 F (https://www.concast.com/c95800.php)"),
    "NAB wrought (C63000)": (1054.0, 1035.0, "Concast C63000 (https://www.concast.com/c63000.php), as used in the "
                                             "lab's run plan (atomizer-runs/2026-10-630-bronze-run-plan.md @25cc027)"),
    "CuCrZr (C18150)": (1080.0, 1070.0, "CDA C18150, 1976/1958 F (https://alloys.copper.org/alloy/C18150)"),
    "Cu-Ni-Sn (C72700, Cu-9Ni-6Sn)": (1100.0, 925.0, "CDA C72700, 2012/1697 F (https://alloys.copper.org/alloy/C72700)"),
    "Cu-Ni-Sn (C72900, Cu-15Ni-8Sn)": (1115.0, 950.0, "CDA C72900, 2039/1742 F (https://alloys.copper.org/alloy/"
                                                     "C72900); primary liquidus 1114 C in "
                                                     "https://ui.adsabs.harvard.edu/abs/2020MMTA...51.1229G/abstract"),
    "GRCop-42 (Cu-Cr-Nb)": (1460.0, 1080.0, "Mater. Today Commun. 36 (2023) 106665, open copy "
                                            "https://par.nsf.gov/servlets/purl/10496372: 'lower liquidus temperature "
                                            "(1460 C vs 1580 C)' for GRCop-42 against GRCop-84; Cu matrix melts at "
                                            "about 1080 C"),
    "GRCop-84 (Cu-Cr-Nb)": (1580.0, 1080.0, "same paper (1580 C; Cr2Nb stable to 1580 C in its Thermo-Calc table); "
                                            "doi:10.1007/s11661-024-07315-w: Cr2Nb dissolves in the liquid above "
                                            "1849 K (1576 C)"),
}

CAVEATS = {
    "pure Cu (C10100)": "margin fine; the trainer called pure Cu hard (evaporation fogs the viewport, poor plate "
                        "wetting: 'copper doesn't want to wet'), 0.5 mm nozzle (run plan)",
    "CuNi 90/10 (C70600)": "margin below the demonstrated 240-250 C; worth a trial at 1,300 C; Ni/Fe react with "
                           "graphite, so BN-coated crucible (AMAZEMET advice in the run plan)",
    "CuNi 70/30 (C71500)": "60 C is not enough to keep a film liquid on a cold plate; needs the 1,600 C option",
    "NAB cast (C95800)": "demonstrated (Fraunhofer IPK; the lab's Oct 27 C63000 run)",
    "NAB wrought (C63000)": "demonstrated in this machine (Oct 27); later runs failed for plate/nozzle reasons",
    "CuCrZr (C18150)": "margin fine; Zr and Cr react with graphite/BN and oxygen, so Zr loss and inclusions are the "
                       "risk, not temperature (estimate)",
    "Cu-Ni-Sn (C72700, Cu-9Ni-6Sn)": "margin like C70600; wide freezing range (175 C) and Sn segregation (estimate)",
    "Cu-Ni-Sn (C72900, Cu-15Ni-8Sn)": "margin below demonstrated; wide freezing range (165 C) (estimate)",
    "GRCop-42 (Cu-Cr-Nb)": "cannot dissolve Cr and Nb at 1,300 C; buy gas-atomized powder",
    "GRCop-84 (Cu-Cr-Nb)": "cannot dissolve Cr and Nb at 1,300 C; buy gas-atomized powder",
}


def verdict(margin):
    if margin >= 200.0:
        return "yes: within the demonstrated 240-250 C range or close to it"
    if margin >= LOWEST_TRIED_PLAN_C:
        return "probably: 150-200 C, the lowest margin the lab's run plan would try"
    if margin >= 100.0:
        return "marginal: 100-150 C, untested on this machine"
    if margin > 0.0:
        return "no at 1,300 C: under 100 C"
    return "no: liquidus above the ceiling"


for name, (liq, sol, basis) in ALLOYS.items():
    m = T_MAX_C - liq
    row("1 superheat", name, "liquidus", "liquidus", liq, "C", basis)
    row("1 superheat", name, "solidus", "solidus", sol, "C", basis)
    row("1 superheat", name, "margin at 1300 C", "1300 C minus liquidus", m, "C", "model (" + T_MAX_BASIS + ")")
    row("1 superheat", name, "at 1300 C", "verdict", verdict(m), "", "model; " + CAVEATS[name])

row("1 superheat", "demonstrated superheat", "C63000 at 1,300 C", "1,300 C minus the 1,054 C liquidus",
    DEMONSTRATED_SUPERHEAT_C, "C", "model; the lab's Oct 27 run and the published NAB and CuSn8 runs all melted at "
    "about 1,300 C (doi:10.1088/1757-899X/1296/1/012036, doi:10.3390/ma17143396, doi:10.3390/ma19132803)")
row("1 superheat", "lowest margin the lab's run plan would try", "C63000 at 1,200-1,250 C", "superheat",
    LOWEST_TRIED_PLAN_C, "C", "atomizer-runs/2026-10-630-bronze-run-plan.md @25cc027: '1,200-1,250 C still leaves "
    "150-200 C of superheat'")

# --- Cu-Ni ideal-solution liquidus + slopes for the design space -------------------------------------------------
R = 8.314
TM_CU, DH_CU = 1357.77, 13260.0     # K, J/mol (handbook values; estimate)
TM_NI, DH_NI = 1728.0, 17480.0      # K, J/mol (handbook values; estimate)
M_CU, M_NI = 63.546, 58.693
SLOPE = {"Al": -5.6, "Fe": +5.0, "Mn": -5.0}   # C per wt% in Cu-rich alloys (estimates from the binaries:
# Cu-Al falls from 1,085 C to the 1,037 C eutectic near 8.5 wt% Al; Cu-Mn falls toward its minimum; Fe raises it a
# little in Cu-Ni because Fe dissolves in the Ni-rich fcc. Check with CALPHAD before relying on them.)


def x_ni_at(w_ni):
    a = w_ni / M_NI
    b = (100.0 - w_ni) / M_CU
    return a / (a + b)


def liquidus_cuni_ideal_C(w_ni):
    """Ideal liquid and ideal fcc solution: k_i = x_s/x_l = exp(dH_i/R (1/T - 1/Tm_i))."""
    x = x_ni_at(w_ni)
    if x <= 0:
        return TM_CU - 273.15

    def f(T):
        k_cu = math.exp(DH_CU / R * (1.0 / T - 1.0 / TM_CU))
        k_ni = math.exp(DH_NI / R * (1.0 / T - 1.0 / TM_NI))
        x_l = (1.0 - k_cu) / (k_ni - k_cu)
        return x_l - x

    return brentq(f, TM_CU + 1e-6, TM_NI - 1e-6) - 273.15


CHECKS = {   # name: (Ni, Al, Fe, Mn) nominal, liquidus from the sheets above
    "C70600 (Cu-10Ni-1.4Fe-0.5Mn)": ((10.0, 0.0, 1.4, 0.5), 1150.0),
    "C71500 (Cu-30Ni-0.6Fe-0.5Mn)": ((30.0, 0.0, 0.6, 0.5), 1240.0),
    "C95800 (Cu-4.5Ni-9.2Al-4Fe-1.2Mn)": ((4.5, 9.2, 4.0, 1.2), 1060.0),
}
# The ideal solution runs 14-22 C low against the C70600 and C71500 sheets, so its rise above pure Cu is scaled by
# one factor K fitted (least squares) to those two alloys; C95800 is left as an independent check.
T_CU_C = TM_CU - 273.15


def _rise(comp):
    ni, al, fe, mn = comp
    return liquidus_cuni_ideal_C(ni) - T_CU_C, SLOPE["Al"] * al + SLOPE["Fe"] * fe + SLOPE["Mn"] * mn


_fit = [(_rise(c), liq) for name, (c, liq) in CHECKS.items() if not name.startswith("C958")]
K_CUNI = sum(r * (liq - T_CU_C - other) for (r, other), liq in _fit) / sum(r * r for (r, other), liq in _fit)


def liquidus_est_C(ni, al=0.0, fe=0.0, mn=0.0):
    return T_CU_C + K_CUNI * (liquidus_cuni_ideal_C(ni) - T_CU_C) + SLOPE["Al"] * al + SLOPE["Fe"] * fe + SLOPE["Mn"] * mn


row("1 superheat", "Cu-Ni liquidus model", "calibration", "scale on the ideal-solution rise above pure Cu", K_CUNI, "x",
    "model: least squares to the C70600 and C71500 sheet liquidus")
for name, (comp, liq_sheet) in CHECKS.items():
    est = liquidus_est_C(*comp)
    row("1 superheat", name, "model check", "estimated liquidus (scaled ideal Cu-Ni + slopes)", est, "C",
        f"model; sheet value {liq_sheet:.0f} C" + ("; independent check" if name.startswith("C958") else "; fitted"))

CORNERS = {
    "Cu-30Ni-4.5Fe (hottest corner)": (30.0, 0.0, 4.5, 0.0),
    "Cu-30Ni": (30.0, 0.0, 0.0, 0.0),
    "Cu-30Ni-9.5Al-4.5Fe-4Mn": (30.0, 9.5, 4.5, 4.0),
    "Cu-15Ni-4.5Fe": (15.0, 0.0, 4.5, 0.0),
    "Cu-10Ni (C70600-like)": (10.0, 0.0, 0.0, 0.0),
    "Cu-5Ni-9.5Al-4.5Fe-1Mn (NAB corner)": (5.0, 9.5, 4.5, 1.0),
    "Cu-9.5Al-4Mn (coldest corner)": (0.0, 9.5, 0.0, 4.0),
}
for name, comp in CORNERS.items():
    est = liquidus_est_C(*comp)
    row("1 superheat", name, "design-space corner", "estimated liquidus", est, "C", "model (estimate)")
    row("1 superheat", name, "design-space corner", "margin at 1300 C", T_MAX_C - est, "C",
        "model (estimate); " + verdict(T_MAX_C - est))

# Fraction of the design box with each margin (uniform grid, wt%)
grid = list(itertools.product(np.linspace(0, 30, 31), np.linspace(0, 9.5, 20), np.linspace(0, 4.5, 10),
                              np.linspace(0, 4, 9)))
cuni_cache = {ni: liquidus_est_C(ni) for ni in np.linspace(0, 30, 31)}
margins = np.array([T_MAX_C - (cuni_cache[ni] + SLOPE["Al"] * al + SLOPE["Fe"] * fe + SLOPE["Mn"] * mn)
                    for ni, al, fe, mn in grid])
for thr in (200.0, 150.0, 100.0):
    row("1 superheat", "Cu-Ni-Al-Fe-Mn box (Ni 0-30, Al 0-9.5, Fe 0-4.5, Mn 0-4)", f"margin >= {thr:.0f} C",
        "fraction of a uniform composition grid", float(np.mean(margins >= thr)), "fraction", "model (estimate)")
for thr in (200.0, 150.0, 100.0):
    # Ni (wt%) at which a plain Cu-Ni binary reaches the threshold margin
    ni_thr = brentq(lambda w: T_MAX_C - liquidus_est_C(w) - thr, 0.0, 60.0)
    row("1 superheat", "Cu-Ni binary", f"margin = {thr:.0f} C", "Ni content", ni_thr, "wt%",
        "model (scaled ideal solution)")

# ----------------------------------------------------------------------------------------------------------------
# 2. Size windows: DED 45-150 um against LPBF 15-63 um
# ----------------------------------------------------------------------------------------------------------------
Z90 = 1.2815515655446004


def phi(z):
    return 0.5 * (1.0 + math.erf(z / math.sqrt(2.0)))


class SplitLogNormal:
    """A volume (mass) distribution through D10, D50 and D90 exactly."""

    def __init__(self, d10, d50, d90):
        self.d50 = d50
        self.s_lo = math.log(d50 / d10) / Z90
        self.s_hi = math.log(d90 / d50) / Z90

    def cdf(self, d):
        if d <= 0:
            return 0.0
        z = math.log(d / self.d50)
        return phi(z / (self.s_lo if z < 0 else self.s_hi))

    def frac(self, lo, hi):
        return max(0.0, self.cdf(hi) - self.cdf(lo))


PSDS = {
    "lab C63000 lot k7m2q9, 40 kHz (SEM, volume)": dict(
        d=(45.8, 103.7, 208.5), upper_cut=250.0,
        basis="atomizer-runs/2026-10-27-nab-k7m2q9/psd/results/summary.md @80f3fa5 (5,937 particles, unsieved "
              "Oct 27 powder); the lab's own rePOWDER at 1,300 C"),
    "Fraunhofer IPK UA NAB chips, 40 kHz (Uhlmann 2024, XA)": dict(
        d=(48.0, 98.0, 174.0), upper_cut=200.0,
        basis="doi:10.3390/ma17143396: 1,300 C induction, 40 kHz carbon-fiber sonotrode, Ar 5.0; sieved at 200 um; "
              "area-equivalent XA quantiles, taken here as volume-weighted (estimate)"),
    "gas-atomized CuAl9.5Fe reference (Uhlmann 2024, XA)": dict(
        d=(64.0, 95.0, 135.0), upper_cut=None,
        basis="doi:10.3390/ma17143396: Oerlikon Metco 51NS, a commercial spray/DED cut"),
}
WINDOWS = {"DED 45-150": (45.0, 150.0), "LPBF 15-63": (15.0, 63.0), "DED 45-106": (45.0, 106.0),
           "DED 53-150": (53.0, 150.0)}

# Yield of the charge as powder under the upper cut (fraction of the charge).
OCT27_SUB250 = (0.912, 0.94)    # 984.6 g of 1,079.886 g (estimate split of a pooled sieving), at most 94 % (provenance)
NOV10_EST = 0.75                # operator estimate, "about 75%, maybe more" (runs.csv)
CUSN8_YIELD = (0.80, 0.90)      # AMAZEMET's CuSn8 study, "approximately 80-90 wt.%" (doi:10.3390/ma19132803)
POOLED_SIEVE = dict(under63=187.973, s64_250=827.063, over251=181.903, leftover=732.034, unaccounted=9.337,
                    charged=1938.3)  # Oct 27 + Oct 28 pooled, provenance.md (branch claude/issue-219-20261125-2156)

psd_frac = {}
for name, p in PSDS.items():
    s = SplitLogNormal(*p["d"])
    sub = s.cdf(p["upper_cut"]) if p["upper_cut"] else 1.0
    psd_frac[name] = {}
    for w, (lo, hi) in WINDOWS.items():
        f_all = s.frac(lo, hi)
        f_sub = f_all / sub          # share of the powder that survived the upper cut
        psd_frac[name][w] = f_sub
        row("2 size window", name, w, "mass fraction of the sieved powder in the window", f_sub, "fraction",
            "model (split lognormal through D10/D50/D90); " + p["basis"])
    row("2 size window", name, "DED/LPBF", "ratio of DED 45-150 to LPBF 15-63 mass", psd_frac[name]["DED 45-150"] /
        psd_frac[name]["LPBF 15-63"], "x", "model")

lab = psd_frac["lab C63000 lot k7m2q9, 40 kHz (SEM, volume)"]
for label, y in (("Oct 27 run (91.2 % under 250 um)", OCT27_SUB250[0]), ("Nov 10 run (about 75 %)", NOV10_EST)):
    for w in ("DED 45-150", "LPBF 15-63"):
        row("2 size window", "grams per kg charged, lab PSD", label + ", " + w, "powder in window per kg charged",
            1000.0 * y * lab[w], "g/kg", "model; yields from atomizer-runs/runs.csv and provenance.md")
row("2 size window", "AMAZEMET CuSn8 study", "about 500 g at about 1,300 C, 40 kHz", "powder as a share of the charge",
    f"{CUSN8_YIELD[0]:.2f}-{CUSN8_YIELD[1]:.2f}", "fraction", "doi:10.3390/ma19132803")
sieved_sub250 = POOLED_SIEVE["under63"] + POOLED_SIEVE["s64_250"]
row("2 size window", "pooled Oct 27 + 28 sieving", "measured", "under 63 um as a share of the under-250 um powder",
    POOLED_SIEVE["under63"] / sieved_sub250, "fraction", "provenance.md: 187.973 g of 1,015.036 g (measured)")
row("2 size window", "pooled Oct 27 + 28 sieving", "model", "15-63 um share predicted from the SEM PSD", lab["LPBF 15-63"],
    "fraction", "model; agreement check of the PSD against the sieve")
row("2 size window", "pooled Oct 27 + 28 sieving", "measured", "under 63 um as a share of everything charged",
    POOLED_SIEVE["under63"] / POOLED_SIEVE["charged"], "fraction", "provenance.md (one good and one failed run)")

row("2 size window", "lab C63000 lot k7m2q9", "measured", "number-weighted D50", 46.9, "um",
    "atomizer-runs/2026-10-27-nab-k7m2q9/psd/results/summary.md @80f3fa5; compare with Lang's d50 below")
# Lang's relation, for scale: d50 = 0.34 (8 pi sigma / (rho f^2))^(1/3) (Lang 1962, doi:10.1121/1.1909020)
LANG = {"Cu-Ni melt (sigma 1.30 N/m, rho 7900 kg/m3, estimates)": (1.30, 7900.0),
        "NAB melt (sigma 1.20 N/m, rho 7500 kg/m3, estimates as in atomizer_powder.py)": (1.20, 7500.0),
        "Al melt (sigma 0.87 N/m, rho 2375 kg/m3, atomizer_powder.py)": (0.87, 2375.0)}
for name, (sig, rho) in LANG.items():
    for f_khz in (20.0, 40.0, 60.0):
        lam = (8.0 * math.pi * sig / (rho * (f_khz * 1e3) ** 2)) ** (1.0 / 3.0)
        row("2 size window", "Lang d50", f"{name}, {f_khz:.0f} kHz", "number-median droplet size", 0.34 * lam * 1e6, "um",
            "model (Lang 1962, doi:10.1121/1.1909020)")

# ----------------------------------------------------------------------------------------------------------------
# 3. Builds: powder DED, wire DED, LPBF
# ----------------------------------------------------------------------------------------------------------------
RHO = {"CuNi 70/30 or 90/10": (8.94, "C71500 and C70600, 0.323 lb/in3 = 8.94 g/cm3 (Aviva sheets above)"),
       "NAB C95800": (7.64, "C95800, 0.276 lb/in3 (https://www.concast.com/c95800.php)"),
       "pure Cu": (8.94, "C10100, 0.323 lb/in3 (CDA)")}
BUILDS = {  # name: (as-deposited volume cm3, number of compositions, basis)
    "test wall 60x10x30 mm": (60 * 10 * 30 / 1000.0, 1, "estimate (shared geometry with library_throughput.py)"),
    "density cube 12 mm as deposited": (12 ** 3 / 1000.0, 1, "estimate (machined to 10 mm)"),
    "graded wall 60x10x40 mm, 10 steps": (60 * 10 * 40 / 1000.0, 10, "estimate (2.4 cm3 per 4 mm step)"),
    "20-pad library 15x15x8 mm pads": (20 * 15 * 15 * 8 / 1000.0, 20, "estimate (1.8 cm3 per pad)"),
}
CES = (0.30, 0.50, 0.70)               # catchment efficiencies (task brief; PR 245 survey used 50-70 %)
FEED_G_MIN = 2.0                       # g/min, estimate (MX-Lab-class feeders run 0.03-2 g/min, PR 245 survey)
PURGE_MIN = 2.0                        # min per start or composition change (estimate)
PURGE_G = FEED_G_MIN * PURGE_MIN       # 4 g
HEEL_G = 30.0                          # unusable heel per hopper, g (estimate)
HOPPERS = {"test wall 60x10x30 mm": 1, "density cube 12 mm as deposited": 1,
           "graded wall 60x10x40 mm, 10 steps": 2, "20-pad library 15x15x8 mm pads": 4}
REUSE_SINGLE = (0.4, 0.7)              # share of single-composition overspray recovered and reusable after sieving,
# O and shape checks (estimate: the rest is lost to the chamber, filters, the spatter/fines cuts, and oxidized powder)

for alloy, (rho, rho_basis) in RHO.items():
    if alloy == "pure Cu":
        continue   # same density as CuNi; pure Cu needs >= 2 kW IR or blue, not the IR head assumed here
    for build, (vol, ncomp, bbasis) in BUILDS.items():
        dep = vol * rho
        row("3 powder DED", build, alloy, "deposited volume", vol, "cm3", bbasis)
        row("3 powder DED", build, alloy, "deposited mass", dep, "g", f"model; density {rho} g/cm3: {rho_basis}")
        purge = ncomp * PURGE_G
        heel = HOPPERS[build] * HEEL_G
        for ce in CES:
            fed = dep / ce
            over = fed - dep
            single = (ncomp == 1)
            reuse_lo = over * REUSE_SINGLE[0] if single else 0.0
            reuse_hi = over * REUSE_SINGLE[1] if single else 0.0
            # purge powder is sprayed off the part: waste for mixed compositions, recoverable only like overspray
            total_drawn = fed + purge + heel
            waste_hi = over - reuse_lo + purge
            waste_lo = over - reuse_hi + purge
            case = f"{alloy}, CE {ce:.0%}"
            row("3 powder DED", build, case, "powder fed through the nozzle", fed, "g", "model: deposited / CE")
            row("3 powder DED", build, case, "overspray (not caught by the pool)", over, "g", "model")
            row("3 powder DED", build, case, "feed-stabilization purges", purge, "g",
                f"estimate: {ncomp} x {PURGE_MIN:.0f} min x {FEED_G_MIN:.0f} g/min")
            row("3 powder DED", build, case, "heel left in hoppers (same alloy, returned to the jar)", heel, "g",
                f"estimate: {HOPPERS[build]} hopper(s) x {HEEL_G:.0f} g")
            row("3 powder DED", build, case, "powder that must be on hand", total_drawn, "g", "model: fed + purge + heel")
            row("3 powder DED", build, case, "overspray reusable after sieving (low-high)",
                f"{reuse_lo:.0f}-{reuse_hi:.0f}", "g",
                "estimate: 40-70 % of single-composition overspray; 0 for mixed compositions")
            row("3 powder DED", build, case, "powder consumed (deposit + lost)", f"{dep + waste_lo:.0f}-{dep + waste_hi:.0f}",
                "g", "model")
            # atomizer charge to make that much DED-window powder at the lab's Oct 27 yield and PSD
            ded_g_per_kg = 1000.0 * OCT27_SUB250[0] * lab["DED 45-150"]
            row("3 powder DED", build, case, "atomizer charge for the powder on hand (Oct 27 yield, 45-150 um)",
                total_drawn / ded_g_per_kg, "kg", f"model: on hand / {ded_g_per_kg:.0f} g per kg charged; split over "
                f"{HOPPERS[build]} master lot(s)")
            row("3 powder DED", build, case, "powder on hand per composition", total_drawn / ncomp, "g", "model")

# Wire DED (single composition only: a wire is one alloy)
WIRE_DE = (0.95, 1.00)    # wire deposition efficiency (estimate: laser-wire melts all the wire; arc spatter a few %)
WIRE_START_G = 5.0        # g clipped or lost per start (estimate)
WIRE_ALLOYS = {
    "ERCuNi (70/30) for C71500": (8.94, "AWS A5.7 ERCuNi; density as C71500"),
    "ERCuNiAl for NAB": (7.64, "AWS A5.7 ERCuNiAl; density taken as C95800"),
    "ERCu (deoxidized Cu)": (8.94, "AWS A5.7 ERCu; density as C10100"),
    "ERCuSi-A (silicon bronze, practice wire)": (8.53, "C65500-type silicon bronze, 8.53 g/cm3 (CDA, estimate)"),
}
for wire, (rho, wbasis) in WIRE_ALLOYS.items():
    for build in ("test wall 60x10x30 mm", "density cube 12 mm as deposited"):
        vol = BUILDS[build][0]
        dep = vol * rho
        lo = dep / WIRE_DE[1] + WIRE_START_G
        hi = dep / WIRE_DE[0] + WIRE_START_G
        row("3 wire DED", build, wire, "deposited mass", dep, "g", "model; " + wbasis)
        row("3 wire DED", build, wire, "wire used (low-high)", f"{lo:.0f}-{hi:.0f}", "g",
            "model: deposited / 0.95-1.00 + 5 g per start (estimates)")
    row("3 wire DED", "graded wall or library", wire, "possible?", "no: one wire is one composition; two-wire "
        "blending gives only the line between two wires", "", "estimate")

# Public retail prices, read 2026-12-16 from the stores' own product listings (Shopify collection JSON).
LB = 0.45359237
WIRE_PRICES = [  # (product, AWS class, diameter in, spool lb, USD, URL)
    ("Washington Alloy Silicon Bronze MIG wire", "ERCuSi-A", 0.035, 2, 50.51,
     "https://store.cyberweld.com/products/washington-alloy-silicon-bronze-030-mig-welding-wire-2-tcu-sb-04"),
    ("Washington Alloy Silicon Bronze MIG wire", "ERCuSi-A", 0.035, 10, 178.29,
     "https://store.cyberweld.com/products/washington-alloy-silicon-bronze-030-mig-welding-wire-10-tcu-sb-05"),
    ("Harris Silicon Bronze MIG wire 00SIBF2", "ERCuSi-A", 0.035, 2, 52.55,
     "https://store.cyberweld.com/products/harris-035-silicon-bronze-mig-welding-wire-2-spool-00sibf2"),
    ("Harris Silicon Bronze MIG wire", "ERCuSi-A", 0.035, 10, 251.85,
     "https://store.cyberweld.com/products/harris-025-silicon-bronze-mig-welding-wire-10-spool-00sib15"),
    ("Crown Alloys SIL-BRONZE CSSIB/1F", "ERCuSi-A", 0.035, 2, 74.35,
     "https://bakersgas.com/products/crownalloyssil-bronze-035x2-migweldingwire2lbspool-cssib-1f"),
    ("Crown Alloys SIL-BRONZE CSSIB/2F", "ERCuSi-A", 0.035, 10, 337.42,
     "https://bakersgas.com/products/crownalloyssil-bronze-035x8migweldingwire10lbspool-cssib-2f"),
    ("Crown Alloys DEO-COPPER CSDEO/1F", "ERCu", 0.035, 2, 78.72,
     "https://bakersgas.com/products/crownalloysdeo-copper-035x2-migweldingwire2lbspool-csdeo-1f"),
    ("Crown Alloys DEO-COPPER CSDEO/2F", "ERCu", 0.035, 10, 359.26,
     "https://bakersgas.com/products/crownalloysdeo-copper-035x8migweldingwire10lbspool-csdeo-2f"),
]
for prod, aws, dia, lb, usd, url in WIRE_PRICES:
    kg = lb * LB
    row("4 wire price", f"{prod} ({aws})", f'{dia}" x {lb} lb spool', "price per kg", usd / kg, "USD/kg",
        f"list price ${usd:.2f} on {url} (read 2026-12-16)")
row("4 wire price", "ERCuNi (70/30) and ERCuNiAl", "any spool", "price per kg", "80-200", "USD/kg",
    "estimate: no public listing found at Cyberweld or Baker's Gas (neither stocks them); specialty wires, price by "
    "hand before buying")
for prod, aws, dia, lb, usd, url in WIRE_PRICES:
    if lb == 10:
        per_kg = usd / (lb * LB)
        g = BUILDS["test wall 60x10x30 mm"][0] * (8.53 if aws == "ERCuSi-A" else 8.94) / 0.97 + WIRE_START_G
        row("4 wire price", f"{prod} ({aws})", "test wall 60x10x30 mm", "wire cost per wall", g / 1000.0 * per_kg,
            "USD", "model: wire used x price per kg")

# LPBF on the desktop machine (PR 294): bed fill scaled by density from its AlSi10Mg figures.
RHO_ALSI10MG = 2.67      # g/cm3 (estimate, handbook)
LPBF_FILLS = {
    "desktop LPBF, 40 mm bed, 10 mm build": (30.0, "desktop-lpbf/fast-track/README.md (PR 294): a 10 mm build on "
                                                   "the 40 mm plate takes about 30 g of AlSi10Mg at a 1.8x dose"),
    "desktop LPBF, 25 mm sleeve, one load": (15.0, "desktop-lpbf/fast-track/README.md (PR 294): a 25 mm sleeve "
                                                   "takes 15 g loads"),
}
LPBF_REUSE = (0.80, 0.95)   # share of unfused single-alloy bed powder reusable after sieving (estimate)
for fill, (g_al, fbasis) in LPBF_FILLS.items():
    for alloy in ("CuNi 70/30 or 90/10", "NAB C95800"):
        rho = RHO[alloy][0]
        g = g_al * rho / RHO_ALSI10MG
        row("3 LPBF", fill, alloy, "bed powder per build", g, "g", f"model: {g_al:.0f} g x {rho}/{RHO_ALSI10MG}; "
            + fbasis)
part_cm3 = 1.0
for alloy in ("CuNi 70/30 or 90/10", "NAB C95800"):
    rho = RHO[alloy][0]
    g_bed = LPBF_FILLS["desktop LPBF, 40 mm bed, 10 mm build"][0] * rho / RHO_ALSI10MG
    row("3 LPBF", "10 mm density cube (near net)", alloy, "part mass", part_cm3 * rho, "g", "model")
    row("3 LPBF", "10 mm density cube (near net)", alloy, "part mass / bed powder", part_cm3 * rho / g_bed, "fraction",
        "model")
    row("3 LPBF", "10 mm density cube (near net)", alloy, "unfused powder reusable after sieving (low-high)",
        f"{(g_bed - part_cm3 * rho) * LPBF_REUSE[0]:.0f}-{(g_bed - part_cm3 * rho) * LPBF_REUSE[1]:.0f}", "g",
        "estimate: 80-95 % of unfused powder, same alloy only")
    # a 20-composition library on LPBF: one atomizer lot and one bed fill per composition
    lab_lpbf_g_per_kg = 1000.0 * OCT27_SUB250[0] * lab["LPBF 15-63"]
    g_sleeve = LPBF_FILLS["desktop LPBF, 25 mm sleeve, one load"][0] * rho / RHO_ALSI10MG
    row("3 LPBF", "20-composition library", alloy, "LPBF-window powder needed (20 bed fills)", 20 * g_bed, "g", "model")
    row("3 LPBF", "20-composition library", alloy, "atomizer charge needed at the Oct 27 yield",
        20 * g_bed / lab_lpbf_g_per_kg, "kg", "model: 20 fills / (g in 15-63 um per kg charged)")
    row("3 LPBF", "20-composition library, 25 mm sleeve", alloy, "LPBF-window powder needed (20 sleeve loads)",
        20 * g_sleeve, "g", "model")
    row("3 LPBF", "20-composition library, 25 mm sleeve", alloy, "atomizer charge needed at the Oct 27 yield",
        20 * g_sleeve / lab_lpbf_g_per_kg, "kg", "model: 20 loads / (g in 15-63 um per kg charged)")
row("3 LPBF", "test wall 60x10x30 mm", "desktop LPBF", "possible?", "no: the 30 mm build area is smaller than the wall",
    "", "desktop-lpbf/fast-track/README.md (PR 294): 30 mm build area on the 40 mm plate")
row("3 LPBF", "outside LPBF (Utah Aconity MIDI)", "any alloy", "bed fill", 1000.0, "g",
    "desktop-lpbf/fast-track/README.md (PR 294) table row H: about 1 kg fill, 0.25-1 kg per alloy with a "
    "reduced build volume")


def main():
    with CSV_OUT.open("w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=["section", "item", "case", "quantity", "value", "unit", "basis"])
        w.writeheader()
        w.writerows(ROWS)
    # short printout
    for r in ROWS:
        if r["section"] == "1 superheat" and r["quantity"] in ("1300 C minus liquidus", "margin at 1300 C",
                                                                "estimated liquidus (scaled ideal Cu-Ni + slopes)",
                                                                "fraction of a uniform composition grid", "Ni content"):
            print(f"{r['item'][:44]:44s} {r['case'][:22]:22s} {r['quantity'][:40]:40s} {r['value']}")
    for r in ROWS:
        if r["section"] == "2 size window" and ("ratio" in r["quantity"] or "per kg" in r["quantity"]
                                                or "window" in r["quantity"] or "share" in r["quantity"]):
            print(f"{r['item'][:44]:44s} {r['case'][:36]:36s} {r['value']}")
    for r in ROWS:
        if r["section"].startswith("3") and r["quantity"] in ("deposited mass", "powder fed through the nozzle",
                                                              "powder that must be on hand", "wire used (low-high)",
                                                              "bed powder per build", "atomizer charge needed at the "
                                                              "Oct 27 yield"):
            print(f"{r['section'][:12]:12s} {r['item'][:34]:34s} {r['case'][:34]:34s} {r['quantity'][:30]:30s} "
                  f"{r['value']}")
    print(f"wrote {CSV_OUT} ({len(ROWS)} rows)")


if __name__ == "__main__":
    main()
