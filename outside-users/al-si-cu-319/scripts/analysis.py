#!/usr/bin/env python3
"""Numbers behind the 319-type bar request (issue 480): rod fit, charge per run, runs, 15-63 um yield.

Everything this script reads is already in the repo or quoted from a pinned record, and every output
says whether it is a measurement, a calculation from measurements, a literature value or an estimate.

    python analysis.py            # writes ../data/*.csv and ../data/summary.json

Inputs
- ../../../feedstock-mechanisms/data/particles_all_lots.csv: SEM-segmented particles of 8 powder lots
  (7 Al lots, 1 NAB lot), with Miles-Lantuejoul edge weights (PR 226's pipeline, issue 456).
- NAB sieve weights for the pooled Oct 27 + Oct 28 runs (issue 219 comment 6509252104, PR 286's
  provenance record at 8320f13), restated below as constants.
- Crucible and rod numbers from the SOPs (PR 325/326; the training SOP at 93fdb54) and the scaled
  crucible model on branch claude/issue-222-20260925-0343 (atomizer-charge/), restated below.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OUT = HERE.parent / "data"
OUT.mkdir(exist_ok=True)
PARTICLES = ROOT / "feedstock-mechanisms" / "data" / "particles_all_lots.csv"

LO, HI = 15.0, 63.0  # the requested cut, um
SEED = 480

# ----------------------------------------------------------------------------------------------
# 1. Rod fit. Documented limits and the scaled crucible model (not a measurement of our crucible).
# ----------------------------------------------------------------------------------------------
BAR_1IN_MM = 25.4
BAR_3_4IN_MM = 19.05
SOP_MAX_FEED_DIAM_MM = 20.0  # "At most 20 mm across" (SOP PR 325/326, step 4.7); "Maximum diameter 20 mm
                             # (sealing rod to crucible wall)" (training SOP 93fdb54, from the pre-install call)
CRUCIBLE_CM3_QUOTED = 225.0  # AMAZEMET's specification (atomizer-charge/repowder-reference §2)
CRUCIBLE_BORE_MM = 57.0      # scaled from Indutherm GU500 Fig. 61 to 225 cm3; not measured
SEALING_ROD_MM = 12.6        # scaled, same drawing
ADAPTER_HALF_WIDTH_MM = 11.0  # rod adapter over the axis, scaled (least certain number)
ANNULUS_MM = (CRUCIBLE_BORE_MM - SEALING_ROD_MM) / 2  # 22.2 mm; AMAZEMET's engineer: "around 20 mm"


def fit_margins() -> pd.DataFrame:
    rows = []
    for name, d in [("1 in (25.4 mm) bar", BAR_1IN_MM), ("3/4 in (19.05 mm) bar", BAR_3_4IN_MM),
                    ("5/8 in (15.9 mm) bar", 15.875), ("Ø20 mm rod", 20.0)]:
        rows.append({
            "feed": name,
            "diameter_mm": d,
            "margin_to_sop_limit_mm": round(SOP_MAX_FEED_DIAM_MM - d, 2),
            "margin_in_scaled_annulus_mm": round(ANNULUS_MM - d, 2),
            "fits": "yes" if d <= SOP_MAX_FEED_DIAM_MM else "no",
        })
    return pd.DataFrame(rows)


def turned_down_loss(d_from: float, d_to: float) -> float:
    """Mass fraction of a round bar lost as chips when it is turned from d_from to d_to."""
    return 1 - (d_to / d_from) ** 2


def quartered_kerf_loss(d: float, kerf_mm: float) -> float:
    """Mass fraction lost to two perpendicular lengthwise saw cuts through a round bar of diameter d."""
    area = math.pi * d ** 2 / 4
    cut = 2 * kerf_mm * d - kerf_mm ** 2
    return cut / area


# ----------------------------------------------------------------------------------------------
# 2. Charge per run and runs needed.
# ----------------------------------------------------------------------------------------------
# Density of the 319-type alloy, computed by the rule of mixtures (specific volumes add; true for a
# mixture of Al solid solution, eutectic Si and Al2Cu to well under 1 %). Element densities at 20 C.
RHO_EL = {"Al": 2.699, "Si": 2.329, "Cu": 8.96, "Fe": 7.874, "Mn": 7.21, "Zn": 7.134, "Mg": 1.738}


def rule_of_mixtures(wt: dict[str, float]) -> float:
    al = 100 - sum(wt.values())
    spec = al / RHO_EL["Al"] + sum(w / RHO_EL[e] for e, w in wt.items())
    return 100 / spec


RHO_319_CASES = {
    "low (Si 7, Cu 3, no Fe/Zn)": rule_of_mixtures({"Si": 7.0, "Cu": 3.0}),
    "nominal (Si 6.5, Cu 3.5, Fe 0.5, Mn 0.3, Zn 0.5)": rule_of_mixtures(
        {"Si": 6.5, "Cu": 3.5, "Fe": 0.5, "Mn": 0.3, "Zn": 0.5}),
    "high (Si 6, Cu 4, Fe 1, Mn 0.5, Zn 1)": rule_of_mixtures(
        {"Si": 6.0, "Cu": 4.0, "Fe": 1.0, "Mn": 0.5, "Zn": 1.0}),
}
RHO_319 = 2.76  # g/cm3, the nominal case above (2.73-2.80 across the composition window)
RHO_NAB = 7.58  # g/cm3, C63000 handbook value (also used in feedstock-mechanisms/)

# Charges the lab has run (PR 286's runs.csv at 8320f13), in grams.
AL_CHARGES_G = {"2026-10-06 6063": 180.0, "2026-10-21 4047": 169.0, "2026-10-22 4047": 169.0}
NAB_CHARGES_G = {"2026-10-27": 1079.886, "2026-10-28": 858.421, "2026-11-05": 952.459,
                 "2026-11-10": 816.319, "2026-11-13": 815.989}
SOP_AL_CHARGE_G = (250.0, 300.0)  # SOP step 4.7; trainer: "a full crucible can kill the plate"
BAR_TOTAL_G = 5000.0
CUT_LOSS = 0.02  # saw kerf and facing on 3/4 in bar cut into ~125 mm pieces (estimate)


def charge_table() -> pd.DataFrame:
    rows = []
    for k, g in NAB_CHARGES_G.items():
        v = g / RHO_NAB
        rows.append({"run": f"NAB {k}", "charge_g": g, "solid_volume_cm3": round(v, 1),
                     "same_volume_of_319_g": round(v * RHO_319, 0)})
    for k, g in AL_CHARGES_G.items():
        rho = 2.66 if "4047" in k else 2.69
        v = g / rho
        rows.append({"run": f"Al {k}", "charge_g": g, "solid_volume_cm3": round(v, 1),
                     "same_volume_of_319_g": round(v * RHO_319, 0)})
    return pd.DataFrame(rows)


def runs_needed(charge_g: float, bar_g: float = BAR_TOTAL_G, cut_loss: float = CUT_LOSS) -> int:
    return math.ceil(bar_g * (1 - cut_loss) / charge_g)


# ----------------------------------------------------------------------------------------------
# 3. 15-63 um fractions from SEM (per lot) and from the NAB sieve weights.
# ----------------------------------------------------------------------------------------------
LOT_LABELS = {
    "k7m2q9": "NAB (C63000), Oct 27",
    "4yghtr": "Al 6063, Oct 6",
    "c3k0n5": "Al 4047, Oct 22",
    "abc57t": "Al, lot not recorded",
    "9fxeqt": "Al, lot not recorded",
    "09pol5": "Al, lot not recorded (Oct 28 images)",
    "by02uy": "Al, lot not recorded (Oct 28 images)",
    "lo7ty1": "Al, lot not recorded (Oct 28 images)",
}

# Pooled sieve weights of Oct 27 + Oct 28 NAB (g): issue 219 comment 6509252104.
NAB_SIEVE = {"lt63": 187.973, "63_250": 827.063, "gt250": 181.903, "skull": 732.034, "unaccounted": 9.337}
NAB_POOLED_CHARGE = 1938.307
NAB_OCT27_CHARGE = 1079.886
NAB_OCT27_LT250 = 984.585  # the lab's split (issue 219 comment 6509485831): Oct 28 gave ~3 % of it


def mass_fraction(x: np.ndarray, w: np.ndarray, lo: float, hi: float) -> float:
    m = w * x ** 3
    s = (x >= lo) & (x < hi)
    return float(m[s].sum() / m.sum())


def volume_quantile(x: np.ndarray, w: np.ndarray, q: float) -> float:
    o = np.argsort(x)
    x, m = x[o], (w * x ** 3)[o]
    c = np.cumsum(m) / m.sum()
    return float(np.interp(q, c, x))


def number_quantile(x: np.ndarray, w: np.ndarray, q: float) -> float:
    """Count-based quantile (edge-corrected weights). Lang's relation predicts this median, not the volume one."""
    o = np.argsort(x)
    x, n = x[o], w[o]
    c = np.cumsum(n) / n.sum()
    return float(np.interp(q, c, x))


