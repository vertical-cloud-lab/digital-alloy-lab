#!/usr/bin/env python3
"""Fold the fastener schedule's BOM changes (issue 485) into the full BOM's line files, bom-full/lines/*.csv.

    python desktop-lpbf/fast-track/fasteners/fold_bom.py           # edits the line files, logs out/bom-fold.csv
    python desktop-lpbf/fast-track/fasteners/fold_bom.py --check   # writes nothing; exit 1 if a change is missing

then regenerate bom-full (its own scripts, in this order):

    cd desktop-lpbf/fast-track/bom-full
    python check.py lines/frame.csv lines/enclosure-optics.csv lines/bed-recoater.csv lines/monitoring-safety.csv \
        lines/stock-services.csv --quiet
    python bom_full.py && python reconcile.py && python orders.py && python gaps.py && python report.py

Until PR 473 merged into claude/desktop-lpbf-fast-track (2026-12-17), these were rows for it to take in
(bom-changes.csv and bom-rows.csv, from schedule.py). Now they are edits to its source: a few existing lines change
(the part they order, what they match, their count) and new lines go at the end of their area's file. Nothing else in
a line file moves, and the files keep their CRLF line ends and quoting.

Prices: from bom-full/reads.csv where Bolt Depot's page was read (its own rows carry the read), otherwise estimates,
labeled as such in price_source. Every row this touches says "issue 485" in its notes.

Re-running is safe: an edit whose line is already in its new state, or a new line whose description is already in its
file, is logged as already done.
"""
from __future__ import annotations

import argparse
import csv
import io
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
LINES = HERE.parent / "bom-full" / "lines"
HOLES = HERE.parent / "bom-full" / "holes-resolved.csv"     # gaps.py checks each bom_line against the line files
FIELDS = ["area", "subassembly", "parts_csv_id", "category", "description", "vendor", "part_number", "url",
          "count_from", "match", "per", "qty_FT-0", "qty_FT-1", "qty_FT-1V", "unit", "count_source", "count_basis",
          "pack_qty", "pack_usd", "alt_pack_qty", "alt_pack_usd", "price_source", "price_read_utc", "spares", "route",
          "notes"]
BD = "https://boltdepot.com/Product-Details?product="
B3_PART = "Base-frame hold-down: 6 x M6 x 60 SHCS up through the bench top, fender washers (B3)"
MK04_PART = "Heater plate Ø39.8 x 24 (MK-04)"
MK29_PART = "Heater plate Ø24.8 x 24 (MK-29)"
TOOLS_SUB = "Assembly tools"     # added to bom-full/lines.py SUBASSEMBLIES (issue 485)
TOOL_PRICE = ("estimate: distributor prices seen 2026-12-17 (Wera 7441 GBP 69 ex VAT at Rapid; 7442 about EUR 153 at "
              "Buerklin; Click-Torque A 5 GBP 127-172 ex VAT in the UK, USD 128-258 on eBay US); no US list price read")
DOG_READ = ("reads.csv boltdepot.com 2026-12-17 (pass 2: Bolt Depot - Metric set screws, Allen, Dog point, "
            "Stainless steel 18-8 (A-2), 3mm x 0.5mm)")
WERA = "https://www.wera.de/en-nz/tools/series-7400-kraftform-adjustable-torque-screwdrivers-01-30-nm-with-" \
       "rapidaptor-quick-release-chuck"

