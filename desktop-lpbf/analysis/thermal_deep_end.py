"""deep_end.md: what the 161 mm rod and the M50C's 110 mm stroke moved in thermal_module.py's results (2026-12-09, PR #266).

Compares two thermal.json files: the one committed before the change (git 8632da7, the 91 mm rod) and the current one.

Run:  python desktop-lpbf/analysis/thermal_deep_end.py [OLD_REF]        after thermal_module.py; OLD_REF defaults to 8632da7
Writes analysis/out/thermal/deep_end.md.
"""
import json
import pathlib
import subprocess
import sys

OUTD = pathlib.Path(__file__).resolve().parent / "out" / "thermal"
OLD_REF = sys.argv[1] if len(sys.argv) > 1 else "8632da7"
OLD = json.loads(subprocess.run(["git", "show", f"{OLD_REF}:desktop-lpbf/analysis/out/thermal/thermal.json"], cwd=OUTD,
                                capture_output=True, text=True, check=True).stdout)
NEW = json.load(open(OUTD / "thermal.json"))
LIM = dict(seal=204.0, oring=200.0, oring_pref=150.0, gland=200.0, magnet=80.0, tco=240.0, limit=235.0)
S0, S1 = OLD["steady"], NEW["steady"]
T0 = {k: v for k, v in OLD["transient"].items() if "error" not in v}
T1 = {k: v for k, v in NEW["transient"].items() if "error" not in v}
KEYS = ("S25", "M50", "L75")


def r(name, new=True):
    return (S1 if new else S0)[name]


def d(x, nd=1):
    s = f"{x:+.{nd}f}"
    return s.replace("-", "−") if not s.lstrip("+-").replace(".", "").strip("0") == "" else f"{0:.{nd}f}"


def worst(S, key, fld):
    hot = [v for v in S.values() if v["case"]["group"] == "base" and v["case"]["key"] == key]
    return max(hot, key=lambda v: v[fld])


L = []
L += ["# The 161 mm rod and the M50C's deep end: thermal re-run (2026-12-09)", "",
      "[`thermal_module.py`](../../thermal_module.py) re-run after two changes in [`cad/module_params.py`](../../../cad/module_params.py) "
      "(tensile-bars.md §10.4):", "",
      "- **One rod for every module.** `ROD_L` is 161 mm, was 91, so that the M50C's rod end clears its gland plate at the +8 mm "
      "overtravel. On S25, M50 and L75 the rod, its end and the Z coupling now sit 70 mm lower: the coupling face is at z −211 "
      "with the plate at z_p 0 (was −141), 105 mm under the gland plate instead of 35.",
      "- **The M50C**, the M50 with a 110 mm stroke. Its tube ends 2 mm below its deepest build position, at z −162 (the 40 mm "
      "modules' at −92), and its \"end\" cases put the plate at z_p −110, the deep end. Its plate, stack, heaters and seals are the "
      "M50's.", "",
      "Everything else in the model is as before: materials, contact layers, boundary conditions and the stack-screw calibration. "
      f"All {len(S1)} steady cases and {len(T1)} transients ran in {NEW['wall_s'] / 60:.0f} min (2 workers; the last run, with "
      f"{len(S0)} and {len(T0)}, took {OLD['wall_s'] / 60:.0f} min with 3). \"Old\" below is the committed thermal.json "
      "(91 mm rod), \"new\" this run. Chamber 25 °C and powder on the plate (ε 0.5) unless a row says otherwise. B3 is "
      "rectangular and can't be drawn in this axisymmetric model; [`b3_3d.md`](b3_3d.md) has its 3D model.", ""]