def lot_table(n_boot: int = 2000) -> pd.DataFrame:
    d = pd.read_csv(PARTICLES)
    d = d[d.included == True].copy()  # noqa: E712  (counted particles, as in feedstock-mechanisms)
    rng = np.random.default_rng(SEED)
    rows = []
    for lot, g in d.groupby("lot"):
        x, w = g.ecd_um.to_numpy(), g.weight.to_numpy()
        est = mass_fraction(x, w, LO, HI)
        bs = []
        for _ in range(n_boot):
            i = rng.integers(0, len(x), len(x))
            bs.append(mass_fraction(x[i], w[i], LO, HI))
        fields = g.field.unique()
        fb = []
        if len(fields) > 1:
            for _ in range(n_boot):
                pick = rng.choice(fields, len(fields), replace=True)
                gg = pd.concat([g[g.field == f] for f in pick])
                fb.append(mass_fraction(gg.ecd_um.to_numpy(), gg.weight.to_numpy(), LO, HI))
        num = ((x >= LO) & (x < HI)).astype(float)
        rows.append({
            "lot": lot,
            "what": LOT_LABELS.get(lot, lot),
            "alloy": g.alloy.iloc[0],
            "particles": len(g),
            "fields": len(fields),
            "mass_pct_15_63": round(100 * est, 1),
            "mass_pct_15_63_ci_particles": f"{100*np.percentile(bs, 2.5):.1f}-{100*np.percentile(bs, 97.5):.1f}",
            "mass_pct_15_63_ci_fields": (f"{100*np.percentile(fb, 2.5):.1f}-{100*np.percentile(fb, 97.5):.1f}"
                                         if fb else "one field"),
            "number_pct_15_63": round(100 * float((num * w).sum() / w.sum()), 1),
            "mass_pct_lt15": round(100 * mass_fraction(x, w, 0, LO), 2),
            "mass_pct_gt63": round(100 * mass_fraction(x, w, HI, 1e9), 1),
            "mass_pct_gt250": round(100 * mass_fraction(x, w, 250, 1e9), 1),
            "vol_d10_um": round(volume_quantile(x, w, 0.10), 1),
            "vol_d50_um": round(volume_quantile(x, w, 0.50), 1),
            "vol_d90_um": round(volume_quantile(x, w, 0.90), 1),
            "num_d50_um": round(number_quantile(x, w, 0.50), 1),
            "min_ecd_um": round(float(x.min()), 1),
            "max_ecd_um": round(float(x.max()), 0),
            "basis": "measurement (SEM, of the powder on one stub; not of the charge)",
        })
    t = pd.DataFrame(rows)
    order = ["k7m2q9", "4yghtr", "c3k0n5", "abc57t", "9fxeqt", "09pol5", "by02uy", "lo7ty1"]
    return t.set_index("lot").loc[order].reset_index()


