"""Powder budget per layer for FT-1's moving hopper, from the hopper DEM's discharge rate (issue #346, items 2 and 5).

The slit is not a meter: once powder bridges the gap between its lips and the bed, the moving bed drags powder out
of it at a rate set by the lip gap and the stage speed, whatever the layer needs. What the cord does not lay goes
over the plate's far end into the overflow cup. This turns the DEM's rate (mg per mm of slit per second, per mm of
travel) into grams per stroke, the dose factor, the cup's fill and the hopper's life, for the T3 plate and the Ø40.

    python budget.py                # reads hopper_*.json in analysis/out/powder/deposit
"""
import glob
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dem  # noqa: E402

RHO_BULK = 1.40          # g/cm3, apparent density of gas-atomized AlSi10Mg (Kraner et al. 2020); tapped 1.50
PHI_LAYER = 0.50         # packing of a spread layer (spread_dem.py gives 0.4-0.55 at 40 um)

BEDS = {
    # slit length along y (mm, inside the end walls), stroke (mm, park to park), plate area (mm2), cup + slot (cm3),
    # hopper (cm3), stage speed (mm/s)
    "t3": dict(slit=57.0 - 2 * 0.79, stroke=76.5 + 64.0, plate=112.0 * 51.0 - (4 - math.pi) * 4.9 ** 2,
               cup=7.4 * 58.0 * 21.2 / 1e3, slot=5.0 * 57.0 * 40.0 / 1e3, hopper=125.0, v=40.0,
               slit_to_plate=8.0, cord_behind=17.0),
    "d40": dict(slit=46.0 - 2 * 0.79, stroke=35.5 + 31.1, plate=math.pi / 4 * 39.8 ** 2,
                cup=None, slot=7.0 * 44.0 * 40.0 / 1e3, hopper=30.0, v=40.0, slit_to_plate=11.1, cord_behind=12.0),
}


def per_stroke(bed, q_mg_mm_s, layer_um=40.0, t_on=None):
    """q: the slit's discharge while the stage moves (mg per mm of slit per s). t_on: seconds the slit discharges
    per stroke (default: the whole stroke at speed)."""
    b = BEDS[bed]
    t = t_on if t_on is not None else b["stroke"] / b["v"]
    out_g = q_mg_mm_s * b["slit"] * t / 1e3
    layer_g = b["plate"] * layer_um * 1e-3 * PHI_LAYER * dem.RHO * 1e-3 / 1e3     # mm3 solid x 2.68 mg/mm3
    over_g = max(out_g - layer_g, 0.0)
    cap = (b["cup"] or 0.0) + b["slot"]
    res = dict(bed=bed, q_mg_mm_s=q_mg_mm_s, stroke_s=t, out_g=out_g, layer_g=layer_g,
               dose_factor=out_g / layer_g if layer_g else None, overflow_g=over_g,
               overflow_cm3=over_g / RHO_BULK, cup_and_slot_cm3=cap,
               layers_to_fill_cup=cap * RHO_BULK / over_g if over_g > 0 else None,
               layers_per_hopper=b["hopper"] * RHO_BULK / out_g if out_g > 0 else None)
    return res


def table(rows):
    lines = ["| Case | bed | discharge (mg/mm/s) | out per stroke (g) | layer (g) | dose factor | overflow per stroke (cm³) "
             "| layers to fill cup + slot | layers per hopper |", "|---|---|---|---|---|---|---|---|---|"]
    for name, r in rows:
        f = lambda v, p=1: "–" if v is None else f"{v:.{p}f}"
        lines.append(f"| {name} | {r['bed']} | {r['q_mg_mm_s']:.0f} | {r['out_g']:.1f} | {r['layer_g']:.2f} | "
                     f"{f(r['dose_factor'], 0)} | {r['overflow_cm3']:.1f} | {f(r['layers_to_fill_cup'], 0)} | "
                     f"{f(r['layers_per_hopper'], 0)} |")
    return "\n".join(lines)


if __name__ == "__main__":
    rows = []
    for f in sorted(glob.glob(os.path.join(dem.OUT, "hopper_*.json"))):
        h = json.load(open(f))
        q = h.get("discharge_rate_late_mg_mm_s") or 0.0
        rows.append((h["name"], per_stroke(h["hopper"], q)))
    for q in (5.0, 10.0, 30.0, 60.0):
        rows.append((f"(rate {q:g})", per_stroke("t3", q)))
    md = table(rows)
    print(md)
    with open(os.path.join(dem.OUT, "budget_table.md"), "w") as fh:
        fh.write(md + "\n")
    dem.save_json("budget.json", [dict(name=n, **r) for n, r in rows])
