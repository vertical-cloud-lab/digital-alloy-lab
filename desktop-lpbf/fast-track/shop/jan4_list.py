"""The Jan 4 ME Orders list, line by line (Dec 19 review, decision 1), with the other reviewers' changes merged.

Source: budget-35k/out/plan-rows.csv (the $35k cap plan, line level: every 'now' line not bought on Dec 18), with
qty and pack prices from bom-full/order-rows.csv and budget-35k/adds.csv. The pending four (E1, L6, the X-USBDC, C3's
two lines) are conditional lines.

Then the review's change files, shop/jan4-changes/<reviewer>.csv (optics, power, cooling; the same columns as the
list), are merged. Each change line's note starts with KEEP, CHANGE, ADD (or NEW), DROP (or DON'T ORDER) or ONLY IF
(or optional, HOLD); a row named '... alt' or a FALLBACK note is an alternative to a listed line. A change line names
its target by the order row's bom id ('L7 (B0043)'), the added line's id ('A35', 'M2 (A12)'), or the row and part
number ('S2', LG1); a row with 'new', 'tool' or 'none' in it is a new line.

Need-by is the late date, in jan4_v2.py's corrected middle case, of the assembly step a line feeds (the latest arrival
that moves no state). Where a reviewer dates a line by something the schedule doesn't model (a return window, a bench
gate, the used stage's keep/return test), the list keeps the reviewer's earlier date and the note says so. Slack is in
BYU working days from the line's in-hand date for an order the ME office places on Tue Jan 5.

Priority: 1 = one working day of slack or less (middle or high case), 2 = 2-3, 3 = 4-8, 4 = more; C<n> = conditional
or an alternative (the reviewers' '0'), with <n> its slack class; D = drop; S = PSC stock, not a purchase. Rows are
sorted D, C, 1-4, S, then need-by and slack.

    python3 shop/jan4_list.py            (from desktop-lpbf/fast-track; or pass that folder's path)
        writes shop/out/jan4.csv, jan4-totals.json and late-dates.json; shop/jan4_summary.py then writes
        shop/out/jan4-summary.md and shop/out/jan4-doc.md from them.
"""
import csv
import datetime as dt
import json
import pathlib
import re
import sys
from collections import defaultdict

FT = pathlib.Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else pathlib.Path(__file__).resolve().parent.parent
OUTDIR = FT / "shop" / "out"
CHANGES = FT / "shop" / "jan4-changes"
REVIEWERS = ("optics", "power", "cooling")
sys.path.insert(0, str(FT / "shop"))
import jan4_v2 as V  # noqa: E402

J, B, O, D = V.J, V.B, V.O, V.D
mid = V.run2()
hi = V.run2(which="hi")
P = mid["P"]
STEPS = ["S1r", "S1a", "S1w", "F0g", "S1b", "S1c", "S2a", "S2b", "F0a", "F0b", "F0c", "STOCK", "FLAT"]
start = {k: V.late_date(k, "mid", mid) for k in STEPS}          # need-by = the step's late date (no state moves)
start_hi = {k: V.late_date(k, "hi", hi) for k in STEPS}
early = {k: c[0][0] for k, c in mid["why"].items() if c}
XTEST_DAY = D(2027, 1, 13)      # the used stage's acceptance test: by Fri Jan 8, Wed Jan 13 at the latest (review section 7)
COMMISSION_DAYS = 3             # the cooling loop filled, leak-tested and run in before S2's WATER_OK interlock (cooling
                                # reviewer, review section 5: in hand by Jan 19 for S2a's Jan 22 in the middle case)
NAMES = {a["key"]: a["short"] for a in B.ASSEMBLY}
NAMES.update(XTEST="the used X-LSM150A's acceptance test (by Fri Jan 8, Wed Jan 13 at the latest; any return "
                   "opened by Fri Jan 22, before its window closes about Jan 29)", FT1="FT-1's parts, in by first tracks", SHOP="117 EB's stock for the pieces made here",
             FLAT="the flat pieces bought outside (S1-FT-0)", STOCK="117 EB's stock for the pieces made here",
             COOL="the cooling loop, commissioned before S2's interlocks (WATER_OK)")
for k in list(NAMES):
    NAMES["STOCK:" + k] = "117 EB's stock (pieces for " + NAMES[k] + ")"

STEP_OF = {}
for a in B.ASSEMBLY:
    for p in a["parts"]:
        STEP_OF.setdefault(p, a["key"])
STEP_OF["C6"] = "S1r"            # the cabinet's rails and terminals go on first (S1r), the enclosure at S1w
STATE_STEP = {"S1": "S1b", "S2": "S2a", "FT-0": "F0a", "FT-1": "FT1", "FT-1T3": "FT1", "FT-1V": "FT1"}
# rows with no assembly step: where the plan uses them (estimate from each row's text)
ROW_STEP = {"S2": "S1c", "S27": "S1c", "L11": "S1c", "B3": "S1a", "B4": "S1b", "E8": "S2b", "S10": "S2b",
            "S11": "S2b", "S25": "S2b", "S26": "S2b", "S4": "F0b", "B6": "F0b", "S13": "F0c", "S14": "F0c",
            "S15": "F0c", "S16": "F0c", "S17": "F0c", "S18": "F0c", "S19": "F0c", "S20": "F0c", "S21": "F0c",
            "S23": "F0c", "S24": "F0c", "S28": "F0c", "S3": "F0c", "F1": "SHOP", "F1t": "FT1", "M2": "FT1",
            "G2b": "FT1", "G3b": "FT1", "M3": "FT1", "E7": "FT1", "M1e": "FT1", "M1d": "FT1", "L9": "S2b",
            "L10": "S2b", "L10w": "S2b", "G10b": "F0b", "P1": "F0c", "C1": "S1c"}
