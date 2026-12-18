#!/usr/bin/env python
"""Builds results/recoat_control/recoat_control_results.csv and the figures from the raw ORC outputs in
results/recoat_control/raw/ (issue 558). Local, numpy and matplotlib only.   python make_results.py"""
import csv
import glob
import json
import pathlib
import statistics as st

HERE = pathlib.Path(__file__).resolve().parent
RES = HERE.parents[1] / "results" / "recoat_control"
RAW = RES / "raw"
COLS = "ablation_id,variant,metric,value,unit,baseline_value,delta,label,source,job_id,notes".split(",")
rows = []


def add(aid, variant, metric, value, unit, base, label, source, job="", notes=""):
    d = ""
    if isinstance(value, (int, float)) and isinstance(base, (int, float)):
        d = round(value - base, 4)
    rows.append(dict(ablation_id=aid, variant=variant, metric=metric, value=value, unit=unit, baseline_value=base,
                     delta=d, label=label, source=source, job_id=job, notes=notes))


def pair(aid, variant, metric, val, base, unit, label, source, job="", notes=""):
    """A baseline row (once per ablation id and metric) and the variant's row."""
    if not any(r["ablation_id"] == aid and r["variant"] == "baseline" and r["metric"] == metric for r in rows):
        add(aid, "baseline", metric, base, unit, base, label, source, job, notes if variant == "baseline" else "")
    add(aid, variant, metric, val, unit, base, label, source, job, notes)


# ---------------------------------------------------------------------------- DEM: issue 502's answers (R1-R4)
S502 = "issue 502 DEM"
N502 = ("12 mm x 1 mm plate section, real particle size (spec powder D50 37 um), 30 um layers at 40 mm/s, 2x dose, "
        "mean of layers 7-10 (spreading-3d/README.md on claude/issue-502-20261217-0400)")
cord = dict(solid_per_step=0.49, coverage_pct=50.0, holes_pct=9.0, Sa_um=33.0, layer1_coverage_pct=40.0)
steel = dict(solid_per_step=0.42, coverage_pct=41.0, holes_pct=20.0, Sa_um=42.0, layer1_coverage_pct=3.0)
two = dict(solid_per_step=0.48, coverage_pct=45.0, holes_pct=12.0)
units = dict(solid_per_step="solid laid / 30 um step", coverage_pct="% area", holes_pct="% area wider than D50",
             Sa_um="um", layer1_coverage_pct="% area")
for m, v in steel.items():
    pair("R2", "steel_blade", m, v, cord[m], units[m], "simulated", S502, notes=N502 + "; blade is rigid, 1 mm steel")
for m, v in two.items():
    pair("R3", "two_sided_recoat", m, v, cord[m], units[m], "simulated", S502, notes=N502 + "; cord, dose alternates sides")
for m in ("solid_per_step", "coverage_pct", "holes_pct", "Sa_um"):
    pair("R4", "doser_line", m, cord[m], cord[m], units[m], "simulated", S502,
         notes=N502 + "; hopper sheet, pile and doser line give the same late layer within 0.01 and 1 point (feed type does not matter at 2x dose)")
pair("R1", "no_hopper_vibration", "slit_discharge_d40", 0.0, 35.0, "mg per mm of slit per s", "simulated", S502,
     notes="real-size D40 hopper slice (1.5 mm slit), 12 V vs motor off; motor off lets out 1.0 mg/mm and then arches, "
           "so flow stops. A lower-cohesion lot (Gamma 0.5) keeps leaking at 5.4 mg/mm/s")

# ---------------------------------------------------------------------------- ftctl variants (G6, G1/G5, H1)
SIM = "ftctl simulate (control/ftctl, lumped thermal and gas model), ylr-300-ac preset on the process worker's scan program"
build = {}
for f in sorted(glob.glob(str(RAW / "build_seed*" / "ftvar_build_seed*.json"))):
    sd = pathlib.Path(f).parent.name
    for k, v in json.load(open(f)).items():
        build.setdefault(k, []).append((sd, v))


