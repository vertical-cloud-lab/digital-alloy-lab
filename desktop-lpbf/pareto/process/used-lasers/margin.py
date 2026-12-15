"""Power headroom for new aluminum compositions (issue 447, follow-up 1).

What a 200, 300, 400 or 500 W single-mode laser leaves in hand for an alloy that absorbs less, or conducts more,
than AlSi10Mg, with the design's 76 um spot and with two larger ones:

  76 um   IPG's 5 mm affixed collimator in focus on the f = 254.4 lens (the design)
  110 um  the same beam defocused about 4 mm (../README.md's recommended set, R300d110)
  152 um  IPG's 2.5 mm collimator option in focus (the R300c route)

The model is the fast track's Eagar-Tsai process model, unchanged, through ../process_pareto.case(): AlSi10Mg at the
absorptivity fitted to 15 published tracks (A = 0.20), 30 um layers, the plate at 200 C, King <= 22.5 and
Tang <= 0.45, hatch >= 50 um, the hurrySCAN 25's 1.25 m/s, and the optics as drawn (0.87 from the laser to the
powder). Every number is that model's: a simulation for AlSi10Mg and an estimate for any other alloy.

In Eagar-Tsai the pool, King's number and Tang's sum depend on the power only through A x P, so an alloy that absorbs
less behaves exactly like a smaller laser: a set the model runs at P_set W with A = 0.20 needs P_set x 0.20 / A W at
A, and the lowest absorptivity at which a laser still runs it is A_min = 0.20 x P_set / (rating x 0.87).

The conduction case swaps in meltpool.py's own 6061 record (k 150 W/m K effective against AlSi10Mg's 110, solidus
582 C, liquidus 652 C) with AlSi10Mg's absorptivity: a stand-in for a leaner, more conductive alloy, not a fit.

Writes margin.csv and margin.md next to this file. Run: python3 margin.py (about a minute).
"""
from __future__ import annotations

import csv
import math
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import process_pareto as PP  # noqa: E402

M = PP.M
RATINGS = (200.0, 300.0, 400.0, 500.0)
SPOTS = (("76 um (5 mm collimator, in focus)", "f254", None),
         ("110 um (defocused about 4 mm)", "f254", 110.0),
         ("152 um (2.5 mm collimator)", "f254_c2p5", None))
ABS = (0.20, 0.16, 0.12, 0.10)
A_FIT = M.A_ALSI10MG
T = PP.T_DESIGN
BEAM = "YLR-300-AC"          # M2 1.1, 1070 nm, 5 mm: the beam of every YLR here; the rating is set through P_cap

# 6061 as meltpool.py records it, registered under its own name for this run only
PP.M.MATS["6061"] = M.mp.AL6061
PP.RULES["6061"] = PP.RULES["AlSi10Mg"]
PP.A0["6061"] = A_FIT
PP.STATUS["6061"] = "estimate"


def best(alloy, optic, spot, P_cap, A):
    c = PP.case(alloy, BEAM, optic, layer_um=30.0, spot_override_um=spot, P_cap=P_cap, A=A, T_opt=T)
    return c.get("best"), c


def p_open_min(alloy, optic, spot, A=A_FIT, lo=5.0, hi=600.0):
    """The least power at the powder with any set inside the margins (bisection, 0.5 W)."""
    if best(alloy, optic, spot, hi, A)[0] is None:
        return math.nan
    while hi - lo > 0.5:
        mid = 0.5 * (lo + hi)
        if best(alloy, optic, spot, mid, A)[0] is None:
            lo = mid
        else:
            hi = mid
    return hi


RATE_TARGET = 13.66     # cm3/h: the design's AlSi10Mg rate (300 W, 76 um, optics as drawn; ../README.md)


def p_for_rate(alloy, optic, spot, target=RATE_TARGET, A=A_FIT, lo=5.0, hi=900.0):
    """The least power at the powder whose fastest set reaches the target rate (bisection, 0.5 W); nan if none."""
    b = best(alloy, optic, spot, hi, A)[0]
    if b is None or b["build_rate_cm3_h"] < target - 1e-6:
        return math.nan
    while hi - lo > 0.5:
        mid = 0.5 * (lo + hi)
        b = best(alloy, optic, spot, mid, A)[0]
        if b is None or b["build_rate_cm3_h"] < target - 1e-6:
            lo = mid
        else:
            hi = mid
    return hi


