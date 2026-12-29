"""Audit 8: this audit's line changes, written in the Jan 4 list's own columns.

A proposal only. It is applied to nothing: the list, its change files and the open PRs are untouched. The columns
are those of shop/out/jan4.csv and shop/jan4-changes/*.csv, and each note starts with the action word those files
use (CHANGE, DROP, HOLD, ONLY IF, ADD), followed by the list line it refers to, so that whoever rebuilds the list
can take the rows one at a time.

    python3 proposed_changes.py <shop/out/jan4.csv> out/line-check.csv out/open-pr-lines.csv out/jan4-changes-audit8.csv \\
        [out/no-vendor-sellers.csv [out/in-stock-equals.csv]]

Sources: the verdicts of checks/verdicts.csv as joined in out/line-check.csv (prices and stock read Dec 28, 2026),
and the open PRs' adds that have no line on the list (out/open-pr-lines.csv). Standard library only.
"""
import csv
import sys

JAN4, LINECHECK, PRLINES, OUT = sys.argv[1:5]
SELLERS = sys.argv[5] if len(sys.argv) > 5 else None
EQUALS = sys.argv[6] if len(sys.argv) > 6 else None
COLS = ["priority", "row", "vendor", "part_number", "qty", "item", "price_each_usd", "price_label", "need_by",
        "need_for", "note"]
READ = "read Dec 28, 2026"

jan4 = {i: r for i, r in enumerate(csv.DictReader(open(JAN4, newline="")), start=2)}
lc = {int(r["list_line"]): r for r in csv.DictReader(open(LINECHECK, newline=""))}
pr = list(csv.DictReader(open(PRLINES, newline="")))

# A named replacement for a list line: only the cells that change. Prices are the ones read on Dec 28.
OVERRIDE = {
    11: dict(priority="1"),
    23: dict(vendor="Digi-Key", part_number="1757019", qty="3", price_each_usd="1.81", price_label=f"Digi-Key API, {READ}"),
    24: dict(vendor="Digi-Key", price_each_usd="1.25", price_label=f"Digi-Key keyword read, {READ}"),
    27: dict(vendor="Digi-Key"),
    97: dict(vendor="McMaster-Carr", part_number="AS568-031, FKM (number to pick)"),
    165: dict(vendor="Digi-Key"),
    166: dict(vendor="Digi-Key"),
    173: dict(vendor="McMaster-Carr", part_number="3190K809", qty="1", price_each_usd="8.74", price_label="PR 517's adds.csv"),
    223: dict(price_each_usd="204.54", price_label=f"Gems' page, {READ}"),
    224: dict(vendor="Digi-Key", part_number="TC-T-NPT-U-72 (Digi-Key 5880-TC-T-NPT-U-72-ND)", price_each_usd="102.73",
              price_label=f"Digi-Key API, {READ}: 3 in stock"),
    243: dict(qty="1"),
    246: dict(vendor="RS (confirm stock on the day)"),
    249: dict(part_number="D4NS-4CF", qty="3", price_each_usd="96.91",
              price_label=f"Digi-Key API, {READ}: 139 in stock; Sager showed 4 at $69.78"),
    252: dict(vendor="Digi-Key", part_number="XB5AG21 + 2 x ZBE101", price_each_usd="114.51",
              price_label=f"Digi-Key API, {READ}: 26 and 3,518 in stock ($90.41 + 2 x $12.05)"),
    254: dict(vendor="Digi-Key", part_number="XW1E-BV404M-R", price_each_usd="60.27",
              price_label=f"Digi-Key API, {READ}: 603 in stock"),
    303: dict(price_each_usd="80.22", price_label=f"DwyerOmega's page, {READ}: 1 in stock"),
    317: dict(part_number="CWBS18-33-30C03", price_each_usd="137.00",
              price_label=f"AutomationDirect's page, {READ}: 34 available"),
    374: dict(price_each_usd="75.90", price_label="PR 562's figure for the 250 mm kit"),
    375: dict(price_each_usd="28.79", price_label="PR 562's figure for the 200 mm rails"),
    384: dict(part_number="1568-16771-ND"),
    398: dict(vendor="McMaster-Carr", part_number="4084T66", qty="3", price_each_usd="17.42", price_label="PR 517's adds.csv"),
}
# PR adds that replace a list line this file already changes (so they are not added a second time), or that this
# audit replaces (PR 500's A30 is the canceled rev A board; round 6 is added below).
COVERED = {("506", "A55"), ("506", "A56"), ("506", "A57"), ("517", "A32"), ("517", "A33"), ("500", "A30")}
PR_ON_LINE = {("500", "A494-8"): 185, ("500", "A494-1"): 183, ("500", "A494-2"): 184}
# PR adds whose price this audit read itself on Dec 28
READ_ADDS = {("506", "A48"): ("26.80", f"Digi-Key API, {READ}: 631 in stock (PR 506 has $34.80)")}