def mean(k, field):
    return st.mean(v[field] for _, v in build[k])


def spread(k, field):
    xs = [v[field] for _, v in build[k]]
    return max(xs) - min(xs)


JOBB = "16498442 (array 0-4, physics2 standby)"
bn = {"t3_build": ("T3 three-bar build, 366 layers (11 mm)", "t3"), "d40_build": ("D40 coupons, 500 layers", "d40"),
      "t3_2mm": ("T3 bed, 2 mm (67 layers)", "t3"), "d40_2mm": ("D40 bed, 2 mm (67 layers)", "d40")}
for case, (desc, _) in bn.items():
    note = f"{desc}; {SIM if 'build' in case else 'synthetic 10 x 10 mm program, default laser'}; 5 seeds, identical (spread {max(spread(case + '|' + v, 'total_h') for v in ('baseline', 'loop')):.0e} h)"
    b = lambda f: mean(case + "|baseline", f)  # noqa: E731
    # G6 loop
    for metric, f, u in (("argon_per_build", "argon_m3", "m3"), ("total_build_h", "total_h", "h"),
                         ("startup_h", "startup_h", "h")):
        pair("G6", "recirc_loop", metric + "_" + case, mean(case + "|loop", f), b(f), u, "model", "ftctl simulate --loop",
             JOBB, note)
    # G1/G5 no vent
    for metric, f, u in (("total_build_h", "total_h", "h"), ("argon_per_build", "argon_m3", "m3"),
                         ("cooldown_plus_vent_h", None, "h")):
        if f:
            pair("G1G5", "no_vent", metric + "_" + case, mean(case + "|no_vent", f), b(f), u, "model",
                 "ftctl simulate --no-vent", JOBB, note + "; --no-vent leaves the box hot under argon: no cooldown and no air vent")
        else:
            pair("G1G5", "no_vent", metric + "_" + case,
                 mean(case + "|no_vent", "cooldown_h") + mean(case + "|no_vent", "vent_h"),
                 b("cooldown_h") + b("vent_h"), u, "model", "ftctl simulate --no-vent", JOBB,
                 note + "; baseline's cooldown (heaters off, plate < 60 C) plus the air vent (~0.3-0.4 h of it)")
    # H1 no bed heater: set point at ambient (35 C), three dwell-gate settings
    for var, desc2 in (("no_heater", "plate set point 35 C; the dwell gate stays at set point + 5 K"),
                       ("no_heater_band30", "plate set point 35 C; dwell gate at set point + 30 K"),
                       ("no_heater_nodwell", "plate set point 35 C; no dwell gate (the plate floats on the laser's heat)")):
        for metric, f, u in (("build_h_no_heatup_no_cooldown", "build_h", "h"), ("total_h", "total_h", "h"),
                             ("plate_max_C", "plate_max_C", "C")):
            pair("H1", var, metric + "_" + case, mean(case + "|" + var, f), b(f), u, "model", "ftctl simulate, Thermal.setpoint_C = 35",
                 JOBB, note + "; " + desc2)

# ---------------------------------------------------------------------------- M5: fewer thermocouples
m5 = {}
for f in sorted(glob.glob(str(RAW / "m5_seed*" / "ftvar_m5_seed*.json"))):
    for k, v in json.load(open(f)).items():
        m5.setdefault(k, v)          # three seeds gave identical outcomes (checked)
