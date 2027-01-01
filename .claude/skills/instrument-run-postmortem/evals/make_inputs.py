"""Generate synthetic inputs for the instrument-run-postmortem evals (sputter, coin cells, tensile)."""
import csv, math, random, sys
from datetime import datetime, timedelta
from pathlib import Path

root = Path(sys.argv[1])
random.seed(7)

def jitter(x, rel=0.03):
    return x * (1 + random.uniform(-rel, rel))

# ---------------- sputter ----------------
sp = root / "sputter"; sp.mkdir(parents=True, exist_ok=True)

def proc_log(path, day, start, events, base_p, volt_profile):
    """events: list of (t_local, state) ; writes 15 s rows."""
    rows = []
    t = start
    end = events[-1][0]
    while t <= end:
        # state lookup
        state = [s for (te, s) in events if te <= t][-1]
        if state == "pump":
            # pressure decays toward base
            mins = (t - start).total_seconds() / 60
            p = base_p * (1 + 40 * math.exp(-mins / 9))
            row = dict(p_torr=p, ar_sccm=0, power_w=0, voltage_v=0, current_a=0, shutter="closed")
        elif state == "gas":
            row = dict(p_torr=3.0e-3, ar_sccm=20, power_w=0, voltage_v=0, current_a=0, shutter="closed")
        elif state in ("presputter", "deposit"):
            secs = (t - [te for (te, s) in events if s == "presputter"][0]).total_seconds()
            v = volt_profile(secs)
            row = dict(p_torr=3.0e-3, ar_sccm=20, power_w=150, voltage_v=v, current_a=150 / v,
                       shutter="closed" if state == "presputter" else "open")
        else:  # off
            row = dict(p_torr=base_p * 1.3, ar_sccm=0, power_w=0, voltage_v=0, current_a=0, shutter="closed")
        row["timestamp"] = t.strftime("%Y-%m-%d %H:%M:%S")
        rows.append(row)
        t += timedelta(seconds=15)
    with open(path, "w", newline="") as f:
        f.write("# Sputter tool process log. Clock: lab PC local time (US Mountain, UTC-7, no DST in December)\n")
        w = csv.DictWriter(f, fieldnames=["timestamp", "p_torr", "ar_sccm", "power_w", "voltage_v", "current_a", "shutter"])
        w.writeheader()
        for r in rows:
            r = dict(r)
            r["p_torr"] = f"{jitter(r['p_torr'], 0.02):.2e}"
            r["voltage_v"] = f"{jitter(r['voltage_v'], 0.003):.0f}" if r["voltage_v"] else "0"
            r["current_a"] = f"{r['current_a']:.3f}" if r["current_a"] else "0"
            w.writerow(r)

d = lambda s: datetime.strptime(s, "%Y-%m-%d %H:%M:%S")
# good run: pumped overnight; log covers the morning only
proc_log(sp / "process_log_2026-12-03.csv", "2026-12-03", d("2026-12-03 08:30:00"),
         [(d("2026-12-03 08:30:00"), "pump"), (d("2026-12-03 08:40:00"), "gas"), (d("2026-12-03 08:41:00"), "presputter"),
          (d("2026-12-03 08:51:00"), "deposit"), (d("2026-12-03 08:57:40"), "off"), (d("2026-12-03 09:00:00"), "off")],
         base_p=9.0e-7, volt_profile=lambda s: 345 + 30 * math.exp(-s / 90))
# bad run: loaded at 08:15, pumped 47 min
proc_log(sp / "process_log_2026-12-10.csv", "2026-12-10", d("2026-12-10 08:25:00"),
         [(d("2026-12-10 08:25:00"), "pump"), (d("2026-12-10 09:12:00"), "gas"), (d("2026-12-10 09:13:00"), "presputter"),
          (d("2026-12-10 09:16:00"), "deposit"), (d("2026-12-10 09:23:40"), "off"), (d("2026-12-10 09:26:00"), "off")],
         base_p=7.6e-6, volt_profile=lambda s: 352 + 48 * math.exp(-s / 260))

