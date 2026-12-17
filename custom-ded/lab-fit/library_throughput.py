#!/usr/bin/env python
"""Composition-library throughput for the Cu-Ni-Al-Fe-Mn design space (issue 469).

Compares four ways to make test material for many compositions:
  (a)  DED graded wall   - in-situ mixing from master-powder feeders, composition stepped layer by layer
  (a') DED thin graded wall (one bead wide), same steps, hardness/EDS/microstructure only
  (b)  DED discrete pads - in-situ mixing, one pad per composition, purge between pads
  (c)  LPBF pre-alloyed  - one atomizer lot per composition, one bed fill per composition
  (d)  DED pre-alloyed   - one atomizer lot per composition, fed from one hopper

and checks which master-powder sets span the design box
(Ni 0-30, Al 0-9.5, Fe 0-4.5, Mn 0-4 wt%, balance Cu) with 2, 3, 4 or 5 feeders.

Every input is in ASSUMPTIONS / MASTERS below with its source or the word "estimate".
Run:  /tmp/venv312/bin/python custom-ded/lab-fit/library_throughput.py
Writes custom-ded/lab-fit/library_throughput_out.md (tables quoted in alloy-discovery.md).
"""
from __future__ import annotations

import math
from pathlib import Path

import numpy as np
from scipy.optimize import nnls

HERE = Path(__file__).resolve().parent

# ----------------------------------------------------------------------------------------------
# Assumptions (g, cm3, min, h). "estimate" = engineering estimate, not a sourced number.
# ----------------------------------------------------------------------------------------------
A = dict(
    rho=8.94,  # g/cm3, C71500/C70600 (Aviva datasheets, as in feedstock.md); NAB C95800 is 7.64 -> x0.855
    # shared geometries (as deposited, before machining), estimate, same as feedstock.md
    pad_mm=(15.0, 15.0, 8.0),          # machined to ~12 x 12 x 6 mm: density, HV, corrosion, conductivity
    pads_per_plate=20,
    wall_mm=(60.0, 10.0, 40.0),        # graded wall, 10 steps of 4 mm
    thin_wall_mm=(60.0, 2.0, 40.0),    # one bead wide (Karnati 2019 built nominal 2 mm walls)
    n_steps=10,
    layer_mm=0.35,                     # estimate (Karnati 2019 planned 0.15 mm layers at 15 g/min, 2 mm spot)
    remelt_fraction=0.40,              # share of each layer's melt that is the previous layer, estimate
    # DED feed and time, estimate unless noted
    feed_g_min=6.0,                    # total feed, all feeders; range 2-15 (MX-Lab 0.03-2 g/min per PR 245
                                       # survey; Karnati 2019 used ~15 g/min at 1 kW)
    duty_pad=0.6,                      # share of build time the beam is on (interlayer dwell on small pads)
    duty_wall=0.7,
    switch_s=60.0,                     # purge to a catch cup while feed ratios settle, per composition change
    heel_g=30.0,                       # unusable heel per hopper per campaign (shared estimate, feedstock.md)
    plate_change_h=0.75,               # open, cool, swap plate, re-purge chamber
    day_h=8.0,
    day_overhead_h=1.5,                # morning purge to <1000 ppm O2 (~0.5 h, robots.md), warm-up, shutdown
    n_feeders=4,
    # atomizer yields per kg charged, lab C63000 lot k7m2q9 (feedstock.md section 3, model on measured PSD)
    yield_ded=0.632,                   # 45-150 um
    yield_lpbf=0.208,                  # 15-63 um
    min_lot_kg=0.5,                    # ultrasonic-atomizer lots ~0.5 kg (PR 245 survey); the lab charged ~1 kg
    atomizer_runs_per_day=(1.0, 2.0),  # estimate; the lab made 5 runs Oct 27 - Nov 13 (feedstock.md)
    # LPBF (desktop LPBF fast track, PR 294, scaled to Cu by feedstock.md section 8)
    lpbf_bed_g=100.0,                  # one Cu-alloy bed fill on the 40 mm plate (50 g in the 25 mm sleeve)
    lpbf_builds_per_day=2.0,           # estimate: build + powder change + cleanout between alloys
)
CE_LIST = (0.30, 0.50, 0.70)

