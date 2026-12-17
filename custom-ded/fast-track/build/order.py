#!/usr/bin/env python3
"""Merge the part-number research and the live Pi-rig reads into the fast-track order list (issue 523, ping 11).

Inputs, all in this folder:
  research/{A,B,C,D}_*.csv   one row per component, found 2026-12-17 04:06-04:39 UTC by four research agents
                             (A laser, head, feeders, laser optics; B motion, controls, heater, gas, cooling;
                             C enclosure, laser safety, powder handling, consumables; D goal 1's arc lines and the
                             facility work). Plain reads from the runner, or the study's 2026-12-16 audit reads.
  reads/reads_*.csv          live reads through the lab Pi rig (rig_read.py): headed Chrome on the runner whose
                             traffic leaves through a lab Pi on BYU's network
  ../out/order_list_goal3_powder_gradient.csv, ../out/order_list_goal1_cu_alloy.csv   the model's lines
  ../../design/used-market.csv, ../../survey/used-market.csv   the study's eBay and LabX reads of 2026-12-16

The pick table CUR below is this run's choice per research row: which part is ordered (role "pick", or "cond" for a
pick that depends on an answer still to come), which is an alternative ("alt"), an option ("option"), or belongs to
the second circuit route ("route"), with the quantity and the lead time in weeks (estimate, from the stock or lead
text). Only pick and cond rows count in a line's total.

Price basis per row, best first:
  rig        the price the research found is on the page read through the Pi rig (time of that read)
  rig-new    the rig read shows one structured price (JSON-LD, Shopify or WooCommerce variant, meta tag) that differs
             from the research's; the rig price is used and the research's is in the notes
  runner     read on the page from the runner on 2026-12-17 (not through the rig: no rig read, or the rig read was
             blocked or showed no usable price)
  study      the study's own read of 2026-12-16 (custom-ded/design/audit/), not re-read
  estimate   no price on any page (quote only, or a cut-to-size item)

    python order.py           # write order_list.csv, out/order_lines.csv, out/used_alternatives.csv, order.md tables
    python order.py --check   # also exit 1 if a pick has no price or no URL
"""
from __future__ import annotations

import argparse
import csv
import glob
import json
import os
import re
import sys
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
DED = os.path.normpath(os.path.join(HERE, "..", ".."))
MODEL = {
    3: os.path.join(HERE, "..", "out", "order_list_goal3_powder_gradient.csv"),
    1: os.path.join(HERE, "..", "out", "order_list_goal1_cu_alloy.csv"),
}
RESEARCH = {
    "A": "research/A_laser_head_powder.csv",
    "B": "research/B_motion_controls_heat_gas.csv",
    "C": "research/C_enclosure_safety_powder.csv",
    "D": "research/D_arc_facility.csv",
    "E": "research/E_circuit_additions.csv",   # this run: what the circuit check adds (circuit.md)
}
COLS = ["line", "component", "qty", "maker", "part_number", "vendor", "url", "unit_price_usd", "price_seen_utc",
        "lead_time_or_stock", "alt_maker_part", "alt_url", "alt_price_usd", "used_search_terms", "spec_check", "notes"]

