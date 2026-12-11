"""Tables from out/fea.json (fea_printed.py) -> out/fea.md (#260, PR 294, 2026-12-11).

    /tmp/venv312/bin/python desktop-lpbf/fast-track/printed/fea_report.py
"""
from __future__ import annotations

import json
import pathlib

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE / "out"


def f(v, nd=1):
    if v is None:
        return "-"
    if isinstance(v, (int, float)):
        return f"{v:,.{nd}f}"
    return str(v)


def table(head, rows):
    s = "| " + " | ".join(head) + " |\n|" + "|".join("---" if i == 0 else "---:" for i in range(len(head))) + "|\n"
    for r in rows:
        s += "| " + " | ".join(r) + " |\n"
    return s


def write(res):
    md = ["# FEA for the printing study: tables", "",
          f"From `fea.json`, written {res.get('made', '?')} by [`../fea_printed.py`](../fea_printed.py) "
          "(CalculiX 2.21, C3D10). Inputs are in [`ccx/`](ccx/). Material values and their sources: "
          "[`../materials.py`](../materials.py). What the numbers mean for each part: [`../README.md`](../README.md).", ""]
    sc = res.get("scatter")
    if sc:
        md += ["## Scattered 1070 nm light on the T3 recoater arm and bracket (parked beside the bed)", "",
               "Steady state, box air 39 °C, h 10 W/m²K, ε 0.9, foot held at 37 °C. Lambertian sources over the three "
               "blanks, time-averaged at the duty shown; plus a 600 W/m² multi-bounce floor. No shadowing: an upper "
               "bound.", ""]
        rows = []
        for r in sc["rows"]:
            rows.append([r["material"], f(r["alpha"], 2), f(r["A"], 1), f(r["duty"], 2), f(r["P_reflected_W"], 0),
                         f(r["flux_mean_W_m2"], 0), f(r["flux_max_W_m2"], 0), f(r["arm_mean_C"]), f(r["arm_max_C"]),
                         f(r["bracket_mean_C"]), f(r["bracket_max_C"]), f(r.get("HDT045"), 0), f(r.get("Tg"), 0)])
        md += [table(["Material", "α (1070 nm)", "A (bed)", "duty", "reflected (W)", "flux mean (W/m²)",
                      "flux max (W/m²)", "arm mean (°C)", "arm max (°C)", "bracket mean (°C)", "bracket max (°C)",
                      "HDT 0.45 MPa (°C)", "Tg (°C)"], rows)]
    rc = res.get("recoater")
    if rc:
        base = next((r for r in rc["rows"] if r["material"].startswith("6061")), None)
        md += ["## Recoater: T3 hopper arm (MK-28d) + carriage bracket (MK-28e)", "",
               f"Foot fixed on the X-LSM150B carriage; the hopper a stiff block carrying {rc['hopper_kg']['empty']:.3f} "
               f"kg empty + {rc['hopper_kg']['powder']:.3f} kg of powder. Printed grades orthotropic (arm built flat, "
               "bracket on its side), modulus at the arm's mean temperature from the scatter case (40 °C at least). "
               "Blade numbers are the mean over the blade's nodes. Creep: the static sag x (1/creep factor - 1) "
               "(estimate; see materials.py). The last column is the blade's vertical give for 1 N of drag, as a ratio "
               "to 6061.", ""]
        rows = []
        for r in rc["rows"]:
            ratio = r["drag_z_um_per_N"] / base["drag_z_um_per_N"] if base else None
            rows.append([r["material"], f(r["T_C"]), f(r["E_xy_at_T_MPa"], 0), f(r["sag_full_um"]),
                         f(r["rise_as_hopper_empties_um"]), f(r["creep_drift_10h_um"]), f(r["drag_x_um_per_N"]),
                         f(r["drag_z_um_per_N"], 2), f(r["lift_z_um_per_N"]), f(r["f1_Hz"], 0), f(r["f2_Hz"], 0),
                         f(ratio, 0) + "x" if ratio else "-"])
        md += [table(["Material", "T (°C)", "E in plane at T (MPa)", "sag, full hopper (µm)",
                      "rise as the powder runs out (µm)", "creep in 10 h (µm)", "drag: x (µm/N)", "drag: z (µm/N)",
                      "lift: z (µm/N)", "f1 (Hz)", "f2 (Hz)", "drag z vs 6061"], rows)]
    for key, title, note in (
            ("nozzle", "T3 slot nozzle body (MK-27a) on its 2 mm PEEK base plate, bounding case",
             "Block top 197 °C through a 2,000 W/m²K contact; argon inside at 25 → 36 °C with h 40 W/m²K; outer faces "
             "h 10 W/m²K to 39 °C; the exit face radiates to 200 °C over its whole view, the rest to 39 °C (ε 0.9); "
             "scattered light as the scatter case (duty 0.83). Upper bound on the exit face."),
            ("nozzle_cal", "T3 slot nozzle body, near the thermal FE's conditions",
             "As above, but h 120 W/m²K on the argon side (86 L/min through 30 Ø1.5 holes: Re ~3,000, Nu ~15) and "
             "the exit face's sink weighted by view factor (127 °C). The 'no laser' rows set it against "
             "thermal_t3.md's 46 °C for the 6061 body as drawn (argon on).")):
        nz = res.get(key)
        if not nz:
            continue
        md += [f"## {title}", "", note, ""]
        rows = []
        for r in nz["rows"]:
            rows.append([r["material"], "no laser" if r.get("scatter") is False else f(r.get("A"), 1),
                         f(r.get("h_int", 40.0), 0), f(r["alpha"], 2), f(r["body_mean_C"]), f(r["body_max_C"]),
                         f(r["body_lowest_2mm_mean_C"]), f(r["exit_face_max_C"]), f(r.get("HDT045"), 0),
                         f(r.get("Tg"), 0)])
        md += [table(["Material", "A (bed)", "h argon side (W/m²K)", "α", "body mean (°C)", "body max (°C)",
                      "lowest 2 mm, mean (°C)", "exit face max (°C)", "HDT 0.45 MPa (°C)", "Tg (°C)"], rows)]
    rs = res.get("riser")
    if rs:
        base = next((r for r in rs["rows"] if r["material"].startswith("6061")), None)
        md += ["## Piston stage: bracket plate (MK-15a) + riser (MK-15b)", "",
               "Plate held on 12 mm discs round its four M6 (bonded, no bolt preload modeled), 10 N down on the riser's "
               "top, room temperature. Both pieces in the material shown.", ""]
        rows = []
        for r in rs["rows"]:
            rows.append([r["material"], f(r["uz_um_per_10N"], 3), f(r["k_N_per_um"], 1),
                         f(r["uz_um_per_10N"] / base["uz_um_per_10N"], 1) + "x" if base else "-"])
        md += [table(["Material", "riser top, 10 N (µm)", "stiffness (N/µm)", "softer than 6061"], rows)]
    (OUT / "fea.md").write_text("\n".join(md))
    return OUT / "fea.md"


if __name__ == "__main__":
    print(write(json.loads((OUT / "fea.json").read_text())))
