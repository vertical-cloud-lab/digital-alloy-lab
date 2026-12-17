"""The numbers the scan controller video (issue 551) speaks and shows, read from the results at build time, so a re-run
of a simulation or a new quote reaches the narration, the slides and the captions without editing scenes.py.

Each function reads one result file under scan-controller/ and returns plain numbers; scenes.py formats them into the
narration with the label each one carries (simulated, model, estimate, data sheet, quoted). A file or key that is
missing gives None, scenes.py writes "TODO" in its place, and build.py refuses a final cut with a TODO left.

    /tmp/venv312/bin/python results.py      # prints every number and where it came from
"""
from __future__ import annotations

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
SC = HERE.parent

def load(rel: str):
    p = SC / rel
    try:
        return json.loads(p.read_text())
    except (OSError, ValueError):
        return None


def get(d, *path, default=None):
    for k in path:
        if isinstance(d, dict) and k in d:
            d = d[k]
        elif isinstance(d, list) and isinstance(k, int) and -len(d) <= k < len(d):
            d = d[k]
        else:
            return default
    return d


def rs422():
    d = load("sim/spice/out/rs422.json")
    typ = get(d, "cases", "rs422_5m_typ") or {}
    worst = get(d, "cases", "rs422_5m_worst") or {}
    eye_ns = (typ.get("setup_ns") or 0) + (typ.get("hold_ns") or 0)
    return dict(level_V=typ.get("min_level_V"), eye_ns=eye_ns or None, worst_level_V=worst.get("min_level_V"),
                margin_worst_ns=get(d, "budget", "setup_margin_5m_worst_after_skew_ns"),
                skew_worst_ns=get(d, "budget", "skew_worst_case_ns"))


def analog():
    d = get(load("sim/spice/out/analog.json"), "results") or {}
    design = {k: v for k, v in d.items() if "design" in k}
    steps = get(design, next((k for k in design if k.startswith("steps")), ""), "steps") or []
    full = next((s for s in steps if s.get("step", "").startswith("0 to 10")), {})
    drops = [v for k, v in design.items() if k.startswith("armdrop")]
    ups = [v.get("aout_max_mV") for k, v in design.items() if k.startswith("power_up")]
    alt = {k: v for k, v in d.items() if "alt" in k and k.startswith("armdrop")}
    return dict(settle_lsb_us=full.get("settle_1LSB_us"),
                drop_us=max((v.get("below_0p1V_after_arm_drop_us") or 0) for v in drops) if drops else None,
                drop1_us=max((v.get("below_1V_after_arm_drop_us") or 0) for v in drops) if drops else None,
                held_typ_mV=next((v.get("held_level_mV") for k, v in design.items() if k.startswith("armdrop")
                                  and k.endswith("_typ")), None),
                held_worst_mV=max((v.get("held_level_mV") or 0) for v in drops) if drops else None,
                held_alt_worst_mV=max((v.get("held_level_mV") or 0) for v in alt.values()) if alt else None,
                power_up_max_mV=max(u for u in ups if u is not None) if any(u is not None for u in ups) else None)


def gate():
    d = get(load("sim/spice/out/gate.json"), "results") or {}
    sync = [v.get("gate_below_1V_after_last_sync_edge_us") for k, v in d.items() if k.startswith("gate_sync_stop")]
    hb = [v.get("gate_below_1V_after_last_heartbeat_edge_ms") for k, v in d.items() if k.startswith("gate_hb_stop")]
    mc = get(d, "monte_carlo") or {}
    sync = [x for x in sync if x is not None]
    hb = [x for x in hb if x is not None]
    return dict(frame_worst_us=max(sync) if sync else None, frame_best_us=min(sync) if sync else None,
                hb_worst_ms=max(hb) if hb else None, hb_best_ms=min(hb) if hb else None,
                frame_margin_x=mc.get("frame_false_trip_margin_x"), hb_margin_x=mc.get("heartbeat_false_trip_margin_x"),
                on_ns=get(d, "gate_edges_long", "on_delay_ns"), off_ns=get(d, "gate_edges_long", "off_delay_ns"))


def permit():
    """The gate permit, simulated: sim/spice/out/summary.json (gate_permit)."""
    g = get(load("sim/spice/out/summary.json"), "gate_permit") or {}
    hb = get(g, "p2_heartbeat_stop_to_gate_low") or {}
    return dict(hb_stop_min_ms=hb.get("min"), hb_stop_max_ms=hb.get("max"),
                hb_hz=(1000 / hb["heartbeat_period_ms"]) if hb.get("heartbeat_period_ms") else None,
                no_host_gate_V=get(g, "power_up_no_host_gate_max", "value"),
                no_host_p2_true=get(g, "power_up_no_host_gate_max", "p2_ever_true"))


