"""The options of issue 388's bed-and-recoater study, and the rules that sum them into combinations.

Costs: purchase price x quantity, plus Utah sales tax at 7.45 % (Provo; fast-track/lean/prices.csv), plus shipping
where the listing shows none (an estimate, stated). Made pieces: the repo's quotes (fab/out/xometry-quotes.csv, quoted
2026-12-11; fast-track/lean/out/made-parts.csv for the routes the lean costing chose) with tax added. Lead days:
calendar days from the order to the part at BYU; for made pieces, from the quote date (2026-12-11) to the quoted
arrival. BYU hours: assembly, installation, alignment, wiring and the first checks, an estimate per option (stated).
"""
from __future__ import annotations

import csv
import datetime as dt
import json
import math
import pathlib

TAX = 0.0745
HERE = pathlib.Path(__file__).resolve().parent
FT = HERE.parents[1] / "fast-track"


def taxed(price, qty=1, ship=(0.0, 0.0)):
    b = price * qty * (1 + TAX)
    return (round(b + ship[0], 2), round(b + 0.5 * (ship[0] + ship[1]), 2), round(b + ship[1], 2))


def add(*cs):
    return tuple(round(sum(c[i] for c in cs), 2) for i in range(3))


def days(s, o="2026-12-11"):
    try:
        return (dt.date.fromisoformat(s[:10]) - dt.date.fromisoformat(o)).days
    except (ValueError, TypeError):
        return None


# ------------------------------------------------------------------------------------------------ made pieces -----
# Every route quoted for each made piece: (usd, arrives YYYY-MM-DD, route, lab hours at BYU). Quotes from 2026-12-11:
# fab/out/xometry-quotes.csv (Xometry least and fastest tiers, quantity as FT-1), quotes/quotes.csv (OSH Cut and
# SendCutSend flat versions; OSH Cut "ships" dates get 3 days of ground shipping to Provo, an estimate) and
# lean/out/made-parts.csv (the routes the lean costing chose). SendCutSend's CNC service (4 days) is left out for
# pieces with toleranced bores or grooves, because it takes no tolerance callouts.
ROUTES = {
    "MK-03": [(237.38, "2026-12-30", "Xometry least", 0.25), (405.37, "2026-12-22", "Xometry fastest", 0.25)],
    "MK-04": [(210.54, "2026-12-30", "Xometry least", 0.25), (688.70, "2026-12-21", "Xometry fastest", 0.25)],
    "MK-05": [(253.72, "2026-12-29", "Xometry least", 0.25), (693.99, "2026-12-28", "Xometry fastest", 0.25),
              (65.30, "2026-12-18", "OSH Cut flat, 3 business days (mill-finish top)", 1.0),
              (31.50, "2027-01-01", "OSH Cut flat, standby (mill-finish top)", 1.0)],
    "MK-06a": [(254.65, "2027-01-05", "Xometry least", 0.25), (1248.40, "2026-12-21", "Xometry fastest", 0.25)],
    "MK-06c": [(265.31, "2027-01-05", "Xometry least", 0.25), (752.44, "2026-12-30", "Xometry fastest", 0.25)],
    "MK-06d": [(216.78, "2027-01-04", "Xometry least", 0.25), (516.27, "2026-12-28", "Xometry fastest", 0.25)],
    "MK-07": [(192.75, "2026-12-30", "Xometry least", 0.25), (301.40, "2026-12-22", "Xometry fastest", 0.25),
              (514.01, "2026-12-18", "Xometry expedite (quote Q49-7105-8688)", 0.25)],
    # MK-15c's job (clamp the rod to the stage) done by a bought 1/2 in. flange-mount shaft clamp on a laser-cut adapter
    # plate: an estimate, not read (McMaster's prices are not shown to the runner); the AE sensor face and lead pocket
    # move to the adapter plate.
    "CLAMP": [(95.0, "2026-12-16", "bought flange-mount shaft clamp + OSH Cut adapter plate (estimate)", 1.5)],
    "MK-15c": [(244.28, "2026-12-30", "Xometry least", 0.25), (498.35, "2026-12-30", "Xometry fastest", 0.25)],
    "MK-16": [(24.27, "2026-12-18", "OSH Cut flat", 0.87)],
    "MK-03s": [(0.0, "2026-12-16", "lab: diamond saw, drill and lap (H4's Macor rod)", 2.18)],
    "MK-24": [(260.58, "2026-12-31", "Xometry least", 0.25), (495.18, "2026-12-23", "Xometry fastest", 0.25)],
    "MK-24s": [(0.0, "2026-12-16", "lab: Macor standoffs from H4's rod", 2.18)],
    "MK-25": [(235.37, "2027-01-05", "Xometry least", 0.25), (406.97, "2026-12-30", "Xometry fastest", 0.25)],
    "MK-26": [(244.31, "2026-12-31", "Xometry least", 0.25), (508.46, "2026-12-23", "Xometry fastest", 0.25),
              (50.92, "2026-12-15", "SendCutSend flat (4), mill-finish top", 1.0),
              (48.88, "2026-12-18", "OSH Cut flat (4), 3 business days", 1.0),
              (28.44, "2027-01-01", "OSH Cut flat (4), standby", 1.0)],
    "MK-30": [(161.85, "2026-12-31", "Xometry least", 0.25), (181.82, "2026-12-23", "Xometry fastest", 0.25),
              (31.97, "2026-12-18", "OSH Cut flat layers MK-30-1 + 4 x MK-30-2, screwed", 1.0)],
    "MK-29a": [(184.32, "2027-01-04", "Xometry least", 0.25), (281.19, "2026-12-28", "Xometry fastest", 0.25)],
    "MK-29b": [(234.75, "2027-01-04", "Xometry least", 0.25), (553.59, "2026-12-28", "Xometry fastest", 0.25)],
    "MK-29c": [(202.33, "2027-01-04", "Xometry least", 0.25), (340.10, "2026-12-28", "Xometry fastest", 0.25)],
    "MK-29d": [(12.88, "2026-12-18", "OSH Cut flat (2), 3 business days", 0.5), (156.88, "2026-12-31", "Xometry least", 0.25)],
}
QUOTE_DAY = "2026-12-11"


