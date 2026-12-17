#!/usr/bin/env python3
"""How far does each alloy's solidification path move within its composition specification? SIMULATION.

Latin-hypercube samples of each alloy's specification window, each run through the same equilibrium
scan and Scheil calculation as scheil_powders.py (pycalphad + scheil, open MatCalc databases). One JSON
file per sample, so a Slurm array (../orc/spec_window.slurm) can write in parallel; `combine` gathers
them into one CSV. Lot chemistry has not been measured, so this bounds how much a lot-to-lot change in
composition could move the phase sequence, next to the size effect in figure B.

    python spec_window_scheil.py run --alloy nab --n 24 --start 0 --stop 24 --workers 4 --out ../data/spec_window
    python spec_window_scheil.py combine --out ../data/spec_window
    python spec_window_scheil.py oat --alloy nab --steps 5 --workers 4   # one element at a time around the lot

`oat` holds every element at the alloy's `nominal` composition (for NAB, the EDS composition of lot k7m2q9)
and moves one element at a time across its window, so it shows which element moves the result near the lot.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import platform
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import scheil_powders as sp  # noqa: E402

# Specification windows, wt %. Limits written "max" in the standards are sampled from zero.
# Elements the open databases can carry and that matter most are kept; minor ones (Cu, Mn, Cr, Zn, Ti in the
# Al alloys; Si, Zn, Sn, Pb in NAB) are left out and named in the README.
SPECS = {
    "al4047": dict(db="mc_al", dep="AL", label="Al 4047 (AA 4047)", window={"SI": (11.0, 13.0), "FE": (0.0, 0.8), "MG": (0.0, 0.10)},
                   nominal={"SI": 12.0}),
    "al6063": dict(db="mc_al", dep="AL", label="Al 6063 (AA 6063)", window={"SI": (0.20, 0.60), "MG": (0.45, 0.90), "FE": (0.0, 0.35)},
                   nominal={"SI": 0.4, "MG": 0.675, "FE": 0.2}),
    "nab": dict(db="mc_ni", dep="CU", label="NAB C63000", window={"AL": (9.0, 11.0), "NI": (4.0, 5.5), "FE": (2.0, 4.0), "MN": (0.0, 1.5)},
                nominal={"AL": 9.2, "NI": 5.33, "FE": 3.42, "MN": 0.14}),
}
SEED = 456


def samples(alloy: str, n: int) -> list[dict]:
    from scipy.stats import qmc
    spec = SPECS[alloy]
    els = sorted(spec["window"])
    u = qmc.LatinHypercube(d=len(els), seed=SEED).random(n)
    lo = np.array([spec["window"][e][0] for e in els])
    hi = np.array([spec["window"][e][1] for e in els])
    pts = lo + u * (hi - lo)
    return [{e: float(round(v, 4)) for e, v in zip(els, p)} for p in pts]


def oat_jobs(alloy: str, steps: int, out: str) -> list[tuple]:
    """One element at a time across its window, the others at the alloy's nominal composition."""
    spec = SPECS[alloy]
    jobs = []
    for el in sorted(spec["window"]):
        lo, hi = spec["window"][el]
        for val in np.linspace(lo, hi, steps):
            wt = {e: spec["nominal"].get(e, 0.0) for e in spec["window"]}
            wt[el] = float(round(val, 4))
            jobs.append((alloy, len(jobs), wt, out, el))
    return jobs