def run():
    rows = []
    for alloy in ("AlSi10Mg", "6061"):
        for spot_label, optic, spot in SPOTS:
            P_open = p_open_min(alloy, optic, spot)
            P_tgt = p_for_rate(alloy, optic, spot)
            for rating in RATINGS:
                P_cap = rating * T
                b0, c0 = best(alloy, optic, spot, P_cap, A_FIT)
                r = dict(alloy=alloy, spot=spot_label, spot_um=round(c0["spot_um"], 1),
                         defocus_mm=round(c0["defocus_mm"], 2), laser_W=rating, at_powder_W=round(P_cap, 1),
                         status="simulation" if alloy == "AlSi10Mg" else "estimate")
                if b0 is None:
                    r.update(set_W=None, v_m_s=None, hatch_um=None, king=None, rate_A020=0.0, limited_by="no set",
                             in_hand=None, A_min_same_set=None)
                else:
                    r.update(set_W=round(b0["P_W"], 1), v_m_s=b0["v_m_s"], hatch_um=round(b0["hatch_um"]),
                             king=round(b0["king"], 1), rate_A020=round(b0["build_rate_cm3_h"], 2),
                             limited_by=b0["limited_by"], in_hand=round(P_cap / b0["P_W"], 2),
                             A_min_same_set=round(A_FIT * b0["P_W"] / P_cap, 3))
                for A in ABS[1:]:
                    b, _ = best(alloy, optic, spot, P_cap, A)
                    r[f"rate_A{int(round(A * 100)):03d}"] = round(b["build_rate_cm3_h"], 2) if b else 0.0
                # the least absorptivity with any set inside the margins: A x P is what counts
                r["A_min_any_set"] = round(A_FIT * P_open / P_cap, 3) if math.isfinite(P_open) else None
                # the least absorptivity at which this laser still makes the design's 13.66 cm3/h
                r["A_min_13p7"] = (round(A_FIT * P_tgt / P_cap, 3) if math.isfinite(P_tgt) and P_tgt <= P_cap + 1e-9
                                   else None)
                rows.append(r)
                print(f"{alloy:8s} {spot_label:36s} {rating:5.0f} W  set {r['set_W']} W  "
                      f"{r['rate_A020']:5.2f} / {r['rate_A016']:5.2f} / {r['rate_A012']:5.2f} / {r['rate_A010']:5.2f} "
                      f"cm3/h  in hand {r['in_hand']}  A_min(set) {r['A_min_same_set']}  A_min(any) {r['A_min_any_set']}"
                      f"  A_min(13.7) {r['A_min_13p7']}  [{r['limited_by']}]", flush=True)
    return rows


def fmt(x, spec):
    return "" if x is None else format(x, spec)


def write(rows):
    with open(HERE / "margin.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    L = ["# Power headroom for new aluminum compositions (issue 447)", "",
         "Generated by `margin.py` with `../process_pareto.case()` (the fast track's Eagar-Tsai model, unchanged). "
         "Optics as drawn (0.87 to the powder), 30 µm layers, plate at 200 °C, King ≤ 22.5, Tang ≤ 0.45, hatch ≥ "
         "50 µm, scan speed ≤ 1.25 m/s. AlSi10Mg rows are the model's simulation (A = 0.20 fitted to 15 published "
         "tracks); every other absorptivity and the 6061 rows are estimates.", "",
         "- **In hand:** the power at the powder over the power the fastest A = 0.20 set uses.",
         "- **A_min (same set):** the least absorptivity at which the laser still runs that set (0.20 × set power / "
         "power at the powder).",
         "- **A_min (13.7):** the least absorptivity at which the laser still makes 13.7 cm³/h, the design's AlSi10Mg "
         "rate (300 W, 76 µm); blank where it never does.",
         "- **A_min (any set):** the least absorptivity with any set inside the margins at all.", ""]
    for alloy in ("AlSi10Mg", "6061"):
        L += [f"## {alloy}" + (" (meltpool.py's record, k 150 W/m K; AlSi10Mg's absorptivity: estimate)"
                                if alloy == "6061" else ""), "",
              "| Spot | Laser | At the powder | Fastest set at A = 0.20 | cm³/h at A = 0.20 / 0.16 / 0.12 / 0.10 "
              "| In hand | A_min (same set) | A_min (13.7) | A_min (any set) |",
              "|---|---:|---:|---|---|---:|---:|---:|---:|"]
        for r in rows:
            if r["alloy"] != alloy:
                continue
            s = ("no set" if r["set_W"] is None else
                 f"{r['set_W']:.0f} W, {r['v_m_s']:.2f} m/s, {r['hatch_um']} µm, King {r['king']} ({r['limited_by']})")
            L.append(f"| {r['spot']} | {r['laser_W']:.0f} W | {r['at_powder_W']:.0f} W | {s} | "
                     f"{r['rate_A020']:.1f} / {r['rate_A016']:.1f} / {r['rate_A012']:.1f} / {r['rate_A010']:.1f} | "
                     f"{fmt(r['in_hand'], '.2f')} | {fmt(r['A_min_same_set'], '.3f')} | "
                     f"{fmt(r['A_min_13p7'], '.3f')} | {fmt(r['A_min_any_set'], '.3f')} |")
        L.append("")
    (HERE / "margin.md").write_text("\n".join(L))


if __name__ == "__main__":
    write(run())
