"""Markdown tables for the README from out/*.json (issue 551).

    python3 tables.py        # out/tables.md
"""
from __future__ import annotations

import json
import pathlib

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE / "out"


def load(name):
    p = OUT / name
    return json.loads(p.read_text()) if p.exists() else None


def table(head, rows):
    out = ["| " + " | ".join(head) + " |", "|" + "|".join("---" for _ in head) + "|"]
    out += ["| " + " | ".join(str(c) for c in r) + " |" for r in rows]
    return "\n".join(out)


def fmt_v(v):
    if v == 0:
        return "< 0.1 mV"
    if v < 1e-3:
        return f"{v * 1e6:.3g} uV"
    if v < 1:
        return f"{v * 1e3:.3g} mV"
    return f"{v:.3g} V"


def main():
    md = []
    sh = load("shielding.json")
    inter = load("interference.json")
    cap = load("capacitance2d.json")
    gd = load("getdp_check.json")
    mp = load("meep_check.json")

    # positions
    if inter:
        rows = []
        for k, r in inter["positions"].items():
            b = r["B_summary_uT"]
            wb = min(r["board"].values(), key=lambda x: x["margin_dB_open"])
            c = r["cables"]
            rows.append([k, r["label"].split(": ", 1)[1], f"{b['mains_60_180Hz']:.2g}", f"{b['edges_1_20kHz']:.2g}",
                         f"{b['switching_20kHz_up']:.2g}",
                         f"{wb['margin_dB_open']} ({wb['label'].split(' (')[0]})",
                         c["xy2_dm"]["margin_dB_unshielded"], c["xy2_cm"]["margin_dB_unshielded"],
                         fmt_v(c["laser_analog_dm"]["V_unshielded"]), r["xy2_len_m"], r["laser_len_m"]])
        md.append("### Candidate positions (simulated)\n\n" + table(
            ["", "position", "B 60-180 Hz, µT", "B 1-20 kHz edges, µT", "B ≥ 20 kHz, µT",
             "worst board margin, dB (no enclosure)", "XY2-100 pair margin, dB", "XY2-100 CM margin, dB",
             "laser AOUT pickup", "XY2-100 cable, m", "laser cable, m"], rows))
        # board loops
        r3, r1 = inter["positions"]["P3"]["board"], inter["positions"]["P1"]["board"]
        rows = [[b["label"], b["A_mm2"], b["thr_V"], b["thr_basis"], r1[k]["margin_dB_open"], r3[k]["margin_dB_open"],
                 r3[k]["margin_dB_al"]] for k, b in r3.items()]
        md.append("### Board nets (loop areas from the routed board, model)\n\n" + table(
            ["net", "loop, mm2", "threshold, V", "threshold basis", "margin at P1, dB (no box)",
             "margin at P3, dB (no box)", "margin at P3, dB (in the 1590D)"], rows))
        # sources
        rows = []
        for s in inter["sources"]:
            comps = "; ".join(f"{c['label']} {c['f_Hz']:g} Hz, {c['peak']:g} {'A' if s['kind'] == 'pair' else 'A m2'}"
                              for c in s["comps"])
            rows.append([s["label"], s["kind"], comps, s["basis"]])
        md.append("### Sources (estimates unless the basis says otherwise)\n\n" + table(
            ["source", "model", "components (peak)", "basis"], rows))

    # the P3 answer: every victim, magnetic (simulated) and electric (model), without and with the box / braid
    sm = load("summary.json")
    nb = load("neighbors.json")
    if sm:
        rows = []
        for k, r in sm["board_nets_P3"].items():
            m, e = r["magnetic_simulated"], r.get("electric_model", {})
            rows.append([r["label"], r["threshold_V"], fmt_v(m["no_box_V"]), fmt_v(m["in_1590D_V"]),
                         fmt_v(e.get("no_box_V", 0)), fmt_v(e.get("in_1590D_V", 0)),
                         f"{r['worst_margin_dB']['no_box']} / {r['worst_margin_dB']['in_1590D']}",
                         f"{m['worst_source'].split(' (')[0]}; {e.get('worst_source', '')}"])
        x = sm["db25_xy2_cable_P3"]
        for part, lab in (("differential", "DB-25 cable at the head, differential"),
                          ("common_mode", "DB-25 cable at the head, common mode")):
            m, e = x[part]["magnetic_simulated"], x[part]["electric_model"]
            un = e.get("unshielded_held_by_4n7_V", e.get("unshielded_V"))
            rows.append([lab, x[part]["threshold_V"], fmt_v(m["unshielded_V"]), fmt_v(m["braid_360_V"]),
                         f"{fmt_v(un)} to {fmt_v(e['unshielded_local_bound_V'])}", fmt_v(e["braid_360_V"]),
                         f"{min(m['margin_unshielded_dB'], e['margin_unshielded_local_bound_dB'])} / "
                         f"{min(m['margin_braid_360_dB'], e['margin_braid_360_dB'])}",
                         f"{m['worst_source'].split(' (')[0]}; {e['worst_source']}"])
        md.append("### At P3: worst induced noise against each threshold (magnetic simulated, electric model)\n\n"
                  "Board nets: no box, then in the 1590D as built. The DB-25 cable: unshielded, then braided with "
                  "360-degree bonds.\n\n" + table(
                      ["victim", "threshold, V", "magnetic, no box / unshielded", "magnetic, in box / braid",
                       "electric, no box / unshielded", "electric, in box / braid", "worst margin, dB (without / with)",
                       "worst sources (magnetic; electric)"], rows))
    if nb:
        rows = [[g["cable"], g["source"], g["length_m"], g["to_box_mm"], g["to_xy2_cable_min_mm"],
                 g["xy2_cable_within_100mm_m"], g["to_laser_cable_min_mm"], g["laser_cable_within_100mm_m"]]
                for g in nb["geometry_P3"]]
        md.append("### Neighbors at P3: distances from FT-1's CAD (axis to axis)\n\n" + table(
            ["cable", "route", "length, m", "to the box, mm", "to the XY2-100 cable, mm", "XY2-100 run within 100 mm, m",
             "to the laser cable, mm", "laser run within 100 mm, m"], rows))
        rows = []
        for a in nb["aggressors"]:
            xx = a["xy2_cable"]
            rows.append([a["label"], f"{a['dV_V']:g} V / {a['rise_s'] * 1e9:g} ns", a["distance_to_box_mm"],
                         a["board"]["E_at_box_V_per_m"], xx["min_gap_mm"], xx["C_to_cable_pF"],
                         f"{fmt_v(xx['Vcm_unshielded_V'])} to {fmt_v(xx['Vcm_unshielded_bound_V'])}",
                         fmt_v(xx["Vcm_braid_pigtail_V"]), fmt_v(xx["Vcm_braid_360_V"]), a["basis"]])
        md.append("### Electric coupling from each neighbor at P3 (model; transients are estimates)\n\n" + table(
            ["aggressor", "transient", "to the box, mm", "E at the box, V/m", "gap to the XY2-100 cable, mm",
             "C to the cable, pF", "XY2-100 CM, no braid", "braid, pigtail", "braid, 360 degrees", "transient basis"],
            rows))

    # shielding
    if sh:
        cols = ["60 Hz (mains)", "1 kHz", "20 kHz (PWM, SSR edges)", "100 kHz (SMPS)", "2 MHz (XY2-100 clock)",
                "6 MHz (3rd harmonic)", "30 MHz", "100 MHz", "300 MHz"]
        short = ["60 Hz", "1 kHz", "20 kHz", "100 kHz", "2 MHz", "6 MHz", "30 MHz", "100 MHz", "300 MHz"]
        for fld, name in (("H", "Magnetic near field"), ("E", "Electric near field, 0.1 m"), ("plane", "Plane wave")):
            rows = []
            for k, o in sh["options"].items():
                rows.append([o["label"]] + [f"{o['se'][c][fld]['with_openings_dB']:g}" for c in cols])
            md.append(f"### Shielding effectiveness, {name.lower()}, dB (model, openings included)\n\n"
                      + table(["option"] + short, rows))
        rows = []
        for k, v in sh["filament_numbers"].items():
            m = sh["materials"][k]
            rows.append([v["label"], f"{1 / v['sigma_S_per_m'] * 100:.3g}", f"{v['surface_resistance_ohm_sq']:.3g}",
                         v["skin_depth_mm_at_100MHz"], v["plane_wave_wall_SE_dB_at_100MHz"],
                         v["magnetic_wall_SE_dB_at_100kHz"], v["magnetic_wall_SE_dB_at_60Hz"], m["basis"]])
        md.append("### Wall materials (published resistivity; SE is the wall alone, model)\n\n" + table(
            ["material", "rho, ohm cm", "R_s (3 mm or wall), ohm/sq", "skin depth at 100 MHz, mm",
             "plane wave at 100 MHz, dB", "magnetic at 100 kHz, dB", "magnetic at 60 Hz, dB", "source"], rows))

    # solver checks
    if gd:
        rows = [[r["geometry"] + ("" if r["geometry"] == "ring" else f" ({r['field_along'].split(' ')[0]})"),
                 r["material"], f"{r['f_Hz']:g}", r["skin_depth_mm"], r["SE_fem_dB_simulated"],
                 r["SE_kaden_cylinder_dB_model"], r["diff_dB"], r["elements"]] for r in gd["cases"]]
        md.append("### GetDP check: 2D magnetodynamic FEM vs Kaden's cylinder formula\n\n" + table(
            ["section", "wall", "f, Hz", "skin depth, mm", "FEM, dB (simulated)", "formula, dB (model)",
             "FEM - formula, dB", "elements"], rows))
    if mp:
        rows = []
        for k, v in mp["materials"].items():
            i = [0, len(v["f_Hz"]) // 2, len(v["f_Hz"]) - 1]
            for j in i:
                rows.append([k, f"{v['f_Hz'][j] / 1e6:.0f} MHz", v["SE_fdtd_dB_simulated"][j], v["SE_sheet_dB_model"][j]])
        md.append("### Meep check: 1D FDTD plane wave through a 3 mm print\n\n" + table(
            ["material", "f", "FDTD, dB (simulated)", "sheet formula, dB (model)"], rows))

    # transients
    if cap:
        rows = []
        for sk in ("eft", "contactor", "motor"):
            for lift in (0, 40):
                for gap in (0.0, 20.0, 50.0, 100.0):
                    u = next(c for c in cap["cases"] if c["lift_mm"] == lift and c["gap_mm"] == gap and not c["shielded"])
                    s = next(c for c in cap["cases"] if c["lift_mm"] == lift and c["gap_mm"] == gap and c["shielded"])
                    ru = next(r for r in u["scenarios"] if r["key"] == sk)
                    rs = next(r for r in s["scenarios"] if r["key"] == sk)
                    rows.append([ru["scenario"].split(" (")[0], "on the frame" if lift == 0 else "40 mm above",
                                 f"{gap:g}", u["C_av_pF_per_m"], fmt_v(ru["Vcm_unshielded_local_V"]),
                                 fmt_v(ru["Vcm_unshielded_lumped_V"]), fmt_v(rs["Vcm_pigtail_V"]),
                                 fmt_v(rs["Vcm_360_V"]), fmt_v(rs["Vdm_360_V"])])
        md.append("### Transient common mode on the XY2-100 cable, 1 m side by side (2D solve + lumped model)\n\n" + table(
            ["aggressor", "cables", "gap, mm", "C to the live wire, pF/m", "no braid, bound", "no braid, short cable",
             "braid, 50 mm pigtail", "braid, 360 degrees", "differential, 360 degrees (2 % imbalance)"], rows))
    text = "\n\n".join(md) + "\n"
    (OUT / "tables.md").write_text(text)
    print("wrote out/tables.md")
    readme = HERE / "README.md"
    a, b = "<!-- BEGIN tables.py -->", "<!-- END tables.py -->"
    if readme.exists() and a in readme.read_text():
        r = readme.read_text()
        r = r[:r.index(a) + len(a)] + "\n" + text.replace("### ", "#### ") + "\n" + r[r.index(b):]
        readme.write_text(r)
        print("refreshed the tables in README.md")


if __name__ == "__main__":
    main()
