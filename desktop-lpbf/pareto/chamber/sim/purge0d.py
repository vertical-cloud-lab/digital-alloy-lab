"""Purge time and argon per chamber option: a 0-D model calibrated on the repo's purge CFD (issue #387, 2026-12-12).

Basis. A well-mixed volume V flushed at Q reaches concentration x after t = (V / Q) ln(x0 / x) (perfect mixing). The
repo's buoyant OpenFOAM purges on CAD v2 (desktop-lpbf/fast-track/analysis/out/cfd/cfd.json, 'purge'), 20 L/min of
argon in through a diffuser low on one wall and out through a vent at the top, reach 1000 ppm (box average) in:
  - the Saginaw box, 23.88 L: 3.08 min against 6.38 min for perfect mixing  -> k = 0.483;
  - the 12 in. cube, 22.22 L: 2.11 min against 5.94 min                     -> k = 0.356.
Argon (denser than air) fills from the floor and pushes the air out of the top, so a low-in/high-out purge takes k
times the perfect-mixing time. The same CFD with the jet blowing straight into the collector (scalar-A) took 33.2 min,
k = 5.35: badly placed ports are far worse than mixing. This model uses
  - expected: k = 0.48 (the box) for compact chambers with a low diffuser and a high vent;
  - low:      k = 0.36 (the cube);
  - high:     k = 1.0 (perfect mixing), and 2.0 for chambers with obstructions or dead legs that the CFD didn't cover
              (gloves in a glovebox, T-slot channels), as estimates.
Times to 100 ppm use the same k. Argon used = Q * t at the purge flow.

Pump-purge (vacuum chambers): the repo's o2_budget.py (0-D) found two cycles to 1 mbar give the argon's own ~2 ppm in
5.0 min with ~45 L of argon for the 22 L cube, with the McMaster 4396K21 pump (3 cfm). Scaled here by volume (pump-down
time ~ V / S at constant S; backfill at 33 L/min), labeled estimate.

Leak floor. With the lid seated and the chamber at +5-10 mbar behind a check valve, o2_budget.py's box budget (1.28 m of
poured gasket, FKM O-rings in the glands) gives 2-6 ppm at 27 L/min. Permeation and back-diffusion scale with the seal
length, so this model scales that floor by seal length / 1.28 m at the same flow (estimate).

Run:  /tmp/venv/bin/python desktop-lpbf/pareto/chamber/sim/purge0d.py
Reads sim/purge_inputs.json (one entry per option: gas volume, seal length, purge flow, port arrangement) and writes
out/purge0d.json and out/purge0d.md.
"""
from __future__ import annotations

import json
import math
import pathlib

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE.parent / "out"
REPO = HERE.parents[3]
CFD = REPO / "desktop-lpbf/fast-track/analysis/out/cfd/cfd.json"
X0 = 209500.0     # ppm O2 in air
ARGON_O2 = 2.0    # ppm, grade 5.0 maximum (o2_budget.py ARGON)


def calibration():
    d = json.loads(CFD.read_text())["purge"]
    out = {}
    for key, lab in (("v2-buoyant-LH", "box"), ("v2-ft1v-buoyant-LH", "cube"), ("scalar-A", "box, nozzle into collector")):
        v = d[key]
        t = v["t_1000ppm_min"]["box"]
        ideal = v["t_1000ppm_min"]["well_mixed_ideal"]
        out[lab] = dict(case=key, gas_L=v["gas_L"], q_L_min=v["q_total_L_min"], t1000_box_min=t, t1000_ideal_min=ideal, k=t / ideal)
    return out


def t_purge(V, Q, x, k):
    return k * V / Q * math.log(X0 / x)


def pump_purge(V):
    """Scaled from o2_budget.py's 22.22 L cube: 5.0 min and 45 L of argon for two cycles to 1 mbar (estimate)."""
    return dict(t_min=5.0 * V / 22.22, argon_L=45.0 * V / 22.22, ppm=ARGON_O2)


def leak_floor(seal_m, q_L_min=27.0):
    lo, hi = 2.0, 6.0     # ppm at 27 L/min for the box's 1.28 m seal (o2_budget.py, results.md R3)
    f = seal_m / 1.282 * 27.0 / q_L_min
    return (ARGON_O2 + (lo - ARGON_O2) * f, ARGON_O2 + (hi - ARGON_O2) * f)