# Simplified-piece routes from the outsourced-parts run (issue 391, branch claude/pareto-outsourced-parts-20261212,
# options.csv rows MP-<piece>-S*-xometry-*): Xometry's instant quotes on pieces redrawn so a drill press or a file does
# what only one mill setup did. The T3's and the Ø25's rods take MK-06a-S2's quote: the vendor delivers the same plain
# tube, and BYU cuts each rod's own notches.
ROUTES['MK-03'] += [(521.55, '2026-12-18', "Xometry expedite, simplified MK-03-S: BYU drills the 5 side holes (issue 391's quote, read 2026-12-12)", 0.75), (353.53, '2026-12-23', "Xometry standard, simplified MK-03-S (issue 391's quote, read 2026-12-12)", 0.75)]
ROUTES['MK-04'] += [(548.26, '2026-12-18', "Xometry expedite, simplified MK-04-S (issue 391's quote, read 2026-12-12)", 0.5), (363.13, '2026-12-23', "Xometry standard, simplified MK-04-S (issue 391's quote, read 2026-12-12)", 0.5)]
ROUTES['MK-06a'] += [(599.43, '2026-12-18', "Xometry fastest card, MK-06a-S2: the tube cut, faced and polished; BYU cuts the 3 notches and the dimple (issue 391's quote, read 2026-12-12)", 1.5), (374.58, '2026-12-28', "Xometry standard card, MK-06a-S2 (issue 391's quote, read 2026-12-12)", 1.5)]
ROUTES['MK-06c'] += [(599.43, '2026-12-18', "MK-06a-S2's Xometry fastest card: the same plain 84.6 mm tube; BYU cuts the T3's 5 notches and the dimple (issue 391's quote, read 2026-12-12)", 2.0), (374.58, '2026-12-28', "MK-06a-S2's Xometry standard card, the same plain tube (issue 391's quote, read 2026-12-12)", 2.0)]
ROUTES['MK-06d'] += [(599.43, '2026-12-18', "MK-06a-S2's Xometry fastest card: the same plain 84.6 mm tube; BYU drills the dimple, no notches (issue 391's quote, read 2026-12-12)", 0.75), (374.58, '2026-12-28', "MK-06a-S2's Xometry standard card, the same plain tube (issue 391's quote, read 2026-12-12)", 0.75)]
ROUTES['MK-15c'] += [(661.76, '2026-12-18', "Xometry expedite, simplified MK-15c-S: BYU drills the clamp-screw hole and one M3 (issue 391's quote, read 2026-12-12)", 0.58), (404.76, '2026-12-28', "Xometry standard, simplified MK-15c-S (issue 391's quote, read 2026-12-12)", 0.58)]
ROUTES['MK-24'] += [(688.84, '2026-12-18', "Xometry expedite, simplified MK-24-S (issue 391's quote, read 2026-12-12)", 0.83), (415.45, '2026-12-23', "Xometry standard, simplified MK-24-S (issue 391's quote, read 2026-12-12)", 0.83)]
ROUTES['MK-25'] += [(750.82, '2026-12-18', "Xometry expedite, simplified MK-25-S: BYU drills and taps the set-screw hole (issue 391's quote, read 2026-12-12)", 0.5), (408.89, '2026-12-23', "Xometry standard, simplified MK-25-S (issue 391's quote, read 2026-12-12)", 0.5)]
ROUTES['MK-29c'] += [(529.12, '2026-12-18', "Xometry expedite, simplified MK-29c-S (issue 391's quote, read 2026-12-12)", 0.5), (301.85, '2026-12-23', "Xometry standard, simplified MK-29c-S (issue 391's quote, read 2026-12-12)", 0.5)]


ROUTE_ARG = {"least": "least", "fast": "fast", "clamp": "fast", "mid": "by:2026-12-28"}
SUFFIX = {"least": "", "fast": "-FAST", "clamp": "-CLAMP", "mid": "-MID"}


def made(pieces, route="least", scale=1.0, drop=()):
    """Sum the quoted made pieces on a route. 'least': find the date the cheapest route of every piece sets (the
    critical path), then take each piece's cheapest route that arrives by then. 'fast': the same with each piece's
    earliest route setting the date. scale: price factor for pieces scaled from a quoted one (estimate). drop: pieces
    left out (a bought stock plate in place of the machined heater plate). Returns cost (lo, exp, hi), lead days
    (lo, exp, hi) from the quote date, lab hours, notes."""
    ps = [p for p in pieces if p not in drop]
    if route == "least":
        due = max(min(ROUTES[p], key=lambda r: (r[0], r[1]))[1] for p in ps)
    elif route.startswith("by:"):
        due = max([route[3:]] + [min(ROUTES[p], key=lambda r: (r[1], r[0]))[1] for p in ps])
    else:
        due = max(min(ROUTES[p], key=lambda r: (r[1], r[0]))[1] for p in ps)
    tot, hours, notes = 0.0, 0.0, []
    for p in ps:
        best = min((r for r in ROUTES[p] if r[1] <= due), key=lambda r: (r[0], r[1]))
        tot += best[0] * scale
        hours += best[3]
        notes.append(f"{p} {best[2]} ${best[0]:.2f} by {best[1]}")
    c = tot * (1 + TAX)
    lead = days(due, QUOTE_DAY)
    return ((round(c, 2), round(c, 2), round(c * 1.10, 2)), (max(lead - 2, 2), lead, lead + 5), round(hours, 2),
            "; ".join(notes) + (f" (prices x{scale:g}, scaled from the T3's quotes: estimate)" if scale != 1.0 else ""))


