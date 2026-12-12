"""Thermal at 300 W (issue 390, task 4): window and cover slide, focus shift, the plate's drift and dwell per plate,
and the heat into the box and the room. Collects, without re-running them:

  analysis/out/configurations/thermal/window_lens.json   window and slide at 300 W (configurations run, 2026-12-11:
                                                          optics.py's thermal-lens model, parked and scanning)
  out/thermal_results.json                               plate limits (+10 K) per plate: Ø25 and single bar from
                                                          thermal_pareto.py (this run), Ø40 and three bars from the
                                                          configurations run's FE
  out/process_results.json                               each plate's layer energy, build time and box light at the
                                                          300 W sets (process_pareto.py)

Writes out/thermal_300w.json and out/thermal_300w.md.  Run: python3 desktop-lpbf/pareto/process/thermal_300w.py
"""
from __future__ import annotations

import json
import pathlib

HERE = pathlib.Path(__file__).resolve().parent
FT = HERE.parents[1] / "fast-track"
OUT = HERE / "out"
WIN = FT / "analysis" / "out" / "configurations" / "thermal" / "window_lens.json"

P_LASER = 300.0
INPUT_W = 1000.0            # YLR-300-AC power consumption (GoPhotonics; options_data.py LO-LAS-01)
ZR = 3.88                   # Rayleigh range of the 76 um spot (process/optics.py)
R_UNCOATED = 0.0337         # a face, fused silica at 1070 nm (ft1t3-optics.md section 4.1)
R_VCOAT = 0.0025
# Heater power held at 200 C and what goes into the box air (configurations thermal README): Ø40 bed 56.7 W held,
# 52 W into the box; three-bar bed 107.8 W held, 56 W into the box plus 47 W carried out by the argon.
HEATERS = {"d40": dict(held_W=56.7, box_W=52.0, argon_W=None),
           "t3": dict(held_W=107.8, box_W=56.0, argon_W=47.0)}
# the bed each plate sits in; bar1n (the bed run's 112 x 22 mm B1 on a narrowed T3 block) borrows the T3's heater
# figures, an upper bound for its smaller block
PLATE_OF = {"d25": "d40", "d40": "d40", "t3": "t3", "bar1": "t3", "bar1n": "t3"}
STACK_OF = {"d25": "d50.8-box", "d40": "d50.8-box", "t3": "d100-t3", "bar1": "d100-t3", "bar1n": "d100-t3"}


