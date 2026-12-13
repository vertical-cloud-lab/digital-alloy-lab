"""Write options.csv for the laser, optics and process area of the Pareto study (issue 390).

Rows:
  area = laser_optics   lasers, collimators, scan heads, lenses, cards (options_data.py; live reads in its notes)
  area = process        plate x laser route x alloy, from out/process_results.json (process_pareto.py) and
                        out/thermal_results.json (thermal_pareto.py)

Run (repo root): python3 desktop-lpbf/pareto/process/build_options.py
"""
from __future__ import annotations

import csv
import json
import math
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import options_data as D  # noqa: E402

# Beam quality and wavelength per laser, as process_pareto.LASERS has them (for the safety gate's optics fields)
# The gate's focal length: the LINOS sheets' EFL for the f = 330 and 420 lenses (LO-LENS-03/04); the model's spot uses
# the nominal value
EFL_MM = {330.0: 331.4, 420.0: 420.5}
LASER_OPTICS = {"YLR-300-AC": (1.1, 1070.0), "YLR-200-AC": (1.1, 1070.0), "YLM-400-AC": (1.05, 1070.0),
                "QUBE-AC-300": (1.1, 1080.0)}

COLS = ["option_id", "area", "description", "vendor", "part_numbers", "qty", "cost_low_usd", "cost_exp_usd",
        "cost_high_usd", "lead_days_low", "lead_days_exp", "lead_days_high", "byu_hours", "safety_pass",
        "safety_notes", "function_metrics", "status", "source_url", "read_utc", "notes"]


def hw_row(o):
    src = D.SRC.get(o.get("src")) if o.get("src") else None
    url = o.get("source_url") if o.get("source_url") is not None else (src[0] if src else "")
    read = o.get("read_utc") if o.get("read_utc") is not None else (src[1] if src else "")
    m = dict(part=o["part"], **o["metrics"])
    c = o["cost"]
    return dict(option_id=o["option_id"], area="laser_optics", description=o["description"], vendor=o["vendor"],
                part_numbers=o["part_numbers"], qty=o["qty"], cost_low_usd=round(c[0], 2), cost_exp_usd=round(c[1], 2),
                cost_high_usd=round(c[2], 2), lead_days_low=o["lead"][0], lead_days_exp=o["lead"][1],
                lead_days_high=o["lead"][2], byu_hours=o["byu_hours"], safety_pass=o["safety_pass"],
                safety_notes=o["safety_notes"], function_metrics=json.dumps(m, ensure_ascii=False), status=o["status"],
                source_url=url, read_utc=read, notes=o["notes"])