# Master powders: wt% [Ni, Al, Fe, Mn], balance Cu (other elements ignored).
# liq = liquidus (C); 'buy' = must be bought because the rePOWDER's 1,300 C module leaves <150 C superheat.
MASTERS = {
    "Cu":        dict(c=[0, 0, 0, 0],        liq=1085, src="pure Cu; feedstock.md table"),
    "C70600":    dict(c=[10, 0, 1.4, 0.5],   liq=1150, src="CuNi 90/10 mid-spec (Ni 9-11, Fe 1.0-1.8, Mn <=1); feedstock.md"),
    "C71500":    dict(c=[31, 0, 0.7, 0.5],   liq=1240, src="CuNi 70/30 mid-spec (Ni 29-33, Fe 0.4-1.0, Mn <=1); feedstock.md"),
    "Monel400":  dict(c=[66, 0, 1.2, 1.0],   liq=1350, src="Ni 63-70, Cu 28-34, Fe <=2.5, Mn <=2 (High Temp Metals); "
                                                         "liquidus ~1,350 C estimate"),
    "Ni":        dict(c=[100, 0, 0, 0],      liq=1455, src="elemental Ni; porosity in Cu blends (Karnati 2019)"),
    "C95800":    dict(c=[4.5, 9.0, 4.0, 1.2], liq=1060, src="NAB mid-spec (Al 8.5-9.5, Fe 3.5-4.5, Ni 4-5, Mn 0.8-1.5); "
                                                          "feedstock.md"),
    "CuAl9.5Fe1": dict(c=[0, 9.5, 1.0, 0],   liq=1045, src="gas-atomized Al-bronze (Metco 51NS type, Uhlmann 2024); "
                                                         "liquidus estimate"),
    "AlCu50":    dict(c=[0, 50, 0, 0],       liq=600,  src="Al-50Cu foundry master alloy; liquidus ~600 C estimate "
                                                         "(Cu-Al binary)"),
    "Al":        dict(c=[0, 100, 0, 0],      liq=660,  src="elemental Al; low density, combustible dust"),
    "CuMn30":    dict(c=[0, 0, 0, 30],       liq=880,  src="Cu-30Mn foundry master alloy; liquidus ~880 C estimate "
                                                         "(Cu-Mn binary)"),
    "CuFe5Mn5":  dict(c=[0, 0, 5, 5],        liq=1350, src="hypothetical Cu-Fe-Mn master (task example); Fe-bearing Cu "
                                                         "liquidus rises steeply, estimate"),
    "FeMn":      dict(c=[0, 0, 53, 47],      liq=1450, src="premix of Fe and Mn powders at the box's 4.5:4 ratio, estimate"),
    "Fe":        dict(c=[0, 0, 100, 0],      liq=1538, src="elemental Fe"),
}

SETS = {
    # 2 feeders: a line
    "2: C71500 + C95800": ["C71500", "C95800"],
    "2: Cu + C71500": ["Cu", "C71500"],
    # 3 feeders: a triangle
    "3: Cu + C71500 + C95800": ["Cu", "C71500", "C95800"],
    "3: Cu + Monel400 + C95800": ["Cu", "Monel400", "C95800"],
    # 4 feeders: a tetrahedron (3-D slice of the 4-D box)
    "4: Cu + C71500 + CuAl9.5Fe1 + CuFe5Mn5 (task example)": ["Cu", "C71500", "CuAl9.5Fe1", "CuFe5Mn5"],
    "4: Cu + Monel400 + AlCu50 + C95800": ["Cu", "Monel400", "AlCu50", "C95800"],
    "4: Cu + Monel400 + AlCu50 + FeMn": ["Cu", "Monel400", "AlCu50", "FeMn"],
    # 5 feeders: the full box
    "5: Cu + Monel400 + AlCu50 + Fe + CuMn30": ["Cu", "Monel400", "AlCu50", "Fe", "CuMn30"],
    "5: Cu + C71500 + AlCu50 + Fe + CuMn30": ["Cu", "C71500", "AlCu50", "Fe", "CuMn30"],
    "5: Cu + Ni + Al + Fe + CuMn30 (elemental)": ["Cu", "Ni", "Al", "Fe", "CuMn30"],
}

