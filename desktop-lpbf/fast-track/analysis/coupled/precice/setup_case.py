#!/usr/bin/env python3
"""Set up a coupled bed case in RUN_DIR (after prep_fluid.sh): CalculiX solid, preCICE and adapter configs.

usage: setup_case.py RUN_DIR --A A [--window 5] [--max-time 1000] [--rho-scale 0.01] [--np N]

A is the absorptance: 0 = idle (no build, no laser), else 0.3 / 0.45 / 0.6 with h_built = 5.5 mm. Laser and
heater powers (whole bed) come from ../out/q1/bed3d_oneway.json, the one-way calibration that holds the control
points at 200 C (fallback: the table below). The solid is bed_ccx.write_precice_solid (../q1_bed), edited:
  - the coupled top faces' F2NU films -> F2 (a ...NU film calls user subroutine film.f, whose stock version in
    ccx_preCICE sets h = 200 W/m^2K and ignores what the adapter writes; plain F2 uses the adapter's values);
  - every *DENSITY x rho-scale and *HEAT TRANSFER, DIRECT with one increment per coupling window, so the
    transient settles to the steady state within the run (heaters and laser stay at full power);
  - *NSET NPROBE (nearest nodes to the substrate top center and the block thermocouple) and *NODE PRINTs.
Fluid: controlDict (endTime = start + max-time, the function objects of cases/controlDict), preciceDict,
run.sh (serial, or decomposePar + mpirun with --np > 1; default from $NP or $SLURM_NTASKS, as in orc/lib.sh).
preCICE: cases/precice-config.xml with the window and max-time set.
"""
import argparse
import json
import os
import pathlib
import re
import shutil
import sys

HERE = pathlib.Path(__file__).resolve().parent
CPL = HERE.parent
FALLBACK = {  # whole-bed powers, W (out/q1/bed3d_oneway.json, 2026-12-12)
    "idle": dict(h_built_mm=0.0, laser_W=0.0, q_plate_W=31.3038, q_block_W=77.1964),
    "A0.3_h5.5": dict(h_built_mm=5.5, laser_W=63.2081, q_plate_W=0.0, q_block_W=46.5532),
    "A0.45_h5.5": dict(h_built_mm=5.5, laser_W=94.8121, q_plate_W=0.0, q_block_W=16.9460),
    "A0.6_h5.5": dict(h_built_mm=5.5, laser_W=126.4162, q_plate_W=0.0, q_block_W=0.0),
}

ap = argparse.ArgumentParser()
ap.add_argument("run")
ap.add_argument("--A", required=True, type=float)
ap.add_argument("--window", type=float, default=5.0, help="fluid iterations (deltaT 1) per coupling window")
ap.add_argument("--max-time", type=float, default=1000.0, help="fluid iterations in the coupled run")
ap.add_argument("--rho-scale", type=float, default=0.01)
ap.add_argument("--np", type=int, default=int(os.environ.get("NP", os.environ.get("SLURM_NTASKS", "1"))))
a = ap.parse_args()
D = pathlib.Path(a.run).resolve()
S, F = D / "solid-calculix", D / "fluid-openfoam"
key = "idle" if a.A == 0 else f"A{a.A:g}_h5.5"
states = FALLBACK
if (CPL / "out/q1/bed3d_oneway.json").exists():
    states = json.load(open(CPL / "out/q1/bed3d_oneway.json"))
P = states[key]
t0s = [d.name for d in F.iterdir() if d.is_dir() and re.fullmatch(r"[0-9.eE+-]+", d.name)]
assert len(t0s) == 1, f"expected one time directory in {F} (run prep_fluid.sh first): {t0s}"
t0 = t0s[0]
t_end = float(t0) + a.max_time

# --- solid ---------------------------------------------------------------------------------------------------
S.mkdir(parents=True, exist_ok=True)
sys.path.insert(0, str(CPL / "q1_bed"))
import bed_ccx as B  # noqa: E402

B.write_precice_solid(str(S), h_built=P["h_built_mm"], laser_W=P["laser_W"], q_plate_W=P["q_plate_W"],
                      q_block_W=P["q_block_W"])
shutil.copy(S / "solid.inp", S / "solid.inp.orig")
lines = (S / "solid.inp.orig").read_text().splitlines()
nodes, sec, out, n_f2nu, n_rho = {}, None, [], 0, 0
inc = f"{a.window:g}, {a.max_time:g}"
for i, l in enumerate(lines):
    if l.startswith("*"):
        sec = l.split(",")[0].strip().upper()
    elif sec == "*NODE":
        c = l.split(",")
        nodes[int(c[0])] = tuple(map(float, c[1:4]))
    if sec == "*FILM" and not l.startswith("*") and ", F2NU," in l:
        l = l.replace(", F2NU,", ", F2,")
        n_f2nu += 1
    if not l.startswith("*") and i > 0 and lines[i - 1].strip().upper() == "*DENSITY":
        l = repr(float(l.split(",")[0]) * a.rho_scale)
        n_rho += 1
    if l.strip().upper() == "*HEAT TRANSFER, STEADY STATE":
        out += ["*HEAT TRANSFER, DIRECT", inc]
        continue
    if out and out[-1] == inc and re.fullmatch(r"\s*[0-9.eE+-]+\s*,\s*[0-9.eE+-]+\s*", l):
        continue  # the old steady step's time line
    if l.strip().upper() == "*NODE FILE":
        l = "*NODE FILE, FREQUENCY=40"
    if l.strip().upper() == "*END STEP":
        out += ["*NODE PRINT, NSET=NPROBE", "NT", "*NODE PRINT, NSET=NBED, FREQUENCY=20", "NT"]
    out.append(l)