# --------------------------------------------------------------------------------------------------------------
# Process rows
# --------------------------------------------------------------------------------------------------------------
ROUTES = [   # (route id, laser, optic, layer um, transmission key or None = as drawn, label, hardware rows)
    ("R300", "YLR-300-AC", "f254", 30.0, None, "YLR-300-AC, 5 mm beam, f = 254.4, in focus (76 um), 30 um layers",
     "LO-LAS-01|LO-COL-01|LO-HEAD-01|LO-LENS-01|LO-CARD-01"),
    ("R300c", "YLR-300-AC", "f254_c2p5", 30.0, None,
     "YLR-300-AC with the 2.5 mm collimator option (152 um), 30 um layers", "LO-LAS-01|LO-COL-02|LO-HEAD-01|LO-LENS-01|LO-CARD-01"),
    ("R300c40", "YLR-300-AC", "f254_c2p5", 40.0, None,
     "YLR-300-AC with the 2.5 mm collimator option (152 um), 40 um layers (beyond the spreading DEM's 40 um gap check)",
     "LO-LAS-01|LO-COL-02|LO-HEAD-01|LO-LENS-01|LO-CARD-01"),
    ("R300f330", "YLR-300-AC", "f330", 30.0, None,
     "YLR-300-AC on an f = 330 mm lens (99 um; the head 1.3x faster at the plate), 30 um layers",
     "LO-LAS-01|LO-COL-01|LO-HEAD-01|LO-LENS-03|LO-CARD-01"),
    ("R200", "YLR-200-AC", "f254", 30.0, None, "YLR-200-AC (200 W), in focus (76 um), 30 um layers",
     "LO-LAS-03|LO-COL-01|LO-HEAD-01|LO-LENS-01|LO-CARD-01"),
    ("R400m", "YLM-400-AC", "f254", 30.0, None, "YLM-400-AC + 48 V (400 W), in focus (73 um), 30 um layers",
     "LO-LAS-07|LO-HEAD-01|LO-LENS-01|LO-CARD-01"),
    ("RQ300", "QUBE-AC-300", "f254", 30.0, None, "SPI QUBE AC 300 (1080 nm) with a 5 mm QBH collimator, in focus",
     "LO-LAS-05|LO-COL-04|LO-HEAD-01|LO-LENS-01|LO-CARD-01"),
    ("R300d110", "YLR-300-AC", "f254_d110", 30.0, None,
     "YLR-300-AC, f = 254.4 defocused 4.0 mm to a 110 um spot, 30 um layers (the recommended first set)",
     "LO-LAS-01|LO-COL-01|LO-HEAD-01|LO-LENS-01|LO-CARD-01"),
    ("R300d110i", "YLR-300-AC", "f254_d110_is3", 30.0, None,
     "YLR-300-AC on the air-cooled intelliSCAN III 20 (1.0 m/s at f = 160), f = 254.4 defocused to 110 um, 30 um "
     "layers (back-reflection k 0.58 as for the hurrySCAN 25, which needs its mount to hold the Y mirror within 23.9 "
     "mm of the lens's first surface; SCANLAB's drawing doesn't give the height: measure it; and IPG's 5 mm beam, "
     "with the EOS 1:1.6 expander the listing's photos show on the head's input taken off)",
     "LO-LAS-01|LO-COL-01|LO-HEAD-08|LO-LENS-01|LO-CARD-01"),
    ("R300d110s", "YLR-300-AC", "f254_d110", 30.0, "NIR II slide (Edmund 29-621)",
     "YLR-300-AC, 110 um spot by defocus, with the NIR II cover slide (optics 0.913)",
     "LO-LAS-01|LO-COL-01|LO-HEAD-01|LO-LENS-01|LO-CARD-01|LO-WIN-01"),
]
PLATE_IDS = {"d25": "D25", "d40": "D40", "t3": "T3", "bar1": "BAR1", "bar1n": "BAR1N"}   # bar1n: scaled Q10 (bed run)
Q10_SRC_EST = {"bar1n": "the bed run's scaled estimate for its B1 plate (claude/pareto-bed-recoater-20261212, "
                        "sim/thermal/thermal_scaling.py; ESTIMATE, no FE)"}
NEAREST = {"d25": D.NEAREST_MM["d25"], "d40": D.NEAREST_MM["d40"], "t3": D.NEAREST_MM["t3"],
           "bar1": D.NEAREST_MM["bar1"], "bar1n": D.NEAREST_MM["bar1"]}
DEV_HOURS = {"AlSi10Mg": 12.0, "316L": 16.0}    # estimate: single tracks, a density-cube ladder and a check, per alloy


def r(x, n=2):
    return None if x is None or (isinstance(x, float) and not math.isfinite(x)) else round(float(x), n)


def find_case(res, alloy, laser, optic, layer, T=None):
    for c in res["cases"]:
        if (c["alloy"] == alloy and c["laser"] == laser and c["optic"] == optic and abs(c["layer_um"] - layer) < 1e-6
                and (T is None or abs(c["optics_T"] - T) < 1e-6)):
            if T is None and abs(c["optics_T"] - res["meta"]["optics_T"]["as drawn (uncoated slide)"]) > 1e-6:
                continue
            return c
    return None