STATIC = {   # supervisor.py decisions that read the channel (lines in control/ftctl/supervisor.py, study commit)
    "plate": ("TC_OPEN; PLATE_OVERTEMP (shared with block); ready gate + HEAT_TIMEOUT; dwell gate + DWELL_TIMEOUT; cooldown gate", 5,
              "SOLO PID 1 (not the MCC 134); its TC is also the heater's control sensor"),
    "block": ("TC_OPEN; PLATE_OVERTEMP (shared with plate); ready gate + HEAT_TIMEOUT; cooldown gate", 4,
              "SOLO PID 2 (not the MCC 134); also the heater's control sensor"),
    "window": ("TC_OPEN; WINDOW_HOT; WINDOW_WARM warning", 3, "MCC 134 ch 0"),
    "beam_tube": ("TC_OPEN; STRAY_BEAM", 2, "MCC 134 ch 1"),
    "box_air": ("TC_OPEN; BOX_AIR_HOT; between-layer hold gate (box_air_hold_C) and its timeout", 3, "MCC 134 ch 2"),
    "stage": ("TC_OPEN only (stage_C is logged and never compared)", 1, "MCC 134 ch 3"),
    "o2_ppm": ("O2_HIGH in the scan; layer-start gate; O2_TIMEOUT (purge and hold); trace-cell sanity check; lost-signal O2_HIGH; "
               "loop boost control", 6, "MCC 128 ch 0 (trace analyzer)"),
}
HAZ_SRC = "ftctl fault injection at layer 20 of the T3 build (120 layers), sensor removed = supervisor reads a fixed nominal value"
for ch, (dec, n, where) in STATIC.items():
    add("M5", ch, "decisions_reading_channel", n, "count", 0, "model", "supervisor.py read (static)", "",
        f"{dec}; {where}")
for ch in ("plate", "block", "window", "beam_tube", "box_air", "stage", "o2_ppm"):
    p, r = m5[f"m5|{ch}|hazard_sensor_present"], m5[f"m5|{ch}|hazard_sensor_removed"]
    hz = p["hazard"]
    caught_w = 1 if p["fault"] else 0
    caught_wo = 1 if r["fault"] else 0
    pk = {"plate": "plate", "block": "block", "window": "window", "beam_tube": "tube", "box_air": "box", "stage": "box",
          "o2_ppm": "o2_scan"}[ch]
    add("M5", ch, "hazard_caught_sensor_present", caught_w, "0/1", 1, "model", HAZ_SRC, "16498442 (array 5-7)",
        f"{hz}: {p['fault']} at {p['fault_t_s'] / 3600:.2f} h")
    add("M5", ch, "hazard_caught_sensor_removed", caught_wo, "0/1", 1, "model", HAZ_SRC, "16498442 (array 5-7)",
        f"{hz}: caught by {r['fault']} at {r['fault_t_s'] / 3600:.2f} h")
    add("M5", ch, "true_peak_with_sensor", p["true_max"][pk], "C" if ch != "o2_ppm" else "ppm", p["true_max"][pk],
        "model", HAZ_SRC, "16498442 (array 5-7)", "peak of the real quantity (window, tube, box air, plate, block) during the hazard")
    add("M5", ch, "true_peak_sensor_removed", r["true_max"][pk], "C" if ch != "o2_ppm" else "ppm", p["true_max"][pk],
        "model", HAZ_SRC, "16498442 (array 5-7)", f"backstop: {r['fault']}")

# ---------------------------------------------------------------------------- G4 and C1
add("G4", "one_flow_meter", "ftctl_decisions_reading_either_flowmeter", 0, "count", 0, "estimate",
    "io-list.csv, hw/interfaces.py (INPUTS, ANALOG, TEMPS), bom-full rows B0250 and B0335", "",
    "ftctl reads neither. B0250 (Dwyer RMC-104 rotameter, argon panel) is a manual indicator the operator sets (G-01: 'flow set on the "
    "flowmeter'); B0335 (Gems FT-110 turbine meter, 0.5-5 L/min, pulse output) sits in the beam dump's return line for the calorimetric "
    "power check (parts.csv L9) and has no I/O row. The only flow input is WATER_OK (H-03), a flow switch in the scan head's water return. "
    "Dropping either meter changes no supervisor decision; it loses the argon-flow read-out or the power check")