ADD_STEP = {"A01": "F0c", "A05": "F0b", "A06": "S2b", "A21": "S2b", "A36": "S2b", "A37": "S2b", "A38": "S2b",
            "A39": "S2b", "A40": "S2b", "A41": "S2b", "A33": "S2b", "A34": "S2b", "A35": "S2b", "A31": "S1c",
            "A70": "FT1", **{f"A{n:02d}": "FT1" for n in range(7, 17)}}
ADD_LEAD = {"A01": (3, 7), "A05": (3, 10), "A06": (3, 5), "A21": (3, 5), "A36": (2, 4), "A37": (2, 4), "A38": (3, 7),
            "A39": (3, 7), "A40": (3, 7), "A41": (3, 7), "A33": (2, 4), "A34": (2, 4), "A35": (2, 4), "A31": (2, 4),
            "A70": (5, 10), "A07": (2, 5), "A08": (2, 5), "A09": (8, 12), "A10": (2, 5), "A11": (2, 4),
            "A12": (2, 4), "A13": (2, 4), "A14": (8, 12), "A15": (3, 6), "A16": (2, 4)}


def date_of(step, hi_case=False):
    s = start_hi if hi_case else start
    if step == "XTEST":
        return XTEST_DAY
    if step == "COOL":          # S2a's late date less the loop's commissioning days
        d = s["S2a"]
        n = COMMISSION_DAYS
        while n > 0:
            d -= dt.timedelta(days=1)
            if O.byu_day(d):
                n -= 1
        return d
    if step == "STOCK:FT1":      # stock for FT-1's pieces (and FT-1T3's): in by first tracks
        return (hi if hi_case else mid)["done"]["F0c"]
    if step.startswith("STOCK:") or step == "SHOP":     # 117 EB's stock: the latest stock date that moves no state
        return s["STOCK"]
    if step == "FT1":       # FT-1's parts: in by first tracks (FT-1 = the latest of them and first tracks, + 7 days)
        return (hi if hi_case else mid)["done"]["F0c"]
    return s.get(step)


ROWS = {r["id"]: r for r in csv.DictReader(open(FT / "shop/out/order-now.csv", newline=""))}
ORDER = {r["bom_id"]: r for r in csv.DictReader(open(FT / "bom-full/order-rows.csv", newline=""))}
ADDS = {r["add_id"]: r for r in csv.DictReader(open(FT / "budget-35k/adds.csv", newline=""))}
plan = [r for r in csv.DictReader(open(FT / "budget-35k/out/plan-rows.csv", newline=""))
        if r["phase"] == "now" and not r["bought"]]
present = {w: (CHANGES / f"{w}.csv").exists() for w in REVIEWERS}
A35_FIXED = any(r["bom_id"] == "A35" and "21-027" in r["part_number"] for r in plan)   # fixed in the repo at c1cb8fcd

# rig reads relayed by the review's lead (lab-Pi browser, 2026-12-19 02:17-02:21 UTC)
RIG = {
    "B0365": "AutomationDirect read Dec 19 02:20 UTC (rig): $143, 3 available. The plan needs 2: order first thing Jan 4 "
             "(it can't be backordered). If gone, the SL4848-VR (AC supply) is $143 with 37 available",
    "A35": "CHANGE the part number: Edmund Stock #21-027 (the repo's '47-630' is only the URL's page id); $145, 3 in stock "
           "(rig read Dec 19 02:18 UTC)",
    "B0093": "Solutions Direct read Dec 19 02:21 UTC (rig): $694.24, no stock or ship date shown",
    "A70": "Zaber read Dec 19 02:20 UTC (rig): $46, lead 1-5 days; Zaber closed Dec 25, Dec 28 and Jan 1, limited service "
           "Dec 24 - Jan 1, 'lead times may be longer than advertised until Jan 4, 2027'",
}
PENDING_BOM = {"B0093": "E1", "B0075": "L6", "A70": "X-USBDC", "B0369": "C3", "B0361": "C3"}
REVIEW = {"A06": "cooling", "A21": "cooling", "A36": "cooling", "A37": "cooling", "A38": "cooling", "A39": "cooling",
          "A40": "cooling", "A41": "cooling", "L8b": "optics", "A35": "optics", "A33": "cooling", "A34": "cooling"}
