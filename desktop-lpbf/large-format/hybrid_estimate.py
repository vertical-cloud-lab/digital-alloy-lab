"""Hybrid LPBF seed + LP-DED extension for the channel-wall nozzle (ENABLE.01.27A's split), as an estimate.

ENABLE.01.27A asks for "LPBF seed parts with LPDED extensions". For the nozzle archetype of timing_model.py
(built big end down: exit diameter D at z = 0, 0.4 D at the top, height D), the seed is the narrow end, where the
channels are finest, cut where the nozzle's diameter equals the largest seed an LPBF machine can hold. LP-DED
then adds the wide end onto the seed. A bigger LPBF machine moves the cut down and leaves less to DED.

Times:
- seed: timing_model.build() on the truncated nozzle, on the 8-head gantry (gantry8) and on a fixed array sized to
  the seed (array), so seeds are scheduled layer by layer like every other part in the model;
- extension: timing_model.ded_time() at the thick-wall LP-DED rate of ded.csv (80 cm3/h a head), and again at the
  "under 16 cm3/h for fine channel walls" that NASA measured (same source row in ded.csv); 1 and 2 heads;
- changeover: clearing powder, moving the seed and registering it for DED, 8 h (estimate).

Writes out/hybrid/hybrid.md and hybrid.json.
"""
import json
import math
from pathlib import Path

import timing_model as tm

HERE = Path(__file__).resolve().parent
OUT = HERE / "out" / "hybrid"
CHANGEOVER_H = 8.0          # estimate: powder out, seed to the DED station, fiducials found again
DED_FINE_CM3_H = 16.0       # ded.csv source: NASA LP-DED "under 16 cm3/h for fine channel walls"


class NozzleSlice(tm.Part):
    """The part of a nozzle archetype between heights z0 and z1 (mm), rebased so z starts at 0."""

    def __init__(self, D, z0, z1):
        super().__init__("nozzle", D)
        self.full = tm.Part("nozzle", D)
        self.z0, self.h = z0, z1 - z0
        r_max = self.full.radii(z0)[0]
        self.bx = self.by = 2 * r_max

    def radii(self, z):
        return self.full.radii(z + self.z0)


def cut_height(D, seed_d):
    """Height where the nozzle's outer diameter falls to seed_d (the seed is everything above it)."""
    # outer radius = D/2 - 0.3 D z / D  ->  z = (D/2 - seed_d/2) / 0.3
    return max(0.0, min(D, (D / 2 - seed_d / 2) / 0.3))


def main():
    V, _ = tm.read_kv(HERE / "timing_inputs.csv")
    machines = {m["id"]: m for m in tm.read_machines(HERE / "machines.csv")}
    ded = {r["id"]: r for r in tm.read_machines(HERE / "ded.csv")}["lpded"]
    mat, nz = "in", 16
    rows = []
    for D, seeds in ((1000, [600, 1000]), (2000, [600, 1000, 1400, 2000])):
        full = tm.Part("nozzle", D)
        v_full = full.solid_volume_mm3() / 1e3
        for seed_d in seeds:
            if seed_d <= 0.4 * D:  # narrower than the nozzle's top: no seed of this nozzle fits
                continue
            zc = cut_height(D, seed_d)
            seed = NozzleSlice(D, zc, D)
            ext = NozzleSlice(D, 0.0, zc) if zc > 1 else None
            v_seed = seed.solid_volume_mm3() / 1e3
            pix = max(4.0, seed.bx / 160)
            row = {"D_mm": D, "seed_d_mm": seed_d, "cut_z_mm": round(zc), "seed_h_mm": round(seed.h),
                   "seed_cm3": round(v_seed), "ext_cm3": round(v_full - v_seed), "seed_share": round(v_seed / v_full, 3)}
            for mid in ("gantry8", "array"):
                r = tm.build(seed, mat, machines[mid], V, nz, pix)
                row[f"seed_h_{mid}"] = round(r["hours"], 1)
                row[f"seed_lasers_{mid}"] = int(r["n_lasers"])
            if ext is not None:
                d80 = tm.ded_time(ext, mat, ded, V)["hours"]
                d16 = d80 * float(ded["rate_cm3_h"]) / DED_FINE_CM3_H
            else:
                d80 = d16 = 0.0
            row["ext_h_ded80_1head"] = round(d80, 1)
            row["ext_h_ded80_2heads"] = round(d80 / 2, 1)
            row["ext_h_ded16_1head"] = round(d16, 1)
            co = CHANGEOVER_H if ext is not None else 0.0
            for mid in ("gantry8", "array"):
                row[f"total_{mid}_ded80_1head"] = round(row[f"seed_h_{mid}"] + co + d80, 1)
                row[f"total_{mid}_ded80_2heads"] = round(row[f"seed_h_{mid}"] + co + d80 / 2, 1)
                row[f"total_{mid}_ded16_1head"] = round(row[f"seed_h_{mid}"] + co + d16, 1)
            rows.append(row)
    OUT.mkdir(parents=True, exist_ok=True)
    json.dump({"rows": rows, "changeover_h": CHANGEOVER_H, "ded_fine_cm3_h": DED_FINE_CM3_H,
               "ded_thick_cm3_h": float(ded["rate_cm3_h"]), "material": "IN718"},
              open(OUT / "hybrid.json", "w"), indent=1)
    L = ["# Hybrid LPBF seed + LP-DED extension, IN718 channel-wall nozzle (estimate)", "",
         "Seed = the narrow end of the nozzle, up to the diameter shown; extension = the rest, by LP-DED onto the seed. "
         f"Changeover {CHANGEOVER_H:.0f} h (estimate). DED at {float(ded['rate_cm3_h']):.0f} cm3/h a head (thick walls) "
         f"or {DED_FINE_CM3_H:.0f} cm3/h (fine channel walls), both NASA's numbers in ded.csv, plus its 1 mm machining "
         "allowance. A seed as wide as the exit is the all-LPBF case.", "",
         "| nozzle | seed up to | seed: height, share of metal | seed on 8-head gantry | seed on fixed array | "
         "extension by LP-DED: 1 head at 80 / 2 heads at 80 / 1 head at 16 cm3/h | total, gantry seed + 1 DED head at 80 | "
         "total, gantry seed + 1 head at 16 |",
         "|---|---|---|---|---|---|---|---|"]
    for r in rows:
        L.append(f"| {r['D_mm'] / 1000:g} m | {r['seed_d_mm'] / 1000:g} m | {r['seed_h_mm']} mm, {100 * r['seed_share']:.0f} % | "
                 f"{r['seed_h_gantry8']:.0f} h | {r['seed_h_array']:.0f} h ({r['seed_lasers_array']} lasers) | "
                 f"{r['ext_h_ded80_1head']:.0f} / {r['ext_h_ded80_2heads']:.0f} / {r['ext_h_ded16_1head']:.0f} h | "
                 f"{r['total_gantry8_ded80_1head']:.0f} h | {r['total_gantry8_ded16_1head']:.0f} h |")
    (OUT / "hybrid.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
