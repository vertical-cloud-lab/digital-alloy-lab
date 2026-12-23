"""Powder-resolved melt pools (laserbeamFoam) against the repo's Eagar-Tsai model at the same points (issue 503).

For each case in meltpool_summary.csv (post_meltpool.py), at the same power at the bed, speed, spot and 200 C plate:

- Eagar-Tsai width, depth and length at the repo's A = 0.20 (200w-induction/models/alloys.py A_POWDER, fitted to
  15 published AlSi10Mg tracks), with King's normalized enthalpy and the keyhole number Ke at that A;
- Eagar-Tsai at the absorbed share laserbeamFoam computed (A_sim, from its ray tracing);
- A_fit: the A at which Eagar-Tsai gives laserbeamFoam's width, i.e. the effective A the analytic windows would
  need to agree with the powder-resolved pool.

    python compare_et.py out/meltpool_summary.csv --out out/      # et_compare.csv (+ json)
"""
from __future__ import annotations

import argparse
import csv
import json
import math
import pathlib
import sys

from scipy.optimize import brentq

HERE = pathlib.Path(__file__).resolve().parent
DL = HERE.parents[2]                                  # desktop-lpbf/
sys.path.insert(0, str(DL / "200w-induction" / "models"))
import alloys as al  # noqa: E402

mp = al.mp
NAMES = {"AlSi10Mg": "AlSi10Mg", "6061": "6061", "7075": "7075", "2024": "2024",
         "AlMg5083": "Al-Mg (5083, for Al-Mg-Sc-Zr)", "1100": "1100 (pure Al)",
         "AlCe": "Al-Ce (Al-10Ce, estimate)", "AlFe": "Al-Fe (Al-2Fe, estimate)"}


def num(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("summary")
    ap.add_argument("--out", default=str(HERE / "out"))
    ap.add_argument("--T0", type=float, default=200.0, help="plate temperature, C (the cases' T0 = 473.15 K)")
    a = ap.parse_args()
    rows = list(csv.DictReader(open(a.summary)))
    out = []
    for r in rows:
        if r.get("error") or r.get("alloy") not in NAMES:
            continue
        mat = al.ALLOYS[NAMES[r["alloy"]]]
        P, v, w0 = float(r["P_bed_W"]), float(r["v_m_s"]), float(r["spot_um"]) * 0.5e-6
        e = dict(case=r["case"], alloy=r["alloy"], P_bed_W=P, v_m_s=v, spot_um=float(r["spot_um"]), dx_um=num(r.get("dx_um")),
                 done=r.get("done"), t_sim_ms=num(r.get("t_sim_ms")), xsec_used=r.get("xsec_used") or "",
                 W_sim=num(r.get("width_um")), D_sim=num(r.get("depth_below_sub_um")), A_sim=num(r.get("A_sim")),
                 keyhole_sim_um=num(r.get("keyhole_depth_um")), continuity=num(r.get("continuity")),
                 pores_mid=num(r.get("pore_cells_mid")))
        t = mp.track(mat, P, v, al.A_POWDER, a.T0, w0)
        e.update(W_ET=t["W_um"], D_ET=t["D_um"], L_ET=t["L_um"], T_peak_ET=t["T_peak_C"],
                 NH=float(mp.king_enthalpy(mat, P, v, al.A_POWDER, w0)),
                 Ke=float(mp.keyhole_number(mat, P, v, al.A_POWDER, a.T0, w0)))
        if e["A_sim"]:
            ts = mp.track(mat, P, v, e["A_sim"], a.T0, w0)
            e.update(W_ET_Asim=ts["W_um"], D_ET_Asim=ts["D_um"],
                     NH_Asim=float(mp.king_enthalpy(mat, P, v, e["A_sim"], w0)))
        if e["W_sim"]:
            f = lambda A: mp.track(mat, P, v, A, a.T0, w0)["W_um"] - e["W_sim"]
            try:
                e["A_fit"] = brentq(f, 0.02, 0.95, xtol=1e-3) if f(0.02) < 0 < f(0.95) else None
            except ValueError:
                e["A_fit"] = None
            e["W_ratio"] = e["W_sim"] / e["W_ET"] if e["W_ET"] else None
            e["D_ratio"] = e["D_sim"] / e["D_ET"] if e["D_ET"] and e["D_sim"] is not None else None
        out.append(e)
    o = pathlib.Path(a.out)
    o.mkdir(parents=True, exist_ok=True)
    keys = []
    for e in out:
        keys += [k for k in e if k not in keys]

    def fmt(x):
        return "" if x is None else (f"{x:.4g}" if isinstance(x, float) else str(x))
    with open(o / "et_compare.csv", "w") as fh:
        fh.write(",".join(keys) + "\n")
        for e in out:
            fh.write(",".join(fmt(e.get(k)) for k in keys) + "\n")
    (o / "et_compare.json").write_text(json.dumps(out, indent=1) + "\n")
    print(f"{len(out)} cases -> {o / 'et_compare.csv'}")


if __name__ == "__main__":
    main()