def main():
    cal = calibration()
    k_exp, k_lo = cal["box"]["k"], cal["cube"]["k"]
    inputs = json.loads((HERE / "purge_inputs.json").read_text())
    R = dict(calibration=cal, k=dict(low=k_lo, expected=k_exp, high_mixing=1.0, high_obstructed=2.0), options={})
    for o in inputs:
        V, Q = o["gas_L"], o.get("q_L_min", 20.0)
        k_hi = 2.0 if o.get("obstructed") else 1.0
        ke = cal[o["k_from_cfd"]]["k"] if o.get("k_from_cfd") else k_exp     # an option the CFD itself ran keeps its own k
        r = dict(label=o.get("label", o["id"]), gas_L=V, q_L_min=Q, ports=o.get("ports", "low diffuser, high vent"),
                 t1000_min=dict(low=t_purge(V, Q, 1000, k_lo), expected=t_purge(V, Q, 1000, ke), high=t_purge(V, Q, 1000, k_hi)),
                 t100_min=dict(low=t_purge(V, Q, 100, k_lo), expected=t_purge(V, Q, 100, ke), high=t_purge(V, Q, 100, k_hi)),
                 seal_m=o.get("seal_m"), seal_kind=o.get("seal_kind", "sponge"), note=o.get("note", ""),
                 status="simulated (the repo's CFD, this geometry)" if o.get("k_from_cfd") else "estimate (0-D, CFD-calibrated)")
        r["argon_L_to_1000"] = {k_: v_ * Q for k_, v_ in r["t1000_min"].items()}
        if o.get("seal_m") and r["seal_kind"] == "sponge":
            r["leak_floor_ppm_27Lmin"] = leak_floor(o["seal_m"])
        elif r["seal_kind"] == "oring":
            r["leak_floor_ppm_27Lmin"] = (2.0, 2.0)     # o2_budget.json cube_floor: 2.006 ppm with 27 L/min (FKM O-rings)
        if o.get("pump_purge"):
            r["pump_purge"] = pump_purge(V)
        R["options"][o["id"]] = r
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "purge0d.json").write_text(json.dumps(R, indent=1))
    L = ["# Purge time and argon per option (0-D, calibrated on the repo's purge CFD)", "",
         "Written by [`../sim/purge0d.py`](../sim/purge0d.py). Status: **estimate** (a 0-D model; its two constants come from "
         "the repo's buoyant purge CFD: "
         f"k = {k_exp:.3f} for the Saginaw box, {k_lo:.3f} for the 12 in. cube, against perfect mixing k = 1).", "",
         "| Option | Gas volume (L) | Purge flow (L/min) | Ports | To 1000 ppm, min (low / expected / high) | To 100 ppm, min (expected) | Argon to 1000 ppm, L (expected) | Leak floor at 27 L/min, ppm | Pump-purge (2 cycles to 1 mbar) |",
         "|---|---:|---:|---|---|---:|---:|---|---|"]
    for k, r in R["options"].items():
        t = r["t1000_min"]
        fl = r.get("leak_floor_ppm_27Lmin")
        pp = r.get("pump_purge")
        L.append(f"| `{k}`: {r['label']} | {r['gas_L']:.0f} | {r['q_L_min']:.0f} | {r['ports']} | {t['low']:.1f} / **{t['expected']:.1f}** / {t['high']:.1f} | "
                 f"{r['t100_min']['expected']:.1f} | {r['argon_L_to_1000']['expected']:.0f} | "
                 f"{'' if not fl else f'{fl[0]:.0f}-{fl[1]:.0f}'} | {'' if not pp else f'{pp[0] if False else pp['t_min']:.1f} min, {pp['argon_L']:.0f} L, ~{pp['ppm']:.0f} ppm'} |")
    L += ["", "Calibration (box average, 20 L/min, from cfd.json):", ""]
    for lab, c in cal.items():
        L.append(f"- {lab} (`{c['case']}`, {c['gas_L']:.2f} L): {c['t1000_box_min']:.2f} min to 1000 ppm against {c['t1000_ideal_min']:.2f} min "
                 f"for perfect mixing, k = {c['k']:.3f}")
    (OUT / "purge0d.md").write_text("\n".join(L) + "\n")
    for k, r in R["options"].items():
        print(k, f"{r['t1000_min']['expected']:.1f} min to 1000 ppm, {r['argon_L_to_1000']['expected']:.0f} L")


if __name__ == "__main__":
    main()