# ---- 1. S25 M50 L75
pw = [abs(r(f"{k}_{p}_ch25_e0.5")["P_heater_W"] - r(f"{k}_{p}_ch25_e0.5", False)["P_heater_W"]) for k in KEYS for p in ("start", "end")]
dmag = [r(f"{k}_{p}_ch25_e0.5", False)["T_rod_end"] - r(f"{k}_{p}_ch25_e0.5")["T_rod_end"] for k in KEYS for p in ("start", "end")]
dgl = [r(f"{k}_{p}_ch25_e0.5", False)["T_gland_max"] - r(f"{k}_{p}_ch25_e0.5")["T_gland_max"] for k in KEYS for p in ("start", "end")]
dse = [r(f"{k}_{p}_ch25_e0.5", False)["T_seal_max"] - r(f"{k}_{p}_ch25_e0.5")["T_seal_max"] for k in KEYS for p in ("start", "end")]
drod = [r(f"{k}_{p}_ch25_e0.5")["sinks_W"]["rod"] - r(f"{k}_{p}_ch25_e0.5", False)["sinks_W"]["rod"] for k in KEYS for p in ("start", "end")]
mag_end = {k: (r(f"{k}_end_ch25_e0.5", False)["T_rod_end"], r(f"{k}_end_ch25_e0.5")["T_rod_end"]) for k in KEYS}
L += ["## 1. S25, M50 and L75: what the longer rod moved", "",
      f"**Almost nothing but the magnet.** The heater power that holds 200 °C moves by at most {max(pw):.2f} W, and the losses "
      f"barely shift: the longer rod sheds {min(drod):.2f}–{max(drod):.2f} W more to the air under the floor, and the module's "
      "outside and the floor that much less. The bore seal moves by "
      f"{max(dse):.1f} K or less, the spigot O-ring not at all, and the rod-gland O-rings run {min(dgl):.1f}–{max(dgl):.1f} K cooler. "
      f"The coupling face, where the NdFeB pot magnet sits, runs {min(dmag):.0f}–{max(dmag):.0f} K cooler: it now hangs 70 mm "
      "further below the gland plate, and that extra 70 mm of 316 tube sheds heat to the air before it gets there. At the build "
      "end, its hot case, it falls from " + ", ".join(f"{a:.0f} to {b:.0f} °C ({k})" for k, (a, b) in mag_end.items()) + ".", "",
      "| Module, position | Heater (W) | Into the chamber (W) | Module outside under the floor (W) | Rod and coupling face (W) | "
      "Bore seal (°C) | Spigot O-ring (°C) | Rod-gland O-rings (°C) | Coupling face, magnet (°C) |", "|---|---|---|---|---|---|---|---|---|"]
for k in KEYS:
    for p, lab in (("start", "build start (z_p 0)"), ("end", "build end (z_p −40)")):
        o, n = r(f"{k}_{p}_ch25_e0.5", False), r(f"{k}_{p}_ch25_e0.5")
        cells = [f"{o['P_heater_W']:.1f} → {n['P_heater_W']:.1f}", f"{o['into_chamber_W']:.1f} → {n['into_chamber_W']:.1f}",
                 f"{o['sinks_W']['under_floor_module']:.1f} → {n['sinks_W']['under_floor_module']:.1f}",
                 f"{o['sinks_W']['rod']:.2f} → {n['sinks_W']['rod']:.2f}", f"{o['T_seal_max']:.1f} → {n['T_seal_max']:.1f}",
                 f"{o['T_oring_max']:.1f} → {n['T_oring_max']:.1f}", f"{o['T_gland_max']:.1f} → {n['T_gland_max']:.1f}",
                 f"{o['T_rod_end']:.1f} → **{n['T_rod_end']:.1f}**"]
        L.append(f"| {k}, {lab} | " + " | ".join(cells) + " |")
L += ["", "Heat-up from 25 °C at the installed power with the plate at z_p 0, and cool-down with the heaters off from the build-end "
      "steady state to the 50 °C door interlock (the heat-up stops counting when the plate center reaches 200 °C):", "",
      "| Module | Heat-up, installed power | Block when the plate reaches 200 °C | Cool-down to 50 °C |", "|---|---|---|---|"]
for k in KEYS:
    h0, h1, c0, c1 = T0[f"heat_{k}"], T1[f"heat_{k}"], T0[f"cool_{k}"], T1[f"cool_{k}"]
    L.append(f"| {k} ({h1['spec']['P_w']:.0f} W) | {h0['t_target_min']:.2f} → {h1['t_target_min']:.2f} min | "
             f"{h0['T_block_at_target']:.0f} → {h1['T_block_at_target']:.0f} °C | {c0['t_target_min']:.1f} → {c1['t_target_min']:.1f} min |")
hs0, hs1 = T0.get("heatS_L75"), T1.get("heatS_L75")
if hs0 and hs1:
    L.append(f"| L75 at the suggested {hs1['spec']['P_w']:.0f} W | {hs0['t_target_min']:.2f} → {hs1['t_target_min']:.2f} min | "
             f"{hs0['T_block_at_target']:.0f} → {hs1['T_block_at_target']:.0f} °C | – |")