IO = [  # board, available, used base, used with loop, note
    ("Pi 5 GPIO (BCM 2-27)", 26, 25, 26, "8 outputs + 10 inputs + 7 for the HATs (8-13, 26); BLOWER takes the last pin with the loop"),
    ("MCC 128 (8 ch, 4-20 mA / contacts)", 8, 3, 6, "o2_ppm, o2_pct, room_o2; the loop adds 2 switches and the dew point"),
    ("MCC 134 (4 TC ch)", 4, 4, 4, "window, beam tube, box air, stage; plate and block TCs are on the SOLO PIDs"),
    ("16-ch opto input board", 16, 10, 10, "SAFETY_OK, LASER_PS_ACTIVE, LASER_EMISSION, LASER_READY, LIMIT_OK, ROOM_O2_OK, WATER_OK, LID_CLOSED, K1_ON, SIGN_LIT (door sign optional: 9 without)"),
    ("8 opto output modules (Weidmuller MOS)", 8, 8, 9, "ARGON, ARGON_LOW, VENT, TRACE_SAMPLE, VIBRATOR, HEAT_EN, LEDS, BEACON; BLOWER is a ninth module not in the BOM"),
    ("10 PLC relay modules (Phoenix PLC-RSC)", 10, 10, 10, "8 output relays + K3 + K4 (parts.csv C3, C4)"),
    ("RS-485 adapter (1 bus)", 1, 1, 1, "two SOLO PIDs on the bus; no other device"),
]
tot_av = sum(i[1] for i in IO)
for name, av, u0, u1, note in IO:
    add("C1", name, "channels_unused_no_loop", av - u0, "count", av - u0, "estimate", "io-list.csv; control/README.md section 4; bom-full B0358-B0398; hw/pinode.py", "",
        f"{u0} of {av} used (FT-1 as drawn, no loop); with the loop {u1} used. {note}")
add("C1", "all boards", "channels_unused_no_loop", sum(i[1] - i[2] for i in IO), "count", sum(i[1] - i[2] for i in IO), "estimate",
    "io-list.csv; hw/pinode.py", "", f"{tot_av} channels available, {sum(i[2] for i in IO)} used; with the loop {sum(i[1] - i[3] for i in IO)} unused")

# ---------------------------------------------------------------------------- part 3: MuJoCo recoat timing
mj = json.load(open(RAW / "mujoco_recoat" / "mujoco_recoat.json"))
two = {}
for f in sorted(glob.glob(str(RAW / "twosided_seed*" / "ftvar_twosided_seed*.json"))):
    two = json.load(open(f))
    break
for bed, lab in (("t3", "T3"), ("d40", "D40")):
    s = mj[f"{bed}|summary"]
    srcm = "feed-piston/mujoco/sequence.py layer plan, MuJoCo kinematic playback, return stroke removed"
    pair("R3", "two_sided_recoat", f"recoat_time_{lab}", round(s["two_s"], 3), round(s["one_s"], 3), "s", "model", srcm, "login-node run via jobwrap (control-mujoco/recoat)",
         f"return {s['return_s']:.2f} s = {100 * s['return_share']:.0f} % of the recoat; plate step, settle, vibrator lead and host 0.5 s unchanged")
for off in ("0", "-20"):
    for A in ("0.3", "0.45"):
        k = f"t3|off{off}|A{A}"
        o, t = two[k + "|one"], two[k + "|two"]
        pair("R3", "two_sided_recoat", f"T3_build_h_block{off}K_A{A}", round(t["build_h"], 3), round(o["build_h"], 3), "h", "model",
             "ftctl simulate with two-sided-recoat/layer_time.py's TwoSided supervisor, 366-layer T3 program", "16498442 (array 8-9)",
             f"layer period {o['period_s']:.1f} -> {t['period_s']:.1f} s; heat-paced layers hide most of the 1.5 s saved (dwell {o['dwell_s']:.1f} -> {t['dwell_s']:.1f} s)")
pair("R3", "two_sided_recoat", "T3_build_h_change_if_scan_paced_upper_bound", round(-366 * 1.455 / 3600, 3), 0.0, "h", "model",
     "366 layers x 1.455 s (MuJoCo return stroke)", "", "the most a build can save when the scan and recoat, not the plate's heat, set the layer time")