def scheil_checked(db, comps, phases, x, dep, start_K):
    """sp.scheil, plus a solute mass balance: sum over steps of (phase amount x its composition) against the
    alloy. The binary Al-Si case balances exactly; near-eutectic Al-Si with Fe and Mg lost ~17 % of its Si in
    a check on 2026-12-15, so every row carries the errors and a flag: balance_ok when every solute above
    0.5 at. % balances within 5 % (NAB and 6063 do; 4047 with Fe and Mg misses Si by 36-70 %)."""
    from pycalphad import variables as v
    from scheil import simulate_scheil_solidification
    comp = {v.X(e): x[e] for e in sorted(x) if e != dep}
    res = simulate_scheil_solidification(db, comps, phases, comp, start_K, step_temperature=1.0)
    df = pd.DataFrame({"T_C": np.array(res.temperatures) - 273.15, "fraction_solid": np.array(res.fraction_solid)})
    for ph, cum in res.cum_phase_amounts.items():
        if np.max(cum) > 1e-6:
            df["cum_" + sp.phase_label(ph, {"CU": 1.0} if dep == "CU" and ph != "LIQUID" else {})] = np.array(cum)
    bal = {}
    for e in sorted(x):
        tot = 0.0
        for ph, amts in res.phase_amounts.items():
            if ph == res.liquid_phase_name or ph not in res.phase_compositions:
                continue
            amt = np.array(amts, dtype=float)
            xs = np.array(res.phase_compositions[ph].get(e, [np.nan] * len(amt)), dtype=float)
            m = min(len(amt), len(xs))
            tot += float(np.nansum(amt[:m] * np.nan_to_num(xs[:m])))
        bal[e] = round(100.0 * (tot - x[e]) / x[e], 2)
    return df, bool(res.converged), bal


def one(args) -> dict:
    alloy, i, wt, out = args
    t0 = time.time()
    spec = SPECS[alloy]
    db = sp.load_db(spec["db"])
    a = dict(key=f"{alloy}_{i:04d}", db=spec["db"], dep=spec["dep"], wt={k: v for k, v in wt.items() if v > 0})
    comps, phases, x, _ = sp.setup(db, a)
    if spec["db"] == "mc_al":
        T_hi, T_lo = 700.0 + 273.15, 450.0 + 273.15
    else:
        T_hi, T_lo = 1200.0 + 273.15, 550.0 + 273.15
    eqf = sp.eq_scan(db, comps, phases, x, spec["dep"], np.arange(T_hi, T_lo - 1e-9, -2.0))
    liq = eqf["liquid"].to_numpy() if "liquid" in eqf else np.zeros(len(eqf))
    i_liq = int(np.argmax(liq < 1 - 1e-4))
    eq_liq = float(eqf["T_C"].iloc[i_liq - 1]) if i_liq > 0 else float("nan")
    eq_sol = float(eqf["T_C"].iloc[int(np.argmax(liq < 1e-4))]) if (liq < 1e-4).any() else float("nan")
    row = dict(alloy=alloy, sample=i, **{f"wt_{k}": v for k, v in wt.items()}, eq_liquidus_C=eq_liq, eq_solidus_C=eq_sol)
    low = eqf.iloc[-1]
    for c in eqf.columns:
        if c not in ("T_C", "liquid"):
            row[f"eq_{low['T_C']:.0f}C_{c}"] = float(low[c])
    try:
        sch, conv, bal = scheil_checked(db, comps, phases, x, spec["dep"], eq_liq + 273.15 + 5.0)
        row.update({f"balance_err_pct_{e}": v for e, v in bal.items()})
        row["balance_ok"] = bool(all(abs(v) < 5.0 for e, v in bal.items() if x[e] > 0.005))
        Tz, fs = sch["T_C"].to_numpy(), sch["fraction_solid"].to_numpy()
        first = float(Tz[np.argmax(fs > 1e-4)])
        row.update(scheil_first_solid_C=first, scheil_terminal_C=float(Tz[-1]), scheil_range_K=first - float(Tz[-1]),
                   scheil_converged=bool(conv))
        for f in (0.5, 0.9, 0.99):
            row[f"scheil_T_fs{int(f * 100):02d}_C"] = float(np.interp(f, fs, Tz)) if fs[-1] >= f else float("nan")
        for c in sch.columns:
            if c.startswith("cum_"):
                row[f"scheil_{c[4:]}"] = float(sch[c].iloc[-1])
    except Exception as exc:  # keep the sample; record why Scheil failed
        row["scheil_error"] = repr(exc)[:300]
    row["wall_s"] = round(time.time() - t0, 2)
    path = Path(out) / f"{alloy}_{i:04d}.json"
    path.write_text(json.dumps(row))
    return row