def main():
    win = json.loads(WIN.read_text())
    th = json.loads((OUT / "thermal_results.json").read_text())
    pr = json.loads((OUT / "process_results.json").read_text())
    Td = pr["meta"]["optics_T"]["as drawn (uncoated slide)"]

    # 1. window and slide at 300 W
    optics = []
    for r in win["rows"]:
        if abs(r["laser_W"] - P_LASER) > 1 or r["stack"] == "d50.8-cube":
            continue
        optics.append(dict(stack=r["stack"], configs=r["configs"], element=r["element"], case=r["case"],
                           absorbed_W=round(r["P_abs_W"], 3), height_mm=round(r["h_air_mm"], 1),
                           scanning_focus_shift_mm=round(r["scanning_max_focus_shift_mm"], 3),
                           scanning_x_zR=round(r["scanning_max_focus_shift_mm"] / ZR, 3),
                           scanning_T_max_K=round(r["scanning_T_max_K"], 1),
                           parked_focus_shift_mm=round(r["parked_focus_shift_mm"], 2),
                           parked_dT_K=round(r["parked_dT_center_K"], 1)))
    ghosts = dict(uncoated_slide_W_a_face=round(P_LASER * R_UNCOATED, 1),
                  vcoat_slide_W_a_face=round(P_LASER * R_VCOAT, 2),
                  uncoated_ghost_focus_kW_cm2=round(590.0 * P_LASER / 400.0),
                  uncoated_on_axis_core_mW=round(12.0 * P_LASER / 400.0, 1),
                  note="ft1t3-optics.md 4.1 at 400 W, scaled to 300 W: an uncoated slide's ghost focuses inside the "
                       "beam tube at about 590 kW/cm2 (400 W); on the lens axis it would put 12 mW into the core, "
                       "but from the plate's field (16 mm and more off the axis) the tilt cuts it below 1e-20 W")

    # 2. plates at the 300 W AlSi10Mg and 316L sets (YLR-300-AC, f = 254.4, 76 um, 30 um layers, as drawn)
    plates = []
    for alloy in ("AlSi10Mg", "316L"):
        c = next(c for c in pr["cases"] if c["alloy"] == alloy and c["laser"] == "YLR-300-AC" and c["optic"] == "f254"
                 and c["layer_um"] == 30.0 and abs(c["optics_T"] - Td) < 1e-6)
        for p in ("d25", "d40", "t3", "bar1", "bar1n"):
            b = c["builds"][p]
            q = th["q10"].get(p, {})
            bed = PLATE_OF[p]
            light_in_box = (1 - 0.30) * b["E_layer_J"] / b["no_dwell_s"]
            # light lost in the optics on the way down (mirrors, lens, window, slide) - into the head, tube and box
            lost_optics = c["best"]["laser_W_needed"] * (1 - Td) * b["laser_on_s"] / b["no_dwell_s"]
            plates.append(dict(
                alloy=alloy, plate=p, set_W_at_powder=round(c["best"]["P_W"], 1),
                laser_W=round(c["best"]["laser_W_needed"], 1), layers=b["layers"],
                E_layer_J=round(b["E_layer_J"]), no_dwell_layer_s=round(b["no_dwell_s"], 1),
                Q10_W=round(b.get("Q10_W") or q.get("Q10", 0), 1),
                Q10_cool_W=round(q.get("Q10_cool", b.get("Q10_cool_W") or 0), 1),
                Q10_fine_W=round(q["Q10_fine"], 1) if q.get("Q10_fine") else None,
                heat_no_dwell_W_30_60=[round(0.30 * b["E_layer_J"] / b["no_dwell_s"], 1),
                                       round(0.60 * b["E_layer_J"] / b["no_dwell_s"], 1)],
                drift_no_dwell_K_30_60=[round(b.get("drift_no_dwell_30_K", float("nan")), 1),
                                        round(b.get("drift_no_dwell_60_K", float("nan")), 1)],
                dwell_layer_s_30_60=[round(b.get("dwell_30_s", float("nan")), 1), round(b.get("dwell_60_s", float("nan")), 1)],
                build_h_no_dwell=round(b["no_dwell_h"], 2),
                build_h_dwell_30_60=[round(b.get("build_30_h", float("nan")), 2), round(b.get("build_60_h", float("nan")), 2)],
                build_h_cooler_block_30=round(b.get("build_cool_30_h", float("nan")), 2),
                build_h_cooler_block_30_60=[round(b.get("build_cool_30_h", float("nan")), 2),
                                            round(b.get("build_cool_60_h", float("nan")), 2)],
                box_light_W_no_dwell=round(light_in_box),
                optics_loss_W_no_dwell=round(lost_optics, 1),
                heaters_box_W=HEATERS[bed]["box_W"], heaters_argon_W=HEATERS[bed]["argon_W"],
                window_scan_shift_mm_clean_bound=[
                    next(o["scanning_focus_shift_mm"] for o in optics if o["stack"] == STACK_OF[p]
                         and o["element"] == "window" and o["case"].startswith("clean, 200")),
                    next(o["scanning_focus_shift_mm"] for o in optics if o["stack"] == STACK_OF[p]
                         and o["element"] == "window" and o["case"].startswith("clean, 0.1"))],
                slide_scan_shift_mm_1_2pct=[
                    next(o["scanning_focus_shift_mm"] for o in optics if o["stack"] == STACK_OF[p]
                         and o["element"] == "slide" and "1 %" in o["case"]),
                    next(o["scanning_focus_shift_mm"] for o in optics if o["stack"] == STACK_OF[p]
                         and o["element"] == "slide" and "2 %" in o["case"])],
            ))
    room = dict(laser_input_W=INPUT_W, laser_waste_heat_W=INPUT_W - P_LASER,
                note="the YLR-300-AC is air-cooled: about 700 W of its 1,000 W input leaves through its own fans "
                     "into the room, not the box (estimate from the 1,000 W consumption)")
    res = dict(meta=dict(script="desktop-lpbf/pareto/process/thermal_300w.py", laser_W=P_LASER, z_rayleigh_mm=ZR,
                         optics_T_as_drawn=Td, sources=[str(WIN.relative_to(HERE.parents[2])),
                                                        "desktop-lpbf/pareto/process/out/thermal_results.json",
                                                        "desktop-lpbf/pareto/process/out/process_results.json"]),
               optics=optics, ghosts=ghosts, plates=plates, room=room)
    (OUT / "thermal_300w.json").write_text(json.dumps(res, indent=1))

    L = ["# Thermal at 300 W: window, slide, plate drift and dwell, heat into the box",
         "",
         "Made by [`thermal_300w.py`](../thermal_300w.py) from the configurations run's window model "
         "([`window_lens.json`](../../../fast-track/analysis/out/configurations/thermal/window_lens.json)), this run's "
         "plate FE ([`thermal_results.json`](thermal_results.json)) and the process sets "
         "([`process_results.json`](process_results.json)). YLR-300-AC, f = 254.4, 76 um spot, 30 um layers, the optics "
         f"as drawn (transmission {Td:.3f}).",
         "",
         "## Window and cover slide at 300 W (focus shift while a layer scans; Rayleigh range 3.88 mm)",
         "",
         "| Stack | Element | Case | Absorbed (W) | Focus shift scanning (mm) | x z_R | Parked bound (mm) |",
         "|---|---|---|---:|---:|---:|---:|"]
    for o in optics:
        L.append(f"| {o['stack']} | {o['element']} | {o['case']} | {o['absorbed_W']:.2f} | "
                 f"{o['scanning_focus_shift_mm']:.2f} | {o['scanning_x_zR']:.2f} | {o['parked_focus_shift_mm']:.1f} |")
    L += ["", f"Uncoated slide: {ghosts['uncoated_slide_W_a_face']} W of ghost a face at 300 W (V-coated: "
              f"{ghosts['vcoat_slide_W_a_face']} W), focusing inside the beam tube at about "
              f"{ghosts['uncoated_ghost_focus_kW_cm2']} kW/cm2; on the lens axis it would put "
              f"{ghosts['uncoated_on_axis_core_mW']} mW into the fiber core, but the plates are 10 mm or more off the axis.",
          "", "## Plates at the 300 W sets", "",
          "| Alloy | Plate | Layers | Layer energy (J) | Plate limit +10 K (W) | Heat, no dwell (W, 30 / 60 % absorbed) | "
          "Drift, no dwell (K, 30 / 60 %) | Build no dwell (h) | Build with dwell (h, 30 / 60 %) | Cooler block (h, 30 / 60 %) | "
          "Light into the box, no dwell (W) |",
          "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for p in plates:
        L.append(f"| {p['alloy']} | {p['plate']} | {p['layers']} | {p['E_layer_J']} | {p['Q10_W']} | "
                 f"{p['heat_no_dwell_W_30_60'][0]} / {p['heat_no_dwell_W_30_60'][1]} | "
                 f"{p['drift_no_dwell_K_30_60'][0]} / {p['drift_no_dwell_K_30_60'][1]} | {p['build_h_no_dwell']} | "
                 f"{p['build_h_dwell_30_60'][0]} / {p['build_h_dwell_30_60'][1]} | "
                 f"{p['build_h_cooler_block_30_60'][0]} / {p['build_h_cooler_block_30_60'][1]} | "
                 f"{p['box_light_W_no_dwell']} |")
    L += ["", f"Room: {room['note']}.", ""]
    (OUT / "thermal_300w.md").write_text("\n".join(L))
    print("\n".join(L))


if __name__ == "__main__":
    main()