# ------------------------------------------------------------------------------------------------ components -----
def components(R, xq, osh, PLATES):
    """Every component option, keyed by option_id. Each has 'row' (the shared CSV format) and 'attr' (what the
    combination rules use)."""
    C = {}

    def put(oid, kind, desc, vendor, pns, qty, cost, lead, hours, metrics, status, url="", read="", notes="",
            safety="yes", safety_notes="", **attr):
        C[oid] = dict(kind=kind, cost=cost, lead=lead, hours=hours, metrics=metrics, safety=safety, attr=attr,
                      row=dict(option_id=oid, area="bed_recoater", description=desc, vendor=vendor, part_numbers=pns,
                               qty=qty, cost_low_usd=f"{cost[0]:.2f}", cost_exp_usd=f"{cost[1]:.2f}",
                               cost_high_usd=f"{cost[2]:.2f}", lead_days_low=lead[0], lead_days_exp=lead[1],
                               lead_days_high=lead[2], byu_hours=hours, safety_pass=safety,
                               safety_notes=safety_notes, function_metrics=json.dumps(metrics, ensure_ascii=False),
                               status=status, source_url=url, read_utc=read, notes=notes))

    def r(key):
        return R[key]

    def rprice(key):
        return float(R[key]["price_usd"])

    def rlead(key):
        x = R[key]
        return (int(x["lead_days_low"]), int(x["lead_days_exp"]), int(x["lead_days_high"]))

    # ---------------------------------------------------------------- beds: plate, substrates, well, rod, gland ---
    seal_rope = taxed(1.0, 1, (60.0, 140.0))       # O-rings, fiberglass rope, Macor rod: parts.csv H4/H4b (estimate)
    for pid, p in PLATES.items():
        scale = _scale(pid)
        for route in ("least", "mid", "fast", "clamp"):
            pcs = _pieces(pid) if route != "clamp" else [x for x in _pieces(pid) if x != "MK-15c"] + ["CLAMP"]
            cost, lead, lab_h, nt = made(pcs, ROUTE_ARG[route], scale)
            cost = add(cost, seal_rope)
            st = "quote" if scale == 1.0 and route != "clamp" else "estimate"
            oid = f"BR-P-{pid}" + SUFFIX[route]
            area = (math.pi / 4 * p["d"] ** 2) if p["shape"] == "round" else p["a"] * p["b"]
            dims = f"Ø{p['d']:g} mm" if p["shape"] == "round" else f"{p['a']:g} x {p['b']:g} mm"
            put(oid, "plate",
                f"Bed {dims}: {p['note']}; substrates, heater plate, well block, rod, gland, rod-end block and overflow cup, "
                f"made pieces on the {dict(least='lowest-price', mid='cheapest-by-Dec-28', fast='fastest', clamp='fastest')[route]} quoted route"
                + (", with a bought flange-mount shaft clamp in place of the rod-end block MK-15c" if route == "clamp" else ""),
                "Xometry / SendCutSend / OSH Cut (quoted) + McMaster (seals, rope, Macor)", ", ".join(pcs), 1,
                cost, lead, round(lab_h + 3.0, 2),
                {"plate_size_mm": dims, "build_area_mm2": round(area), "coupons_first_build": p["build"],
                 "e8_bars_per_build": p["bars"], "density_cubes_per_build": p["cubes"]},
                st, notes=nt + ". Hours: the pieces' lab hand work (lean costing) + 3 h to fit the well, gland and rod "
                             "(estimate). Not included: the deck plate (MK-01), the gas nozzle and collector.",
                plate=pid, route=route)
    # bought plate stock cut by an outside shop or bought ground: substrates only
    put("BR-P-SUB-OSHCUT", "substrate",
        "Substrates laser-cut by OSH Cut from 1/4 in. 6061-T6 plate (the flat study's MK-05 route), mill-finish top",
        "OSH Cut", "MK-05 flat (10) / MK-26 flat (4)", 10, taxed(31.50, 1, (0, 35)), (5, 7, 18), 1.0,
        {"substrates": 10, "top_face": "mill finish, not ground"}, "quote",
        "https://www.oshcut.com", "2026-12-11", "fast-track/quotes/quotes.csv MK-05 flat: $31.50 for 10 'Ships by Dec 29 or "
        "sooner', $65.30 'Ships in 3 business days (Dec 15)'; MK-26 flat: $28.44 for 4 by Dec 29, $27.41 for 1 in 4 business "
        "days. Countersinks and the dowel holes from below are drilled at BYU (1 h). Flatness is the plate's, not ground.")
    put("BR-P-SUB-GROUND", "substrate",
        "Bought precision-ground 6061-T651 blank, 0.250 x 2.000 x 12.000 in, cut into two 112 x 50.8 substrates at BYU",
        "Zoro (TCI Precision Metals)", "GB-6061-0250-02-12", 2, taxed(rprice("zoro_tci_bar_2x12"), 2, (0, 15)),
        rlead("zoro_tci_bar_2x12"), 2.5,
        {"substrates": 4, "thickness_tolerance_in": 0.002, "width_mm": 50.8}, "estimate",
        r("zoro_tci_bar_2x12")["url"], r("zoro_tci_bar_2x12")["read_utc"], r("zoro_tci_bar_2x12")["notes"])

    # ---------------------------------------------------------------- piston drives --------------------------------
    bracket = taxed(95.02 + 103.40, 1, (0, 20))        # MK-15a/b flat (OSH Cut), lean costing
    def piston(oid, key, desc, rating, moment, travel, enc, hours, notes, extra=(0, 0, 0), status="quote"):
        cost = add(taxed(rprice(key), 1, (25.0, 60.0)), bracket, extra)
        put(oid, "piston", desc, r(key)["vendor"], r(key)["part_number"], 1, cost, rlead(key), hours,
            {"rated_load_N": rating, "moment_limit_Nm": moment, "travel_mm": travel, "stall_detection": enc},
            status, r(key)["url"], r(key)["read_utc"], notes, rating=rating, moment=moment, travel=travel, enc=enc)
    piston("BR-Z-VSR20E", "zaber_xvsr20a_e01", "Piston: Zaber X-VSR20A-E01 under the box floor (FT-1 as drawn)", 100, 3.0, 20,
           "encoder", 3.0, r("zaber_xvsr20a_e01")["notes"] + " Bracket MK-15a/b flat (OSH Cut, $198.42). Shipping $25-60 (estimate).")
    piston("BR-Z-VSR20", "zaber_xvsr20a", "Piston: Zaber X-VSR20A (no encoder)", 100, 3.0, 20, "none (open-loop stepper)",
           3.0, r("zaber_xvsr20a")["notes"])
    piston("BR-Z-VSR40", "zaber_xvsr40a", "Piston: Zaber X-VSR40A, 40 mm travel", 100, 3.0, 40, "none (open-loop stepper)",
           3.0, r("zaber_xvsr40a")["notes"])
    piston("BR-Z-MTS50", "thorlabs_kmts50e", "Piston: Thorlabs KMTS50E/M bundle (MTS50/M-Z8, KDC101, KPS101) mounted vertically",
           44, None, 50, "encoder (DC servo, Z8 actuator)", 4.0,
           r("thorlabs_kmts50e")["notes"] + " Plus the lean costing's junction box for the recoater's power ($20-50).",
           extra=taxed(35.0, 1, (-15.0, 15.0)))
    piston("BR-Z-MLJ250", "thorlabs_mlj250", "Piston: Thorlabs MLJ250/M motorized high-load lab jack", 196, None, 50,
           "not read", 4.0, r("thorlabs_mlj250")["notes"], status="quote")
    # MISUMI LX: no price without configuring; estimate
    cost = add(taxed(1.0, 1, (899.0, 1599.0)), bracket)
    put("BR-Z-LX", "piston", "Piston: MISUMI LX ball-screw actuator with an Oriental Motor class stepper, driver and controller, vertical",
        "MISUMI + Oriental Motor (estimate)", "LXR2605/LXR3005 class + stepper + driver", 1, cost, rlead("misumi_lx"), 14.0,
        {"rated_load_N": "about 100-200 (not read)", "travel_mm": 50, "stall_detection": "none unless an encoder is added",
         "repeatability_um": 5}, "estimate", r("misumi_lx")["url"], r("misumi_lx")["read_utc"],
        r("misumi_lx")["notes"] + " Hours: wiring, limit switches, homing, firmware (estimate).", rating=150, moment=None,
        travel=50, enc="none")
    cost = add(taxed(1.0, 1, (599.0, 1099.0)), bracket)
    put("BR-Z-IGUS", "piston", "Piston: igus drylin SHT lead-screw actuator with a NEMA 17 stepper and a dryve-class controller",
        "igus (estimate)", "SHT-12 + NEMA 17 + controller", 1, cost, rlead("igus_sht"), 14.0,
        {"rated_load_N": "not read", "travel_mm": 50, "stall_detection": "none"}, "estimate", r("igus_sht")["url"],
        r("igus_sht")["read_utc"], r("igus_sht")["notes"], rating=100, moment=None, travel=50, enc="none")
    # fixed plate, lifted recoater: the X-VSR20A lifts the recoater stage; no rod, gland or rod-end block
    cost = add(taxed(rprice("zaber_xvsr20a"), 1, (25.0, 60.0)), taxed(60.0, 1, (0, 40)))
    put("BR-Z-FIXED", "piston", "No piston: the plate is fixed and a Zaber X-VSR20A lifts the recoater stage 30 µm a layer",
        "Zaber", "X-VSR20A", 1, cost, rlead("zaber_xvsr20a"), 6.0,
        {"rated_load_N": 100, "lifted_N": "about 10 (stage, hopper, powder)", "max_build_height_mm_fixed_focus": 4,
         "note": "the powder surface climbs toward a fixed focus: beyond ±2 mm the spot grows past 12 %"},
        "estimate", r("zaber_xvsr20a")["url"], r("zaber_xvsr20a")["read_utc"],
        "Saves the rod, gland and rod-end block (about $690 of made pieces) but needs a riser bracket ($60-100, estimate); "
        "the gas nozzle and collector stay put while the powder surface climbs.", rating=100, moment=3.0, travel=20,
        enc="none", fixed=True)

    # ---------------------------------------------------------------- recoater stages ------------------------------
    sh = taxed(34.00 + 32.08 + 15.49, 1, (0, 15))       # shield MK-12, carriage bracket MK-08e, arm MK-08d (flat, lean)
    for oid, key, travel in (("BR-RS-LSM150", "zaber_xlsm150b", 152.4), ("BR-RS-LSM100", "zaber_xlsm100b", 101.6)):
        cost = add(taxed(rprice(key), 1, (25.0, 60.0)), taxed(112.0 + 46.0), sh)
        put(oid, "stage", f"Recoater stage: Zaber {r(key)['part_number']} in the box under its shield, with its 48 V "
            f"supply (shared with a Zaber piston), USB cable, carriage bracket and arm", "Zaber + OSH Cut",
            f"{r(key)['part_number']} + PS14S-48V37 + X-USBDC + MK-12, MK-08e, MK-08d", 1, cost, rlead(key), 3.0,
            {"travel_mm": travel, "thrust_N": 25, "pitch_moment_Nm": 4, "repeatability_um": 6, "speed_mm_s": 104},
            "quote", r(key)["url"], r(key)["read_utc"], r(key)["notes"], travel=travel)
    cost = add(taxed(1.0, 1, (899.0, 1599.0)), sh)
    put("BR-RS-LX", "stage", "Recoater stage: MISUMI LX ball-screw actuator with a stepper, driver and controller (a bought "
        "stage in place of the Zaber)", "MISUMI + Oriental Motor (estimate)", "LXR2605 class", 1, cost, rlead("misumi_lx"),
        14.0, {"travel_mm": 150, "repeatability_um": 5}, "estimate", r("misumi_lx")["url"], r("misumi_lx")["read_utc"],
        r("misumi_lx")["notes"], travel=150)

    # ---------------------------------------------------------------- spreaders ------------------------------------
    put("BR-SP-CORD", "spreader", "Spreader: 3 mm silicone cord in its clamp (FT-1 as drawn, Heriot-Watt's choice)",
        "McMaster (cord) + SendCutSend (clamp)", "silicone cord Ø3 + MK-08c/MK-28c", 1, taxed(4.73, 1, (8.0, 25.0)),
        (3, 5, 10), 0.7, {"tool": "cord"}, "estimate", notes="Clamp: lean costing MK-08c $4.73 (SendCutSend). Cord: "
        "McMaster high-temperature silicone cord $8-25 (estimate; McMaster needs a login).", dem="cord")
    put("BR-SP-HSS", "spreader", "Spreader: ground HSS blade with a full-radius nose (PR 266's blade) in a flat clamp",
        "McMaster / an HSS blank seller (estimate)", "HSS blank 1/16 x 1/2 in, edge stoned at BYU", 1,
        taxed(1.0, 1, (20.0, 60.0)), (3, 5, 10), 1.5, {"tool": "hss"}, "estimate",
        notes="A ground HSS cut-off blank stoned to a round edge at BYU (minor work); clamp as the cord's.", dem="hss")
    put("BR-SP-RUBBER", "spreader", "Spreader: 2 mm silicone-rubber strip blade with rounded edges in a flat clamp",
        "McMaster (strip) + SendCutSend (clamp)", "silicone strip 2 mm + clamp", 1, taxed(4.73, 1, (10.0, 30.0)),
        (3, 5, 10), 0.7, {"tool": "rubber"}, "estimate", notes="Silicone (to 230 °C) rather than natural rubber or "
        "polyurethane, which soften near a 200 °C plate.", dem="rubber")
    put("BR-SP-BRUSH", "spreader", "Spreader: strip brush (carbon fiber or high-temperature fiber) in a clamp",
        "brush maker (estimate)", "strip brush", 1, taxed(1.0, 1, (25.0, 80.0)), (5, 10, 21), 1.0,
        {"tool": "brush", "dem": "not simulated: PR 355's rigid-tuft brush combed through the pile without spreading it"},
        "estimate", notes="Nylon bristles melt at about 220 °C, so a brush near a 200 °C plate needs carbon or aramid "
        "fiber. No DEM result: left off the front.", dem=None)
    roller = add(taxed(rprice("pololu_gearmotor"), 1, (0, 8)), taxed(1.0, 1, (44.0, 99.0)))
    put("BR-SP-ROLLER", "spreader", "Spreader: counter-rotating Ø10 ground steel roller on two bearings, driven by a 12 V "
        "gearmotor at about 76 rpm (surface 40 mm/s)", "Pololu + MISUMI/McMaster (shaft, bearings) + OSH Cut (bracket)",
        "Pololu 4846 + Ø10 h6 shaft + 2 x 6000-class bearings + driver", 1, roller, (5, 8, 14), 6.0,
        {"tool": "roller", "drive": "12 V gearmotor, 130 rpm no-load"}, "quote",
        r("pololu_gearmotor")["url"], r("pololu_gearmotor")["read_utc"],
        "Gearmotor read live ($56.95, 92 in stock). Shaft, bearings, driver and bracket $44-99 (estimate). The roller "
        "needs its own powder supply ahead of it (hopper, auger or dose piston). Hours: bracket, alignment, motor "
        "wiring and its relay or driver (estimate).", dem="roller")

    # ---------------------------------------------------------------- powder delivery ------------------------------
    put("BR-D-HOP40", "delivery", "Moving hopper MK-08 as drawn (Ø40 and Ø25 beds): 3.0 mm slot, lips 2.0 mm up, vibrated",
        "SendCutSend", "MK-08a, MK-08b", 1, taxed(17.51 + 16.32, 1, (0, 15)), (3, 4, 7), 1.2,
        {"dose_layers_per_stroke_40um_pulsed": 90.3, "status": "PR 355 DEM: the slot keeps flowing after the brake"},
        "simulation", notes="fast-track/analysis/out/configurations/powder/powder_by_config.csv (FT-1-d40). Fails: a full "
        "hopper lasts 7 strokes and the overflow fills in 3 layers.", safety="yes",
        safety_notes="As drawn it spills about 6 g a stroke into the overflow and the box: loose combustible fines to "
                     "clean up under argon; not a pass/fail item here, but a reason the fix matters.",
        dose="d40_asdrawn")
    put("BR-D-HOP40-FIX", "delivery", "Moving hopper MK-08 re-cut by the same sheet shop with the T3 hopper's 1.5 mm slit and "
        "1.0 mm lips; the vibrator pulsed with the stage parked beside the plate, then the stroke (the Ø40 hopper's fix)", "SendCutSend", "MK-08a, MK-08b (re-cut)",
        1, taxed(17.51 + 16.32, 1, (0, 15)), (3, 4, 7), 1.2,
        {"dem": "sim/dem/out/hopper_d40_12V_slit0.0015_*.json (parked pulse; pulse, brake, then the stroke)"}, "simulation",
        notes="Same flat pattern with the slit narrowed and the lips bent down: SendCutSend's quote is per part, not per "
              "feature, so the price stays (estimate).", dose="d40_fix")
    put("BR-D-HOPT3", "delivery", "Moving hopper MK-28 (T3 bed): 1.5 mm slit 55.4 mm long, lips 1.0 mm up, pulsed and braked",
        "SendCutSend", "MK-28a, MK-28b", 1, taxed(23.38 + 19.59, 1, (0, 15)), (3, 4, 7), 1.2,
        {"dose_layers_per_stroke_40um_pulsed": 1.96, "g_per_stroke": 0.599, "hopper_g": 175},
        "simulation", notes="PR 355's DEM via powder_by_config.csv (FT-1T3): 0.60 g a stroke braked at 0.15 s. Narrowed "
        "copies (26.4 and 40.4 mm slits) serve the one- and two-bar plates at the same cost (estimate).", dose="t3")
    put("BR-D-SHUTTER", "delivery", "Add-on: spring-closed slide under the hopper slot, opened by a 12 V pull solenoid",
        "Adafruit-class solenoid + SendCutSend slide", "pull solenoid + slide", 1, taxed(1.0, 1, (19.0, 39.0)), (3, 5, 8), 3.0,
        {"note": "backs up the pulse for a free-flowing lot (PR 355: a Γ 0.5 lot leaks 36-40 mg/mm/s with the motor off)"},
        "estimate", r("adafruit_solenoid")["url"], r("adafruit_solenoid")["read_utc"],
        "parts.csv M3s ($20-40). Adafruit 412 ($7.50, in stock) gives 0.5 N starting force at 12 V: too weak for a "
        "gate under packed powder, so a larger pull solenoid (estimate).", dose=None)
    put("BR-D-AUGER", "delivery", "Doser line (PR 355/#354): printed line tube on a fixed bridge, weighed by a 1 kg load "
        "cell, laying a metered line ahead of the blade", "lab H2D print + hobby lead-screw slide + load cell (repo)",
        "parts.csv M5", 1, taxed(1.0, 1, (699.0, 999.0)), (7, 12, 21), 16.0,
        {"line_cv_pct": "even to the DEM's counting noise at 1-10 mm once running (L2-L4)", "dose_control": "weighed every layer (~1 %)",
         "readiness": "needs a bench day to prove the line tube first (doser-line.md)"},
        "estimate", notes="desktop-lpbf/doser-line.md short answer; parts.csv M5 $700-1,000 (about $4,000 with a Zaber "
        "slide). Printed parts on the lab's printer; firmware and load-cell work make it the slowest delivery to bring up.",
        safety_notes="Holds 100-150 g of powder over the plate inside the inert box.", dose="auger")
    dp = add(taxed(rprice("thorlabs_kmts50e"), 1, (25.0, 60.0)), taxed(254.65 + 192.75 + 244.28 + 198.42),
             taxed(1.0, 1, (99.0, 249.0)))
    put("BR-D-DOSEPISTON", "delivery", "Dose piston: a feed well beside the build well on a second Thorlabs KMTS50E/M, its own "
        "rod, gland and rod-end block; the blade pushes each dose across the plate", "Thorlabs + Xometry/OSH Cut",
        "KMTS50E/M + MK-06a, MK-07, MK-15c, MK-15a/b copies + a second bore in the well block", 1, dp,
        (max(rlead("thorlabs_kmts50e")[0], 16), 22, 29), 8.0,
        {"dose_control": "feed area x rise: set to ±1 µm of feed stroke", "fits": "Ø40/Ø25 beds on the X-LSM150B "
         "(feed + build + overflow about 150 mm); a 112 mm plate needs a longer recoater stage"},
        "estimate", r("thorlabs_kmts50e")["url"], r("thorlabs_kmts50e")["read_utc"],
        "Second stage read live; the copies of the rod, gland and rod-end block at their lean-costing quotes; the "
        "well block's second bore $99-249 on a re-quote (estimate). Lead: the made pieces (Xometry's lowest tier).",
        safety_notes="Holds the build's powder in a second well inside the inert box.", dose="piston")

    # ---------------------------------------------------------------- heated plate ---------------------------------
    h5 = taxed(256.36, 1, (0, 20))
    for pid, ncart in (("D25", 5), ("D40", 6), ("B1", 6), ("B2", 7), ("T3", 8)):
        cart = taxed(rprice("lulzbot_heater"), ncart, (8, 15))
        put(f"BR-H-WELL-{pid}", "heat", f"Heated well, block at the plate's set point: {ncart} LulzBot 24 V 50 W cartridges "
            f"(plate and block) and the second heater zone (H5)", "LulzBot + AutomationDirect + Digi-Key",
            f"KT-CP0013 x{ncart} + SL4848-VR-D + D1D20", 1, add(cart, h5), (3, 5, 9), 2.0,
            {"block": "at set point"}, "quote", r("lulzbot_heater")["url"], r("lulzbot_heater")["read_utc"],
            "Cartridges read live; H5 from parts.csv ($256.36-276.36). The primary heater controller and 600 W supply "
            "(H2b) are not counted here.", plate=pid, heat="setpoint")
        put(f"BR-H-COOL-{pid}", "heat", f"Heated well run 20 K below the plate during the build (a set-point change in "
            f"ftctl, no new parts): as BR-H-WELL-{pid}", "LulzBot + AutomationDirect + Digi-Key",
            f"KT-CP0013 x{ncart} + SL4848-VR-D + D1D20", 1, add(cart, h5), (3, 5, 9), 2.0,
            {"block": "20 K below the plate"}, "quote", r("lulzbot_heater")["url"], r("lulzbot_heater")["read_utc"],
            "The repo's lever (configurations thermal README): about twice the heat the plate can shed.", plate=pid,
            heat="minus20K")
        nplate = {"D25": 3, "D40": 4, "B1": 6, "B2": 7, "T3": 8}[pid]
        put(f"BR-H-STOCK-{pid}", "heat", f"Stock heater plate (6061 bar cut and drilled at BYU) with {nplate} bought "
            f"cartridges in an unheated well: one heater zone", "LulzBot + a stock-metal seller",
            f"KT-CP0013 x{nplate} + 6061 bar", 1, add(taxed(rprice("lulzbot_heater"), nplate, (8, 15)),
                                                      taxed(1.0, 1, (14.0, 45.0))), (3, 5, 9), 4.0,
            {"block": "unheated (cold well)"}, "estimate", r("lulzbot_heater")["url"], r("lulzbot_heater")["read_utc"],
            "Drilling the cartridge and thermocouple holes in bar stock is minor machining (2 h). The cold well makes "
            "the plate shed far more heat (no dwell), at the cost of more heater power, a colder plate edge and a "
            "clearance that grows as the plate heats (thermal_scaling.py).", plate=pid, heat="cold")
    return C


