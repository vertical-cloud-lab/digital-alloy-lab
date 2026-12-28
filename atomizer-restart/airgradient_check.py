"""Room air around the atomizer while its cone port sat open (#668).

Recomputes the issue's table from byu-vcl's AirGradient archive (monitor CB 154, inside the atomizer enclosure
since 29 Sep 2026), and checks whether the monitor dropped out or moved. Reads the archive at a pinned commit, so
the numbers don't change when the archive grows.

    python atomizer-restart/airgradient_check.py            # fetch from GitHub (public repo, no token)
    python atomizer-restart/airgradient_check.py --data DIR # or read a local copy of data/airgradient/CB-154

Writes out/airgradient_summary.json and out/airgradient_summary.md next to this file.
"""

import argparse
import csv
import io
import json
import math
import statistics as st
import urllib.request
from collections import defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path

ARCHIVE_SHA = "8b5e4f6e0b62feb09cf7bd4571009b616a0a0691"  # "readings to 2026-12-28T09:32Z"
BASE = f"https://raw.githubusercontent.com/vertical-cloud-lab/byu-vcl/{ARCHIVE_SHA}/data/airgradient/CB-154"
MST = timedelta(hours=-7)  # Provo in winter (America/Denver, no DST after Nov 1)
START = datetime(2026, 11, 17, 7, 0, tzinfo=timezone.utc)  # Nov 17 00:00 MST, the day the cup came off
OUT = Path(__file__).resolve().parent / "out"


def read_csv(rel, data_dir):
    if data_dir:
        text = (Path(data_dir) / rel).read_text()
    else:
        with urllib.request.urlopen(f"{BASE}/{rel}", timeout=60) as r:
            text = r.read().decode()
    return list(csv.DictReader(io.StringIO(text)))


def ts(s):
    return datetime.strptime(s[:19], "%Y-%m-%dT%H:%M:%S").replace(tzinfo=timezone.utc)


def dew_point(t_c, rh):
    """Magnus form with Alduchov & Eskridge (1996) constants, over water, good to ~0.1 C for -40..50 C."""
    a, b = 17.625, 243.04
    g = math.log(rh / 100.0) + a * t_c / (b + t_c)
    return b * g / (a - g)


def rows_of(files, data_dir):
    out = []
    for f in files:
        for r in read_csv(f, data_dir):
            try:
                out.append({"t": ts(r["timestamp"]), "T": float(r["atmp"]), "RH": float(r["rhum"]),
                            "co2": float(r["rco2"]) if r["rco2"] else None,
                            "pm25": float(r["pm02_corrected"]) if r["pm02_corrected"] else None,
                            "wifi": float(r["wifi"]) if r["wifi"] else None})
            except (ValueError, KeyError):
                continue
    out.sort(key=lambda x: x["t"])
    return out