def input24():
    d = get(load("sim/spice/out/input24.json"), "results") or {}
    hot = [v for k, v in d.items() if k.startswith("in24_hotplug")]
    return dict(dump58_peak_V=get(d, "in24_iso16750_B_58V", "vin_peak_V"),
                dump58_tvs_A=get(d, "in24_iso16750_B_58V", "tvs_peak_A"),
                surge_peak_V=get(d, "in24_surge_pos_2ohm", "vin_peak_V"),
                surge_until_fuse_max_V=max((get(d, k, "vin_peak_until_fuse_opens_V") or 0)
                                           for k in ("in24_surge_pos_2ohm", "in24_surge_pos_2ohm_esr1")) or None,
                surge_neg_d1_V=get(d, "in24_surge_neg_2ohm", "d1_reverse_peak_V"),
                d1_rating_V=get(d, "ratings", "ss210_vrrm_V"), buck_rating_V=get(d, "ratings", "lm5164_vin_max_V"),
                reverse_d1_V=get(d, "in24_reverse_3m", "d1_reverse_peak_V"),
                hotplug_peak_V=max(v.get("vin_peak_V") or 0 for v in hot) if hot else None,
                hotplug_fuse_pct=100 * max(v.get("fuse_I2t_fraction") or 0 for v in hot) if hot else None)


def iso():
    d = get(load("sim/spice/out/isosupply.json"), "results") or {}
    head = [get(v, load_, "ldo_out_V") for k, v in d.items() if k.startswith("iso_B0505S") for load_ in ("light", "heavy")]
    las = [get(v, load_, "module_out_V") for k, v in d.items() if k.startswith("iso_B0512S") for load_ in ("light", "heavy")]
    l5 = [get(v, load_, "ldo_out_V") for k, v in d.items() if k.startswith("iso_B0512S") for load_ in ("light", "heavy")]
    head, las, l5 = ([x for x in a if x is not None] for a in (head, las, l5))
    return dict(head_min=min(head, default=None), head_max=max(head, default=None), laser_min=min(las, default=None),
                laser_max=max(las, default=None), l5_min=min(l5, default=None), l5_max=max(l5, default=None))


def si():
    """The board's signal integrity: sim/si/out/summary.json (simulated, 2D field solver on the routed board)."""
    d = load("sim/si/out/summary.json")
    if d is None:
        return dict(leg_min_mm=None, leg_max_mm=None, z_min=None, z_max=None, xt=None, xt_limit=None, xt_pair=None,
                    xt_mm=None, analog_mV=None, analog_limit_mV=None, crit_mm=None, over=None, cases=None)
    p = get(d, "rs422_pairs") or {}
    legs = p.get("leg_length_mm") or [None, None]
    z = [x for k in ("Zdiff_uncoupled_legs_ohm", "Zdiff_coupled_sections_ohm") for x in (p.get(k) or [])]
    w = get(d, "crosstalk", "worst") or {}
    ana = get(d, "crosstalk", "by_group", "gate/arm -> analog") or {}
    return dict(leg_min_mm=legs[0], leg_max_mm=legs[-1], z_min=min(z, default=None), z_max=max(z, default=None),
                xt=w.get("peak_mV"), xt_limit=w.get("limit_mV"), xt_pair=(w.get("aggressor"), w.get("victim")),
                xt_mm=w.get("coupled_mm"), analog_mV=ana.get("peak_mV"), analog_limit_mV=ana.get("limit_mV"),
                crit_mm=p.get("critical_length_mm_for_5ns_edges"), over=get(d, "crosstalk", "over_limit"),
                cases=get(d, "crosstalk", "cases"))


def thermal():
    """Power (estimate) and temperatures (simulated) in the chosen box: sim/thermal/out/summary.json."""
    d = load("sim/thermal/out/summary.json")
    pw = get(d, "power_W", "board_dissipation") or {}
    out = dict(P_typ=pw.get("typical"), P_max=pw.get("max_with_W5500"), P_max_no_eth=pw.get("max_without_W5500"))
    for case in ("typical", "max"):
        for amb in ("25C", "44C"):
            r = get(d, "chosen_by_case", case, amb) or {}
            out[f"{case}_{amb}"] = dict(board_max=r.get("board_max_C"), part=r.get("worst_part"),
                                        margin=r.get("worst_margin_K"))
    # the hottest part against its rating, at 44 C: typical load, and max load with the W5500 option
    for key, case in (("typ44", "typical_load_44C"), ("max44", "worst_case_44C_max_load")):
        ref = get(d, case, "worst_part")
        out[f"{key}_part"] = ref
        out[f"{key}_T"] = get(d, case, "parts", ref, "T_C") if ref else None
        out[f"{key}_limit"] = get(d, case, "parts", ref, "limit_C") if ref else None
    out["painted_max44"] = get(d, "sensitivity_board_max_44C_max_load", "painted inside and out (eps 0.9)")
    # every part past its rating at 44 C and max load, hottest first
    parts = get(d, "worst_case_44C_max_load", "parts") or {}
    over = [(ref, p.get("T_C"), p.get("limit_C")) for ref, p in parts.items()
            if p.get("margin_K") is not None and p["margin_K"] < 0]
    out["over44"] = [ref for ref, _, _ in sorted(over, key=lambda x: x[1] - x[2], reverse=True)]
    return out