BOX_LO = np.array([0.0, 0.0, 0.0, 0.0])
BOX_HI = np.array([30.0, 9.5, 4.5, 4.0])
REFS = {
    "C70600": [10, 0, 1.4, 0.5],
    "C71500": [31, 0, 0.7, 0.5],
    "C95800": [4.5, 9.0, 4.0, 1.2],
    "C63000": [5.0, 10.0, 3.0, 0.5],
    "max corner": [30, 9.5, 4.5, 4.0],
}


def vol_cm3(dims_mm):
    return float(np.prod(dims_mm)) / 1000.0


# ----------------------------------------------------------------------------------------------
# 1. Mixing: can a set of masters reach a target? (non-negative mix fractions that sum to 1)
# ----------------------------------------------------------------------------------------------
def mix(target, names, w_sum=100.0):
    M = np.array([MASTERS[n]["c"] for n in names], dtype=float).T  # 4 x k
    Aug = np.vstack([M, w_sum * np.ones(M.shape[1])])
    b = np.concatenate([np.asarray(target, float), [w_sum]])
    w, _ = nnls(Aug, b)
    err = M @ w - np.asarray(target, float)
    return w, err


def coverage(names, n=6000, tol=0.5, seed=1):
    rng = np.random.default_rng(seed)
    pts = BOX_LO + (BOX_HI - BOX_LO) * rng.random((n, 4))
    ok = 0
    for p in pts:
        w, err = mix(p, names)
        if np.max(np.abs(err)) <= tol and abs(w.sum() - 1) < 1e-3:
            ok += 1
    return ok / n


def max_al_at_ni30(names):
    best = 0.0
    for al in np.linspace(0, 9.5, 96):
        w, err = mix([30, al, 0, 0], names)
        # Fe, Mn free (any value inside the box): only Ni and Al must match
        M = np.array([MASTERS[x]["c"] for x in names], float).T
        got = M @ w
        if abs(got[0] - 30) <= 0.5 and abs(got[1] - al) <= 0.5 and got[2] <= 4.5 and got[3] <= 4.0:
            best = al
    return best


# ----------------------------------------------------------------------------------------------
# 2. Graded-wall transition length (remelt mixing, first-order) and feeder response
# ----------------------------------------------------------------------------------------------
def layers_to_settle(remelt, frac=0.05):
    # layer n composition = (1-r)*new + r*(layer n-1): residual of old composition decays as r^n
    return math.log(frac) / math.log(remelt)


# ----------------------------------------------------------------------------------------------
# 3. Throughput per approach
# ----------------------------------------------------------------------------------------------
def ded_pads(ce, campaign_n=40):
    a = A
    m_dep = vol_cm3(a["pad_mm"]) * a["rho"]
    dep_rate = a["feed_g_min"] * ce  # g/min deposited
    t_pad_min = m_dep / dep_rate / a["duty_pad"] + a["switch_s"] / 60.0
    purge_g = a["feed_g_min"] * a["switch_s"] / 60.0
    heel_per_comp = a["heel_g"] * a["n_feeders"] / campaign_n
    powder = m_dep / ce + purge_g + heel_per_comp
    plate_h = a["pads_per_plate"] * t_pad_min / 60.0 + a["plate_change_h"]
    per_day = (a["day_h"] - a["day_overhead_h"]) / plate_h * a["pads_per_plate"]
    return dict(deposit_g=m_dep, powder_g=powder, purge_g=purge_g, heel_g=heel_per_comp,
                per_kg=1000.0 / powder, per_kg_charge=1000.0 * a["yield_ded"] / powder,
                per_day=per_day, t_unit_min=t_pad_min)