# RGA 12-10, UTC, one scan per minute 15:25..16:26 UTC  (= 08:25..09:26 local)
with open(sp / "rga_2026-12-10.csv", "w", newline="") as f:
    f.write("# RGA (differentially pumped sampling head). Clock: instrument PC, UTC. Partial pressures in Torr.\n")
    w = csv.writer(f)
    w.writerow(["time_utc", "m2_H2", "m18_H2O", "m28_N2_CO", "m32_O2", "m40_Ar", "m44_CO2"])
    t0 = d("2026-12-10 15:25:00")
    for k in range(62):
        t = t0 + timedelta(minutes=k)
        loc = t - timedelta(hours=7)
        mins = (loc - d("2026-12-10 08:25:00")).total_seconds() / 60
        h2o = 6.0e-6 * 12 / (mins + 12) + 0.4e-6
        n2 = 1.05e-6 + 4e-6 * math.exp(-mins / 6)
        o2 = n2 / 3.8
        ar = n2 * 0.0119
        h2 = 2.0e-7
        co2 = 6e-8
        if loc >= d("2026-12-10 09:12:00") and loc < d("2026-12-10 09:24:00"):
            ar = 2.4e-5  # process gas through the sampling orifice
            if loc >= d("2026-12-10 09:13:00"):
                o2 *= 0.35; h2o *= 0.7  # gettering by fresh Cr
        w.writerow([t.strftime("%Y-%m-%d %H:%M:%S")] + [f"{jitter(x, 0.04):.2e}" for x in (h2, h2o, n2, o2, ar, co2)])

with open(sp / "rga_2026-12-03_base_scan.csv", "w", newline="") as f:
    f.write("# RGA single scan at base pressure before the 2026-12-03 run. Clock: instrument PC, UTC.\n")
    w = csv.writer(f)
    w.writerow(["time_utc", "m2_H2", "m18_H2O", "m28_N2_CO", "m32_O2", "m40_Ar", "m44_CO2"])
    w.writerow(["2026-12-03 15:35:00", "1.9e-07", "5.2e-07", "1.4e-07", "9.0e-09", "1.1e-09", "3.0e-08"])

(sp / "operator_notes.md").write_text("""# Operator notes: Cr adhesion layer, DC magnetron, 2-inch Cr target (99.95 %)

## 2026-12-03 (good)
- Loaded 6 glass slides at 17:20 the evening before, pumped overnight.
- Slides: box from lot 7702. Cleaned acetone/IPA ultrasonic 10 min each, N2 dry, 5 min O2 plasma.
- Base 9e-7. Ar 20 sccm, 3 mTorr. 150 W DC. Pre-sputter 10 min, shutter open, 6:40 dep. QCM 0.25 nm/s.
- Result: mirror-bright. Sheet resistance 2.1 ohm/sq (4-point probe, center). Tape test pass on all six.

## 2026-12-10 (bad)
- Loaded 6 slides at 08:15, pumping from 08:25. Needed the tool back by 10:00.
- Slides: new box, lot 7741. Cleaned acetone/IPA ultrasonic, N2 dry. Plasma cleaner was booked, skipped plasma.
- Base 2e-6. Ar 20 sccm, 3 mTorr. 150 W DC. Pre-sputter 10 min as usual, 6:40 dep. QCM 0.21 nm/s.
- Result: hazy, milky, uniform over each slide, a bit clearer at the edges. Sheet resistance 6.8 ohm/sq.
  Tape test: partial peel at the edges on 2 of 6.
""")
(sp / "maintenance_log.md").write_text("""# Sputter tool maintenance log (excerpt)

- 2026-12-05: another group used the tool with a Ti target.
- 2026-12-08: vented to swap the Ti target back to Cr. Chamber door O-ring was nicked; replaced it with a new
  Viton O-ring from the spares drawer (no grease on hand). Pumped down, no leak check.
- 2026-12-09: argon cylinder changed (same supplier, grade 5.0, new regulator gasket).
- 2026-12-10: vented 08:15 to load samples.
""")

