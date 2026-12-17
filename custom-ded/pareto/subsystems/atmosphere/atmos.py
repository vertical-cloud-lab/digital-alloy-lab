"""CuDED-1 atmosphere options: purge time, argon per build day and O2 at the pool (issue 522).

    python atmos.py      # < 5 s; prints a table and writes out/atmos.json (nothing outside this folder)

Uses the stream-gas study's own models read-only: `purge.well_mixed` and `purge.two_zone` (chamber purge) and
`shield.model` (the share of chamber gas that reaches the pool under the 4-jet head), from
custom-ded/sim/stream-gas/. Inputs not from there are estimates, labeled below.
"""
from __future__ import annotations

import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SG = os.path.normpath(os.path.join(HERE, "..", "..", "..", "sim", "stream-gas"))
sys.path.insert(0, SG)
import purge as PG  # noqa: E402  (read-only import; its main() is not run)
import shield as SH  # noqa: E402

V = PG.V_DESIGN                  # 0.372 m3 of gas in CuDED-1's chamber (design/gas_budget.py)
Q = 100.0                        # std L/min purge (design)
CIN = 5.0                        # ppm O2 in welding-grade argon (estimate, as stream-gas)
STD_PER_ACT = 1.0 / PG.ACT_PER_STD
DAY_H = 4.0                      # deposition hours in a build day (design/gas_budget.py)
PROC = dict(carrier=8.0, shield=10.0, sweep=7.0)   # std L/min while depositing (design/gas_budget.py, estimates)
CYL_USABLE_M3 = 9.6 * 0.9        # size-300 industrial argon, 339 cf = 9.6 std m3 (WA contract list), 90 % usable
# argon price points, $ per std m3 (README "Argon supply"): WA state contract with rent and delivery shared,
# University of Utah stockroom (AR 200), the campaign twin's mode
PRICES = {"wa_contract": 32.04 / 9.6, "utah_stockroom": 71.07 / 7.08, "twin_mode": 17.0}
LAB = SH.Head(kind="4jet", n_jets=4, d_jet=1.2e-3, theta_deg=27.5, D_c=5e-3)   # as run_shield.py
RE_T, N_FIT = 1380.0, 4.4        # the stream-gas fit to Keller et al. 2023 (README section 2)
C_CARRIER = {"sealed": 20.0, "open": 430.0}   # ppm O2 the carrier brings: purged sealed hopper (estimate) vs
                                               # what Keller's in-chamber data imply (stream-gas README, about 400-600)


def x_amb(carrier=3.0, shield=15.0, H=14e-3):
    return float(SH.model(LAB, carrier, shield, H, Re_t=RE_T, n=N_FIT))


def pool_ppm(chamber_ppm, carrier=3.0, shield=15.0, carrier_path="sealed"):
    """Pool O2 = chamber gas entrained (stream-gas model) + the carrier's own O2 diluted by the clean shield gas."""
    X = x_amb(carrier, shield)
    base = X * chamber_ppm + (1 - X) * CIN
    return base + carrier / (carrier + shield) * max(C_CARRIER[carrier_path] - CIN, 0.0)


def flow_purge(target, eps=1.0, V_m3=V, Q_std=Q):
    r = PG.well_mixed(V_m3, Q_std, target, CIN, eps)
    return r["minutes"], r["argon_std_m3"]


def two_zone(target, V_m3=V, Q_std=Q):
    r = PG.two_zone(V_m3, Q_std, target, CIN, 0.15, 0.05)
    return r["minutes"], r["argon_std_m3"]


def purifier_purge(target, flush_to=10_000.0, loop_m3_h=30.0, single_pass=0.9, V_m3=V, Q_std=Q):
    """Argon flush to `flush_to` ppm, then a recirculating purifier (loop flow, single-pass removal: estimates)."""
    t1, a1 = flow_purge(flush_to, 1.0, V_m3, Q_std)
    k = loop_m3_h / 60.0 * single_pass / V_m3            # 1/min, well mixed
    t2 = math.log(flush_to / target) / k
    return t1 + t2, a1


def day_argon(purge_m3, flow_lpm, openings=1):
    return openings * purge_m3 + flow_lpm * 60.0 * DAY_H / 1000.0


