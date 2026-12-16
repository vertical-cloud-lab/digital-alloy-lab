"""Hot-block windows for one powder layer at absorptivities below 0.15 (issue 450, the rePOWDER redo).

The hot-layer search in meltpool_200w.py (`hotlayer`) runs at powder absorptivity 0.20 and 0.15. A 15-63 um sieve cut
of a coarse ultrasonic run has a d50 of about 50-54 um, and Solyaev et al. 2025 (arXiv:2507.23422, Table 3) fitted
0.11-0.22 to sieved AlSi10Mg fractions of that size (atomizer_powder.py, `sieved_cut_absorptivity`). So this script
asks how low the absorptivity can go before alloys close: the same search (174 W at the powder, through the
fast-track optics as drawn; 76 um spot; 30 um consolidated layers, about 60 um as spread), on 300 and 400 C blocks,
at A = 0.20 down to 0.10, under the repo's margin rule and under the same rule with Gan's Ke <= 12.

Run:  python desktop-lpbf/200w-induction/models/low_absorptivity_check.py
Writes desktop-lpbf/200w-induction/out/low_absorptivity_check.json
"""
from __future__ import annotations

import json
import os
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE.parent / "out"
DL = HERE.parents[1]
os.environ.setdefault("CFG_PROCESS_CACHE", "/tmp/cfg-process/cache-200w")
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(DL / "fast-track" / "analysis" / "configurations"))
import alloys as AL  # noqa: E402
import meltpool_200w as MP  # noqa: E402
import process_model as M  # noqa: E402

BLOCKS_C = (300.0, 400.0)
ABSORPTIVITIES = (0.20, 0.15, 0.14, 0.13, 0.12, 0.11, 0.10)
LAYER_UM = 30.0
LASER_W = 200.0


def main():
    P = round(LASER_W * MP.T_AS_DRAWN, 1)
    rows = []
    for T0 in BLOCKS_C:
        for A in ABSORPTIVITIES:
            for name, mat in AL.ALLOYS.items():
                if not MP.safe_preheat(mat, T0):
                    continue
                bp = M.best_point(mat, MP.W0_76, A, T0, P, t_um=LAYER_UM)
                bk = MP.best_point_ke(mat, MP.W0_76, A, T0, P, LAYER_UM)
                rows.append(dict(alloy=name, T0_C=T0, A=A, open=bp is not None, open_ke12=bk is not None,
                                 area_rate_mm2_s=None if bp is None else round(bp["area_rate_mm2_s"], 1),
                                 area_rate_ke12_mm2_s=None if bk is None else round(bk["area_rate_mm2_s"], 1)))
            M.flush()
    summary = {}
    for T0 in BLOCKS_C:
        for rule in ("open", "open_ke12"):
            counts = {A: sum(r[rule] for r in rows if r["T0_C"] == T0 and r["A"] == A) for A in ABSORPTIVITIES}
            n_all = sum(1 for r in rows if r["T0_C"] == T0 and r["A"] == ABSORPTIVITIES[0])
            lowest = [A for A in ABSORPTIVITIES if counts[A] == n_all]
            first_closed = {A: sorted(r["alloy"] for r in rows
                                      if r["T0_C"] == T0 and r["A"] == A and not r[rule]) for A in ABSORPTIVITIES}
            summary[f"{T0:.0f} C, {rule}"] = dict(
                alloys_open_by_A={f"{A:.2f}": counts[A] for A in ABSORPTIVITIES}, of=n_all,
                lowest_A_on_grid_with_all_open=min(lowest) if lowest else None,
                closed_by_A={f"{A:.2f}": first_closed[A] for A in ABSORPTIVITIES if first_closed[A]})
    res = dict(power_at_powder_W=P, spot_um=round(2 * MP.W0_76 * 1e6, 1), layer_um=LAYER_UM,
               spread_layer_um_at_packing_0p5=2 * LAYER_UM, tang_margin=M.TANG_MARGIN, king_margin=M.KING_MARGIN,
               summary=summary, rows=rows,
               source="hot-layer search of meltpool_200w.py at lower A; the low A values are for coarse sieve cuts "
                      "(Solyaev et al. 2025, arXiv:2507.23422, Table 3, via atomizer_powder.py)")
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "low_absorptivity_check.json").write_text(json.dumps(res, indent=1) + "\n")
    for k, v in summary.items():
        print(k, v["alloys_open_by_A"], "lowest all-open A:", v["lowest_A_on_grid_with_all_open"])


if __name__ == "__main__":
    main()
