"""Subsystem report for CuDED-1's powder feeders and gas (issue 518).

Writes out/feeders-gas.md and out/feeders-gas.json (heel, powder lines, weighing-feeder load, loading heights, gas
panel room, footprint) and out/vendor-feeders-gas.json, the list of vendor files that fidelity.py adds to FIDELITY.md.

Run after model.py and checks.py, both variants:
    python custom-ded/cad/model.py && python custom-ded/cad/model.py --variant rack
    python custom-ded/cad/checks.py && python custom-ded/cad/checks.py --variant rack
    python custom-ded/cad/feeders_gas_report.py && python custom-ded/cad/fidelity.py
"""
from __future__ import annotations

import json
import math
import pathlib
import re
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import feeders_gas as FG          # noqa: E402
import feeders_gas_flow as FL     # noqa: E402
import model as M                 # noqa: E402

OUT = HERE / "out"
MINE = ("feed", "gas")            # this subsystem's parts.json subsystems
# Powder-path parts that model.head_parts() builds with subsystem "feed": they ride on the head and are left to the
# head's reconstruction (issue 518's report lists them as a hand-off).
HEAD_SIDE = ("Powder distributor ring", "Powder hoses, ring to jets", "Powder hose, plate gland to ring",
             "Plate gland")


def is_mine(p):
    return p["subsystem"] in MINE and not p["name"].startswith(HEAD_SIDE)

# Bought disc feeders (BOM H03): the NTO unit's hopper bottom is unknown, so the heel is bracketed by the hopper
# bottoms disc feeders use. Inner radius 60 mm: the class proxy's 3 L hopper tube (Raycham RC-PGF-S, scaled 128 mm
# OD, 4 mm wall: estimate). Outlet radius, outlet gap and outlet tube: estimates.
BOUGHT = {"R": 60.0, "r0": 4.0, "gap": 1.0, "tube": 20.0, "vol_ml": 3000.0}
BOUGHT_CASES = [
    ("cone at mass flow (15 deg half-angle)", dict(theta=15.0)),
    ("60 deg cone (30 deg half-angle), funnel flow", dict(theta=30.0)),
    ("flat bottom, stirrer with a 1 mm blade gap", dict(theta=90.0, stirrer_gap=1.0)),
    ("flat bottom, stirrer with a 2 mm blade gap", dict(theta=90.0, stirrer_gap=2.0)),
    ("flat bottom, no stirrer", dict(theta=90.0)),
]
# Published cabinet sizes the NTO unit could have (W x D x H mm, hoppers per cabinet), all read 2026-12-17:
CANDIDATES = [
    ("Raycham RC-PGF-S (the CAD's class proxy)", 351.0, 450.0, 1000.0, 1,
     "https://www.raycham.com/index.php?c=show&id=57"),
    ("Raycham RC-PGF-D (70 x 50 x 140 cm)", 500.0, 700.0, 1400.0, 2, "https://www.raycham.com/index.php?c=show&id=27"),
    ("Guosheng touch-screen PLC feeder, one tube (533 x 480 x 1617 mm, 75 kg)", 533.0, 480.0, 1617.0, 1,
     "https://www.guoshenglaser.com/laser-equipment-accessories/powder-feeder.html"),
    ("Greenstone dual-hopper feeder (647 x 671 x 1389-1502 mm)", 647.0, 671.0, 1502.0, 2,
     "https://www.greenstone-tech.com/machinery-equipment/dual-hopper-powder-feeder-for-laser-cladding-and-ded-"
     "additive-manufacturing/"),
    ("Oerlikon Metco Twin 150 (645 x 622 x 1733 mm, 110 kg)", 645.0, 622.0, 1733.0, 2,
     "https://www.metcojoiningcladding.com/ecoma/files/DSE-0122_Twin150-LC_EN.pdf"),
    # added by the retry run, read 2026-12-17 07:08-07:10Z (W x D x H as each maker gives it)
    ("Greenstone PVS modular single-tube feeder (250 x 290 x 945 mm, 3 or 9 L)", 250.0, 290.0, 945.0, 1,
     "https://www.greenstone-tech.com/machinery-equipment/pvs-integrated-powder-feeder/"),
    ("Greenstone PVS integrated cabinet (535 x 480 x 1400 mm, 3 L)", 535.0, 480.0, 1400.0, 1,
     "https://www.greenstone-tech.com/machinery-equipment/pvs-integrated-powder-feeder/"),
    ("Qingdao Xinghe Keer monocular feeder (600 x 500 x 1400 mm, 4 L)", 600.0, 500.0, 1400.0, 1,
     "https://www.miningmachine-xhke.com/laser-cladding-powder-feeder.html"),
    ("Qingdao Xinghe Keer binocular feeder (500 x 570 x 1300 mm, 2 x 1.5 L)", 500.0, 570.0, 1300.0, 2,
     "https://www.miningmachine-xhke.com/laser-cladding-powder-feeder.html"),
    ("Suzhou Nistar PFM01, single hopper (360 x 480 x 1355 mm, listed at US$7,800)", 360.0, 480.0, 1355.0, 1,
     "https://www.made-in-china.com/showroom/886aef4cb417e822/product-detailrpLYVyvKSFkd/"
     "China-Rotary-Disk-Pneumatic-Powder-Feeder-Pem01.html"),
    # read 2026-12-17 08:42Z: Guosheng lists 1 or 2 tubes in the same cabinet ("Powder tube quantity 1/2"), and
    # Demark, the NTO head's reseller, sells the two-tube one as its laser cladding powder conveyor
    ("Guosheng-size two-tube feeder, sold by Demark (533 x 480 x 1617 mm, 75 kg, 2 x 6 L)", 533.0, 480.0, 1617.0, 2,
     "https://www.demarkchina.cn/laser-surface-treatmenta/laser-cladding-head/laser-cladding-powder-conveyor.html"),
]
# Floor zone for the cabinets (model.py and feeders_gas.LAY): X from the right side skin (1000, +10 mm) to the robot
# scene (X >= 1700, -10 mm); Y from behind the weighing stand (Y -40, +10 mm) to the gas panel's back line (Y 1066).
# Anything taller than the O2 analyzer's underside (Z 1250) must start past the mixer (X 1110 + 25 mm radius).
ZONE = {"x0": 1010.0, "x1": 1690.0, "y0": -30.0, "y1": 1066.0, "tall_z": 1250.0, "tall_x0": 1135.0}
FEED_G_MIN = 2.0                  # build feed rate for the holdup line (estimate, as in feeders_gas_flow's notes)
CELL_KG = 5.0                     # TAL220B 5 kg rating (SparkFun SEN-14729)
LOT_KG = 0.5                      # atomizer lot (feeders_gas_flow SRC_FLOW["lot"])
PLUG_ROOM = FG.ALICAT["plug_room"]