pg0, pg1 = r("M50_end_powdergaps", False), r("M50_end_powdergaps")
tb0, tb1 = r("M50_end_tierB", False), r("M50_end_tierB")
dcool = [T0[f"cool_{k}"]["t_target_min"] - T1[f"cool_{k}"]["t_target_min"] for k in KEYS]
L += ["", "The heat-up doesn't change: the plate, block and spigot set it, and the rod is far from them. The cool-downs are "
      f"{60 * min(dcool):.0f}–{60 * max(dcool):.0f} s shorter, from the rod's extra surface.", "",
      f"**One conclusion in thermal.md changes.** With the gaps full of powder, the M50 at its build end put the coupling face at "
      f"{pg0['T_rod_end']:.0f} °C with the 91 mm rod, inside 10 K of the magnet's 80 °C, and thermal.md asked for a G10 or PEEK washer "
      f"under the striker or an SH-grade magnet. With the 161 mm rod it is {pg1['T_rod_end']:.0f} °C, so neither is needed. The rod "
      f"glands in that case stay where they were ({pg0['T_gland_max']:.0f} → {pg1['T_gland_max']:.0f} °C, at the 150 °C preferred "
      f"limit), so the plate-rim wiper is still required. In the Tier B reserve (M50 at 500 °C) the build-end coupling face falls from "
      f"{tb0['T_rod_end']:.0f} to {tb1['T_rod_end']:.0f} °C.", ""]

# ---- 2. M50C
m0, mc0, me, mce = r("M50_start_ch25_e0.5"), r("M50C_start_ch25_e0.5"), r("M50_end_ch25_e0.5"), r("M50C_end_ch25_e0.5")
me60, mce60, mc60 = r("M50_end_ch60_e0.5"), r("M50C_end_ch60_e0.5"), r("M50C_start_ch60_e0.5")
hc, cc, cm = T1["heat_M50C"], T1["cool_M50C"], T1["cool_M50"]
sg = NEW["suggested"]["M50C"]
L += ["## 2. The M50C: build start and the deep end", "",
      "| Case | Heater (W) | Into the chamber (W) | of which the floor (W) | Module outside under the floor (W) | Rod (W) | "
      "Block max (°C) | Bore seal (°C) | Spigot O-ring (°C) | Rod-gland O-rings (°C) | Coupling face, magnet (°C) | "
      "Hot plate clearance (µm) |", "|---|---|---|---|---|---|---|---|---|---|---|---|"]
for v, lab in ((m0, "M50, build start (z_p 0)"), (mc0, "**M50C, build start (z_p 0)**"), (me, "M50, build end (z_p −40)"),
               (mce, "**M50C, deep end (z_p −110)**"), (mc60, "M50C, build start, 60 °C chamber"), (me60, "M50, build end, 60 °C chamber"),
               (mce60, "M50C, deep end, 60 °C chamber")):
    s = v["sinks_W"]
    L.append(f"| {lab} | {v['P_heater_W']:.1f} | {v['into_chamber_W']:.1f} | {s['floor']:.1f} | {s['under_floor_module']:.1f} | "
             f"{s['rod']:.2f} | {v['T_block_max']:.0f} | {v['T_seal_max']:.1f} | {v['T_oring_max']:.1f} | {v['T_gland_max']:.1f} | "
             f"{v['T_rod_end']:.1f} | {1000 * v['clear_plate_hot_mm']:.0f} |")
