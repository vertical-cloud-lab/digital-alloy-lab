"""Headline numbers of the thermal model (issue 551) for the README and the main summary: reads out/thermal.json and
out/power.json (run power_model.py and board_thermal.py first), writes out/summary.json.

    python3 summary.py
"""
from __future__ import annotations

import json
import pathlib

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE / "out"
R = json.load(open(OUT / "thermal.json"))
PW = json.load(open(OUT / "power.json"))
CHOSEN = "1590D_shelf"          # the 1590D on the bench at P3, lid up (enclosure/README.md)
HOT = ("PS2", "U20", "A1", "PS1", "U33", "U22", "U1", "U30", "U26", "U27", "D1", "U23", "U24", "U41", "L1", "J6", "U2")


def r1(x):
    return round(float(x), 1)


def parts_table(res):
    out = {}
    for k in HOT:
        if k in res["parts"]:
            p = res["parts"][k]
            out[k] = dict(what=p["what"], check=("junction" if p["kind"] == "junction" else "board under the part vs "
                                                 "ambient rating"), T_C=r1(p["T_C"]), limit_C=p["limit_C"],
                          margin_K=r1(p["margin_K"]), rating_source=p["source"])
    return out


def case_row(res):
    return dict(board_max_C=r1(res["T_board_max_C"]), board_mean_C=r1(res["T_board_mean_C"]),
                box_wall_C=r1(res["T_wall_C"]), box_air_core_C_est=r1(res["T_air_core_C_est"]),
                worst_part=res["worst_part"], worst_margin_K=r1(res["worst_margin_K"]))


chosen = R["results"][CHOSEN]
worst = chosen["max"]["44C"]
typ44 = chosen["typical"]["44C"]
sens = R["sensitivity_44C_max"]
noeth = sens["max load without the W5500 option (default build), 1590D on a shelf"]
c1 = {f"{case}_{Ta}": dict(T_C=r1(chosen[case][Ta]["parts"]["C1"]["T_C"]),
                           life_h_at_2000h_rating=round(chosen[case][Ta]["parts"]["C1"]["life_h_L0_2000"], -2),
                           life_h_at_1000h_rating=round(chosen[case][Ta]["parts"]["C1"]["life_h_L0_1000"], -2))
      for case in ("typical", "max") for Ta in ("25C", "44C")}
summary = dict(
    what="FT-1 scan controller board (issue 551): steady-state thermal model in the Hammond 1590D. Labels: power is "
         "an estimate (load model from data-sheet values), temperatures are simulated (2D finite-volume board + "
         "lumped box network), ratings are data sheet (or data-sheet class where marked in the source).",
    chosen_setup="Hammond 1590D, natural finish, lying on the bench at P3 (lid up, floor on the bench, no credit for "
                 "conduction into the bench); board on 4 brass M3 x 8 standoffs",
    box_air_C=dict(values=[25.0, 35.0, 44.0],
                   upper_bound_44C="the back-reflection study's box air upper bound and FT-1's cabinet with every "
                                   "heater on (desktop-lpbf/fast-track/cad/out/electrical.json); P3 sits in room air "
                                   "under the cabinet, so 44 C is a bounding case there"),
    power_W=dict(label="estimate (power_model.py)",
                 board_dissipation=dict(typical=round(PW["typical"]["total_W"], 2),
                                        max_without_W5500=round(PW["max_noeth"]["total_W"], 2),
                                        max_with_W5500=round(PW["max"]["total_W"], 2)),
                 input_at_J1_24V=dict(typical=round(PW["typical"]["rails"]["p_in_24V_J1_W"], 2),
                                      max_without_W5500=round(PW["max_noeth"]["rails"]["p_in_24V_J1_W"], 2),
                                      max_with_W5500=round(PW["max"]["rails"]["p_in_24V_J1_W"], 2)),
                 field_inputs_dissipation=dict(typical=round(PW["typical"]["rails"]["field_W"], 2),
                                               max=round(PW["max"]["rails"]["field_W"], 2)),
                 spec_section_9=dict(typical=1.5, max=2.2, label="estimate (design/spec.md)")),
    chosen_by_case={case: {Ta: case_row(chosen[case][Ta]) for Ta in ("25C", "35C", "44C")}
                    for case in ("typical", "max")},
    worst_case_44C_max_load=dict(setup="chosen setup, 44 C air, max load with the W5500 option", **case_row(worst),
                                 parts=parts_table(worst)),
    typical_load_44C=dict(setup="chosen setup, 44 C air, typical load", **case_row(typ44), parts=parts_table(typ44)),
    max_load_without_W5500_44C=dict(P_W=r1(noeth["P_W"]), board_max_C=r1(noeth["T_board_max_C"]),
                                    PS2_C=r1(noeth["T_PS2_C"]), U20_C=r1(noeth["T_U20_C"]), A1_C=r1(noeth["T_A1_C"]),
                                    U22_TJ_C=r1(noeth["T_U22_C"]),
                                    margins_K=dict(PS2=r1(85 - noeth["T_PS2_C"]), U20=r1(85 - noeth["T_U20_C"]),
                                                   A1=r1(85 - noeth["T_A1_C"]))),
    C1_electrolytic=dict(rating="105 C; 2000 h at 105 C (est.; 1000 h also shown); life doubles per 10 K below",
                         **c1),
    housings_board_max_44C={k: dict(typical=r1(v["typical"]["44C"]["T_board_max_C"]),
                                    max=r1(v["max"]["44C"]["T_board_max_C"])) for k, v in R["results"].items()},
    sensitivity_board_max_44C_max_load={k: r1(v["T_board_max_C"]) for k, v in sens.items()},
    checks=dict(
        solver_vs_analytic_disk_on_fin_max_err_pct=r1(max(abs(r["err_pct"]) for r in
                                                          json.load(open(OUT / "validation.json"))["rows"])),
        grid_1mm_vs_05mm_board_max_K=r1(max(abs(v["board_max_1mm"] - v["board_max_05mm"])
                                             for v in R["grid_check_1mm_vs_05mm"].values())),
        energy_balance_max_rel=max(v[c][t]["energy_balance_error"] for v in R["results"].values() for c in v
                                   for t in v[c]),
        load_model_energy_balance_W={c: round(PW[c]["rails"]["balance_W"], 3) for c in PW},
        copper=R["copper"],
        geometry="part positions from design/board_spec.json = the routed scan-controller.kicad_pcb (all 226 "
                 "footprints match, pcbnew); copper: the routed board's zones, tracks, pads and vias on all four "
                 "layers (copper_raster.py)"),
)
(OUT / "summary.json").write_text(json.dumps(summary, indent=1))
print(json.dumps(summary, indent=1)[:6000])