def nab_sieve() -> dict:
    s = NAB_SIEVE
    lt250 = s["lt63"] + s["63_250"]
    share_lt63_of_lt250 = s["lt63"] / lt250
    oct27_lt63 = share_lt63_of_lt250 * NAB_OCT27_LT250
    return {
        "pooled_charge_g": NAB_POOLED_CHARGE,
        "pooled_lt63_pct_of_charge": round(100 * s["lt63"] / NAB_POOLED_CHARGE, 1),
        "pooled_lt250_pct_of_charge": round(100 * lt250 / NAB_POOLED_CHARGE, 1),
        "pooled_atomized_pct_of_charge": round(100 * (lt250 + s["gt250"]) / NAB_POOLED_CHARGE, 1),
        "lt63_pct_of_lt250_powder": round(100 * share_lt63_of_lt250, 1),
        "oct27_lt250_pct_of_charge": round(100 * NAB_OCT27_LT250 / NAB_OCT27_CHARGE, 1),
        "oct27_lt63_pct_of_charge_est": round(100 * oct27_lt63 / NAB_OCT27_CHARGE, 1),
        "basis": "measurement (sieve weights), with the Oct 27/28 split estimated by the lab",
    }


# ----------------------------------------------------------------------------------------------
# 4. Droplet size by Lang's capillary-wave relation (literature relation, used as a scaling only).
# ----------------------------------------------------------------------------------------------
def lang_d50_um(sigma: float, rho_liq: float, f_hz: float) -> float:
    """Median droplet diameter, d = 0.34 (8 pi sigma / (rho f^2))^(1/3) (Lang 1962, J. Acoust. Soc. Am.
    34, 6, doi:10.1121/1.1909020). SI units in, um out."""
    return 0.34 * (8 * math.pi * sigma / (rho_liq * f_hz ** 2)) ** (1 / 3) * 1e6