def process_rows(res, therm):
    rows = []
    q10 = therm.get("q10", {}) if therm else {}
    for alloy in ("AlSi10Mg", "316L"):
        for (rid, laser, optic, layer, Tk, label, hw) in ROUTES:
            c = find_case(res, alloy, laser, optic, layer, res["meta"]["optics_T"][Tk] if Tk else None)
            for plate, pid in PLATE_IDS.items():
                pl = res["meta"]["plates"][plate]
                oid = f"PR-{pid}-{rid}-{'AL' if alloy == 'AlSi10Mg' else 'SS'}"
                beam = c["beam_mm"] if c else 5.0
                # k from the lens's focal length, as the lens rows use (lens_metrics): 0.58 at f = 254.4
                k = D.k_for(c["f_mm"]) if c else D.K_MIN
                fe = EFL_MM.get(c["f_mm"], c["f_mm"]) if c else None   # the gate's focal length
                br_core = D.br_core_w(NEAREST[plate], c["laser_W"] if c else 300.0, beam, k)
                br_lim = D.br_r_limit(c["laser_W"] if c else 300.0, beam, k)
                m = dict(plate=plate, plate_label=pl["label"], coupons=pl["coupons"], sub_size_E8_bars=pl["n_bars"],
                         laser=laser, optic=optic, layer_um=layer, alloy=alloy)
                if c is None or not c["window_open"]:
                    m.update(window_open=False)
                    rows.append(dict(option_id=oid, area="process",
                                     description=f"{pl['label']} | {label} | {alloy}: no usable window",
                                     vendor="", part_numbers=hw, qty=1, cost_low_usd=0, cost_exp_usd=0, cost_high_usd=0,
                                     lead_days_low=0, lead_days_exp=0, lead_days_high=0, byu_hours=DEV_HOURS[alloy],
                                     safety_pass="na", safety_notes="", function_metrics=json.dumps(m),
                                     status="simulation" if alloy == "AlSi10Mg" else "estimate",
                                     source_url="desktop-lpbf/pareto/process/out/process_results.json", read_utc="",
                                     notes="The margin rule finds no set."))
                    continue
                b, w = c["best"], c["density_window"]
                bb = c["builds"][plate]
                m.update(window_open=True, spot_um=r(c["spot_um"], 1), defocus_mm=r(c["defocus_mm"], 2),
                         optics_T=r(c["optics_T"], 3), power_at_powder_W=r(b["P_W"], 1),
                         laser_power_needed_W=r(b["laser_W_needed"], 1), laser_rating_W=c["laser_W"],
                         laser_load_pct=r(100 * b["laser_W_needed"] / c["laser_W"], 1),
                         speed_m_s=b["v_m_s"], hatch_um=r(b["hatch_um"], 1), pool_W_um=r(b["W_um"], 1),
                         pool_D_um=r(b["D_um"], 1), king=r(b["king"], 2), tang=r(b["tang"], 3),
                         energy_density_J_mm3=r(b["Ev_J_mm3"], 1), build_rate_cm3_h=r(b["build_rate_cm3_h"], 2),
                         limited_by=b["limited_by"],
                         density_window_W=r(w["width_W"], 1), density_window_lo_W=r(w["P_lof_W"], 1),
                         density_window_hi_W=r(w["P_hi_W"], 1),
                         density_window_pct_of_set=r(100 * w["width_frac_of_set"], 1),
                         window_area_W_m_s=r(c["window_area_W_m_s"], 1),
                         layers=bb["layers"], energy_a_layer_J=r(bb["E_layer_J"], 0),
                         build_time_no_dwell_h=r(bb["no_dwell_h"], 2),
                         build_time_first_coupons_h=r(bb.get("build_30_h"), 2),
                         build_time_first_coupons_60pct_h=r(bb.get("build_60_h"), 2),
                         build_time_cooler_block_h=r(bb.get("build_cool_30_h"), 2),
                         build_time_cooler_block_60pct_h=r(bb.get("build_cool_60_h"), 2),
                         plate_heat_allowed_10K_W=r(bb.get("Q10_W"), 1),
                         plate_drift_no_dwell_30pct_K=r(bb.get("drift_no_dwell_30_K"), 1),
                         plate_drift_no_dwell_60pct_K=r(bb.get("drift_no_dwell_60_K"), 1),
                         box_light_no_dwell_W=r(bb.get("box_light_W_no_dwell"), 0),
                         back_reflection_nearest_mm=NEAREST[plate], back_reflection_k=r(k, 2),
                         focal_length_mm=fe, beam_diameter_mm=c["beam_mm"],
                         m2=LASER_OPTICS[laser][0], wavelength_nm=LASER_OPTICS[laser][1],
                         **D.panel_metrics(fe, c["beam_mm"], c["laser_W"], *LASER_OPTICS[laser]),
                         back_reflection_core_W=float(f"{br_core:.2e}"),
                         back_reflection_margin_mm=r(NEAREST[plate] - br_lim, 1))
                Qsrc = Q10_SRC_EST.get(plate) or (therm or {}).get("source", {}).get(plate, "")
                notes = (f"{alloy} {'simulated (Eagar-Tsai calibrated on 15 tracks)' if alloy == 'AlSi10Mg' else 'ESTIMATE (316L properties rounded; A fitted to Kamath 2014)'}; "
                         f"margin rule King <= {res['meta']['rules'][alloy][0]}, Tang <= {res['meta']['rules'][alloy][1]}; "
                         f"optics transmission {c['optics_T']:.3f} ({Tk or 'uncoated cover slide as drawn'}). Build time with the dwell "
                         f"that holds the plate within 10 K at 30 % of the laser energy absorbed by the plate (60 % in "
                         f"metrics); plate heat limit {'from ' + Qsrc if Qsrc else 'ESTIMATE (no FE for this plate yet)'}. "
                         f"Coupon layout: {pl['note']}.")
                rows.append(dict(option_id=oid, area="process", description=f"{pl['label']} | {label} | {alloy}",
                                 vendor="", part_numbers=hw, qty=1, cost_low_usd=0, cost_exp_usd=0, cost_high_usd=0,
                                 lead_days_low=0, lead_days_exp=0, lead_days_high=0, byu_hours=DEV_HOURS[alloy],
                                 safety_pass="yes" if br_core < D.P_CORE_LIMIT else "no",
                                 safety_notes=(f"Back reflection: a specular plate at the nearest scanned point "
                                               f"({NEAREST[plate]:.0f} mm from the lens axis, axis 30 mm in front of the "
                                               f"plate's center) puts {br_core:.1e} W into the fiber core at k "
                                               f"{k:.2f}"
                                               + (" (under the 1 uW line)" if br_core < D.P_CORE_LIMIT else
                                                  " (over the 1 uW line: move the lens axis further off)")
                                               + ". " + D.gate_note(fe, c["beam_mm"], c["laser_W"],
                                                                      *LASER_OPTICS[laser])),
                                 function_metrics=json.dumps(m, ensure_ascii=False),
                                 status=("simulation" if alloy == "AlSi10Mg" and plate not in Q10_SRC_EST
                                         else "estimate"),
                                 source_url="desktop-lpbf/pareto/process/out/process_results.json",
                                 read_utc="", notes=notes))
    return rows


