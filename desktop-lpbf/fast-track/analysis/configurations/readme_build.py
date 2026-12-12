"""Write analysis/out/configurations/README.md from readme_parts/*.md and the tables (PR 294, 2026-12-11).

The prose is in readme_parts/, one file per section. The tables are made here from configurations.csv, each area's
convergence.csv and the plots folder, so the README's numbers are the table's numbers. A part may hold these tags:
    {{machines_tables}}   the machine rows, in two tables (cost and schedule; physics)
    {{made_table}}        machined against flat
    {{lasers_tables}}     the laser rows, in two tables (supply, cooling, price; process, thermal, structure)
    {{convergence_table}} every area's convergence.csv, one line per check
    {{plots_table}}       the plots, with the message each one carries
    {{counts}}            rows, columns and records in the three CSV files

Run after build_table.py:  python readme_build.py
"""
from __future__ import annotations

import csv
import pathlib
import re

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE.parents[0] / "out" / "configurations"
PARTS = HERE / "readme_parts"
ORDER = ["head", "findings", "tables", "process", "thermal", "gas", "struct", "powder", "power", "machines", "checks",
         "notdone", "rerun", "plots"]
DASH = "–"


def read_csv(p):
    if not p.exists():
        return []
    with open(p, newline="") as f:
        return list(csv.DictReader(f))