# ---------------------------------------------------------------------------------------------------------------
# The pick table: key -> (role, qty, unit, lead weeks (estimate), note). Keys are group letter + row index (0-based)
# in the research CSV. Lead weeks: in stock at a US store 1; "ships in 5 business days" 1-2; Thorlabs "in stock
# overseas" 4 (Thorlabs: transfers take 3-4 weeks); China "within 15 days" 3 plus customs (estimate 4); quote only
# from China 5-6 (estimate); "usually ships in 6-8 weeks" 8; backordered to 2027-01-29 7.
# ---------------------------------------------------------------------------------------------------------------
CUR = {
    # ---- A: laser, head, feeders, laser optics (goal 3)
    "A00": ("pick", 1, "ea", 4, "the study's assumed source (JPT YDFLC-800-L-A) at a listed price; freight and duty extra"),
    "A01": ("alt", 1, "ea", None, "1 kW water-cooled route; Raycus is on the BIS Entity List: ask BYU export control first"),
    "A02": ("alt", 1, "ea", None, "1.5 kW route: needs a chiller and more than a 40 A circuit (see circuit.md)"),
    "A03": ("pick", 1, "ea", 4, "Raytools BC04K; confirm the powder nozzle and splitter with the seller before ordering"),
    "A04": ("cond", 1, "ea", 6, "only if the BC04K ships without a powder nozzle (the store doesn't say); price estimate"),
    "A05": ("pick", 20, "ea", 4, "window size to confirm in the BC04K manual (store: D37 x 5 mm)"),
    "A06": ("pick", 3, "ea", 6, "spare jet inserts; price estimate"),
    "A07": ("cond", 1, "ea", 6, "only if not supplied with the nozzle; price estimate"),
    "A08": ("pick", 1, "20 m", 1, ""),
    "A09": ("pick", 2, "ea", 6, "audit price; exact model code, heel and speed input to confirm with the seller"),
    "A10": ("pick", 3, "ea", 1, "the LSO confirms the OD"),
    "A11": ("pick", 1, "ea", 1, ""),
    "A12": ("pick", 1, "ea", 1, ""),
    "A13": ("pick", 1, "ea", 4, ""),
    "A14": ("pick", 1, "ea", 1, "cheap: in case the return saturates the photodiode"),
    "A15": ("pick", 1, "ea", 1, ""),
    "A16": ("pick", 1, "ea", 1, ""),
    "A17": ("pick", 1, "ea", 4, ""),
    "A18": ("pick", 1, "ea", 1, ""),
    "A19": ("pick", 1, "ea", 2, "the power check (commissioning C6) needs a meter the model's S-LASER line doesn't carry"),
    "A20": ("pick", 1, "ea", 1, ""),
    "A21": ("pick", 1, "ea", 1, "one unit in stock at the read"),
    "A22": ("pick", 1, "ea", 1, ""),
    "A23": ("pick", 1, "ea", 1, ""),
    "A24": ("pick", 1, "ea", 1, ""),
    "A25": ("pick", 1, "ea", 1, ""),
    "A26": ("pick", 1, "ea", 1, ""),
    "A27": ("pick", 1, "ea", 1, ""),
    # ---- B: motion, controls, heater, cooling, gas (shared by goals 1 and 3 except heater and cooler)
    "B00": ("pick", 2, "ea", 4, "price estimate: FUYU shows no prices; order code inferred"),
    "B01": ("pick", 1, "ea", 4, "price estimate; FUYU publishes no moment ratings (the 300 mm arm)"),
    "B02": ("pick", 2, "kit", 2, ""),
    "B03": ("pick", 1, "kit", 2, "exact motor code to confirm on StepperOnline's page"),
    "B04": ("pick", 1, "ea", 1, ""),
    "B05": ("pick", 6, "ea", 1, ""),
    "B06": ("pick", 3, "m", 2, ""),
    "B07": ("option", 3, "ea", None, "only if the modules aren't enclosed; the FSL120 is"),
    "B08": ("alt", 1, "ea", None, "out of stock; the 7I76EU (B08x) replaces it and the 7I84U"),
    "B08x": ("pick", 1, "ea", 1, "in stock; replaces the 7I96S and 7I84U, and hosts the 7I83"),
    "B09": ("alt", 1, "ea", None, "out of stock; not needed with the 7I76EU"),
    "B10": ("pick", 1, "ea", 1, ""),
    "B11": ("pick", 1, "ea", 1, ""),
    "B12": ("pick", 1, "ea", 1, ""),
    "B13": ("pick", 1, "ea", 1, ""),
    "B13s": ("pick", 1, "ea", 1, ""),
    "B14": ("pick", 1, "box", 1, ""),
    "B15": ("pick", 1, "ea", 1, ""),
    "B16": ("pick", 6, "ea", 1, ""),
    "B17": ("pick", 1, "set", 1, "a tool; skip if the lab has a ferrule crimper"),
    "B18": ("pick", 6, "ea", 1, "covers under half of a 200 mm plate: drill from both sides, or three 6 in. 500 W"),
    "B19": ("pick", 1, "ea", 1, ""),
    "B20": ("pick", 1, "ea", 1, ""),
    "B21": ("pick", 2, "ea", 1, ""),
    "B22": ("pick", 1, "ea", 1, ""),
    "B23": ("pick", 1, "ea", 1, "cut charge not shown"),
    "B24": ("pick", 2, "ea", 1, ""),
    "B25": ("alt", 1, "ea", None, "bought hot plate: only the 12 in. model takes a 200 mm substrate, and its electronics would sit in the chamber"),
    "B26": ("pick", 1, "ea", 1, "1,140 W at 1 L/min; the BC04K asks 2-4 L/min: check, or a TEYU CW-3000"),
    "B27": ("pick", 2, "ea", 1, ""),
    "B28": ("pick", 1, "ea", 1, ""),
    "B29": ("pick", 1, "ea", 2, "reads to about 160 L/min of argon; the purge runs at 100"),
    "B30": ("pick", 2, "ea", 2, "0-5 V or 4-20 mA input, not 0-10 V"),
    "B31": ("pick", 1, "ea", 2, ""),
    "B32": ("pick", 2, "ea", 1, ""),
    "B33": ("pick", 2, "ea", 1, ""),
    "B34": ("pick", 1, "ea", 1, ""),
    "B35": ("pick", 2, "ea", 2, "out of stock at one seller (snippet)"),
    "B36": ("pick", 1, "100 m", 1, ""),
    "B37": ("pick", 1, "ea", 8, "ask for the 0-1,000 ppm range in argon; 'starting at' price"),
    "B38": ("cond", 1, "ea", 8, "a pump is likely needed (the chamber holds +3 to +80 Pa); a KNF pump suits the Microx"),
    # ---- C: enclosure, laser safety, powder handling, consumables (goal 3)
    "C00": ("pick", 9, "12 ft", 1, ""),
    "C01": ("pick", 7, "sheet", 1, ""),
    "C02": ("pick", 2, "sheet", 1, ""),
    "C03": ("pick", 1, "ea", 1, "price estimate (cut to size)"),
    "C04": ("pick", 1, "ea", 1, "price estimate (cut to size)"),
    "C05": ("pick", 3, "ea", 1, "3 for a 15-20 kg door"),
    "C06": ("pick", 3, "ea", 1, ""),
    "C07": ("pick", 11, "strip", 1, ""),
    "C08": ("pick", 4, "ea", 1, ""),
    "C09": ("pick", 2, "ea", 1, ""),
    "C10": ("pick", 8, "ea", 1, ""),
    "C11": ("pick", 4, "ea", 1, ""),
    "C12": ("pick", 1, "set", 1, "housing $107.84 + 2 elements $48.73"),
    "C13": ("pick", 1, "ea", 4, "price estimate (quote only)"),
    "C14": ("pick", 3, "ea", 1, ""),
    "C15": ("pick", 1, "ea", 1, ""),
    "C16": ("pick", 1, "ea", 5, "price estimate (custom bellows from China)"),
    "C17": ("pick", 2, "ea", 1, ""),
    "C18": ("pick", 2, "ea", 1, ""),
    "C19": ("pick", 2, "ea", 1, ""),
    "C20": ("option", 1, "ea", None, "if the LSO or EHS wants the door held shut"),
    "C21": ("pick", 2, "ea", 1, ""),
    "C22": ("pick", 1, "ea", 1, ""),
    "C23": ("pick", 1, "ea", 1, ""),
    "C24": ("pick", 1, "ea", 1, ""),
    "C25": ("pick", 1, "ea", 1, ""),
    "C26": ("pick", 1, "ea", 1, ""),
    "C27": ("pick", 6, "ea", 1, ""),
    "C28": ("pick", 4, "ea", 1, ""),
    "C29": ("pick", 1, "ea", 1, ""),
    "C30": ("pick", 1, "ea", 1, ""),
    "C31": ("pick", 2, "ea", 1, ""),
    "C32": ("pick", 2, "ea", 1, "size at the fit test"),
    "C33": ("pick", 3, "pair", 1, ""),
    "C34": ("pick", 1, "ea", 1, ""),
    "C35": ("pick", 1, "ea", 2, ""),
    "C36": ("pick", 2, "ea", 1, ""),
    "C37": ("pick", 1, "ea", 1, ""),
    "C38": ("pick", 1, "ea", 1, ""),
    "C39": ("pick", 1, "pail", 1, ""),
    "C40": ("pick", 1, "ea", 1, ""),
    "C41": ("pick", 1, "carton", 1, ""),
    "C42": ("cond", 1, "ea", 2, "0 if the room's vacuum is listed for combustible metal dust"),
    "C43": ("cond", 1, "ea", 1, "0 if a Class D extinguisher is within 75 ft"),
    "C44": ("pick", 1, "kg", 5, "CuNi 70/30 for the gradient wall W4 (80 g plus the heel); quote only, price estimate"),
    "C45": ("pick", 2, "kg", 6, "CuNi 90/10 for W1, W3 and W4 (about 1.1 kg plus the heel); no source confirmed, price estimate"),
    "C46": ("option", 1, "kg", None, "NAB comes from the lab's atomizer lots; a bought lot only if they fall short"),
    "C47": ("pick", 5, "kg", 5, "316L for first light, C7 calibration and W0 (FOB China; 304L in US stock is the alternative)"),
    "C48": ("pick", 10, "fill", 1, "about 2 wall sessions a fill; state-contract price, not BYU's"),
    "C49": ("pick", 2, "ea", 1, ""),
    "C50": ("pick", 1, "ea", 1, ""),
    # ---- D: goal 1's arc lines, and the facility work (both goals)
    "D00": ("pick", 1, "ea", 1, "Auto-Line: runs on 208-575 V single phase"),
    "D01": ("alt", 1, "ea", None, ""),
    "D02": ("alt", 1, "ea", None, ""),
    "D03": ("alt", 1, "ea", None, ""),
    "D04": ("alt", 1, "ea", None, ""),
    "D05": ("alt", 1, "ea", None, ""),
    "D06": ("pick", 1, "ea", 4, "0 in stock at the read: call for lead time"),
    "D07": ("pick", 1, "ea", 1, "shop-made; price estimate"),
    "D08": ("pick", 3, "ea", 1, ""),
    "D09": ("pick", 1, "ea", 1, ""),
    "D10": ("pick", 1, "ea", 1, ""),
    "D11": ("pick", 2, "ea", 1, ""),
    "D12": ("pick", 2, "ea", 1, ""),
    "D13": ("pick", 2, "pair", 1, ""),
    "D14": ("pick", 2, "ea", 1, ""),
    "D15": ("pick", 1, "ea", 1, ""),
    "D16": ("pick", 1, "ea", 1, ""),
    "D17": ("cond", 1, "ea", 7, "backordered to 2027-01-29 at the read; needed for a hard stop (the welder has no stop input)"),
    "D18": ("pick", 2, "ea", 1, ""),
    "D19": ("pick", 1, "30 lb", 2, ""),
    "D20": ("pick", 1, "2 lb", 1, ""),
    "D21": ("pick", 2, "fill", 1, ""),
    "D22": ("pick", 4, "ea", 1, ""),
    "D23": ("pick", 1, "ea", 1, "Facilities' work: the panel's make decides the breaker type"),
    "D24": ("pick", 1, "ea", 1, "Facilities' work"),
    "D25": ("pick", 1, "ea", 1, "Facilities' work (the laser may want a different receptacle: circuit.md)"),
    "D26": ("pick", 150, "ft", 1, "Facilities' work"),
    "D27": ("pick", 5, "10 ft", 1, "Facilities' work"),
    "D28": ("pick", 12, "h", None, "a wage, not a billing rate: billed at about $90-150/h (estimate), see the line note"),
    "D29": ("route", 1, "ea", 1, "the atomizer-panel route (circuit.md)"),
    "D30": ("route", 1, "ea", 1, "the atomizer-panel route (circuit.md)"),
    "D31": ("alt", 2, "ea", None, "the atomizer-panel route's other interlock"),
    "D32": ("pick", 5, "ea", 1, "Facilities' work"),
    "D33": ("pick", 1, "ea", 1, "Facilities' work"),
    "D34": ("pick", 1, "ea", 1, "Facilities' work"),
    "D35": ("pick", 1, "ea", 1, "Facilities' work"),
    "D36": ("pick", 12, "h", None, "a wage, not a billing rate: billed at about $90-150/h (estimate), see the line note"),
    "D37": ("pick", 1, "ea", 3, "quote only; the model's $6,000 expected (estimate) stands"),
    # ---- E: added by the circuit check (circuit.md)
    "E00": ("cond", 1, "ea", 1, "on a 208 V circuit, unless a loaded reading holds above the laser's 200 V floor"),
    "E01": ("option", 1, "ea", None, "only if the cooler stays on 120 V"),
}