# ---------------------------------------------------------------------------------------------------- edits
# find: the line as it was (every field given must match; a tuple lists the states it may be in); set: the fields
# that change. A line already showing every
# `set` value is already done.
EDITS = [
    dict(file="frame.csv", joint="B3",
         find={"part_number": "7315", "parts_csv_id": "B3 B5 L12"},
         set={"parts_csv_id": "B5 L12",
              "match": "Fiber supports: M6 button heads (14), the disc's four among them (L12) || Boom wall tie: 1/2-13 "
                       "bolts into P1010 spring nuts (2), M6 into the boom's slot (2) (B5)",
              "per": "{16: 4, 4: 2}[s]",
              "count_basis": "one under each M6 x 16 that replaces a drawn M6 x 14: the reel disc's 4 (of L12's 16 screw "
                             "solids) and the wall tie's 2 (of B5's 4). Issue 485: B3's 6 hold-downs take the 30 mm "
                             "fender washer (Bolt Depot 2966, its own line) instead"},
         why="B3's 6 hold-downs move to a 30 mm washer: on the maple (6 MPa allowed) an 18 mm washer carries 1.3 kN, a "
             "30 mm one 4 kN (fasteners/torques.csv MP-M6-SH-TNUT)"),
    dict(file="enclosure-optics.csv", joint="HOLDER",
         find={"part_number": "6401", "match": "MK-02e"},
         set={"description": "Socket cap screw M4 x 0.7 x 40 mm, 18-8 stainless", "part_number": "6402",
              "url": BD + "6402",
              "count_basis": "box cover-slide holder: fab MK-02e holes A: 4, each over three M4 DIN 125 washers (2.4 mm, "
                             "their own line) up through the base (5.6) and the cover (26.6) into MK-02c's 6.0 mm taps: "
                             "40 - 2.4 - 32.2 = 5.4 mm of thread (fasteners/schedule.csv HOLDER, issue 485)",
              "pack_usd": "0.20", "alt_pack_usd": "14.10", "price_read_utc": "2026-12-16T22:29Z",
              "notes": "issue 485: was M4 x 35 (6401), which left 2.8 mm in MK-02c's 6 mm thread; an x 40 with no spacer "
                       "would reach the door. PR 504's MK-02e note (issue 486, the cover settled at 26.6) gives the "
                       "same: M4 x 40 over a 2.5 mm spacer or three M4 washers"},
         why="the holder's 4 screws: x 40 over 3 washers (5.4 mm in MK-02c's thread), not x 35 (2.8 mm)"),
    dict(file="bed-recoater.csv", joint="DOG25",
         find={"part_number": ("25700", "8707")},       # PR 473's line; 8707 was this run's first pass (a cup point)
         set={"parts_csv_id": "MK-29",
              "description": "Socket set screw, M3 x 0.5 x 5 mm, dog point, 18-8 stainless (MK-29c's heater plate onto "
                             "its rod's dimple)",
              "part_number": "25699", "url": BD + "25699", "match": MK29_PART,
              "count_basis": "one: MK-29c hole D, 5.9 mm of wall to the rod's socket. With its shoulder on the rod and "
                             "its dog in the rod's Ø2.5 dimple, an x 5's top sits about 2-3 mm below the Ø24.8; an x 8 "
                             "would stand proud and jam the plate in its bore, 0.1 mm a side (fasteners/schedule.csv "
                             "DOG25, issue 485); the model draws none",
              "pack_qty": "100", "pack_usd": "6.80", "alt_pack_qty": "1", "alt_pack_usd": "0.10",
              "price_source": DOG_READ, "price_read_utc": "2026-12-17T03:25Z",
              "notes": "issue 485: was M3 x 8 dog point (25700) for MK-04 and MK-29c, too short for MK-04's and too "
                       "long for MK-29c's. MK-04 moves to the M3 x 10 line; MK-29c takes this x 5"},
         why="MK-29c's dog point: x 5, so its top sits below the Ø24.8 (an x 8 stands proud); MK-04's moves to x 10"),
    dict(file="bed-recoater.csv", joint="DOG40 T3-DOG",
         find={"part_number": "8710"},
         set={"parts_csv_id": "MK-25 MK-04",
              "description": "Socket set screw, M3 x 0.5 x 10 mm, dog point, 18-8 stainless (the T3 and Ø40 heater "
                             "plates onto their rods)",
              "part_number": "25701", "url": BD + "25701",
              "match": "Heater plate 112 x 51 x 24 (MK-25) || " + MK04_PART,
              "count_basis": "one a plate: MK-25 hole E (10.5 mm of wall to the rod's socket) and MK-04 hole D (13.4 mm, "
                             "once it is tapped through to the socket); the model draws none. With its shoulder on the "
                             "rod and its dog in the rod's Ø2.5 dimple, an x 10's top sits about 1.5-2.5 mm below "
                             "MK-25's side face and 4.5-5.5 mm below MK-04's OD (fasteners/schedule.csv T3-DOG, DOG40, "
                             "issue 485)",
              "pack_qty": "100", "pack_usd": "9.28", "alt_pack_qty": "1", "alt_pack_usd": "0.14",
              "price_source": DOG_READ, "price_read_utc": "2026-12-17T03:25Z",
              "notes": "issue 485: was an M3 x 12 cup point (8710), standing in for the x 12 dog point Bolt Depot "
                       "doesn't sell. An x 12 cup point would stand about 0.9 mm proud of MK-25's side face and jam "
                       "the plate in its 112.20 x 51.20 bore (0.085-0.115 mm a side); Bolt Depot's x 10 dog point sits "
                       "below it on both plates, with the dog the drawings ask for"},
         why="MK-25's and MK-04's set screw: a real dog point, x 10; the x 12 cup point stood proud of MK-25's side"),
]