LIQ = {  # surface tension (N/m) and liquid density (kg/m3) near the pour, handbook-level estimates
    "319-type Al-Si-Cu": (0.85, 2500.0),
    "NAB (C63000)": (1.25, 6900.0),
}


def lang_table() -> pd.DataFrame:
    rows = []
    for alloy, (s, r) in LIQ.items():
        for f in (20e3, 40e3, 60e3):
            rows.append({"alloy": alloy, "frequency_kHz": int(f / 1e3),
                         "lang_d50_um": round(lang_d50_um(s, r, f), 0),
                         "basis": "literature relation (Lang 1962) with estimated melt properties"})
    return pd.DataFrame(rows)


# Published ultrasonic Al size distributions, scaled to the lab's 40 kHz (calculation on literature values). Each is a
# volume (mass) Dv10/Dv50/Dv90 from laser diffraction, fitted with a log-normal and scaled by Lang's f^(-2/3) and
# (sigma/rho)^(1/3) to a 319-type melt at 40 kHz. "to_powder" is the published share of the charge that became powder.
PUBLISHED_AL = [
    {"source": "Priyadarshi 2024, pure Al, CF plate, 60 % power", "doi": "10.1016/j.addma.2024.104033",
     "f_khz": 60, "dv": (18.2, 31.8, 59.1), "to_powder": 0.80, "melt": (0.87, 2375.0)},
    {"source": "Priyadarshi 2024, pure Al, CF plate, 100 % power", "doi": "10.1016/j.addma.2024.104033",
     "f_khz": 60, "dv": (21.3, 41.7, 82.8), "to_powder": 0.80, "melt": (0.87, 2375.0)},
    {"source": "Singh 2026, Al-13Si, CFC plate", "doi": "10.1007/978-3-032-13832-3_51",
     "f_khz": 60, "dv": (44.0, 80.0, 162.0), "to_powder": 0.85, "melt": (0.85, 2450.0)},
    {"source": "Singh 2026, pure Al, CFC plate", "doi": "10.1007/978-3-032-13832-3_51",
     "f_khz": 60, "dv": (42.0, 70.0, 159.0), "to_powder": 0.85, "melt": (0.87, 2375.0)},
]


