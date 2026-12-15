"""Summary tables of the timing model for the README (issue 441).

    python desktop-lpbf/large-format/timing_summary.py

Reads out/timing/builds.csv (spreading at 100 mm/s), builds_spread50.csv and builds_spread200.csv (every
spreading and leveling speed at 50 and 200 mm/s) from timing_model.py, and the largest-parts fit
(largest-lpbf-parts/fit.json, PR 444). Writes out/timing/summary.md and summary.json.
"""

import csv
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
T = HERE / "out" / "timing"
MACHINES = [("array", "fixed array, 1 laser per 400 mm field"), ("gantry8", "gantry, 8 heads"),
            ("gantry4", "gantry, 4 heads"), ("gantry2x4", "gantry train, 2 x 4 heads"),
            ("headxy4", "4 roaming heads, local leveler"), ("tiles2", "tiles, 2 lasers"),
            ("rotary8", "rotary bed, 8 lasers"), ("lpded", "LP-DED, 1 head"), ("wded", "wire arc DED, 1 torch")]


def load(name):
    out = {}
    for r in csv.DictReader(open(T / name)):
        out[(r["machine"], r["material"], r["part"], int(float(r["D_mm"])))] = r
    return out


def f(r, k):
    try:
        return float(r[k])
    except (TypeError, ValueError, KeyError):
        return None


