#!/usr/bin/env python3
"""Post-process a coupled bed case: RUN_DIR/result.json and RUN_DIR/interface.csv (last window).

usage: post_case.py RUN_DIR WALL_S        (WALL_S 0: read it from RUN_DIR/run_coupled.json)

Reads the solid's solid.dat (NODE PRINTs of NPROBE and NBED), its last preCICE export of Solid-Faces, and the
fluid's postProcessing (bedQ, bedT, outletT, outletTm). Interface heat is reported twice, whole bed (2 x the
half model), positive from the bed into the gas: the fluid's wallHeatFlux integral over `bed`, and the solid's
film integral h_fluid (T_face - T_sink_fluid) over Sbed. The stop test is the change over the last 50 windows:
interface heat < 0.05 W and both probes < 0.05 K.
"""
import csv
import glob
import json
import os
import pathlib
import re
import sys

D = pathlib.Path(sys.argv[1]).resolve()
wall = float(sys.argv[2])
if wall == 0 and (D / "run_coupled.json").exists():
    wall = json.load(open(D / "run_coupled.json"))["wall_s"]
S, F = D / "solid-calculix", D / "fluid-openfoam"
setup = json.load(open(D / "setup.json"))
K = 273.15
window = float(setup.get("window", 5.0))

nodes, elems, sbed, sec = {}, {}, [], None
for l in open(S / "solid.inp"):
    l = l.strip()
    if l.startswith("*"):
        u = l.upper()
        sec = u.split(",")[0]
        if sec == "*SURFACE":
            sec = "SBED" if "NAME=SBED" in u else "SX"
        continue
    if sec == "*NODE":
        c = l.split(",")
        nodes[int(c[0])] = tuple(map(float, c[1:4]))
    elif sec == "*ELEMENT":
        c = [int(x) for x in l.split(",") if x.strip()]
        elems[c[0]] = c[1:]
    elif sec == "SBED":
        c = l.split(",")
        assert c[1].strip() == "S2"
        sbed.append(int(c[0]))

dat = open(S / "solid.dat").read()


def blocks(setname):
    out = []
    for m in re.finditer(r"temperatures for set %s and time\s+(\S+)\s*\n\s*\n((?:\s+\d+\s+\S+\n)+)" % setname, dat):
        out.append((float(m.group(1)), {int(r.split()[0]): float(r.split()[1]) for r in m.group(2).strip().splitlines()}))
    return out


probe_hist = blocks("NPROBE")
bed_last_t, Tn = blocks("NBED")[-1]

ex = sorted(glob.glob(str(D / "precice-exports/Solid-Faces-Solid.dt*.csv")), key=lambda p: int(re.search(r"dt(\d+)", p).group(1)))[-1]
rows = list(csv.DictReader(open(ex), delimiter=";"))
faces, Qs, A_tot, TA = [], 0.0, 0.0, 0.0
for e in sbed:
    fn = elems[e][4:8]                       # C3D8 face S2 = nodes 5-8 (the +z face)
    xy = [nodes[n][:2] for n in fn]
    A = 0.5 * abs(sum(xy[i][0] * xy[(i + 1) % 4][1] - xy[(i + 1) % 4][0] * xy[i][1] for i in range(4)))
    xc, yc = sum(p[0] for p in xy) / 4, sum(p[1] for p in xy) / 4
    Tf = sum(Tn[n] for n in fn) / 4
    r = min(rows, key=lambda r: (float(r["PosX"]) - xc) ** 2 + (float(r["PosY"]) - yc) ** 2)
    q_gas = float(r["Heat-Transfer-Coefficient-Fluid"]) * (Tf - float(r["Sink-Temperature-Fluid"]))
    faces.append((xc, yc, Tf - K, q_gas))
    Qs += q_gas * A
    A_tot += A
    TA += Tf * A


def series(name):
    vals = {}
    for p in sorted(glob.glob(str(F / f"postProcessing/{name}/*/surfaceFieldValue.dat")), key=lambda p: float(p.split("/")[-2])):
        for l in open(p):
            if l.startswith("#") or not l.strip():
                continue
            c = l.split()
            vals[float(c[0])] = float(c[1])      # a repeated time (implicit coupling) keeps the last value
    return sorted(vals.items())


bedQ, outT, outTm, bedT = series("bedQ"), series("outletT"), series("outletTm"), series("bedT")
t0 = setup.get("fluid_start_time")
if t0 is None:   # older setup.json: the first postProcessing start time
    t0 = min(float(p.split("/")[-1]) for p in glob.glob(str(F / "postProcessing/bedQ/*")))