def lognormal_share(dv: tuple[float, float, float], lo: float = 15.0, hi: float = 63.0, scale: float = 1.0) -> float:
    """Mass share in [lo, hi] for a log-normal through Dv10 and Dv90 with median Dv50, all sizes times scale."""
    from statistics import NormalDist
    d10, d50, d90 = (scale * d for d in dv)
    s = (math.log(d90) - math.log(d10)) / (2 * 1.2815516)
    nd = NormalDist()
    return nd.cdf((math.log(hi) - math.log(d50)) / s) - nd.cdf((math.log(lo) - math.log(d50)) / s)


def published_al_at_40khz() -> list[dict]:
    s319, r319 = LIQ["319-type Al-Si-Cu"]
    rows = []
    for r in PUBLISHED_AL:
        s, rho = r["melt"]
        k = lang_d50_um(s319, r319, 40e3) / lang_d50_um(s, rho, r["f_khz"] * 1e3)
        share = lognormal_share(r["dv"], scale=k)
        rows.append({"source": r["source"], "doi": r["doi"], "published_kHz": r["f_khz"],
                     "published_Dv10_50_90_um": list(r["dv"]), "scale_to_319_at_40kHz": round(k, 3),
                     "powder_share_15_63_at_40kHz": round(share, 3),
                     "published_share_of_charge_to_powder": r["to_powder"],
                     "charge_share_15_63_at_40kHz": round(share * r["to_powder"], 3),
                     "basis": "calculation on literature values (log-normal fit, Lang scaling)"})
    return rows


# ----------------------------------------------------------------------------------------------
# 5. Yield scenarios and bar mass for 3 kg in 15-63 um.
# ----------------------------------------------------------------------------------------------
TARGET_G = 3000.0


def lang_scaled_nab_fraction(lots_csv: Path = PARTICLES) -> tuple[float, float]:
    """Share of NAB's SEM mass in 15-63 um after its sizes are scaled up by the Lang ratio (Al/NAB),
    divided by the unscaled share: how much of NAB's in-range mass an Al melt would keep."""
    d = pd.read_csv(lots_csv)
    g = d[(d.included == True) & (d.lot == "k7m2q9")]  # noqa: E712
    x, w = g.ecd_um.to_numpy(), g.weight.to_numpy()
    ratio = lang_d50_um(*LIQ["319-type Al-Si-Cu"], 40e3) / lang_d50_um(*LIQ["NAB (C63000)"], 40e3)
    return ratio, mass_fraction(x, w, LO / ratio, HI / ratio) / mass_fraction(x, w, LO, HI)


# Re-melting the oversize in cups turned from the same bar (the Oct 2 method). Cups and plugs as made and
# thin-walled, from atomizer-charge/README.md "Composition spread" (branch claude/issue-222-20260925-0343):
# 2.750 in cup; as made: 1/2 in drill 2.25 in deep, plug 0.5625 in long, cup + plug 38.7 g of 6063, 8.8 g of
# powder when full; thin: 5/8 in drill, 1/4 in plug, 26.8 g, 15.9 g. Powder at 1.60 g/cm3 tapped. Every piece
# takes its length plus ~3 mm of bar for kerf and facing (same README, "Bar budget").
REMELT_RECOVERY = 0.6  # share of re-melted powder that ends up in the pour (estimate: 60-83 % for Al chips
                       # without flux, ~90 % with good argon practice, powder worse; Edison review in atomizer-charge/)