CHANGE = {
    "B0163": "CHANGE: don't order MK-07 as drawn (it can't seal PR 562's Ø57 port). Make port plate S in 117 EB "
             "(draw it by Dec 28; about 6 h, 3-13, on the ST-25Y and DM-1 Jan 6-8), or Xometry's US standard tier as the "
             "fallback (about $320, estimate). Review section 4",
    "B0150": "CHANGE before ordering: add PR 562's Ø57 port with its 4 tapped and 2 dowel holes, and PR 484's ten M5 "
             "holes, to MK-01's DXF (review section 4)",
    "B0426": "IDEC's FB3W-413Z is a 27-week factory order at Digi-Key: buy the in-stock 4-hole 22 mm box instead (RS "
             "showed 17 in stock at $54.61, Dec 17 via Findchips)",
    "B0025": "DROP (critical path): don't have 80/20 end-tap the 13 profiles. 8020.net puts end-tapped cuts on its "
             "'7-10 processing days' schedule against '2-5' for cut-only (shipping-information page, read Dec 17 00:56 "
             "UTC), and order-now.md already says 'order the lengths cut only and tap the ends by hand'. Model: the "
             "whole 80/20 order lands about Jan 25 instead of Jan 15, and S1, S2, first tracks and FT-1 each slip 5 "
             "working days. Tap the 13 M8 x 1.25 center bores in 117 EB instead (about 1 h, estimate)",
    "B0024": "DROP (critical path): as B0025, the two M12 x 1.75 end taps in the 45-series front posts: tap them in 117 EB",
    "B0395": "the review found no SDR-240-24 at TRC on Dec 18 (Digi-Key marketplace had 174); TRC's NDR-240-24 (219 "
             "in stock, Dec 18) is the in-stock swap. A distributor's own stock (2-4 days) in place of the row's "
             "marketplace lead (5-9) moves no state in the middle case",
}
SCHED_CHANGES = set(CHANGE) | (set() if A35_FIXED else {"A35"})   # rows decision 1 changes (two-reviewer flag)
if A35_FIXED:
    RIG["A35"] = "Edmund Stock #21-027: $145, 3 in stock (rig read Dec 19 02:18 UTC)"
ME = "decision-1"

# a line's own vendor lead when it isn't the row's slow vendor (BYU working days, vendor having the order to 350 EB;
# from order-now.csv's reads where a row is that vendor's alone, else an estimate)
VENDOR_LEAD = {"80/20": (5, 10), "McMaster": (1, 2), "Digi-Key": (2, 4), "Mouser": (2, 4), "AutomationDirect": (1, 2),
               "Bolt Depot": (3, 6), "Fastenal": (2, 5), "MSC": (2, 4), "Speedy Metals": (4, 7), "SendCutSend": (4, 7),
               "OSH Cut": (2, 4), "Uline": (2, 4), "Thorlabs": (2, 4), "TRC": (2, 4), "Digilent": (2, 4),
               "Swagelok": (3, 10), "Brennan": (3, 10), "Harris": (3, 10), "Unistrut": (5, 10), "Simpson": (3, 7),
               "Woodcraft": (3, 6), "Newark": (2, 4), "Edmund": (2, 4), "Amazon": (2, 5), "Global Industrial": (3, 7),
               "StepperOnline": (8, 12), "Tameson": (5, 10), "eletechsup": (6, 10), "Waveshare": (3, 7),
               "Phoenix": (2, 4), "IDEC": (2, 4), "Labfacility": (5, 10), "Bambu": (3, 7), "local gas": (3, 10)}
# leads for vendors that only the merged changes bring in, or that a change moves a line to (estimate unless noted)
NEW_VENDOR_LEAD = {**VENDOR_LEAD, "L-com": (2, 4), "Master Electronics": (2, 4), "Penn Tool": (2, 5),
                   "Zaber": (5, 10), "SIM Supply": (2, 4), "DirectMaterial": (3, 6), "PiShop": (2, 4),
                   "GovETS": (2, 4), "Electric Motor Warehouse": (2, 4), "Fresh Water": (2, 4), "Jahnda": (3, 6),
                   "Boss Laser": (3, 5), "Fisher": (2, 5)}
UNNAMED = "(vendor to choose)"
UNNAMED_RAW = ("", "(any)", "(any; ftdi chip)", "(to name)", "(not chosen)", "(vendor not chosen in the order rows)",
               "a lab supplier", "a tool supplier", "(hardware store)", "(various)", "a plumbing supplier")
VENDOR_ALIAS = {"Pi Shop US": "PiShop.us", "Boss Laser": "Boss Laser (S&A / TEYU dealer)",
                "Omega (DwyerOmega)": "Omega Engineering (DwyerOmega)", "GoVets (Control Devices)": "GovETS",
                "Amazon (third-party seller)": "Amazon", "Amazon (ships from Amazon)": "Amazon"}


def norm_vendor(v):
    v = (v or "").strip()
    if v.lower() in UNNAMED_RAW:
        return UNNAMED
    return VENDOR_ALIAS.get(v, v)


def vlead(vendor, table=VENDOR_LEAD):
    for k, v in table.items():
        if k.lower() in vendor.lower():
            return v
    return None


def new_lead(vendor):
    vl = vlead(vendor, NEW_VENDOR_LEAD)
    return (vl, "vendor default (estimate)") if vl else ((2, 5), "estimate (vendor not chosen)")