WORD = {"change": "CHANGE", "buy now": "CHANGE", "keep, new price": "CHANGE", "drop": "DROP", "hold": "HOLD",
        "decide": "ONLY IF", "recheck": "HOLD"}
rows = []
for i in sorted(lc):
    v = lc[i]
    if v["priority"][:1] not in "1234C":
        continue
    verdict, note = v["verdict"], v["verdict_note"]
    if verdict not in WORD:
        continue
    if verdict == "recheck" and not note:
        continue                      # an automatic "unclear": nothing to change until someone reads the page
    base = dict(jan4[i])
    if verdict == "keep, new price" and v["read_price_each_usd"] and i not in OVERRIDE:
        base.update(price_each_usd=v["read_price_each_usd"], price_label=f"vendor page, {READ}")
    if not note:
        if v["check"] == "no stock":
            note = f"on Dec 28 the page read: {v['stock']}; {v['lead']}"
        elif v["check"] == "price":
            note = (f"${v['read_price_each_usd']} each on the vendor's page on Dec 28, not ${v['list_price_each_usd']} "
                    f"({float(v['price_delta_ext_usd']):+.2f} on the line)")
        else:
            note = f"the page is not this part: {v['read_note'][:200]}"
    base.update(OVERRIDE.get(i, {}))
    for (p, aid), line in PR_ON_LINE.items():
        if line == i:
            a = next(r for r in pr if r["pr"] == p and r["id"] == aid)
            base.update(vendor=a["vendor"], part_number=a["part_number"], qty=a["qty"], price_each_usd=a["unit_usd"],
                        price_label=f"PR {p}'s adds.csv ({aid})")
            note = f"PR {p} ({aid}) replaces this line: {a['item'][:140]}. {note}"
    lead = {"recheck": "HOLD until checked", "keep, new price": "CHANGE the price", "buy now": "CHANGE to a firm line"}
    base["note"] = f"{lead.get(verdict, WORD[verdict])} (list line {i}" + (f", {v['finding']}" if v["finding"] else "") + f"): {note}"
    rows.append({k: base.get(k, "") for k in COLS})
# lines the open PRs replace that carry no verdict of this audit
for (p, aid), line in PR_ON_LINE.items():
    if not any(f"(list line {line}" in r["note"] for r in rows):
        a = next(r for r in pr if r["pr"] == p and r["id"] == aid)
        base = dict(jan4[line])
        base.update(vendor=a["vendor"], part_number=a["part_number"], qty=a["qty"], price_each_usd=a["unit_usd"],
                    price_label=f"PR {p}'s adds.csv ({aid})",
                    note=f"CHANGE (list line {line}, B3): PR {p} ({aid}) replaces this line: {a['item'][:160]}")
        rows.append({k: base.get(k, "") for k in COLS})