RHO_6063 = 2.70
INCH = 25.4
CUPS = {  # name: (cup length in, plug length in, cup + plug metal g in 6063, powder g when full)
    "as made (.120 in wall)": (2.750, 0.5625, 38.7, 8.8),
    "thin (.060 in wall)": (2.750, 0.250, 26.8, 15.9),
}
CUP_POWDER_SHARE = {k: v[3] / (v[3] + v[2]) for k, v in CUPS.items()}


def cup_route(e: float = REMELT_RECOVERY, allowance_mm: float = 3.0, bar_mm: float = 19.05) -> dict:
    """Per cup charge: bar used (cup and plug stock plus allowances, all from the 3/4-inch bar), metal charged,
    powder carried, and the in-range output per gram of bar relative to charging the same bar as plain slugs
    (which lose CUT_LOSS to saw cuts). The powder is free (oversize from earlier runs); the bored-out metal
    leaves as chips."""
    area_cm2 = math.pi / 4 * (bar_mm / 10) ** 2
    out = {}
    for name, (cup_in, plug_in, metal_6063_g, powder_g) in CUPS.items():
        stock_mm = cup_in * INCH + plug_in * INCH + 2 * allowance_mm
        bar_g = area_cm2 * stock_mm / 10 * RHO_319
        metal_g = metal_6063_g * RHO_319 / RHO_6063
        chips_g = bar_g - metal_g
        rel = (metal_g + e * powder_g) / ((1 - CUT_LOSS) * bar_g)
        rel_chips_back = (metal_g + e * powder_g + e * chips_g) / ((1 - CUT_LOSS) * bar_g)
        out[name] = {"bar_g_per_cup": round(bar_g, 1), "metal_g_per_cup": round(metal_g, 1),
                     "chips_g_per_cup": round(chips_g, 1), "powder_g_per_cup": powder_g,
                     "in_range_output_per_g_bar_vs_plain": round(rel, 2),
                     "same_if_chips_recharged_at_e": round(rel_chips_back, 2)}
    return out


# Tuned setup (PR 481): the recommended fine-Al setup (1.5:1 reducing booster, Mo plate, slow pour, plate height set
# by the gauge). No Al run has used it cleanly; Oct 22 (4047, c3k0n5) came closest. Its size spread, with the count
# median brought to Lang's value (as it was in the runs that atomized properly: 6063 at 60 um, NAB at 47 against 48),
# sets the in-range share of the powder; the share of the charge atomized is the trainer's best reduced-booster run
# ("about 90 %") and NAB Oct 27 (91 % below 250 um, measured).
TUNED_POWDER_SHARE = 0.90
TUNED_SHAPE_LOT = "c3k0n5"


def lot_scaled_to_lang(lot: str, lots_csv: Path = PARTICLES) -> dict:
    """Mass shares of a measured lot (SEM) after scaling its sizes so the count median sits at Lang's 59 um
    (calculation)."""
    d = pd.read_csv(lots_csv)
    g = d[(d.included == True) & (d.lot == lot)]  # noqa: E712
    x, w = g.ecd_um.to_numpy(), g.weight.to_numpy()
    n50 = number_quantile(x, w, 0.5)
    k = lang_d50_um(*LIQ["319-type Al-Si-Cu"], 40e3) / n50
    xs = x * k
    return {"lot": lot, "count_d50_um": round(n50, 1), "scale": round(k, 3),
            "in_range": round(mass_fraction(xs, w, LO, HI), 4), "lt15": round(mass_fraction(xs, w, 0, LO), 5),
            "gt250": round(mass_fraction(xs, w, 250, 1e9), 4)}