def lead_of(rid, bom, add_id, sec, vendor=""):
    if add_id:
        return ADD_LEAD.get(add_id, (2, 4)), "estimate" if add_id not in ("A70",) else "vendor (Zaber: 1-5 days) plus border"
    if bom in ("B0369",):
        return (6, 10), "row (eletechsup ships from China)"
    if rid == "C3":
        return J.C3_REST, "row's in-stock lines (Digi-Key, Digilent: 2-4)"
    if rid == "outside pieces" or rid == "cnc-compare":
        v = ORDER.get(bom, {}).get("vendor", "")
        return ((2, 4) if "OSH" in v else (4, 7)), "vendor estimate (order-now.md section 5)"
    if rid in V.LEADS and V.LEADS[rid]:
        return V.LEADS[rid], "estimate"
    if rid == "C5":
        return V.C5_LEAD["row"], "row"
    r = ROWS.get(rid)
    if r:
        ld = J.lead(r)
        row_v = r["vendor"].split(";")[0].split("+")[0].split("/")[0].strip()
        vl = vlead(vendor)
        if ld and (not vl or vlead(row_v) == vl or vendor.lower()[:6] in r["vendor"].lower()[:12]):
            return ld, "row" if r["lead_bd_high"] else "row (assumed)"
        if vl:
            return vl, "vendor default (the row's lead is another vendor's)"
        if ld:
            return ld, "row" if r["lead_bd_high"] else "row (assumed)"
    vl = vlead(vendor)
    if vl:
        return vl, "vendor default"
    return (2, 4), "estimate"


def money(e):
    return f"{e:.2f}" if e >= 1 or e == 0 else f"{e:.5f}"


# ---------------------------------------------------------------- the cap plan's lines
out = []
for r in plan:
    bom, rid = r["bom_id"], r["order_list_id"]
    add_id = bom if r["kind"] == "added line" else ""
    if r["source"] == "already in the lab":
        continue
    o = ORDER.get(bom, {})
    a = ADDS.get(add_id, {})
    qty = a.get("qty") or r["packs"] or o.get("packs") or o.get("qty_FT-1") or "1"
    try:
        q = float(qty)
    except ValueError:
        q = 1.0
    cost = float(r["cost_now"] or 0)
    each = (cost / q) if q else cost
    vendor = r["vendor"] or o.get("vendor", "") or "(vendor not chosen in the order rows)"
    pn = r["part_number"] or o.get("part_number", "")
    if add_id == "A35" and not A35_FIXED:
        pn = "Edmund #21-027 (repo: 47-630)"
    # where it is needed
    if add_id:
        step = ADD_STEP.get(add_id, "FT1")
    elif rid in ("outside pieces", "cnc-compare"):
        pid = pn
        st = P.get(pid, {}).get("state") or ("FT-1" if pid.startswith(("MK-08", "MK-28", "MK-29", "MK-30", "MK-15"))
                                              else "FT-0")
        step = "FLAT" if st in ("S1", "S2", "FT-0") else "FT1"
        if pid == "MK-07":
            step = "F0a"
    elif r["section"].startswith("C") or r["subassembly"].startswith("Raw stock"):
        step = "SHOP"
        k = ROW_STEP.get(rid) or STEP_OF.get(rid) or STATE_STEP.get(ROWS.get(rid, {}).get("first_needed_state", ""))
        if k and k not in ("SHOP",):
            step = "STOCK:" + k
    elif r["subassembly"].startswith("Build consumables"):
        step = "S1a"
    else:
        step = ROW_STEP.get(rid) or STEP_OF.get(rid) or STATE_STEP.get(ROWS.get(rid, {}).get("first_needed_state", ""), "FT1")
        if rid == "C6" and r["source"] == "buy" and "rail" not in r["description"].lower() and "DIN" not in r["description"]:
            step = "S1w"
    if add_id == "A70":
        step = "XTEST"
    lead, lsrc = lead_of(rid, bom, add_id, r["section"], vendor)
    heavy = bool(ROWS.get(rid, {}).get("over_70_lb")) and rid in ("B1",) and "Global" in vendor
    notes = []
    cond = PENDING_BOM.get(bom)
    if cond:
        notes.append(f"CONDITIONAL: order only if the Dec 18 order ({cond}) did not go through")
    if bom in CHANGE:
        notes.append(CHANGE[bom])
    if pn in ("MK-02d", "MK-02e"):
        notes.append("WATCH: Sterling decides by Tue Dec 22 whether a CAD run redraws the cover-slide holder's bore for "
                     "the 1.5 degree head tilt (Ø94 at (0, -5)) by Dec 23; if not, buy as drawn (the default) and remake "
                     "MK-02d and MK-02e with the tilt (about $80 for both). Review section 2, What to do 6")
    if pn == "MK-18b":
        notes.append("black anodized: SendCutSend's anodizing page says black adds 1-3 days (older pages: 7-10), read via "
                     "search Dec 19 02:41 UTC; the plate is for S1's checks (late date Jan 21), so no state moves (estimate)")
    if pn == "MK-15d":
        notes.append("MON5's hold-down: acoustic emission is deferred to after first coupons (budget-35k later.csv), so "
                     "this $16 piece can wait with it")
    if bom in RIG or add_id in RIG:
        notes.append(RIG.get(bom) or RIG.get(add_id))
    if r["source"] == "from PSC stock":
        notes.append("from PSC stock: not an ME Orders purchase ($0 in the plan)")
    if rid == "B1" and "Global" in vendor:
        notes.append("ship to the freight address (ELLB dock, 2350 N Freedom Blvd), addressed to a full-time BYU employee; "
                     "the model adds 2 working days at the dock")
    if add_id in ("A06", "A21"):
        notes.append("if it ships LTL: the freight address (ELLB dock), addressed to a full-time BYU employee")
        if not present["cooling"]:
            notes.append("Cooling reviewer's draft: Boss Laser CW-6000 (SKU 400019, $1,395) if Boss confirms a 110 V "
                         "DH/DI, else this CW-5200-class 110 V at $747 plus the Procon set; ordered Jan 4, commissioned "
                         "about Jan 13-15 (estimate); latest order about Thu Jan 7 (middle case)")
    if r["price_status"]:
        notes.append("price note: " + r["price_status"][:140])
    plabel = "estimate" if ("estimate" in (r["price_status"] + a.get("price_basis", "")).lower()
                            or o.get("note", "").lower().startswith("estimate")) else "vendor"
    if plabel == "vendor" and ("Digi-Key" in vendor or "Mouser" in vendor):
        plabel = "repo read (Digi-Key and Mouser refused the rig Dec 19)"
    if r["source"] == "from PSC stock":
        plabel = "plan ($0: PSC stock)"
    out.append(dict(rid=rid, bom=bom, add_id=add_id, row=(f"{rid} ({bom})" if rid and bom and rid != bom else (rid or bom)),
                    vendor=norm_vendor(vendor), vendor_raw=vendor, part_number=pn, qty=qty, q=q, item=r["description"],
                    each=each, ext=cost, price_label=plabel, step=step, lead=lead, lsrc=lsrc, heavy=heavy,
                    cond=bool(cond), alt=False, stock=r["source"] == "from PSC stock",
                    drop=bom in CHANGE and CHANGE[bom].startswith("DROP"), notes=notes, wnotes=[],
                    reviewers={ME} if (bom in SCHED_CHANGES or add_id in SCHED_CHANGES) else set(),
                    review=REVIEW.get(add_id or rid), new=False))
    if out[-1]["vendor"] == UNNAMED and vendor.lower() not in ("", "(vendor not chosen in the order rows)"):
        out[-1]["notes"].append(f"vendor hint: {vendor.strip('()')}")