# the hole table's two set-screw rows follow the lines above (gaps.py fails on a part number no line orders)
HOLE_EDITS = [
    dict(find={"fab_hole": "MK-04 D"}, joint="DOG40",
         set={"bom_line": "Bolt Depot 25701 M3 x 10 set screw, dog point (1), once hole D is tapped to the socket",
              "note": "FLAG (reach): the 9 mm thread stops about 4.5 mm short of the rod, so no screw reaches it; tap "
                      "it through to the socket, as MK-25 E is, then an M3 x 10 dog point sits 4.5-5.5 mm below the OD "
                      "with its dog in the dimple (issue 485, fasteners/schedule.csv DOG40)"},
         why="MK-04's set screw is the M3 x 10 dog point now"),
    dict(find={"fab_hole": "MK-29c D"}, joint="DOG25",
         set={"bom_line": "Bolt Depot 25699 M3 x 5 set screw, dog point (1)",
              "note": "x 5: hole D has 5.9 mm of wall to the socket; its top sits about 2-3 mm below the Ø24.8, and an "
                      "x 8 would stand proud (issue 485, fasteners/schedule.csv DOG25)"},
         why="MK-29c's set screw is the M3 x 5 dog point now"),
    dict(find={"fab_hole": "MK-25 E"}, joint="T3-DOG",
         set={"bom_line": "Bolt Depot 25701 M3 x 10 set screw, dog point (1)",
              "note": "x 10, not x 12: hole E has 10.5 mm of wall to the socket, so an x 12 would stand proud of the "
                      "side face and jam the plate in its 112.20 x 51.20 bore (issue 485, fasteners/schedule.csv T3-DOG)"},
         why="MK-25's set screw is the M3 x 10 dog point now"),
]

# ---------------------------------------------------------------------------------------------------- new lines


def row(**k):
    r = {f: "" for f in FIELDS}
    r.update(k)
    return r


def tool(tid, model, what, article, lo, hi, usd, url):
    return row(area="stock-services", subassembly=TOOLS_SUB, category="tool",
               description="%s: Wera %s %s, %g-%g N·m" % (tid, model, what, lo, hi), vendor="Wera (a distributor)",
               part_number=article, url=url, count_from="fixed",
               **{"qty_FT-0": "1", "qty_FT-1": "1", "qty_FT-1V": "1"}, unit="each", count_source="estimate",
               count_basis="one for the build: fasteners/torques.csv's values from %g to %g N·m go to it" % (lo, hi),
               pack_qty="1", pack_usd=usd, price_source=TOOL_PRICE,
               notes="issue 485 (fasteners/README.md, Tools): skip it if the lab has a tool covering the same range")