# The no-vendor lines (B10): the seller a helper found for each on Dec 29 (out/no-vendor-sellers.csv). A line this
# file already holds (322) keeps its row; a line it already changes (23, 24, 27) takes the seller's part number.
if SELLERS:
    def short(text, n=230):
        text = " ".join(text.split())
        if len(text) <= n:
            return text
        cut = text[:n].rsplit(". ", 1)[0]
        return (cut if len(cut) > 60 else text[:n].rsplit(" ", 1)[0]) + "."
    have = {int(r["note"].split("(list line ")[1].split(",")[0].split(")")[0]): r for r in rows}
    for s in csv.DictReader(open(SELLERS, newline="")):
        i = int(s["list_line"])
        vendor = s["proposed_vendor"].strip()
        if not vendor or "one item" in vendor.lower() or jan4[i]["priority"][:1] not in "1234":
            continue                  # no seller, one part of a kit, or the conditional line 9
        if i in have and have[i]["note"].startswith("HOLD"):
            continue
        part = s["vendor_part_number"] or s["maker_part_number"]
        maker = f" ({s['maker_part_number']})" if s["vendor_part_number"] and s["maker_part_number"] else ""
        cells = dict(vendor=vendor.split(" (")[0] if "Marketplace" not in vendor else vendor, part_number=part + maker)
        if s["price_each_usd"]:
            cells.update(price_each_usd=s["price_each_usd"],
                         price_label=f"{s['how_read'].split(' (')[0]}, read Dec 29, 2026: {s['stock_text']}")
        else:
            cells.update(price_label=f"{jan4[i]['price_label']} (the seller's price is not shown without a login); "
                                     f"{s['stock_text']} on Dec 29, 2026")
        if s["qty_to_order"] and s["qty_to_order"] != jan4[i]["qty"]:
            cells.update(qty=s["qty_to_order"])
        tail = "" if s["meets_line"] == "yes" else " It meets the line only in part: read the seller's note first."
        note = (f"CHANGE (list line {i}, B10): name the seller. Sold as: {s['pack_or_unit']}. Lead: {s['lead_text']}."
                f"{tail} {short(s['note'])}")
        if i in have:
            keepqty = have[i]["qty"]
            have[i].update(cells)
            have[i]["qty"] = keepqty  # this audit's own quantity stands (line 23: one spare for the bench gate)
            have[i]["note"] = have[i]["note"].rstrip() + f" Seller's part: {part}{maker}, {s['stock_text']} (Dec 29)."
        else:
            base = dict(jan4[i])
            base.update(cells)
            base["note"] = note
            rows.append({k: base.get(k, "") for k in COLS})

# The backordered lines of B2: an in-stock equal for each, found by a helper on Dec 29 and re-read by the audit
# (out/in-stock-equals.csv; only the rows marked recommended "yes" are used).
if EQUALS:
    have = {int(r["note"].split("(list line ")[1].split(",")[0].split(")")[0]): r for r in rows}
    for e in csv.DictReader(open(EQUALS, newline="")):
        i = int(e["list_line"])
        rec = e.get("recommended", "").strip().lower()
        if rec not in ("yes", "optional") or i not in have:
            continue
        r = have[i]
        differs = " ".join(e["what_differs_from_the_listed_part"].split())
        if rec == "optional":         # the listed part's own date is inside its slack: name the equal, change nothing
            r["note"] = (r["note"].rstrip().rstrip(".") + f". Inside this line's slack only if that date holds. "
                         f"In stock in its place: {e['candidate_part']}, {e['stock_text']} at ${e['price_usd']} on "
                         f"Dec 29. It differs: {differs}")
            continue
        if "replaces this line" in r["note"]:      # a PR's replacement: the backorder text was the old part's
            r["note"] = r["note"].split(" on Dec 28 the page read:")[0].rstrip(" .") + "."
        how = e["how_read"] if "API" in e["how_read"] else f"{e['candidate_vendor']}'s page"
        r.update(vendor=e["candidate_vendor"], part_number=e["candidate_part"], price_each_usd=e["price_usd"],
                 price_label=f"{how}, read Dec 29, 2026: {e['stock_text']}")
        qty = e["qty_to_order"].split()[0] if e["qty_to_order"].split() else ""
        if qty.replace(".", "", 1).isdigit():
            r["qty"] = qty            # the list's quantity cell is a number; the unit is in the note
        r["note"] = (r["note"].rstrip().rstrip(".") + f". In-stock equal named here in place of {e['listed_part']}: "
                     f"{e['candidate_part']} ({e['price_unit']}). It differs: {differs}")