# A long-lead part that only one build step needs holds back that step, not its whole line (sequence.py reads this
# column). "spare" gates no step. Blank: the part gates every step that uses its line.
FIRST_STEP = {
    "C16": "E2.6",   # roof bellows (custom, from China)
    "C13": "E2.8",   # sintered gas diffuser (quote only)
    "B37": "G6.3",   # trace-O2 analyzer, 'usually ships in 6-8 weeks'
    "B38": "G6.3",   # its sample pump
    "A13": "S10.6",  # photodiode bandpass filter, Thorlabs 'in stock overseas'
    "A17": "S10.6",  # photodiode post holder, Thorlabs 'in stock overseas'
    "A07": "F9.4",   # 1-to-4 powder splitter
    "A05": "spare",  # spare cover slides
    "A06": "spare",  # spare jet inserts
}

# Rows made from a research row's alternative (the research found the alternative to be the better pick).
SYNTH = {
    "B13s": dict(base="B13", component="Subpanel for the 24 x 24 in. enclosure (21 x 21 in.)", maker="Saginaw Control "
                 "& Engineering", part_number="SCE-24P24", url="https://www.automationdirect.com/pn/SCE-24P24",
                 unit_price_usd="91.00", price_seen_utc="2026-12-17T04:17Z", lead_time_or_stock="156 available",
                 alt_maker_part="", alt_url="", alt_price_usd="", spec_check="Fits the SCE-24H2408LP.",
                 notes="Split from research row B13 ($472 enclosure + $91 subpanel)."),
    "B08x": dict(base="B08", component="LinuxCNC Ethernet step/dir + I/O card: 5 step/dir, isolated 0-10 V output, "
                 "32 isolated inputs, 16 outputs, one smart-serial port (hosts the 7I83)", maker="Mesa Electronics",
                 part_number="7I76EU", vendor="Mesa Electronics (store.mesanet.com)",
                 url="http://store.mesanet.com/index.php?route=product/product&product_id=399&search=7I76E",
                 unit_price_usd="219.00", price_seen_utc="2026-12-17T04:10Z", lead_time_or_stock="51 in stock",
                 alt_maker_part="Mesa 7I95T (6 step/dir, 24 inputs, 6 outputs, two serial ports, no analog output), "
                 "$249, 14 in stock", alt_url="", alt_price_usd="249.00",
                 used_search_terms="Mesa 7I76E; Mesa 7I76EU",
                 spec_check="Fits: 32 inputs cover the 29 digital inputs in architecture.md section 10 (tight); 16 "
                 "outputs; its smart-serial port takes the 7I83 for the feeder speeds (research row B08).",
                 notes="From research row B08's alternative (Mesa's store, read 04:10Z)."),
}