def main():
    rows = [hw_row(o) for o in D.LASERS + D.COLLIMATORS + getattr(D, "HEADS", []) + getattr(D, "LENSES", [])
            + getattr(D, "CARDS", []) + getattr(D, "KITS", []) + getattr(D, "CONTROLLERS", [])
            + getattr(D, "WINDOWS", [])]
    pr = HERE / "out" / "process_results.json"
    th = HERE / "out" / "thermal_results.json"
    if pr.exists():
        rows += process_rows(json.loads(pr.read_text()), json.loads(th.read_text()) if th.exists() else None)
    with (HERE / "options.csv").open("w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=COLS)
        w.writeheader()
        for row in rows:
            w.writerow(row)
    print(f"options.csv: {len(rows)} rows "
          f"({sum(r_['area'] == 'laser_optics' for r_ in rows)} laser_optics, {sum(r_['area'] == 'process' for r_ in rows)} process)")
    write_purchase({r_["option_id"]: r_ for r_ in rows})


# The recommended laser-and-optics purchase (README "In short"): the used Seoul YLR-300-AC with its affixed 5 mm
# collimator and the fast track's used head, lens and card; Edmund's NIR II slides are optional (0.87 -> 0.91).
PURCHASE = (("LO-LAS-02", "LO-COL-01", "LO-HEAD-01", "LO-LENS-01", "LO-CARD-01"), ("LO-WIN-01",))
LABEL = {"LO-LAS-02": "IPG YLR-300-AC, used, sold as is (eBay, Seoul)",
         "LO-COL-01": "IPG affixed collimator (part of the laser; 5 mm if standard: ask the seller)",
         "LO-HEAD-01": "SCANLAB hurrySCAN 25, used (eBay, Leander TX)",
         "LO-LENS-01": "LINOS 4401-288-000-20, f = 254.4, used (eBay)",
         "LO-CARD-01": "SCANLAB RTC4 PCIe, used (eBay, Sacramento)",
         "LO-WIN-01": "Edmund 29-621 NIR II cover slides, two (optional)"}


def write_purchase(by_id):
    def tot(ids):
        c = [sum(float(by_id[i][k] or 0) for i in ids) for k in ("cost_low_usd", "cost_exp_usd", "cost_high_usd")]
        d = [max(float(by_id[i][k] or 0) for i in ids) for k in ("lead_days_low", "lead_days_exp", "lead_days_high")]
        return c, d
    md = ["# The recommended laser-and-optics purchase", "",
          "Made by [`build_options.py`](../build_options.py) from [`options.csv`](../options.csv): the used Seoul "
          "YLR-300-AC with its affixed collimator (5 mm if standard: ask) and the fast track's used head, lens and card, which the "
          "README's \"In short\" recommends. Costs include shipping and Utah tax where the row does; lead is the "
          "longest row's. Not included: the CW-5000DI recirculator for the head and the beam dump (the cooling run, "
          "#411, about $500), the 120 V circuit, and the parts other runs price.", "",
          "| Row | What | Cost low / expected / high, $ | Lead days low / expected / high | Safety |",
          "|---|---|---|---|---|"]
    for grp in PURCHASE:
        for i in grp:
            x = by_id[i]
            md.append(f"| {i} | {LABEL[i]} | {float(x['cost_low_usd'] or 0):,.0f} / "
                      f"{float(x['cost_exp_usd'] or 0):,.0f} / {float(x['cost_high_usd'] or 0):,.0f} | "
                      f"{x['lead_days_low']} / {x['lead_days_exp']} / {x['lead_days_high']} | {x['safety_pass']} |")
    (c, d), (c2, d2) = tot(PURCHASE[0]), tot(PURCHASE[0] + PURCHASE[1])
    md += ["", f"- **Laser, collimator, head, lens and card:** ${c[0]:,.0f} / ${c[1]:,.0f} / ${c[2]:,.0f}, "
               f"{d[0]:.0f} / {d[1]:.0f} / {d[2]:.0f} days.",
           f"- **With the NIR II slides:** ${c2[0]:,.0f} / ${c2[1]:,.0f} / ${c2[2]:,.0f}, "
           f"{d2[0]:.0f} / {d2[1]:.0f} / {d2[2]:.0f} days."]
    md += ["", "## Before ordering", "",
           "From the README's questions and conditions (nothing here has been asked or sent):", "",
           "- **LO-LAS-02, sold as is:** ask the seller what caused the \"Error: Fiber Interlock\" on its display in "
           "one photo, and whether it clears with the collimator connected; for a photo of the fiber's end (the "
           "collimator, 5 mm if IPG's standard) and its window; its hours, and whether it was seen lasing, with a "
           "power reading; and the mains cord's length. The cord ends bare, so an electrician fits a NEMA 5-20P (a "
           "6-20P on plan C's 208 V). Its label reads 1,250 VA: 10.4 A at 120 V.",
           "- **LO-HEAD-01:** ask the focal length of the lens in its input turret, and whether both axes were seen "
           "moving. The spots and back-reflection margins assume IPG's collimated 5 mm beam into the head, so "
           "check with the guide laser that the beam leaves the turret collimated, or take the lens out. The "
           "focus and spot at power come from S2's focus ladder, in the closed box.",
           "- **LO-LENS-01:** ask for photos of both faces (scratches or burn marks) and its reflectance at "
           "1070-1080 nm (it is coated for 1064 nm).",
           "- **LO-CARD-01:** check the PC can run SCANLAB's RTC4 driver, and install it before the card arrives: "
           "its current package lists Windows 10, 8 and 7, not 11.",
           "- **Facilities:** two 120 V 20 A circuits (or the controls run's plan C at 208 V); and for the "
           "recirculator, whether it may share 1PA-12 with the laser (16.02 A by the Seoul unit's label, just over "
           "16 A), with the PC and monitor on the counter circuit 1PA-20 (the controls run's "
           "`EL-CIRC-BORROW-RECIRC`); otherwise, and on plan C, it goes on 1PA-20, a GFCI circuit whose trip stops "
           "the build.",
           "- **At S2, in the closed box:** measure the laser's output at 100 % into the dump (the controls run's "
           "`ftctl` checks each program against it). On arrival, check only what needs no emission. The "
           "recommended defocused set needs the full 300 W at the laser, 261 W at the powder with the optics as "
           "drawn."]
    (HERE / "out" / "purchase.md").write_text("\n".join(md) + "\n")


if __name__ == "__main__":
    main()