# ------------------------------------------------------------------------------------------------ combinations ---
# Stack weight on the piston (N): struct.md case 4d gives 4.2 N for the Ø40 stack with its 234 g rod-end block; the
# others scale it by the plate's volume (estimate). O-ring: one AS568-112 at 10 % squeeze, Lindley 23 N contact,
# breakout friction 0.5 (struct.md): 11.5 N. Rope seal round the plate: 1-5 N on the Ø40, scaled by perimeter.
STACK_N = {"D25": 3.2, "D40": 4.2, "B1": 5.5, "B2": 7.2, "T3": 9.0}
ORING_BREAKOUT_N = 0.5 * 23.0          # replaced by sim/fea/out/oring.json (CalculiX) when it exists
# The tool's own give under a force spread along the blade (µm/N), on top of the carrier's (sim/fea/out/blade_*.json):
# cord: sim/fea/out/cord.json (CalculiX, plane strain, at 30 µm of give) when it exists, else 12 µm/N; rubber strip
# 2 mm thick, 3 mm proud, compressed (estimate, on a 46 mm blade); the HSS blade and the roller on its bearings add
# nothing measurable (estimates).
TOOL_UM_PER_N = {"cord": 12.0, "rubber": 9.0, "hss": 0.0, "roller": 0.5, "brush": None}