# Fields overridden on a research row (a set split into its parts, so the rig read of one part can be matched).
OVERRIDE = {
    "B11": dict(notes="The 8 GB + 256 GB US variant is $299.99 in the page's variant list (rig read, today); the "
                      "16 GB + 512 GB variant at $459.99 shows as unavailable. Alt price is the audit's read"),
    "B12": dict(vendor="TRC Electronics", url="https://www.trcelectronics.com/View/Mean-Well/NDR-240-24.shtml",
                unit_price_usd="59.66", alt_maker_part="Mean Well NDR-240-24 at Digi-Key",
                alt_url="https://www.digikey.com/en/products/result?keywords=NDR-240-24", alt_price_usd="55.50",
                notes="Digi-Key blocks the rig, so the pick is TRC's page, read live; Digi-Key's $55.50 is the audit's read"),
    "B13": dict(part_number="SCE-24H2408LP (24 x 24 x 8 in., NEMA 12/4, carbon steel)", unit_price_usd="472.00",
                component="Electrical enclosure, wall mount (subpanel on the next row)"),
}

# Model-line cost for lines whose research has no component price (or only labor at a wage): use the model's.
MODEL_ONLY = {"AP-FIELDEVAL"}
# Labor rows priced at a wage: the line total uses a billing rate instead (estimate, research rows D28 and D36).
BILL_RATE = (90.0, 150.0)

LINE_GOALS = {
    "H-IR800AC": "3", "F-POW2CN": "3", "D-CNCOAX": "3", "E-DIYBOX": "3", "C-RAD": "3", "S-LASER": "3",
    "P-HEAT400": "3", "X-CONS-POWDER": "3", "X-POWDER": "3",
    "H-MIGP": "1", "D-MIG": "1", "E-BOOTH": "1", "S-ARC": "1", "X-CONS-WIRE": "1",
    "M-LINKIT": "1, 3", "X-CONTROLS": "1, 3", "X-GAS": "1, 3", "FW-NEW208": "1, 3", "FW-EXHAUST": "1, 3",
    "AP-FIELDEVAL": "1, 3", "FW-ATOMPANEL": "route",
}
LINE_ORDER = ["H-IR800AC", "F-POW2CN", "D-CNCOAX", "M-LINKIT", "E-DIYBOX", "C-RAD", "S-LASER", "P-HEAT400",
              "X-CONTROLS", "X-GAS", "X-CONS-POWDER", "X-POWDER", "FW-NEW208", "FW-EXHAUST", "AP-FIELDEVAL",
              "H-MIGP", "D-MIG", "E-BOOTH", "S-ARC", "X-CONS-WIRE", "FW-ATOMPANEL"]

STRUCTURED = ("JSON-LD", "Shopify variant", "WooCommerce", "meta/itemprop")
AMOUNT_RE = re.compile(r"(?:US ?\$|USD ?|\$)?\s?(\d{1,3}(?:,\d{3})+(?:\.\d{1,2})?|\d+(?:\.\d{1,2})?)")


