#!/usr/bin/env python3
"""SYNTHETIC data for the bench tests, to show analyze.py's report. Nothing here is measured.

    python example/make_example.py        # writes example/data/*.csv, then example/report.md and the charts

Every row's notes say SYNTHETIC, and every run name starts with SYN- (T3's runs keep the names A, B and C that the
analysis compares). The numbers are picked to look plausible (the purge from config.py's 23.6 L, 20 L/min and #493's
mixing factor, with a slow tail added for dead volume), not to predict anything. The synthetic run B is set to miss
the 1000 ppm mark on purpose, so the example shows what a FAIL and a "keep the Zaber" decision look like.
"""
import csv
import math
import os
import subprocess
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
D = os.path.join(HERE, "data")
SYN = "SYNTHETIC"
rng = np.random.default_rng(20261218)


def write(name, header, rows):
    with open(os.path.join(D, name), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)


def clock(t_s, start="09:00:00"):
    h, m, s = (int(v) for v in start.split(":"))
    t = h * 3600 + m * 60 + s + int(t_s)
    return "%02d:%02d:%02d" % (t // 3600 % 24, t // 60 % 60, t % 60)


def main():
    os.makedirs(D, exist_ok=True)
    T1H = ["test", "stage", "run", "point", "kind", "stroke", "reading_um", "stop_mm", "time", "operator", "notes"]
    write("runs.csv", ["run", "test", "stage", "date", "spread_mm_s", "return_mm_s", "indicator", "resolution_um",
                       "moving_mass_g", "baseline", "room_C_start", "room_C_end", "operator", "notes"], [
        ["SYN-T0", "T0", "none", "2026-12-30", "", "", "1 um indicator #1", 1, "", "", 21.4, 21.5, "XX", SYN],
        ["SYN-zaber-26", "T1", "zaber", "2026-12-30", 26, 26, "1 um indicator #1", 1, 520, "", 21.5, 21.9, "XX", SYN],
        ["SYN-byu-40", "T1", "byu", "2027-01-12", 40, 104, "1 um indicator #1", 1, 520, "", 21.2, 21.6, "XX", SYN],
        ["SYN-byu-26", "T1", "byu", "2027-01-12", 26, 26, "1 um indicator #1", 1, 520, "", 21.6, 21.8, "XX", SYN],
        ["SYN-byu-40-postT2", "T1", "byu", "2027-01-15", 40, 104, "1 um indicator #1", 1, 520, "SYN-byu-40", 21.3,
         21.5, "XX", SYN],
        ["SYN-T2", "T2", "byu", "2027-01-13", 40, 104, "", "", 520, "", 21.0, 21.9, "XX", SYN + ": surrogate"],
        ["SYN-zaber-t1b", "T1b", "zaber", "2026-12-30", "", "", "1 um indicator #1", 1, 520, "", 21.9, 22.0, "XX", SYN],
        ["SYN-byu-t1b", "T1b", "byu", "2027-01-12", "", "", "1 um indicator #1", 1, 520, "", 21.8, 21.9, "XX", SYN],
        ["SYN-byu-dose", "T1b", "byu", "2027-01-12", 40, 104, "1 um indicator #1", 1, 520, "", 21.9, 22.0, "XX", SYN],
        ["SYN-byu-dose-bench", "T1b", "byu", "2027-01-08", "", "", "1 um indicator #1", 1, 520, "", 21.0, 21.1, "XX",
         SYN + ": the early seat check, MK-43 on the bench"],
        ["SYN-byu-dose-bench-3000", "T1b", "byu", "2027-01-08", "", "", "1 um indicator #1", 1, 520,
         "SYN-byu-dose-bench", 21.3, 21.3, "XX", SYN + ": the same, after 3,000 doses"],
    ])

    # T0: a still gauge block, 20 lift-and-drop reads, 0.45 um of noise, shown to 1 um
    write("t0_floor.csv", T1H, [["T0", "none", "SYN-T0", "floor", "target", k, int(round(12.4 + rng.normal(0, 0.45))), "",
                                 clock(20 * k), "XX", SYN] for k in range(1, 21)])

    # T1: reading = (target height - this set's indicator zero) + noise + a slow drift; masters read the same zero
    heights = {"zaber": {"L": 12, "C": 41, "R": 16, "E1": 30, "E2": 52},     # a bowed, rolled path (made up)
               "byu": {"L": 5, "C": 9, "R": 6, "E1": 4, "E2": 15}}
    sets = [("zaber", "SYN-zaber-26", 0.75, 0.0), ("byu", "SYN-byu-40", 1.0, 0.0), ("byu", "SYN-byu-26", 0.8, 0.0),
            ("byu", "SYN-byu-40-postT2", 1.1, 1.5)]
    rows = []
    for stage, run, sig, moved in sets:
        t = 0
        for p, h in heights[stage].items():
            zero = rng.uniform(-40, 40)
            master = 25.0
            for k in range(3):
                rows.append(["T1", stage, run, p, "master", 0, int(round(master - zero + rng.normal(0, 0.3))), "",
                             clock(t), "XX", SYN])
            for k in range(1, 21):
                t += 25
                r = h + moved - zero + rng.normal(0, sig) + 0.03 * k
                stop = {"L": -45, "C": 0, "R": 45}.get(p, 0) + 69.95
                rows.append(["T1", stage, run, p, "target", k, int(round(r)), "%.4f" % stop, clock(t), "XX",
                             SYN + "; %s mm/s" % ("26/26" if "26" in run else "40/104")])
            for k in range(3):
                rows.append(["T1", stage, run, p, "master", 20, int(round(master - zero + 0.4 + rng.normal(0, 0.3))),
                             "", clock(t + 30), "XX", SYN])
            t += 300
    # T1b's dosing run: T1 at C with a dose before each stroke; the seat's re-seat adds scatter (its own stream, so
    # the rows above don't change)
    rd, t, zero = np.random.default_rng(20261220), 0, 17.0
    for k in range(3):
        rows.append(["T1", "byu", "SYN-byu-dose", "C", "master", 0, int(round(25.0 - zero + rd.normal(0, 0.3))), "",
                     clock(t, "14:00:00"), "XX", SYN])
    for k in range(1, 21):
        t += 27
        r = heights["byu"]["C"] - zero + rd.normal(0, 1.3)
        rows.append(["T1", "byu", "SYN-byu-dose", "C", "target", k, int(round(r)), "69.9500", clock(t, "14:00:00"), "XX",
                     SYN + "; 40/104 mm/s; dose 0.15s"])
    for k in range(3):
        rows.append(["T1", "byu", "SYN-byu-dose", "C", "master", 20, int(round(25.0 - zero + 0.3 + rd.normal(0, 0.3))),
                     "", clock(t + 30, "14:00:00"), "XX", SYN])
    # T1b's early seat check: the carriage on the bench, 20 doses (vib), read after each; no stage
    rb, t = np.random.default_rng(20261221), 0
    for run, zero, sink, start in (("SYN-byu-dose-bench", 3.0, 0.0, "15:00:00"),
                                   ("SYN-byu-dose-bench-3000", -6.0, -1.0, "15:50:00")):    # the balls sink 1 um
        for k in range(3):
            rows.append(["T1", "byu", run, "C", "master", 0, int(round(25.0 - zero + rb.normal(0, 0.3))), "",
                         clock(t, start), "XX", SYN])
        for k in range(1, 21):
            t += 15
            rows.append(["T1", "byu", run, "C", "target", k, int(round(9 + sink - zero + rb.normal(0, 0.9))), "",
                         clock(t, start), "XX", SYN + "; vib 0.15 s"])
        for k in range(3):
            rows.append(["T1", "byu", run, "C", "master", 20, int(round(25.0 - zero + rb.normal(0, 0.3))), "",
                         clock(t + 30, start), "XX", SYN])
    write("t1_blade.csv", T1H, rows)

    # T2: 3,000 strokes, a home check every 100, a powder pause every 300; the spread current creeps up 8 %
    rows, t = [], 0.0
    T2H = ["test", "stage", "run", "stroke", "event", "t_s", "x_mm", "home_edge_mm", "i_rest_A", "i_spread_A",
           "i_return_A", "alarm", "time", "operator", "notes"]
    rows.append(["T2", "byu", "SYN-T2", 0, "home", "0.0", "-69.950", "0.0000", "", "", "", 0, clock(0), "XX", SYN])
    for k in range(1, 3001):
        t += 5.6
        isp = 0.42 * (1 + 0.08 * k / 3000) + rng.normal(0, 0.008)
        rows.append(["T2", "byu", "SYN-T2", k, "stroke", "%.1f" % t, "-64.000", "", "%.4f" % (0.15 + rng.normal(0, 0.004)),
                     "%.4f" % isp, "%.4f" % (0.50 + rng.normal(0, 0.01)), 0, clock(t), "XX", SYN])
        if k % 100 == 0:
            t += 12
            rows.append(["T2", "byu", "SYN-T2", k, "home", "%.1f" % t, "-69.950", "%.4f" % rng.normal(0, 0.004), "", "",
                         "", 0, clock(t), "XX", SYN])
        if k % 300 == 0 and k < 3000:
            t += 420
            rows.append(["T2", "byu", "SYN-T2", k, "pause", "%.1f" % t, "-64.000", "", "", "", "", 0, clock(t), "XX",
                         SYN + "; powder back to the hopper"])
    rows.append(["T2", "byu", "SYN-T2", 3000, "end", "%.1f" % t, "-64.000", "", "", "", "", 0, clock(t), "XX", SYN])
    write("t2_endurance.csv", T2H, rows)

    # T3: box average O2 = floor + a fast displacement term + a slower dead-volume tail; the trace cell opens at
    # 2 min having sat in argon, so it reads low at first (first-order lag, t90 30 s)
    T3H = ["test", "stage", "run", "phase", "t_s", "time", "o2_ppm", "rh_pct", "gas_C", "frost_C", "p_mbar", "flow_Lpm",
           "shaft", "operator", "notes"]
    tau = 23.6 / 20 * 0.48                                   # min: config.py's volume, flow and purge mixing factor
    es = lambda tc: 6.112 * math.exp(17.62 * tc / (243.12 + tc))
    rows = []
    for run, stage, slow_a, slow_tau, floor, hold, dp, w_tail in [("A", "none", 2000, 4.0, 60, 1.2, -0.06, 300),
                                                                  ("B", "byu", 2600, 5.0, 70, 1.5, -0.08, 340),
                                                                  ("C", "zaber", 2300, 4.4, 65, 1.3, -0.07, 320)]:
        cell, t, ph = 0.0, 0, "purge"
        while True:
            tm = t / 60
            if ph == "purge":
                box = floor + 209460 * math.exp(-tm / tau) + slow_a * math.exp(-tm / slow_tau)
                h2o = 7600 * math.exp(-tm / tau) + w_tail * 2.2 * math.exp(-tm / 12) + w_tail * 0.4
                p, flow, shaft = 3.0, 20, "off"
            elif ph == "idle":
                box = 4 * floor + (end_box - 4 * floor) * math.exp(-(tm - t_idle) / (23.6 / 5))
                p, flow = 2.0, 5
            else:
                box = idle_box + hold * (tm - t_hold)
                p, flow, shaft = 10.0 + dp * (tm - t_hold), 0, "on" if stage == "byu" else "off"
            if tm >= 2.0:
                cell += (box - cell) * (1 - math.exp(-10 / 13.0))
            o2v = min(10000.0, cell * (1 + rng.normal(0, 0.01)) + rng.normal(0, 0.5))
            o2 = "" if tm < 2.0 else "%.1f" % o2v
            gas = 22.0 + rng.normal(0, 0.05)
            rh = h2o * (856 + p) / es(gas) / 1e6 * 100 + rng.normal(0, 0.03)
            rows.append(["T3", stage, run, ph, t, clock(t, "10:00:00"), o2, "%.2f" % rh, "%.2f" % gas, "",
                         "%.2f" % (p + rng.normal(0, 0.03)), flow, shaft, "XX", SYN])
            t += 10
            if ph == "purge" and (tm >= 2.5 and o2v < 100 or tm >= 45):
                ph, t_idle, end_box = "idle", t / 60, box
            elif ph == "idle" and t / 60 - t_idle >= 15:
                ph, t_hold, idle_box = "hold", t / 60, box
            elif ph == "hold" and t / 60 - t_hold >= 30:
                break
    write("t3_purge.csv", T3H, rows)

    # the seal housing on a 1.0 L pot at +20 mbar: blank flange, shaft still, shaft at 620 rpm (10 mm lead, 104 mm/s)
    rows = []
    for run, rpm, rate in [("blank", 0, -0.05), ("still", 0, -0.12), ("turning", 620, -0.45)]:
        for t in range(0, 601, 30):
            rows.append(["SEAL", run, rpm, t, "%.2f" % (20.0 + rate * t / 60 + rng.normal(0, 0.03)), 1.0, 21.5,
                         clock(t, "14:00:00"), "XX", SYN])
    write("t3_seal.csv", ["test", "run", "shaft_rpm", "t_s", "p_mbar", "pot_volume_L", "room_C", "time", "operator",
                          "notes"], rows)

    # T1b: the arm and the breakaway. Its own generator, so the T0-T3 numbers above stay as they were
    r2 = np.random.default_rng(20261219)
    rows = []
    for stage, run, k_um_n in (("zaber", "SYN-zaber-t1b", 18.5), ("byu", "SYN-byu-t1b", 12.5)):
        zero = r2.uniform(-40, 40)
        for trial, load in enumerate((0.0, 0.98, 1.96, 0.0), 1):
            for _ in range(3):
                rows.append(["T1b", stage, run, "stiffness", trial, "", load,
                             int(round(zero - k_um_n * load + r2.normal(0, 0.5))), "", "XX", SYN])
        if stage == "zaber":
            continue
        for check, mean in (("release+x", 3.4), ("release-x", 3.2)):
            rows += [["T1b", stage, run, check, k, "", "%.1f" % (mean + r2.normal(0, 0.3)), "", "", "XX", SYN]
                     for k in range(1, 6)]
        rows += [["T1b", stage, run, "tip", k, "", "%.1f" % (3.4 + r2.normal(0, 0.2)), "", "", "XX", SYN]
                 for k in range(1, 4)]
        for k in range(1, 6):
            before = zero + r2.normal(0, 0.5)
            rows.append(["T1b", stage, run, "vibration", k, "before", "", int(round(before)), "", "XX", SYN])
            rows.append(["T1b", stage, run, "vibration", k, "after", "", int(round(before + r2.normal(0, 1.2))), "",
                         "XX", SYN])
        rows += [["T1b", stage, run, "reseat", k, "release" if k <= 5 else "hand", "",
                  int(round(zero + r2.normal(0, 1.5))), "", "XX", SYN] for k in range(1, 11)]
    write("t1b_arm.csv", ["test", "stage", "run", "check", "trial", "kind", "load_n", "reading_um", "time", "operator",
                          "notes"], rows)

    subprocess.run([sys.executable, os.path.join(HERE, "..", "analyze.py"), D, HERE], check=True)


if __name__ == "__main__":
    main()
