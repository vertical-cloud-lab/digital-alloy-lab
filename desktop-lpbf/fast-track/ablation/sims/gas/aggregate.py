"""aggregate.py <metrics dir> <results dir>: metrics/<task>.json (post_gas.py) -> results/gas/gas_results.csv, gas_summary.json.
Raw CFD rows are label=simulated; 'model' rows scale a time by (issue 503 LES baseline) / (this baseline) for the same level."""
import csv, json, pathlib, sys, glob
M = pathlib.Path(sys.argv[1]); R = pathlib.Path(sys.argv[2])
LES = dict(t1000=145.1, t100=304.2)     # d40-L1-LD20 (box_t_1000_s 145.1; box_t_100_s from the Co 2.5 / 5 reruns: 304.2 / 304.5), s
LES_ROWS = [("d40-L1-LD20-co25 (door vent, 20 L/min)", 145.0, 304.2), ("d40-L1-LH20-co5 (wall vent, 20 L/min)", 283.3, 470.7),
            ("d40-L2-LD27 (door vent, 27 L/min)", 115.4, None)]
V = {  # task -> (ablation_id, variant, notes)
 "base_door_dif_20": ("baseline", "baseline", "door-top vent, diffuser, 20 L/min"),
 "G1_none_dif_20_long": ("G1", "no_door_vent", "collector only; 0-600 s maxCo 150, restarted at 600 s with maxCo 400 to 3600 s (agrees with maxCo 150 to 0.1% over 600-900 s)"),
 "G2_door_bare_20_co150": ("G2", "bare_inlet", "7x7 mm jet port; maxCo 150"),
 "base_door_dif_10": ("Gflow", "half_flow", "10 L/min"),
 "G1G2_none_bare_20_co150": ("G1+G2", "no_door_vent+bare_inlet", "maxCo 150"),
 "G1_none_dif_10_long": ("G1+Gflow", "no_door_vent+half_flow", "0-900 s maxCo 150, restarted at 900 s with maxCo 400 to 5000 s (agrees to 0.1% over 900-1500 s)"),
 "G2_door_bare_10_co150": ("G2+Gflow", "bare_inlet+half_flow", "maxCo 150"),
 "G1G2_none_bare_10_co150": ("G1+G2+Gflow", "no_door_vent+bare_inlet+half_flow", "maxCo 150"),
 "ref_wall_dif_20": ("ref", "wall_vent_diffuser_20", "repo round 3's wall vent (3 mm under rim), on today's CAD"),
 "r3cad_wall_dif_20": ("ref", "round3_CAD_wall_vent", "CAD at 555a01d: reproduces results.md 3.1 / 4.9 min"),
 "r3cad_door_dif_20": ("ref", "round3_CAD_door_vent", "CAD at 555a01d, door-top vent"),
 "G1_none_dif_20_co150": ("mesh", "no_door_vent_900s_maxCo150", "900 s run, tail extrapolated: do not use for the G1 time"),
 "G1_none_dif_10_co150": ("mesh", "no_door_vent_half_flow_1500s_maxCo150", "1500 s run, extrapolated"),
 "fine_door_dif_20": ("mesh", "baseline_medium_mesh", "medium (1.0) mesh, 32 ranks"),
 "fine_wall_dif_20": ("mesh", "wall_vent_medium_mesh", "medium mesh"),
 "base_door_dif_20_co150": ("mesh", "baseline_maxCo150", "time step check"),
 "G2_door_bare_20_co50": ("mesh", "bare_inlet_maxCo50", "time step check"),
 "G1_none_dif_20_co50": ("mesh", "no_door_vent_maxCo50", "time step check"),
 "T3_base_door_dif_20_co150": ("T3", "baseline", "T3 bed (CAD fe33e78..99c41ed5), door vent, diffuser, 20 L/min"),
 "T3_G1_none_dif_20_co800": ("mesh", "T3_no_door_vent_to_1718s", "T3, maxCo 800, stopped by its 90 min limit at 1,718 s (16500912); continued as T3_G1_none_dif_20_co800_long"),
 "T3_G1_none_dif_20_co800_long": ("T3", "no_door_vent", "T3 bed; exits = collector's two end ports; maxCo 800; 0-1,710 s in 16500912, continued from 1,710 s with the same decomposition to 2,500 s in 16504853 (gas/restart_proc.sh)"),
 "T3_G1_none_dif_20_co150": ("mesh", "T3_no_door_vent_900s_maxCo150", "T3, 900 s run"),
}
D = {}
for f in glob.glob(str(M / "*.json")):
    d = json.load(open(f)); D[d["task"]] = d
def get(d, k, lvl):
    s = d[k]; v = s.get(f"t{lvl}_s")
    return (v, "") if v is not None else (s.get(f"t{lvl}_s_extrap"), " [extrapolated from the last 25% of the run's exponential tail]")
rows = []; base = D.get("base_door_dif_20")
sc = {l: LES[f"t{l}"] / get(base, "box", l)[0] for l in (1000, 100)} if base else {}
def add(aid, var, metric, val, unit, bv, label, src, job, notes):
    if val is None: return
    rows.append(dict(ablation_id=aid, variant=var, metric=metric, value=f"{val:.4g}", unit=unit, baseline_value="" if bv is None else f"{bv:.4g}",
                     delta="" if bv is None else f"{val - bv:.4g}", label=label, source=src, job_id=job, notes=notes))