def money(s):
    try:
        return float(str(s).replace(",", "").replace("$", "").strip())
    except ValueError:
        return None


def norm_url(u):
    u = (u or "").strip()
    u = re.sub(r"^https?://(www\.)?", "", u)
    keep = re.search(r"[?&](variant|product_id|partnumber|pn|search|sw|SearchText|q)=([^&#]+)", u)
    base = u.split("?")[0].split("#")[0].rstrip("/").lower()
    return base + ("?" + keep.group(1) + "=" + keep.group(2).lower() if keep else "")


def load_research():
    rows = {}
    for g, rel in RESEARCH.items():
        with open(os.path.join(HERE, rel), newline="") as f:
            for i, r in enumerate(csv.DictReader(f)):
                rows[f"{g}{i:02d}"] = r
    for key, upd in OVERRIDE.items():
        rows[key] = dict(rows[key], **upd)
    for key, spec in SYNTH.items():
        base = dict(rows[spec["base"]])
        base.update({k: v for k, v in spec.items() if k != "base"})
        rows[key] = base
    return rows


def load_reads():
    by_url = defaultdict(list)
    allr = []
    for p in sorted(glob.glob(os.path.join(HERE, "reads", "reads_*.csv"))):
        with open(p, newline="") as f:
            for r in csv.DictReader(f):
                r["_file"] = os.path.basename(p)
                allr.append(r)
                for u in (r.get("url"), r.get("final_url")):
                    if u:
                        by_url[norm_url(u)].append(r)
    return by_url, allr


def amounts(s):
    out = []
    for m in AMOUNT_RE.finditer(s or ""):
        v = money(m.group(1))
        if v is not None and v > 0:
            out.append(v)
    return out


VARIANT_PRICE = re.compile(r":\s*\$?([\d,]+\.\d{2})(?:\s*\(unavailable\))?$")
# Rig reads accepted by hand after looking at the page (a product page whose price the parser took from the text):
MANUAL_RIG = {
    "D19": "R3-D19",   # Linde Direct, AMP4604530 AMPCO-TRODE 46 .045 in., 30 lb: '$ 1,290.93', 'In Stock for Delivery'
}


def variant_prices(r):
    """Prices of the variants a Shopify or WooCommerce page lists (rig_read.py's `extra` column), available ones."""
    try:
        extra = json.loads(r.get("extra") or "{}")
    except ValueError:
        return []
    out = []
    for v in extra.get("variants", []) if isinstance(extra, dict) else []:
        text = v if isinstance(v, str) else json.dumps(v)
        if "unavailable" in text:
            continue
        m = VARIANT_PRICE.search(text.strip())
        if m:
            out.append(money(m.group(1)))
    return [x for x in out if x]


def rig_basis(row, reads, key=None):
    """Return (basis, unit_price, read_utc, read_id, rig_seen, note) for one research row."""
    research_price = money(row.get("unit_price_usd"))
    cands = reads.get(norm_url(row.get("url")), [])
    if key in MANUAL_RIG:
        for r in cands:
            if r["read_id"] == MANUAL_RIG[key]:
                vals = amounts(r.get("price"))
                note = (f"rig read shows ${vals[0]:,.2f}" + (f"; research read ${research_price:,.2f}" if research_price else "")
                        + "; accepted after checking the page")
                return ("rig-new", vals[0], r["read_utc"], r["read_id"], r.get("price", "")[:80], note)
    ok = [r for r in cands if r["status"].startswith("ok")]
    blocked = [r for r in cands if r["status"].startswith("blocked")]
    best = None
    for r in sorted(ok, key=lambda r: r["read_utc"], reverse=True):
        vals = amounts(r.get("price"))
        if research_price and any(abs(v - research_price) <= max(0.015 * research_price, 0.01) for v in vals):
            return ("rig", research_price, r["read_utc"], r["read_id"], r.get("price", "")[:80], "")
        if research_price and any(abs(v - research_price) <= 0.01 for v in variant_prices(r)):
            return ("rig", research_price, r["read_utc"], r["read_id"], "variant list", "price matched in the page's variant list")
        if best is None:
            best = (r, vals)
    if best:
        r, vals = best
        src = r.get("price_source", "")
        if vals and any(src.startswith(s) for s in STRUCTURED) and len(set(vals)) == 1:
            ratio = vals[0] / research_price if research_price else 1.0
            if 0.75 <= ratio <= 1.33:
                note = f"rig read shows ${vals[0]:,.2f}" + (f"; research read ${research_price:,.2f}" if research_price else "")
                return ("rig-new", vals[0], r["read_utc"], r["read_id"], r.get("price", "")[:80], note)
            note = (f"rig read {r['read_id']} ({r['read_utc']}) shows ${vals[0]:,.2f}, {ratio:.2f} times the research "
                    f"price: another variant, size or unit on the same page, so the research price is kept; check at order")
            return (None, research_price, None, r["read_id"], r.get("price", "")[:80], note)
        seen = r.get("price", "")[:80]
        note = f"rig read {r['read_id']} ({r['read_utc']}) loaded the page but its price didn't match" + (
            f" (saw: {seen})" if seen else " (no price shown)")
        return (None, research_price, None, r["read_id"], seen, note)
    if blocked:
        return (None, research_price, None, blocked[0]["read_id"], "", f"rig read {blocked[0]['read_id']} blocked")
    return (None, research_price, None, "", "", "")


def fallback_basis(row):
    seen = row.get("price_seen_utc", "")
    notes = (row.get("notes", "") + " " + row.get("unit_price_usd", "")).lower()
    if not money(row.get("unit_price_usd")):
        return "none"
    if "estimate" in notes and not seen:
        return "estimate"
    if not seen:
        return "estimate"
    if seen.startswith("2026-12-16") or "audit" in seen.lower() or seen.startswith("2026-12-1") and not seen.startswith("2026-12-17"):
        return "study"
    if "snippet" in seen.lower() or "snippet" in row.get("lead_time_or_stock", "").lower():
        return "runner (search snippet)"
    return "runner"