assert n_f2nu > 0 and n_rho > 0 and "*HEAT TRANSFER, DIRECT" in out, (n_f2nu, n_rho)
hb = P["h_built_mm"] / 1000.0
probes = {"substrate_top_center": (0.0, 0.0, -hb), "block_TC": (0.060, 0.0, -0.020)}
pn = {k: min(nodes, key=lambda n: sum((x - y) ** 2 for x, y in zip(nodes[n], v))) for k, v in probes.items()}
step_i = next(i for i, l in enumerate(out) if l.upper().startswith("*STEP"))
out[step_i:step_i] = ["*NSET, NSET=NPROBE", ", ".join(str(pn[k]) for k in probes)]
(S / "solid.inp").write_text("\n".join(out) + "\n")
shutil.copy(HERE / "cases/config.yml", S / "config.yml")
(S / "run.sh").write_text("#!/bin/bash\nset -eu\ncd \"$(dirname \"$0\")\"\nexport OMP_NUM_THREADS=1 CCX_NPROC_EQUATION_SOLVER=1\n"
                          "ccx_preCICE -i solid -precice-participant Solid > log.ccx 2>&1\n")

# --- fluid ---------------------------------------------------------------------------------------------------
tmpl = (HERE / "cases/controlDict").read_text()
fo = tmpl[tmpl.index("\nfunctions"):]
cd = (F / "system/controlDict").read_text()
# OpenFOAM writes only when the time index is a multiple of writeInterval (not at endTime by itself), so pick
# an interval near max-time/4 that divides the end time: the final state gets written.
wi = int(max(a.max_time // 4, a.window))
while wi > a.window and (t_end % wi or wi % a.window):
    wi -= 1
if t_end % wi:
    wi = int(max(a.max_time // 4, a.window))
    print(f"warning: end time {t_end:g} is not a multiple of the window; the last fluid write is before it")
for k, v in (("startFrom", "latestTime"), ("endTime", f"{t_end:g}"), ("writeInterval", f"{wi:g}"),
             ("deltaT", "1"), ("writeControl", "timeStep")):
    cd = re.sub(r"\n%s\s+[^;]+;" % k, f"\n{k} {v};", cd)
cd = (cd[:cd.index("\nfunctions")] if "\nfunctions" in cd else cd.rstrip() + "\n") + fo
(F / "system/controlDict").write_text(cd)
shutil.copy(HERE / "cases/preciceDict", F / "system/preciceDict")
if a.np > 1:
    run = f"""#!/bin/bash
set -eu
cd "$(dirname "$0")"
foamDictionary system/decomposeParDict -entry numberOfSubdomains -set {a.np} > /dev/null
foamDictionary system/decomposeParDict -entry method -set scotch > /dev/null
decomposePar -force > log.decomposePar 2>&1
mpirun -np {a.np} buoyantSimpleFoam -parallel > log.buoyantSimpleFoam 2>&1
reconstructPar -latestTime > log.reconstructPar 2>&1
"""
else:
    run = "#!/bin/bash\nset -eu\ncd \"$(dirname \"$0\")\"\nbuoyantSimpleFoam > log.buoyantSimpleFoam 2>&1\n"
(F / "run.sh").write_text(run)

# --- preCICE -------------------------------------------------------------------------------------------------
x = (HERE / "cases/precice-config.xml").read_text()
x = re.sub(r'<time-window-size value="[^"]*" />', f'<time-window-size value="{a.window:g}" />', x)
x = re.sub(r'<max-time value="[^"]*" />', f'<max-time value="{a.max_time:g}" />', x)
(D / "precice-config.xml").write_text(x)

json.dump({"case": key, "A": a.A, **P, "fluid_start_time": float(t0), "fluid_end_time": t_end,
           "probe_nodes": {k: [pn[k], nodes[pn[k]]] for k in probes}, "window": a.window, "max_time": a.max_time,
           "density_scale": a.rho_scale, "F2NU_to_F2": n_f2nu, "fluid_np": a.np},
          open(D / "setup.json", "w"), indent=1)
print(f"{D.name}: {key}, fluid start {t0}, end {t_end:g}, probes {pn}, F2NU->F2 {n_f2nu}, densities x{a.rho_scale:g} ({n_rho}), np {a.np}")