L += ["", "| | M50 | M50C |", "|---|---|---|",
      f"| Heat-up from 25 °C to 200 °C at 150 W (z_p 0) | {T1['heat_M50']['t_target_min']:.1f} min | {hc['t_target_min']:.1f} min |",
      f"| Block when the plate reaches 200 °C | {T1['heat_M50']['T_block_at_target']:.0f} °C | {hc['T_block_at_target']:.0f} °C |",
      f"| Cool-down to 50 °C, heaters off, from its build end (M50 z_p −40, M50C −110) | {cm['t_target_min']:.0f} min | **{cc['t_target_min']:.0f} min** |",
      "", f"**At build start the M50C is an M50** ({mc0['P_heater_W']:.1f} W, the same seals and spigot O-ring) except below the "
      f"floor. Its gland plate is 70 mm further from the head, so its rod glands run {m0['T_gland_max'] - mc0['T_gland_max']:.0f} K "
      f"cooler ({mc0['T_gland_max']:.0f} °C), while its coupling face runs {mc0['T_rod_end'] - m0['T_rod_end']:.1f} K warmer "
      f"({mc0['T_rod_end']:.0f} °C): its rod end is only 35 mm under its gland plate, against the M50's 105, so the rod has less "
      "length in the air to cool before the magnet.", "",
      f"**At the deep end (z_p −110) the heater needs less, not more:** {mce['P_heater_W']:.0f} W against the M50's "
      f"{me['P_heater_W']:.0f} W at its 40 mm end and {mc0['P_heater_W']:.0f} W at the start. The plate then sits 110 mm under the "
      "powder plane in the thin 316L tube, far from the floor: only "
      f"{mce['sinks_W']['floor']:.0f} W reach the floor (M50 at −40: {me['sinks_W']['floor']:.0f} W) and "
      f"{mce['sinks_W']['under_floor_module']:.0f} W leave through the tube's outside under the floor ({me['sinks_W']['under_floor_module']:.0f} W). "
      "So the build start stays the worst case for the heater, and the M50's three 50 W cartridges are "
      f"{sg['installed_W'] / sg['worst_steady_W']:.2f} times the M50C's worst steady power ({sg['worst_steady_W']:.0f} W; 1.5 times is "
      f"{1.5 * sg['worst_steady_W']:.0f} W).", "",
      "**The seals get warmer at the deep end, with margin.** The tube round the head is further from the cold floor, so the "
      f"bore seal reaches {mce['T_seal_max']:.0f} °C ({mce60['T_seal_max']:.0f} °C with a 60 °C chamber), the warmest of any "
      f"Tier A case and {LIM['seal'] - mce60['T_seal_max']:.0f} K under the felt/PTFE seal's 204 °C. The rod-gland O-rings, with the "
      f"head 2 mm above the gland plate, reach {mce['T_gland_max']:.0f} °C ({mce60['T_gland_max']:.0f} °C): "
      f"{LIM['gland'] - mce60['T_gland_max']:.0f} K under FKM's 200 °C rating and {LIM['oring_pref'] - mce60['T_gland_max']:.0f} K under "
      f"the 150 °C preferred. The M50 at −40 has {me['T_seal_max']:.0f} and {me['T_gland_max']:.0f} °C. The coupling face reaches "
      f"{mce['T_rod_end']:.0f} °C, {LIM['magnet'] - mce['T_rod_end']:.0f} K under the magnet's 80 °C. The spigot O-ring runs cool at "
      f"the deep end ({mce['T_oring_max']:.0f} °C), since the heat stays below the floor, and the plate keeps "
      f"{1000 * mce['clear_plate_hot_mm']:.0f} µm of hot clearance in the warm tube.", "",
      f"**It cools slowly.** From the deep end the plate takes {cc['t_target_min']:.0f} min to reach the 50 °C door interlock, "
      f"{cc['t_target_min'] - cm['t_target_min']:.0f} min longer than the M50 from its build end: it loses only "
      f"{mce['P_heater_W']:.0f} W at 200 °C, through 110 mm of powder above it and the long, thin 316L tube round it. A build that "
      "ends at the deep end waits about an hour for the door interlock; a fan on the module under the floor (the "
      "jacket section of [`laser_heat.md`](laser_heat.md) has its steady effect) or a purge of cool argon would shorten that. "
      "Not modeled here.", ""]

LJ = json.load(open(OUTD / "laser_heat.json"))
ls, lm = LJ["summary"]["M50C_end"], LJ["summary"]["M50_end"]
ld = LJ["laser_loads"]["M50C"]
q_sp, q_de = ld["sparse (25 % of the plate)"]["Q_W"], ld["dense (70 % of the plate)"]["Q_W"]
q_dek = ld["dense (70 % of the plate)"]["Q_keyhole_W"]
rows = sorted((r for r in LJ["rows"] if r["key"] == "M50C" and r["pos"] == "end"), key=lambda r: r["Q_laser_W"])


