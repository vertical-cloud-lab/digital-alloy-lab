"""How much LPBF-size powder one rePOWDER run gives of a new aluminum composition, and how many 200 W tests it feeds
(issue 450, the rePOWDER redo).

Inputs, each with its basis (also written to the JSON):
  - Published size distributions of ultrasonically atomized aluminum. Singh et al. 2025 (arXiv 2510.06446, Johns
    Hopkins) ran pure Al, Al-13Si, Al-33Cu and Al-33Mg on an AMAZEMET induction module with a BN-coated graphite
    crucible, a stopper ("sealing rod") and an overpressure pour onto a carbon-fiber-composite plate on a 60 kHz
    sonotrode. They report D10/D50/D90 by laser diffraction after sieving off particles and flakes over 300 um, and
    "approximately 80-90 % by weight" of the run under 300 um. Priyadarshi et al. 2024 (Addit. Manuf. 83, 104033,
    doi:10.1016/j.addma.2024.104033; AMAZEMET co-authors; the paper doesn't name the machine model) melted 250 g of
    99.9 % Al granules by induction in a graphite crucible at 800 C under argon, poured through a 0.5 mm nozzle at a
    200 mbar differential (about 50 cm3/min) onto a carbon-fiber plate at 60 kHz, and report Dv10/Dv50/Dv90 at 60, 75
    and 100 % input power and a yield that "consistently exceeded 80%". Yankin et al. 2025 (Sci. Rep.,
    doi:10.1038/s41598-025-06086-7) atomized AlSi12 wire with an arc on a 35 kHz ATO Lab+ (not a rePOWDER): D10
    38.7-44.7, D50 52.3-54.7, D90 66.4-72.7 um over seven parameter sets.
  - AMAZEMET's own d50 by sonotrode frequency (rePOWDER page, read 2026-12-15): 20 kHz 80-100 um, 40 kHz 45-60 um,
    60 kHz 35-45 um, and "up to 80 %" of the powder usable.
  - Lang's capillary-wave relation, d50 = 0.34 lambda with lambda = (8 pi sigma / (rho f^2))^(1/3) (Lang 1962,
    J. Acoust. Soc. Am. 34, 6, doi:10.1121/1.1909020), with liquid Al near its melting point: sigma 0.87 N/m (range
    0.80-0.91 across Al alloys and oxide states, estimate) and rho 2375 kg/m3 (handbook value for liquid Al at
    660 C).
  - Charge masses: see CHARGES below (each with its basis).

Model: each distribution is a split lognormal through its three quantiles (sigma below the median from D10/D50,
above it from D50/D90), so it passes exactly through the reported D10, D50 and D90; the mass fraction in a size cut is
then the difference of the two CDF values. This is an interpolation, not a fit to the full curve, and the tails
(under D10, over D90) are the least certain part.

Run:  python desktop-lpbf/200w-induction/models/atomizer_powder.py
Writes desktop-lpbf/200w-induction/out/atomizer_powder.json
"""
from __future__ import annotations

import json
import math
import pathlib

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE.parent / "out"

Z90 = 1.2815515655446004          # standard normal quantile at 0.90


def phi(z):
    return 0.5 * (1.0 + math.erf(z / math.sqrt(2.0)))


class SplitLogNormal:
    """A volume (mass) distribution through D10, D50 and D90 exactly."""

    def __init__(self, d10, d50, d90):
        self.d10, self.d50, self.d90 = d10, d50, d90
        self.s_lo = math.log(d50 / d10) / Z90
        self.s_hi = math.log(d90 / d50) / Z90

    def cdf(self, d):
        if d <= 0:
            return 0.0
        z = math.log(d / self.d50)
        return phi(z / (self.s_lo if z < 0 else self.s_hi))

    def frac(self, lo, hi):
        return max(0.0, self.cdf(hi) - self.cdf(lo))