def main():
    b100, b50, b200 = load("builds.csv"), load("builds_spread50.csv"), load("builds_spread200.csv")
    fit = json.load(open(HERE / "largest-lpbf-parts" / "fit.json"))
    lines, data = [], {"builds": [], "spread": [], "per_laser": []}
    # 1. build time and rate, IN718, 1 m and 2 m parts
    lines += ["### Build time (h) and average rate (cm³/h), IN718, spreading at 100 mm/s", "",
              "| part | size (m) | solid (L) | PR 444 fit, real builds (h) | " + " | ".join(lbl for _, lbl in MACHINES) + " |",
              "|---|---|---|---|" + "---|" * len(MACHINES)]
    fb = fit["fit_build_time_vs_volume"]
    for part in ("ring", "nozzle", "truss", "block"):
        for D in (1000, 2000):
            cells = []
            vol = None
            for mid, _ in MACHINES:
                r = b100.get((mid, "in", part, D))
                if r is None:
                    cells.append("-")
                    continue
                vol = f(r, "volume_cm3") or vol
                h, rate = f(r, "hours"), f(r, "rate_cm3_h")
                if mid in ("lpded", "wded") and str(r.get("ded_applicable", "1")).lower() in ("0", "false", "no"):
                    cells.append("n/a")
                    continue
                cells.append(f"{h:,.0f} h ({rate:,.0f})" if h is not None and rate is not None else "-")
                data["builds"].append({"part": part, "D_mm": D, "machine": mid, "hours": h, "rate_cm3_h": rate,
                                       "n_lasers": f(r, "n_lasers"), "powder_share": f(r, "powder_share"),
                                       "check_share": f(r, "check_share"), "volume_cm3": f(r, "volume_cm3")})
            t_fit = 10 ** fb["intercept_log10_h"] * vol ** fb["slope"]
            lines.append(f"| {part} | {D / 1000:g} | {vol / 1000:,.0f} | {t_fit:,.0f} | " + " | ".join(cells) + " |")
    # 2. share of the build that is powder handling, against spreading speed
    lines += ["", "### Share of the build spent on powder (recoat or leveling), against spreading speed, IN718", "",
              "| part | size (m) | machine | lasers | 50 mm/s | 100 mm/s | 200 mm/s | build time at 50 / 100 / 200 mm/s (h) |",
              "|---|---|---|---|---|---|---|---|"]
    for part in ("ring", "nozzle"):
        for D in (1000, 2000):
            for mid in ("array", "gantry8", "headxy4", "rotary8"):
                rr = [b.get((mid, "in", part, D)) for b in (b50, b100, b200)]
                if any(r is None for r in rr):
                    continue
                sh = [f(r, "powder_share") for r in rr]
                hh = [f(r, "hours") for r in rr]
                lines.append(f"| {part} | {D / 1000:g} | {mid} | {f(rr[1], 'n_lasers'):.0f} | " +
                             " | ".join(f"{100 * s:.0f} %" for s in sh) + " | " + " / ".join(f"{h:,.0f}" for h in hh) + " |")
                data["spread"].append({"part": part, "D_mm": D, "machine": mid, "powder_share": sh, "hours": hh})
    # 3. per-laser rate of the model against PR 444's measured builds
    lines += ["", "### Per-laser rate in the model against real builds (PR 444)", "",
              "| machine | part, size | lasers | rate (cm³/h) | per laser (cm³/h) |", "|---|---|---|---|---|"]
    for mid in ("m400-4", "nxg600", "big2m", "array", "gantry8", "rotary8"):
        for part, D in (("nozzle", 1000), ("ring", 1000), ("nozzle", 2000)):
            r = b100.get((mid, "in", part, D))
            if r is None or f(r, "rate_cm3_h") is None:
                continue
            n = f(r, "n_lasers")
            lines.append(f"| {mid} | {part}, {D / 1000:g} m | {n:.0f} | {f(r, 'rate_cm3_h'):.0f} | {f(r, 'rate_cm3_h') / n:.1f} |")
            data["per_laser"].append({"machine": mid, "part": part, "D_mm": D, "n_lasers": n,
                                      "rate_cm3_h": f(r, "rate_cm3_h"), "per_laser": f(r, "rate_cm3_h") / n})
    o1, pl = fit["rate_cm3_h_builds_over_1000_cm3"], fit["rate_per_laser_cm3_h"]
    lines += ["", f"PR 444's real builds: median {o1['median']:.0f} cm³/h for builds over 1 L (n = {o1['n']}), and "
              f"{pl['median']:.1f} cm³/h per laser (range {pl['min']:.1f}-{pl['max']:.1f}, n = {pl['n']}). Its fit, "
              f"T = {10 ** fb['intercept_log10_h']:.2f} h x V^{fb['slope']:.2f} (V in cm³), gives the 'real builds' column; "
              "see largest-lpbf-parts/README.md. The model's hours are for 80 um layers at 1 kW with no supports, so "
              "they are a lower bound; compare set-ups with each other, not with the fit."]
    (T / "summary.md").write_text("\n".join(lines) + "\n")
    # compact tables for the README
    cols = [("array", "fixed array"), ("gantry8", "gantry, 8 heads"), ("gantry2x4", "gantry train, 2 x 4"),
            ("headxy4", "roaming heads, 4"), ("rotary8", "rotary bed, 8"), ("lpded", "LP-DED, 1 head"),
            ("wded", "wire arc DED, 1 torch")]
    rd = ["| IN718 part | solid (L) | real builds, PR 444 fit | " + " | ".join(c for _, c in cols) + " |",
          "|---|---|---|" + "---|" * len(cols)]
    for part in ("ring", "nozzle", "truss", "block"):
        for D in (1000, 2000):
            r0 = b100.get(("array", "in", part, D))
            vol = f(r0, "volume_cm3")
            t_fit = 10 ** fb["intercept_log10_h"] * vol ** fb["slope"]
            cells = []
            for mid, _ in cols:
                r = b100.get((mid, "in", part, D))
                if r is None:
                    cells.append("-")
                elif mid in ("lpded", "wded") and str(r.get("ded_applicable", "1")).lower() in ("0", "false", "no"):
                    cells.append("n/a")
                else:
                    n = f(r, "n_lasers")
                    lz = f" ({n:.0f} lasers)" if mid == "array" else ""
                    cells.append(f"{f(r, 'hours'):,.0f} h{lz}")
            rd.append(f"| {part}, {D / 1000:g} m | {vol / 1000:,.0f} | {t_fit:,.0f} h | " + " | ".join(cells) + " |")
    rs = ["| IN718 part | set-up | lasers | powder share at 50 / 100 / 200 mm/s | build time at 50 / 100 / 200 mm/s |",
          "|---|---|---|---|---|"]
    for e in data["spread"]:
        r = b100.get((e["machine"], "in", e["part"], e["D_mm"]))
        rs.append(f"| {e['part']}, {e['D_mm'] / 1000:g} m | {e['machine']} | {f(r, 'n_lasers'):.0f} | " +
                  " / ".join(f"{100 * x:.0f} %" for x in e["powder_share"]) + " | " +
                  " / ".join(f"{h:,.0f} h" for h in e["hours"]) + " |")
    (T / "summary_readme.md").write_text("\n".join(rd) + "\n\n" + "\n".join(rs) + "\n")
    json.dump(data, open(T / "summary.json", "w"), indent=1)
    print("\n".join(lines))


if __name__ == "__main__":
    main()