def ded_graded(ce, dims, campaign_walls=4, n_feed=2):
    a = A
    m_dep = vol_cm3(dims) * a["rho"]
    dep_rate = a["feed_g_min"] * ce
    t_wall_h = m_dep / dep_rate / a["duty_wall"] / 60.0
    heel_per_wall = a["heel_g"] * n_feed / campaign_walls
    purge_g = a["feed_g_min"] * a["switch_s"] / 60.0  # one start per wall; ratios ramp between layers
    powder_wall = m_dep / ce + purge_g + heel_per_wall
    per_comp = powder_wall / a["n_steps"]
    walls_day = (a["day_h"] - a["day_overhead_h"]) / (t_wall_h + a["plate_change_h"])
    step_h = dims[2] / a["n_steps"]
    trans = layers_to_settle(a["remelt_fraction"]) * a["layer_mm"]
    return dict(deposit_g=m_dep / a["n_steps"], powder_g=per_comp, per_kg=1000.0 / per_comp,
                per_kg_charge=1000.0 * a["yield_ded"] / per_comp, per_day=walls_day * a["n_steps"],
                t_unit_min=t_wall_h * 60 / a["n_steps"], usable_mm=step_h - trans, trans_mm=trans)


def lpbf_prealloyed():
    a = A
    charge_kg = max(a["min_lot_kg"], a["lpbf_bed_g"] / 1000.0 / a["yield_lpbf"])
    lo = min(a["atomizer_runs_per_day"][0], a["lpbf_builds_per_day"])
    hi = min(a["atomizer_runs_per_day"][1], a["lpbf_builds_per_day"])
    return dict(deposit_g=10.0 ** 3 / 1000 * a["rho"], powder_g=a["lpbf_bed_g"],
                charge_kg=charge_kg, per_kg=1000.0 / a["lpbf_bed_g"], per_kg_charge=1.0 / charge_kg,
                per_day=(lo, hi))


def ded_prealloyed(ce):
    a = A
    pad = ded_pads(ce)
    need_g = pad["deposit_g"] / ce + a["heel_g"] + a["feed_g_min"] * a["switch_s"] / 60.0
    charge_kg = max(a["min_lot_kg"], need_g / 1000.0 / a["yield_ded"])
    return dict(powder_g=need_g, charge_kg=charge_kg, per_kg_charge=1.0 / charge_kg,
                per_day=a["atomizer_runs_per_day"])


# ----------------------------------------------------------------------------------------------
# 4. Composition error from feeder instability and catchment mismatch
# ----------------------------------------------------------------------------------------------
def composition_error(target, names, feed_cv=0.03, ce_mismatch=0.10, n=4000, seed=2):
    """Monte Carlo: each feeder's delivered rate scatters by feed_cv (1 sigma); each master's catchment
    differs from the calibrated value by up to +/- ce_mismatch (uniform, relative). Returns the 95th-
    percentile absolute error (wt%) per element."""
    rng = np.random.default_rng(seed)
    w, _ = mix(target, names)
    M = np.array([MASTERS[x]["c"] for x in names], float).T
    errs = []
    for _ in range(n):
        f = w * (1 + feed_cv * rng.standard_normal(len(w)))
        f *= 1 + ce_mismatch * (2 * rng.random(len(w)) - 1)
        f = np.clip(f, 0, None)
        got = M @ (f / f.sum())
        errs.append(np.abs(got - M @ w))
    return np.percentile(np.array(errs), 95, axis=0)


