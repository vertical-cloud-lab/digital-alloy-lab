#!/usr/bin/env python
"""Bed, piston and recoater Pareto study for the desktop LPBF (issue 388): options, combinations and the front.

Reads the price and lead-time reads in `reads.csv` (each with its URL and UTC read time), the made-part quotes already in
the repo (`fast-track/fab/out/xometry-quotes.csv`, `fast-track/quotes/quotes.csv`), and the simulation outputs under
`sim/` (DEM, FEA, thermal), and writes:

  options.csv        one row per option (components and whole bed-and-recoater combinations), in the shared format
  out/combos.csv.gz  every combination with every metric in its own column and its gate notes
  out/front.csv      the front and the reference designs, plain text
  out/front.md       the Pareto front over safety (a gate), function, time to the first coupons and cost

Run from anywhere:  python desktop-lpbf/pareto/bed-recoater/bed_recoater.py
Every number carries a status: quote (a vendor's instant quote or listing read live), datasheet, simulation, or
estimate. Nothing has been bought or built.
"""
from __future__ import annotations

import csv
import json
import math
import pathlib

HERE = pathlib.Path(__file__).resolve().parent
DL = HERE.parents[1]                                   # desktop-lpbf/
FT = DL / "fast-track"
SIM = HERE / "sim"
OUT = HERE / "out"
TAX = 0.0745                                           # Provo, UT (fast-track/lean/prices.csv tax_rate, read 2026-12-12)
RATE_PER_H = 30.0                                      # lab labor placeholder, as fast-track/lean (not used in cost)
AREA = "bed_recoater"
COLS = ["option_id", "area", "description", "vendor", "part_numbers", "qty", "cost_low_usd", "cost_exp_usd",
        "cost_high_usd", "lead_days_low", "lead_days_exp", "lead_days_high", "byu_hours", "safety_pass", "safety_notes",
        "function_metrics", "status", "source_url", "read_utc", "notes"]


# ----------------------------------------------------------------------------------------------- price reads ------
def reads():
    """reads.csv: key -> row (price, lead text, url, read time, status)."""
    out = {}
    with open(HERE / "reads.csv", newline="") as f:
        for r in csv.DictReader(f):
            out[r["key"]] = r
    return out


def xq():
    """Made-piece quotes already in the repo (Xometry least/standard/fastest, SendCutSend), by piece id."""
    rows = {}
    with open(FT / "fab" / "out" / "xometry-quotes.csv", newline="") as f:
        for r in csv.DictReader(f):
            rows[r["piece"]] = r
    return rows


def oshcut():
    """OSH Cut instant quotes for the flat versions (fast-track/quotes/quotes.csv), by part: list of rows."""
    rows = {}
    with open(FT / "quotes" / "quotes.csv", newline="") as f:
        for r in csv.DictReader(f):
            rows.setdefault(r["part"], []).append(r)
    return rows


def days(date_s, ordered="2026-12-11"):
    """Calendar days from the quote date to a 'YYYY-MM-DD' arrival."""
    import datetime as dt
    if not date_s:
        return None
    d = date_s[:10]
    try:
        return (dt.date.fromisoformat(d) - dt.date.fromisoformat(ordered)).days
    except ValueError:
        return None


# ----------------------------------------------------------------------------------------------- sim results ------
def load_json(p):
    p = pathlib.Path(p)
    return json.loads(p.read_text()) if p.exists() else None


def dem_spread(case):
    """This study's spreading runs (sim/dem/out/spread_<case>.json)."""
    return load_json(SIM / "dem" / "out" / f"spread_{case}.json")


def pr355_spread(case):
    return load_json(DL / "analysis" / "out" / "powder" / "deposit" / f"spread_{case}.json")


# ----------------------------------------------------------------------------------------------- geometry ---------
RHO_ALSI = 2.68          # g/cm3
RHO_APP = 1.40           # g/cm3 apparent (Kraner et al. 2020, as fast-track's budget.py)
LAYER_UM = 30.0
PACK_LAYER = 0.50        # powder-bed packing a steady layer reaches (estimate; DEM single strokes give 0.16-0.28)