# Published distributions (um). Singh's are of the under-300 um powder; Yankin's are as reported.
PSDS = {
    "pure Al, 60 kHz (Singh 2025)": dict(d=(42.0, 70.0, 159.0), basis="arXiv 2510.06446 Table 1; rePOWDER-type "
                                         "induction module, BN-coated graphite crucible, CFC plate, 60 kHz"),
    "Al-13Si, 60 kHz (Singh 2025)": dict(d=(44.0, 80.0, 162.0), basis="arXiv 2510.06446 Table 1"),
    "Al-33Cu, 60 kHz (Singh 2025)": dict(d=(45.0, 91.0, 194.0), basis="arXiv 2510.06446 Table 1"),
    "Al-33Mg, 60 kHz (Singh 2025)": dict(d=(66.0, 128.0, 230.0), basis="arXiv 2510.06446 Table 1"),
    "pure Al, 60 kHz, 60 % power (Priyadarshi 2024)": dict(d=(18.2, 31.8, 59.1), basis="doi:10.1016/j.addma.2024."
                                                           "104033 Table A3 (volume); 250 g granules, graphite crucible, "
                                                           "induction, 800 C, 0.5 mm nozzle, 200 mbar pour, CF plate"),
    "pure Al, 60 kHz, 75 % power (Priyadarshi 2024)": dict(d=(18.0, 32.4, 64.4), basis="as above, Table A3"),
    "pure Al, 60 kHz, 100 % power (Priyadarshi 2024)": dict(d=(21.3, 41.7, 82.8), basis="as above, Table A3"),
    "AlSi12, 35 kHz arc-wire (Yankin 2025), finest set": dict(d=(38.7, 52.3, 66.4), basis="doi:10.1038/s41598-025-"
                                                              "06086-7, ranges over seven sets; not a rePOWDER"),
    "AlSi12, 35 kHz arc-wire (Yankin 2025), coarsest set": dict(d=(44.7, 54.7, 72.7), basis="as above"),
}
SINGH_YIELD_SUB300 = (0.80, 0.90)    # "approximately 80-90 % by weight" under 300 um (Singh 2025, section 2.1)
# Priyadarshi 2024, section 2.3: "The yield from each process consistently exceeded 80%" (250 g charges, pure Al).
# Their PSD (Fig. 15) ends near 140 um, so the whole yield is treated as the powder the distribution describes.
PRIYADARSHI_YIELD = (0.80, 0.80)
# Which yield goes with which distribution when grams per run are computed.
YIELD_FOR = {"Singh": SINGH_YIELD_SUB300, "Priyadarshi": PRIYADARSHI_YIELD}

CUTS_UM = {"15-63": (15.0, 63.0), "20-63": (20.0, 63.0), "15-45": (15.0, 45.0), "under 45": (0.0, 45.0),
           "45-106 (DED-type)": (45.0, 106.0)}

# Lang's relation for liquid aluminum
SIGMA_AL = 0.87       # N/m near the melting point (estimate within 0.80-0.91)
SIGMA_RANGE = (0.80, 0.91)
RHO_AL_LIQ = 2375.0   # kg/m3 at 660 C (handbook value)
FREQS_KHZ = (20.0, 35.0, 40.0, 60.0, 80.0)
VENDOR_D50 = {20.0: (80.0, 100.0), 40.0: (45.0, 60.0), 60.0: (35.0, 45.0)}   # AMAZEMET rePOWDER page, 2026-12-15


def lang_d50_um(f_khz, sigma=SIGMA_AL, rho=RHO_AL_LIQ):
    f = f_khz * 1e3
    lam = (8.0 * math.pi * sigma / (rho * f * f)) ** (1.0 / 3.0)
    return 0.34 * lam * 1e6


# Powder a 200 W test uses (estimates from geometry; packing 0.5 of the alloy's 2.7 g/cm3 in a spread layer).
RHO_SOLID = 2.70      # g/cm3
PACK = 0.50           # spread-layer packing fraction (estimate; LPBF beds run about 0.4-0.6)