def fnum(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def num(v, nd=0, unit=""):
    """A cell: a number to nd decimals with thousands separators, the text as it is, or a dash when empty."""
    if v is None or str(v).strip() == "":
        return DASH
    x = fnum(v)
    if x is None:
        return str(v)
    s = f"{x:,.{nd}f}"
    return s + unit


def usd(v):
    """Prices to the nearest $500, halves up; a price that rounds to 0 is 'under $250'."""
    x = fnum(v)
    if x is None:
        return DASH if not str(v or "").strip() else str(v)
    r = int(x / 500.0 + 0.5) * 500
    return "under $250" if r == 0 else f"${r:,}"


def rng(row, lo, hi, nd=0, money=False):
    a, b = row.get(lo, ""), row.get(hi, "")
    if not str(a).strip() and not str(b).strip():
        return DASH
    f = usd if money else (lambda v: num(v, nd))
    return f(a) if a == b or not str(b).strip() else f"{f(a)} to {f(b)}"


def table(rows, cols):
    """cols: [(header, fn(row) -> str, align)]. Columns with no value in any row are dropped."""
    keep = [(h, fn, al) for h, fn, al in cols if any(fn(r) not in (DASH, "") for r in rows)]
    if not keep or not rows:
        return "_Not in the table yet._"
    out = ["| " + " | ".join(h for h, _, _ in keep) + " |",
           "|" + "|".join("---:" if al == "r" else "---" for _, _, al in keep) + "|"]
    for r in rows:
        out.append("| " + " | ".join(fn(r) for _, fn, _ in keep) + " |")
    return "\n".join(out)


def c(name, nd=0, unit=""):
    return lambda r: num(r.get(name, ""), nd, unit)


def ident(r):
    return f"`{r['config_id']}`"


def machines_tables(R):
    M = [r for r in R if r["kind"] == "machine"]
    t1 = table(M, [
        ("Machine", ident, "l"),
        ("What it builds", lambda r: SHORT_BUILD.get(r["config_id"], r.get("build_envelope", DASH)), "l"),
        ("Cost with the planned laser", lambda r: rng(r, "cost_low_usd", "cost_high_usd", money=True), "r"),
        ("Weeks to first tracks", lambda r: rng(r, "first_tracks_weeks_low", "first_tracks_weeks_high", 1), "r"),
        ("Weeks to first coupons", lambda r: rng(r, "first_coupons_weeks_low", "first_coupons_weeks_high", 1), "r"),
        ("Weeks to first bars", lambda r: rng(r, "first_bars_weeks_low", "first_bars_weeks_high", 1), "r"),
        ("Shop hours, expected", c("shop_hours_expected_h"), "r"),
        ("O₂ expected, ppm", c("o2_expected_ppm"), "r"),
        ("Argon, L/min", c("argon_flow_L_min"), "r"),
        ("Argon a build, m³", c("argon_per_build_m3"), "r"),
        ("Build time, h", c("build_time_h"), "r"),
    ])
    t2 = table(M, [
        ("Machine", ident, "l"),
        ("Heater power to hold 200 °C, W", c("thermal_heater_held_200C_W"), "r"),
        ("Warm-up, min", c("thermal_warmup_min", 1), "r"),
        ("Plate drift over the reference build, no dwell, K (30 % / 60 % absorbed)",
         lambda r: pair(r, "thermal_plate_drift_no_dwell_A0.3_K", "thermal_plate_drift_no_dwell_A0.6_K", 1), "r"),
        ("Gas sheet over the bed, m/s", c("gas_sheet_speed_mean_m_s", 2), "r"),
        ("Peak shear at the powder, Pa", c("gas_bed_shear_max_Pa", 3), "r"),
        ("Peak shear, % of the lift range's top", c("gas_peak_shear_over_band_top_pct"), "r"),
        ("AlSi10Mg spatter back on the build area, % (gas on / still argon)",
         lambda r: pair(r, "gas_spatter_alsi10mg_back_on_build_pct", "gas_spatter_alsi10mg_back_on_build_still_pct", 1), "r"),
        ("Fume caught at the outlet, %", c("gas_fume_caught_pct"), "r"),
        ("First mode, bolted joints, Hz (frame as drawn / stiffer frame)",
         lambda r: pair(r, "struct_f1_bolted_Hz", "struct_f1_g4b_Hz", 1), "r"),
        ("Spot shift under gravity, µm", c("struct_spot_shift_gravity_um", 1), "r"),
        ("Dose a stroke, layers (pulsed)", c("dose_factor_pulsed", 1), "r"),
        ("Machine's own 120 V branch, A peak", c("power_machine_branch_peak_A", 1), "r"),
        ("Circuits with the planned laser", lambda r: (r.get("power_circuits_with_planned_laser", "") or DASH).split(":")[0], "r"),
        ("Typical draw, W", c("power_total_typical_W"), "r"),
    ])
    return ("**Cost, schedule and build** (from the fast track's own cost and schedule files; nothing simulated here)\n\n"
            + t1 + "\n\n**Thermal, gas, structure, powder and power**\n\n" + t2)


SHORT_BUILD = {
    "FT-0": "single tracks and one-layer pads on a Ø40 mm plate, spread by hand",
    "FT-1-d40": "Ø30 mm × 15 mm (density cubes)",
    "FT-1T3": "112 × 51 mm plate: three tensile-bar blanks, 11 mm tall",
    "FT-1V": "Ø30 mm × 15 mm, in a vacuum cube",
    "PR266": "Ø25 to Ø75 mm × 40 mm, Ø50 × 110 mm, and three bars",
}


def pair(r, a, b, nd=1):
    x, y = r.get(a, ""), r.get(b, "")
    if not str(x).strip() and not str(y).strip():
        return DASH
    return f"{num(x, nd)} / {num(y, nd)}"


def made_table(R):
    M = [r for r in R if r["kind"] == "made parts"]
    return table(M, [
        ("Made parts", ident, "l"),
        ("Pieces", c("pieces"), "l"),
        ("Shop hours: low / expected / high",
         lambda r: " / ".join(num(r.get(k, ""), 0) for k in ("shop_hours_low_h", "shop_hours_expected_h", "shop_hours_high_h")), "r"),
        ("Weeks to first coupons, one person (early / late start)", c("first_coupons_weeks_one_person"), "r"),
        ("Two people", c("first_coupons_weeks_two_people"), "r"),
        ("Made parts, expected cost", lambda r: usd(r.get("made_parts_cost_expected_usd", "")), "r"),
        ("First mode, bolted joints, Hz", c("struct_f1_bolted_Hz", 1), "r"),
        ("Flat minus machined, Hz", c("struct_f1_flat_minus_machined_Hz", 1), "r"),
        ("Lens sag under gravity, µm", c("struct_lens_sag_gravity_um", 1), "r"),
        ("Spot shift under gravity, µm", c("struct_spot_shift_gravity_um", 1), "r"),
    ])


def lasers_tables(R):
    Lz = [r for r in R if r["kind"] == "laser"]

    def name(r):
        n = r.get("name", "")
        n = re.sub(r"\s*\((?:OCO|Laser Resale|eBay)[^)]*\)", "", n)
        return n

    def price(r):
        v = r.get("laser_price_usd", "")
        return usd(v) if str(v).strip() else "by quote"

    t1 = table(Lz, [
        ("Laser", ident, "l"),
        ("Unit", name, "l"),
        ("Group", c("laser_group"), "l"),
        ("W", c("laser_power_W"), "r"),
        ("Spot, µm", c("spot_um"), "r"),
        ("Price", price, "r"),
        ("Supply", c("power_laser_supply"), "l"),
        ("Current, A", c("power_laser_current_A", 1), "r"),
        ("Breaker", c("power_laser_breaker"), "l"),
        ("Chiller", c("power_chiller_needed"), "l"),
        ("Circuits in all", c("power_circuits_total"), "r"),
        ("Typical draw with FT-1T3, W", c("power_total_typical_W"), "r"),
    ])
    t2 = table(Lz, [
        ("Laser", ident, "l"),
        ("W", c("laser_power_W"), "r"),
        ("Spot, µm", c("spot_um"), "r"),
        ("AlSi10Mg: power used, W", c("alsi10mg_best_power_W"), "r"),
        ("Hatch, µm", c("alsi10mg_best_hatch_um"), "r"),
        ("Build rate, cm³/h", c("alsi10mg_build_rate_cm3_h", 1), "r"),
        ("316L: build rate, cm³/h", c("ss316l_build_rate_cm3_h", 1), "r"),
        ("Three bars, no dwell, h (AlSi10Mg / 316L)",
         lambda r: pair(r, "alsi10mg_t3_bars_no_dwell_h", "ss316l_t3_bars_no_dwell_h", 1), "r"),
        ("Three bars with the dwell that holds 10 K, h (AlSi10Mg)", c("thermal_t3_build_time_plus10K_h", 1), "r"),
        ("Ø40 plate rise over a build, no dwell, K", c("thermal_d40_plate_rise_no_dwell_K", 1), "r"),
        ("Heat into the box, W", c("thermal_box_heat_d40_W"), "r"),
        ("Focus shift, mm (Ø40 / three-bar)",
         lambda r: pair(r, "thermal_focus_shift_d40_mm", "thermal_focus_shift_t3_mm", 2), "r"),
        ("Added head mass, kg", c("struct_head_added_mass_kg", 2), "r"),
        ("Spot shift from fiber pull, µm", c("struct_spot_shift_fiber_pull_um", 1), "r"),
        ("First mode with this fiber end, Hz (frame as drawn / stiffer frame)",
         lambda r: pair(r, "struct_f1_bolted_Hz", "struct_f1_g4b_Hz", 1), "r"),
    ])
    return ("**Supply, cooling and price** (prices to the nearest $500)\n\n" + t1
            + "\n\n**Process, thermal and structure** (AlSi10Mg simulated; 316L an estimate)\n\n" + t2)


AREA_NAME = {"thermal": "Thermal (finite elements)", "struct": "Structure (CalculiX)", "gas": "Gas (OpenFOAM)"}


HEADLINE = ("f1_Hz", "f1_flat_minus", "heater_power_total", "warmup", "warm_up", "drift", "plate_rise", "laser_heat_for_plus10K",
            "top_center", "sheet_speed_3mm_mean", "bed_shear_max", "fume_caught", "spatter_back_on_build_area")


def convergence_table():
    """The headline quantity of every checked case; each area's convergence.csv has every quantity and the notes."""
    out, n, total = [], 0, 0
    for area in ("struct", "thermal", "gas"):
        rows = read_csv(OUT / area / "convergence.csv")
        total += len(rows)
        last = None
        for r in rows:
            if not any(k in r.get("metric", "") for k in HEADLINE):
                continue
            vals = [fnum(r.get(k, "")) for k in ("coarse", "fine")]
            if "plate_rise" in r.get("metric", "") and None not in vals and max(abs(v) for v in vals) < 0.5:
                continue                                 # a rise of under 0.5 K: its relative change says nothing
            n += 1
            ch = fnum(r.get("change_pct", ""))
            hs = [num(r.get(k, ""), 2).rstrip("0").rstrip(".") if fnum(r.get(k, "")) is not None else DASH
                  for k in ("coarse_h_mm", "fine_h_mm")]
            case = r.get("case", "")
            mesh = f"{hs[0]} → {hs[1]}"
            dt = re.search(r"time steps (\S+) s and (\S+) s", r.get("note", "") or "")
            if hs[0] == hs[1] and dt:                    # the same mesh at two time steps
                mesh = f"{hs[0]} (time step {dt.group(1)} → {dt.group(2)} s)"
            out.append("| " + " | ".join([
                AREA_NAME[area] if last is None else "",
                case if case != last else "",
                r.get("metric", "").replace("_", " "),
                mesh,
                f"{num(r.get('coarse_nodes', ''))} → {num(r.get('fine_nodes', ''))}",
                f"{sig(r.get('coarse', ''))} → {sig(r.get('fine', ''))}",
                DASH if ch is None else ("0.0 %" if abs(ch) < 0.05 else f"{ch:+.1f} %"),
                "; ".join([c.strip() for i, c in enumerate((r.get("note", "") or "").split(";"))
                           if i == 0 or ("interpolated" in c and "plus10K" in r.get("metric", ""))]),
            ]) + " |")
            last = case
    if not n:
        return "_No convergence check has finished yet._"
    head = ["| Area | Case | Quantity | Mesh size, mm | Nodes or cells | Value | Change | Note |",
            "|---|---|---|---:|---:|---:|---:|---|"]
    tail = (f"\n\n{n} of the {total} checked quantities are shown. The rest, with the full notes, are in "
            "[`struct/convergence.csv`](struct/convergence.csv), [`thermal/convergence.csv`](thermal/convergence.csv) "
            "and [`gas/convergence.csv`](gas/convergence.csv).")
    return "\n".join(head + out) + tail


def sig(v, n=4):
    x = fnum(v)
    if x is None:
        return str(v) if str(v).strip() else DASH
    return f"{x:.{n}g}" if abs(x) < 1e5 else f"{x:,.0f}"


PLOT_NOTE = {
    "machines-cost-range.png": "what each machine costs with the planned laser, low to high",
    "machines-shop-hours.png": "shop hours for each machine's made parts",
    "machines-weeks-to-first-coupons.png": "weeks to first tracks, coupons and bars",
    "process-build-rate-by-laser-power.png": "build rate against rated power for every laser: the plateau above 300 W",
    "process-where-200-and-300-W-stop.png": "the widest hatch each power allows at full scan speed, by layer thickness",
    "process-three-bar-build-time-by-laser.png": "hours for the three-bar build with a 200, 300, 400 and 500 W laser",
    "power-120v-laser-current.png": "current of each 120 V laser against the 20 A and 30 A circuits' limits",
    "power-circuits-by-laser.png": "which circuits the room has to provide for seven representative lasers",
    "power-typical-draw-by-laser.png": "typical draw while building, by laser, with the chiller's share",
    "powder-deposit-evenness.png": "powder out of the hopper against time after a pulse: the three-bar bed's 1.5 mm slit stops at "
                                   "2.0 layers' worth, the Ø40's 3.0 mm slot is at 22 and still pouring at 0.4 s (90 over a stroke)",
    "powder-layer-quality-by-spreader.png": "share of the plate covered after one pass at a 40 µm gap, with packing, by spreader",
    "powder-parked-dose.png": "issue 413: powder out of the Ø40 hopper's re-cut 1.5 mm slit against time, dosed parked, for "
                              "316L and three AlSi10Mg lots, and 316L with no pulse, against the old 3.0 mm slot",
    "powder-load-and-dose-by-bed.png": "smallest powder load and dose per stroke for each bed",
    "thermal-heater-power-by-bed.png": "heater power to hold 200 °C against the heaters' rating, for both beds and the Ø25 sleeve",
    "thermal-plate-rise-vs-laser-heat.png": "how hot the plate runs against the laser heat it absorbs, for each bed",
    "thermal-t3-build-time-by-laser.png": "three-bar build time by laser, with and without the dwell that holds the plate within 10 K",
    "thermal-plate-over-build.png": "plate temperature layer by layer with no dwell, on both beds, at 30 and 60 % absorbed",
    "thermal-window-focus-shift.png": "focus shift from window heating against laser power, for the box, the cube and the three-bar bed",
    "struct-f1-machined-vs-flat.png": "first natural frequency with the machined and the flat-cut head mount",
    "struct-f1-joint-range.png": "first natural frequency over the range of bolted-joint stiffness",
    "struct-f1-vs-head-load.png": "first natural frequency against the mass each laser adds at the head, with the scan head "
                                  "and lens alone and with all of the head's parts",
    "struct-gusset-fix.png": "what PR 364's gusset fix changes on the head mount",
    "struct-spot-shift-vs-fiber-pull.png": "spot shift at the bed against the pull of the fiber",
    "struct-convergence.png": "mesh check of the first natural frequency and the spot shift, for six cases",
    "struct-tnut-joint-range.png": "first natural frequency and lens drop with the flat-stacked mount's slot-and-nut joints from "
                                   "loose to rigid",
    "gas-bed-shear-vs-pickup.png": "gas shear on the powder for each bed against the band where powder starts to lift",
    "gas-mesh-check-sheet-speed.png": "gas speed over the bed on each mesh",
    "gas-spatter-alsi10mg-d40.png": "where AlSi10Mg spatter lands on the Ø40 bed, by droplet size, with the gas off and on",
    "gas-spatter-316l-d40.png": "where 316L spatter lands on the Ø40 bed, by droplet size, with the gas off and on",
    "gas-spatter-alsi10mg-t3.png": "where AlSi10Mg spatter lands on the three-bar bed, by droplet size, with the gas off and on",
}


def plots_table():
    rows = []
    for p in sorted((OUT / "plots").glob("*.png")):
        if p.name not in PLOT_NOTE:          # a plot with no note yet is a draft: not listed (and not committed)
            continue
        rows.append(f"| [`{p.name}`](plots/{p.name}) | {PLOT_NOTE.get(p.name, '')} |")
    return "\n".join(["| Plot | What it shows |", "|---|---|"] + rows)


def counts(R):
    long_n = sum(1 for _ in open(OUT / "configurations_long.csv")) - 1
    cols = len(R[0]) if R else 0
    return f"{len(R)} rows and {cols} columns in `configurations.csv`; {long_n:,} records in `configurations_long.csv`"


def main():
    R = read_csv(OUT / "configurations.csv")
    extra = read_csv(OUT / "plots" / "plots.csv")          # optional: an area's own plot notes (file, shows)
    for r in extra:
        PLOT_NOTE.setdefault(r.get("file", ""), r.get("shows", ""))
    tags = {
        "machines_tables": machines_tables(R), "made_table": made_table(R), "lasers_tables": lasers_tables(R),
        "convergence_table": convergence_table(), "plots_table": plots_table(), "counts": counts(R),
    }
    text = []
    for name in ORDER:
        p = PARTS / f"{name}.md"
        if not p.exists():
            print(f"  part missing: {name}.md")
            continue
        s = p.read_text().strip("\n")
        for k, v in tags.items():
            s = s.replace("{{" + k + "}}", v)
        text.append(s)
    left = re.findall(r"\{\{[a-z_]+\}\}", "\n".join(text))
    if left:
        print("  unknown tags:", sorted(set(left)))
    (OUT / "README.md").write_text("\n\n".join(text) + "\n")
    print(f"wrote {OUT / 'README.md'} ({sum(len(t) for t in text):,} characters)")


if __name__ == "__main__":
    main()