t0 = float(t0)
t_end = bedQ[-1][0]
n_win = int(round((t_end - t0) / window))
span = min(50, n_win) * window


def at(ser, t):
    return min(ser, key=lambda v: abs(v[0] - t))[1]


def interp(node, t):   # probe T at solid time t, linear between NODE PRINT samples
    h = [(tt, b[node]) for tt, b in probe_hist]
    for (t1, v1), (t2, v2) in zip(h, h[1:]):
        if t1 <= t <= t2:
            return v1 + (v2 - v1) * (t - t1) / (t2 - t1)
    return h[0][1]


pr_end_t, pr_end = probe_hist[-1]
pn = setup["probe_nodes"]
dQ = 2 * abs(at(bedQ, t_end) - at(bedQ, t_end - span))
dT = {k: round(abs(pr_end[pn[k][0]] - interp(pn[k][0], pr_end_t - span)), 4) for k in pn}
iters = None
itlog = D / "fluid-openfoam/precice-Fluid-iterations.log"
if itlog.exists():
    iters = [int(l.split()[2]) for l in itlog.read_text().splitlines()[1:] if l.strip()]
res = {
    "case": setup.get("case"), "inputs": {k: setup.get(k) for k in ("A", "h_built_mm", "h_built", "laser_W", "q_plate_W", "q_block_W") if k in setup},
    "coupling": "preCICE 3.5.0 Robin-Robin (Sink-Temperature + Heat-Transfer-Coefficient both ways), nearest-neighbor mapping; "
                f"window = {window:g} buoyantSimpleFoam iterations (deltaT 1) = one CalculiX *HEAT TRANSFER, DIRECT increment, "
                f"densities x{setup.get('density_scale', 0.01):g}; scheme in precice-config.xml",
    "interface_heat_W": {"fluid_side_wallHeatFlux": round(2 * bedQ[-1][1], 3), "solid_side_film": round(2 * Qs, 3),
                         "sign": "positive = heat from the bed top into the gas; whole bed = 2 x half model"},
    "interface_T_C": {"area_mean_solid": round(TA / A_tot - K, 3), "max_solid_node": round(max(Tn.values()) - K, 3),
                      "area_mean_fluid_face": round(bedT[-1][1] - K, 3), "solid_time_s": bed_last_t},
    "solid_probe_T_C": {k: {"T": round(pr_end[pn[k][0]] - K, 3), "node": pn[k][0], "xyz_m": pn[k][1]} for k in pn},
    "fluid_outlet_T_C": {"area_mean": round(outT[-1][1] - K, 3), "mass_flow_weighted_mean": round(outTm[-1][1] - K, 3)},
    "convergence": {"windows_compared": int(span / window), "interface_heat_change_W": round(dQ, 4), "probe_change_K": dT,
                    "converged_by_criterion": bool(dQ < 0.05 and max(dT.values()) < 0.05),
                    "probe_history_C": {k: [[t, round(b[pn[k][0]] - K, 3)] for t, b in probe_hist] for k in pn}},
    "windows": n_win, "coupling_iterations_per_window": iters if iters is not None else 1,
    "fluid_iterations_net": int(t_end - t0), "wall_time_s": wall, "last_export": os.path.basename(ex),
}
for cand in (pathlib.Path(__file__).resolve().parent.parent / "out/q1/bed3d_oneway.json",):
    if cand.exists() and setup.get("case") in json.load(open(cand)):
        o = json.load(open(cand))[setup["case"]]
        res["one_way"] = {"Q_gas_top_W": round(o["Q_gas_top_W"], 3), "T_sub_C": round(o["T_sub_C"], 3), "T_blockTC_C": round(o["T_blockTC_C"], 3)}
json.dump(res, open(D / "result.json", "w"), indent=1)
with open(D / "interface.csv", "w") as f:
    f.write("x_m,y_m,T_C,q_W_per_m2_bed_to_gas\n")
    for xc, yc, T, q in faces:
        f.write(f"{xc:.6f},{yc:.6f},{T:.4f},{q:.3f}\n")
print(json.dumps({k: res[k] for k in ("interface_heat_W", "interface_T_C", "solid_probe_T_C", "fluid_outlet_T_C")}))
print("change over last", res["convergence"]["windows_compared"], "windows:", round(dQ, 4), "W", dT, "converged:", res["convergence"]["converged_by_criterion"])