# lines the order rows lack
out.append(dict(rid="F0a", bom="", add_id="", row="F0a", vendor="117 EB (make) or Xometry (fallback)",
                vendor_raw="", part_number="port plate S (PR 562)", qty="1", q=1.0,
                item="Port plate S: MK-07 redrawn as a Ø100 flange with a face O-ring, two AS568-112 rod seals and a boss "
                     "(not yet drawn)", each=0.0, ext=0.0,
                price_label="no quote (MK-07: $203 economy, $318 standard at Xometry, Dec 17)", step="F0a",
                lead=(0, 0), lsrc="made in 117 EB Jan 6-8, or Xometry's standard tier", heavy=False, cond=False,
                alt=False, stock=False, drop=False, reviewers={ME}, review=None, new=True, wnotes=[],
                notes=["NEW: not in the order rows. Owner and drawing needed by Dec 28 (review section 4); paid from "
                       "MK-07's $203 row"]))
pre_total = sum(x["ext"] for x in out if not (x["drop"] or x["stock"] or x["cond"] or x["alt"]))
pre_cond = sum(x["ext"] for x in out if x["cond"] and not x["drop"])
pre_vendor = defaultdict(float)
for x in out:
    if not (x["drop"] or x["stock"] or x["cond"] or x["alt"]):
        pre_vendor[x["vendor"]] += x["ext"]

# ---------------------------------------------------------------- merge the other reviewers' change files
ACTIONS = (("KEEP", "KEEP"), ("CHANGE", "CHANGE"), ("ADD", "ADD"), ("NEW", "ADD"), ("DROP", "DROP"),
           ("DON'T ORDER", "DROP"), ("ONLY IF", "ONLY IF"), ("OPTIONAL", "ONLY IF"), ("HOLD", "ONLY IF"))
EARLY_KEYS = ("ebay window", "return window", "keep/return", "bench gate", "bench check", "30 days", "acceptance test", "knob test", "vf-4",
              "xy2-100", "+-15 v")
# a price a change line left blank, filled from another repo read
PRICE_FILL = {("power", "A3092012-1"): (20, 3.84, "vendor (AutomationDirect: '$76.80 for the 20 ft minimum, then by "
                                                  "the foot; in stock', read Dec 18 01:50 UTC; budget-35k/adds.csv on "
                                                  "claude/ft1-wiring-gas-20261217 at 2837a3a2): 10 ft needed")}
SPLIT = {("power", "DW-AS-624-M8-001")}     # 'one of its two ... becomes this': the target keeps the rest of its qty


def action_of(d):
    n = d["note"].strip().upper()
    if re.search(r"\balt\b", d["row"], re.I) or "alt" in d["priority"].lower() or n.startswith("FALLBACK"):
        return "ALT"
    for key, act in ACTIONS:
        if n.startswith(key):
            return act
    if d["priority"].strip() == "0":
        return "ONLY IF"
    return "KEEP"


def is_new(row):
    return bool(re.search(r"\b(new|tool|none)\b", row, re.I)) or re.search(r"\balt\b", row, re.I) is not None


def targets_for(d):
    row = d["row"].strip()
    if is_new(row):
        return []
    m = re.search(r"\b(B\d{4})\b", row) or re.fullmatch(r"(A\d{2})", row) or re.search(r"\((A\d{2})\)", row)
    if m:
        return [x for x in out if x["bom"] == m.group(1) and not x["new"]]
    base = row.split()[0]
    toks = [t.strip() for t in re.split(r"\s\+\s", d["part_number"]) if t.strip()]
    return [x for x in out if x["rid"] == base and not x["new"] and toks
            and any(t in x["part_number"] or t in x["item"] for t in toks)]