# ---------------------------------------------------------------------------- DEM with issue 501's calibrated powder
for f in sorted(glob.glob(str(RAW / "dem_cal" / "rows*.json"))):
    d = json.load(open(f))
    for r in d:
        rows.append({c: r.get(c, "") for c in COLS})

with open(RES / "recoat_control_results.csv", "w", newline="") as fh:
    w = csv.DictWriter(fh, COLS)
    w.writeheader()
    w.writerows(rows)
print(len(rows), "rows")


# ---------------------------------------------------------------------------- figures
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

C = dict(startup="#4e79a7", build="#59a14f", cooldown="#f28e2b", vent="#b07aa1")
fig, ax = plt.subplots(figsize=(8.0, 3.8), dpi=110)
names = [("baseline", "baseline"), ("loop", "G6 loop"), ("no_vent", "G1/G5 no vent"), ("no_heater", "H1 no heater\n(gate +5 K)"),
         ("no_heater_band30", "H1 no heater\n(gate +30 K)"), ("no_heater_nodwell", "H1 no heater\n(no gate)")]
left = [0.0] * len(names)
for ph, lab in (("startup_h", "purge + heat-up"), ("build_h", "layers"), ("cooldown_h", "cool-down"), ("vent_h", "vent")):
    vals = [mean("t3_build|" + v, ph) for v, _ in names]
    ax.barh(range(len(names)), vals, left=left, color=C[ph.split("_")[0]], label=lab, height=0.62)
    left = [a + b for a, b in zip(left, vals)]
ax.set_yticks(range(len(names)))
ax.set_yticklabels([n for _, n in names], fontsize=8)
ax.invert_yaxis()
ax.set_xlabel("hours, T3 three-bar build (366 layers), ftctl")
for i, v in enumerate(left):
    ax.text(v + 0.3, i, f"{v:.1f} h", va="center", fontsize=8)
ax.legend(fontsize=8, frameon=False, loc="lower right")
ax.spines[["top", "right"]].set_visible(False)
ax.set_xlim(0, 41)
fig.tight_layout()
fig.savefig(RES / "ftctl_build_hours.png")

fig, ax = plt.subplots(figsize=(8.0, 3.6), dpi=110)
chs = [("window", "window ring", 65.0, 75.0), ("beam_tube", "beam tube", 60.0, 75.0), ("box_air", "box air", 50.0, None),
       ("block", "block", 225.0, None), ("plate", "plate", 225.0, 240.0)]
pk = {"window": "window", "beam_tube": "tube", "box_air": "box", "block": "block", "plate": "plate"}
x = range(len(chs))
for i, (ch, lab, soft, hard) in enumerate(chs):
    p, r = m5[f"m5|{ch}|hazard_sensor_present"], m5[f"m5|{ch}|hazard_sensor_removed"]
    a, b = p["true_max"][pk[ch]], r["true_max"][pk[ch]]
    ax.bar(i - 0.2, a / soft, 0.38, color="#4e79a7", label="sensor present" if i == 0 else None)
    ax.bar(i + 0.2, b / soft, 0.38, color="#e15759", label="sensor removed (what stops it)" if i == 0 else None)
    ax.text(i + 0.2, b / soft + 0.02, r["fault"].replace("_", " ").lower() + f"\n{b:.0f} C", ha="center", fontsize=6.5)
    ax.text(i - 0.2, a / soft + 0.02, p["fault"].replace("_", " ").lower() + f"\n{a:.0f} C", ha="center", fontsize=6.5)
ax.axhline(1.0, color="k", lw=0.8)
ax.text(-0.45, 1.01, "software limit = 1", ha="left", fontsize=7)
ax.set_xticks(list(x))
ax.set_xticklabels([c[1] for c in chs], fontsize=8)
ax.set_ylabel("true peak / supervisor limit")
ax.set_ylim(0, 1.7)
ax.legend(fontsize=7, frameon=False, loc="upper right")
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
fig.savefig(RES / "m5_hazard_peaks.png")
print("figures written")