def layer_mass_g(area_mm2, spread_um, pack=PACK, rho=RHO_SOLID):
    return area_mm2 * spread_um * 1e-3 * 1e-3 * pack * rho


TESTS = {
    # name: (mass of powder the test consumes, g; how it was estimated)
    "one 60 um spread layer on a 20 x 20 mm hot-block face": (layer_mass_g(400.0, 60.0), "400 mm2 x 60 um x 0.5 x 2.7"),
    "one 60 um spread layer on a 25 mm round face": (layer_mass_g(math.pi / 4 * 25.0 ** 2, 60.0),
                                                     "491 mm2 x 60 um x 0.5 x 2.7"),
    "powder pile a hand spreader pushes across a 25 mm face (5-10x the layer, estimate)": (0.5, "estimate"),
    "a 10 mm calorimetry cup filled 1 mm deep": (math.pi / 4 * 10.0 ** 2 * 1.0e-3 * PACK * RHO_SOLID,
                                                 "78.5 mm2 x 1 mm x 0.5 x 2.7"),
    "FT-1's 25 mm sleeve, one load (fast-track README)": (15.0, "desktop-lpbf/fast-track/README.md: a 25 mm sleeve "
                                                                  "takes 15 g loads"),
}


def per_run(charge_g, psd, yield_sub300):
    sub300 = charge_g * yield_sub300
    return {cut: round(sub300 * psd.frac(*rng), 1) for cut, rng in CUTS_UM.items()}


def main(charges):
    out = dict(inputs=dict(psds={k: v for k, v in PSDS.items()}, singh_yield_sub300=SINGH_YIELD_SUB300,
                           priyadarshi_yield=PRIYADARSHI_YIELD,
                           cuts_um=CUTS_UM, sigma_al=SIGMA_AL, sigma_range=SIGMA_RANGE, rho_al_liq=RHO_AL_LIQ,
                           vendor_d50_um=VENDOR_D50, packing=PACK, rho_solid=RHO_SOLID, charges=charges))
    fr = {}
    for name, p in PSDS.items():
        s = SplitLogNormal(*p["d"])
        fr[name] = {cut: round(s.frac(*rng), 3) for cut, rng in CUTS_UM.items()}
        fr[name]["sigma_lo"] = round(s.s_lo, 3)
        fr[name]["sigma_hi"] = round(s.s_hi, 3)
    out["fraction_of_powder_in_cut"] = fr
    out["lang_d50_um"] = {f"{f:.0f} kHz": dict(
        d50=round(lang_d50_um(f), 1),
        d50_range=[round(lang_d50_um(f, SIGMA_RANGE[0]), 1), round(lang_d50_um(f, SIGMA_RANGE[1]), 1)],
        vendor_d50=VENDOR_D50.get(f)) for f in FREQS_KHZ}
    out["singh_d50_over_lang_60khz"] = {n: round(PSDS[n]["d"][1] / lang_d50_um(60.0), 2)
                                        for n in PSDS if "Singh" in n}
    runs = {}
    for cname, c in charges.items():
        runs[cname] = {}
        for name in PSDS:
            src = next((k for k in YIELD_FOR if k in name), None)
            if src is None:          # Yankin's arc-wire runs give no yield per charge
                continue
            s = SplitLogNormal(*PSDS[name]["d"])
            lo = per_run(c["g"], s, YIELD_FOR[src][0])
            hi = per_run(c["g"], s, YIELD_FOR[src][1])
            runs[cname][name] = {cut: [lo[cut], hi[cut]] for cut in CUTS_UM}
    out["grams_per_run"] = runs
    out["test_powder_g"] = {k: dict(g=round(v[0], 3), basis=v[1]) for k, v in TESTS.items()}
    return out