def base_row(row):
    m = re.search(r"\((A\d{2}|B\d{4})\)", row)
    if m:
        return m.group(1)
    return row.split()[0] if row.split() else row


def num(s):
    try:
        return float(str(s).replace(",", "").replace("$", "").strip())
    except ValueError:
        return None


def norm_label(label):
    l = label.strip()
    low = l.lower()
    if low.startswith(("vendor", "estimate", "repo read")):
        return l
    if low.startswith("search snippet"):
        return "vendor (" + l + ")"
    if low.startswith("price not read"):
        return "no price (" + l + ")"
    return "repo read (" + l + ")"


def map_step(nf, reviewer):
    low = nf.strip().lower()
    if reviewer == "cooling":       # the loop is dated by its commissioning before S2a; the dump's tap water by S2b
        return "S2b" if low.startswith("s2b") else "COOL"
    if low.startswith("ft-1"):      # e.g. JB1: the stage inside the box, not its bench test (review section 7)
        return "FT1"
    if any(k in low for k in ("x-lsm150a", "zaber", "knob test")):
        return "XTEST"
    if low.startswith("s2a"):
        return "S2a"
    if low.startswith("s2b"):
        return "S2b"
    if low.startswith("s2"):
        return "S2a" if "interlock" in low else "S2b"
    if low.startswith(("s1", "a30", "the laser's boot")):
        return "S1b"
    if low.startswith("ft-0"):
        return "F0a"
    if low.startswith(("ft-1", "after ft-0")):
        return "FT1"
    return "FT1"


def take_date(x, d):
    """Keep a reviewer's earlier need-by when it comes from a window, a bench gate or the stage's test."""
    blob = (d["need_for"] + " " + d["item"]).lower()
    try:
        wd = dt.date.fromisoformat(d["need_by"])
    except ValueError:
        return
    if any(k in blob for k in EARLY_KEYS) and (not x.get("wdate") or wd < x["wdate"]):
        x.update(wdate=wd, wdate_by=d["reviewer"], wdate_why=d["need_for"][:110])


def apply_fields(x, d):
    if d["vendor"]:
        v = norm_vendor(d["vendor"])
        if v != x["vendor"]:
            x["lead"], x["lsrc"] = new_lead(v)
            if v == UNNAMED and d["vendor"].lower() not in UNNAMED_RAW[:1]:
                x["notes"].append(f"vendor hint: {d['vendor'].strip('()')}")
        x["vendor"] = v
    if d["part_number"]:
        x["part_number"] = d["part_number"]
    if d["item"]:
        x["item"] = d["item"]
    q, e = num(d["qty"]), num(d["price_each_usd"])
    fill = PRICE_FILL.get((d["reviewer"], d["part_number"]))
    if fill:
        q, e, lab = fill
        x["price_label"] = lab
    elif e is not None:
        x["price_label"] = norm_label(d["price_label"])
    if q is not None and q > 0:
        x["q"], x["qty"] = q, (str(int(q)) if q == int(q) else str(q))
    if e is not None:
        x["each"] = e
    if (q is not None and q > 0) or e is not None:
        x["ext"] = round(x["each"] * x["q"], 2)


merged = []
for w in REVIEWERS:
    f = CHANGES / f"{w}.csv"
    if not f.exists():
        continue
    for n, d in enumerate(csv.DictReader(open(f, newline="", encoding="utf-8")), start=2):
        d = {k: (v or "").strip() for k, v in d.items()}
        d["reviewer"] = w
        act = action_of(d)
        tg = targets_for(d)
        wnote = (w, act, d["note"])
        if tg and act in ("KEEP", "CHANGE", "ONLY IF", "DROP") and (w, d["part_number"]) not in SPLIT:
            for x in tg:
                if act in ("CHANGE", "ONLY IF"):
                    apply_fields(x, d)
                if act == "ONLY IF":
                    x["cond"] = True
                if act == "DROP":
                    x["drop"] = True
                if w == "cooling" and not d["need_for"].lower().startswith("s2b"):
                    x["step"] = "COOL"      # the cooling reviewer dates the loop by its commissioning before S2a
                x["wnotes"].append(wnote)
                x["reviewers"].add(w)
                take_date(x, d)
            merged.append(dict(reviewer=w, line=n, action=act, row=d["row"], part=d["part_number"],
                               targets=[x["row"] for x in tg]))
            continue
        # a new line: ADD, an alternative, a conditional extra, a split, or a change to a line not on this list
        x = dict(rid=base_row(d["row"]), bom="", add_id="", vendor=UNNAMED, vendor_raw=d["vendor"],
                 row=(f"new ({w})" if d["row"].strip("() ").lower() == "new" else d["row"]),
                 part_number="", qty="0", q=0.0, item="", each=0.0, ext=0.0, price_label="no price", step="FT1",
                 lead=(2, 5), lsrc="estimate", heavy=False, cond=act == "ONLY IF", alt=act == "ALT", stock=False,
                 drop=act == "DROP", notes=[], wnotes=[wnote], reviewers={w}, review=None, new=True)
        x["vendor"] = None
        apply_fields(x, d)
        if x["vendor"] is None:
            x["vendor"] = UNNAMED
        x["lead"], x["lsrc"] = new_lead(x["vendor"])
        if (w, d["part_number"]) in SPLIT and tg:
            t = tg[0]
            t["q"] -= x["q"]
            t["qty"] = str(int(t["q"])) if t["q"] == int(t["q"]) else str(t["q"])
            t["ext"] = round(t["each"] * t["q"], 2)
            t["wnotes"].append((w, act, f"(split) {x['q']:.0f} of this line's qty becomes {d['part_number']}, the next "
                                        f"line"))
            t["reviewers"].add(w)
            x.update(step=t["step"], lead=t["lead"], lsrc=t["lsrc"], rid=t["rid"] or t["bom"], row=t["row"])
        else:
            x["step"] = map_step(d["need_for"], w)
        if act == "ALT":
            x["notes"].append("ALTERNATIVE: replaces the line it names only if its condition holds; not in any total")
        if act == "DROP" and not tg:
            x["notes"].append("not on this list (no line to drop); kept so the office doesn't add it")
        if act in ("KEEP", "CHANGE") and not tg:
            x["notes"].append(f"the change file says {act}, but the cap plan's Jan 4 lines have no such line: added")
        take_date(x, d)
        out.append(x)
        merged.append(dict(reviewer=w, line=n, action=act, row=d["row"], part=d["part_number"], targets=[]))