rows.sort(key=lambda r: int(r["note"].split("(list line ")[1].split(",")[0].split(")")[0]))

adds = []
for a in pr:
    if a["kind"] != "add" or a["on_jan4_list"] == "yes" or a["group"] not in ("now", "soon"):
        continue
    if (a["pr"], a["id"]) in COVERED or (a["pr"], a["id"]) in PR_ON_LINE:
        continue
    price, label = READ_ADDS.get((a["pr"], a["id"]), (a["unit_usd"], f"PR {a['pr']}'s adds.csv, not re-read"))
    adds.append(dict(priority="3" if a["group"] == "now" else "4", row=f"{a['id']} (PR {a['pr']})", vendor=a["vendor"],
                     part_number=a["part_number"], qty=a["qty"], item=a["item"], price_each_usd=price,
                     price_label=label, need_by="", need_for="",
                     note=f"ADD (B3): PR {a['pr']}'s {a['id']}, on no line of the list. {a['notes'][:200]}"))
OWN = [
    dict(priority="1", row="A30 (round 6)", vendor="JLCPCB", part_number="round 6 order files (PR 653, round6/order/)",
         qty="1", item="Scan controller, round 6: boards and assembly", price_each_usd="580.00",
         price_label="estimate (the ledger's note on the canceled order)", need_by="2027-01-15", need_for="S1 checks (S1c)",
         note="ADD (B8): not ordered on Dec 26 (Sterling). On a card this week, not on Jan 4."),
    dict(priority="3", row="P2 (powder)", vendor="Additive Plus", part_number="MP-ALSI10MG-2063-10", qty="1",
         item="AlSi10Mg powder, 20-63 um, 10 kg (two 5 kg containers)", price_each_usd="830.00",
         price_label=f"vendor page, {READ}: in US stock; shipping priced at checkout (PR 517: about $100 hazmat)",
         need_by="2027-01-22", need_for="FT-0 first tracks (F0c)",
         note="ADD (B4): on no list. HOLD the order until EHS says where 22 lb of aluminum powder may be kept and received."),
    dict(priority="1", row="A30 (bench)", vendor="Digi-Key", part_number="SC1631", qty="2",
         item="Raspberry Pi Pico 2: the heartbeat adapter and the board's bench list", price_each_usd="6.12",
         price_label=f"Digi-Key API, {READ}: 17,785 in stock", need_by="2027-01-15", need_for="S1 checks (S1c)",
         note="ADD (B8): PR 653's system review (S1, B-7); on no list."),
    dict(priority="3", row="C2 (new)", vendor="(vendor to choose)", part_number="", qty="1",
         item="Powered USB hub, 7 ports: six USB serial devices on the Pi's four ports", price_each_usd="30.00",
         price_label="estimate", need_by="2027-01-19", need_for="cabinet wiring (S1w)",
         note="ADD: PR 653's system review (P4); on no list."),
    dict(priority="C", row="G6", vendor="(the room monitor's seller)", part_number="Macurco OX-6", qty="1",
         item="Percent-range O2 transmitter for the box (a second OX-6)", price_each_usd="553.50",
         price_label="parts.csv G6", need_by="2027-01-21", need_for="FT-0 purge and heat (F0b)",
         note="ONLY IF (B18): buy it, or name the control program copy that purges without it. The cap has no room for it."),
    dict(priority="C", row="G8", vendor="(vendor to choose)", part_number="Alpha Omega PMP-24", qty="1",
         item="Sample pump for the trace O2 analyzer, 24 VDC (or a small diaphragm pump from stock, the gas audit's "
              "choice)", price_each_usd="791.00",
         price_label="one seller's page, read Dec 29: $791.00, 'Usually ships in 6-8 weeks' (out/sample-pump.md)",
         need_by="2027-01-21", need_for="FT-0 purge and heat (F0b)",
         note="ONLY IF (B18): the analyzer has no pump fitted and its flow at the box's 5 to 10 mbar is under about "
              "0.2 L/min (read it when the analyzer is unpacked). The cap plan puts it off with '1-5 days' to get one."),
    # B21: what the shop plan calls "not on the list, still needed". Each is bought only if the 117 EB shop has none.
    dict(priority="C1", row="tool (new)", vendor="(vendor to choose)", part_number="", qty="1",
         item="Benchtop abrasive blast cabinet with glass-bead media, for the top faces of the ten MK-05 substrate "
              "discs (needs shop air)", price_each_usd="300.00",
         price_label="estimate (the Dec 19 review: $150-300; search snippets on Dec 29: $260-400; no seller's page read)",
         need_by="2027-01-19", need_for="FT-0 in the box (F0a)",
         note="ONLY IF (B21): no blast cabinet with glass beads can be used on campus and Xometry does not blast the "
              "discs. shop/README.md: 'a bead-blast cabinet for MK-05's top faces', not on the list, still needed."),
    dict(priority="C1", row="K1 (tool)", vendor="McMaster-Carr", part_number="20685A14", qty="1",
         item="Dial bore gauge 35-60 mm, 0.001 mm (Mitutoyo 511-722): MK-03's 40 mm H7 bore, checked on arrival",
         price_each_usd="436.04", price_label="shop/order-now.md section 7 (McMaster's page on Dec 16; not re-read)",
         need_by="2027-01-13", need_for="FT-0 in the box (F0a)",
         note="ONLY IF (B21): the 117 EB shop has no bore gauge for 40 mm. Marked 'buy' in shop/order-now.md; on no list."),
    dict(priority="C1", row="K5 (tool)", vendor="McMaster-Carr", part_number="23585A111", qty="1",
         item="Thread plug gauge, go/no-go, M3 x 0.5 6H", price_each_usd="162.85",
         price_label="tooling-bom.csv (McMaster, Nov 20; the page did not load on Dec 16; not re-read)",
         need_by="2027-01-08", need_for="117 EB's stock for the pieces made here (SHOP)",
         note="ONLY IF (B21): the 117 EB shop has none. Needed from the first holes tapped there (from Jan 6). On no list."),
    dict(priority="C1", row="K6 (tool)", vendor="McMaster-Carr", part_number="23585A115", qty="1",
         item="Thread plug gauge, go/no-go, M4 x 0.7 6H", price_each_usd="144.43",
         price_label="shop/order-now.md section 7 (McMaster's page on Dec 16: 'Delivers in 7-8 weeks'; not re-read)",
         need_by="2027-01-08", need_for="117 EB's stock for the pieces made here (SHOP)",
         note="ONLY IF (B21): the 117 EB shop has none. At 7-8 weeks from McMaster, name another seller. On no list."),
    dict(priority="C1", row="K8 (tool)", vendor="McMaster-Carr", part_number="23585A121", qty="1",
         item="Thread plug gauge, go/no-go, M6 x 1 6H", price_each_usd="113.45",
         price_label="shop/order-now.md section 7 (McMaster's page on Dec 16; not re-read)",
         need_by="2027-01-08", need_for="117 EB's stock for the pieces made here (SHOP)",
         note="ONLY IF (B21): the 117 EB shop has none. On no list."),
    dict(priority="C1", row="K11 (tool)", vendor="McMaster-Carr", part_number="8555T12", qty="1",
         item="Surface roughness comparator plate, 22 specimens: the seal faces' Ra", price_each_usd="128.13",
         price_label="shop/order-now.md section 7 (McMaster's page on Dec 16; not re-read)",
         need_by="2027-01-13", need_for="S2 box and interlocks (S2a)",
         note="ONLY IF (B21): the 117 EB shop has none. On no list."),
]
allrows = rows + adds + OWN
with open(OUT, "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=COLS)
    w.writeheader()
    w.writerows(allrows)

from collections import Counter
c = Counter(r["note"].split(" (")[0].split(":")[0] for r in allrows)
print(f"{len(allrows)} rows: " + ", ".join(f"{k} {n}" for k, n in c.most_common()))