def study_heel_g():
    """HEEL_G from custom-ded/lab-fit/feedstock_use.py, read as text (importing it runs the study)."""
    txt = (HERE.parent / "lab-fit" / "feedstock_use.py").read_text()
    m = re.search(r"^HEEL_G\s*=\s*([0-9.]+)", txt, re.M)
    return float(m.group(1)) if m else float("nan")


def heel_rows():
    rows = []
    wf = FG.wf_hopper_dict()
    for which, lab in zip((0, 1, 2), ("low", "expected", "high")):
        h = FL.heel(wf, which)
        rows.append({"feeder": "weighing feeder (designed here)", "case": f"15 deg cone, {lab} powder", **h})
    for lab, kw in BOUGHT_CASES:
        hop = dict(BOUGHT, **kw)
        for which, wl in zip((0, 1, 2), ("low", "expected", "high")):
            h = FL.heel(hop, which)
            rows.append({"feeder": "bought disc feeder (estimate)", "case": f"{lab}, {wl} powder", **h})
    return rows


def bbox_of(parts, pred):
    bb = [p["bbox_mm"] for p in parts if pred(p) and p.get("bbox_mm")]
    if not bb:
        return None
    lo = [min(b[0][i] for b in bb) for i in range(3)]
    hi = [max(b[1][i] for b in bb) for i in range(3)]
    return [lo, hi]