# ---------------- coin cells ----------------
cc = root / "coincells"; cc.mkdir(parents=True, exist_ok=True)
OFFSET = timedelta(minutes=47)  # wall = glovebox + 47 min
gb_start = d("2026-12-15 08:00:00")
rows = []
for k in range(0, 215):
    tg = gb_start + timedelta(minutes=k)
    tw = tg + OFFSET
    o2, h2o, p, ev = 0.4, 0.3, 2.0, ""
    # glove entry at 09:05 wall -> pressure dip
    if d("2026-12-15 09:05:00") <= tw < d("2026-12-15 09:08:00"):
        p = [-1.6, 0.4, 1.6][int((tw - d("2026-12-15 09:05:00")).total_seconds() // 60)]
    # hands out 10:12, back in 10:29, out 10:33, in 10:55, out 11:52
    for tt in ("10:12", "10:29", "10:33", "10:55", "11:52"):
        if tw == d(f"2026-12-15 {tt}:00"):
            p = 3.4 if tt in ("10:12", "10:33", "11:52") else -1.4
    # small antechamber cycles 10:20-10:29 wall
    ante = {"10:20": "SMALL_ANTE_EVAC", "10:22": "SMALL_ANTE_REFILL_N2", "10:23": "SMALL_ANTE_EVAC",
            "10:25": "SMALL_ANTE_REFILL_N2", "10:26": "SMALL_ANTE_EVAC", "10:28": "SMALL_ANTE_REFILL_N2",
            "10:29": "SMALL_ANTE_INNER_DOOR_OPEN"}
    ev = ante.get(tw.strftime("%H:%M"), "")
    # moisture excursion after inner door opens at 10:29 wall
    m = (tw - d("2026-12-15 10:29:00")).total_seconds() / 60
    if m >= 0:
        h2o = 0.3 + 13.8 * (1 - math.exp(-m / 4)) * math.exp(-m / 30)
        o2 = 0.4 + 1.3 * (1 - math.exp(-m / 3)) * math.exp(-m / 12)
    if tw == d("2026-12-15 11:40:00"):
        ev = "PURIFIER_OK"
    rows.append([tg.strftime("%Y-%m-%d %H:%M"), f"{jitter(o2, 0.05):.1f}", f"{jitter(h2o, 0.05):.1f}", f"{p:+.1f}", ev])
with open(cc / "glovebox_log.csv", "w", newline="") as f:
    f.write("# Glovebox controller export. Time from the glovebox controller clock.\n")
    w = csv.writer(f)
    w.writerow(["controller_time", "o2_ppm", "h2o_ppm", "box_pressure_mbar", "event"])
    w.writerows(rows)

(cc / "assembly_notebook.md").write_text("""# Notebook: NMC811 / Li coin cells, 2026-12-15 (times from my phone)

Cathode: NMC811 / C65 / PVDF 92:4:4, same slurry and same coated sheet for all 16 cells (sheet 2026-12-12-A),
12 mm discs, ~10.5 mg/cm2, dried 120 C under vacuum overnight. Li chips 15.6 mm. CR2032.
Electrolyte: 1 M LiPF6 in EC/EMC 3:7 + 2 % VC, bottle opened 2026-12-01; working vial filled from the bottle.
Separator: Celgard 2325, 19 mm.

- 09:05 hands in the gloves. O2 0.4 / H2O 0.3 on the display.
- 09:20 to 10:12 cells 1 to 8 (about 6 min each). 40 uL electrolyte each, from the working vial.
- 10:12 out of the gloves; ran out of cut separators. Got a new pack (lot B) from the dry cabinet shelf. Cells 1 to 8
  used lot A.
- 10:20 pack into the small antechamber, 3 evac/refill cycles.
- 10:29 hands in, pack in, out again 10:33. Lunch.
- 10:55 back in. Punched separators from lot B. Cells 9 to 16.
- 10:58 working vial was low, topped it up from the bottle.
- 11:02 display O2 0.5 / H2O 4.9, a bit high, kept going.
- 11:50 cell 16 done, out at 11:52.
- Cycling: cycler A was full after 8 channels, so cells 9 to 16 went on cycler B (channels 1 to 8). C/10 x2 then C/3,
  2.8 to 4.3 V, 25 C room.
""")
with open(cc / "cycling_summary.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["cell", "cycler", "channel", "first_cycle_charge_mAh", "first_cycle_CE_pct", "cap_cycle3_mAh", "cap_cycle25_mAh", "cap_cycle50_mAh", "retention_50_vs_3_pct"])
    for c in range(1, 17):
        bad = c >= 9
        q3 = jitter(2.17, 0.02)
        ret = jitter(0.70 if bad else 0.95, 0.03)
        ce = jitter(84.0 if bad else 87.0, 0.008)
        w.writerow([c, "B" if bad else "A", (c - 1) % 8 + 1, f"{jitter(2.45, 0.02):.3f}", f"{ce:.1f}", f"{q3:.3f}",
                    f"{q3 * (1 - (1 - ret) * 0.45):.3f}", f"{q3 * ret:.3f}", f"{100 * ret:.1f}"])
(cc / "lab_equipment_notes.md").write_text("""# Equipment notes (excerpt)

- Cycler A: 8 channels, calibrated 2026-06.
- Cycler B: 8 channels, calibration was due 2026-09 (overdue). Same room.
- Glovebox: purifier regenerated 2026-12-01. The controller clock has never been set; nobody checks it.
- Dry cabinet: separator packs stored at <5 % RH, but lot B's pack had been opened in the lab on 2026-12-11 to cut
  a few discs for another project and resealed with tape.
""")

# ---------------- tensile ----------------
te = root / "tensile"; te.mkdir(parents=True, exist_ok=True)
def export(path, header, E, sy, ey, eb):
    with open(path, "w", newline="") as f:
        for line in header:
            f.write(line + "\n")
        w = csv.writer(f)
        w.writerow(["specimen", "width_mm", "thickness_mm", "modulus_MPa", "yield_stress_MPa", "strain_at_yield_pct", "stress_at_break_MPa", "strain_at_break_pct"])
        for i in range(6):
            w.writerow([i + 1, f"{jitter(10.0, 0.004):.2f}", f"{jitter(4.0, 0.006):.2f}", f"{jitter(E, 0.025):.0f}",
                        f"{jitter(sy, 0.012):.1f}", f"{jitter(ey, 0.03):.2f}", f"{jitter(sy * 0.92, 0.03):.1f}", f"{jitter(eb, 0.18):.0f}"])
export(te / "batch_W48_export.csv",
       ["# Universal tester export", "# Batch: W48 (molded 2026-11-25)", "# Test date: 2026-12-02",
        "# Method: ISO527-2_1A_PA12_v3", "# Load cell: 10 kN, verified 2026-10", "# Strain source: Extensometer (clip-on, 50 mm gauge)",
        "# Speed: 1 mm/min to 0.25 % strain, then 50 mm/min", "# Modulus: chord 0.05-0.25 % strain", "# Conditioning: 23 C / 50 % RH, 96 h"],
       E=1660, sy=47.2, ey=4.8, eb=45)
export(te / "batch_W51_export.csv",
       ["# Universal tester export", "# Batch: W51 (molded 2026-12-16)", "# Test date: 2026-12-21",
        "# Method: ISO527-2_1A_PA12_v3_noext", "# Load cell: 10 kN, verified 2026-10", "# Strain source: Crosshead (grip separation 115 mm)",
        "# Speed: 1 mm/min to 0.25 % strain, then 50 mm/min", "# Modulus: chord 0.05-0.25 % strain", "# Conditioning: 23 C / 50 % RH, 88 h"],
       E=1150, sy=46.6, ey=6.9, eb=58)
(te / "lab_notes.md").write_text("""# Molding and testing notes (excerpt)

- 2026-11-25: molded W48. Resin lot 2026-10-A. Dried 80 C, 4 h. Melt 240 C, mold 80 C.
- 2026-12-02: tested W48. 6 specimens, all broke in the gauge section.
- 2026-12-09: started resin lot 2026-11-B with W50 (W50 was for a customer, not tested here).
- 2026-12-15: clip-on extensometer sent out for annual calibration, back about 2027-01-05.
- 2026-12-16: molded W51. Resin lot 2026-11-B. Dried 80 C, 4 h (dryer log normal). Melt 240 C, mold 80 C.
- 2026-12-17: conditioning room humidity read 58 % RH for about 10 h (building HVAC fault), back to 50 % by evening.
- 2026-12-21: tested W51. Extensometer still out, so used the v3_noext method. 6 specimens, all broke in the gauge
  section. Strength looks normal, modulus low.
- Retained specimens: 4 from W48 and 6 from W51 are still on the shelf, conditioned.
""")
print("ok")
