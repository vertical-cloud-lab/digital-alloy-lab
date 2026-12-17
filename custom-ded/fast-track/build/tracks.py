#!/usr/bin/env python3
"""First single tracks and the first walls of the fast-track DED: the test matrix and LinuxCNC G-code (ping 11).

The matrix spans the 800 W source's range on a 316 plate (the fast-track pick's start surface) for CuNi 90/10 and
NAB, at three plate temperatures, after a 316L shakedown. Each cell is marked with what the study's melt-pool model
expects (custom-ded/sim/meltpool/process_windows.csv, IR 1070 nm, base absorptance, thin-wall heat flow):

- "under": below the model's fusion power for a wall (P < P_fusion_wall);
- "marginal": 1 <= P / P_fusion_wall < 1.3 (the fast-track model's process margin);
- "window": at least 1.3 x the fusion power and below the over-melt power;
- "over-melt": at or above P_overmelt_wall.

The melt-pool study found published IR walls ran at about 44-76 % of its liquid-pool power, so the real window
likely starts lower than the "under" cells suggest; the matrix keeps them to find the true edge. A first layer on
316 (conductivity about 16 W/m K against 40-60 for the copper alloys) fuses more easily than the model's
same-alloy plate (estimate), which is why the tracks start on 316.

Feed rate per track: the mass flow that makes a 0.5 mm layer of a 1.5 mm wide bead at that speed with 30 % powder
catch (estimates; the stream-gas study bounds catch at 68 % geometric, 25 % or less measured).

    python tracks.py            # writes out/single_tracks.csv, out/single_tracks.ngc, out/first_wall_*.ngc, a plot

G-code conventions (LinuxCNC 2.9, HAL mapping assumed in the header of each file):
  M67 E0 Q<volts>  laser power command, synchronized with the next move (7I96S isolated 0-10 V output)
  M62 P0 / M63 P0  laser gate on / off, synchronized with the next move
  M64 P1 / M65 P1  feeder run on / off (immediate); M68 E1 Q<volts> feeder speed (immediate)
  M64 P2 / M65 P2  carrier and shield gas on / off (immediate)
  M64 P3 / M65 P3  feeder 2 run on / off; M68 E2 Q<volts> feeder 2 speed (the gradient wall only)

Powder use counts the whole time a feeder runs (settling, run-in and run-out, interlayer dwells), not only the time
the beam is on: a disc feeder takes seconds to settle, so it runs through the 5 s dwells.
"""
from __future__ import annotations

import csv
import math
import os
import random

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
MELT = os.path.normpath(os.path.join(HERE, "..", "..", "sim", "meltpool", "process_windows.csv"))

P_MAX = 800.0                    # W, the goal 3 pick's source (H-IR800AC)
POWERS = (400.0, 500.0, 600.0, 700.0, 800.0)
SPEEDS = (5.0, 7.5, 10.0, 15.0)  # mm/s, the melt-pool study's grid
PLATES = (400.0, 200.0, 25.0)    # C
ALLOYS = {"CuNi90": ("CuNi 90/10", 8.94), "NAB": ("NAB (C95800 class)", 7.64),
          "CuNi70": ("CuNi 70/30", 8.94)}  # g/cm3, handbook (estimate)
MATRIX_ALLOYS = ("CuNi90", "NAB")       # the single-track matrix; CuNi 70/30 only enters with the gradient wall
RHO_316 = 7.99
BEAD_W, LAYER_H, CATCH = 1.5, 0.5, 0.30  # mm, mm, fraction (estimates)
TRACK_L, PITCH = 30.0, 6.0               # mm
PLATE = 150.0                            # mm, 150 x 150 x 10 mm 316 plate (as the wall study)
V_PER_W = 10.0 / P_MAX                   # 0-10 V command for 0-800 W (check the source's analog curve in C6b)
FEED_V_PER_GMIN = 10.0 / 20.0            # feeder: 0-10 V for 0-20 g/min (replace with the C7a calibration)
SETTLE_S = 4.0                           # s, feeder start-up before the first track (commissioning C7 checks it)


def feed_g_min(v_mm_s: float, rho: float) -> float:
    return BEAD_W * LAYER_H * v_mm_s * rho * 1e-3 * 60.0 / CATCH


