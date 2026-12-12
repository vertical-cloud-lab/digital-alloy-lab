#!/usr/bin/env python
"""The optimizer's laser levels at the optics' real transmission (issue 390, 2026-12-12).

The optimizer branch (claude/pareto-optimizer-20261212, pareto/front/space.py) reads each laser level's AlSi10Mg build
rate and laser load from the fast track's configurations.csv, which puts the laser's whole rating on the powder. This
recomputes each level's set with this run's process model (process_pareto.case: the configurations run's calibrated
Eagar-Tsai, AlSi10Mg King <= 22.5 and Tang <= 0.45, hatch >= 50 um, 30 um layers, plate 200 C, f = 254.4, the head's
1.25 m/s) at the level's own spot from configurations.csv, for:

  T 1.0      all power on the powder: must reproduce configurations.csv (the check column)
  as drawn   mirrors x LINOS x NIR II window x uncoated cover slide = 0.870
  NIR II     with Edmund 29-621 as the cover slide = 0.913
  d110       as drawn, defocused to a 110 um spot (levels whose spot is under 110 um)

and the optimizer's process margin factor (evaluate.py _process_score: head = power / 258) on the rating and on the
power at the powder. 316L (an estimate, A 0.32) is given as drawn. Writes out/optimizer_laser_levels.csv and .md.

Run: python3 desktop-lpbf/pareto/process/optimizer_levels.py
"""
from __future__ import annotations

import csv
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import process_pareto as PP  # noqa: E402

REPO = HERE.parents[2]
CFG = REPO / "desktop-lpbf" / "fast-track" / "analysis" / "out" / "configurations" / "configurations.csv"
OUT = HERE / "out"
T_AS = PP.T_STACK["as drawn (uncoated slide)"]
T_N2 = PP.T_STACK["NIR II slide (Edmund 29-621)"]
SPOT_TEMPLATE = PP.spot_um(PP.LASERS["YLR-300-AC"]["M2"], PP.LASERS["YLR-300-AC"]["lam"], 254.4, 5.0)


def margin(power):
    """evaluate.py _process_score's margin factor for a power (W)."""
    head = power / 258.0
    return 1.0 if head >= 1.25 else (0.9 + 0.1 * max(0.0, head - 1.0) / 0.25 if head >= 1.0 else 0.9)


def one(alloy, spot, P_rated, T):
    # The window depends on the spot at the plate, not on how it is made; a template whose focus is at or under the
    # spot lets case() set it by defocus (the 7.5 mm collimator's 51 um focus for spots under 76 um).
    optic = "f254" if spot >= SPOT_TEMPLATE - 1e-6 else "f254_c7p5"
    c = PP.case(alloy, "YLR-300-AC", optic, 30.0, spot_override_um=max(spot, 1e-3), P_cap=P_rated * T, T_opt=T)
    if not c["window_open"]:
        return dict(rate=0.0, P=None, load=None, king=None, lim="no window")
    b = c["best"]
    return dict(rate=b["build_rate_cm3_h"], P=b["P_W"], load=b["P_W"] / (P_rated * T), king=b["king"],
                lim=b["limited_by"])


def main():
    rows = [r for r in csv.DictReader(CFG.open()) if r["config_id"].startswith("L1")]
    out = []
    for r in rows:
        P, spot = float(r["laser_power_W"]), float(r["spot_um"])
        ref = float(r["alsi10mg_build_rate_cm3_h"])
        t1, ad, n2 = (one("AlSi10Mg", spot, P, T) for T in (1.0, T_AS, T_N2))
        d110 = one("AlSi10Mg", 110.0, P, T_AS) if spot < 110.0 else None
        ss = one("316L", spot, P, T_AS)
        out.append(dict(
            level=r["config_id"], name=r["name"], rated_W=P, spot_um=spot,
            cfg_rate_cm3_h=ref, cfg_load=float(r["alsi10mg_laser_load_fraction"]),
            check_T1_rate_cm3_h=round(t1["rate"], 2), check_ok=abs(t1["rate"] - ref) <= 0.02 + 0.002 * ref,
            powder_W_as_drawn=round(P * T_AS, 1),
            rate_as_drawn_cm3_h=round(ad["rate"], 2), load_as_drawn=round(ad["load"], 3) if ad["load"] else "",
            king_as_drawn=round(ad["king"], 1) if ad["king"] else "", limited_by_as_drawn=ad["lim"],
            rate_nir2_cm3_h=round(n2["rate"], 2), load_nir2=round(n2["load"], 3) if n2["load"] else "",
            rate_d110_as_drawn_cm3_h=round(d110["rate"], 2) if d110 else "",
            king_d110=round(d110["king"], 1) if d110 and d110["king"] else "",
            rate_316L_as_drawn_cm3_h=round(ss["rate"], 2),
            margin_factor_on_rating=round(margin(P), 3), margin_factor_on_powder=round(margin(P * T_AS), 3)))
    OUT.mkdir(exist_ok=True)
    with (OUT / "optimizer_laser_levels.csv").open("w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(out[0]))
        w.writeheader()
        w.writerows(out)
    L = ["# The optimizer's laser levels at the optics' real transmission", "",
         "Made by [`optimizer_levels.py`](../optimizer_levels.py) from the fast track's `configurations.csv` laser rows "
         "(power, spot). AlSi10Mg at 30 um layers, f = 254.4, the head's 1.25 m/s (simulation); 316L an estimate. "
         f"Optics as drawn {T_AS:.3f}, with the NIR II slide {T_N2:.3f}. 'Check' recomputes configurations.csv's rate "
         "with all power on the powder. The margin factor is the optimizer's `_process_score` margin (head = power / "
         "258 W), on the rating as it reads now and on the power at the powder.", "",
         "| Level | Laser | Rated (W) | Spot (um) | configurations.csv rate | Check | Rate as drawn (load) | "
         "With NIR II | Defocused 110 um (King) | 316L as drawn | Margin factor: rating / powder |",
         "|---|---|---:|---:|---:|---:|---|---:|---|---:|---|"]
    for o in out:
        d110 = f"{o['rate_d110_as_drawn_cm3_h']} ({o['king_d110']})" if o["rate_d110_as_drawn_cm3_h"] != "" else "—"
        ld = f" ({o['load_as_drawn']:.2f})" if o["load_as_drawn"] != "" else ""
        L.append(f"| {o['level']} | {o['name']} | {o['rated_W']:.0f} | {o['spot_um']} | {o['cfg_rate_cm3_h']} | "
                 f"{o['check_T1_rate_cm3_h']}{'' if o['check_ok'] else ' (differs)'} | {o['rate_as_drawn_cm3_h']}{ld} | "
                 f"{o['rate_nir2_cm3_h']} | {d110} | {o['rate_316L_as_drawn_cm3_h']} | "
                 f"{o['margin_factor_on_rating']} / {o['margin_factor_on_powder']} |")
    n_ok = sum(o["check_ok"] for o in out)
    L += ["", f"Check: {n_ok} of {len(out)} levels reproduce configurations.csv's rate within 0.02 cm3/h + 0.2 %.", ""]
    (OUT / "optimizer_laser_levels.md").write_text("\n".join(L))
    PP.M.flush()
    print("\n".join(L))


if __name__ == "__main__":
    main()