def fe(name, SIM):
    p = SIM / "fea" / "out" / name
    return json.loads(p.read_text()) if p.exists() else None
HEATER_PLATE = {"D25": "MK-29c", "D40": "MK-04", "B1": "MK-25", "B2": "MK-25", "T3": "MK-25"}
ROD_PIECES = {"D25": ["MK-06d", "MK-07", "MK-15c"], "D40": ["MK-06a", "MK-07", "MK-15c"],
              "B1": ["MK-06c", "MK-07", "MK-15c"], "B2": ["MK-06c", "MK-07", "MK-15c"], "T3": ["MK-06c", "MK-07", "MK-15c"]}
GOAL_DAYS, THRESHOLD_DAYS = 21, 42


def seal_load(pid, perim, SIM=None, squeeze=10, n_rings=1):
    o = fe("oring.json", SIM) if SIM else None
    k = f"sq{squeeze}"
    brk = o[k]["drag_breakout_N"] if o and k in o else ORING_BREAKOUT_N * {10: 1.0, 15: 1.85, 20: 2.9}[squeeze]
    return STACK_N[pid] + n_rings * brk + 5.0 * perim / (math.pi * 39.8)


def spread_metrics(tool, dem_spread, pr355_spread):
    """Single-stroke spread at a 40 um gap: this study's run if it has finished, else PR 355's."""
    for src, f in (("this study", dem_spread), ("PR 355", pr355_spread)):
        d = f(f"{tool}_g40")
        if d:
            d60 = dem_spread(f"{tool}_g60") or {}
            return dict(cv=d.get("profile_cv"), cv2d=d.get("cell_cv_2d"), coverage=d.get("coverage"),
                        packing=d.get("packing_in_gap"), holes=d.get("empty_D50"), Sa=d.get("Sa_um"),
                        drag=d.get("drag_x_N_per_m_p95"), src=src, file=f"spread_{tool}_g40.json",
                        cv60=d60.get("profile_cv"), coverage60=d60.get("coverage"))
    return None


