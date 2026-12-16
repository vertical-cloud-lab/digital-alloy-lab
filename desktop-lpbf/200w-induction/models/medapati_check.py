"""Run Medapati et al. 2026's dense AlSi10Mg settings through the window model (issue 450, the rePOWDER redo).

Medapati et al. 2026 (J. Laser Appl., doi:10.2351/7.0001913) built over 99.3 % dense AlSi10Mg cubes from
ultrasonically atomized powder on a 200 W One Click Metal machine at 180 W, 1.2 m/s, 20 um layers and 0.11 mm hatch
(the density is from the abstract; the settings are as Edison extracted them, edison/ua-al-powder-yield/answer.md).
The window search in meltpool_200w.py does not allow that hatch at 20 um on a 25 C plate. This script asks why: it
gives the model's pool, King number, Ke and Tang's overlap sum for their set, on a 25 C and a 200 C plate (their
plate temperature isn't known), at powder absorptivity 0.20 (the model's value) and 0.26 and 0.30 (the top of
Solyaev et al. 2025's fitted range for ordinary LPBF AlSi10Mg powder, arXiv:2507.23422, and a little above).

It also maps each powder Medapati printed (two ultrasonic batches, D50 49 and 52 um, and the virgin gas-atomized
powder, D50 44 um) to the absorptivity band Solyaev's fits give at that D50 (atomizer_powder.solyaev_band), and gives
the Tang sums at the ends of each band.

Tang's rule counts a set as fully fused when (hatch / W)^2 + (layer / D)^2 <= 1; the windows use 0.45 as a margin.

Run:  python desktop-lpbf/200w-induction/models/medapati_check.py
Writes desktop-lpbf/200w-induction/out/medapati_check.json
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
import atomizer_powder as AP  # noqa: E402
import process_model as M  # noqa: E402

SET = dict(P_W=180.0, v_m_s=1.2, layer_um=20.0, hatch_um=110.0)
PLATES_C = (25.0, 200.0)
ABSORPTIVITIES = (0.20, 0.26, 0.30)
# The powders Medapati printed, D50 in um as Edison extracted them (edison/ua-al-powder-yield/answer.md): two
# ultrasonically atomized batches and the virgin gas-atomized powder. All printed over 99.3 % dense.
POWDERS_D50_UM = {"UA-1 (ultrasonic)": 52.30, "UA-2 (ultrasonic)": 48.66, "NP (virgin, gas-atomized)": 44.07}


def main():
    name = next(n for n in AL.ALLOYS if n.startswith("AlSi10Mg"))
    mat = AL.ALLOYS[name]
    w0 = M.mp.W0[5.0]  # the 76 um design spot
    rows = []
    for T0 in PLATES_C:
        for A in ABSORPTIVITIES:
            r = M.point(mat, w0, A, T0, SET["P_W"], SET["v_m_s"], SET["layer_um"], hatch_um=SET["hatch_um"])
            rows.append(dict(T0_C=T0, A=A, W_um=round(r["W_um"], 1), D_um=round(r["D_um"], 1),
                             tang_sum=round(r["tang"], 3), king=round(r["king"], 2), Ke=round(r["Ke"], 2),
                             within_tang_limit_1=r["tang"] <= 1.0, within_margin=r["tang"] <= M.TANG_MARGIN,
                             within_king_margin=r["king"] <= M.KING_MARGIN))
    by_powder = []
    for powder, d50 in POWDERS_D50_UM.items():
        a_lo, a_hi = AP.solyaev_band(d50)
        entry = dict(powder=powder, d50_um=d50, A_band_from_solyaev=[round(a_lo, 3), round(a_hi, 3)])
        for T0 in PLATES_C:
            t = [M.point(mat, w0, A, T0, SET["P_W"], SET["v_m_s"], SET["layer_um"], hatch_um=SET["hatch_um"])["tang"]
                 for A in (a_lo, a_hi)]
            entry[f"tang_sum_{T0:.0f}C_at_band"] = [round(max(t), 3), round(min(t), 3)]
        by_powder.append(entry)
    res = dict(alloy=name, spot_um=round(2 * w0 * 1e6, 1) if w0 < 1 else w0, medapati_set=SET,
               tang_margin=M.TANG_MARGIN, king_margin=M.KING_MARGIN, rows=rows, by_powder=by_powder,
               source="Medapati et al. 2026, doi:10.2351/7.0001913 (settings as Edison extracted them); "
                      "absorptivities 0.20 (model), 0.26 and 0.30 (Solyaev et al. 2025, arXiv:2507.23422, Table 3)")
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "medapati_check.json").write_text(json.dumps(res, indent=1) + "\n")
    for r in rows:
        print(r)
    for e in by_powder:
        print(e)


if __name__ == "__main__":
    main()