def build_rows(research, reads):
    out = []
    for key, r in research.items():
        if key not in CUR:
            raise SystemExit(f"research row {key} ({r['line']}: {r['component'][:60]}) has no entry in CUR")
        role, qty, unit, lead, why = CUR[key]
        basis, price, read_utc, read_id, rig_seen, rnote = rig_basis(r, reads, key)
        if basis is None:
            basis = fallback_basis(r)
            read_utc = r.get("price_seen_utc", "")
        ext = round(price * qty, 2) if (price is not None and role in ("pick", "cond", "route")) else None
        notes = "; ".join(x for x in (why, rnote, r.get("notes", "")) if x)
        out.append({
            "line": r["line"], "key": key, "role": role, "component": r["component"], "qty": qty, "unit": unit,
            "maker": r["maker"], "part_number": r["part_number"], "vendor": r["vendor"], "url": r["url"],
            "unit_price_usd": "" if price is None else f"{price:.2f}",
            "ext_price_usd": "" if ext is None else f"{ext:.2f}",
            "price_basis": basis, "price_read_utc": read_utc or "", "rig_read_id": read_id, "rig_price_seen": rig_seen,
            "lead_text": r.get("lead_time_or_stock", ""),
            "lead_weeks": "" if (lead is None or role not in ("pick", "cond")) else lead,
            "first_step": FIRST_STEP.get(key, "") if role in ("pick", "cond") else "",
            "alt_part": r.get("alt_maker_part", ""), "alt_url": r.get("alt_url", ""),
            "alt_price_usd": r.get("alt_price_usd", ""), "used_search_terms": r.get("used_search_terms", ""),
            "spec_check": r.get("spec_check", ""), "notes": notes,
        })
    order = {k: i for i, k in enumerate(LINE_ORDER)}
    role_rank = {"pick": 0, "cond": 1, "route": 2, "option": 3, "alt": 4}
    out.sort(key=lambda x: (order.get(x["line"], 99), role_rank[x["role"]], x["key"]))
    return out


def load_model():
    model = {}
    for goal, p in MODEL.items():
        with open(p, newline="") as f:
            for r in csv.DictReader(f):
                model.setdefault(r["line"], r)
    return model


def line_summary(rows, model):
    per = defaultdict(list)
    for r in rows:
        per[r["line"]].append(r)
    out = []
    for line in LINE_ORDER:
        rs = per.get(line, [])
        picks = [r for r in rs if r["role"] == "pick"]
        conds = [r for r in rs if r["role"] == "cond"]
        route = [r for r in rs if r["role"] == "route"]
        labor = [r for r in picks if r["unit"] == "h"]
        parts = [r for r in picks if r["unit"] != "h"]
        t_pick = sum(float(r["ext_price_usd"] or 0) for r in parts)
        t_cond = sum(float(r["ext_price_usd"] or 0) for r in conds)
        labor_h = sum(float(r["qty"]) for r in labor)
        t_labor_lo, t_labor_hi = labor_h * BILL_RATE[0], labor_h * BILL_RATE[1]
        t_route = sum(float(r["ext_price_usd"] or 0) for r in route)
        counted = picks + conds
        n = {b: sum(1 for r in counted if r["price_basis"].startswith(b)) for b in ("rig", "runner", "study", "estimate")}
        n["rig-new"] = sum(1 for r in counted if r["price_basis"] == "rig-new")
        n["rig"] -= n["rig-new"]
        value_by = defaultdict(float)
        for r in counted:
            if r["unit"] != "h":
                value_by[r["price_basis"].split(" ")[0]] += float(r["ext_price_usd"] or 0)
        leads = [float(r["lead_weeks"]) for r in counted if r["lead_weeks"] != ""]
        m = model.get(line, {})
        total = t_pick + t_cond + (t_labor_lo + t_labor_hi) / 2
        if line in MODEL_ONLY and m:
            total = float(m["cost_expected"])
        out.append({
            "line": line, "goals": LINE_GOALS.get(line, ""), "item": m.get("item", "the atomizer-panel route (circuit.md)"),
            "model_low": m.get("cost_low", ""), "model_expected": m.get("cost_expected", ""), "model_high": m.get("cost_high", ""),
            "model_lead_weeks": m.get("lead_weeks_expected", ""),
            "parts_pick_usd": round(t_pick, 2), "parts_cond_usd": round(t_cond, 2),
            "labor_hours": labor_h, "labor_usd_low": round(t_labor_lo), "labor_usd_high": round(t_labor_hi),
            "route_usd": round(t_route, 2), "line_total_usd": round(total, 2),
            "n_counted": len(counted), "n_rig": n["rig"], "n_rig_new": n["rig-new"], "n_runner": n["runner"],
            "n_study": n["study"], "n_estimate": n["estimate"],
            "usd_rig": round(value_by["rig"] + value_by["rig-new"], 2), "usd_runner": round(value_by["runner"], 2),
            "usd_study": round(value_by["study"], 2), "usd_estimate": round(value_by["estimate"], 2),
            "lead_weeks_max": max(leads) if leads else "",
        })
    return out


def r500(x):
    return int(round(float(x) / 500.0)) * 500


def fmt_usd(x):
    x = float(x)
    if x >= 1000:
        return f"${r500(x):,}"
    return f"${x:,.0f}"


def write_csv(path, rows, cols=None):
    cols = cols or list(rows[0].keys())
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        w.writerows(rows)