def dose_for(kind, pid, PLATES, layer_g, SIM):
    """Powder laid per stroke (g) and in 30 um layers' worth, with its source."""
    p = PLATES[pid]
    lay = layer_g(p)
    if kind == "d40_asdrawn":
        g, src = 6.0 * p["slit_mm"] / 44.4, "PR 355 DEM, Ø40 hopper as drawn: 32.7 mg/mm by the brake + 78 mg/mm/s leak"
    elif kind == "t3":
        g, src = 0.599 * p["slit_mm"] / 55.4, ("PR 355 DEM, T3 hopper pulsed and braked at 0.15 s on the moving stroke: "
                                               "10.8 mg per mm of slit (powder_by_config.csv FT-1T3), by slit length")
    elif kind == "d40_fix":
        fix, how = None, ""
        for pat, label in (("hopper_d40*slit0.0015*t_stage5*.json", "stage parked, vibrator on 0.3 s"),
                           ("hopper_d40*slit0.0015*t_off0.1_t_stage0.12*.json",
                            "the whole sequence: a 0.1 s pulse parked, the brake, then the stroke with the vibrator off")):
            for f in sorted((SIM / "dem" / "out").glob(pat)):
                fix, how = json.loads(f.read_text()), label         # the sequence, when it has run, wins
        if fix and fix.get("discharged_mg_per_mm") is not None:
            g = fix["discharged_mg_per_mm"] * p["slit_mm"] / 1000
            src = (f"this study's hopper DEM, {how} ({fix.get('name')}): {fix['discharged_mg_per_mm']:.2f} mg per mm "
                   f"of slit, {fix.get('discharge_rate_late_mg_mm_s', 0):.1f} mg/mm/s at the end")
        else:
            g, src = 0.18 * p["slit_mm"] / 55.4, ("PR 355 remedy 2 (pulse with the stage parked: 0.18 g on the T3's "
                                                 "55.4 mm slit, set by the heap), scaled by slit length: estimate")
    elif kind == "auger":
        g, src = 1.5 * lay, "doser line: weighed every layer, set to 1.5 layers (doser-line.md)"
    elif kind == "piston":
        g, src = 1.5 * lay, "dose piston: feed rise set to 1.5 layers"
    else:
        return None
    return dict(g=g, layers=g / lay, src=src)


def hopper_runs(SIM):
    """This study's Ø40 hopper DEM (sim/dem/hopper_fix.py): the parked pulse as drawn and re-cut, and the re-cut's
    pulse, brake and motor-off stroke. Pulse lengths are counted from the plug pull (0.04 s)."""
    import numpy as np
    out = {}
    for key, pat in (("as_drawn_parked", "hopper_d40_12V_l6_t_end0.3_z_top0.007_t_stage5.json"),
                     ("recut_parked", "hopper_d40_12V_slit0.0015_z_lip0.001_l6_t_end0.3_z_top0.007_t_stage5.json"),
                     ("recut_sequence", "hopper_d40_12V_slit0.0015_z_lip0.001_l6_*t_off0.1_t_stage0.12*.json")):
        fs = sorted((SIM / "dem" / "out").glob(pat))
        if not fs:
            continue
        d = json.loads(fs[-1].read_text())
        t = np.array(d["series"]["tf"]) - 0.04
        m = np.array(d["series"]["discharged_mg_per_mm"])
        r = dict(case=d["name"], discharged_mg_per_mm=round(d["discharged_mg_per_mm"], 2),
                 rate_late_mg_mm_s=round(d["discharge_rate_late_mg_mm_s"], 1))
        if key.endswith("parked"):
            r["mg_per_mm_by_pulse_s"] = {f"{tp:g}": round(float(np.interp(tp, t, m)), 2)
                                         for tp in (0.06, 0.08, 0.11, 0.16, 0.26, 0.295)}
        else:
            r.update(t_off_s=d.get("t_off"), t_stage_s=d.get("t_stage"), travel_mm=round(d["travel_mm"], 1),
                     passed_cord_mg_per_mm=round(d["passed_cord_mg_per_mm"], 2),
                     riding_pile_mg_per_mm=round(d["riding_pile_mg_per_mm"], 2),
                     spilled_front_mg_per_mm=round(d["spilled_front_mg_per_mm"], 2),
                     at_brake_mg_per_mm=round(float(np.interp(d.get("t_off") or 0, t, m)), 2),
                     after_brake_mg_per_mm=round(float(m[-1] - np.interp(d.get("t_off") or 0, t, m)), 2),
                     laid_cv_1mm=d.get("laid_cv_1mm"), gaps_1mm=d.get("gaps_1mm"))
        out[key] = r
    return out