# reviewers' notes on lines that were under review; the two-reviewer flag
touch = defaultdict(set)
for x in out:
    if x["reviewers"]:
        touch[x["rid"] or x["add_id"] or x["row"]] |= x["reviewers"]
for x in out:
    w = x["review"]
    if w:
        if w in x["reviewers"]:
            pass
        elif present.get(w):
            x["notes"].append(f"the {w} reviewer's change file leaves it as the plan has it")
        else:
            x["notes"].append(f"UNDER REVIEW ({w} reviewer): kept as the plan has it")
    k = x["rid"] or x["add_id"] or x["row"]
    if x["reviewers"] and len(touch[k]) >= 2 and k not in ("new", "(new)", "(none)"):
        names = sorted(touch[k])
        x["notes"].insert(0, f"FLAG: row {k} has changes from {', '.join(names[:-1])} and {names[-1]}; all notes kept")


# ---------------------------------------------------------------- dates, slack and priority
def schedule(x):
    step = x["step"]
    need, need_hi = date_of(step), date_of(step, True)
    dn = []
    wd = x.get("wdate")
    if wd and (need is None or wd < need):
        dn.append(f"need-by {wd:%b %-d} is the {x['wdate_by']} reviewer's ({x['wdate_why']}); the schedule's late date "
                  f"is {need:%b %-d}" if need else f"need-by {wd:%b %-d} is the {x['wdate_by']} reviewer's")
        need = need_hi = wd
    lo, hi_ = x["lead"]
    j = J.jan4_dates("ME Orders", lo, hi_, x["heavy"])
    inhand, inhand_hi = j["mid"], j["hi"]
    slack = J.bdays(inhand, need) if need else None
    slack_hi = J.bdays(inhand_hi, need_hi) if need_hi else None
    latest = O.latest_approval("ME Orders", hi_, need, first=D(2027, 1, 4)) if need else None
    if x["drop"] and x["new"]:
        dn = []
    elif x["lead"] != (0, 0):
        dn.append(f"lead {lo}-{hi_} working days ({x['lsrc']}); in hand {inhand:%b %-d} middle, {inhand_hi:%b %-d} high "
                  f"if placed Jan 5")
    if slack is not None and x["lead"] != (0, 0) and not (x["drop"] and x["new"]):
        dn.append(f"slack {slack} working days middle, {slack_hi} high")
    if x["row"].split(" (")[0] in ("A06", "A06 alt", "A21"):
        dn.append("in the Dec 23 approval, on the card, or in the second request placed by Wed Jan 6 (review section 5)")
    elif latest and latest > D(2027, 1, 5) and x["lead"] != (0, 0) and not (x["drop"] and x["new"]):
        dn.append(f"can wait: approve by {latest:%a %b %-d} and it is still in time (expected case, high lead)")
    if x["lead"] == (0, 0):
        slack, slack_hi = 0, 0
    if slack is None:
        pr = "4"
    elif slack <= 1 or (slack_hi is not None and slack_hi <= 1):
        pr = "1"      # on the path: one working day of float or less (the 80/20 frame and the cabinet's table
                      # show 1 day each alone, but land together and share the same hours, so together they set S1)
    elif slack <= 3:
        pr = "2"
    elif slack <= 8:
        pr = "3"
    else:
        pr = "4"
    if x["cond"] or x["alt"]:
        pr = "C" + pr
    if x["stock"]:
        pr = "S"
    if x["drop"]:
        pr = "D"
    if x["drop"] and x["new"]:
        need = None
    x.update(priority=pr, need=need, slack=slack if slack is not None else 99, dnotes=dn,
             need_for=f"{NAMES.get(step, step)} ({step})" if not (x["drop"] and x["new"]) else "")


for x in out:
    schedule(x)


def note_of(x):
    parts = list(x["notes"]) + [f"[{w} {act}] {t}" for w, act, t in x["wnotes"]] + x["dnotes"]
    return "; ".join(p for p in parts if p)