def scenarios(lots: pd.DataFrame, sieve: dict) -> tuple[pd.DataFrame, float, dict]:
    nab = lots.set_index("lot").loc["k7m2q9"]
    sem_bias = (nab.mass_pct_15_63 / (100 - nab.mass_pct_gt250) * 100) / sieve["lt63_pct_of_lt250_powder"]
    l6063 = lots.set_index("lot").loc["4yghtr"].mass_pct_15_63
    l4047 = lots.set_index("lot").loc["c3k0n5"].mass_pct_15_63
    ratio, keep = lang_scaled_nab_fraction()
    mid = sieve["oct27_lt63_pct_of_charge_est"] / 100 * keep
    tuned_lots = {lot: lot_scaled_to_lang(lot) for lot in (TUNED_SHAPE_LOT, "4yghtr", "abc57t")}
    t_share = tuned_lots[TUNED_SHAPE_LOT]["in_range"]
    tuned = round(TUNED_POWDER_SHARE * t_share / 0.05) * 0.05
    extra = {"lang_ratio_al_over_nab": round(ratio, 3), "nab_in_range_kept_after_scaling": round(keep, 3),
             "mid_unrounded_pct": round(100 * mid, 1), "tuned_lots_scaled_to_lang": tuned_lots,
             "tuned_powder_share": TUNED_POWDER_SHARE,
             "tuned_unrounded_pct": round(100 * TUNED_POWDER_SHARE * t_share, 1)}
    cases = [
        ("low", 0.05,
         f"The lab's Al runs as they are. SEM puts {l4047:.0f} % (4047) and {l6063:.0f} % (6063) of the collected powder in "
         f"15-63 um. On NAB the same method put {sem_bias:.1f}x more of the powder below 63 um than the sieve did, "
         "though its field-to-field spread covers the sieve value. "
         "No Al run has been weighed, and the logs say most made little powder. 5 % assumes the restart fixes get "
         "most of the charge through the plate; without them it would be 1-4 %."),
        ("mid", round(mid, 3),  # 10.1 %, as recycle.py uses; shown rounded to 10 %
         f"The lab's best weighed run, NAB on Oct 27: {sieve['oct27_lt63_pct_of_charge_est']:.0f} % of the charge below 63 um "
         f"by sieve. At 40 kHz an Al-Si-Cu melt makes droplets {ratio:.2f}x larger than NAB (Lang), which keeps "
         f"{100*keep:.0f} % of that: {100*mid:.0f} % of the bar."),
        ("tuned", round(tuned, 2),
         f"The recommended fine-Al setup, not yet run cleanly here: 1.5:1 reducing booster, Mo plate, slow pour, plate "
         f"height set by the gauge. Oct 22 (4047), on that booster and a small Mo plate, is the closest Al run and the only counted lot from it; its size spread, with "
         f"the count median at Lang's 59 um, puts {100*t_share:.1f} % of the powder in 15-63 um (calculation; the 6063 "
         f"and abc57t spreads give {100*tuned_lots['4yghtr']['in_range']:.0f} and "
         f"{100*tuned_lots['abc57t']['in_range']:.0f} %). Times {100*TUNED_POWDER_SHARE:.0f} % of the charge atomized "
         f"(the trainer's best reduced-booster run; NAB Oct 27): {100*TUNED_POWDER_SHARE*t_share:.1f} %, rounded to 20 %."),
        ("high", 0.30,
         "Literature, not yet done here: a tuned ultrasonic process for Al alloys. Al-10Cu on a rePOWDER had d50 "
         "65 um and D10 36 um (Dyal Ukabhai 2025), so a little under half of it below 63 um (47 % by interpolation); those "
         "sizes were measured on polished cross-sections, which read low, so 40 % is used. CuAl9.5Fe on a rePOWDER "
         "turned 77 % of its charge into powder (Mueller 2023). 0.40 x 0.77 = 0.31. Published Al powders from AMAZEMET "
         "machines scaled to 40 kHz bracket it: 14-21 % of the charge (Singh 2026) to 49-65 % (Priyadarshi 2024) "
         "(calculation, published_al_scaled_to_40khz)."),
    ]
    rows = []
    for name, y, why in cases:
        rows.append({
            "estimate": name,
            "yield_15_63_pct_of_bar_charged": round(100 * y, 0),
            "in_range_kg_from_5kg": round(BAR_TOTAL_G * (1 - CUT_LOSS) * y / 1000, 2),
            "bar_kg_for_3kg": round(TARGET_G / (y * (1 - CUT_LOSS)) / 1000, 0),
            "reasoning": why,
        })
    return pd.DataFrame(rows), sem_bias, extra