def cross(fld, lim):
    for r1, r2 in zip(rows[:-1], rows[1:]):
        if r1[fld] < lim <= r2[fld]:
            return r1["Q_laser_W"] + (lim - r1[fld]) * (r2["Q_laser_W"] - r1["Q_laser_W"]) / (r2[fld] - r1[fld])
    return None


jk = {c["jacket"]: c for c in LJ.get("jacket", {}).get("cases", []) if c["key"] == "M50C" and c["pos"] == "end"}
nat = [c for n_, c in jk.items() if n_.startswith("natural")]
fan = [c for n_, c in jk.items() if n_.startswith("fan")]
wat = [c for n_, c in jk.items() if n_.startswith("water")]
q_seal = cross("T_seal_max", LIM["seal"])
q_lim = cross("T_block_max", LIM["limit"])
fac = lambda loss: q_de / loss  # noqa: E731
L += [f"**Laser heat makes the deep end the hot case** ([`laser_heat.md`](laser_heat.md): the beam's time-averaged absorbed "
      "power, put into the plate). Since the M50C loses only "
      f"{ls['laser_off_heater_W']:.0f} W at the deep end, its heater switches off once the laser puts in about "
      f"{ls['heater_off_from_W']:.0f} W (the M50 at −40: {lm['heater_off_from_W']:.0f} W). Its sparse layout (25 % of "
      f"the plate scanned per layer) puts in {q_sp:.0f} W and the dense one (70 %) {q_de:.0f} W ({q_dek:.0f} W in "
      "keyhole mode), so near the deep end most builds push the plate past 200 °C with the heater off. Left alone, the block "
      "passes the 235 °C latching limit ([`electrical.md`](../../../electrical.md) §9.1), which also opens the laser chain, "
      f"at about {q_lim:.0f} W; the rod-gland O-rings would reach 150 °C at {ls['Q_gland_150C']:.0f} W and FKM's 200 °C at "
      f"{ls['Q_gland_200C']:.0f} W" + (f", and the bore seal its 204 °C at about {q_seal:.0f} W" if q_seal else "") + ". "
      + (f"The dense layout would settle the plate near {nat[0]['dense']['T_plate_centre']:.0f} °C, the bore seal near "
         f"{nat[0]['dense']['T_seal_max']:.0f} °C and the rod glands near {nat[0]['dense']['T_gland_max']:.0f} °C (an upper "
         "bound: with the plate 110 mm down, some of the heat would leave through the top of the bed instead). "
         if nat and "dense" in nat[0] else "")
      + "The scan software's dwell (electrical.md §9.1: wait at the set point + 3 K before the next layer) keeps the plate "
      f"near 205 °C, but at the deep end it has to stretch a dense layer's cycle about {fac(ls['laser_off_heater_W']):.1f} "
      f"times ({q_de:.0f} W in, {ls['laser_off_heater_W']:.0f} W out), against about {fac(lm['laser_off_heater_W']):.1f} "
      "times for the M50 at its 40 mm end, so the last part of a dense M50C build runs at well under half speed. "
      + (f"The cooling fix of laser_heat.md works here too: a small fan on the module under the floor raises the deep-end "
         f"loss to {fan[0]['heater_at_laser_off_W']:.0f} W (dwell factor {fac(fan[0]['heater_at_laser_off_W']):.1f}; with no "
         f"dwell the dense layout's plate {fan[0]['dense']['T_plate_centre']:.0f} °C, bore seal "
         f"{fan[0]['dense']['T_seal_max']:.0f} °C, glands {fan[0]['dense']['T_gland_max']:.0f} °C), and a water jacket on the "
         f"tube to {wat[0]['heater_at_laser_off_W']:.0f} W (factor {fac(wat[0]['heater_at_laser_off_W']):.1f}: plate "
         f"{wat[0]['dense']['T_plate_centre']:.0f} °C with no dwell, bore seal {wat[0]['dense']['T_seal_max']:.0f} °C, glands "
         f"{wat[0]['dense']['T_gland_max']:.0f} °C). " if fan and wat and "dense" in fan[0] else "")
      + "Either way the three 50 W cartridges keep their headroom: with the fan or the jacket the M50C's laser-off loss is at "
      + f"most {max(c['heater_at_laser_off_W'] for c in LJ['jacket']['cases'] if c['key'] == 'M50C'):.0f} W.", ""]