PLATES = {
    # id: shape, dims (mm), stack (substrate, heater plate) heights, well, build (what the first build makes)
    "D25": dict(shape="round", d=24.8, use_d=20.0, h_sub=6.0, h_hp=24.0, build="1 density cube 10 x 10 x 10 mm",
                cubes=1, bars=0, scan_mm2=100.0, height_mm=10.0, slit_mm=30.0, stroke_mm=66.6,
                pieces=["MK-29a", "MK-29b", "MK-29c", "MK-06d"], note="the Ø25 sleeve in the Ø40 well (FT-1T3's swap-in)"),
    "D40": dict(shape="round", d=39.8, use_d=30.0, h_sub=6.0, h_hp=28.0, build="4 density cubes 10 x 10 x 10 mm",
                cubes=4, bars=0, scan_mm2=367.0, height_mm=10.0, slit_mm=44.4, stroke_mm=66.6,
                pieces=["MK-03", "MK-04", "MK-05", "MK-06a", "MK-16"], note="FT-1's Ø40 bed (well block MK-03)"),
    "B1": dict(shape="rect", a=112.0, b=22.0, h_sub=6.0, h_hp=24.0, build="1 sub-size E8 bar blank 104 x 13 x 11 mm",
               cubes=0, bars=1, scan_mm2=1352.0, height_mm=11.0, slit_mm=26.4, stroke_mm=140.5,
               pieces=["MK-24", "MK-25", "MK-26", "MK-06c", "MK-30"],
               note="a one-bar version of the T3 bed: the T3 pieces narrowed to 22 mm (quotes scaled from the T3's)"),
    "B2": dict(shape="rect", a=112.0, b=36.0, h_sub=6.0, h_hp=24.0, build="2 sub-size E8 bar blanks 104 x 13 x 11 mm",
               cubes=0, bars=2, scan_mm2=2704.0, height_mm=11.0, slit_mm=40.4, stroke_mm=140.5,
               pieces=["MK-24", "MK-25", "MK-26", "MK-06c", "MK-30"],
               note="a two-bar version of the T3 bed (quotes scaled from the T3's)"),
    "T3": dict(shape="rect", a=112.0, b=51.0, h_sub=6.0, h_hp=24.0, build="3 sub-size E8 bar blanks 104 x 13 x 11 mm",
               cubes=0, bars=3, scan_mm2=4056.0, height_mm=11.0, slit_mm=55.4, stroke_mm=140.5,
               pieces=["MK-24", "MK-25", "MK-26", "MK-06c", "MK-30"], note="FT-1T3's three-bar bed"),
}


def plate_area(p):
    return math.pi / 4 * p["d"] ** 2 if p["shape"] == "round" else p["a"] * p["b"]


def plate_perim(p):
    return math.pi * p["d"] if p["shape"] == "round" else 2 * (p["a"] + p["b"])


def layer_mass_g(p, um=LAYER_UM, pack=PACK_LAYER):
    """Powder a layer takes on the plate: area x thickness x packing x density (g)."""
    return plate_area(p) * um * 1e-3 * pack * RHO_ALSI * 1e-3


# ----------------------------------------------------------------------------------------------- thermal ---------
# The plate's allowed absorbed laser heat that keeps the build within +10 K of 200 °C, fitted to ft_thermal.py's two
# beds (analysis/out/fea/thermal.json derived.pz0 for the Ø40, thermal_t3.json derived for the T3; the -20 K block
# cases from their 'sens' runs) as P10 = a x top area + b x perimeter, one fit per block setting. sim/thermal/ refines
# this (thermal_scaling.py) and checks it on new geometry where ft_thermal.py could run.
P10_FIT = {"setpoint": (3.58e-3, 0.0784), "minus20K": (5.45e-3, 0.1585)}
E_PER_MM2 = 258.0 / 126.9      # J/mm2 at 300 W: 258 W used at 13.7 cm3/h, 30 um (configurations section 1)
AREA_RATE = 126.9              # mm2/s


def thermal_for(pid, heat="setpoint", A=0.45):
    """P10, layer time, dwell and build hours of the first coupons at 300 W: from sim/thermal/out/thermal_scaling.json
    (the FE-calibrated scaling) when it exists, else the fit above."""
    p = PLATES[pid]
    sim = load_json(SIM / "thermal" / "out" / "thermal_scaling.json")
    if sim and pid in sim.get("P10_W", {}) and heat in sim["P10_W"][pid]:
        pl = sim["plates"][pid]
        r = pl["by_heat"][heat][f"A{A:.2f}"]
        return dict(P10_W=sim["P10_W"][pid][heat], E_layer_J=pl["E_layer_J"], t_nodwell_s=pl["nodwell_layer_s"],
                    t_layer_s=r["layer_s"], dwell_s=r["dwell_s"], layers=pl["layers"], build_h=r["build_h"],
                    nodwell_h=pl["nodwell_build_h"], status=sim["status"], cold_block_C=pl["cold_block_C"],
                    cold_gap_close_um=pl["cold_gap_close_um"], cold_plate_heater_idle_W=pl["cold_plate_heater_idle_W"])
    a, b = P10_FIT["minus20K" if heat == "minus20K" else "setpoint"]
    P10 = a * plate_area(p) + b * plate_perim(p)
    E = p["scan_mm2"] * E_PER_MM2
    t_on = p["scan_mm2"] / AREA_RATE
    t_nodwell = t_on + 2 * p["stroke_mm"] / 40.0 + 1.5
    t_layer = max(t_nodwell, A * E / P10)
    n = p["height_mm"] / (LAYER_UM * 1e-3)
    return dict(P10_W=P10, E_layer_J=E, t_nodwell_s=t_nodwell, t_layer_s=t_layer, dwell_s=t_layer - t_nodwell,
                layers=n, build_h=n * t_layer / 3600, nodwell_h=n * t_nodwell / 3600, status="estimate")


# ----------------------------------------------------------------------------------------------- write ------------
def fm(d):
    return json.dumps(d, ensure_ascii=False, separators=(", ", ": "))