NEW = [
    dict(file="frame.csv", joint="B3", why="B3's 6 washers, from the 18 mm line",
         row=row(area="frame", subassembly="Bench and base frame", parts_csv_id="B3", category="washer",
                 description="M6 fender washer, 30 mm OD (or a 1/4 x 1-1/4 in. US fender washer), zinc plated steel: "
                             "under B3's hold-down heads, below the maple top",
                 vendor="Bolt Depot", part_number="2966", url=BD + "2966", count_from="model", match=B3_PART, per="s",
                 unit="each", count_source="CAD",
                 count_basis="one under each of B3's 6 drawn hold-down screws (fasteners/schedule.csv B3, issue 485)",
                 pack_qty="100", pack_usd="10.33", alt_pack_qty="1", alt_pack_usd="0.17",
                 price_source="reads.csv boltdepot.com 2026-12-17 (Product-Details 2966)",
                 price_read_utc="2026-12-17T04:24Z",
                 notes="issue 485: the washer must be 1.6 mm or thicker: with an M6 x 55 up through the 44.45 mm top, "
                       "a 1.6 mm washer stops the tip 0.2 mm short of the 30-3030's core. Bolt Depot's page doesn't give "
                       "the thickness: measure, and stack a second washer if it is thinner or the top measures under "
                       "44.5 mm")),
    dict(file="enclosure-optics.csv", joint="HOLDER", why="the holder screws' spacers",
         row=row(area="enclosure-optics", subassembly="Box enclosure", parts_csv_id="MK-02", category="washer",
                 description="M4 flat washer, DIN 125, 18-8 stainless: three under each cover-slide holder screw, a "
                             "2.4 mm spacer",
                 vendor="Bolt Depot", part_number="4514", url=BD + "4514", count_from="fab", match="MK-02e",
                 per="12*q", unit="each", count_source="CAD",
                 count_basis="fab MK-02e holes A: 4 screws, 3 washers each (fasteners/schedule.csv HOLDER, issue 485)",
                 pack_qty="1", pack_usd="0.05", alt_pack_qty="100", alt_pack_usd="1.66",
                 price_source="reads.csv boltdepot.com 2026-12-16 (metric flat washers, 18-8 table, 4mm row)",
                 price_read_utc="2026-12-16T22:37Z",
                 notes="issue 485: a 2.5 mm spacer per screw does the same (PR 504's MK-02e note)")),
    dict(file="enclosure-optics.csv", joint="FAN-WALL", why="proposed: the fan bracket's feet to the box's back wall",
         row=row(area="enclosure-optics", subassembly="Box enclosure", parts_csv_id="E7", category="screw",
                 description="M4 x 0.7 x 8 mm socket head cap screw, 18-8 stainless: the fan bracket's feet into "
                             "rivet nuts in the box's back wall (PROPOSED)",
                 vendor="Bolt Depot", part_number="6392", url=BD + "6392", count_from="fixed",
                 **{"qty_FT-0": "0", "qty_FT-1": "4", "qty_FT-1V": "0"}, unit="each", count_source="estimate",
                 count_basis="2 a foot at +-45 mm (FEA 3's assumption): the CAD draws the bracket's feet but no wall "
                             "holes (fasteners/schedule.csv FAN-WALL, issue 485)",
                 pack_qty="1", pack_usd="0.08", alt_pack_qty="100", alt_pack_usd="5.51",
                 price_source="reads.csv boltdepot.com 2026-12-16", price_read_utc="2026-12-16T22:18Z",
                 notes="issue 485: proposed until the bracket's wall holes are drawn")),
    dict(file="enclosure-optics.csv", joint="FAN-WALL", why="proposed: a washer under each fan-foot screw",
         row=row(area="enclosure-optics", subassembly="Box enclosure", parts_csv_id="E7", category="washer",
                 description="M4 flat washer, DIN 125, 18-8 stainless: under the fan bracket's foot screws (PROPOSED)",
                 vendor="Bolt Depot", part_number="4514", url=BD + "4514", count_from="fixed",
                 **{"qty_FT-0": "0", "qty_FT-1": "4", "qty_FT-1V": "0"}, unit="each", count_source="estimate",
                 count_basis="one under each of the 4 foot screws (fasteners/schedule.csv FAN-WALL, issue 485)",
                 pack_qty="1", pack_usd="0.05", alt_pack_qty="100", alt_pack_usd="1.66",
                 price_source="reads.csv boltdepot.com 2026-12-16 (metric flat washers, 18-8 table, 4mm row)",
                 price_read_utc="2026-12-16T22:37Z", notes="issue 485: proposed")),
    dict(file="enclosure-optics.csv", joint="FAN-WALL", why="proposed: closed-end rivet nuts keep the purged box sealed",
         row=row(area="enclosure-optics", subassembly="Box enclosure", parts_csv_id="E7", category="insert",
                 description="Blind rivet nut, closed end, M4 x 0.7, 18-8 stainless, flat head, grip covering 1.9 mm: "
                             "the fan bracket's feet in the box's back wall (PROPOSED)",
                 count_from="fixed", **{"qty_FT-0": "0", "qty_FT-1": "4", "qty_FT-1V": "0"}, unit="each",
                 count_source="estimate",
                 count_basis="2 a foot (fasteners/schedule.csv FAN-WALL, issue 485)",
                 pack_qty="1", pack_usd="1.00", price_source="estimate", spares="4",
                 notes="issue 485: exact part number needed (McMaster blocks the runner). Closed end, so the purged "
                       "box stays sealed; set at 1.2 N·m (estimate) once the nut is pulled")),
    dict(file="enclosure-optics.csv", joint="FAN-WALL", why="the rivet nuts' setting tool",
         row=row(area="enclosure-optics", subassembly="Box enclosure", parts_csv_id="E7", category="tool",
                 description="Hand rivet-nut tool with an M4 mandrel", count_from="fixed",
                 **{"qty_FT-0": "0", "qty_FT-1": "1", "qty_FT-1V": "0"}, unit="each", count_source="estimate",
                 count_basis="for the fan bracket's 4 rivet nuts (issue 485)", pack_qty="1", pack_usd="45.00",
                 price_source="estimate", notes="issue 485: skip it if the shop has one")),
    dict(file="monitoring-safety.csv", joint="MK22-ST1XY", why="the ST1XY-S onto the cage rods' cut ends",
         row=row(area="monitoring-safety", subassembly="Monitoring", parts_csv_id="MON4", category="screw",
                 description="Socket head cap screw, 4-40 x 1/4 in., 18-8 stainless: the ST1XY-S into the cage rods' "
                             "re-tapped ends",
                 vendor="Bolt Depot", count_from="fixed", **{"qty_FT-0": "4", "qty_FT-1": "4", "qty_FT-1V": "4"},
                 unit="each", count_source="estimate",
                 count_basis="4 rods; each ER2 is cut to 41 mm from one end, and the cut end is drilled #43 and tapped "
                             "4-40 (fasteners/schedule.csv MK22-ST1XY, issue 485)",
                 pack_qty="1", pack_usd="0.20", price_source="estimate", spares="2",
                 notes="issue 485: exact part number needed (Bolt Depot's 4-40 socket caps were not read)")),
    dict(file="monitoring-safety.csv", joint="MK22-CUBE", why="proposed: MK-22a onto the cage cube",
         row=row(area="monitoring-safety", subassembly="Monitoring", parts_csv_id="MON4", category="screw",
                 description="Socket head cap screw, 4-40 x 5/16 in., 18-8 stainless: MK-22a onto the CCM1-P01 cube's "
                             "+x face (PROPOSED: needs MK-22a's holes A changed to Ø3.4 with Ø5.5 x 3.0 counterbores)",
                 vendor="Bolt Depot", count_from="fixed", **{"qty_FT-0": "4", "qty_FT-1": "4", "qty_FT-1V": "4"},
                 unit="each", count_source="estimate",
                 count_basis="the cube's 4 cage taps on its +x face (30 mm square), 3 mm deep: 5/16 in. through a 3 mm "
                             "floor leaves 4.9 mm of screw, about 2.9 in the thread (fasteners/schedule.csv MK22-CUBE)",
                 pack_qty="1", pack_usd="0.20", price_source="estimate", spares="2",
                 notes="issue 485: since #407 the cage rods stand on the cube, so MK-22a's rod holes carry nothing; the "
                       "drawing's owner decides. Exact part number needed")),
    dict(file="monitoring-safety.csv", joint="MK22-RODS", why="drill and tap for the 4 cut rod ends",
         row=row(area="monitoring-safety", subassembly="Monitoring", parts_csv_id="MON4", category="tool",
                 description="#43 jobber drill and a 4-40 UNC plug tap (HSS), for the 4 cut cage-rod ends",
                 count_from="fixed", **{"qty_FT-0": "1", "qty_FT-1": "1", "qty_FT-1V": "1"}, unit="set",
                 count_source="estimate", count_basis="4 holes, 6 mm deep, in the stainless ER rods' cut ends",
                 pack_qty="1", pack_usd="12.00", price_source="estimate",
                 notes="issue 485: skip it if the shop has them")),
    dict(file="stock-services.csv", joint="(tools)", why="torque tool",
         row=tool("TD-1", "7430", "adjustable torque screwdriver for 1/4 in. hex bits", "05074770001", 0.1, 0.34,
                  "130.00", WERA)),
    dict(file="stock-services.csv", joint="(tools)", why="torque tool",
         row=tool("TD-2", "7440", "adjustable torque screwdriver for 1/4 in. hex bits", "05074700001", 0.3, 1.2,
                  "130.00", WERA)),
    dict(file="stock-services.csv", joint="(tools)", why="torque tool",
         row=tool("TD-3", "7441", "adjustable torque screwdriver for 1/4 in. hex bits", "05074701001", 1.2, 3.0,
                  "130.00", WERA)),
    dict(file="stock-services.csv", joint="(tools)", why="torque tool",
         row=tool("TD-4", "7442", "adjustable torque screwdriver for 1/4 in. hex bits", "05074702001", 3.0, 6.0,
                  "130.00", "https://www.buerklin.com/en/p/wera/torque-tools-and-accessories/05074702001/06L6244")),
    dict(file="stock-services.csv", joint="(tools)", why="torque tool",
         row=tool("TW-1", "Click-Torque A 5", "1/4 in. drive click torque wrench, reversible ratchet", "05075604001",
                  2.5, 25, "200.00",
                  "https://www.buerklin.com/en/p/wera/torque-tools-and-accessories/05075604001/03L5017")),
    dict(file="stock-services.csv", joint="(tools)", why="torque tool",
         row=tool("TW-2", "Click-Torque B 2", "3/8 in. drive click torque wrench, reversible ratchet", "05075611001",
                  20, 100, "250.00", "https://au.rs-online.com/web/p/torque-wrenches/1752370")),
    dict(file="stock-services.csv", joint="(tools)", why="bits for the torque screwdrivers",
         row=row(area="stock-services", subassembly=TOOLS_SUB, category="tool",
                 description="1/4 in. hex-shank bits for TD-1 to TD-4: hex 1.27 (0.050 in.), 1.5, 2, 2.5, 3, 4, 5 mm "
                             "and 3/32, 1/8, 5/32, 3/16 in.; Torx T25; Phillips PH2; a 1/4 in. hex to 1/4 in. square "
                             "adapter",
                 count_from="fixed", **{"qty_FT-0": "1", "qty_FT-1": "1", "qty_FT-1V": "1"}, unit="set",
                 count_source="estimate", count_basis="the drives in fasteners/schedule.csv (issue 485)",
                 pack_qty="1", pack_usd="60.00", price_source="estimate: a bit set about $40-80",
                 notes="issue 485: M2 flat heads (ISO 10642) take a 1.3 mm key: check the 1.27 mm bit fits")),
    dict(file="stock-services.csv", joint="(tools)", why="sockets for the torque wrenches",
         row=row(area="stock-services", subassembly=TOOLS_SUB, category="tool",
                 description="Sockets for TW-1 and TW-2: 1/4 in. drive hex-bit sockets 4, 5, 6 mm and a 13 mm socket; "
                             "3/8 in. drive 8 mm hex-bit socket, 9/16 and 3/4 in. sockets; a 13 mm crowfoot with a 3/8 "
                             "F to 1/4 M adapter",
                 count_from="fixed", **{"qty_FT-0": "1", "qty_FT-1": "1", "qty_FT-1V": "1"}, unit="set",
                 count_source="estimate",
                 count_basis="M6 and M8 socket heads, the M12 flat heads (8 mm), the 3/8 in. Titen HD heads (9/16 in.), "
                             "the 1/2-13 cap screws (3/4 in.), the banjos (13 mm crowfoot: at 90 deg to the handle it "
                             "needs no correction)",
                 pack_qty="1", pack_usd="60.00", price_source="estimate", notes="issue 485: skip any the lab has")),
]