def fields():
    """Interference at the recommended position and the shielding numbers: sim/fields/out/summary.json."""
    d = load("sim/fields/out/summary.json")
    b = get(d, "field_at_box_uT_simulated") or {}
    mains = {k: get(v, "mains_60_180Hz") for k, v in b.items()}
    cm = get(d, "db25_xy2_cable_P3", "common_mode", "electric_model") or {}
    nets = get(d, "board_nets_P3") or {}
    m_box = [get(v, "worst_margin_dB", "in_1590D") for v in nets.values()]
    m_box = [m for m in m_box if m is not None]
    se = get(d, "enclosure_shielding_dB_model") or {}
    fil = get(d, "conductive_filament") or {}
    rho_pla = get(fil, "pla_protopasta", "resistivity_ohm_cm_published")
    rho_al = get(fil, "al_diecast", "resistivity_ohm_cm_published")
    return dict(position=get(d, "recommendation", "position"), ranking=get(d, "recommendation", "ranking"),
                B_p3=mains.get("P3"), B_p1=mains.get("P1"), B_p2=mains.get("P2"),
                margin_min_box_dB=min(m_box, default=None),
                cm360_V=cm.get("braid_360_V"), pigtail_V=cm.get("braid_pigtail_50mm_V"),
                bare_held_V=cm.get("unshielded_held_by_4n7_V"), bare_bound_V=cm.get("unshielded_local_bound_V"),
                cm_limit_V=get(d, "db25_xy2_cable_P3", "common_mode", "threshold_V"),
                se_screws_2MHz=get(se, "metal_al_nogasket", "2 MHz", "plane"),
                se_gasket_2MHz=get(se, "metal_al", "2 MHz", "plane"),
                se_h60=get(se, "metal_al_nogasket", "60 Hz", "H"),
                se_pla_2MHz=get(se, "print_protopasta", "2 MHz", "plane"),
                rho_pla=rho_pla, pla_over_al=(rho_pla / rho_al) if rho_pla and rho_al else None)


def enclosure():
    o = get(load("enclosure/out/options.json"), "rows") or {}
    a = get(o, "a", "shielding_dB_model") or {}
    two = "2 MHz (XY2-100 clock)"
    printed = next((v for k, v in o.items() if k == "c"), {})
    e = load("enclosure/out/enclosure.json") or {}
    return dict(screws_2MHz=get(a, "as_built_lid_on_screws", two, "plane"),
                gasket_2MHz=get(a, "as_built_with_hood_and_lid_gasket", two, "plane"),
                h60=get(a, "as_built_lid_on_screws", "60 Hz (mains)", "H"),
                pla_2MHz=_pla(printed), clear_mm=_clear(e))


def _pla(row):
    """Conductive PLA's plane-wave shielding at 2 MHz from the options table (row c), or the fields model's."""
    sh = get(row, "shielding_dB_model") or {}
    for k, v in sh.items():
        if "proto" in k.lower() or "pla" in k.lower() and "graphene" not in k.lower():
            x = get(v, "2 MHz (XY2-100 clock)", "plane")
            if x is not None:
                return x
    return None


def _clear(e):
    """Room between the tallest part and the lid's lip (model)."""
    return get(e, "fit_checks", "clearance_tallest_part_to_lid_lip_mm")


def jlc():
    """JLC's prices for 5 boards: kicad/out/jlc_assembled.json (the bare board quoted live; the assembled total an
    estimate built from live reads), with jlc_live.json's read date and shipping."""
    a = load("kicad/out/jlc_assembled.json") or {}
    d = load("kicad/out/jlc_live.json")
    bare = get(d, "bare", "lead_free_hasl", "no_stackup_specified") or {}
    ups = next((s for s in get(d, "shipping", default=[]) or [] if "UPS" in s.get("carrier", "")), {})
    return dict(bare_usd=a.get("bare_5_usd", bare.get("total_usd_web_price")), read=(bare.get("read_utc") or "")[:10],
                pcba_usd=a.get("standard_pcba_subtotal_usd"), assembled_usd=a.get("assembled_5_total_usd"),
                per_board_usd=a.get("assembled_5_per_board_usd"), ship_usd=a.get("shipping_usd", ups.get("usd")),
                tariff_usd=a.get("tariff_usd"), tariff=get(d, "us_import_tariff", "rate_pcb"),
                lead=get(a, "lead_time", "door_to_door_days"), ship_days=ups.get("transit_days"))


ALL = dict(rs422=rs422, analog=analog, gate=gate, permit=permit, input24=input24, iso=iso, si=si, thermal=thermal, fields=fields,
           enclosure=enclosure, jlc=jlc)

if __name__ == "__main__":
    for k, f in ALL.items():
        print(k, json.dumps(f(), default=str))