RANK = {"D": 0, "C1": 1.1, "C2": 1.2, "C3": 1.3, "C4": 1.4, "1": 2, "2": 3, "3": 4, "4": 5, "S": 9}
out.sort(key=lambda x: (RANK.get(x["priority"], 6), x["need"].isoformat() if x["need"] else "9999", x["slack"],
                        x["vendor"], x["row"]))
cols = ["priority", "row", "vendor", "part_number", "qty", "item", "price_each_usd", "price_label", "need_by",
        "need_for", "note"]
with open(OUTDIR / "jan4.csv", "w", newline="") as fh:
    wr = csv.writer(fh)
    wr.writerow(cols)
    for x in out:
        wr.writerow([x["priority"], x["row"], x["vendor"], x["part_number"], x["qty"], x["item"],
                     money(x["each"]) if (x["each"] or not x["new"]) else "", x["price_label"],
                     x["need"].isoformat() if x["need"] else "", x["need_for"], note_of(x)])


# ---------------------------------------------------------------- totals
def bucket(x):
    if x["drop"]:
        return "D"
    if x["stock"]:
        return "S"
    if x["alt"]:
        return "alt"
    if x["cond"]:
        return "cond"
    return "now"


by = defaultdict(lambda: dict(n=0, usd=0.0, cond=0.0, alt=0.0, pr=set(), need=None, rows=set(), labels=set()))
byp = defaultdict(lambda: dict(n=0, usd=0.0))
for x in out:
    b = bucket(x)
    byp[x["priority"]]["n"] += 1
    byp[x["priority"]]["usd"] = round(byp[x["priority"]]["usd"] + (x["ext"] if b in ("now", "cond", "alt") else 0), 2)
    if b in ("D", "S"):
        continue
    v = by[x["vendor"]]
    v["n"] += 1
    v[{"now": "usd", "cond": "cond", "alt": "alt"}[b]] += x["ext"]
    v["pr"].add(x["priority"])
    v["rows"].add(x["rid"] or x["add_id"] or x["row"])
    v["labels"].add(x["price_label"].split(" (")[0].split(":")[0])
    if x["need"] and b != "alt":
        v["need"] = min(v["need"], x["need"].isoformat()) if v["need"] else x["need"].isoformat()
tot = sum(v["usd"] for v in by.values())
cond = sum(v["cond"] for v in by.values())
alt = sum(v["alt"] for v in by.values())
named = {k: v for k, v in by.items() if k != UNNAMED}
largest = max(named.items(), key=lambda kv: kv[1]["usd"])
largest_c = max(named.items(), key=lambda kv: kv[1]["usd"] + kv[1]["cond"])
over = sorted(k for k, v in named.items() if v["usd"] + v["cond"] > 3500)
summ = json.load(open(FT / "budget-35k/out/summary.json"))
delta_v = {k: round(v["usd"] - pre_vendor.get(k, 0.0), 2) for k, v in by.items() if abs(v["usd"] - pre_vendor.get(k, 0.0)) > 0.005}
delta_v.update({k: round(-u, 2) for k, u in pre_vendor.items() if k not in by and u})
json.dump(dict(total=round(tot, 2), conditional=round(cond, 2), alternatives=round(alt, 2), lines=len(out),
               before_merge=dict(total=round(pre_total, 2), conditional=round(pre_cond, 2)),
               merge_change_by_vendor=dict(sorted(delta_v.items(), key=lambda kv: -abs(kv[1]))),
               reviewers_merged={w: present[w] for w in REVIEWERS}, merged=merged,
               by_priority={k: byp[k] for k in sorted(byp, key=lambda p: RANK.get(p, 6))},
               largest_vendor=dict(vendor=largest[0], usd=round(largest[1]["usd"], 2)),
               largest_vendor_with_conditional=dict(vendor=largest_c[0],
                                                    usd=round(largest_c[1]["usd"] + largest_c[1]["cond"], 2)),
               over_3500=over,
               by_vendor={k: dict(n=v["n"], usd=round(v["usd"], 2), cond=round(v["cond"], 2), alt=round(v["alt"], 2),
                                  priorities=sorted(v["pr"], key=lambda p: RANK.get(p, 6)), first_need=v["need"],
                                  rows=sorted(v["rows"]), labels=sorted(v["labels"])) for k, v in by.items()},
               left_to_buy_total=summ["left_to_buy_total"], left_to_buy_hardware=summ["left_to_buy_hardware"],
               headroom=summ["headroom"]), open(OUTDIR / "jan4-totals.json", "w"), indent=1, default=str)
print(len(out), "lines; unconditional", round(tot, 2), "(before the merge", round(pre_total, 2), ") conditional",
      round(cond, 2), "(before", round(pre_cond, 2), ") alternatives", round(alt, 2))
print("priority counts:", {p: byp[p]["n"] for p in sorted(byp, key=lambda p: RANK.get(p, 6))})
print("largest vendor:", largest[0], round(largest[1]["usd"], 2), "| over $3,500:", over or "none")
print("reviewers merged:", {w: sum(1 for m in merged if m["reviewer"] == w) for w in REVIEWERS if present[w]})
json.dump(dict(late_mid={k: str(v) for k, v in start.items()}, late_hi={k: str(v) for k, v in start_hi.items()},
               early_mid={k: str(v) for k, v in early.items()}), open(OUTDIR / "late-dates.json", "w"), indent=1)