# ---- 3. margins
L += ["## 3. Margins against the limits the model checks", "",
      "Worst over every Tier A case at 200 °C (chamber 25 and 60 °C, powder and bare plate, build start and end):", "",
      "| Limit | S25 | M50 | L75 | M50C | Worst, new (old) | Margin, new (old) |", "|---|---|---|---|---|---|---|"]
for fld, lab, lim in (("T_seal_max", "bore seal, felt/PTFE, 204 °C", LIM["seal"]),
                      ("T_oring_max", "spigot O-ring, FKM, 200 °C (150 preferred)", LIM["oring_pref"]),
                      ("T_gland_max", "rod-gland O-rings, FKM, 200 °C (150 preferred)", LIM["oring_pref"]),
                      ("T_rod_end", "coupling face, NdFeB magnet, 80 °C", LIM["magnet"]),
                      ("T_block_max", "heater block, latching limit 235 °C (steady)", LIM["limit"])):
    cells = [f"{worst(S1, k, fld)[fld]:.0f}" for k in ("S25", "M50", "L75", "M50C")]
    wn = max(worst(S1, k, fld)[fld] for k in ("S25", "M50", "L75", "M50C"))
    wo = max(worst(S0, k, fld)[fld] for k in KEYS)
    pref = " to the preferred 150" if "preferred" in lab else ""
    L.append(f"| {lab} | " + " | ".join(cells) + f" | {wn:.0f} ({wo:.0f}) | {lim - wn:.0f} K{pref} ({lim - wo:.0f} K) |")
L.append("| heater headroom: installed / worst steady power (≥ 1.5) | " + " | ".join(
    f"{NEW['suggested'][k]['installed_W']:.0f} / {NEW['suggested'][k]['worst_steady_W']:.0f} W = {NEW['suggested'][k]['installed_W'] / NEW['suggested'][k]['worst_steady_W']:.2f}"
    for k in ("S25", "M50", "L75", "M50C")) + " | – | all ≥ 1.5, unchanged |")
hS = T1["heat_S25"]
L += ["", "The rod-gland O-rings' FKM rating (200 °C) leaves 73 K or more in every case; the table measures them against the "
      "150 °C preferred limit. The block row is the steady state. In a full-power heat-up S25's block still reaches "
      f"{hS['T_block_at_target']:.0f} °C by the time its plate is at 200 °C, past the 235 °C latching limit (electrical.md §9.1), as before: thermal.md's "
      "ramp limit (block capped near 225 °C) stands. The plate clearances are unchanged (start 51 / 56 / 64 µm for S25 / M50 / "
      f"L75, {1000 * mc0['clear_plate_hot_mm']:.0f} µm for the M50C).", ""]

# ---- 4. what this run doesn't cover
L += ["## 4. What this re-run doesn't cover", "",
      "- **The port insert.** Since 2026-12-09 the round modules' spigot sits in a 6061 port insert (a plug in the floor's rectangular port, 119 × 100 mm as of this writing, "
      "on a 6 mm flange in the floor's rebate), not in a bore in the floor itself. The model still draws the old port: the spigot "
      "in the floor with its 0.10 mm fit, and the module flange on the floor's underside. The insert adds one more interface "
      "(its flange on the rebate's ceiling, and its plug's 0.10 mm side clearance) between the module and the floor, and the "
      "module flange now bears on the insert, not the floor. Most of the build-start power goes that way (M50: 57 of 73 W). A "
      "rough hand estimate, not a model result: about 3,000 mm² of the insert flange's top face outside its seal groove at the "
      "model's 1500 W/m²K, plus the plug's argon side gap, is about 6 W/K, which would put roughly 10 K more between the M50's "
      "module and the floor at 57 W. That would lower the build-start powers here by a few watts (about 3 W on the M50) and warm "
      "the spigot and its O-ring by several kelvin. Not re-drawn, since this run changes only the rod and the strokes.",
      "- **`plate_materials.md`** (the plate-material sweep) was not re-run. It is a build-start study, which the rod moves by "
      "0.1 W or less.",
      "- **B3** is in [`b3_3d.md`](b3_3d.md)."]

(OUTD / "deep_end.md").write_text("\n".join(L) + "\n")
print("wrote", OUTD / "deep_end.md")