def main() -> None:
    fits = fit_margins()
    fits.to_csv(OUT / "rod_fit.csv", index=False)

    charges = charge_table()
    charges.to_csv(OUT / "charges_run_so_far.csv", index=False)

    lots = lot_table()
    lots.to_csv(OUT / "psd_15_63_by_lot.csv", index=False)
    sieve = nab_sieve()

    lang = lang_table()
    lang.to_csv(OUT / "lang_d50.csv", index=False)

    sc, sem_bias, extra = scenarios(lots, sieve)
    sc.to_csv(OUT / "yield_scenarios.csv", index=False)

    runs = {f"{int(c)} g": runs_needed(c) for c in (170, 250, 300, 400)}
    summary = {
        "rod_fit": {
            "sop_max_feed_diameter_mm": SOP_MAX_FEED_DIAM_MM,
            "scaled_annulus_mm": round(ANNULUS_MM, 1),
            "one_inch_fits": False,
            "turn_1in_to_3_4in_loss_pct": round(100 * turned_down_loss(25.4, 19.05), 1),
            "turn_1in_to_20mm_loss_pct": round(100 * turned_down_loss(25.4, 20.0), 1),
            "quarter_1in_bandsaw_kerf_loss_pct_1p5mm": round(100 * quartered_kerf_loss(25.4, 1.5), 1),
        },
        "density_319_g_cm3": {k: round(v, 3) for k, v in RHO_319_CASES.items()},
        "density_used_g_cm3": RHO_319,
        "charges_run_so_far": charges.to_dict(orient="records"),
        "charge_per_run_g": {"plan": 300, "low": 250, "stretch": 400,
                             "al_runs_so_far": "169-180"},
        "bar_g": BAR_TOTAL_G,
        "cut_loss_fraction": CUT_LOSS,
        "runs_for_5kg": runs,
        "nab_sieve": sieve,
        "sem_overcount_of_fines_vs_sieve_nab": round(float(sem_bias), 2),
        "lots": lots.to_dict(orient="records"),
        "lang_d50_um": lang.to_dict(orient="records"),
        "yield_scenarios": sc.to_dict(orient="records"),
        "mid_estimate_working": extra,
        "cup_powder_share": {k: round(v, 3) for k, v in CUP_POWDER_SHARE.items()},
        "remelt_recovery_assumed": REMELT_RECOVERY,
        "cup_route": cup_route(),
        "published_al_scaled_to_40khz": published_al_at_40khz(),
        "lt15_mass_pct_range": [float(lots.mass_pct_lt15.min()), float(lots.mass_pct_lt15.max())],
        "smallest_counted_ecd_um": [float(lots.min_ecd_um.min()), float(lots.min_ecd_um.max())],
    }
    (OUT / "summary.json").write_text(json.dumps(summary, indent=2))

    pd.set_option("display.width", 250, "display.max_columns", 30, "display.max_colwidth", 60)
    print(fits.to_string(index=False), "\n")
    print({k: round(v, 3) for k, v in RHO_319_CASES.items()})
    print(charges.to_string(index=False), "\n")
    print("runs for 5 kg:", runs)
    print(json.dumps(summary["rod_fit"], indent=1))
    print(lots.drop(columns=["basis"]).to_string(index=False), "\n")
    print(json.dumps(sieve, indent=1))
    print("SEM over-count of NAB fines vs sieve:", round(float(sem_bias), 2))
    print(lang.to_string(index=False), "\n")
    print(sc.drop(columns=["reasoning"]).to_string(index=False))
    print(extra)
    print(json.dumps(summary["cup_route"], indent=1))


if __name__ == "__main__":
    main()