def nearest(ref, parts, outdir, n=3):
    """The n parts nearest to `ref` by mesh distance (python-fcl on the exported STLs), mm."""
    import fcl
    import trimesh

    def obj(p):
        m = trimesh.load(outdir / p["file"], force="mesh")
        bvh = fcl.BVHModel()
        bvh.beginModel(len(m.vertices), len(m.faces))
        bvh.addSubModel(np.asarray(m.vertices, float), np.asarray(m.faces, np.int32))
        bvh.endModel()
        return fcl.CollisionObject(bvh, fcl.Transform())
    o_ref, out = obj(ref), []
    for p in parts:
        if not p.get("file"):
            continue
        d = fcl.distance(o_ref, obj(p), fcl.DistanceRequest(), fcl.DistanceResult())
        out.append((max(d, 0.0), p["name"]))
    return [{"part": nm, "gap_mm": round(d, 1)} for d, nm in sorted(out)[:n]]


def box_gap(a, b):
    """Distance between two axis-aligned boxes (0 if they overlap)."""
    d = [max(0.0, a[0][i] - b[1][i], b[0][i] - a[1][i]) for i in range(3)]
    return math.sqrt(sum(x * x for x in d))


def load_parts(variant=None):
    f = OUT / ("variant-rack" if variant else "") / "parts.json"
    return json.loads(f.read_text())["parts"]


def load_checks(variant=None):
    f = OUT / ("variant-rack" if variant else "") / "checks.json"
    return json.loads(f.read_text()) if f.exists() else {}


def clash_total(checks):
    """Clashes over every build state in a checks.json (None if the clash check has not run)."""
    s = (checks.get("clash") or {}).get("summary") or []
    return {"clashes": sum(x["clashes"] for x in s), "states": len([x for x in s if x["parts"]]),
            "contacts": sum(x["contacts"] for x in s)} if s else None


def fmt(x, nd=1):
    return "-" if x is None else f"{x:,.{nd}f}"