def enrich(C, PLATES, SIM, layer_g):
    """Per-plate numbers on the component rows themselves, in the terms the front's optimizer uses: the piston's worst
    load and its share of the rating; each delivery's dose in layers a stroke at 30 and at 40 µm."""
    from bed_recoater import plate_perim
    for oid, c in C.items():
        m = dict(c["metrics"])
        if c["kind"] == "piston" and not c["attr"].get("fixed"):
            m["worst_load_N_by_plate"] = {pid: round(seal_load(pid, plate_perim(p), SIM), 1) for pid, p in PLATES.items()}
            m["load_pct_of_rating_by_plate"] = {pid: round(100 * v / c["attr"]["rating"])
                                                for pid, v in m["worst_load_N_by_plate"].items()}
            m["margin_by_seal"] = {f"1 O-ring {sq} %": {pid: round(c["attr"]["rating"] / seal_load(pid, plate_perim(p),
                                                                                                  SIM, sq), 2)
                                                        for pid, p in PLATES.items()} for sq in (10, 15, 20)}
            m["margin_by_seal"]["2 O-rings 15 %"] = {pid: round(c["attr"]["rating"] / seal_load(
                pid, plate_perim(p), SIM, 15, 2), 2) for pid, p in PLATES.items()}
            pj = fe("piston.json", SIM)
            if pj:
                m["carriage_moment_Nm_per_N_side_push"] = round(pj["carriage_moment_Nmm_per_N"] / 1000, 4)
        if c["kind"] == "spreader" and c["attr"].get("dem"):
            per = {}
            for g in (40, 60):
                f = SIM / "dem" / "out" / f"spread_{c['attr']['dem']}_g{g}.json"
                if f.exists():
                    d = json.loads(f.read_text())
                    per[f"gap_{g}um"] = dict(solid_laid_um=round(d["solid_equiv_um"], 1), coverage_pct=round(100 * d["coverage"], 1),
                                             holes_over_D50_pct=round(100 * d["empty_D50"], 1),
                                             cv_along_stroke_0p1mm=round(d["profile_cv"], 3),
                                             cv_0p1mm_cells=round(d["cell_cv_2d"], 3),
                                             push_up_N_per_m=round(d["lift_z_N_per_m_mean"], 2),
                                             pile_left_ahead_pct=round(100 * d["leftover_frac"], 1),
                                             file=f"sim/dem/out/{f.name}")
            if per:
                m["dem_single_stroke"] = per
        if c["kind"] == "delivery" and c["attr"].get("dose") in ("d40_asdrawn", "d40_fix", "t3"):
            beds = ("D25", "D40") if c["attr"]["dose"] != "t3" else ("B1", "B2", "T3")
            per = {}
            for pid in beds:
                d = dose_for(c["attr"]["dose"], pid, PLATES, layer_g, SIM)
                per[pid] = dict(g=round(d["g"], 3), layers_30um=round(d["layers"], 2),
                                layers_40um=round(d["g"] / layer_g(PLATES[pid], um=40.0), 2))
                m["dose_source"] = d["src"]
            m["dose_by_plate"] = per
            hr = hopper_runs(SIM)
            if c["attr"]["dose"] == "d40_fix" and hr.get("recut_parked"):
                m["dem_parked_pulse"] = hr["recut_parked"]
                if hr.get("recut_sequence"):
                    m["dem_pulse_brake_stroke"] = hr["recut_sequence"]
            if c["attr"]["dose"] == "d40_asdrawn" and hr.get("as_drawn_parked"):
                m["dem_parked_pulse"] = hr["as_drawn_parked"]
        if m != c["metrics"]:
            c["metrics"] = m
            c["row"]["function_metrics"] = json.dumps(m, ensure_ascii=False)


def combinations(C, PLATES, thermal_for, dem_spread, pr355_spread, layer_g, SIM):
    from bed_recoater import plate_perim, plate_area
    enrich(C, PLATES, SIM, layer_g)
    out = []
    pistons = [k for k, v in C.items() if v["kind"] == "piston"]
    stages = [k for k, v in C.items() if v["kind"] == "stage"]
    spreaders = ["BR-SP-CORD", "BR-SP-HSS", "BR-SP-RUBBER", "BR-SP-ROLLER", "BR-SP-BRUSH"]
    for pid, p in PLATES.items():
        perim, area = plate_perim(p), plate_area(p)
        round_ = p["shape"] == "round"
        hoppers = ["BR-D-HOP40", "BR-D-HOP40-FIX"] if round_ else ["BR-D-HOPT3"]
        deliveries = [(h, False) for h in hoppers] + [(h, True) for h in hoppers if h != "BR-D-HOP40"] + \
                     [("BR-D-AUGER", False)] + ([("BR-D-DOSEPISTON", False)] if round_ else [])
        for route in ("least", "mid", "fast", "clamp"):
            plate = C[f"BR-P-{pid}" + SUFFIX[route]]
            for pz in pistons:
                Z = C[pz]
                fixed = Z["attr"].get("fixed", False)
                for st in stages:
                    S = C[st]
                    for sp in spreaders:
                        SP = C[sp]
                        for dv, shutter in deliveries:
                            D = C[dv]
                            for heat in ("setpoint", "minus20K", "cold"):
                                H = C[{"setpoint": f"BR-H-WELL-{pid}", "minus20K": f"BR-H-COOL-{pid}",
                                       "cold": f"BR-H-STOCK-{pid}"}[heat]]
                                c = _combo(pid, p, perim, area, route, plate, pz, Z, fixed, st, S, sp, SP, dv, D,
                                           shutter, C, heat, H, thermal_for, dem_spread, pr355_spread, layer_g,
                                           PLATES, SIM)
                                if c:
                                    out.append(c)
    return out