def replace_block(text, name, body):
    a, b = f"<!-- BEGIN {name} -->", f"<!-- END {name} -->"
    if a not in text:
        return text
    pre, rest = text.split(a, 1)
    _, post = rest.split(b, 1)
    return pre + a + "\n" + body.rstrip() + "\n" + b + post


def md_lines_table(lines, goal):
    sel = [l for l in lines if goal in l["goals"].split(", ")]
    hdr = ("| Line | Item | Model, expected (low-high) | Parts picked | If needed | Labor | Line total | Model lead, wk | "
           "Longest part lead, wk | Prices: rig / runner / study / estimate |\n|---|---|---|---|---|---|---|---|---|---|")
    body = []
    tm = tp = tc = tt = 0.0
    for l in sel:
        me = float(l["model_expected"] or 0)
        tm += me
        tp += l["parts_pick_usd"]
        tc += l["parts_cond_usd"]
        tt += l["line_total_usd"]
        labor = f"{l['labor_hours']:.0f} h, {fmt_usd(l['labor_usd_low'])}-{fmt_usd(l['labor_usd_high'])}" if l["labor_hours"] else ""
        model = f"{fmt_usd(me)} ({fmt_usd(l['model_low'])}-{fmt_usd(l['model_high'])})" if l["model_expected"] else ""
        counts = f"{l['n_rig'] + l['n_rig_new']} / {l['n_runner']} / {l['n_study']} / {l['n_estimate']}"
        total = fmt_usd(l["line_total_usd"]) + (" (model)" if l["line"] in MODEL_ONLY else "")
        body.append(f"| {l['line']} | {l['item'][:70]} | {model} | {fmt_usd(l['parts_pick_usd'])} | "
                    f"{fmt_usd(l['parts_cond_usd']) if l['parts_cond_usd'] else ''} | {labor} | {total} | "
                    f"{l['model_lead_weeks']} | {l['lead_weeks_max']} | {counts} |")
    body.append(f"| **Total** | | **{fmt_usd(tm)}** | **{fmt_usd(tp)}** | **{fmt_usd(tc)}** | | **{fmt_usd(tt)}** | | | |")
    return hdr + "\n" + "\n".join(body)


def md_parts_table(rows, line):
    rs = [r for r in rows if r["line"] == line and r["role"] in ("pick", "cond", "route")]
    if not rs:
        return ""
    out = ["| Part | Qty | Maker and part number | Unit price | Basis, read (UTC) | Lead | Vendor |",
           "|---|---|---|---|---|---|---|"]
    for r in rs:
        flag = "" if r["role"] == "pick" else f" ({'if needed' if r['role'] == 'cond' else 'route B'})"
        price = f"${float(r['unit_price_usd']):,.2f}" if r["unit_price_usd"] else "quote"
        basis = r["price_basis"] + (f", {r['price_read_utc'][5:16].replace('T', ' ')}" if r["price_read_utc"] else "")
        lead = (f"{r['lead_weeks']} wk" if r["lead_weeks"] != "" else "") + (
            f": {r['lead_text'][:60]}" if r["lead_text"] else "")
        vend = f"[{r['vendor'][:40]}]({r['url']})" if r["url"] else r["vendor"][:40]
        out.append(f"| {r['component'][:80]}{flag} | {r['qty']} {r['unit'] if r['unit'] != 'ea' else ''} | "
                   f"{r['maker'][:30]} {r['part_number'][:70]} | {price} | {basis} | {lead} | {vend} |")
    return "\n".join(out)



# ---------------------------------------------------------------------------------------------------------------
# Used alternatives: the study's eBay and other used-market reads (2026-12-16; eBay answers both the runner and the
# Pi rig with HTTP 403 today), and the LabX searches read through the Pi rig on 2026-12-17.
# ---------------------------------------------------------------------------------------------------------------
STUDY_USED = [os.path.join(DED, "design", "used-market.csv"), os.path.join(DED, "survey", "used-market.csv")]
CAT_LINE = {"fiber_laser": "H-IR800AC", "fiber_laser_new": "H-IR800AC", "laser_welder": "H-IR800AC",
            "fiber laser IR": "H-IR800AC", "laser welder (complete)": "H-IR800AC", "cladding_head": "D-CNCOAX",
            "powder_feeder": "F-POW2CN", "glovebox": "E-DIYBOX", "arc_welder": "H-MIGP", "arc welder": "H-MIGP",
            "o2_analyzer": "X-GAS", "chiller": "C-RAD"}
LABX_KEYS = {
    "H-IR800AC": (r"fiber laser|\bYLR|raycus|\bJPT|MFSC", r"diode laser module|particle|scattering|raman"),
    "D-CNCOAX": (r"cladding|precitec|laser head|powder nozzle|welding head", r"particle"),
    "F-POW2CN": (r"powder feeder|thermal spray|metco|plasma spray", r"malvern|horiba|mastersizer|particle|scirocco"),
    "M-LINKIT": (r"linear stage|linear actuator|ball ?screw|linear module|linear motion|\bTHK\b|parker", r"$^"),
    "E-DIYBOX": (r"glove ?box|purge box|inert atmosphere", r"$^"),
    "C-RAD": (r"chiller|recirculat", r"$^"),
    "S-LASER": (r"power meter|thermopile|ophir|coherent|beam dump|laser safety (glasses|eyewear|window)|"
                r"laser goggles|interlock", r"particle counter|pocket|fiber coupled laser source|multi-channel"),
    "P-HEAT400": (r"hot ?plate", r"peltier|cold"),
    "X-GAS": (r"mass flow|oxygen analy|alicat|trace oxygen|o2 analy|oxygen monitor", r"$^"),
    "X-POWDER": (r"\bPAPR|flammable|explosion.proof vac|versaflo", r"sifter"),
    "H-MIGP": (r"\bMIG\b|millermatic|miller|lincoln|welder|welding power", r"$^"),
    "E-BOOTH": (r"fume extract|welding screen|welding curtain", r"metcal|solder"),
    "X-CONTROLS": (r"industrial pc|industrial computer|linuxcnc|mesa", r"$^"),
}
LABX_PRICE = re.compile(r"\$\s?([\d,]+(?:\.\d{2})?)\s*USD")