def run():
    proc = sum(PROC.values())
    no_sweep = PROC["carrier"] + PROC["shield"]
    rows = {}
    # (a) CuDED-1 flow purge: expected well mixed, high two-zone; NAB gate 100 ppm, CuNi 500 ppm
    t100, a100 = flow_purge(100); t100h, a100h = two_zone(100); t100m, a100m = flow_purge(100, 0.7)
    t500, a500 = flow_purge(500); t500h, a500h = two_zone(500)
    rows["E-DIYBOX"] = dict(purge_min_100=[t100, t100m, t100h], purge_min_500=[t500, t500h],
                            argon_m3_day=[day_argon(a100, proc), day_argon(a100m, proc), day_argon(a100h, proc)],
                            chamber_ppm_nab=100.0, pool_ppm_nab=pool_ppm(100.0, carrier_path="sealed"),
                            pool_ppm_nab_open_carrier=pool_ppm(100.0, carrier_path="open"))
    # (b) the same plus a coaxial shroud at 15 L/min; gate at 500 ppm for NAB (the shroud and a sealed carrier
    # path keep the pool low); more argon while depositing
    rows["E-DIYBOX-SHROUD"] = dict(purge_min_100=[t500, t500h], argon_m3_day=[day_argon(a500, proc + 15.0),
                                   day_argon(a500h, proc + 15.0)], chamber_ppm_nab=500.0,
                                   pool_ppm_nab=pool_ppm(500.0, 3.0, 30.0), pool_ppm_nab_open_carrier=pool_ppm(500.0, 3.0, 30.0, "open"))
    # (c) sealed chamber + bolt-on purifier: flush to 1 %, purifier to 10 ppm; no sweep while depositing
    tp, ap = purifier_purge(10.0); tp100, _ = purifier_purge(100.0)
    tp_slow, _ = purifier_purge(10.0, loop_m3_h=10.0)
    rows["E-PURIF"] = dict(purge_min_100=[tp100, tp, tp_slow], argon_m3_day=[day_argon(ap, no_sweep), day_argon(ap, proc)],
                           chamber_ppm_nab=10.0, pool_ppm_nab=pool_ppm(10.0), pool_ppm_nab_open_carrier=pool_ppm(10.0, carrier_path="open"))
    # (d) commercial glovebox with purifier: plates go through the antechamber (3 evacuate/refill cycles of the
    # MTI VGB-6's 360 x 600 mm antechamber), no main-chamber purge; first fill of the 0.8 m3 box is a one-off
    ante_m3 = math.pi / 4 * 0.36 ** 2 * 0.60
    ante_std = 3 * ante_m3 * STD_PER_ACT
    first_fill = flow_purge(10_000.0, 1.0, 0.80 - 0.05)[1]
    rows["E-GLOVEBOX"] = dict(purge_min_100=[12.0, 10.0, 20.0], argon_m3_day=[day_argon(ante_std, no_sweep), day_argon(ante_std, proc)],
                              chamber_ppm_nab=5.0, pool_ppm_nab=pool_ppm(5.0), pool_ppm_nab_open_carrier=pool_ppm(5.0, carrier_path="open"),
                              antechamber_std_m3=ante_std, first_fill_std_m3=first_fill)
    # (e) local shielding only, ventilated Class 1 box (air), shroud 15 L/min; stream-gas open-air values
    rows["E-LOCAL"] = dict(purge_min_100=[0.0, 0.0, 0.0], argon_m3_day=[day_argon(0.0, proc + 15.0)],
                           chamber_ppm_nab=209_460.0, pool_ppm_nab=pool_ppm(209_460.0, 3.0, 15.0),
                           pool_ppm_nab_worst=pool_ppm(209_460.0, 4.5, 10.0))
    # (f) argon tent (0.10 m3, estimate) inside an unsealed Class 1 box; tent floor 500 ppm (estimate: Williams et
    # al. held < 800 ppm; HFT claims 10 ppm for its Ti-welding enclosures)
    tt, at = flow_purge(500.0, 1.0, 0.10); tt100, at100 = flow_purge(100.0, 0.7, 0.10)
    rows["E-TENTBOX"] = dict(purge_min_100=[tt, tt100], argon_m3_day=[day_argon(at, proc + 5.0), day_argon(at100, proc + 10.0)],
                             chamber_ppm_nab=500.0, pool_ppm_nab=pool_ppm(500.0))
    # stainless purge glovebox: Cleatech 2800-2-B, 30 x 24 x 26 in (0.31 m3) less 0.03 m3 of stage and head
    ts, as_ = flow_purge(100.0, 1.0, 0.28); tsh, ash = flow_purge(100.0, 0.5, 0.28)
    rows["E-SSGLOVEBOX"] = dict(purge_min_100=[ts, tsh], argon_m3_day=[day_argon(as_, proc), day_argon(ash, proc)],
                                chamber_ppm_nab=100.0, pool_ppm_nab=pool_ppm(100.0))
    for k, r in rows.items():
        r["cylinders_day"] = [a / CYL_USABLE_M3 for a in r["argon_m3_day"]]
        r["argon_usd_day"] = {p: [a * v for a in r["argon_m3_day"]] for p, v in PRICES.items()}
    out = dict(V_m3=V, Q_std_lpm=Q, process_lpm=proc, x_amb_3_15=x_amb(3, 15), x_amb_3_30=x_amb(3, 30),
               x_amb_45_10=x_amb(4.5, 10), prices_usd_m3=PRICES, rows=rows)
    os.makedirs(os.path.join(HERE, "out"), exist_ok=True)
    with open(os.path.join(HERE, "out", "atmos.json"), "w") as f:
        json.dump(out, f, indent=1)
    return out


if __name__ == "__main__":
    o = run()
    print(f"V {o['V_m3']:.3f} m3; X_amb at 3/15 L/min {o['x_amb_3_15']:.4f}, 3/30 {o['x_amb_3_30']:.4f}, 4.5/10 {o['x_amb_45_10']:.4f}")
    for k, r in o["rows"].items():
        print(k, {a: (([round(x, 2) for x in b] if isinstance(b, list) else (round(b, 2) if isinstance(b, float) else b))) for a, b in r.items() if a != "argon_usd_day"},
              {p: [round(x) for x in v] for p, v in r["argon_usd_day"].items()})