def _combo(pid, p, perim, area, route, plate, pz, Z, fixed, st, S, sp, SP, dv, D, shutter, C, heat, H, thermal_for,
           dem_spread, pr355_spread, layer_g, PLATES, SIM):
    stroke = p["stroke_mm"] + (60.0 if dv == "BR-D-DOSEPISTON" else 0.0) + (15.0 if sp == "BR-SP-ROLLER" else 0.0)
    if stroke > S["attr"]["travel"]:
        return None                                              # the recoater stage is too short
    parts = [plate, Z, S, SP, D, H] + ([C["BR-D-SHUTTER"]] if shutter else [])
    ids = [plate["row"]["option_id"], pz, st, sp, dv, H["row"]["option_id"]] + (["BR-D-SHUTTER"] if shutter else [])
    cost = add(*[x["cost"] for x in parts])
    drop = []
    if heat == "cold":
        drop.append(HEATER_PLATE[pid])
    if fixed:
        drop += ROD_PIECES[pid]
    if drop:                                                     # credit the pieces this choice leaves out
        pcs = _pieces(pid) if route != "clamp" else [x for x in _pieces(pid) if x != "MK-15c"] + ["CLAMP"]
        rt = ROUTE_ARG[route]
        if fixed and route == "clamp":
            drop = [d for d in drop if d != "MK-15c"] + ["CLAMP"]
        full = made(pcs, rt, _scale(pid))
        less = made(pcs, rt, _scale(pid), drop=tuple(drop))
        cost = add(cost, tuple(-(full[0][i] - less[0][i]) for i in range(3)))
        plead = less[1]
        drop_h = full[2] - less[2]                               # and the BYU hours those pieces took
    else:
        plead = plate["lead"]
        drop_h = 0.0
    if fixed:                                                    # the scan head rides a second lift
        cost = add(cost, C["BR-Z-VSR40"]["cost"])
    leads = [plead] + [x["lead"] for x in parts[1:]]
    lead = tuple(max(l[i] for l in leads) for i in range(3))
    hours = round(sum(x["hours"] for x in parts) - drop_h + (16.0 if fixed else 0.0), 2)
    ready = round(lead[1] + hours / 6.0 * 1.4, 1)

    # function: 'fails' are gate failures, 'notes' are information
    notes, fails, ok = [], [], True
    sm = spread_metrics(SP["attr"]["dem"], dem_spread, pr355_spread) if SP["attr"]["dem"] else None
    if sm is None:
        ok = False
        fails.append("no spreading result for this tool" if SP["attr"]["dem"] is None else "spreading DEM pending")
    dose = dose_for(D["attr"]["dose"], pid, PLATES, layer_g, SIM)
    if dose and dose["layers"] > 6:
        ok = False
        fails.append(f"doses {dose['layers']:.0f} layers' worth a stroke (fills the overflow)")
    if dose and dose["layers"] < 1.2:
        ok = False
        fails.append(f"doses {dose['layers']:.2f} layers' worth a stroke (short layers)")
    rating = Z["attr"]["rating"]
    load = seal_load(pid, perim, SIM) if not fixed else 10.0
    bl = fe("blade_d40.json" if p["shape"] == "round" else "blade_t3.json", SIM)
    tool = TOOL_UM_PER_N.get(SP["attr"]["dem"] or "brush")
    cfe = fe("cord.json", SIM)
    blade_len = 46.0 if p["shape"] == "round" else 57.0
    if SP["attr"]["dem"] == "cord" and cfe and "at_30um" in cfe:
        tool = cfe["at_30um"]["um_per_N_46mm" if blade_len == 46.0 else "um_per_N_57mm"]
    elif SP["attr"]["dem"] == "rubber":
        tool = TOOL_UM_PER_N["rubber"] * 46.0 / blade_len
    if bl and tool is not None:
        lift = bl["load_z"]["uz_um_per_N_mean"] + tool
        lift_max = bl["load_z"]["uz_um_per_N_max"] + tool
    else:
        lift = lift_max = None
    margin = rating / load
    if margin < 1.25:
        ok = False
        fails.append(f"piston load margin {margin:.2f}")
    if fixed:
        notes.append("fixed plate: a concept (blade inside a walled well, scan head on a lift), not drawn or proven")
    th = thermal_for(pid, heat, 0.45)
    th_lo, th_hi = thermal_for(pid, heat, 0.30), thermal_for(pid, heat, 0.60)
    if heat == "cold" and "cold_gap_close_um" in th:
        notes.append(f"unheated block settles near {th['cold_block_C']:.0f} °C, so the plate outgrows its bore by "
                     f"{th['cold_gap_close_um']:.0f} µm end to end (drawn 100 µm a side): draw the bore that much "
                     f"longer before ordering")
    time_ok = lead[1] <= THRESHOLD_DAYS
    if not time_ok:
        fails.append(f"parts arrive in {lead[1]} days, past the 6-week threshold")
    safety = "yes" if all(x["safety"] == "yes" for x in parts) else "no"
    metrics = {
        "plate_size_mm": plate["metrics"]["plate_size_mm"], "build_area_mm2": round(area),
        "e8_bars_per_build": p["bars"], "density_cubes_per_build": p["cubes"],
        "layer_cv_single_stroke_40um": None if not sm else round(sm["cv"], 3),
        "layer_cv_2d_0.1mm_cells": None if not sm or sm["cv2d"] is None else round(sm["cv2d"], 3),
        "coverage_single_stroke_pct": None if not sm else round(100 * sm["coverage"], 1),
        "layer_cv_single_stroke_60um": None if not sm or sm["cv60"] is None else round(sm["cv60"], 3),
        "coverage_single_stroke_60um_pct": None if not sm or sm["coverage60"] is None else round(100 * sm["coverage60"], 1),
        "dose_per_stroke_g": None if not dose else round(dose["g"], 3),
        "dose_per_stroke_layers_30um": None if not dose else round(dose["layers"], 2),
        "piston_load_worst_N": round(load, 1), "piston_rated_N": rating, "stage_load_margin": round(margin, 2),
        "carriage_moment_Nm_25N_crash": None if fixed or not fe("piston.json", SIM) else
        fe("piston.json", SIM)["moment_at_25N_Nm"], "piston_moment_limit_Nm": Z["attr"]["moment"],
        "blade_lift_um_per_N_mean": None if lift is None else round(lift, 1),
        "blade_lift_um_per_N_max": None if lift_max is None else round(lift_max, 1),
        "blade_N_to_lift_30um": None if lift_max is None else round(30.0 / lift_max, 2),
        "blade_x_um_per_N_drag": None if not bl else round(bl["load_x"]["ux_um_per_N_mean"], 1),
        "plate_P10_W": round(th["P10_W"], 1), "layer_s": round(th["t_layer_s"], 1), "dwell_s": round(th["dwell_s"], 1),
        "build_h_first_coupons_300W_A0.45": round(th["build_h"], 2),
        "build_h_A0.30_to_0.60": [round(th_lo["build_h"], 2), round(th_hi["build_h"], 2)],
    }
    oid = "BR-C-" + "-".join([pid, route.upper(), pz.split("-")[-1], st.split("-")[-1], sp.split("-")[-1],
                              dv.replace("BR-D-", "") + ("+SH" if shutter else ""), heat])
    desc = (f"{plate['metrics']['plate_size_mm']} bed ({p['build']}), {route} made-part route; {Z['row']['description']}; "
            f"{S['row']['description'].split(':')[1].split(' in the box')[0].strip()}; {SP['row']['description']}; "
            f"{D['row']['description'].split(':')[0]}{' + shutter' if shutter else ''}; heat {heat}")
    flat = dict(option_id=oid, plate=pid, route=route, piston=pz, stage=st, spreader=sp, delivery=dv,
                shutter=shutter, heat=heat, cost_low_usd=cost[0], cost_exp_usd=cost[1], cost_high_usd=cost[2],
                lead_days_low=lead[0], lead_days_exp=lead[1], lead_days_high=lead[2], byu_hours=hours,
                ready_days_exp=ready, safety_pass=safety, function_ok=ok and time_ok, gate_notes="; ".join(fails),
                info_notes="; ".join(notes),
                spread_source=None if not sm else sm["src"], dose_source=None if not dose else dose["src"], **metrics)
    row = dict(option_id=oid, area="bed_recoater", description=desc, vendor="see the component rows",
               part_numbers=" + ".join(ids), qty=1, cost_low_usd=f"{cost[0]:.2f}", cost_exp_usd=f"{cost[1]:.2f}",
               cost_high_usd=f"{cost[2]:.2f}", lead_days_low=lead[0], lead_days_exp=lead[1], lead_days_high=lead[2],
               byu_hours=hours, safety_pass=safety,
               safety_notes="; ".join(x["row"]["safety_notes"] for x in parts if x["row"]["safety_notes"]),
               function_metrics=json.dumps(metrics, ensure_ascii=False),
               status="simulation" if sm and dose else "estimate", source_url="", read_utc="",
               notes="; ".join((["FAILS: " + "; ".join(fails)] if fails else []) + notes))
    return dict(row=row, flat=flat, ok=ok and time_ok and safety == "yes")


def _pieces(pid):
    return {"D25": ["MK-03", "MK-29a", "MK-29b", "MK-29c", "MK-06d", "MK-07", "MK-15c", "MK-16", "MK-29d", "MK-03s"],
            "D40": ["MK-03", "MK-04", "MK-05", "MK-06a", "MK-07", "MK-15c", "MK-16", "MK-03s"]}.get(
        pid, ["MK-24", "MK-25", "MK-26", "MK-06c", "MK-07", "MK-15c", "MK-30", "MK-24s"])


def _scale(pid):
    return {"B1": 0.85, "B2": 0.92}.get(pid, 1.0)