def used_alternatives(allreads):
    out = []
    for p in STUDY_USED:
        with open(p, newline="") as f:
            for r in csv.DictReader(f):
                line = CAT_LINE.get(r.get("category", ""))
                if not line:
                    continue
                venue = r.get("seller_or_venue") or r.get("platform", "")
                text = " ".join(x for x in (r.get("item", ""), r.get("model", "")) if x)
                read = r.get("read_utc") or r.get("listing_date_or_seen", "")
                fit = r.get("fit_for_cuded1", "") or "check"
                out.append(dict(line=line, source=f"study ({os.path.relpath(p, DED)})", venue=venue, listing=text,
                                condition=r.get("condition", ""), price_usd=r.get("price_usd", ""),
                                shipping_usd=r.get("shipping_usd", ""), read_utc=read, url=r.get("url", ""), fit=fit,
                                note=(r.get("notes", "") or "")[:200]))
    seen = set()
    for r in allreads:
        if r.get("kind") != "labx_search" or not r.get("listings"):
            continue
        try:
            listings = json.loads(r["listings"])
        except ValueError:
            continue
        for x in listings:
            text = x.get("text", "")
            m = LABX_PRICE.search(text)
            for line, (inc, exc) in LABX_KEYS.items():
                if re.search(inc, text, re.I) and not re.search(exc, text, re.I):
                    key = (line, x.get("url"))
                    if key in seen:
                        continue
                    seen.add(key)
                    cond = text.split(" ")[0] if text.split(" ")[0] in ("Used", "Refurbished", "New") else ""
                    out.append(dict(line=line, source=f"Pi rig ({r['_file']}, {r['read_id']}: {r['url'].split('sw=')[-1]})",
                                    venue="LabX", listing=text[:160], condition=cond,
                                    price_usd=(m.group(1).replace(",", "") if m else "inquire"), shipping_usd="",
                                    read_utc=r["read_utc"], url=x.get("url", ""), fit="check", note=""))
    order = {k: i for i, k in enumerate(LINE_ORDER)}
    out.sort(key=lambda d: (order.get(d["line"], 99), d["venue"] != "LabX", d["read_utc"]))
    return out


def md_used_table(used):
    out = ["| Line | Venue | Listing | Price, USD | Condition | Read (UTC) | Fit for this machine |",
           "|---|---|---|---|---|---|---|"]
    for u in used:
        if u["fit"] in ("no",) and u["venue"] != "LabX":
            continue
        price = u["price_usd"]
        try:
            price = f"${float(price):,.0f}" + (f" + ${float(u['shipping_usd']):,.0f}" if u["shipping_usd"] else "")
        except ValueError:
            pass
        link = f"[{u['listing'][:70]}]({u['url']})" if u["url"] else u["listing"][:70]
        out.append(f"| {u['line']} | {u['venue'][:16]} | {link} | {price} | {u['condition'][:24]} | "
                   f"{u['read_utc'][:16].replace('T', ' ')} | {u['fit'][:24]} |")
    return "\n".join(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    research = load_research()
    reads, allreads = load_reads()
    rows = build_rows(research, reads)
    model = load_model()
    lines = line_summary(rows, model)
    os.makedirs(OUT, exist_ok=True)
    write_csv(os.path.join(HERE, "order_list.csv"), rows)
    write_csv(os.path.join(OUT, "order_lines.csv"), lines)
    errs = []
    for r in rows:
        if r["role"] in ("pick", "cond") and r["line"] not in MODEL_ONLY and r["unit"] != "h":
            if not r["unit_price_usd"]:
                errs.append(f"{r['key']} {r['line']}: no price")
            if not r["url"]:
                errs.append(f"{r['key']} {r['line']}: no URL")
    used = used_alternatives(allreads)
    write_csv(os.path.join(OUT, "used_alternatives.csv"), used)
    md = os.path.join(HERE, "order.md")
    if os.path.exists(md):
        text = open(md).read()
        text = replace_block(text, "lines-goal3", md_lines_table(lines, "3"))
        text = replace_block(text, "lines-goal1", md_lines_table(lines, "1"))
        for line in LINE_ORDER:
            text = replace_block(text, f"parts-{line}", md_parts_table(rows, line))
        text = replace_block(text, "used", md_used_table(used))
        open(md, "w").write(text)
    counted = [r for r in rows if r["role"] in ("pick", "cond")]
    print(f"{len(rows)} rows, {len(counted)} counted; price basis of counted rows:",
          {b: sum(1 for r in counted if r["price_basis"] == b) for b in sorted({r["price_basis"] for r in counted})})
    for l in lines:
        print(f"  {l['line']:<13} model ${float(l['model_expected'] or 0):>8,.0f}  picks ${l['parts_pick_usd']:>9,.2f}"
              f"  cond ${l['parts_cond_usd']:>8,.2f}  total ${l['line_total_usd']:>9,.2f}  lead {l['lead_weeks_max']}"
              f"  rig {l['n_rig']}+{l['n_rig_new']}/{l['n_counted']}")
    if errs:
        print("missing:", *errs, sep="\n  ")
    if a.check and errs:
        sys.exit(1)


if __name__ == "__main__":
    main()
