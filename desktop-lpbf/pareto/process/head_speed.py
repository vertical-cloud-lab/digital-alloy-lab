#!/usr/bin/env python
"""What the scan head's speed limit costs at 300 and 200 W (issue 390, 2026-12-12).

The process model caps the scan speed at the head's marking speed, scaled from f = 160 to the lens (process_pareto.py
vcap_for). The fast track's head, SCANLAB's hurrySCAN 25, gives 0.8 m/s at f = 160 (1.25 m/s at f = 254.4 on the
0.05 m/s grid). SCANLAB's comparison page for the intelliSCAN III 20 (https://www.scanlab.de/en/print-product/622,
read 2026-12-12T09:21Z) gives 1.0 m/s at f = 160 (1.55 m/s at f = 254.4), and rates the head 1,000 W at 1064 nm with
air cooling. This script runs the same sets with both ceilings: the LINOS f = 254.4, optics as drawn (T_STACK),
30 um layers, in focus and defocused to 110 um, for AlSi10Mg (simulation) and 316L (estimate), and the first-coupon
build times on the Ø40 and the three-bar plate with the dwell that holds +10 K.

Run: python3 desktop-lpbf/pareto/process/head_speed.py  ->  out/head_speed.json and out/head_speed.md
"""
from __future__ import annotations

import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import process_pareto as PP  # noqa: E402

OUT = HERE / "out"
READ = "2026-12-12T09:21Z"
HEADS = {   # marking speed at f = 160 (m/s)
    "hurrySCAN 25 (LO-HEAD-01)": 0.8,
    "intelliSCAN III 20 (LO-HEAD-08)": 1.0,
}
SETS = [    # alloy, laser, spot (None = in focus)
    ("AlSi10Mg", "YLR-300-AC", None), ("AlSi10Mg", "YLR-300-AC", 110.0), ("AlSi10Mg", "YLR-200-AC", None),
    ("316L", "YLR-300-AC", None), ("316L", "YLR-300-AC", 110.0), ("316L", "YLR-200-AC", None),
]
PLATES = ("d40", "t3")


def main():
    q10 = PP.load_q10()
    rows = []
    for head, mark in HEADS.items():
        for alloy, laser, spot in SETS:
            c = PP.case(alloy, laser, "f254", 30.0, spot_override_um=spot, mark_f160=mark)
            b = c.get("best")
            row = dict(head=head, mark_f160_m_s=mark, alloy=alloy, laser=laser,
                       spot_um=round(c["spot_um"], 1), v_cap_m_s=round(c["v_cap_m_s"], 2), window_open=b is not None)
            if b:
                row.update(P_powder_W=round(b["P_W"], 1), v_m_s=b["v_m_s"], hatch_um=round(b["hatch_um"], 1),
                           Ev_J_mm3=round(b["Ev_J_mm3"], 1), rate_cm3_h=round(b["build_rate_cm3_h"], 2),
                           king=round(b["king"], 1), limited_by=b["limited_by"])
                for p in PLATES:
                    bb = PP.build(c, p, q10)
                    row[f"build_{p}_30_60_h"] = [round(bb.get("build_30_h", float("nan")), 2),
                                                 round(bb.get("build_60_h", float("nan")), 2)]
            rows.append(row)
    OUT.mkdir(exist_ok=True)
    (OUT / "head_speed.json").write_text(json.dumps(dict(read=READ, heads=HEADS, rows=rows), indent=1))
    md = ["# The scan head's speed limit at 300 and 200 W", "",
          f"Made by [`head_speed.py`](../head_speed.py). The process model caps the scan speed at the head's marking "
          f"speed scaled from f = 160 to the LINOS f = 254.4 (0.05 m/s grid). The hurrySCAN 25 gives 0.8 m/s at f = 160; "
          f"SCANLAB's comparison page gives the intelliSCAN III 20 1.0 m/s (read {READ}). Optics as drawn, 30 um "
          "layers, plate at 200 C. Build times are to the first coupons with the dwell that holds +10 K, at 30 / 60 % "
          "absorbed. AlSi10Mg is a simulation; 316L is an estimate.", "",
          "| Head | Alloy | Laser | Spot (um) | Speed cap (m/s) | Set: power at the powder, speed, hatch | J/mm3 | "
          "Rate (cm3/h) | King | Limited by | Ø40 (h) | Three bars (h) |",
          "|---|---|---|---:|---:|---|---:|---:|---:|---|---:|---:|"]
    for r in rows:
        if not r["window_open"]:
            md.append(f"| {r['head']} | {r['alloy']} | {r['laser']} | {r['spot_um']} | {r['v_cap_m_s']} | closed | | | | | | |")
            continue
        md.append(f"| {r['head']} | {r['alloy']} | {r['laser']} | {r['spot_um']} | {r['v_cap_m_s']} | "
                  f"{r['P_powder_W']} W, {r['v_m_s']} m/s, {r['hatch_um']} um | {r['Ev_J_mm3']} | {r['rate_cm3_h']} | "
                  f"{r['king']} | {r['limited_by']} | {r['build_d40_30_60_h'][0]} / {r['build_d40_30_60_h'][1]} | "
                  f"{r['build_t3_30_60_h'][0]} / {r['build_t3_30_60_h'][1]} |")
    md += ["", "The faster head lowers the energy a layer puts into the plate along with the energy density, so the "
               "dwell, and the build time with it, shrinks about as much as the rate grows. 316L is held by the laser's "
               "power, not the head, so it doesn't change.", ""]
    (OUT / "head_speed.md").write_text("\n".join(md))
    print("\n".join(md))


if __name__ == "__main__":
    main()