def load_windows():
    out = {}
    for r in csv.DictReader(open(MELT)):
        if r["source"] != "IR1070" or r["alloy"] not in ALLOYS:
            continue
        out[(r["alloy"], float(r["T0_C"]), float(r["v_mm_s"]))] = dict(
            fusion=float(r["P_fusion_wall"]), overmelt=float(r["P_overmelt_wall"]),
            keyhole=float(r["P_keyhole_wall"]), fusion_thick=float(r["P_fusion_thick"]))
    return out


def classify(p, w):
    m = p / w["fusion"]
    if p >= w["overmelt"]:
        return "over-melt", m
    if m < 1.0:
        return "under", m
    if m < 1.3:
        return "marginal", m
    return "window", m


def matrix():
    win = load_windows()
    rows = []
    # 316L shakedown first: 3 powers x 2 speeds at room temperature (the literature window for 316L laser DED at
    # 0.4-1 kW and 5-10 mm/s; no model row, so "shakedown")
    for p in (400.0, 600.0, 800.0):
        for v in (5.0, 10.0):
            rows.append(dict(block="S0 316L shakedown", alloy="316L", plate_C=25.0, power_W=p, speed_mm_s=v,
                             feed_g_min=round(feed_g_min(v, RHO_316), 1), expected="shakedown", margin=""))
    for alloy in MATRIX_ALLOYS:
        for t0 in PLATES:
            for v in SPEEDS:
                for p in POWERS:
                    w = win[(alloy, t0, v)]
                    cls, m = classify(p, w)
                    rows.append(dict(block=f"{'S1' if alloy == 'CuNi90' else 'S2'} {ALLOYS[alloy][0]}", alloy=alloy,
                                     plate_C=t0, power_W=p, speed_mm_s=v,
                                     feed_g_min=round(feed_g_min(v, ALLOYS[alloy][1]), 1), expected=cls,
                                     margin=round(m, 2)))
    # lay out on plates: one plate per (alloy, plate temperature) block, 316L on its own plate
    random.seed(523)
    plates, out = {}, []
    for r in rows:
        key = (r["alloy"], r["plate_C"])
        plates.setdefault(key, []).append(r)
    for n, (key, rs) in enumerate(plates.items(), 1):
        random.shuffle(rs)  # randomized run order within a plate: drift doesn't masquerade as a trend
        per_row = int((PLATE - 20) // (TRACK_L + 8))
        for i, r in enumerate(rs):
            col, row = i % per_row, i // per_row
            r.update(plate_id=f"P{n}", run=i + 1, x0_mm=round(10 + col * (TRACK_L + 8), 1),
                     y_mm=round(10 + row * PITCH, 1))
            out.append(r)
    return out


def ngc_header(title):
    return [f"( {title} )", "( fast-track DED, ping 11; generated by tracks.py; check every value before use )",
            "( HAL assumed: motion.analog-out-00 -> laser 0-10 V; motion.digital-out-00 -> laser gate; )",
            "( analog-out-01 -> feeder speed; digital-out-01 -> feeder run; digital-out-02 -> carrier+shield gas )",
            "( analog-out-02 -> feeder 2 speed; digital-out-03 -> feeder 2 run )",
            "G21 G90 G17 G94 G64 P0.05", "M65 P1 M65 P2 M65 P3 M63 P0 M68 E0 Q0", "G0 Z30"]


def write_tracks_ngc(rows, path):
    lines = ngc_header("single-track matrix: one plate per block; stop between plates")
    for pid in sorted({r["plate_id"] for r in rows}, key=lambda s: int(s[1:])):
        rs = sorted([r for r in rows if r["plate_id"] == pid], key=lambda r: r["run"])
        lines += ["", f"( plate {pid}: {rs[0]['alloy']} on 316 at {rs[0]['plate_C']:.0f} C; {len(rs)} tracks )",
                  "M0 ( load the plate, heater at temperature, chamber below the alloy's O2 limit, then resume )",
                  "M64 P2 ( gas on )", "G4 P10"]
        for r in rs:
            v_cmd = r["power_W"] * V_PER_W
            lines += [f"( run {r['run']}: {r['power_W']:.0f} W, {r['speed_mm_s']} mm/s, {r['feed_g_min']} g/min; "
                      f"model: {r['expected']} )",
                      f"M68 E1 Q{r['feed_g_min'] * FEED_V_PER_GMIN:.2f}", "M64 P1 G4 P4 ( feeder on, 4 s to settle )",
                      f"G0 X{r['x0_mm'] - 5:.1f} Y{r['y_mm']:.1f} Z{12.0:.1f}",
                      f"G1 X{r['x0_mm']:.1f} F{r['speed_mm_s'] * 60:.0f}",
                      f"M67 E0 Q{v_cmd:.2f} M62 P0",
                      f"G1 X{r['x0_mm'] + TRACK_L:.1f} F{r['speed_mm_s'] * 60:.0f}",
                      "M63 P0 M67 E0 Q0", f"G1 X{r['x0_mm'] + TRACK_L + 5:.1f}", "M65 P1", "G4 P5"]
        lines += ["M65 P2", "G0 Z30"]
    lines += ["M63 P0 M68 E0 Q0 M65 P1 M65 P2", "M2"]
    open(path, "w").write("\n".join(lines) + "\n")


def write_wall_ngc(path, alloy, power, speed, length=60.0, height=30.0, tracks=1, hatch=1.2, dwell=5.0,
                   layer=LAYER_H):
    rho = ALLOYS.get(alloy, ("", RHO_316))[1]
    feed = feed_g_min(speed, rho)
    n_layers = int(round(height / layer))
    x0, y0 = (PLATE - length) / 2, PLATE / 2 - (tracks - 1) * hatch / 2
    lines = ngc_header(f"first wall: {alloy}, {length:.0f} x {height:.0f} mm, {tracks} track(s) per layer, "
                       f"{power:.0f} W, {speed} mm/s, {feed:.1f} g/min, {layer} mm layers, {dwell:.0f} s dwell")
    lines += ["M0 ( plate on the heater at temperature, O2 below the alloy's limit for 60 s, then resume )",
              "M64 P2 G4 P10", f"M68 E1 Q{feed * FEED_V_PER_GMIN:.2f}", "M64 P1 G4 P4",
              f"G0 X{x0 - 5:.1f} Y{y0:.1f} Z12.0"]
    for k in range(n_layers):
        z = 12.0 + k * layer  # head rises by one layer each pass (open loop; measure and correct every 10 layers)
        fwd = k % 2 == 0      # bidirectional, as the wall study
        for j in range(tracks):
            y = y0 + j * hatch
            xs, xe = (x0, x0 + length) if (fwd ^ (j % 2 == 1)) else (x0 + length, x0)
            lines += [f"G0 X{xs - (5 if xs < xe else -5):.1f} Y{y:.2f} Z{z:.2f}", f"G1 X{xs:.1f} F{speed * 60:.0f}",
                      f"M67 E0 Q{power * V_PER_W:.2f} M62 P0", f"G1 X{xe:.1f}", "M63 P0 M67 E0 Q0"]
        lines.append(f"G4 P{dwell:.1f} ( layer {k + 1} of {n_layers} done; interlayer dwell )")
        if (k + 1) % 10 == 0 and k + 1 < n_layers:
            lines += ["M65 P1 ( feeder off for the pause )",
                      "M0 ( every 10 layers: measure the wall height with the camera and correct Z if needed )",
                      f"M64 P1 G4 P{SETTLE_S:.0f} ( feeder on, settle )"]
    lines += ["M65 P1 M63 P0 M68 E0 Q0", "G0 Z60", "G4 P60 ( gas on while it cools )", "M65 P2", "M2"]
    open(path, "w").write("\n".join(lines) + "\n")
    deposit = length * height * (BEAD_W + (tracks - 1) * hatch) * rho * 1e-3
    build_s = n_layers * tracks * (length + 10) / speed + n_layers * dwell
    pauses = (n_layers - 1) // 10
    feeder_s = build_s + SETTLE_S * (1 + pauses)
    return dict(layers=n_layers, feed_g_min=round(feed, 1), deposit_g=round(deposit, 1),
                powder_fed_g=round(feed * feeder_s / 60, 0), catch_implied=round(deposit / (feed * feeder_s / 60), 2),
                beam_on_min=round(n_layers * tracks * length / speed / 60, 1), build_min=round(build_s / 60, 1),
                pauses=pauses)


def write_gradient_ngc(path, power=700.0, speed=10.0, length=60.0, height=30.0, dwell=5.0, layer=LAYER_H,
                       steps=(0.0, 0.25, 0.5, 0.75, 1.0)):
    """Two-feeder Cu-Ni gradient, one bead wide: feeder 1 holds CuNi 90/10, feeder 2 CuNi 70/30. The share of feeder
    2 steps up every len(layers)/len(steps) layers, so the wall runs from 10 to 30 wt% Ni in 5 steps of 5 wt%. The
    total feed stays constant; each change is made at the start of an interlayer dwell, so the 5 s dwell flushes the
    hoses (transit about 1 s for 2 m of hose at a few m/s, estimate)."""
    rho = ALLOYS["CuNi90"][1]
    feed = feed_g_min(speed, rho)
    n_layers = int(round(height / layer))
    per = n_layers // len(steps)
    x0, y0 = (PLATE - length) / 2, PLATE / 2
    lines = ngc_header(f"gradient wall: CuNi 90/10 to 70/30, {length:.0f} x {height:.0f} mm, one bead, {power:.0f} W, "
                       f"{speed} mm/s, {feed:.1f} g/min total, {layer} mm layers, {dwell:.0f} s dwell")
    lines += ["M0 ( plate on the heater at temperature, O2 below 500 ppm for 60 s, both hoppers filled, then resume )",
              "M64 P2 G4 P10", f"M68 E1 Q{feed * FEED_V_PER_GMIN:.2f} M68 E2 Q0", f"M64 P1 G4 P{SETTLE_S:.0f}",
              f"G0 X{x0 - 5:.1f} Y{y0:.1f} Z12.0"]
    used = [0.0, 0.0]
    t_step = (length + 10) / speed + dwell
    for k in range(n_layers):
        f2 = steps[min(k // per, len(steps) - 1)]
        if k % per == 0 and k > 0:
            q1, q2 = feed * (1 - f2), feed * f2
            lines += [f"( step to {100 * f2:.0f} % CuNi 70/30 = {10 + 20 * f2:.0f} wt% Ni )",
                      f"M68 E1 Q{q1 * FEED_V_PER_GMIN:.2f} M68 E2 Q{q2 * FEED_V_PER_GMIN:.2f}",
                      "M64 P3" if q2 > 0 else "M65 P3", "M64 P1" if q1 > 0 else "M65 P1",
                      f"G4 P{max(dwell, SETTLE_S):.1f} ( flush the hoses at the new mix )"]
        used[0] += feed * (1 - f2) * t_step / 60
        used[1] += feed * f2 * t_step / 60
        z = 12.0 + k * layer
        xs, xe = (x0, x0 + length) if k % 2 == 0 else (x0 + length, x0)
        lines += [f"G0 X{xs - (5 if xs < xe else -5):.1f} Y{y0:.2f} Z{z:.2f}", f"G1 X{xs:.1f} F{speed * 60:.0f}",
                  f"M67 E0 Q{power * V_PER_W:.2f} M62 P0", f"G1 X{xe:.1f}", "M63 P0 M67 E0 Q0",
                  f"G4 P{dwell:.1f} ( layer {k + 1} of {n_layers} )"]
    lines += ["M65 P1 M65 P3 M63 P0 M68 E0 Q0 M68 E1 Q0 M68 E2 Q0", "G0 Z60", "G4 P60 ( gas on while it cools )",
              "M65 P2", "M2"]
    open(path, "w").write("\n".join(lines) + "\n")
    return dict(layers=n_layers, layers_per_step=per, feed_g_min=round(feed, 1),
                powder_fed_g_CuNi90=round(used[0] + feed * SETTLE_S / 60, 0), powder_fed_g_CuNi70=round(used[1], 0),
                build_min=round(n_layers * t_step / 60 + (len(steps) - 1) * max(dwell, SETTLE_S) / 60, 1))


def plot(rows, path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    ink, ink2 = "#191919", "#666666"
    # categorical slots (dataviz reference palette) for the expected class, in fixed order, plus a gray for 316L
    col = {"under": "#257de0", "marginal": "#f2a600", "window": "#00b894", "over-melt": "#ec4647"}
    fig, axes = plt.subplots(2, 3, figsize=(10, 5.6), dpi=130, sharex=True, sharey=True)
    for i, alloy in enumerate(MATRIX_ALLOYS):
        for j, t0 in enumerate(PLATES):
            ax = axes[i, j]
            rs = [r for r in rows if r["alloy"] == alloy and r["plate_C"] == t0]
            for cls, c in col.items():
                pts = [r for r in rs if r["expected"] == cls]
                ax.scatter([r["speed_mm_s"] for r in pts], [r["power_W"] for r in pts], s=70, color=c,
                           edgecolor="white", linewidth=1.5, label=cls, zorder=3)
            ax.set_title(f"{ALLOYS[alloy][0]}, plate {t0:.0f} C", fontsize=8.5, color=ink)
            ax.grid(True, color="#e6e6e6", lw=0.6)
            for sp in ("top", "right"):
                ax.spines[sp].set_visible(False)
            ax.tick_params(colors=ink2, labelsize=7.5)
            if i == 1:
                ax.set_xlabel("speed (mm/s)", fontsize=8, color=ink)
            if j == 0:
                ax.set_ylabel("laser power (W)", fontsize=8, color=ink)
    h, lab = axes[0, 0].get_legend_handles_labels()
    allh = {l_: h_ for h_, l_ in zip(h, lab)}
    for ax in axes.flat:
        hh, ll = ax.get_legend_handles_labels()
        allh.update({l_: h_ for h_, l_ in zip(hh, ll)})
    fig.legend([allh[k] for k in col if k in allh], [k for k in col if k in allh], loc="upper center", ncol=4,
               frameon=False, fontsize=8, title="what the melt-pool model expects (thin-wall heat flow)",
               title_fontsize=8)
    fig.tight_layout(rect=(0, 0, 1, 0.9))
    fig.savefig(path)


def main():
    os.makedirs(OUT, exist_ok=True)
    rows = matrix()
    fields = ["plate_id", "run", "block", "alloy", "plate_C", "power_W", "speed_mm_s", "feed_g_min", "expected",
              "margin", "x0_mm", "y_mm"]
    with open(os.path.join(OUT, "single_tracks.csv"), "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=fields + ["width_mm", "height_mm", "dilution_pct", "continuous",
                                                    "cracks", "return_signal_V", "o2_ppm", "notes"])
        w.writeheader()
        for r in sorted(rows, key=lambda r: (int(r["plate_id"][1:]), r["run"])):
            w.writerow({k: r.get(k, "") for k in fields})
    write_tracks_ngc(rows, os.path.join(OUT, "single_tracks.ngc"))
    walls = {
        "first_wall_316L_thin.ngc": write_wall_ngc(os.path.join(OUT, "first_wall_316L_thin.ngc"), "316L", 600, 10.0),
        "first_wall_CuNi90_thin.ngc": write_wall_ngc(os.path.join(OUT, "first_wall_CuNi90_thin.ngc"), "CuNi90", 700,
                                                     10.0),
        "first_wall_NAB_thin.ngc": write_wall_ngc(os.path.join(OUT, "first_wall_NAB_thin.ngc"), "NAB", 750, 10.0),
        "first_wall_NAB_10mm.ngc": write_wall_ngc(os.path.join(OUT, "first_wall_NAB_10mm.ngc"), "NAB", 750, 10.0,
                                                  tracks=7, hatch=1.2),
        "first_wall_CuNi90_10mm.ngc": write_wall_ngc(os.path.join(OUT, "first_wall_CuNi90_10mm.ngc"), "CuNi90", 700,
                                                     10.0, tracks=7, hatch=1.2),
        "gradient_wall_CuNi90_to_70.ngc": write_gradient_ngc(os.path.join(OUT, "gradient_wall_CuNi90_to_70.ngc")),
    }
    plot(rows, os.path.join(OUT, "single_tracks_matrix.png"))
    counts = {}
    for r in rows:
        counts[(r["alloy"], r["expected"])] = counts.get((r["alloy"], r["expected"]), 0) + 1
    print("tracks:", len(rows), "plates:", len({r['plate_id'] for r in rows}))
    for k, v in sorted(counts.items()):
        print("  ", k, v)
    # g: feeder settle, 5 mm run-in, the track, 5 mm run-out
    feed_total = sum(r["feed_g_min"] * (SETTLE_S + (TRACK_L + 10) / r["speed_mm_s"]) / 60 for r in rows)
    print("powder fed over the matrix (g, all alloys):", round(feed_total, 0))
    for al in ("316L",) + MATRIX_ALLOYS:
        g = sum(r["feed_g_min"] * (SETTLE_S + (TRACK_L + 10) / r["speed_mm_s"]) / 60 for r in rows if r["alloy"] == al)
        print(f"   {al}: {g:.0f} g")
    for k, v in walls.items():
        print(k, v)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