def found(r, find):
    """True if the row matches `find`; a value given as a tuple lists every state the field may be in."""
    return all(r.get(k) in (v if isinstance(v, tuple) else (v,)) for k, v in find.items())


def read(path):
    with open(path, newline="") as fh:
        raw = fh.read()
    rows = list(csv.reader(io.StringIO(raw)))
    return rows[0], [dict(zip(rows[0], r)) for r in rows[1:]], raw


def write(path, head, rows):
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\r\n")
    w.writerow(head)
    for r in rows:
        w.writerow([r.get(k, "") for k in head])
    return buf.getvalue()


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true", help="write nothing; exit 1 if a change is missing")
    a = ap.parse_args(argv)
    files, log, missing = {}, [], 0
    for name in sorted({e["file"] for e in EDITS + NEW}):
        head, rows, raw = read(LINES / name)
        if head != FIELDS:
            sys.exit("%s: columns differ from bom-full/lines.py's LINE_FIELDS" % name)
        files[name] = (head, rows, raw)
    for e in EDITS:
        head, rows, _ = files[e["file"]]
        done = [i for i, r in enumerate(rows) if all(r.get(k) == v for k, v in e["set"].items())]
        todo = [i for i, r in enumerate(rows) if found(r, e["find"])]
        if done:
            log.append(dict(file=e["file"], line=done[0] + 2, action="already done", joint=e["joint"], why=e["why"]))
            continue
        if len(todo) != 1:
            sys.exit("%s: %d lines match %s (want 1): the file has changed; update fold_bom.py"
                     % (e["file"], len(todo), e["find"]))
        missing += 1
        r = rows[todo[0]]
        for k, v in e["set"].items():
            log.append(dict(file=e["file"], line=todo[0] + 2, action="edit", field=k, before=r.get(k, ""), after=v,
                            joint=e["joint"], why=e["why"]))
            r[k] = v
    for n in NEW:
        head, rows, _ = files[n["file"]]
        hit = [i for i, r in enumerate(rows) if r["description"] == n["row"]["description"]]
        if hit:
            log.append(dict(file=n["file"], line=hit[0] + 2, action="already done", joint=n["joint"], why=n["why"]))
            continue
        missing += 1
        rows.append(dict(n["row"]))
        log.append(dict(file=n["file"], line=len(rows) + 1, action="new line", after=n["row"]["description"],
                        joint=n["joint"], why=n["why"]))
    hhead, hrows, hraw = read(HOLES)
    for e in HOLE_EDITS:
        i = next(i for i, r in enumerate(hrows) if found(r, e["find"]))
        r = hrows[i]
        if all(r.get(k) == v for k, v in e["set"].items()):
            log.append(dict(file=HOLES.name, line=i + 2, action="already done", joint=e["joint"], why=e["why"]))
            continue
        missing += 1
        for k, v in e["set"].items():
            log.append(dict(file=HOLES.name, line=i + 2, action="edit", field=k, before=r.get(k, ""), after=v,
                            joint=e["joint"], why=e["why"]))
            r[k] = v
    print("%d changes to make, %d already in place" % (missing, sum(1 for x in log if x["action"] == "already done")))
    if a.check:
        return 1 if missing else 0
    out = write(HOLES, hhead, hrows)
    if out != hraw:
        with open(HOLES, "w", newline="") as fh:
            fh.write(out)
    for name, (head, rows, raw) in files.items():
        out = write(LINES / name, head, rows)
        if out != raw:
            with open(LINES / name, "w", newline="") as fh:
                fh.write(out)
    with open(HERE / "out" / "bom-fold.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=["file", "line", "action", "field", "before", "after", "joint", "why"],
                           lineterminator="\n")
        w.writeheader()
        w.writerows(log)
    return 0


if __name__ == "__main__":
    sys.exit(main())