def sha256(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def provenance(out: Path, alloy: str, start: int, stop: int, n: int, t_start: float):
    import importlib.metadata as md
    files = sorted(out.glob(f"{alloy}_*.json"))
    files = [f for f in files if start <= int(f.stem.split("_")[-1]) < stop]
    rec = dict(job_id=os.environ.get("SLURM_ARRAY_JOB_ID", os.environ.get("SLURM_JOB_ID", "local")),
               array_task=os.environ.get("SLURM_ARRAY_TASK_ID"), node_type=platform.processor() or platform.machine(),
               utc_start=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(t_start)), utc_end=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
               commit=os.popen(f"git -C {HERE} rev-parse HEAD 2>/dev/null").read().strip(),
               worktree_dirty=bool(os.popen(f"git -C {HERE} status --porcelain -- . 2>/dev/null").read().strip()),
               command=" ".join(sys.argv),
               alloy=alloy, n=n, start=start, stop=stop, seed=SEED, python=platform.python_version(),
               packages={p: md.version(p) for p in ("pycalphad", "scheil", "numpy", "scipy", "pandas")},
               inputs=[dict(file=str(sp.get_tdb(SPECS[alloy]["db"]).name), sha256=sha256(sp.get_tdb(SPECS[alloy]["db"])))],
               outputs=[dict(file=f.name, bytes=f.stat().st_size, sha256=sha256(f)) for f in files])
    (out / f"PROVENANCE_{alloy}_{start:04d}-{stop:04d}.json").write_text(json.dumps(rec, indent=1))


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("mode", choices=["run", "combine", "oat"])
    ap.add_argument("--alloy", choices=sorted(SPECS))
    ap.add_argument("--n", type=int, default=24, help="samples in the Latin hypercube for this alloy")
    ap.add_argument("--start", type=int, default=0)
    ap.add_argument("--stop", type=int, default=None)
    ap.add_argument("--workers", type=int, default=1)
    ap.add_argument("--steps", type=int, default=5, help="points per element in `oat` mode")
    ap.add_argument("--out", default=str(HERE.parent / "data" / "spec_window"))
    a = ap.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    if a.mode == "combine":
        rows = [json.loads(p.read_text()) for p in sorted(out.glob("*_[0-9][0-9][0-9][0-9].json"))]
        df = pd.DataFrame(rows).sort_values(["alloy", "sample"])
        df.to_csv(out / "spec_window_scheil.csv", index=False, float_format="%.5g")
        print(df.groupby("alloy")[["scheil_range_K", "eq_liquidus_C", "wall_s"]].describe().round(1).to_string())
        return 0
    t0 = time.time()
    if a.mode == "oat":
        sub = out / "oat"
        sub.mkdir(parents=True, exist_ok=True)
        jobs = oat_jobs(a.alloy, a.steps, str(sub))
        with ProcessPoolExecutor(max(1, a.workers)) as ex:
            rows = list(ex.map(one, [j[:4] for j in jobs]))
        for j, r in zip(jobs, rows):
            r["varied"] = j[4]
        df = pd.DataFrame(rows)
        df.to_csv(out / f"oat_{a.alloy}.csv", index=False, float_format="%.5g")
        provenance(sub, a.alloy, 0, len(jobs), len(jobs), t0)
        cols = ["varied"] + [f"wt_{e}" for e in sorted(SPECS[a.alloy]["window"])] + [c for c in df if c.startswith("scheil_") and "_C" not in c]
        print(df[cols].round(3).to_string())
        return 0
    stop = a.n if a.stop is None else min(a.stop, a.n)
    jobs = [(a.alloy, i, wt, str(out)) for i, wt in enumerate(samples(a.alloy, a.n)) if a.start <= i < stop]
    if a.workers > 1:
        with ProcessPoolExecutor(a.workers) as ex:
            for r in ex.map(one, jobs):
                print(r["sample"], r.get("scheil_range_K"), r["wall_s"], flush=True)
    else:
        for j in jobs:
            r = one(j)
            print(r["sample"], r.get("scheil_range_K"), r["wall_s"], flush=True)
    provenance(out, a.alloy, a.start, stop, a.n, t0)
    return 0


if __name__ == "__main__":
    sys.exit(main())