def write_pieces(path):
    """The custom pieces each bed still needs, with every quoted outside-shop route (options_data.ROUTES)."""
    from options_data import ROUTES, _pieces, days
    names = {}
    with open(FT / "fab" / "out" / "xometry-quotes.csv", newline="") as f:
        for r in csv.DictReader(f):
            names[r["piece"]] = r["name"]
    names["CLAMP"] = "bought 1/2 in. flange-mount shaft clamp + laser-cut adapter, in place of MK-15c (estimate)"
    L = ["# Custom pieces each bed still needs, and who can make them", "",
         "Every route below is an instant quote already in the repo (2026-12-11: `fast-track/fab/out/xometry-quotes.csv`, "
         "`fast-track/quotes/quotes.csv` for the flat versions, `fast-track/lean/out/made-parts.csv`), or one the "
         "outsourced-parts run (issue 391) read on 2026-12-12 for the simplified pieces (its `options.csv` rows "
         "`MP-<piece>-S*` on `claude/pareto-outsourced-parts-20261212`), except the lab-made Macor standoffs and the "
         "estimated clamp. Days are from the Dec 11 quote date to arrival at BYU. "
         "The one- and two-bar beds use the T3's pieces narrowed (prices x0.85 and x0.92, estimate).", ""]
    for pid, title in (("D25", "Ø25 sleeve bed"), ("D40", "Ø40 bed (FT-1)"), ("T3", "112 x 51 three-bar bed (FT-1T3)")):
        L += [f"## {title}", "", "| piece | what | routes (price, arrives, days) | cheapest | fastest |",
              "|---|---|---|---|---|"]
        for p in _pieces(pid) + ["CLAMP"]:
            rs = ROUTES[p]
            txt = "; ".join(f"{r[2]} ${r[0]:.2f}, {r[1]} ({days(r[1], '2026-12-11')} d)" for r in rs)
            ch = min(rs, key=lambda r: (r[0], r[1]))
            fa = min(rs, key=lambda r: (r[1], r[0]))
            L.append(f"| {p} | {names.get(p, '')[:60]} | {txt} | ${ch[0]:.2f} | {fa[1]} |")
        L.append("")
    path.write_text("\n".join(L) + "\n")


REFS = {  # the repo's own designs, kept in options.csv whether or not they are on the front
    "BR-C-D40-LEAST-VSR20E-LSM150-CORD-HOP40-setpoint": "FT-1 as drawn (Ø40 bed, X-VSR20A-E01, hopper and cord)",
    "BR-C-T3-LEAST-VSR20E-LSM150-CORD-HOPT3-setpoint": "FT-1T3 as drawn (three-bar bed)",
    "BR-C-D40-LEAST-MTS50-LSM150-CORD-HOP40-FIX-setpoint": "the lean costing's stage on the Ø40, hopper fixed",
    "BR-C-T3-LEAST-MTS50-LSM150-CORD-HOPT3-setpoint": "the lean costing's stage on the T3",
}


def main():
    from options_data import components, combinations   # the data and the combination rules
    from front import write_front, picks
    R = reads()
    comps = components(R, xq(), oshcut(), PLATES)
    combos = combinations(comps, PLATES, thermal_for, dem_spread, pr355_spread, layer_mass_g, SIM)
    OUT.mkdir(exist_ok=True)
    front = write_front(combos, OUT / "front.md")
    pk = picks(combos, OUT / "picks.md")
    pick_ids = {v for d in pk.values() for v in d.values()}
    keep = [c for c in combos if c["flat"]["on_front"] or c["flat"]["option_id"] in REFS
            or c["flat"]["option_id"] in pick_ids]
    for c in keep:
        if c["flat"]["option_id"] in REFS:
            c["row"]["notes"] = f"Reference: {REFS[c['flat']['option_id']]}. " + c["row"]["notes"]
    rows = [c["row"] for c in comps.values()] + [c["row"] for c in keep]
    with open(HERE / "options.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=COLS)
        w.writeheader()
        for r in rows:
            w.writerow({k: r.get(k, "") for k in COLS})
    keys = list(combos[0]["flat"].keys())
    import gzip
    with gzip.open(OUT / "combos.csv.gz", "wt", newline="") as f:   # every combination, with its gate notes
        w = csv.DictWriter(f, fieldnames=keys)
        w.writeheader()
        for c in combos:
            w.writerow(c["flat"])
    with open(OUT / "front.csv", "w", newline="") as f:              # the front and the references, plain text
        w = csv.DictWriter(f, fieldnames=keys)
        w.writeheader()
        for c in keep:
            w.writerow(c["flat"])
    old = OUT / "combos.csv"
    if old.exists():
        old.unlink()
    write_pieces(OUT / "made_pieces.md")
    print(f"options.csv: {len(rows)} rows ({len(comps)} components, {len(keep)} combinations: {len(front)} on the "
          f"front + references); out/combos.csv.gz: {len(combos)} combinations, {sum(c['ok'] for c in combos)} pass the gates")


if __name__ == "__main__":
    main()
