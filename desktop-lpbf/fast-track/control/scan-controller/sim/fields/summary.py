"""Headline numbers of the interference and shielding study, in one file (issue 551).

Reads out/interference.json (magnetic, simulated), out/neighbors.json (electric, model), out/shielding.json (model)
and the solver checks, and writes out/summary.json. Run last, after the models:

    python3 summary.py        # out/summary.json
"""
from __future__ import annotations

import json
import math
import pathlib

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE / "out"


def load(name):
    return json.loads((OUT / name).read_text())


def db(thr, v):
    return round(20 * math.log10(thr / max(v, 1e-15)), 1)


def g3(v):
    return float(f"{v:.3g}")


def main():
    inter, nb, sh, place = load("interference.json"), load("neighbors.json"), load("shielding.json"), load("placement.json")
    p3 = inter["positions"]["P3"]
    nets = {}
    for k, b in p3["board"].items():
        e = nb["worst_board"].get(k)
        worst_pos = min(inter["positions"], key=lambda pk: inter["positions"][pk]["board"][k]["margin_dB_open"])
        wp = inter["positions"][worst_pos]["board"][k]
        row = dict(label=b["label"], threshold_V=b["thr_V"], threshold_basis=b["thr_basis"],
                   loop_mm2_routed_board=b["A_mm2"],
                   magnetic_simulated=dict(no_box_V=b["V_open"], in_1590D_V=b["V_al"], margin_no_box_dB=b["margin_dB_open"],
                                           margin_in_1590D_dB=b["margin_dB_al"], worst_source=b["worst_source"]),
                   magnetic_worst_position=dict(position=worst_pos, no_box_V=wp["V_open"],
                                                margin_no_box_dB=wp["margin_dB_open"], worst_source=wp["worst_source"]))
        if e:
            row["electric_model"] = dict(no_box_V=e["V_open"], in_1590D_V=e["V_box"], margin_no_box_dB=e["margin_dB_open"],
                                         margin_in_1590D_dB=e["margin_dB_box"], worst_source=e["worst_source"],
                                         exposed_copper_mm2=e["exposed_area_mm2"])
            m = min(b["margin_dB_open"], e["margin_dB_open"])
            mb = min(b["margin_dB_al"], e["margin_dB_box"])
            row["worst_margin_dB"] = dict(no_box=m, in_1590D=mb)
        nets[k] = row

    c = p3["cables"]
    xw = nb["worst_xy2_cable"]
    xy2 = dict(
        length_m_model=p3["xy2_len_m"],
        differential=dict(
            threshold_V=0.2, threshold_basis="RS-422 receiver threshold +-200 mV (TIA/EIA-422)",
            magnetic_simulated=dict(unshielded_V=c["xy2_dm"]["V_unshielded"], braid_360_V=c["xy2_dm"]["V_shielded_360"],
                                    margin_unshielded_dB=c["xy2_dm"]["margin_dB_unshielded"],
                                    margin_braid_360_dB=c["xy2_dm"]["margin_dB_shielded"],
                                    worst_source=c["xy2_dm"]["worst_source"]),
            electric_model=dict(unshielded_V=xw["Vdm_unshielded_V"]["V"],
                                unshielded_local_bound_V=xw["Vdm_unshielded_bound_V"]["V"],
                                braid_360_V=xw["Vdm_braid_360_V"]["V"],
                                margin_unshielded_dB=db(0.2, xw["Vdm_unshielded_V"]["V"]),
                                margin_unshielded_local_bound_dB=db(0.2, xw["Vdm_unshielded_bound_V"]["V"]),
                                margin_braid_360_dB=db(0.2, xw["Vdm_braid_360_V"]["V"]),
                                worst_source=xw["Vdm_unshielded_V"]["source"])),
        common_mode=dict(
            threshold_V=7.0, threshold_basis="common-mode range -7..+12 V (TIA/EIA-422, SP3485 class)",
            magnetic_simulated=dict(unshielded_V=c["xy2_cm"]["V_unshielded"], braid_360_V=c["xy2_cm"]["V_shielded_360"],
                                    margin_unshielded_dB=c["xy2_cm"]["margin_dB_unshielded"],
                                    margin_braid_360_dB=c["xy2_cm"]["margin_dB_shielded"],
                                    worst_source=c["xy2_cm"]["worst_source"]),
            electric_model=dict(unshielded_held_by_4n7_V=xw["Vcm_unshielded_V"]["V"],
                                unshielded_local_bound_V=xw["Vcm_unshielded_bound_V"]["V"],
                                braid_pigtail_50mm_V=xw["Vcm_braid_pigtail_V"]["V"],
                                braid_360_V=xw["Vcm_braid_360_V"]["V"],
                                margin_unshielded_held_dB=db(7.0, xw["Vcm_unshielded_V"]["V"]),
                                margin_unshielded_local_bound_dB=db(7.0, xw["Vcm_unshielded_bound_V"]["V"]),
                                margin_braid_pigtail_dB=db(7.0, xw["Vcm_braid_pigtail_V"]["V"]),
                                margin_braid_360_dB=db(7.0, xw["Vcm_braid_360_V"]["V"]),
                                worst_source=xw["Vcm_unshielded_bound_V"]["source"],
                                note="the cabinet mains cord's 2 kV / 5 ns EFT test level (estimate) along the CAD's "
                                     "route, 45 mm away at the closest; the unshielded case lies between the two "
                                     "bounds")))
    las = c["laser_analog_dm"]
    laser = dict(length_m_model=p3["laser_len_m"],
                 analog_pair=dict(threshold_V=0.1, threshold_basis=las["thr_basis"],
                                  magnetic_simulated=dict(unshielded_V=las["V_unshielded"], shield_360_V=las["V_shielded_360"],
                                                          margin_unshielded_dB=las["margin_dB_unshielded"],
                                                          margin_shield_360_dB=las["margin_dB_shielded"],
                                                          worst_source=las["worst_source"])),
                 note="the laser's inputs respond in 20 us (gate) and 100 us (analog) (spec.md); nanosecond spikes "
                      "on this cable don't reach them")
    lw = max(nb["aggressors"], key=lambda r: r["laser_cable"]["Vcm_unshielded_bound_V"])
    laser["electric_model_worst"] = dict(source=lw["key"], Vcm_unshielded_local_bound_V=lw["laser_cable"]["Vcm_unshielded_bound_V"],
                                         Vcm_shield_360_V=lw["laser_cable"]["Vcm_braid_360_V"],
                                         Vdm_seen_by_the_gate_input_V=lw["laser_cable"]["Vdm_seen_by_the_gate_input_V"])

    freqs = {"60 Hz": "60 Hz (mains)", "2 MHz": "2 MHz (XY2-100 clock)", "100 MHz": "100 MHz"}
    shield = {}
    for k, o in sh["options"].items():
        shield[k] = dict(label=o["label"], **{fl: {fld: o["se"][fk][fld]["with_openings_dB"] for fld in ("H", "E", "plane")}
                                              for fl, fk in freqs.items()})
    filament = {}
    opt_of = {"pla_protopasta": "print_protopasta", "pla_graphene": "print_graphene", "electrifi": "print_electrifi",
              "petg_esd": "print_esd_petg"}
    for k, v in sh["filament_numbers"].items():
        m = sh["materials"][k]
        row = dict(label=v["label"], resistivity_ohm_cm_published=g3(100.0 / v["sigma_S_per_m"]), basis=m["basis"],
                   sheet_resistance_ohm_sq=g3(v["surface_resistance_ohm_sq"]),
                   wall_alone_model=dict(plane_wave_100MHz_dB=v["plane_wave_wall_SE_dB_at_100MHz"],
                                         magnetic_100kHz_dB=v["magnetic_wall_SE_dB_at_100kHz"],
                                         magnetic_60Hz_dB=v["magnetic_wall_SE_dB_at_60Hz"]))
        if k in opt_of:
            row["printed_box_with_openings_model"] = shield[opt_of[k]]
        filament[k] = row

    out = dict(
        what="Interference and shielding for the FT-1 scan controller (issue 551): headline numbers. Labels: "
             "simulated = a solver's output (Biot-Savart sums, 2D FD and FEM solves, FDTD); model = a formula or "
             "lumped circuit; estimate; data sheet; published.",
        recommendation=dict(position="P3: flat on the bench where the PC tower stood, connector side to the back",
                            center_world_mm=place["positions"]["P3"]["center_world_mm"],
                            ranking=place["ranking"], routing=place["routing"], grounding=place["grounding"]),
        board_nets_P3=nets,
        db25_xy2_cable_P3=xy2,
        laser_cable_P3=laser,
        field_at_box_uT_simulated={k: r["B_summary_uT"] for k, r in inter["positions"].items()},
        enclosure_shielding_dB_model=shield,
        enclosure_note="metal_al_nogasket is the box as built (Hammond 1590D, Al hood, EMC glands, lid on its 6 "
                       "screws); metal_al adds the optional conductive lid gasket. H: magnetic near field; E: electric "
                       "near field at 0.1 m; plane: plane wave. Openings included (worst case, amplitude sum).",
        conductive_filament=filament,
        solver_checks=sh.get("solver_checks", {}),
    )
    (OUT / "summary.json").write_text(json.dumps(out, indent=1))
    print("wrote out/summary.json")
    for k, r in nets.items():
        print(f"{k:13s} thr {r['threshold_V']:6g} V  mag {r['magnetic_simulated']['no_box_V']:.3g}/{r['magnetic_simulated']['in_1590D_V']:.3g} V  "
              f"elec {r.get('electric_model', {}).get('no_box_V', 0):.3g}/{r.get('electric_model', {}).get('in_1590D_V', 0):.3g} V  "
              f"worst margin {r.get('worst_margin_dB')}")
    print(json.dumps(xy2, indent=0)[:1500])
    for k, v in shield.items():
        print(k, v["60 Hz"], v["2 MHz"], v["100 MHz"])


if __name__ == "__main__":
    main()