def summarize(rows, step_min):
    T = [r["T"] for r in rows]
    RH = [r["RH"] for r in rows]
    D = [dew_point(r["T"], r["RH"]) for r in rows]

    def stats(v):
        s = sorted(v)
        return {"min": round(s[0], 1), "p5": round(s[len(s) // 20], 1), "median": round(st.median(s), 1),
                "p95": round(s[len(s) * 19 // 20], 1), "max": round(s[-1], 1)}

    imax = max(range(len(D)), key=D.__getitem__)
    gaps = [(rows[k]["t"], rows[k + 1]["t"]) for k in range(len(rows) - 1)
            if rows[k + 1]["t"] - rows[k]["t"] > timedelta(minutes=3 * step_min)]
    longest = max((b - a for a, b in gaps), default=timedelta(0))
    return {
        "from_utc": rows[0]["t"].isoformat(), "to_utc": rows[-1]["t"].isoformat(), "n": len(rows),
        "rh_pct": stats(RH), "temp_c": stats(T), "dew_point_c": stats(D),
        "peak": {"utc": rows[imax]["t"].isoformat(), "T": rows[imax]["T"], "RH": rows[imax]["RH"],
                 "dew_point_c": round(D[imax], 1)},
        "hours_rh_ge_30": round(sum(1 for x in RH if x >= 30) * step_min / 60, 1),
        "gaps_over_3_steps": len(gaps), "longest_gap_min": round(longest.total_seconds() / 60, 1),
        "pm25_median_ug_m3": round(st.median([r["pm25"] for r in rows if r["pm25"] is not None]), 2),
    }


def wifi_jumps(rows, db=12):
    """Steps in WiFi signal strength. A monitor that is carried somewhere else usually also shows a step in
    temperature, humidity or CO2 at the same minute."""
    out, prev = [], None
    for r in rows:
        if r["wifi"] is None:
            continue
        if prev is not None and abs(r["wifi"] - prev) >= db:
            out.append({"utc": r["t"].isoformat(), "mst": (r["t"] + MST).strftime("%a %b %d %H:%M"),
                        "from_dbm": prev, "to_dbm": r["wifi"], "T": r["T"], "RH": r["RH"], "co2": r["co2"]})
        prev = r["wifi"]
    return out


def daily_range(rows):
    by = defaultdict(list)
    for r in rows:
        by[(r["t"] + MST).date()].append(r["T"])
    swings = {d: max(v) - min(v) for d, v in by.items() if len(v) > 200}
    before = [s for d, s in swings.items() if d.isoformat() < "2026-11-14"]
    after = [s for d, s in swings.items() if d.isoformat() >= "2026-11-21"]
    return round(st.median(before), 1), round(st.median(after), 1)


def monthly(data_dir):
    out = {}
    for m in ["02", "03", "04", "05", "06", "07", "08", "09", "10", "11", "12"]:
        rows = [r for r in read_csv(f"daily/2026-{m}.csv", data_dir) if r["atmp"] and r["rhum"]]
        rh = [float(r["rhum"]) for r in rows]
        dp = [dew_point(float(r["atmp"]), float(r["rhum"])) for r in rows]
        out[f"2026-{m}"] = {"days": len(rows), "rh_median": round(st.median(rh)), "dew_point_median": round(st.median(dp), 1)}
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", help="local copy of data/airgradient/CB-154 (default: fetch the pinned archive)")
    a = ap.parse_args()

    five = [r for r in rows_of(["5min/2026-10.csv", "5min/2026-11.csv", "5min/2026-12.csv"], a.data)]
    raw = [r for r in rows_of(["raw/2026-11.csv", "raw/2026-12.csv"], a.data) if r["t"] >= START]
    win5 = [r for r in five if r["t"] >= START]
    swing_before, swing_after = daily_range(five)
    res = {
        "archive": f"vertical-cloud-lab/byu-vcl@{ARCHIVE_SHA}, data/airgradient/CB-154",
        "window_start_utc": START.isoformat(),
        "five_minute": summarize(win5, 5),
        "one_minute_raw": summarize(raw, 1),
        "wifi_jumps": wifi_jumps(raw),
        "daily_temp_swing_median_c": {"oct1_to_nov13": swing_before, "nov21_on": swing_after},
        "monthly_daily_means": monthly(a.data),
    }
    OUT.mkdir(exist_ok=True)
    (OUT / "airgradient_summary.json").write_text(json.dumps(res, indent=1) + "\n")

    f, r1 = res["five_minute"], res["one_minute_raw"]
    L = ["# Room air in the atomizer enclosure, Nov 17 to Dec 28 2026 (`airgradient_check.py`)", "",
         f"Archive: `{res['archive']}`. Window from Nov 17 00:00 MST to the last reading.", "",
         "| | 5-minute buckets: min / median / max | 1-minute readings (from Nov 18 04:43 UTC): min / median / max |",
         "|---|---|---|"]
    for k, name in [("rh_pct", "Relative humidity (%)"), ("temp_c", "Temperature (°C)"),
                    ("dew_point_c", "Dew point (°C, calculated)")]:
        L.append(f"| {name} | {f[k]['min']} / {f[k]['median']} / {f[k]['max']} | "
                 f"{r1[k]['min']} / {r1[k]['median']} / {r1[k]['max']} |")
    L += ["", f"- 95 % of the 5-minute dew points are at or below {f['dew_point_c']['p95']} °C. "
          f"The peak ({f['peak']['dew_point_c']} °C, RH {f['peak']['RH']:.0f} %) is at {f['peak']['utc']} "
          f"(Nov 19, about 16:00 MST), a 10-minute blip with a 1.5 °C dip in temperature. "
          f"RH was 30 % or more for {f['hours_rh_ge_30']} h in all.",
          f"- Dropouts: the 5-minute record has {f['gaps_over_3_steps']} gaps; the longest gap in the 1-minute "
          f"record is {r1['longest_gap_min']} min.",
          f"- Fine dust: median PM2.5 {f['pm25_median_ug_m3']} µg/m³ (optical sensor; it doesn't see lint or fibers).",
          f"- Daily temperature swing: median {swing_before} °C from Oct 1 to Nov 13, {swing_after} °C from Nov 21 "
          "(no atomizer runs since Nov 13).", "", "WiFi signal steps (12 dB or more):", "",
          "| UTC | MST | dBm | T (°C) | RH (%) | CO2 (ppm) |", "|---|---|---|---|---|---|"]
    for j in res["wifi_jumps"]:
        L.append(f"| {j['utc'][:16]} | {j['mst']} | {j['from_dbm']:.0f} → {j['to_dbm']:.0f} | {j['T']} | "
                 f"{j['RH']:.0f} | {j['co2']:.0f} |")
    L += ["", "Monthly medians of the daily means (the monitor was in the room until Sep 29, then in the enclosure):",
          "", "| Month | Days | RH (%) | Dew point (°C) |", "|---|---|---|---|"]
    for m, v in res["monthly_daily_means"].items():
        L.append(f"| {m} | {v['days']} | {v['rh_median']} | {v['dew_point_median']} |")
    (OUT / "airgradient_summary.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