# The lab's generator is 40 kHz (atomizer-charge/repowder-reference/README.md section 6, branch
# claude/issue-222-20260925-0343), while the published aluminum distributions above are at 60 kHz. Lang's relation
# makes size scale as f^(-2/3), so a 60 kHz distribution moved to 40 kHz is (60/40)^(2/3) = 1.31x coarser at every
# quantile (estimate: it assumes the same alloy, flow and amplitude; AMAZEMET's own d50 ranges, 35-45 um at 60 kHz and
# 45-60 um at 40 kHz, differ by 1.29-1.33x).
F_LAB_KHZ = 40.0
SCALE_TO_LAB = (60.0 / F_LAB_KHZ) ** (2.0 / 3.0)

# Charge masses for aluminum in the lab's 225 cm3 crucible (README section 2).
CHARGES = {
    "169 g (the lab's Oct 21 and 22 runs of 4047)": dict(
        g=169.0, basis="atomizer-runs/runs.csv, branch claude/issue-219-20261125-2156"),
    "300 g (AMAZEMET's trainer: 250-300 g a round for Al)": dict(
        g=300.0, basis="atomizer-training/sop.md L173, branch claude/issue-124-20261003-0335"),
    "499 g (to the crucible's rim)": dict(
        g=499.0, basis="atomizer-charge/README.md, branch claude/issue-222-20260925-0343 (derived)"),
}
# Yield of the charge as powder (fraction): the published 0.8-0.9 (Singh 2025, Priyadarshi 2024) and about 0.5, the
# best a rePOWDER induction run gave for an Al-SiC composite (Jedynak et al. 2024, doi:10.21741/9781644903131-17, as
# Edison extracted it). The lab's own Al runs have no weighed yield.
YIELDS = (0.5, 0.8, 0.9)


# The lab's one measured distribution, from its own machine at 40 kHz: the Oct 27 C63000 bronze, D10/D50/D90 =
# 45.8/103.7/208.5 um by volume from SEM image analysis (atomizer-runs/2026-10-27-nab-k7m2q9/psd/results/summary.md,
# commit 80f3fa5d), and the pooled Oct 27 + Oct 28 sieving, 187.973 g under 63 um of 1,938.3 g charged
# (atomizer-runs/2026-10-27-nab-k7m2q9/provenance.md L27, commit 8320f136). Liquid bronze: surface tension about
# 1.2 N/m (estimate, 1.1-1.3) and 7500 kg/m3 (the casting model's value, an estimate).
BRONZE_OCT27_D = (45.8, 103.7, 208.5)
BRONZE_SIEVE_G = dict(under_63=187.973, charged=1938.3)
SIGMA_BRONZE = 1.2
SIGMA_BRONZE_RANGE = (1.1, 1.3)
RHO_BRONZE_LIQ = 7500.0


def lab_bronze_check():
    """How the lab's bronze compares with Lang, and what the same ratio would mean for aluminum at 40 kHz."""
    lang = lang_d50_um(F_LAB_KHZ, SIGMA_BRONZE, RHO_BRONZE_LIQ)
    lang_rng = [lang_d50_um(F_LAB_KHZ, s, RHO_BRONZE_LIQ) for s in SIGMA_BRONZE_RANGE]
    ratio = BRONZE_OCT27_D[1] / lang
    lang_al = lang_d50_um(F_LAB_KHZ)
    s = SplitLogNormal(*BRONZE_OCT27_D)
    # Aluminum at the same ratio to Lang, with the bronze's spread: every quantile scaled by lang_al / lang.
    k = lang_al / lang
    al = SplitLogNormal(*(d * k for d in BRONZE_OCT27_D))
    return dict(
        lang_bronze_d50_um_40khz=round(lang, 1),
        lang_bronze_d50_range_um=[round(x, 1) for x in lang_rng],
        measured_d50_over_lang=round(ratio, 2),
        measured_d50_over_lang_range=[round(BRONZE_OCT27_D[1] / x, 2) for x in sorted(lang_rng, reverse=True)],
        lang_al_over_bronze=round(k, 2),
        bronze_psd_fraction_under_63=round(s.frac(0.0, 63.0), 3),
        bronze_sieved_under_63_fraction_of_charge=round(BRONZE_SIEVE_G["under_63"] / BRONZE_SIEVE_G["charged"], 3),
        al_like_the_bronze=dict(d10_d50_d90_um=[round(d * k, 1) for d in BRONZE_OCT27_D],
                                fraction_15_63=round(al.frac(15.0, 63.0), 3),
                                fraction_20_63=round(al.frac(20.0, 63.0), 3),
                                grams_15_63_per_300g_by_yield=[round(300.0 * y * al.frac(15.0, 63.0), 0)
                                                               for y in YIELDS]),
        note="Aluminum scaled from the lab's bronze by Lang's (sigma/rho)^(1/3), keeping the bronze's spread "
             "(model; same flow and amplitude assumed)")