def main():
    res = {}
    parts = load_parts()
    mine = [p for p in parts if is_mine(p)]
    res["head_side"] = [(p["name"], p["grade"]) for p in parts if p["subsystem"] in MINE and not is_mine(p)]
    grades = {}
    for p in mine:
        grades[p["grade"]] = grades.get(p["grade"], 0) + 1
    res["grades"] = grades
    res["d_parts"] = [p["name"] for p in mine if p["grade"] == "D"]
    res["mass_kg"] = round(sum(p["mass_kg"] for p in mine), 1)

    # ---------------------------------------------------------------- heel
    rows = heel_rows()
    res["heel"] = [{k: (round(v, 3) if isinstance(v, float) else v) for k, v in r.items()} for r in rows]
    res["study_heel_g"] = study_heel_g()
    wf = FG.wf_hopper_dict()
    res["weighing_hopper_ml"] = round(wf["vol_ml"], 1)

    # ---------------------------------------------------------------- weighing feeder
    lv = FG.wf_levels()
    stand_top = FG.LAY["wf_stand"][4]
    _, info = FG.weighing_feeder(M, (FG.LAY["wf_origin"][0], FG.LAY["wf_origin"][1], stand_top), 5)
    full_g = wf["vol_ml"] * FL.p("bulk_g_cm3", 1)
    res["weighing"] = {
        "weighed_kg": round(info["weighed_kg"], 2),
        "weighed_parts": info["weighed_parts"],
        "cell_kg": CELL_KG,
        "load_with_lot_pct": round(100 * (info["weighed_kg"] + LOT_KG) / CELL_KG),
        "full_hopper_g": round(full_g),
        "load_full_pct": round(100 * (info["weighed_kg"] + full_g / 1000) / CELL_KG),
        "loop_min_r_mm": {k: round(v, 1) for k, v in info["loop_min_r"].items()},
        "cap_top_z": round(stand_top + lv["cap1"], 1),
        "levels": {k: round(v, 1) for k, v in lv.items()},
    }

    # ---------------------------------------------------------------- cabinets
    cz = FG.cabinet_levels()
    res["cabinet"] = {"lid_z": round(cz["caphi1"], 1), "knob_z": round(cz["knob1"], 1),
                      "outlet_z": round(cz["outlet"], 1), "w": FG.CAB["w"], "d": FG.CAB["d"], "h": FG.CAB["h"]}

    # ---------------------------------------------------------------- gas panel room
    g, a = FG.GP, FG.ALICAT
    conn_h = a["conn"][2]
    row0_top = g["shelves_v"][0] + a["10"]["H"] + conn_h
    row1_top = g["shelves_v"][1] + a["50"]["H"] + conn_h
    hex_r = FG.KQ2E06["hex"] / 2 / math.cos(math.pi / 6)
    res["panel"] = {
        "plug_room_row1_mm": round((g["shelves_v"][1] - 3.0) - row0_top, 1),
        "plug_room_row2_mm": round((g["outlet_v"] - hex_r) - row1_top, 1),
        "plug_room_needed_mm": PLUG_ROOM,
        "free_on_shelf2_mm": round(g["shelf_u"][1] - (g["mfc"][3][1] + a["50"]["W"]), 1),
    }

    # ---------------------------------------------------------------- room for the real NTO size
    fit = []
    for lab, wdt, dep, hgt, hop, url in CANDIDATES:
        n = 2 if hop == 1 else 1                  # two single-hopper cabinets, or one dual-hopper cabinet
        x0 = ZONE["tall_x0"] if hgt > ZONE["tall_z"] else ZONE["x0"]
        best = None
        for along_x, along_y in ((dep, wdt), (wdt, dep)):          # either side may face the machine
            if x0 + along_x <= ZONE["x1"] and n * along_y <= ZONE["y1"] - ZONE["y0"]:
                best = (along_x, along_y)
                break
        fit.append({"unit": lab, "w": wdt, "d": dep, "h": hgt, "cabinets": n, "x0": x0,
                    "fits": best is not None, "url": url,
                    "x_used": None if not best else [x0, x0 + best[0]],
                    "y_used": None if not best else n * best[1]})
    res["fit"] = fit

    # ---------------------------------------------------------------- footprint, O2 analyzer
    machine = [p for p in parts if p["state"] <= 7]
    allbb = bbox_of(machine, lambda p: True)
    others = bbox_of(machine, lambda p: not is_mine(p))
    res["footprint"] = {"all": allbb, "without_feeders_gas": others,
                        "gas_panel": bbox_of(machine, lambda p: p["name"].startswith("Gas panel")
                                             and " line to " not in p["name"]),
                        "weighing": bbox_of(machine, lambda p: p["name"].startswith("Weighing feeder")
                                            and "hose" not in p["name"]),
                        "cabinets": bbox_of(machine, lambda p: p["name"].startswith("Powder feeder")
                                            and "hose" not in p["name"])}
    o2 = [p for p in parts if p["name"].startswith("O2 analyzer")]
    if o2:
        res["o2_gap"] = nearest(o2[0], mine, OUT)

    # ---------------------------------------------------------------- carrier lines, panel to feeders
    res["carrier_lines"] = []
    for bulk, target, pts in FG.carrier_lines(M):
        res["carrier_lines"].append({"bulkhead": bulk, "to": target, "length_mm": round(FG.polyline_length(pts)),
                                     "min_radius_mm": round(float(np.min(M.radii_along(pts))), 1)})
    near = {}
    for var in (None, "rack"):
        ps = load_parts(var)
        line = [p for p in ps if p["name"].startswith("Gas panel: carrier 3")]
        hose = [p for p in ps if p["name"].startswith("Weighing feeder hose to the mixer")]
        if line and hose:
            near[var or "baseline"] = nearest(line[0], hose, OUT / ("variant-rack" if var else ""), n=1)[0]["gap_mm"]
    res["carrier3_vs_powder_hose_mm"] = near

    # ---------------------------------------------------------------- powder lines (from checks.py)
    cb, cr = load_checks(), load_checks("rack")
    res["lines"] = (cb.get("bend") or {}).get("powder_lines", [])
    res["lines_rack"] = (cr.get("bend") or {}).get("powder_lines", [])
    for L in (res["lines"], res["lines_rack"]):
        for r in L:
            r["holdup_g"] = round(FL.holdup_g(FEED_G_MIN, r["transit_s"]), 3)
    res["clash"] = {k: clash_total(v) for k, v in (("baseline", cb), ("rack", cr))}
    res["gas"] = {"carrier_l_min": FG.CARRIER_L_MIN, "id_mm": FG.LAY["hose_od"] - 2.0,
                  "speed_m_s": round(FL.line_speed(FG.CARRIER_L_MIN, FG.LAY["hose_od"] - 2.0), 2),
                  "re": round(FL.reynolds(FG.CARRIER_L_MIN, FG.LAY["hose_od"] - 2.0))}

    res["plumbing"] = FL.panel_plumbing(FG.CARRIER_L_MIN)

    (OUT / "feeders-gas.json").write_text(json.dumps(res, indent=1, default=str))
    (OUT / "vendor-feeders-gas.json").write_text(json.dumps([list(v) for v in FG.VENDOR_FG], indent=1))
    (OUT / "feeders-gas.md").write_text(render(res))
    print("wrote out/feeders-gas.md, out/feeders-gas.json, out/vendor-feeders-gas.json")


