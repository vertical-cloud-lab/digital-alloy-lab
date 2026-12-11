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
    lines = ["| Case | discharge while moving (mg/mm/s) | out per stroke (g) | layer (g) | dose factor | overflow per stroke (cm³) "
             "| layers to fill cup + slot | layers per hopper |", "|---|---|---|---|---|---|---|---|"]
    for name, r in rows:
        f = lambda v, p=1: "–" if v is None else f"{v:.{p}f}"
        q = f"{r['q_mg_mm_s']:.0f}" if r.get("basis", "rate x stroke") == "rate x stroke" else "–"
        if r.get("q_show") is not None:
            q = f"{r['q_show']:.0f} (leaking)"
        lines.append(f"| {name} | {q} | {r['out_g']:.2f} | {r['layer_g']:.2f} | "
                     f"{f(r['dose_factor'], 1)} | {r['overflow_cm3']:.2f} | {f(r['layers_to_fill_cup'], 0)} | "
                     f"{f(r['layers_per_hopper'], 0)} |")
    return "\n".join(lines)


def from_run(h):
    """A budget row from a hopper DEM result. With the motor on for the whole run, the late discharge rate is taken to
    hold for the whole stroke (as drawn: ftctl runs the vibrator from park to park). A run whose motor is off,
    braked partway (t_off) or whose stage never moves (t_stage past the end) gives its total instead: what one
    stroke would get from that motor schedule."""
    b = BEDS[h["hopper"]]
    whole = h["volts"] is not None and h.get("t_off") is None and (h.get("t_stage") or 0.05) < h["t_end"]
    # a run still discharging at its end (late rate over 10 mg/mm/s) with the motor off or braked, such as a
    # free-flowing lot leaking past the arch or the Ø40's slot that doesn't arch, is taken to keep going for the rest
    # of the stroke at its late rate
    leaking = (not whole and (h.get("t_stage") or 0.05) < h["t_end"]
               and (h.get("discharge_rate_late_mg_mm_s") or 0.0) > 10.0)
    if leaking:
        t_rest = b["stroke"] / b["v"] - (h["t_end"] - 0.04 - (h.get("t_stage") or 0.05))
        q_tot = h["discharged_mg_per_mm"] + h["discharge_rate_late_mg_mm_s"] * max(t_rest, 0.0)
        r = per_stroke(h["hopper"], q_tot, t_on=1.0)
        r["stroke_s"] = b["stroke"] / b["v"]
        r["basis"] = "run total + late rate x rest of stroke"
        r["q_show"] = h["discharge_rate_late_mg_mm_s"]
        return r
    if whole:
        r = per_stroke(h["hopper"], h.get("discharge_rate_late_mg_mm_s") or 0.0)
        r["basis"] = "rate x stroke"
    else:
        q_tot = h["discharged_mg_per_mm"]                 # mg per mm of slit, the whole run
        r = per_stroke(h["hopper"], q_tot, t_on=1.0)      # q x 1 s = the total
        r["stroke_s"] = b["stroke"] / b["v"]
        r["basis"] = "run total"
    return r


def label(h):
    parts = [h["hopper"].upper() if h["hopper"] == "t3" else "Ø40"]
    if order(h)[1] == 0 and h["volts"] == 12:
        parts[0] += " as drawn"
    parts.append("motor off" if h["volts"] is None else f"{h['volts']:g} V")
    if h.get("t_off") is not None:
        parts.append(f"braked at {h['t_off']:g} s")
    if (h.get("t_stage") or 0.05) >= h["t_end"]:
        parts.append("stage still")
    if abs(h["z_lip_mm"] - {"t3": 1.0, "d40": 2.0}[h["hopper"]]) > 1e-6:
        parts.append(f"lips {h['z_lip_mm']:g} mm up")
    if abs(h["gamma_w"] - 1.0) > 1e-9:
        parts.append(f"Γ {h['gamma_w']:g}")
    if abs((h.get("fill") or 0.5) - 0.5) > 1e-9:
        parts.append(f"{h['fill']:g} full")
    parts.append(f"l = {h['l']:g}")
    return ", ".join(parts)


def order(h):
    """Rows in reading order: as drawn first, then one change at a time, the Ø40 last."""
    still = (h.get("t_stage") or 0.05) >= h["t_end"]
    lip0 = {"t3": 1.0, "d40": 2.0}[h["hopper"]]
    k = 0.0
    if h["l"] != 6:
        k = 1
    if abs((h.get("fill") or 0.5) - 0.5) > 1e-9:
        k = 2
    if h["volts"] is not None and h["volts"] != 12:
        k = 3 + (12 - h["volts"]) / 100
    if abs(h["z_lip_mm"] - lip0) > 1e-6:
        k = 5 + h["z_lip_mm"] / 100
    if h["volts"] is None:
        k = 6
    if still:
        k = 7
    if h.get("t_off") is not None:
        k = 8 + (12 - (h["volts"] or 0)) / 100
    if abs(h["gamma_w"] - 1.0) > 1e-9:
        k = 9 + h["gamma_w"] / 100
    return (h["hopper"] != "t3", k)


if __name__ == "__main__":
    rows, runs = [], []
    for f in sorted(glob.glob(os.path.join(dem.OUT, "hopper_*.json"))):
        h = json.load(open(f))
        if "z_lip0.002" in f or h["t_end"] < 0.2:          # the first run, lips misread at 2 mm; smoke runs
            continue
        runs.append(h)
    for h in sorted(runs, key=order):
        rows.append((label(h), from_run(h)))
    for q in (5.0, 10.0, 30.0, 60.0):
        rows.append((f"T3, any rate of {q:g} mg/mm/s for the whole stroke", per_stroke("t3", q)))
    md = table(rows)
    print(md)
    with open(os.path.join(dem.OUT, "budget_table.md"), "w") as fh:
        fh.write(md + "\n")
    dem.save_json("budget.json", [dict(name=n, **r) for n, r in rows])