def main():
    out = []
    P = out.append
    P("# library_throughput.py output\n")
    P("Generated by `library_throughput.py`; every input is listed in the script with its source or "
      "the label estimate.\n")

    # --- specimen needs
    pv = vol_cm3(A["pad_mm"])
    P("## Pad and step sizes\n")
    P(f"- Pad as deposited {A['pad_mm']} mm = {pv:.2f} cm3 = {pv * A['rho']:.1f} g of CuNi; "
      f"machined to about 12 x 12 x 6 mm ({12 * 12 * 6 / 1000:.2f} cm3, {12 * 12 * 6 / 1000 * A['rho']:.1f} g).")
    sp = 1 / math.sqrt(math.pi * 60e3 * 4e-7 * math.pi * 2.7e6)
    P(f"- Eddy-current skin depth at 60 kHz in CuNi 70/30 (2.7 MS/m, about 4.6 % IACS, estimate): "
      f"{sp * 1000:.2f} mm, so a conductivity pad must be at least about {3 * sp * 1000:.1f} mm thick.")
    n_set = layers_to_settle(A["remelt_fraction"])
    P(f"- Graded-wall transition: with {A['remelt_fraction']:.0%} remelt per layer the old composition falls "
      f"to 5 % after {n_set:.1f} layers = {n_set * A['layer_mm']:.2f} mm at {A['layer_mm']} mm layers.")
    for r in (0.3, 0.5, 0.6):
        n_r = layers_to_settle(r)
        P(f"  - remelt {r:.0%}: {n_r:.1f} layers = {n_r * A['layer_mm']:.2f} mm")
    lay_thick = A["wall_mm"][0] * (A["wall_mm"][1] / 1.5)  # mm of path per layer at 1.5 mm hatch
    P(f"- Layer time on the 10 mm wall at 10 mm/s, 1.5 mm hatch: {lay_thick / 10:.0f} s; on the thin wall: "
      f"{A['thin_wall_mm'][0] / 10:.0f} s. A feeder time constant of 5-20 s (estimate) is under one layer on the "
      f"thick wall and 1-3 layers on the thin wall, so remelting, not the feeder, sets the thick-wall transition.\n")

    # --- throughput table
    P("## Throughput per approach (CuNi density; NAB-rich compositions need x0.86 the powder)\n")
    P("| Approach | CE | Deposit per composition (g) | Powder per composition (g) | Compositions per kg powder "
      "| Per kg atomizer charge | Compositions per day |")
    P("|---|---|---|---|---|---|---|")
    rows = []
    for ce in CE_LIST:
        g = ded_graded(ce, A["wall_mm"])
        t = ded_graded(ce, A["thin_wall_mm"])
        p = ded_pads(ce)
        rows.append((ce, g, t, p))
        P(f"| (a) DED graded wall 60x10x40, 10 steps | {ce:.0%} | {g['deposit_g']:.1f} | {g['powder_g']:.0f} | "
          f"{g['per_kg']:.0f} | {g['per_kg_charge']:.0f} | {g['per_day']:.0f} |")
        P(f"| (a') DED thin graded wall 60x2x40, 10 steps | {ce:.0%} | {t['deposit_g']:.1f} | {t['powder_g']:.1f} | "
          f"{t['per_kg']:.0f} | {t['per_kg_charge']:.0f} | {t['per_day']:.0f} |")
        P(f"| (b) DED discrete pads, 20 per plate | {ce:.0%} | {p['deposit_g']:.1f} | {p['powder_g']:.0f} | "
          f"{p['per_kg']:.0f} | {p['per_kg_charge']:.0f} | {p['per_day']:.0f} |")
    L = lpbf_prealloyed()
    P(f"| (c) LPBF pre-alloyed, one lot and one bed per composition | n/a | {L['deposit_g']:.1f} (10 mm cube) | "
      f"{L['powder_g']:.0f} of 15-63 um (bed), from a {L['charge_kg']:.1f} kg lot | {L['per_kg']:.0f} per kg of "
      f"LPBF-cut powder | {L['per_kg_charge']:.0f} | {L['per_day'][0]:.0f}-{L['per_day'][1]:.0f} |")
    for ce in (0.5,):
        D = ded_prealloyed(ce)
        P(f"| (d) DED pre-alloyed, one lot per composition | {ce:.0%} | {ded_pads(ce)['deposit_g']:.1f} | "
          f"{D['powder_g']:.0f} from a {D['charge_kg']:.1f} kg lot | n/a | {D['per_kg_charge']:.0f} | "
          f"{D['per_day'][0]:.0f}-{D['per_day'][1]:.0f} |")
    P("")
    g50 = ded_graded(0.5, A["wall_mm"])
    p50 = ded_pads(0.5)
    P(f"- At 50 % CE a pad takes {p50['t_unit_min']:.1f} min (beam on {A['duty_pad']:.0%}, plus a "
      f"{A['switch_s']:.0f} s purge of {p50['purge_g']:.0f} g); heel adds {p50['heel_g']:.0f} g per composition "
      f"over a 40-composition campaign on {A['n_feeders']} feeders.")
    P(f"- Graded-wall steps are {A['wall_mm'][2] / A['n_steps']:.0f} mm tall with about {g50['trans_mm']:.1f} mm "
      f"of transition, leaving {g50['usable_mm']:.1f} mm of steady composition per step.\n")

    # --- campaigns
    P("## Campaigns at 50 % CE\n")
    P("| Campaign | DED pads: powder (kg), days | DED graded walls: powder (kg), days | LPBF pre-alloyed: atomizer "
      "charge (kg), days |")
    P("|---|---|---|---|")
    for name, n in (("40-composition screen", 40), ("144-point grid (Ni 4 x Al 4 x Fe 3 x Mn 3 levels)", 144)):
        p = ded_pads(0.5, campaign_n=n)
        g = ded_graded(0.5, A["wall_mm"], campaign_walls=max(1, n // A["n_steps"]))
        P(f"| {name} | {n * p['powder_g'] / 1000:.1f}, {n / p['per_day']:.1f} | "
          f"{n * g['powder_g'] / 1000:.1f}, {n / g['per_day']:.1f} | "
          f"{n * L['charge_kg']:.0f}, {n / L['per_day'][1]:.0f}-{n / L['per_day'][0]:.0f} |")
    P("")

    # --- feedstock sets
    P("## Which master-powder sets span the box\n")
    P("Box: Ni 0-30, Al 0-9.5, Fe 0-4.5, Mn 0-4 wt%, balance Cu. Coverage = share of 6,000 random box points that a "
      "non-negative mix of the masters hits within the tolerance on every element.\n")
    refs = list(REFS)
    P("| Set (feeders: masters) | Coverage, +/-0.5 wt% | Coverage, +/-1.0 wt% | Max Al at 30 Ni | Reaches "
      + ", ".join(refs) + " | Masters needing purchase (liquidus > 1,150 C) |")
    P("|---|---|---|---|---|---|")
    for sname, names in SETS.items():
        c05 = coverage(names, tol=0.5)
        c10 = coverage(names, tol=1.0)
        reach = []
        for r in refs:
            w, err = mix(REFS[r], names)
            reach.append("yes" if np.max(np.abs(err)) <= 0.5 else "no")
        buy = [n for n in names if MASTERS[n]["liq"] > 1150]
        P(f"| {sname} | {c05:.1%} | {c10:.1%} | {max_al_at_ni30(names):.1f} | {', '.join(reach)} | "
          f"{', '.join(buy) if buy else 'none'} |")
    P("")
    P("Dilution budget for the max corner (30 Ni, 9.5 Al, 4.5 Fe, 4 Mn): sum over solutes of target/master content "
      "must be <= 1.")
    for label, parts in (("C71500 + CuAl9.5Fe1 (dilute)", [30 / 31, 9.5 / 9.5]),
                         ("Monel400 + AlCu50 + Fe + CuMn30", [30 / 66, 9.5 / 50, 4.5 / 100, 4 / 30]),
                         ("C71500 + AlCu50 + Fe + CuMn30", [30 / 31, 9.5 / 50, 4.5 / 100, 4 / 30])):
        P(f"- {label}: {sum(parts):.2f}")
    P("")

    # --- composition error
    P("## Composition error from feeder scatter and catchment mismatch (95th percentile, wt%)\n")
    tgt = [15, 5, 2, 2]
    names = SETS["5: Cu + Monel400 + AlCu50 + Fe + CuMn30"]
    w, err = mix(tgt, names)
    P(f"Target Cu-15Ni-5Al-2Fe-2Mn from {', '.join(names)}; mix fractions "
      + ", ".join(f"{n} {x:.3f}" for n, x in zip(names, w)) + ".\n")
    P("| Feed CV (1 sigma) | CE mismatch (uniform +/-) | Ni | Al | Fe | Mn |")
    P("|---|---|---|---|---|---|")
    for cv, cm in ((0.02, 0.0), (0.05, 0.0), (0.02, 0.10), (0.05, 0.20)):
        e = composition_error(tgt, names, feed_cv=cv, ce_mismatch=cm)
        P(f"| {cv:.0%} | {cm:.0%} | {e[0]:.2f} | {e[1]:.2f} | {e[2]:.2f} | {e[3]:.2f} |")
    P("")
    text = "\n".join(out) + "\n"
    (HERE / "library_throughput_out.md").write_text(text)
    print(text)


if __name__ == "__main__":
    main()