# Absorptivity of sieved AlSi10Mg powder fractions (Solyaev et al. 2025, arXiv:2507.23422v1, Table 3; a preprint).
# Single tracks on 60 um powder layers (30 um nominal at about 0.5 packing) on an aluminum substrate under argon, with
# an 80 um spot from a 400 W fiber laser; A fitted to where each fraction stops fusing. Each row: the fraction's d50 in
# the layer (um), then A from the scaling law at Pe < 2, from the scaling law at Pe > 2, and from finite elements.
SOLYAEV_A = (
    (28.1, 0.38, 0.35, 0.37),   # P1, under 20 um mesh
    (32.8, 0.31, 0.28, 0.33),   # P2, 20-32 um
    (41.4, 0.22, 0.22, 0.27),   # P3, 32-40 um
    (44.2, 0.22, 0.20, 0.26),   # P0, the unsieved commercial powder
    (51.5, 0.17, 0.15, 0.22),   # P4, 40-50 um
    (63.4, 0.11, 0.12, 0.16),   # P5, over 50 um
)
SIEVE_CUTS_FOR_A = {"15-63": (15.0, 63.0), "15-45": (15.0, 45.0)}
# Measured size over sieve opening. Solyaev's sieved fractions measured larger than their sieves (Table 1, layer
# samples, d10-d90): 35.5-48.3 um between the 32 and 40 um sieves, 43.7-60.6 um between 40 and 50 um, so about
# 1.1-1.2x. The size distributions here are measured sizes, so a real sieve cut sits that much coarser.
SIEVE_SIZE_FACTORS = (1.1, 1.2)


def solyaev_band(d50):
    """Lowest and highest of Solyaev's three fitted A at a powder d50, linear in d50, held flat past the ends."""
    xs = [r[0] for r in SOLYAEV_A]
    lo = [min(r[1:]) for r in SOLYAEV_A]
    hi = [max(r[1:]) for r in SOLYAEV_A]

    def interp(ys):
        if d50 <= xs[0]:
            return ys[0]
        if d50 >= xs[-1]:
            return ys[-1]
        for i in range(len(xs) - 1):
            if xs[i] <= d50 <= xs[i + 1]:
                t = (d50 - xs[i]) / (xs[i + 1] - xs[i])
                return ys[i] + t * (ys[i + 1] - ys[i])
        return ys[-1]

    return interp(lo), interp(hi)


def cut_median_um(s, lo, hi):
    """Mass median of the powder inside a sieve cut [lo, hi] (bisection on the split-lognormal CDF)."""
    target = 0.5 * (s.cdf(lo) + s.cdf(hi))
    a, b = max(lo, 1e-6), hi
    for _ in range(100):
        m = 0.5 * (a + b)
        if s.cdf(m) < target:
            a = m
        else:
            b = m
    return 0.5 * (a + b)