def render(r):
    w, c, pn = r["weighing"], r["cabinet"], r["panel"]
    L = ["# CuDED-1 powder feeders and gas: subsystem report (issue 518)", "",
         "Generated by `custom-ded/cad/feeders_gas_report.py` from `feeders_gas.py`, `feeders_gas_flow.py` and the "
         "outputs of `model.py` and `checks.py` (both variants). World mm, baseline frame unless stated.", ""]

    # parts
    gtxt = ", ".join(f"{k} {v}" for k, v in sorted(r["grades"].items()))
    L += ["## Parts", "",
          f"{sum(r['grades'].values())} parts, {r['mass_kg']} kg; grades {gtxt}. Grades and sources per part are in "
          "`FIDELITY.md`.", ""]
    if r["d_parts"]:
        L += ["Still D: " + "; ".join(r["d_parts"]) + ". These are the two bought disc feeders (BOM H03), drawn "
              "as a class proxy (Raycham RC-PGF-S, the maker's 35 x 45 x 100 cm) because the NTO listing could "
              "not be read; see `feeders-gas/README.md`.", ""]
    if r["head_side"]:
        L += ["Not counted above: " + "; ".join(f"{n} ({g})" for n, g in r["head_side"]) + ". `model.head_parts()` "
              "builds these with the head and they ride on it, so they are left to the head's reconstruction (the "
              "main hose ends at the plate gland elbow).", ""]

    # heel
    L += ["## Heel each hopper leaves", "",
          "Model: `feeders_gas_flow.heel()`. Wall heel from the drained angle of repose and the wall friction "
          "(zero once the wall is steeper than the wall friction angle + 5 deg), disc heap under the outlet, and "
          "the tail (powder in the outlet tube, which still feeds out at a falling rate). Powder cases: bulk "
          "density 4.2 / 4.45 / 4.7 g/cm3, repose 13.7 / 20.1 / 35 deg, wall friction 20 / 25 / 30 deg (sources in "
          "`feeders_gas_flow.SRC_FLOW`; 35 deg and 4.7 g/cm3 are estimates).", "",
          f"The feedstock study (`custom-ded/lab-fit/feedstock_use.py`) assumes HEEL_G = {r['study_heel_g']:.0f} g "
          "per hopper (estimate).", "",
          "Each cell is the expected powder, with the low and high powder cases in brackets. Mass flow: whether "
          "the cone is at least 3 deg steeper than the Arnold-McLean limit (shown) for the expected powder.", "",
          "| Feeder | Hopper bottom | Wall heel (g) | Disc heap (g) | Heel (g) | Tail (g) | Mass flow (limit) |",
          "|---|---|---:|---:|---:|---:|---|"]
    groups = {}
    for h in r["heel"]:
        groups.setdefault((h["feeder"], h["case"].rsplit(", ", 1)[0]), []).append(h)

    def rng(hs, k, nd=None):
        lo, ex, hi = (h[k] for h in hs)
        nd = nd if nd is not None else (2 if max(lo, ex, hi) < 1 else 1 if max(lo, ex, hi) < 100 else 0)
        if round(lo, nd) == round(ex, nd) == round(hi, nd):
            return fmt(ex, nd)
        return f"{fmt(ex, nd)} ({fmt(min(lo, hi), nd)}-{fmt(max(lo, hi), nd)})"
    for (feeder, case), hs in groups.items():
        ex = hs[1]
        L.append(f"| {feeder} | {case} | {rng(hs, 'wall_g')} | {rng(hs, 'heap_g')} | "
                 f"{rng(hs, 'heel_g')} | {rng(hs, 'tail_g')} | {'yes' if ex['mass_flow'] else 'no'} "
                 f"({ex['mass_flow_limit_deg']:.1f} deg) |")
    wfe = [h for h in r["heel"] if h["feeder"].startswith("weighing")]
    stir = [h for h in r["heel"] if "1 mm blade" in h["case"] and "expected" in h["case"]][0]
    flat = [h for h in r["heel"] if "no stirrer" in h["case"] and "expected" in h["case"]][0]
    L += ["",
          f"- **Weighing feeder:** {max(h['heel_g'] for h in wfe):.2f} g of "
          f"heel (the heap under a 6 mm outlet 0.3 mm over the disc) plus a {min(h['tail_g'] for h in wfe):.1f}-"
          f"{max(h['tail_g'] for h in wfe):.1f} g tail. The 15 deg cone is steeper than the wall friction in every "
          "case, so no wall heel; it is in mass flow for the low and expected powder and in funnel flow for the "
          "high case (which still drains).",
          f"- **Bought feeders:** about 0 g (cone at mass flow) to {stir['heel_g']:.0f} g (flat bottom swept by a "
          f"stirrer with a 1 mm blade gap) for the expected powder, and {flat['heel_g']:.0f} g if a flat bottom "
          "had no stirrer. The study's 30 g sits inside that range; the NTO unit's hopper bottom decides it "
          "(open question in the README).",
          f"- **Line holdup** at {FEED_G_MIN:.0f} g/min (estimate): the in-flight powder in each line, the Holdup "
          "column of the next table; the end-of-run purge clears it.", ""]

    # lines
    g = r["gas"]
    L += ["## Powder lines", "",
          f"Antistatic polyurethane 6 x 4 mm (SMC TAU0604). Carrier argon {g['carrier_l_min']:.0f} L/min per line "
          f"(estimate) gives {g['speed_m_s']} m/s in the 4 mm bore (Re {g['re']:,}); transit uses a particle slip "
          "of 0.8 (estimate). Design rule: no bend under R 100 mm (estimate; SMC's 15 mm is a kink limit, not a "
          "powder-flow limit). On `main` before this PR the main hose's tightest bend was 159 mm and the feeders "
          "sat on a shelf outside the frame.", ""]
    for title, rows in (("Baseline", r["lines"]), ("Rack variant", r["lines_rack"])):
        if not rows:
            L += [f"{title}: run `checks.py` first.", ""]
            continue
        L += [f"**{title}**", "", "| Line | Min. radius (mm) | Length (mm) | Rise (mm) | Transit (s) | "
              "Holdup (g) | R >= 100 |", "|---|---:|---:|---:|---:|---:|---|"]
        for x in rows:
            L.append(f"| {x['line']} | {x['min_radius_mm']} | {x['length_mm']:,} | {x['rise_mm']} | "
                     f"{x['transit_s']} | {x['holdup_g']} | {'ok' if x['ok_100'] else 'NO'} |")
        L.append("")
    L += ["The main hose's tightest point is its fixed bend over the top rail (R 110, a filleted route). The "
          "S-span to the head flexes with Z; its own minimum is in `checks.md` (d).", ""]

    # weighing feeder
    L += ["## Weighing feeder", "",
          f"The whole feeder module (plate, stepper, disc, housing, lid, hopper, cap and the powder) rests on one "
          f"TAL220B cell ({w['cell_kg']:.0f} kg), so the carrier gas's drag and pressure act inside the weighed "
          "body; only the two slack hose loops cross from the weighed to the fixed side (loss-in-weight practice, "
          "see the README).", "",
          f"- Weighed module: {w['weighed_kg']} kg; with a {LOT_KG} kg lot the cell carries "
          f"{w['load_with_lot_pct']}% of its rating, and {w['load_full_pct']}% with the hopper full "
          f"({r['weighing_hopper_ml']} mL, about {w['full_hopper_g']} g at 4.45 g/cm3).",
          f"- Slack loops: powder loop min. radius {w['loop_min_r_mm']['powder']} mm; carrier-gas loop "
          f"{w['loop_min_r_mm']['gas']} mm (gas only, so the powder rule does not apply; SMC's minimum for TU0604 "
          "is 15 mm).",
          f"- Overload stops 1 mm under the module plate at two corners.",
          f"- Loading height (top of the hopper cap): Z {w['cap_top_z']:.0f} mm on its {FG.LAY['wf_stand'][4]:.0f} mm "
          "stand.", ""]

    # cabinets
    L += ["## Bought feeders (class proxy)", "",
          f"{c['w']:.0f} W x {c['d']:.0f} D x {c['h']:.0f} H mm cabinets on casters, on the floor at the right side. "
          f"Hopper lid at Z {c['lid_z']:.0f}, knob at Z {c['knob_z']:.0f}, outlet at Z {c['outlet_z']:.0f}. On the "
          f"old Z 1450 shelf the lid would have been at Z {1450 + c['lid_z']:.0f}.", ""]

    L += ["**Room for the real NTO size.** The listing gives no size, so the floor zone is checked against "
          "published cabinets (W x D x H; two single-hopper cabinets or one dual-hopper cabinet). Zone: X "
          f"{ZONE['x0']:.0f}-{ZONE['x1']:.0f} (right side skin to the robot scene), Y {ZONE['y0']:.0f} to "
          f"{ZONE['y1']:.0f} (behind the weighing stand to the gas panel's back line); a unit taller than Z "
          f"{ZONE['tall_z']:.0f} must start at X {ZONE['tall_x0']:.0f} or more to clear the O2 analyzer, the mixer "
          "and the hoses. Arithmetic on boxes, not a CAD check: the hose routes would change with the outlet "
          "positions.", "",
          "| Unit | Cabinets | Fits | X used | Y used (mm) |", "|---|---:|---|---|---:|"]
    for x in r["fit"]:
        L.append(f"| [{x['unit']}]({x['url']}) | {x['cabinets']} | {'yes' if x['fits'] else 'no'} | "
                 + (f"{x['x_used'][0]:.0f}-{x['x_used'][1]:.0f} | {x['y_used']:.0f} |" if x["fits"] else "- | - |"))
    L += ["", f"{sum(x['fits'] for x in r['fit'])} of the {len(r['fit'])} published units fit. The NTO family's own "
          "double-barrel cabinet, on its reseller's page (FIDELITY.md, vendor files), scales to about 455 mm wide "
          "over its side rotameters and 0.83-0.9 m to the hopper caps (about 1.45 mm/px from an assumed 7 in. "
          "screen, estimate); its depth is not visible. One such cabinet would fit the zone in either orientation "
          "if it is less than 680 mm deep. It is not confirmed as the H03 unit, which may have one hopper or two. "
          "Demark's own powder-conveyor page gives a size, 533 x 480 x 1617 mm, but its photo shows a different "
          "cabinet: the gray Guosheng-style one, which Guosheng sells with one tube or two.",
          ""]

    # carrier lines
    L += ["## Carrier lines, panel to feeders", "",
          "6 x 4 mm polyurethane (SMC TU0604, minimum bend radius 15 mm). From the bulkhead unions' backs they run in "
          f"the 40 mm gap behind the panel (Y {FG.LAY['carrier_y']:.0f}), down the back-right corner outside the frame "
          f"and along the right side at Z {FG.LAY['carrier_z']:.0f} (clips to the frame not drawn) to an inlet on each "
          "cabinet's back face (position an estimate) and up to the weighing feeder's clip post. The shield and purge "
          "lines go into the chamber and are left to the chamber's and head's reconstructions.", "",
          "| Line | To | Length (mm) | Min. radius (mm) |", "|---|---|---:|---:|"]
    for x in r["carrier_lines"]:
        L.append(f"| {x['bulkhead']} | {x['to']} | {x['length_mm']:,} | {x['min_radius_mm']} |")
    if r.get("carrier3_vs_powder_hose_mm"):
        L += ["", "Carrier line 3 passes under the weighing feeder's powder hose, which arcs over the gas port: "
              + ", ".join(f"{v} mm clear ({k})" for k, v in r["carrier3_vs_powder_hose_mm"].items()) + "."]
    L.append("")

    # panel
    L += ["## Gas panel", "",
          f"On the back face, 40 mm standoffs off the lower-bay back skin. Room over each MFC's connector: "
          f"{pn['plug_room_row1_mm']} mm (shelf 1, under shelf 2) and {pn['plug_room_row2_mm']} mm (shelf 2, under "
          f"the bulkhead row), against about {pn['plug_room_needed_mm']:.0f} mm for a plug and its cable bend "
          f"(estimate). Shelf 2 has {pn['free_on_shelf2_mm']:.0f} mm free for two more MFCs.", ""]

    # panel plumbing
    pl = r["plumbing"]
    L += ["## Gas panel plumbing (sized, not drawn)", "",
          f"Argon at the regulator's {pl['set_bar_g']} bar gauge set point (60 psig, estimate), 20 C. Speed is the "
          "mean speed at line pressure; pressure drop is per meter of straight smooth tube (Darcy, Blasius when "
          "turbulent). Argon properties from NIST (`feeders_gas_flow.SRC_FLOW`).", "",
          "| Case | Tube | Min. bend R (mm) | Speed (m/s) | Re | Drop (bar/m) |", "|---|---|---|---|---|---|"]
    L += [f"| {x['case']} | {x['tube']} | {x['bend_r_mm']:.0f} | {x['speed_m_s']} | {x['re']:,} | "
          f"{x['dp_bar_per_m']} |" for x in pl["rows"]]
    rm = pl["rmc_argon_l_min"]
    L += ["", f"- Each ASCO 8262H022 (Cv 0.52) drops {pl['valve_dp_bar']} bar ({pl['valve_dp_psi']} psi) at "
          f"{pl['q_max']:.0f} L/min of argon from {pl['valve_p1_bar_abs']} bar abs (Swagelok's gas equation); the "
          "main and purge valves are in series.",
          f"- {pl['q_max']:.0f} L/min of argon is {pl['air_equiv_scfh']} SCFH of air on a regulator chart (argon's "
          f"specific gravity {pl['g_ar']}). The GT350's 60 psig curve droops about {pl['droop_psi']:.0f} psi there "
          "(Victor's chart, read by eye).",
          f"- The purge rotameter's air scale reads {pl['rmc_factor']} of itself on argon: RMC-104 "
          f"{rm['RMC-104'][0]}-{rm['RMC-104'][1]} L/min, RMC-105 {rm['RMC-105'][0]}-{rm['RMC-105'][1]} L/min.", ""]

    # footprint and O2
    fp = r["footprint"]

    def bbtxt(b):
        return "-" if not b else (f"X {b[0][0]:.0f} to {b[1][0]:.0f}, Y {b[0][1]:.0f} to {b[1][1]:.0f}, "
                                  f"Z {b[0][2]:.0f} to {b[1][2]:.0f}")
    L += ["## Footprint", "",
          f"- Machine with feeders and gas (states 1-7): {bbtxt(fp['all'])}.",
          f"- Without this subsystem: {bbtxt(fp['without_feeders_gas'])}.",
          f"- Cabinet feeders: {bbtxt(fp['cabinets'])}.",
          f"- Weighing feeder and stand: {bbtxt(fp['weighing'])}.",
          f"- Gas panel: {bbtxt(fp['gas_panel'])}.", ""]
    if r.get("o2_gap"):
        L += ["The O2 analyzer (not this subsystem; a box outside the right side panel at Z 1250-1400) is "
              + ", ".join(f"{x['gap_mm']} mm from {x['part']}" for x in r["o2_gap"])
              + " (mesh distances).", ""]
    def cltxt(x):
        return "not run" if not x else f"{x['clashes']} in {x['states']} build states ({x['contacts']} designed contacts)"
    cl = r["clash"]
    L += ["## Checks", "", f"Clashes found by `checks.py`: baseline {cltxt(cl['baseline'])}; rack variant "
          f"{cltxt(cl['rack'])}. Designed contacts are excluded; this subsystem's are `feeders_gas.JOINTS_FG`.", ""]
    return "\n".join(L)


if __name__ == "__main__":
    main()