for task, (aid, var, nt) in V.items():
    d = D.get(task)
    if not d: continue
    t3 = aid == "T3"
    b = D["T3_base_door_dif_20_co150"] if t3 else base
    job = f"abl558-gas-* {task}"; src = "OpenFOAM v2506 rhoReactingBuoyantFoam, coarse purge mesh"
    for where, key in (("box", "box"), ("bed3mm", "bed3mm"), ("bedslab", "bedslab"), ("exhaust", "exhaust")):
        for l in (1000, 100):
            v, ex = get(d, key, l)
            bv = get(b, key, l)[0] if b else None
            add(aid, var, f"t{l}ppm_{where}", v, "s", bv, "simulated", src, job, nt + ex)
            if key in ("box", "bed3mm") and not t3 and sc and v is not None:
                add(aid, var, f"t{l}ppm_{where}_scaled503", v * sc[l], "s", None if bv is None else bv * sc[l], "model",
                    "raw x (issue 503 LES baseline / this baseline) for the box time at the same level", job, nt + ex)
    v, ex = get(d, "box", 100)
    if v is not None:
        add(aid, var, "argon_to_100ppm_box", d["lpm"] * v / 60.0, "L", b["lpm"] * get(b, "box", 100)[0] / 60.0, "simulated", src, job, nt + ex + "; flow x time, argon at box conditions")
    loc = d.get("o2_location_by_time") or []
    if v is not None and loc:
        t100 = v; i = min(range(len(loc)), key=lambda j: abs(loc[j]["t_s"] - t100)); L = loc[i]
        add(aid, var, "last_O2_centroid_z", L["centroid_mm"][2], "mm", None, "simulated", src, job, f"at t={L['t_s']:.0f} s (box ~100 ppm); z of the O2-weighted centroid; enclosure z {L['z_range_mm'][0]:.0f}..{L['z_range_mm'][1]:.0f}, wall-vent top {L['z_range_mm'][2]:.0f}")
        add(aid, var, "last_O2_share_above_wallvent_top", L["share_of_O2_above_wallvent_top"], "fraction", None, "simulated", src, job, f"t={L['t_s']:.0f} s; the door dish's {L['above_vent_vol_L']:.1f} L above the wall vent's top")
        add(aid, var, "last_O2_max_cell_xyz", L["max_at_mm"][2], "mm (z of max-O2 cell)", None, "simulated", src, job, f"t={L['t_s']:.0f} s; max cell {L['max_ppm']:.0f} ppm at x,y,z = {L['max_at_mm']}")
    add(aid, var, "ppm_end_box", d["box"]["ppm_end"], "ppm", None, "simulated", src, job, f"at t={d['t_end_s']:.0f} s")
for lbl, t1, t100 in LES_ROWS:
    for l, t in ((1000, t1), (100, t100)):
        add("503", lbl, f"t{l}ppm_box", t, "s", LES[f"t{l}"], "simulated", "issue 503 LES", "origin/claude/hifi-orc-503 purge_summary.csv", "LES, d40 box, mesh L1/L2")

# G3: 0-D floor against box gauge pressure (g3_floor.py -> g3_floor.csv in the results dir)
g3 = list(csv.DictReader(open(R / "g3_floor.csv")))
bk = {(r["Q_lpm"], r["gap"]): float(r["box_O2_ppm"]) for r in g3 if float(r["dp_mbar"]) == 5.0}
for r in g3:
    q, gp, dp = r["Q_lpm"], r["gap"], float(r["dp_mbar"]); b0 = bk[(q, gp)]; v = float(r["box_O2_ppm"])
    var = "valve_+5mbar" if dp == 5 else ("vented_0mbar" if dp == 0 else f"suction_{dp:g}mbar")
    note = f"{float(q):g} L/min argon; gap = {gp}; room-air inflow {float(r['inflow_mL_min']):.3g} mL/min; 0-D well mixed, repo gap assumptions (o2_budget.py)"
    add("G3", var, f"O2_floor_exhaust_{float(q):g}lpm_{gp.replace(' ', '_')}", v, "ppm", b0, "model", "0-D slit + permeation model (analysis/cfd/o2_budget.py functions)", "none (0-D)", note)
    bed = 2.0 + 0.1 * (v - 2.0); bed0 = 2.0 + 0.1 * (b0 - 2.0)
    add("G3", var, f"O2_floor_bed_{float(q):g}lpm_{gp.replace(' ', '_')}", bed, "ppm", bed0, "model", "exhaust floor scaled by the leak CFD's 0.1 bed-to-exhaust ratio (results.md R3.5)", "none (0-D)", note + "; bed = argon 2 ppm + 0.1 x (exhaust - 2)")
fn = list(rows[0]); w = csv.DictWriter(open(R / "gas_results.csv", "w", newline=""), fieldnames=fn); w.writeheader(); w.writerows(rows)
print(len(rows), "rows; scale", sc)