def sieved_cut_absorptivity():
    """d50 of each sieve cut of each 40 kHz aluminum distribution, and the absorptivity Solyaev measured at that d50.

    Estimate: it treats a cut of a coarse ultrasonic powder like a sieved fraction of gas-atomized AlSi10Mg of the
    same d50, and ignores the cut's spread and the powder's oxide and shape."""
    dists = {name + ", moved to 40 kHz": [x * SCALE_TO_LAB for x in p["d"]]
             for name, p in PSDS.items() if "Yankin" not in name}
    dists["aluminum like the lab's bronze (lab_bronze_check)"] = lab_bronze_check()["al_like_the_bronze"][
        "d10_d50_d90_um"]
    rows = []
    for name, d in dists.items():
        s = SplitLogNormal(*d)
        row = dict(psd=name, d10_d50_d90_um=[round(x, 1) for x in d])
        for cut, (lo, hi) in SIEVE_CUTS_FOR_A.items():
            m = cut_median_um(s, lo, hi)
            a_lo, a_hi = solyaev_band(m)
            row[cut] = dict(cut_d50_um=round(m, 1), A_band=[round(a_lo, 2), round(a_hi, 2)],
                            fraction_of_powder=round(s.frac(lo, hi), 3))
            for k in SIEVE_SIZE_FACTORS:
                mk = cut_median_um(s, lo * k, hi * k)
                ak_lo, ak_hi = solyaev_band(mk)
                row[cut][f"measured_size_{k:.1f}x_opening"] = dict(cut_d50_um=round(mk, 1),
                                                                    A_band=[round(ak_lo, 2), round(ak_hi, 2)])
        rows.append(row)
    return dict(source="Solyaev et al. 2025, arXiv:2507.23422v1, Table 3 (preprint): sieved AlSi10Mg, 60 um layers, "
                       "80 um spot",
                solyaev_table3=[dict(d50_um=r[0], A_scaling_pe_lt_2=r[1], A_scaling_pe_gt_2=r[2], A_fem=r[3])
                                for r in SOLYAEV_A],
                rows=rows,
                sieve_size_factors=list(SIEVE_SIZE_FACTORS),
                note="estimate: a sieve cut is treated like a sieved gas-atomized fraction of the same d50. The "
                     "plain rows cut the measured size distribution at the sieve openings; the measured_size rows "
                     "cut it at 1.1x and 1.2x the openings, as Solyaev's own sieved fractions measured (Table 1)")


def table_per_run(charges=None, cut="15-63"):
    """Grams in a size cut per charge, for each published distribution as published (60 kHz) and moved to 40 kHz."""
    charges = charges or CHARGES
    rows = []
    for name, p in PSDS.items():
        if "Yankin" in name:
            continue
        for fk, scale in (("60 kHz as published", 1.0), ("moved to 40 kHz", SCALE_TO_LAB)):
            d10, d50, d90 = (x * scale for x in p["d"])
            s = SplitLogNormal(d10, d50, d90)
            frac = s.frac(*CUTS_UM[cut])
            row = dict(psd=name, frequency=fk, d50_um=round(d50, 1), fraction_in_cut=round(frac, 3))
            for cname, c in charges.items():
                row[cname] = [round(c["g"] * y * frac, 0) for y in YIELDS]
            rows.append(row)
    return rows

if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    res = main(CHARGES)
    res["inputs"]["yields"] = YIELDS
    res["inputs"]["scale_60_to_40_khz"] = round(SCALE_TO_LAB, 3)
    res["grams_15_63_per_run_by_yield"] = table_per_run()
    res["grams_20_63_per_run_by_yield"] = table_per_run(cut="20-63")
    res["lab_bronze_check"] = lab_bronze_check()
    res["sieved_cut_absorptivity"] = sieved_cut_absorptivity()
    (OUT / "atomizer_powder.json").write_text(json.dumps(res, indent=1) + "\n")
    print(json.dumps({k: res[k] for k in ("fraction_of_powder_in_cut", "lang_d50_um", "singh_d50_over_lang_60khz",
                                          "test_powder_g", "lab_bronze_check")}, indent=1))
